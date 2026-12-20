#!/usr/bin/env python3
"""Exercise the complete production BOREagotchi header with host UI/input boundaries.

Checks the eight games and their rewards/cancellation, every pet art form,
legacy save bytes, removed-pack suspension, and exact LCD pixels versus the
scalar full-grid renderer. Draw counts are work measurements, not GBA FPS.
"""
from pathlib import Path
import os
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]

HARNESS = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32;
#define EWRAM_BSS
#define XPF
#define GO_OFF 7502
#define BD_OFF 7552
#define XP_GOTCHI 4
#define SW 240
#define SH 160
#define RGB(r,g,b) ((u16)((r)|((g)<<5)|((b)<<10)))
#define WHITE RGB(31,31,31)
#define GOLD RGB(31,26,6)
#define DIMC RGB(18,22,28)
enum {LK_SHAPE,LK_HSTYLE,LK_HAT,LK_EYES,LK_GLASS,LK_MOUTH,LK_SHOE,LK_N};
static u8 look[LK_N];
static u16 partKeys[32];static int partAt,partCount;
enum { K_A=1, K_B=2, K_SEL=4, K_START=8, K_RIGHT=16, K_LEFT=32, K_UP=64, K_DOWN=128, K_R=256 };
enum { SFX_TICK, SFX_STICK, SFX_BONK, SFX_MUNCH, SFX_FLUSH, V_yahoo, QE_GOTCHI };
enum { GA_FEED, GA_SNACK, GA_PLAY, GA_CLEAN, GA_MED, GA_SCOLD, GA_LIGHT, GA_N };
typedef struct { u8 data[20]; int n; } SlW;
static u8 SRAM_BASE[8192], goStage;
static u16 REG_DISPCNT, fb[SW*SH];
static const char *lnote;
static int lnoteT, installed=1, night, frames, full_copies, partial_copies, menu_choice;
static int events[GA_N], voices, sounds, saw_loss, saw_egg, menu_calls;
static u8 random_byte;
static uint64_t rect_calls, pixel_writes, copied_bytes;
enum { DR_IDLE, DR_WHICH, DR_COPY, DR_BEAT, DR_STAR, DR_FIRE, DR_HOP, DR_TRAIL, DR_DASH, DR_HELD_A, DR_REPLACE, DR_STATS, DR_PARTS };
static int driver, win_mask, cancel_phase;
static u16 cancel_key, last_key;
static u8 which_sent[5];
static unsigned hop_sent;
static int trail_guided,trail_hints;
static const char*const trail_solution[5]={"RRRDDRRR","DRRUURRDDRRUU","LUULLDDDUUURRRRRRDDR","RRUULLLRRRRDDDRRRLUURU","UULRRRDDDLLULLDLLLRUUUL"};
static const int trail_loss[5]={1,0,0,0,0};
static const u16 trail_key[4]={K_LEFT,K_RIGHT,K_UP,K_DOWN};
static int trail_dir(char c){return c=='L'?0:c=='R'?1:c=='U'?2:3;}
static u8 rnd8(void);
static int xpHave(int p), simIsNight(void), isqrtI(int n);
static void rect(int x,int y,int w,int h,u16 c), disc(int x,int y,int r,u16 c);
static void s2rr(int x,int y,int w,int h,u16 c);
static void box(int x,int y,int w,int h){rect(x,y,w,h,RGB(2,3,6));}
static int text(int x,int y,const char *s,u16 c,int scale), tw(const char *s,int scale);
static char *slCat(char *out,const char *s), *slNum(char *out,int n);
static u16 keyNow(void);
static void vsync(void), uiPresent(void), uiPresentRect(int x0,int y0,int x1,int y1);
static void sfxPlay(int id), voxPlay(int id), stQEvent(int event,int value), objHideAll(void);
static int menu(const char *title,const char *const *items,int count);
static void slwPut(SlW *w,u8 value);
#include "source/gotchi.h"

static int starts(const char *s,const char *prefix){ return s&&!strncmp(s,prefix,strlen(prefix)); }
static int feedback(void){
    return starts(goMa,"YES!")||starts(goMa,"NOPE")||starts(goMa,"PATTERN PERFECT")||
           starts(goMa,"PATTERN MISSED")||starts(goMa,"RIGHT ON THE BEAT")||
           starts(goMa,"JUST MISSED")||starts(goMa,"TIME IS UP")||starts(goMa,"STAR CAUGHT")||starts(goMa,"STAR MISSED")||starts(goMa,"ALL NINE AGLOW")||starts(goMa,"OUT OF FLIPS")||starts(goMa,"OVER THE MOON")||starts(goMa,"MIND THE ROCK")||starts(goMa,"ALL FRUIT COLLECTED")||starts(goMa,"OUT OF STEPS")||starts(goMa,"GATES CLEARED")||starts(goMa,"GATE HIT");
}
static u16 keyNow(void){
    assert(frames<5000); u16 key=0;
    if(driver==DR_PARTS){assert(partAt<partCount);return partKeys[partAt++];}
    if(driver==DR_HELD_A) key=K_A;
    else if(driver==DR_REPLACE) key=saw_egg?K_B:0;
    else if(driver==DR_STATS) key=frames?K_START:0;
    else if(cancel_phase&&frames>=2&&
            (cancel_phase==1||(cancel_phase==2&&feedback())||(cancel_phase==3&&starts(goMa,"LEFT OR RIGHT")))) key=cancel_key;
    else if(driver==DR_WHICH&&starts(goMa,"WHICH WAY?")){
        int round=0; assert(goMb&&sscanf(goMb,"ROUND %d",&round)==1&&round>=1&&round<=5);
        if(!which_sent[round-1]){ which_sent[round-1]=1; key=(win_mask&(1<<(round-1)))?K_LEFT:K_RIGHT; }
    } else if(driver==DR_COPY&&starts(goMa,"LEFT OR RIGHT")){
        int turn=0,len=0; assert(goMb&&sscanf(goMb,"TURN %d OF %d",&turn,&len)==2&&len>=2&&len<=6);
        if(!last_key) key=(win_mask&(1<<(len-2)))?K_LEFT:K_RIGHT;
    } else if(driver==DR_BEAT&&starts(goMa,"HEARTBEAT")){
        int round=0; assert(goMb&&sscanf(goMb,"ROUND %d",&round)==1&&round>=1&&round<=5);
        u32 inside=goDot[3]&~goDot[4], marker=goDot[7]&~goDot[4];
        if(!(win_mask&(1<<(round-1)))||(marker&inside)) key=K_A;
    }
    if(driver==DR_STAR&&starts(goMa,"STAR CATCH")&&!key){
        int round=0;assert(goMb&&sscanf(goMb,"ROUND %d",&round)==1&&round>=1&&round<=5);
        int star=-1,basket=-1;
        for(int y=1;y<=13;y++)if(goDot[y]&&(goDot[y]&(goDot[y]>>1))){
            for(int x=2;x<=29;x++)if(goDot[y]==(7u<<(x-1)))star=x;
        }
        for(int x=2;x<=29;x++)if(goDot[15]==(31u<<(x-2)))basket=x;
        assert(star>=2&&basket>=2);
        int dest=(win_mask&(1<<(round-1)))?star:star<=15?29:2;
        if(dest<basket)key=K_LEFT;else if(dest>basket)key=K_RIGHT;
    }
    if(driver==DR_FIRE&&starts(goMa,"FIREFLY FLIP")&&!key&&!last_key){
        int round=0,flips=0,need=0,cursor=-1;unsigned lights=0;
        assert(goMb&&sscanf(goMb,"R%d FLIPS %d NEED %d",&round,&flips,&need)==3&&round>=1&&round<=5);
        for(int i=0;i<9;i++){
            int x=2+(i%3)*10,y=(i/3)*5;
            if(((goDot[y+2]>>(x+1))&31u)==31u)lights|=1u<<i;
            if(((goDot[y]>>x)&99u)==99u)cursor=i;
        }
        assert(cursor>=0);
        unsigned rem=0;
        while(rem<512&&gf_lights(rem)!=lights)rem++;
        assert(rem<512&&gf_min(rem)==need);
        int target=(win_mask&(1<<(round-1)))?gf_hint(rem,flips):0;
        assert(target>=0&&target<9);
        if(cursor%3>target%3)key=K_LEFT;
        else if(cursor%3<target%3)key=K_RIGHT;
        else if(cursor/3>target/3)key=K_UP;
        else if(cursor/3<target/3)key=K_DOWN;
        else key=K_A;
    }
    if(driver==DR_HOP&&starts(goMa,"MOON HOP")&&!key){
        int round=0;assert(goMb&&sscanf(goMb,"ROUND %d",&round)==1&&round>=1&&round<=5);
        unsigned bit=1u<<(round-1),width=round>=4?3:2,rock=((1u<<width)-1u)<<10;
        if((win_mask&bit)&&!(hop_sent&bit)&&(goDot[13]&(7u<<10))==rock){
            hop_sent|=bit;key=K_A;
        }
    }
    if(driver==DR_TRAIL&&starts(goMa,"FRUIT TRAIL")&&!key&&!last_key){
        int round=0,steps=0,need=0;assert(goMb&&sscanf(goMb,"R%d STEPS %d NEED %d",&round,&steps,&need)==3&&round>=1&&round<=5);
        int r=round-1;const GtLevel*l=&gtLevels[r];int used=l->limit-steps,winning=(win_mask>>r)&1;
        assert(used>=0&&used<l->limit);
        int pos=-1;u32 left=0;
        for(int i=0;i<32;i++){
            int x=(i&7)*4,y=(i>>3)*4;unsigned shape=0;
            for(int j=0;j<4;j++)shape|=((goDot[y+j]>>x)&15u)<<(j*4);
            if(shape==0x7d57u)pos=i;
            if(shape==0x0272u)left|=1u<<i;
        }
        assert(pos>=0);
        GtRun check={0};check.pos=(u8)pos;check.left=left;check.used=(u8)used;
        assert(gt_distance(r,&check)==need);
        if(trail_guided){
            static const char*const dirs[]={"FRUIT TRAIL  GO LEFT","FRUIT TRAIL  GO RIGHT","FRUIT TRAIL  GO UP","FRUIT TRAIL  GO DOWN"};
            assert(need>0&&need<=steps);
            int shown=-1;for(int i=0;i<4;i++)if(!strcmp(goMa,dirs[i]))shown=i;
            if(shown>=0){assert(shown==gt_hint(r,&check));key=trail_key[shown];trail_hints++;}
            else key=K_R;
        }else{
            gt_reset(l,&check);
            for(int i=0;i<used;i++)assert(gt_move(l,&check,winning?trail_dir(trail_solution[r][i]):trail_loss[r]^(i&1)));
            assert(pos==check.pos&&left==check.left);
            key=trail_key[winning?trail_dir(trail_solution[r][used]):trail_loss[r]^(used&1)];
        }
    }
    if(driver==DR_DASH&&starts(goMa,"LANTERN DASH")&&!key&&!last_key){
        int round=0;assert(goMb&&sscanf(goMb,"ROUND %d",&round)==1&&round>=1&&round<=5);
        int lane=-1,safe=-1;
        for(int i=0;i<3;i++)if((goDot[15]>>(4+10*i)&7u)==7u)lane=i;
        for(int y=3;y<=12;y++){
            int mask=0;
            for(int i=0;i<3;i++)if((goDot[y]>>(2+10*i)&127u)==127u)mask|=1<<i;
            if(mask==3||mask==5||mask==6){safe=mask==6?0:mask==5?1:2;break;}
        }
        assert(lane>=0&&safe>=0);
        int target=(win_mask&(1<<(round-1)))?safe:(safe+1)%3;
        if(target<lane)key=K_LEFT;else if(target>lane)key=K_RIGHT;
    }
    last_key=key; return key;
}
static void capture(void){
    if(starts(goMa,"IT WENT BACK TO ITS HOME PLANET")) saw_loss=1;
    if(saw_loss&&starts(goMa,"A NEW EGG")){
        assert(go.stage==GS_EGG&&(go.fl&GF_ON)&&goLcdValid);
        u32 dots=0; for(int y=0;y<16;y++) dots|=goDot[y]; assert(dots);
        saw_egg=1;
    }
}
static void vsync(void){ frames++; }
static void uiPresent(void){ full_copies++; copied_bytes+=SW*SH*2; capture(); vsync(); }
static void uiPresentRect(int x0,int y0,int x1,int y1){
    assert(x0>=0&&x1<=SW&&y0>=0&&y1<=SH&&x1>x0&&y1>y0);
    partial_copies++; copied_bytes+=(uint64_t)(x1-x0)*(y1-y0)*2; capture(); vsync();
}
static void rect(int x,int y,int w,int h,u16 c){
    rect_calls++;
    for(int yy=y;yy<y+h;yy++) for(int xx=x;xx<x+w;xx++)
        if(xx>=0&&xx<SW&&yy>=0&&yy<SH){ fb[yy*SW+xx]=c; pixel_writes++; }
}
static void disc(int x,int y,int r,u16 c){
    for(int yy=-r;yy<=r;yy++) for(int xx=-r;xx<=r;xx++) if(xx*xx+yy*yy<=r*r) rect(x+xx,y+yy,1,1,c);
}
static void s2rr(int x,int y,int w,int h,u16 c){ rect(x,y,w,h,c); }
static int tw(const char *s,int scale){ return (int)strlen(s)*4*scale; }
static int text(int x,int y,const char *s,u16 c,int scale){ rect(x,y,tw(s,scale),5*scale,c); return x+tw(s,scale); }
static int isqrtI(int n){ int r=0; while((r+1)*(r+1)<=n) r++; return r; }
static char *slCat(char *out,const char *s){ while((*out=*s++)) out++; return out; }
static char *slNum(char *out,int n){ return out+sprintf(out,"%d",n); }
static u8 rnd8(void){ return random_byte; }
static int xpHave(int p){ assert(p==XP_GOTCHI); return installed; }
static int simIsNight(void){ return night; }
static void sfxPlay(int id){ (void)id; sounds++; }
static void voxPlay(int id){ assert(id==V_yahoo); voices++; }
static void stQEvent(int event,int value){ assert(event==QE_GOTCHI&&value>=0&&value<GA_N); events[value]++; }
static void objHideAll(void){}
static int menu(const char *title,const char *const *items,int count){
    menu_calls++;
    if(!strcmp(title,"PLAY")){
        assert(count==8&&!strcmp(items[0],"WHICH WAY?")&&!strcmp(items[1],"COPY CAT")&&!strcmp(items[2],"HEARTBEAT")&&!strcmp(items[3],"STAR CATCH")&&!strcmp(items[4],"FIREFLY FLIP")&&!strcmp(items[5],"MOON HOP")&&!strcmp(items[6],"FRUIT TRAIL")&&!strcmp(items[7],"LANTERN DASH"));
    } else assert(!strcmp(title,"FEED")&&count==2);
    return menu_choice;
}
static void slwPut(SlW *w,u8 value){ assert(w->n<GO_LEN); w->data[w->n++]=value; }
static void fixture(void){
    memset(SRAM_BASE,0xa5,sizeof SRAM_BASE); memset(fb,0x1b,sizeof fb); memset(events,0,sizeof events);
    memset(which_sent,0,sizeof which_sent); goClear(); go.fl=GF_ON; go.stage=GS_CHILD;
    go.hun=go.hap=3; go.wt=5; go.disc=50; go.age=1; goStage=go.stage;
    goMa=goMb=0; goMT=0; goLcdValid=0; goBeepT=0;goKit=0;
    installed=1; night=frames=full_copies=partial_copies=menu_calls=voices=sounds=saw_loss=saw_egg=0;
    copied_bytes=rect_calls=pixel_writes=0; driver=DR_IDLE; menu_choice=0; win_mask=31;
    cancel_phase=0; cancel_key=last_key=0; random_byte=0;hop_sent=0;trail_guided=trail_hints=0;
}

// Scalar reference: the previous byte-per-dot bitmap and complete LCD fill.
static u8 old_dot[16][32];
static void old_art(const char *const *art,int h,int x0,int y0,int flip){
    for(int r=0;r<h;r++){
        assert(art[r]);
        for(int q=0;art[r][q];q++) if(art[r][q]=='#'){
            int x=x0+(flip?15-q:q),y=y0+r;
            if(x>=0&&x<32&&y>=0&&y<16) old_dot[y][x]=1;
        }
    }
}
static void old_scene(int fr,int look){
    memset(old_dot,0,sizeof old_dot); int bob=fr&1;
    /* Independent left edge of the reflected 16-dot cell per stage. */
    static const int left[2][5]={{10,11,10,9,9},{10,5,6,7,7}};
    int flip=look?look<0:(fr&2)!=0;
    int x=left[flip][go.stage]+(look?0:(fr>>1)%3==0?-2:(fr>>1)%3==1?0:2);
    if(!(go.fl&GF_ON)) return;
    if((go.fl&GF_SLEEP)&&(go.fl&GF_DARK)){ old_art(gaZ,5,24,2+bob,0); return; }
    switch(go.stage){
    case GS_EGG: old_art(gaEgg[bob],12,10,3,0); break;
    case GS_BABY: old_art(gaBaby,8,x,7-bob,flip); break;
    case GS_CHILD: old_art(gaChild,10,x,5-bob,flip); break;
    case GS_TEEN: old_art(gaTeen[go.form&1],12,x,3-bob,flip); break;
    default: old_art(gaAdult[go.form<3?go.form:0],14,x,2-bob,flip); break;
    }
    if(look){
        int tip=look<0?0:31,dir=look<0?1:-1;
        for(int n=0;n<5;n++){
            old_dot[8][tip+n*dir]=1;
            old_dot[6+n][tip+(n<2?2-n:n-2)*dir+dir]=1;
        }
        return;
    }
    for(int i=0;i<go.poop;i++) old_art(gaPoop,4,28-(i&1)*4,12-(i>>1)*5,0);
    if(go.fl&GF_SICK) old_art(gaSkull,5,1,1,0);
    if(go.fl&GF_SLEEP) old_art(gaZ,5,24,1,0);
}
static void reference_lcd(u16 *dst,int dark){
    u16 bg=dark?RGB(5,8,4):RGB(19,23,14),on=dark?RGB(17,21,12):RGB(4,6,3),off=dark?RGB(6,9,5):RGB(17,21,12);
    for(int y=GL_Y-4;y<GL_Y+16*GL_P+4;y++) for(int x=GL_X-4;x<GL_X+32*GL_P+4;x++) dst[y*SW+x]=bg;
    for(int y=0;y<16;y++) for(int x=0;x<32;x++) for(int dy=0;dy<GL_P-1;dy++) for(int dx=0;dx<GL_P-1;dx++)
        dst[(GL_Y+y*GL_P+dy)*SW+GL_X+x*GL_P+dx]=(goDot[y]&(1u<<x))?on:off;
}
static void exact_lcd(int dark){
    static u16 expected[SW*SH]; memcpy(expected,fb,sizeof fb); reference_lcd(expected,dark);
    goLcd(dark); assert(!memcmp(expected,fb,sizeof fb));
}
static void pictures(void){
    fixture(); int cases=0;
    const int flags[]={GF_ON,GF_ON|GF_SICK,GF_ON|GF_SLEEP,GF_ON|GF_SLEEP|GF_DARK};
    for(int stage=0;stage<=GS_ADULT;stage++) for(int form=0;form<=(stage==GS_ADULT?2:stage==GS_TEEN?1:0);form++)
        for(int fr=0;fr<12;fr++) for(int look=-1;look<=1;look++) for(int dirt=0;dirt<4;dirt++) for(int f=0;f<4;f++){
            go.stage=(u8)stage; go.form=(u8)form; go.poop=(u8)dirt; go.fl=(u8)flags[f];
            goScene(fr,look); old_scene(fr,look);
            for(int y=0;y<16;y++) for(int x=0;x<32;x++) assert(((goDot[y]>>x)&1u)==old_dot[y][x]);
            exact_lcd(!!(go.fl&GF_DARK)); cases++;
        }
    // Clipping, including reflected art partially outside the LCD.
    for(int y=-15;y<=16;y++) for(int x=-16;x<=32;x++) for(int flip=0;flip<2;flip++){
        gdClear(); memset(old_dot,0,sizeof old_dot);
        gdArt(gaAdult[2],14,x,y,flip); old_art(gaAdult[2],14,x,y,flip);
        for(int yy=0;yy<16;yy++) for(int xx=0;xx<32;xx++) assert(((goDot[yy]>>xx)&1u)==old_dot[yy][xx]);
    }
    fixture(); goScene(0,0); rect_calls=0; exact_lcd(0); assert(rect_calls==513);
    rect_calls=pixel_writes=0; exact_lcd(0); assert(!rect_calls&&!pixel_writes);
    goDot[7]^=1u<<31; rect_calls=pixel_writes=0; exact_lcd(0); assert(rect_calls==1&&pixel_writes==9);
    rect_calls=0; exact_lcd(1); assert(rect_calls==513);
    goBody(); assert(!goLcdValid); rect_calls=0; exact_lcd(1); assert(rect_calls==513);
    driver=DR_STATS; frames=0; goStats(); assert(!goLcdValid); rect_calls=0; exact_lcd(1); assert(rect_calls==513);
    // A fresh handheld entry cannot inherit a cache from its previous room/UI.
    memset(fb,0x5d,sizeof fb); goBody(); rect_calls=0; exact_lcd(1); assert(rect_calls==513);
    printf("%d exact pet scene/palette cases, 3136 clipped-art cases and LCD/UI invalidation routes passed\n",cases);
}
static void case_pixels(void){
    fixture();
    goBody(); goScene(0,0); goLcd(0);
    Gotchi original=go;
    static u16 glass[72][136];
    for(int y=0;y<72;y++)memcpy(glass[y],&fb[(46+y)*SW+52],sizeof glass[y]);
    for(int hun=0;hun<=4;hun++)for(int hap=0;hap<=4;hap++){
        go.hun=hun; go.hap=hap;
        for(int sel=0;sel<8;sel++){
            goIcons(sel);
            for(int i=0;i<4;i++){
                int y=(105-9*i)*SW;
                assert(fb[y+25]==(i<hun?GO_MINT:RGB(8,10,17)));
                assert(fb[y+209]==(i<hap?GO_CORAL:RGB(8,10,17)));
            }
            for(int y=0;y<72;y++)assert(!memcmp(glass[y],&fb[(46+y)*SW+52],sizeof glass[y]));
        }
    }
    go=original; go.stage=GS_EGG;
    for(int tick=0;tick<=20;tick++){
        go.age=tick;
        if(tick==20)go.stage=GS_BABY;
        goIcons(2);
        for(int x=0;x<116;x++)assert(fb[41*SW+62+x]==(tick<20&&x<tick*116/20?GO_GOLD:GO_PANEL));
    }
    go=original;go.fl|=GF_SLEEP|GF_DARK;driver=DR_PARTS;
    partAt=0;partCount=2;partKeys[0]=0;partKeys[1]=K_B;
    assert(goRun()==GS_CHILD&&goLcdDark&&partAt==2);
    assert(fb[(GL_Y+8)*SW+GL_X+96]==RGB(17,21,12));
    printf("200 meter/icon states, hatch transition and first sleeping frame passed\n");
}
static void rendering_work(void){
    fixture(); go.stage=GS_ADULT; go.form=0; rect_calls=pixel_writes=0;
    for(int fr=0;fr<240;fr++){ goScene(fr,0); goLcd(0); }
    uint64_t animated=rect_calls, animated_pixels=pixel_writes;
    assert(animated<240u*513u/3u);
    rect_calls=pixel_writes=0; for(int fr=0;fr<240;fr++) goLcd(0);
    assert(!rect_calls&&!pixel_writes);
    assert(sizeof goDot+sizeof goDrawn+sizeof goLcdValid+sizeof goLcdDark==130);
    printf("LCD bitmap/cache state: 512 -> 130 bytes (%zu saved); 240 animated refreshes: 123120 -> %llu rect calls, 3456000 -> %llu pixel writes; unchanged refreshes: zero writes\n",
           512-(sizeof goDot+sizeof goDrawn+sizeof goLcdValid+sizeof goLcdDark),
           (unsigned long long)animated,(unsigned long long)animated_pixels);
}
static int game(int id){ return id==0?goPlay():id==1?goMemory():id==2?goHeartbeat():id==3?goStarCatch():id==4?goFirefly():id==5?goMoonHop():id==6?goFruitTrail():goLanternDash(); }
static void fireflyMath(void){
    unsigned seen[512]={0};
    for(unsigned rem=0;rem<512;rem++){
        unsigned lit=gf_lights(rem);assert(lit<512&&!seen[lit]);seen[lit]=1;
        int n=0;for(int i=0;i<9;i++)n+=(rem>>i)&1u;
        assert(gf_min(rem)==n);
        for(int i=0;i<9;i++)assert(gf_lights(rem^(1u<<i))==(lit^gf_cross(i)));
        if(n){int h=gf_hint(rem,n);assert(h>=0&&gf_min(rem^(1u<<h))==n-1&&gf_hint(rem,n-1)==-2);}
        else assert(lit==511&&gf_hint(rem,0)==-1);
    }
    for(int r=0;r<5;r++)assert(gf_min(gf_open[r])<=r+3);
    puts("Firefly Flip: all 512 distinct light configurations and 4608 cross moves verified");
}
/* Independent forward BFS: index each subset with a plain scan of all
 * 32 original cells. Do not use the generated reverse graph or gt_hint. */
static unsigned trailSubset(u32 berries,u32 left){
    unsigned mask=0,bit=1;
    for(int p=0;p<32;p++)if(berries&(1u<<p)){if(left&(1u<<p))mask|=bit;bit<<=1;}
    return mask;
}
static int trailReference(const GtLevel*l,int start,u32 left){
    if(l->walls&(1u<<start))return 255;
    struct Node{u32 left;u8 pos,dist;} queue[1024];
    u8 seen[1024]={0};int end=1;
    queue[0]=(struct Node){left,(u8)start,0};
    seen[32*trailSubset(l->berries,left)+start]=1;
    for(int i=0;i<end;i++){
        struct Node s=queue[i];if(!s.left)return s.dist;
        for(int d=0;d<4;d++){
            int x=s.pos%8,y=s.pos/8;
            x+=d==0?-1:d==1?1:0;y+=d==2?-1:d==3?1:0;
            if(x<0||x>=8||y<0||y>=4)continue;
            int n=y*8+x;if(l->walls&(1u<<n))continue;
            u32 rem=s.left&~(1u<<n);
            unsigned index=32*trailSubset(l->berries,rem)+n;
            if(seen[index])continue;
            seen[index]=1;assert(end<1024);
            queue[end++]=(struct Node){rem,(u8)n,(u8)(s.dist+1)};
        }
    }
    return 255;
}
static void trailDistances(void){
    int states=0;
    for(int r=0;r<5;r++){
        const GtLevel*l=&gtLevels[r];
        for(u32 left=l->berries;;left=(left-1)&l->berries){
            for(int pos=0;pos<32;pos++){
                GtRun run={0};run.left=left;run.pos=(u8)pos;
                int distance=trailReference(l,pos,left);
                assert(gt_distance(r,&run)==distance);states++;
                int hint=gt_hint(r,&run);
                if(distance>l->limit)assert(hint==-2);
                else if(!distance)assert(hint==-1);
                else{assert(hint>=0&&hint<4&&gt_move(l,&run,hint));
                    assert(gt_distance(r,&run)==distance-1);}
            }
            if(!left)break;
        }
    }
    assert(states==2560);
    printf("Fruit Trail exact remaining distances: %d forward-search comparisons and legal hint steps passed\n",states);
}
static void trailMath(void){
    int checks=0;
    for(int round=0;round<5;round++){
        const GtLevel*l=&gtLevels[round];GtRun r;gt_reset(l,&r);
        assert(!(l->walls&l->berries)&&!(l->walls&(1u<<l->start))&&!(l->berries&(1u<<l->start)));
        assert(strlen(trail_solution[round])<=l->limit&&!gt_undo(&r));
        for(const char*c=trail_solution[round];*c;c++){
            GtRun before=r;int d=trail_dir(*c),m=gt_move(l,&r,d);assert(m);
            assert(gt_undo(&r)&&r.pos==before.pos&&r.left==before.left&&r.used==before.used);
            assert(gt_move(l,&r,d)==m);checks++;
        }
        assert(!r.left);
        while(r.used)assert(gt_undo(&r));
        assert(r.pos==l->start&&r.left==l->berries);
        for(int i=0;i<32;i++)for(int d=0;d<4;d++){
            gt_reset(l,&r);r.pos=i;int n=gt_neighbor(i,d);
            if(n<0||(l->walls&(1u<<n))){assert(!gt_move(l,&r,d)&&r.pos==i&&!r.used&&r.left==l->berries);checks++;}
        }
        int jump=0;
        for(int x=29;x>=0;x--){assert(gh_clear(round,x,jump));jump=gh_next(jump,x==10);}
        assert(!gh_clear(round,6,0));
    }
    printf("Fruit Trail: five original solutions, reversible pickups, and %d move/boundary checks; Moon Hop all five timings verified\n",checks);
}
static void dashMath(void){
    int checks=0;
    for(int lane=0;lane<3;lane++)for(int safe=0;safe<3;safe++)
    for(int next=-1;next<3;next++)for(int y=3;y<=11;y++){
        goDashScene(lane,safe,next,y);
        for(int i=0;i<3;i++){
            unsigned mask=(goDot[y]>>(2+10*i))&127u;
            assert((mask==127u)==(i!=safe));
            assert(((goDot[15]>>(4+10*i)&7u)==7u)==(i==lane));
            assert(((goDot[0]>>(2+10*i)&127u)==127u)==(next>=0&&i!=next));
        }
        assert(goDot[y]==goDot[y+1]);checks++;
    }
    for(int r=0;r<5;r++)for(int g=0;g<4+r;g++)assert(goDashGate[r][g]<3);
    assert(checks==324);
    printf("Lantern Dash: %d gate/preview/lane pixel combinations passed\n",checks);
}
static void games(void){
    int cases=0;
    for(int id=0;id<8;id++) for(int mask=0;mask<32;mask++){
        fixture(); driver=DR_WHICH+id; win_mask=mask;
        int want=0; for(int i=0;i<5;i++) want+=(mask>>i)&1;
        assert(game(id)==want); assert(!events[GA_PLAY]); cases++;
    }
    for(int id=0;id<8;id++) for(int key=0;key<2;key++) for(int phase=1;phase<=2;phase++){
        fixture(); driver=DR_WHICH+id; cancel_phase=phase; cancel_key=key?K_START:K_B;
        assert(game(id)==-1&&frames<5000); cases++;
    }
    for(int key=0;key<2;key++){
        fixture(); driver=DR_COPY; cancel_phase=3; cancel_key=key?K_START:K_B; assert(goMemory()==-1); cases++;
    }
    fixture();driver=DR_DASH;random_byte=1;assert(goLanternDash()==5);
    fixture();driver=DR_DASH;random_byte=1;win_mask=0;assert(goLanternDash()==0);
    fixture();driver=DR_TRAIL;trail_guided=1;
    assert(goFruitTrail()==5&&trail_hints==86&&!events[GA_PLAY]);
    fixture(); driver=DR_HELD_A; assert(goHeartbeat()==0&&frames<1200);
    fixture(); driver=DR_IDLE; assert(goHeartbeat()==0&&frames<1200);
    for(int byte=0;byte<256;byte++){
        fixture(); driver=DR_BEAT; random_byte=(u8)byte; assert(goHeartbeat()==5);
    }
    for(int byte=0;byte<256;byte++){
        fixture(); driver=DR_STAR; random_byte=(u8)byte; assert(goStarCatch()==5);
    }
    fixture();driver=DR_STAR;win_mask=0;assert(goStarCatch()==0);
    fixture();driver=DR_BEAT; assert(goHeartbeat()==5&&partial_copies>0&&full_copies==10);
    uint64_t old_bytes=(uint64_t)(partial_copies+full_copies)*SW*SH*2;
    assert(copied_bytes<old_bytes/2);
    printf("%d complete/wrong/cancel game routes, held-A/no-input timeouts and 256 HEARTBEAT and 256 STAR CATCH seeds passed; timing-run copies %llu -> %llu bytes\n",
           cases,(unsigned long long)old_bytes,(unsigned long long)copied_bytes);
}
static void rewards(void){
    for(int id=0;id<8;id++) for(int won=0;won<=5;won++){
        fixture(); driver=DR_WHICH+id; menu_choice=id; win_mask=(1<<won)-1;
        goAct(2); assert(menu_calls==1&&events[GA_PLAY]==1);
        assert(go.hap==(won>=3?4:3)&&go.wt==(won>=3?4:5)&&voices==(won>=3));
        assert(go.age==2); u8 record[GO_LEN]; memcpy(record,SRAM_BASE+GO_OFF,GO_LEN);
        assert(goUnpack(record)&&go.age==2);
    }
    for(int id=0;id<8;id++){
        fixture(); driver=DR_WHICH+id; menu_choice=id; go.hap=4; go.wt=1;
        goAct(2); assert(go.hap==4&&go.wt==1&&events[GA_PLAY]==1);
        fixture(); driver=DR_WHICH+id; menu_choice=id; cancel_phase=2; cancel_key=K_START;
        Gotchi before=go; u8 saved[sizeof SRAM_BASE]; memcpy(saved,SRAM_BASE,sizeof saved);
        goAct(2); assert(!memcmp(&before,&go,sizeof go)&&!memcmp(saved,SRAM_BASE,sizeof saved)&&!events[GA_PLAY]&&!voices);
        assert(!goMT&&!goMa&&!goMb);
    }
    fixture(); menu_choice=-1; goAct(2); assert(!events[GA_PLAY]&&go.age==1);
    fixture(); go.stage=GS_EGG; goAct(2); assert(!menu_calls&&!events[GA_PLAY]);
    fixture(); go.fl|=GF_SLEEP; goAct(2); assert(!menu_calls&&!events[GA_PLAY]);
    fixture(); go.fl=0; goAct(2); assert(!menu_calls&&!events[GA_PLAY]);
    puts("eight-game reward thresholds/caps, completed-loss mission credit, cancel-without-reward and egg/sleep/inactive guards passed");
}
static void careChecklist(void){
    int cases=0;
    for(int age=0;age<=GS_ADULT;age++)for(int flags=0;flags<64;flags++)
    for(int hunger=0;hunger<5;hunger++)for(int happy=0;happy<5;happy++)for(int mess=0;mess<4;mess++){
        go.stage=(u8)age;go.fl=(u8)flags;go.hun=(u8)hunger;go.hap=(u8)happy;go.poop=(u8)mess;
        Gotchi before=go;int sleeping=!!(flags&GF_SLEEP),active=!!(flags&GF_ON);
        int desired[GC_ROWS]={!!(flags&GF_SICK),sleeping&&!(flags&GF_DARK),!hunger,!!mess,!happy,!!(flags&GF_FAKE)};
        for(int i=0;i<GC_ROWS;i++){
            int want=!active?GC_OK:age==GS_EGG?GC_EGG:!desired[i]?GC_OK:
                (i>=GC_FEED&&sleeping)||(i==GC_SCOLD&&(!hunger||!happy||mess||(flags&GF_SICK)))?GC_WAIT:GC_NOW;
            assert(goCareState(i)==want);
            if(want==GC_NOW){assert(goCareIcon[i]!=5&&goCareIcon[i]!=7);}
        }
        assert(!memcmp(&before,&go,sizeof go));cases++;
    }
    fixture();go.hun=go.hap=0;go.poop=2;go.fl|=GF_SICK|GF_FAKE;
    Gotchi before=go;u8 save[sizeof SRAM_BASE];memcpy(save,SRAM_BASE,sizeof save);
    {const u16 keys[]={0,K_A};memcpy(partKeys,keys,sizeof keys);partAt=0;partCount=2;driver=DR_PARTS;
     assert(goCarePick()==3&&partAt==partCount);}
    {const u16 keys[]={0,K_DOWN,0,K_DOWN,0,K_A};memcpy(partKeys,keys,sizeof keys);partAt=0;partCount=6;driver=DR_PARTS;
     assert(goCarePick()==0&&partAt==partCount);}
    {const u16 keys[]={0,K_UP,0,K_A,0,K_B};memcpy(partKeys,keys,sizeof keys);partAt=0;partCount=6;driver=DR_PARTS;
     assert(goCarePick()==-1&&partAt==partCount);}
    assert(!memcmp(&before,&go,sizeof go)&&!memcmp(save,SRAM_BASE,sizeof save));
    for(int i=0;i<GA_N;i++)assert(!events[i]);
    fixture();before=go;memcpy(save,SRAM_BASE,sizeof save);driver=DR_STATS;
    goAct(5);assert(!memcmp(&before,&go,sizeof go)&&!memcmp(save,SRAM_BASE,sizeof save));
    printf("Care checklist: %d state combinations, exact action navigation, deferred false calls and read-only stats passed\n",cases);
}
static void saves_and_loss(void){
    int records=0;
    for(int stage=0;stage<=GS_ADULT;stage++) for(int form=0;form<=(stage==GS_ADULT?2:stage==GS_TEEN?1:0);form++){
        fixture(); go=(Gotchi){(u8)stage,(u8)form,1440,2,3,75,43,2,GF_ON|GF_SICK,4,9,7,12,6,23};
        u8 expected[20]={'G','O',(u8)stage,(u8)form,160,5,2,3,75,43,2,GF_ON|GF_SICK,4,9,7,12,6,23,0,0};
        u8 sum=0x47; for(int i=2;i<19;i++) sum=(u8)(sum*5+expected[i]); expected[19]=sum;
        goSave(); assert(!memcmp(expected,SRAM_BASE+GO_OFF,20));
        for(int i=0;i<8192;i++) if(i<GO_OFF||i>=GO_OFF+GO_LEN) assert(SRAM_BASE[i]==0xa5);
        goClear(); goLoad(); assert(goStage==stage&&go.form==form&&go.age==1440&&go.sub==23);
        SlW w={0}; sgEncGotchi(&w); assert(w.n==20&&!memcmp(w.data,expected,20));
        installed=0; goBeepT=44; Gotchi before=go; u8 saved[sizeof SRAM_BASE]; memcpy(saved,SRAM_BASE,sizeof saved);
        for(int i=0;i<100;i++) goMinute();
        assert(!goHas()&&!memcmp(&before,&go,sizeof go)&&!memcmp(saved,SRAM_BASE,sizeof saved)&&goBeepT==44);
        installed=1; assert(goHas()==(stage>GS_EGG));
        goMinute(); assert(go.age!=before.age||go.stage!=before.stage);
        records++;
    }
    fixture(); goSave(); SRAM_BASE[GO_OFF+19]^=1; goLoad(); assert(!go.fl&&!goStage);
    fixture(); driver=DR_REPLACE; go.stage=GS_ADULT; go.form=2; go.hun=go.hap=0;
    go.fl=GF_ON|GF_SICK; go.miss=11; go.needT=14;
    assert(goRun()==GS_EGG&&saw_loss&&saw_egg&&go.age==0&&go.hun==4&&go.hap==4);
    assert(SRAM_BASE[GO_OFF+2]==GS_EGG&&SRAM_BASE[GO_OFF+11]==GF_ON);
    puts("all eight legacy stage/form records, neighboring bytes, 20-byte player chunk, absent-pack suspension/resume, checksum rejection and visible saved replacement egg passed");
    assert(records==8);
}
static void edit_parts(const u16*keys,int n){
    memcpy(partKeys,keys,n*sizeof *keys);partAt=0;partCount=n;driver=DR_PARTS;
    goPartsEdit();assert(partAt==partCount);
}
static void pocketParts(void){
    fixture();
    /* Exhaust every original five-part combination at every life stage,
       checking both facings, row bounds, and exact horizontal reflection. */
    int cases=0;u32 a[16],b[16];
    for(unsigned h=0;h<6;h++)for(unsigned e=0;e<6;e++)for(unsigned m=0;m<6;m++)for(unsigned t=0;t<6;t++)for(unsigned f=0;f<6;f++){
        unsigned kit=GP_ON|h|(e<<3)|(m<<6)|(t<<9)|(f<<12);
        assert(gp_valid(kit));
        for(int i=0;i<GP_FIELDS;i++)assert(gp_step(gp_step(kit,i,1),i,-1)==kit);
        for(int stage=1;stage<=4;stage++)for(unsigned bob=0;bob<2;bob++){
            assert(gp_pose(a,kit,stage,bob,1,0)&&gp_pose(b,kit,stage,bob,-1,0));
            u32 visible=0;
            for(int y=0;y<16;y++){
                u32 flip=0;for(int x=0;x<12;x++)if((a[y]>>(10+x))&1u)flip|=1u<<(21-x);
                assert(!(a[y]&~(0xfffu<<10))&&b[y]==flip);visible|=a[y];
            }
            assert(visible);cases++;
        }
    }
    assert(!gp_valid(GP_ON|6)&&!gp_valid(0x10000u));
    assert(!gp_pose(a,GP_ON,0,0,0,0)&&!gp_pose(a,0,4,0,0,0));
    for(int i=0;i<LK_N;i++)look[i]=(u8)(i+1);
    u8 beforeLook[LK_N];memcpy(beforeLook,look,sizeof look);
    Gotchi before=go;u8 saved[sizeof SRAM_BASE];memcpy(saved,SRAM_BASE,sizeof saved);
    unsigned seed=gp_seed(look[LK_SHAPE],look[LK_HSTYLE],look[LK_HAT],look[LK_EYES],look[LK_GLASS],look[LK_MOUTH],look[LK_SHOE]);
    const u16 apply[]={0,K_RIGHT,0,K_DOWN,0,K_LEFT,0,K_A};
    edit_parts(apply,sizeof apply/sizeof *apply);
    assert(goKit==(GP_ON|gp_step(gp_step(seed,0,1),1,-1)));
    assert(gp_pose(a,goKit,go.stage,0,1,0));goScene(0,1);
    static const u8 arrow[5]={2,4,31,4,2};
    for(int n=0;n<5;n++)a[6+n]|=(u32)arrow[n]<<27;
    assert(!memcmp(a,goDot,sizeof a));
    exact_lcd(0);
    u16 worn=goKit;
    const u16 cancel[]={0,K_LEFT,0,K_B};edit_parts(cancel,4);assert(goKit==worn);
    const u16 remove[]={0,K_SEL};edit_parts(remove,2);assert(!goKit);
    assert(!memcmp(&before,&go,sizeof go)&&!memcmp(saved,SRAM_BASE,sizeof saved)&&!memcmp(beforeLook,look,sizeof look));
    printf("Pocket Parts: %d original costume/stage/facing pairs, actual apply/cancel/remove, LCD and source-save isolation passed\n",cases);
}
int main(void){ pictures(); case_pixels(); rendering_work(); fireflyMath(); trailMath(); trailDistances(); dashMath(); pocketParts(); games(); rewards(); careChecklist(); saves_and_loss(); return 0; }
'''


def main():
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "gotchi.c"
        exe = Path(tmp) / "gotchi"
        source.write_text(HARNESS, encoding="utf-8")
        subprocess.run([os.environ.get("CC", "cc"), *os.environ.get("BORE_HOST_SANITIZER_FLAGS", "").split(), "-std=c11", "-O2", "-I", str(ROOT),
                        "-Werror=implicit-function-declaration", "-fsanitize=address,undefined",
                        "-fno-sanitize-recover=undefined", str(source), "-o", str(exe)], check=True)
        # No heap allocation is under test. LeakSanitizer cannot run in the
        # traced execution host; keep AddressSanitizer's bounds checks enabled.
        env = dict(os.environ, ASAN_OPTIONS="detect_leaks=0")
        subprocess.run([str(exe)], check=True, env=env)


if __name__ == "__main__":
    main()
