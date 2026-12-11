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
ARCADE_PREFIX = r'''
#define BF_HUDH 30
#define BF_BAN0 40
#define BF_BAN1 90
#define BFA_RINGL 29
#define BFA_RINGR 210
#define TICKS_FRAME 1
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
static int round_count,frames,live_steps,script[3],pause_mode,pause_used,menu_calls;
static void vsync(void){assert(++frames<5000);R_TM2D++;}
static u16 keyNow(void){if(pause_mode&&!pause_used&&bfLive&&live_steps==2){pause_used=1;return K_START;}return 0;}
static void bfReset(Bf*f,int x,int face){f->x=x*256;f->y=0;f->face=face;f->hp=f->trail=100;f->st=FS_IDLE;f->popped=0;if(f==bfF){round_count++;live_steps=0;}}
static void bfStep(Bf*f,Bf*o,u16 k,u16 pr){(void)o;(void)k;(void)pr;if(f==bfF&&bfLive&&++live_steps>=6){int winner=script[round_count-1];bfF[1-winner].hp=0;bfF[1-winner].st=FS_KO;}}
static int bfFree(const Bf*f){return f->st==FS_IDLE;}
static u16 bfAi(Bf*f,Bf*o){(void)f;(void)o;return 0;}
static int bfDist(void){return 80;}
static int bfMoonRoll(void){return 0;}
static void bfTauntGo(Bf*f){(void)f;abort();}
static void bfFxTiles(void){}
static void bfWtfTiles(void){}
static void bfArRows(int a,int b){(void)a;(void)b;}
static void bfHud(int t){bfShownT=t;}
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
    int got=bfMatch(0),winner=outcome%2,rounds=outcome<2?2:3;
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
    assert(bfMatch(0)==-1&&pause_used&&menu_calls==1&&round_count==1);cases++;
    printf("%d Arcade fresh-score, best-of-three, ladder, rematch, pause/resume and quit routes passed\n",cases);
}
'''

RENDER_PREFIX = r'''
#include "fsin.h"
#include "bortua3dcore.h"
#include "bortua3dvisual.h"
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
int main(void){ordering();hud();for(helpMode=0;helpMode<2;helpMode++)assert(!bfPause(helpMode));assert(helpRows==24);puts("24 mode-specific move-list rows fit the actual game font");return 0;}
'''

with tempfile.TemporaryDirectory(prefix='bortua-expansion-') as td:
    td = Path(td)
    feel = (ROOT / 'source/feel.h').read_text()
    a = feel.index('static const short sinQ')
    b = feel.index('\n', feel.index('static inline int fcos', a))
    (td / 'fsin.h').write_text(feel[a:b] + '\n')
    units = {
        'arcade': COMMON + ARCADE_PREFIX + re.search(r'^static const u16 bfKon[^\n]*', ARCADE, re.M).group() + '\n' + fn(ARCADE, 'bfPause') + fn(ARCADE, 'bfMatch') + ARCADE_TEST,
        'render': COMMON + RENDER_PREFIX + ''.join(fn(MAIN.replace('IWRAM_THUMB __attribute__((noclone)) ', ''), n) for n in ('fIdx','fCode','fNext','tw','text')) + fn(BALLZ, 'bzAddBalls') + fn(BALLZ, 'bzDrawList') + fn(BALLZ, 'bzBar') + fn(BALLZ, 'bzHudBars') + fn(BALLZ, 'bzHud') + RENDER_HELP + fn(ARCADE, 'bfPause') + RENDER_TEST,
    }
    for name in sys.argv[1:] or units:
        code = units[name]
        src = td / (name + '.c')
        exe = td / name
        src.write_text(code)
        subprocess.run(['cc', '-std=c11', '-O1', '-g', '-Wall', '-Wextra', '-Wno-unused-function', '-Wno-unused-variable', '-Wno-unused-parameter', '-Wno-misleading-indentation', '-fsanitize=address,undefined', '-fno-sanitize-recover=all', *shlex.split(os.environ.get('BORE_HOST_SANITIZER_FLAGS', '')), '-I' + str(td), '-I' + str(ROOT / 'source'), str(src), '-o', str(exe)], check=True)
        subprocess.run([str(exe)], check=True, env=dict(os.environ, ASAN_OPTIONS='detect_leaks=0'))
