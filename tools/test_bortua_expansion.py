#!/usr/bin/env python3
"""Run actual Arcade match control and BALLZ rendering routines on a host.

Hardware drawing, sound, input and timer boundaries are instrumented. The
Arcade step boundary supplies scripted round results so the unmodified match
controller must count fresh best-of-three rounds after any previous match.
BALLZ uses the production core, projection, draw ordering and HUD routines.
"""
from pathlib import Path
import os
import re
import shlex
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ARCADE = (ROOT / 'source/bortua.h').read_text()
BALLZ = (ROOT / 'source/bortua3d.h').read_text()
BALLZ_CORE = (ROOT / 'source/bortua3dcore.h').read_text()
MAIN = (ROOT / 'source/main.c').read_text()


def fn(source, name):
    m = re.search(r'^(?:XPF )?static [^()\n]*\b' + name + r'\([^()\n]*\)\s*\{', source, re.M)
    assert m, name
    depth = 1
    for i in range(m.end(), len(source)):
        depth += (source[i] == '{') - (source[i] == '}')
        if not depth:
            return source[m.start():i + 1] + '\n'
    raise AssertionError(name)


COMMON = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef uint8_t u8;typedef uint16_t u16;typedef uint32_t u32;
typedef int16_t s16;typedef int32_t s32;
#define XPF
#define RGB(r,g,b) ((u16)((r)|((g)<<5)|((b)<<10)))
#define WHITE RGB(31,31,31)
#define DIMC RGB(12,14,16)
#define SW 240
#define SH 160
#define K_A 1
#define K_B 2
#define K_SEL 4
#define K_START 8
#define K_RIGHT 16
#define K_LEFT 32
#define K_UP 64
#define K_DOWN 128
#define K_R 256
#define K_L 512
static char*slCat(char*d,const char*s){while(*s)*d++=*s++;*d=0;return d;}
static char*slNum(char*d,int n){sprintf(d,"%d",n);return d+strlen(d);}
static int rnd8(void){return 255;}
'''
AI_PREFIX = r'''
typedef int8_t s8;
#include "bortuaart.h"
#define BF_BODY 8
#define BF_SEP 34
typedef struct{int x,face,st,t,mv,aiT,aiDo,y,vy;u8 d,jatk,popped;}Bf;
static Bf bfF[2];
'''
AI_TEST = r'''
int main(void){
    int cases=0;
    Bf*f=&bfF[0],*o=&bfF[1];
    int locked[]={FS_ATK,FS_HIT,FS_BLOCK,FS_THROWN,FS_TAUNT};
    for(int lv=0;lv<=9;lv++)for(unsigned j=0;j<sizeof locked/sizeof *locked;j++)
    for(int cooldown=0;cooldown<24;cooldown++)for(int action=0;action<11;action++){
        *f=(Bf){.face=1,.st=locked[j],.aiT=cooldown,.aiDo=action,.d=(u8)lv};
        *o=(Bf){.x=36*256,.face=-1,.st=FS_ATK,.mv=MV_PUNCH,.t=1};
        unsigned before=ai_random_calls;
        assert(!bfAi(f,o)&&ai_random_calls==before);
        assert(!f->aiDo&&f->aiT==(cooldown?cooldown-1:0));cases++;
    }
    const int choice[]={7,3,4,5,8,9},moves[]={MV_PUNCH,MV_KICK,MV_PALM,MV_SPIN,MV_LKICK,MV_THROW};
    const u16 keys[]={K_A,K_B,K_RIGHT|K_A,K_LEFT|K_B,K_DOWN|K_B,K_A|K_B};
    for(int lv=0;lv<=9;lv++)for(int i=0;i<6;i++)for(int beyond=0;beyond<2;beyond++){
        int reach=bfReach(moves[i])+BF_BODY;if(i==5&&reach>BF_SEP+8)reach=BF_SEP+8;
        *f=(Bf){.face=1,.st=FS_IDLE,.aiT=1,.aiDo=choice[i],.d=(u8)lv};
        *o=(Bf){.x=(reach+beyond)*256,.face=-1,.st=FS_IDLE};
        u16 k=bfAi(f,o);
        if(beyond)assert(k==K_RIGHT&&f->aiDo==1&&f->aiT==4);
        else assert(k==keys[i]);
        cases++;
    }
    for(int used=0;used<2;used++)for(int far=0;far<2;far++)for(int landing=0;landing<2;landing++){
        *f=(Bf){.face=1,.st=FS_JUMP,.y=landing?-4:-60,.vy=landing?100:-100,.jatk=(u8)used};
        *o=(Bf){.x=(far?100:36)*256,.face=-1,.st=FS_IDLE};
        assert(bfAi(f,o)==(!used&&!far&&!landing?K_B:0));cases++;
    }
    printf("%d Arcade recovery, range and jump decision cases passed\\n",cases);
}
'''
ARCADE_PREFIX = r'''
#define BF_HUDH 30
#define BF_BAN0 40
#define BF_BAN1 90
#define BFA_RINGL 29
#define BFA_RINGR 210
#include "fight_input.h"
static int tick_quantum=1;
#define TICKS_FRAME tick_quantum
#define VRAM_ADDR 0
static u16 R_TM2D;
static u32 REG_DMA3SAD,REG_DMA3DAD,REG_DMA3CNT;
static u16 fb[1];
enum{FS_IDLE,FS_ATK,FS_KO,FS_TAUNT,FS_WIN};
enum{V_lets_fight,V_lost_the_fight,V_win_the_fight,V_die_of_shock};
enum{SFX_TICK,SFX_BELL};
typedef struct{int x,y,wins,hp,trail,t,st,face,blush,popped;}Bf;
static Bf bfF[2];
static struct{int t;}bfSp[2],bfGas;
static int bfStop,bfShake,bfFlashT,bfSlow,bfWtfT,bfFadeY,bfLive,bfPics;
static int bfShownHp[2],bfShownTr[2],bfShownT,bfShownW;
static const char *bfCall;static int bfCallT;static char bfCallB[12];
static int bfMayMoon,bfCodeOn,hhPUid;
static int round_count,frames,live_steps,script[3],pause_mode,pause_used,menu_calls,expected_health=100;
static int input_test,input_sent,input_seen;
static void vsync(void){assert(++frames<5000);R_TM2D++;}
static u16 keyNow(void){
 if(input_test&&!input_sent&&bfLive&&live_steps==2){input_sent=1;return K_A|K_RIGHT;}
 if(pause_mode&&!pause_used&&bfLive&&live_steps==2){pause_used=1;return K_START;}
 return 0;
}
static void bfReset(Bf*f,int x,int face){f->x=x*256;f->y=0;f->face=face;f->hp=f->trail=100;f->st=FS_IDLE;f->popped=0;if(f==bfF){round_count++;live_steps=0;}}
static void bfStep(Bf*f,Bf*o,u16 k,u16 pr){
 (void)o;
 if(f==bfF&&bfLive){
  ++live_steps;
  if(input_test){
   if(live_steps==2&&input_test==1)bfStop=3;
   if(live_steps==3){assert(pr==K_A&&k==(K_A|K_RIGHT));input_seen++;}
   else assert(!pr);
  }
  if(live_steps>=6){int winner=script[round_count-1];bfF[1-winner].hp=0;bfF[1-winner].st=FS_KO;}
 }
}
static int bfFree(const Bf*f){return f->st==FS_IDLE;}
static u16 bfAi(Bf*f,Bf*o){(void)f;(void)o;return 0;}
static int bfDist(void){return 80;}
static int bfMoonRoll(void){return 0;}
static void bfTauntGo(Bf*f){(void)f;abort();}
static void bfFxTiles(void){}
static void bfWtfTiles(void){}
static void bfArRows(int a,int b){(void)a;(void)b;}
static void bfHud(int t){assert(bfF[0].hp==expected_health&&bfF[0].trail==expected_health&&bfF[1].hp==100);bfShownT=t;}
static void bfHudBars(int t){bfShownT=t;}
static void bfShow(int n){(void)n;}
static void bfBanner(const char*a,const char*b){(void)a;(void)b;}
static void bfTextC(int y,const char*s,u16 c,int sc){(void)y;(void)s;(void)c;(void)sc;}
static void vramCopy(int a,int b,int c,int d){(void)a;(void)b;(void)c;(void)d;}
static void objHideAll(void){}
static void sfxPlay(int s){(void)s;}
static void voxSay(int u,int s){(void)u;(void)s;}
static void tmStart(void){}
static int help_calls,help_mode;
static void helpScreen(const char*t,const char*const*ln,int n){assert(n==12);assert(strstr(t,help_mode?"BALLZ":"ARCADE"));for(int i=0;i<n;i++)assert(ln[i]&&strlen(ln[i])<40);help_calls++;}
static int menu(const char*t,const char*const*it,int n){assert(!strcmp(t,"PAUSED"));assert(n==3);assert(!strcmp(it[1],"MOVE LIST"));menu_calls++;return pause_mode==2?2:pause_mode==3?1:pause_mode==4?-1:0;}
'''
ARCADE_TEST = r'''
static void trial(int a,int b,int outcome){
    memset(bfF,0,sizeof bfF);bfF[0].wins=a;bfF[1].wins=b;
    static const int seq[4][3]={{0,0,0},{1,1,1},{0,1,0},{1,0,1}};
    memcpy(script,seq[outcome],sizeof script);round_count=frames=live_steps=0;bfLive=0;
    int got=bfMatch(0,2,100),winner=outcome%2,rounds=outcome<2?2:3;
    if(got!=!winner||round_count!=rounds||bfF[winner].wins!=2||bfF[1-winner].wins!=rounds-2){
        fprintf(stderr,"fresh match from %d-%d outcome=%d returned %d after %d rounds, wins %d-%d\n",a,b,outcome,got,round_count,bfF[0].wins,bfF[1].wins);abort();
    }
}
int main(void){
    int cases=0;
    for(int a=0;a<=3;a++)for(int b=0;b<=3;b++)for(int o=0;o<4;o++){trial(a,b,o);cases++;}
    // A complete nine-opponent ladder, then a lost match and successful retry.
    for(int stage=0;stage<9;stage++){trial(bfF[0].wins,bfF[1].wins,stage%2?2:0);cases++;}
    trial(2,1,1);trial(0,2,2);cases+=2;
    pause_mode=1;pause_used=menu_calls=0;trial(2,2,2);assert(pause_used&&menu_calls==1);cases++;
    pause_mode=3;pause_used=menu_calls=help_calls=0;help_mode=0;trial(2,2,2);assert(pause_used&&menu_calls==1&&help_calls==1);cases++;
    pause_mode=4;pause_used=menu_calls=0;trial(2,2,2);assert(pause_used&&menu_calls==1);cases++;
    for(int mode=0;mode<2;mode++)for(int choice=0;choice<5;choice++){help_mode=mode;pause_mode=choice;menu_calls=help_calls=0;assert(bfPause(mode)==(choice==2));assert(menu_calls==1&&help_calls==(choice==3));cases++;}
    pause_mode=2;pause_used=menu_calls=round_count=frames=live_steps=bfLive=0;memset(bfF,0,sizeof bfF);
    assert(bfMatch(0,2,100)==-1&&pause_used&&menu_calls==1&&round_count==1);cases++;
    pause_mode=0;
    for(int hp=25;hp<=100;hp+=75)for(int result=0;result<2;result++){
        expected_health=hp;script[0]=result;round_count=frames=live_steps=bfLive=0;memset(bfF,0,sizeof bfF);
        assert(bfMatch(0,1,hp)==!result&&round_count==1&&bfF[result].wins==1);cases++;
    }
    expected_health=100;
    for(int kind=1;kind<=2;kind++){
        input_test=kind;input_sent=input_seen=0;tick_quantum=kind==1?1:2;
        round_count=frames=live_steps=bfLive=0;script[0]=0;memset(bfF,0,sizeof bfF);
        assert(bfMatch(0,1,100)==1&&input_sent==1&&input_seen==1);
    }
    input_test=0;tick_quantum=1;
    for(unsigned held=0;held<1024;held++)for(unsigned edge=0;edge<1024;edge++){
        FightInput q={0};u16 state=0;
        fight_input_latch(&q,(u16)held,(u16)edge,K_A|K_B|K_L);
        fight_input_latch(&q,0,0,K_A|K_B|K_L);
        unsigned expected=edge&(K_A|K_B|K_L);
        assert(fight_input_take(&q,K_DOWN,&state)==expected&&state==(expected?held:K_DOWN));
        assert(!fight_input_take(&q,K_DOWN,&state)&&state==K_DOWN);
    }
    {FightInput q={0};u16 held=0;
     fight_input_latch(&q,K_A|K_LEFT,K_A,K_A|K_B);
     fight_input_latch(&q,K_B|K_RIGHT,K_B,K_A|K_B);
     assert(fight_input_take(&q,0,&held)==K_B&&held==(K_B|K_RIGHT));
     fight_input_latch(&q,K_A,K_A,K_A|K_B);fight_input_clear(&q);
     assert(!fight_input_take(&q,0,&held)&&held==0);}
    puts("Arcade actual hit-stop and zero-step input replay, 1,048,576 latch combinations and no invented throw passed");
    printf("%d Arcade fresh-score, best-of-three, ladder, rematch, pause/resume and quit routes passed\n",cases);
}
'''

RENDER_PREFIX = r'''
#include "fsin.h"
#include "bortua3dcore.h"
 #include "bortua3dvisual.h"
#include "bortua_fit.h"
static u8 bzHeadStyle[2],bzHairStyle[2];
static Bz bzF[2];static BzCam bzCam;static u16 bzM[2][5][3];
typedef struct{s16 x,y,r,z;u8 who,ball;}BzSp;
static BzSp bzSp[2*BZ_NBALL];static u8 bzOrd[2*BZ_NBALL];static int bzNSp;
static int bzCamS,bzCamC,bzShake,bzShownT=-1;
static int bfShownHp[2]={-1,-1},bfShownTr[2]={-1,-1},bfShownW=-1;
static int draws,last_depth;
static struct{const char*nm;}bfF[2]={{"YOU"},{"BORAL"}};
static void bzBallDraw(int x,int y,int r,const u16*m){(void)y;(void)r;(void)m;assert(x<=last_depth);last_depth=x;draws++;}
static u16 canvas[SW*SH];static unsigned calls,pixels;
static void rect(int x,int y,int w,int h,u16 c){
    assert(w>=0&&h>=0&&x>=0&&y>=0&&x+w<=SW&&y+h<=SH);calls++;pixels+=(unsigned)(w*h);
    for(int yy=y;yy<y+h;yy++)for(int xx=x;xx<x+w;xx++)canvas[yy*SW+xx]=c;
}
#define fb canvas
static int cX0,cY0;static unsigned cW=SW,cH=SH;
#include "fontdata.h"
static signed char fAsc[128];static u8 fAscOk;
static int text(int,int,const char*,u16,int);
static void bfText(int x,int y,const char*s,u16 c,int sc){text(x,y,s,c,sc);}
#define BZ_HUDH 26
'''
RENDER_HELP = r'''
static int helpMode,helpRows;
static int menu(const char*t,const char*const*it,int n){assert(!strcmp(t,"PAUSED")&&n==3&&strstr(it[2],helpMode?"BALLZ":"ARCADE"));return 1;}
static void helpScreen(const char*t,const char*const*ln,int n){
    assert(n==12&&tw(t,1)<=212);
    for(int i=0;i<n;i++){
        const char *bar=strchr(ln[i],'|');
        if(bar){char key[24];size_t len=(size_t)(bar-ln[i]);assert(len<sizeof key);memcpy(key,ln[i],len);key[len]=0;assert(18+tw(key,1)<=102&&104+tw(bar+1,1)<=236);}
        else assert((ln[i][0]=='>'?14:18)+tw(ln[i]+(ln[i][0]=='>'),1)<=236);
        helpRows++;
    }
}
'''

RENDER_TEST = r'''
static void ordering(void){
    // Actual projection fills keys; far spheres must precede near spheres.
    int cases=0;
    for(int mode=0;mode<BC_N;mode++)for(int yaw=0;yaw<256;yaw+=16){
        Bz *a=&bzF[0],*b=&bzF[1];bzReset(a,-900,0,yaw);bzReset(b,900,0,(yaw+128)&255);a->body=0;b->body=2;
        bzCamUpdate(&bzCam,mode,a,b,1);bzCamS=fsin(bzCam.yaw);bzCamC=fcos(bzCam.yaw);bzNSp=0;bzAddBalls(0);bzAddBalls(1);
        assert(bzNSp==40);
        int expected_depth[2*BZ_NBALL],j=0;
        for(int w=0;w<2;w++){BzBall balls[BZ_NBALL];bzBalls(&bzF[w],balls);for(int i=0;i<BZ_NBALL;i++)if(balls[i].r>0){int sx,sy,inv;assert(bzProjI(&bzCam,bzCamS,bzCamC,balls[i].x,balls[i].y,balls[i].z,&sx,&sy,&inv));expected_depth[j]=inv>>5;bzSp[j].x=(s16)-(inv>>5);j++;}}
        draws=0;last_depth=0;bzDrawList();assert(draws==bzNSp);
        for(int n=1;n<bzNSp;n++)assert(expected_depth[bzOrd[n-1]]<=expected_depth[bzOrd[n]]);
        cases++;
    }
    printf("%d BALLZ camera/facing depth-order scenes passed\n",cases);
}
static void fitProjection(void){
    int cases=0;
    for(int body=0;body<3;body++)for(int yaw=0;yaw<256;yaw+=32){
        Bz *a=&bzF[0],*b=&bzF[1];bzReset(a,-900,0,yaw);bzReset(b,900,0,(yaw+128)&255);a->body=body;
        bzCamUpdate(&bzCam,BC_SIDE,a,b,1);bzCamS=fsin(bzCam.yaw);bzCamC=fcos(bzCam.yaw);
        bzHeadStyle[0]=bzHairStyle[0]=0;bzNSp=0;bzAddBalls(0);assert(bzNSp==20);
        BzSp plain[21];memcpy(plain,bzSp,20*sizeof *plain);Bz physics=*a;
        for(int head=0;head<4;head++)for(int hair=0;hair<6;hair++){
            bzHeadStyle[0]=head;bzHairStyle[0]=hair;bzNSp=0;bzAddBalls(0);
            assert(bzNSp==(hair==1?19:20)&&!memcmp(&physics,a,sizeof physics));
            assert(bzSp[0].x==plain[0].x&&bzSp[0].y==plain[0].y&&bzSp[0].z==plain[0].z);
            if(head==0)assert(bzSp[0].r==plain[0].r);
            if(head==1)assert(bzSp[0].r<=plain[0].r);
            if(head>=2)assert(bzSp[0].r>=plain[0].r);
            int skip=hair==1?1:0;
            assert(!memcmp(bzSp+2-skip,plain+2,18*sizeof *plain));cases++;
        }
    }
    bzHeadStyle[0]=bzHairStyle[0]=0;
    printf("%d BALLZ head/hair projections preserve all other geometry and combat state\n",cases);
}
static void fitFraming(void){
    int cases=0;
    bzNSp=0;bfFitFrame();assert(!bzNSp);
    for(int body=0;body<3;body++)for(int yaw=0;yaw<256;yaw+=8){
        Bz*a=&bzF[0];bzReset(a,0,0,yaw);a->body=body;
        bzCam=(BzCam){0,0,-3050,1350,54,178};
        bzCamS=fsin(bzCam.yaw);bzCamC=fcos(bzCam.yaw);
        Bz original=*a;
        for(int head=0;head<4;head++)for(int hair=0;hair<6;hair++){
            bzHeadStyle[0]=head;bzHairStyle[0]=hair;bzNSp=0;bzAddBalls(0);
            int count=bzNSp;assert(count==(hair==1?19:20));
            BzSp before[21];memcpy(before,bzSp,count*sizeof *before);
            bfFitFrame();assert(bzNSp==count&&!memcmp(&original,a,sizeof original));
            int left=240,right=0,top=160,bottom=0;
            for(int i=0;i<count;i++){
                BzSp*p=&bzSp[i];assert(p->r>=1&&p->r<=BZ_RMAX);
                assert(p->x-p->r>=8&&p->x+p->r<96&&p->y-p->r>=30&&p->y+p->r<143);
                assert(p->z==before[i].z&&p->who==before[i].who&&p->ball==before[i].ball);
                if(p->x-p->r<left)left=p->x-p->r;
                if(p->x+p->r>right)right=p->x+p->r;
                if(p->y-p->r<top)top=p->y-p->r;
                if(p->y+p->r>bottom)bottom=p->y+p->r;
            }
            assert(left+right>=101&&left+right<=107&&bottom>=134&&bottom<=137&&bottom-top>60);
            cases++;
        }
    }
    bzHeadStyle[0]=bzHairStyle[0]=0;
    printf("%d actual fighter preview projections framed inside panel across bodies, head/hair styles and 32 viewing angles\n",cases);
}
// Full-redraw reference from the previous release; independent of cache policy.
static int refShownT=-1;
static void referenceHud(int secs){
    for(int i=0;i<2;i++){const Bz*f=&bzF[i];int x=i?132:8,w=100,fill=f->hp*w/100,tr=f->trail*w/100;
        rect(x-2,9,w+4,10,RGB(1,1,2));rect(x-1,10,w+2,8,RGB(22,17,5));rect(x,11,w,6,RGB(5,2,4));
        if(tr>0){if(i)rect(x+w-tr,11,tr,6,RGB(24,3,3));else rect(x,11,tr,6,RGB(24,3,3));}
        int xx=i?x+w-fill:x;if(fill>0){rect(xx,11,fill,2,RGB(31,30,16));rect(xx,13,fill,2,RGB(31,25,4));rect(xx,15,fill,2,RGB(25,16,2));}
        for(int r=0;r<2;r++){int cx=i?x+w-5-r*10:x+5+r*10;rect(cx-3,21,7,4,RGB(1,1,2));rect(cx-2,22,5,2,r<f->wins?RGB(31,24,4):RGB(6,5,8));}}
    if(secs!=refShownT){rect(110,6,20,18,RGB(1,1,2));rect(111,7,18,16,RGB(6,3,10));char b[4];slNum(b,secs);text(120-tw(b,2)/2,8,b,secs<=5?RGB(31,8,6):WHITE,2);refShownT=secs;}
}
static void hud(void){
    static u16 expected[SW*SH],previous[SW*SH];int cases=0;
    memset(canvas,0x29,sizeof canvas);memcpy(previous,canvas,sizeof canvas);
    bfShownHp[0]=bfShownHp[1]=bzShownT=-1;
    for(int n=0;n<1000;n++){
        bzF[0].hp=100-n/11%101;bzF[1].hp=100-n/7%101;
        bzF[0].trail=bzF[0].hp+3>100?100:bzF[0].hp+3;bzF[1].trail=bzF[1].hp+5>100?100:bzF[1].hp+5;
        bzF[0].wins=n/121%3;bzF[1].wins=n/97%3;int secs=30-n/33%31;
        refShownT=-1;referenceHud(secs);memcpy(expected,canvas,sizeof canvas);memcpy(canvas,previous,sizeof canvas);
        bzHudBars(secs);if(memcmp(canvas,expected,sizeof canvas)){for(int p=0;p<SW*SH;p++)if(canvas[p]!=expected[p]){fprintf(stderr,"HUD n=%d at %d,%d got=%u want=%u\n",n,p%SW,p/SW,canvas[p],expected[p]);break;}abort();}memcpy(previous,canvas,sizeof canvas);cases++;
    }
    // Full HUD replacement after a pause/mode switch invalidates both cached bars.
    memset(canvas,0x55,sizeof canvas);bzHud(30);memcpy(expected,canvas,sizeof canvas);
    memset(canvas,0x55,sizeof canvas);bzHud(30);assert(!memcmp(canvas,expected,sizeof canvas));cases++;
    calls=pixels=0;for(int i=0;i<240;i++)bzHudBars(30);assert(!calls&&!pixels);
    calls=pixels=0;refShownT=30;for(int i=0;i<240;i++)referenceHud(30);
    printf("%d BALLZ HUD pixel comparisons; 240 unchanged frames: %u rectangle calls / %u rectangle pixel writes -> 0 / 0\n",cases,calls,pixels);
}
int main(void){ordering();fitProjection();fitFraming();hud();for(helpMode=0;helpMode<2;helpMode++)assert(!bfPause(helpMode));assert(helpRows==24);puts("24 mode-specific move-list rows fit the actual game font");return 0;}
'''

SPHERE_PREFIX = r'''
#include "bortua3dvisual.h"
static u16 fb[SW*SH],expected[SW*SH];
static int cX0,cY0;
static unsigned cW=SW,cH=SH;
static unsigned shadow_calls;
static void rect(int x,int y,int w,int h,u16 c){
    shadow_calls++;
    int x1=x+w,y1=y+h;
    if(x<cX0)x=cX0;if(y<cY0)y=cY0;
    if(x1>cX0+(int)cW)x1=cX0+(int)cW;
    if(y1>cY0+(int)cH)y1=cY0+(int)cH;
    for(int yy=y;yy<y1;yy++)for(int xx=x;xx<x1;xx++)fb[yy*SW+xx]=c;
}
'''
SPHERE_TEST = r'''
/* Independent scalar reference for the original three overlaid discs.
 * Check actual framebuffer bytes, including the untouched clip border.
 * The reference scans pixels, never uses the production width table. */
static void scalarDisc(int x,int y,int r,u16 col){
    if(r<1)r=1;if(r>BZ_RMAX)r=BZ_RMAX;
    for(int yy=cY0;yy<cY0+(int)cH;yy++)for(int xx=cX0;xx<cX0+(int)cW;xx++){
        int dx=xx-x,dy=yy-y;
        if(dy>=-r&&dy<=r&&dx*dx+dy*dy<=r*r+r)expected[yy*SW+xx]=col;
    }
}
static void oldBall(int x,int y,int r,const u16*m){
    if(r<=4){scalarDisc(x,y,r,m[1]);return;}
    if(r>BZ_RMAX)r=BZ_RMAX;
    scalarDisc(x,y,r,m[0]);scalarDisc(x-r/6,y-r/6,r*4/5,m[1]);
    if(r>=9)scalarDisc(x-r*2/5,y-r*2/5,r*2/5,m[2]);
}
static void shadowEquivalence(void){
    const int widths[]={2,6,22,54,91},heights[]={1,2,5,12,44,45,70};
    unsigned prior=0,actual=0;int cases=0;
    for(int clip=0;clip<3;clip++){
        cX0=clip==2?36:0;cY0=clip?26:0;cW=clip==2?168:SW;cH=clip==2?102:SH-cY0;
        for(unsigned a=0;a<sizeof widths/sizeof *widths;a++)for(unsigned b=0;b<sizeof heights/sizeof *heights;b++){
            int rx=widths[a],ry=heights[b];
            int xx[]={cX0-rx-1,cX0-rx,cX0,cX0+(int)cW/2,cX0+(int)cW,cX0+(int)cW+rx-1,cX0+(int)cW+rx};
            int yy[]={cY0-ry-1,cY0-ry,cY0,cY0+(int)cH/2,cY0+(int)cH,cY0+(int)cH+ry-1,cY0+(int)cH+ry};
            for(unsigned i=0;i<sizeof xx/sizeof *xx;i++)for(unsigned j=0;j<sizeof yy/sizeof *yy;j++){
                int sx=xx[i],sy=yy[j];memset(fb,0x65,sizeof fb);memcpy(expected,fb,sizeof fb);
                for(int dy=-ry;dy<=ry;dy++){
                    int y=sy+dy;if(y<cY0||y>=cY0+(int)cH)continue;
                    int v=ry*ry-dy*dy+(ry<=BZ_RMAX&&abs(dy)!=ry?ry:0),rad=0;
                    while((rad+1)*(rad+1)<=v)rad++;
                    int hw=rx*rad/ry;
                    for(int x=cX0;x<cX0+(int)cW;x++)if(abs(x-sx)<=hw)expected[y*SW+x]=RGB(1,2,6);
                }
                shadow_calls=0;bzShadowRows(sx,sy,rx,ry);assert(!memcmp(expected,fb,sizeof fb));
                assert(shadow_calls<=(unsigned)(2*ry+1));prior+=(unsigned)(2*ry+1);actual+=shadow_calls;cases++;
            }
        }
    }
    assert(actual<prior/2);
    printf("%d BALLZ shadow clip pixel comparisons; %u -> %u scanline draws\\n",cases,prior,actual);
}
int main(void){
    shadowEquivalence();
    static const u16 colors[]={123,456,789};
    int checks=0,empty=0;
    for(int clip=0;clip<3;clip++){
        cX0=clip==2?36:0;cY0=clip?26:0;cW=clip==2?168:SW;cH=clip==2?102:SH-cY0;
        for(int r=0;r<=52;r++){
            const int xx[]={cX0-r-1,cX0-r,cX0,cX0+r,cX0+(int)cW/2,cX0+(int)cW-r,cX0+(int)cW,cX0+(int)cW+r-1,cX0+(int)cW+r};
            const int yy[]={cY0-r-1,cY0-r,cY0,cY0+(int)cH/2,cY0+(int)cH,cY0+(int)cH+r};
            for(unsigned i=0;i<sizeof xx/sizeof *xx;i++)for(unsigned j=0;j<sizeof yy/sizeof *yy;j++){
                memset(fb,0x65,sizeof fb);memcpy(expected,fb,sizeof fb);
                oldBall(xx[i],yy[j],r,colors);bzBallDraw(xx[i],yy[j],r,colors);
                assert(!memcmp(fb,expected,sizeof fb));checks++;
                int written=0;for(int p=0;p<SW*SH;p++)written+=fb[p]!=0x6565;
                empty+=!written;
            }
        }
    }
    assert(empty>0);
    printf("%d BALLZ clipped sphere pixel comparisons; %d fully empty draws verified\\n",checks,empty);
    return 0;
}
'''
CIRCUIT_PREFIX = r'''
#include "rival_circuit.h"
#include "bortua_fit.h"
static BfFit bfFit;
static int edits;
static void bfFitEdit(void){edits++;bfFitStep(&bfFit,BFF_BUILD,1);}
static const struct {const char*nm;} bfLadder[9]={{"R0"},{"R1"},{"R2"},{"R3"},{"R4"},{"R5"},{"R6"},{"R7"},{"R8"}};
static int menus[48],nmenu,at,results[12],nresult,resultAt,chosenMode,chosenCard,expectedRival[12],expectedRule,expectedRules[12],scouts;
static char expectedSummary[32];
static int menu(const char*t,const char*const*items,int n){
    assert(at<nmenu&&items&&n>0);
    int c=menus[at++];assert(c>=-1&&c<n);
    if(!strncmp(t,"BOUT",4)){assert(n==3);assert(!strcmp(items[1],"SCOUTING REPORT"));
        if(expectedRule<0){assert(resultAt<nresult);assert(!!strstr(items[0],"25 HP")== (expectedRules[resultAt]==BF_RULE_COMEBACK));}}
    if(expectedSummary[0]&&!strncmp(t,"CIRCUIT ",8)&&!strcmp(items[0],"RUN IT BACK"))assert(!strcmp(t,expectedSummary));
    return c;
}
static void helpScreen(const char*t,const char*const*l,int n){assert(!strcmp(t,"RIVAL SCOUT")&&n==5&&l[0]);scouts++;}
static int trial(int mode,int rival,int rule){
    assert(resultAt<nresult);
    assert(mode==chosenMode&&rival==expectedRival[resultAt]&&rule==(expectedRule<0?expectedRules[resultAt]:expectedRule));
    return results[resultAt++];
}
static int bfRun(int rival,int rule){return trial(0,rival,rule);}
static int bz3dRun(int rival,int rule){return trial(1,rival,rule);}
'''
CIRCUIT_TEST = r'''
static void setup(const int*keys,int nk,const int*outcomes,int nr){
    memcpy(menus,keys,nk*sizeof *keys);nmenu=nk;at=0;
    memcpy(results,outcomes,nr*sizeof *outcomes);nresult=nr;resultAt=scouts=0;
}
int main(void){
    int routes=0;
    static const int lengths[]={3,3,3,5,9};
    for(int mode=0;mode<2;mode++)for(int card=0;card<BF_CIRCUITS;card++)for(int mask=0;mask<(1<<lengths[card]);mask++){
        chosenMode=mode;chosenCard=card;expectedRule=-1;
        BfCircuit c;assert(bfCircuitStart(&c,card));int seen=0,wins=0,score[BF_CIRCUIT_MAX];
        int length=lengths[card];assert(bfCircuitLength(&c)==length&&bfCircuitTarget(&c)==length/2+1);
        for(int i=0;i<length;i++){
            int rival=bfCircuitRival(&c);assert(rival>=0&&rival<9&&!(seen&(1<<rival)));seen|=1<<rival;
            expectedRival[i]=rival;score[i]=(mask>>i)&1;
            int rule=card==3&&i==4?BF_RULE_COMEBACK:BF_RULE_CIRCUIT;
            expectedRules[i]=rule;assert(bfCircuitRule(&c)==rule);
            assert(bfRoundsNeeded(rival,rule)==1&&bfStartingHealth(rival,rule)==(rule==BF_RULE_COMEBACK?25:100));
            BfCircuit old=c;assert(!bfCircuitResult(&c,-1)&&!memcmp(&old,&c,sizeof c));
            assert(bfCircuitResult(&c,score[i]));wins+=score[i];
        }
        assert(c.wins==wins&&c.bout==length&&bfCircuitRival(&c)<0&&!bfCircuitResult(&c,1));
        if(card==4)assert(seen==511);
        snprintf(expectedSummary,sizeof expectedSummary,"CIRCUIT %s %d/%d",wins==length?"SWEEP":wins>length/2?"WON":"LOST",wins,length);
        int keys[16]={5,mode,card,1};for(int i=0;i<length;i++)keys[4+i]=0;keys[4+length]=2;
        setup(keys,5+length,score,length);assert(bfModePick()==0&&at==nmenu&&resultAt==nresult&&scouts==1);routes++;
    }
    assert(routes==1136);expectedSummary[0]=0;
    // Cancelled bout does not consume its rival; leaving confirmation can resume.
    chosenMode=0;expectedRule=BF_RULE_CIRCUIT;expectedRival[0]=expectedRival[1]=0;expectedRival[2]=1;expectedRival[3]=2;
    {int keys[]={5,0,0,0,0,0,0,0,2},scores[]={-1,1,1,0};
     setup(keys,9,scores,4);assert(!bfModePick()&&at==nmenu&&resultAt==4);routes++;}
    // Comeback uses a one-round 25 HP rule without changing ladder rules.
    for(int mode=0;mode<2;mode++)for(int rival=0;rival<9;rival++){
        chosenMode=mode;expectedRule=BF_RULE_COMEBACK;expectedRival[0]=rival;
        int keys[]={4,mode,rival,2},scores[]={1};setup(keys,4,scores,1);
        assert(!bfModePick()&&at==nmenu&&resultAt==1);
        assert(bfStartingHealth(rival,BF_RULE_COMEBACK)==25&&bfRoundsNeeded(rival,BF_RULE_COMEBACK)==1);
        routes++;
    }
    assert(bfStartingHealth(-1,BF_RULE_PRACTICE)==100&&bfRoundsNeeded(-1,BF_RULE_PRACTICE)==2);
    {int keys[]={6,-1},score[]={0};edits=0;
     setup(keys,2,score,0);assert(!bfModePick()&&at==nmenu&&edits==1&&!bfFit.v[BFF_BUILD]);routes++;}
    printf("%d native circuit, scout, cancellation and comeback menu routes passed\n",routes);
}
'''

FIT_PREFIX = r'''
#include "bortua_fit.h"
enum { BFB_STANDARD,BFB_HEAVY,BFB_SLIM,BFS_FLAT=0,BFS_ROUND,BFS_BIG };
enum { LK_SEX,LK_WEIGHT,LK_BUTT,LK_BUTTW,LK_TOPSTY,LK_BOTSTY,LK_N };
enum { AG_BABY,AG_CHILD,AG_TEEN,AG_ADULT,AG_ELDER,SX_FEMALE=1,BUTT_OFF=9 };
static u8 look[LK_N],stage=AG_ADULT,sUnlock,bfMayMoon;
static char hhPName[12]="SOURCE";
static u16 base[8]={0,RGB(20,12,9),0,0,0,RGB(10,11,12),RGB(13,14,15),RGB(16,17,18)};
static void setColors(void){}
static int slideEffS(int n){return n;}
static int slidePos(int n){return n;}
typedef struct {int body,butt,shown;u8 adult,pw,sp,d;u16 pal[16],botc;const char*nm;} Bf;
static Bf bfF[2];static BfFit bfFit;
static u16 tiles[2048],canvas[SW*SH],REG_DISPCNT=0x0403;
#define OBJ_VRAM tiles
#define GOLD RGB(31,26,6)
static int keys[64],keyAt,keyN,frames,decoded,preview3d,previewAngles,cleanup,flushed;
static u16 keyNow(void){assert(keyAt<keyN);return keys[keyAt++];}
static void vsync(void){}
static void uiPresent(void){assert(bfFitValid(&bfFit));frames++;}
static void clipAll(void){}
static void objHideAll(void){}
static void zoomOff(void){}
static void hhSlotsFree(void){cleanup++;}
static void hhExtraDone(void){cleanup++;}
static void keyFlush(void){flushed++;}
static void rect(int x,int y,int w,int h,u16 c){
    assert(x>=0&&y>=0&&w>=0&&h>=0&&x+w<=SW&&y+h<=SH);
    for(int j=y;j<y+h;j++)for(int i=x;i<x+w;i++)canvas[j*SW+i]=c;
}
static void text(int x,int y,const char*s,u16 c,int scale){(void)c;assert(x>=0&&x+strlen(s)*3*scale<=SW&&y>=0&&y+7*scale<=SH);}
static void bfReset(Bf*p,int x,int face){(void)x;(void)face;assert(p==bfF&&p->shown==-1);}
static void bfTiles(int i){assert(i==0);for(int j=0;j<2048;j++)tiles[j]=(u16)0x6630;decoded++;}
static void bfFitPreview3D(int angle){assert(angle>=0&&angle<256&&!(angle&63));preview3d++;previewAngles|=1<<(angle/64);}
'''
FIT_TEST = r'''
static void drive(const int*k,int n){
    memcpy(keys,k,n*sizeof *keys);keyAt=frames=decoded=preview3d=previewAngles=cleanup=flushed=0;keyN=n;
    u8 old[LK_N];memcpy(old,look,sizeof old);
    bfFitEdit();
    assert(keyAt==keyN&&frames>0&&cleanup==2&&flushed==1&&REG_DISPCNT==0x0403&&!memcmp(old,look,sizeof old));
}
int main(void){
    bfFitClear(&bfFit);look[LK_WEIGHT]=2;look[LK_BUTT]=6;
    bfSetYou(&bfF[0]);Bf original=bfF[0];
    assert(original.body==BFB_HEAVY&&original.butt==BFS_BIG&&original.pal[3]==base[1]);
    int cases=0;
    for(int field=0;field<BFF_N;field++){
        BfFit f={0};
        for(int v=0;v<bfFitCount[field];v++){
            f.v[field]=(u8)v;bfFit=f;bfSetYou(&bfF[0]);Bf*b=&bfF[0];
            assert(b->pw==original.pw&&b->sp==original.sp&&b->d==original.d&&b->adult==original.adult);
            if(field==BFF_BUILD&&v)assert(b->body==v-1);
            if(field==BFF_SEAT&&v)assert(b->butt==v-1);
            if(field==BFF_SKIN&&v)assert(b->pal[3]==bfFitSkin[v-1]);
            if(field==BFF_TOP&&v)assert(b->pal[6]==bfFitColor[v-1]);
            if(field==BFF_BOTTOM&&v)assert(b->pal[9]==bfFitColor[v-1]&&b->botc==b->pal[9]);
            if(field==BFF_TRIM&&v)assert(b->pal[14]==bfFitColor[v-1]);
            if(field==BFF_SHOE&&v)assert(b->pal[13]==bfFitColor[v-1]);
            assert(bfFitName(&f,field)[0]);cases++;
        }
        bfFitClear(&f);bfFitStep(&f,field,-1);assert(f.v[field]==bfFitCount[field]-1);
        bfFitStep(&f,field,1);assert(f.v[field]==0);
    }
    /* Existing skin-colored clothing modes must follow custom skin;
       explicit gear overrides win, and child restrictions stay intact. */
    int paletteCases=0;
    for(int age=AG_CHILD;age<=AG_ELDER;age++)for(int tone=0;tone<7;tone++)
    for(int top=0;top<2;top++)for(int bottom=0;bottom<2;bottom++){
        stage=(u8)age;look[LK_TOPSTY]=4;look[LK_BOTSTY]=3;
        bfFitClear(&bfFit);bfFit.v[BFF_SKIN]=(u8)tone;
        bfFit.v[BFF_TOP]=(u8)top;bfFit.v[BFF_BOTTOM]=(u8)bottom;bfSetYou(bfF);
        u16 skin=tone?bfFitSkin[tone-1]:base[1];
        assert(bfF[0].pal[3]==skin);
        assert(bfF[0].pal[6]==(top?bfFitColor[0]:age>=AG_ADULT?skin:base[6]));
        assert(bfF[0].pal[9]==(bottom?bfFitColor[0]:age>=AG_ADULT?skin:base[7]));
        assert(bfF[0].botc==bfF[0].pal[9]);paletteCases++;
    }
    stage=AG_ADULT;look[LK_TOPSTY]=look[LK_BOTSTY]=0;
    printf("%d custom skin, clothing and age combinations preserved palette continuity\n",paletteCases);
    stage=AG_CHILD;bfFitClear(&bfFit);bfFit.v[BFF_SEAT]=3;bfSetYou(bfF);
    assert(bfF[0].butt==BFS_FLAT&&!bfF[0].adult);stage=AG_ADULT;
    bfFitClear(&bfFit);bfSetYou(bfF);memset(canvas,0,sizeof canvas);bfFitPreview2D();
    assert(canvas[14*SW+20]==0&&canvas[14*SW+21]==bfF[0].pal[3]&&canvas[14*SW+22]==bfF[0].pal[6]);
    {int k[]={0,K_RIGHT,0,K_DOWN,0,K_RIGHT,0,K_START,0,K_R,0,K_RIGHT,0,K_A};
     drive(k,sizeof k/sizeof *k);assert(decoded>0&&preview3d>0&&bfFit.v[BFF_BUILD]==1&&bfFit.v[BFF_SEAT]==1&&bfFit.v[BFF_BOTTOM]==1);}
    BfFit applied=bfFit;
    {int k[]={0,K_START,0,K_START,0,K_START,0,K_START,0,K_START,0,K_B};
     drive(k,sizeof k/sizeof *k);assert(decoded>0&&previewAngles==15&&!memcmp(&bfFit,&applied,sizeof bfFit));}
    {int k[]={0,K_RIGHT,0,K_B};drive(k,4);assert(!memcmp(&bfFit,&applied,sizeof bfFit));}
    {int k[]={0,K_SEL,0,K_A};drive(k,4);for(int i=0;i<BFF_N;i++)assert(!bfFit.v[i]);}
    for(int i=0;i<4;i++)assert(bfFitHeadRadius(190,i)>0);
    assert(!bfFitHairRadius(135,1)&&bfFitHairRadius(135,3)>135);
    printf("%d actual fighter appearance options, palette and 2D preview pixels, apply/cancel/reset, source and combat isolation passed\n",cases);
}
'''

with tempfile.TemporaryDirectory(prefix='bortua-expansion-') as td:
    td = Path(td)
    feel = (ROOT / 'source/feel.h').read_text()
    a = feel.index('static const short sinQ')
    b = feel.index('\n', feel.index('static inline int fcos', a))
    (td / 'fsin.h').write_text(feel[a:b] + '\n')
    units = {
        'fit': COMMON + FIT_PREFIX + ''.join(fn(ARCADE,n) for n in ('bfMul','bfLift','bfRamp','bfPalMake','bfSetYou')) + fn(BALLZ,'bfFitPreview2D') + fn(BALLZ,'bfFitEdit') + FIT_TEST,
        'circuit': COMMON + CIRCUIT_PREFIX + ''.join(fn(BALLZ,n) for n in ('bfPlayTrial','bfScout','bfPracticePick','bfCircuitPick','bfModePick')) + CIRCUIT_TEST,
        'ai': COMMON.replace('static int rnd8(void){return 255;}', 'static unsigned ai_random_calls;static int rnd8(void){ai_random_calls++;return 255;}') + AI_PREFIX + ARCADE[ARCADE.index('enum { MV_'):ARCADE.index('static int bfReach')] + re.search(r'^enum \{ FS_[^\n]*', ARCADE, re.M).group() + '\n' + ''.join(fn(ARCADE,n) for n in ('bfReach','bfDist','bfFree','bfAi')) + AI_TEST,
        'arcade': COMMON + ARCADE_PREFIX + re.search(r'^static const u16 bfKon[^\n]*', ARCADE, re.M).group() + '\n' + fn(ARCADE, 'bfPause') + fn(ARCADE, 'bfMatch') + ARCADE_TEST,
        'sphere': COMMON + SPHERE_PREFIX + fn(BALLZ_CORE, 'bzSqrt') + fn(BALLZ, 'bzShadowRows') + fn(MAIN.replace('IWRAM_ARM ', ''), 'discLut') + fn(BALLZ, 'bzDisc') + fn(BALLZ, 'bzBallDraw') + SPHERE_TEST,
        'render': COMMON + RENDER_PREFIX + ''.join(fn(MAIN.replace('IWRAM_THUMB __attribute__((noclone)) ', ''), n) for n in ('fIdx','fCode','fNext','tw','text')) + fn(BALLZ, 'bzAddBalls') + fn(BALLZ, 'bfFitFrame') + fn(BALLZ, 'bzDrawList') + fn(BALLZ, 'bzBar') + fn(BALLZ, 'bzHudBars') + fn(BALLZ, 'bzHud') + RENDER_HELP + fn(ARCADE, 'bfPause') + RENDER_TEST,
    }
    for name in sys.argv[1:] or units:
        code = units[name]
        src = td / (name + '.c')
        exe = td / name
        src.write_text(code)
        subprocess.run(['cc', '-std=c11', '-O1', '-g', '-Wall', '-Wextra', '-Wno-unused-function', '-Wno-unused-variable', '-Wno-unused-parameter', '-Wno-misleading-indentation', '-fsanitize=address,undefined', '-fno-sanitize-recover=all', *shlex.split(os.environ.get('BORE_HOST_SANITIZER_FLAGS', '')), '-I' + str(td), '-I' + str(ROOT / 'source'), str(src), '-o', str(exe)], check=True)
        subprocess.run([str(exe)], check=True, env=dict(os.environ, ASAN_OPTIONS='detect_leaks=0'))
