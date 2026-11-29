#!/usr/bin/env python3
"""Check GBA gap distance, goal payouts and the amounts shown on VIEW GOALS."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
game = (root / "source/main.c").read_text()
goals = (root / "source/goals.h").read_text()
feel = (root / "source/feel.h").read_text()


def section(source, start, end):
    first = source.index(start)
    return source[first:source.index(end, first)]


fixture = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef int32_t s32;
typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;
#define EWRAM_BSS
#define STORY_OFF 4900
#define SLOT_DIR 5000
#define F_RAMP_TOL 3
#define TRN_OFF 4816
#define TRN_LEN 9
#define SET_OFF 4900
#define NB_LOTS 16
static u8 SRAM_BASE[8192];
static struct { int cur; struct { int on; char name[24]; } lot[NB_LOTS]; } nbT;
static int nbOk=1, clLive=1, money, lskate, lairF;
#define CL_ON clLive
#define nbKey(town) 42
static s32 lgx0, lgy0, lfx, lfy;
static void simMoneyAdd(int n){ money+=n; }
static char *simCat(char *s,const char *t){ strcpy(s,t); return s+strlen(s); }
static char *simCatN(char *s,int n){ return s+sprintf(s,"%d",n); }
#define skInside(x,y) 0
static char lifeMap[1][1];
#define skRampAt(x,y) 0
#define moveH(x,y) 0
'''
measure = section(game, '#include "fontdata.h"', "IWRAM_THUMB __attribute__((noclone)) static int text")
screen = r'''
#define RGB(r,g,b) 0
enum { GOLD, WHITE, K_A=1, K_B=2, K_START=4 };
static const char *lnote;
static int lnoteT, keys, rightEdge[160], bestScore=16777215;
static char rows[160][100];
#define sfxPlay(x) ((void)0)
#define trnBestGet() bestScore
#define keyNow() (++keys==10 ? K_B : 0)
#define stBack(title,cnt) ((void)0)
#define vsync() ((void)0)
#define present() ((void)0)
static int text(int x,int y,const char *s,u16 color,int scale){
    int end=x+tw(s,scale);
    assert(x>=rightEdge[y] && end<=240);
    if(!strcmp(s,"DONE") || !strcmp(s,"NOT YET")) assert(x-rightEdge[y]>=4);
    rightEdge[y]=end; strcat(rows[y],s);
    return end;
}
'''
number = section(game, "static int numText(int x,int y,int n,u16 c){", "// ---------- map data")
goal_code = section(goals, "#define TG_OFF", "// ---- the INTRO FLYOVER")
absolute = section(feel, "static inline int fabsi", "typedef struct")
move = section(game, "    int zp=(int)(lz>>8); char oc0=", "    if(lwr&&bump)")
land = section(game, "        if(!bail&&g>=2&&lskate)", "        lspin=0;")
takeoff = section(game, "    if(air&&!lairF)", "    if(lflip&&lskate&&air)")

# The fixture supplies open terrain, airborne/landing frames and their grade.
# Use lifeStep's actual movement, takeoff marker and landing gate, then the real SRAM payout.
step = """
static void step(s32 lvx,s32 lvy,int air,int g){
    int lz=0, lvz=0, fh=0, lsp=0, bail=(g==0);
""" + move + "\n    if(lairF&&!air){\n" + land + "\n    }\n" + takeoff + "\n}\n"

cases = r'''
static void jump(int dx,int dy,int grade){
    /* Start away from the map edge with an offset inside the takeoff tile. */
    lfx=20*256+49; lfy=20*256+139; lairF=0;
    int lastX=0, lastY=0;
    for(int frame=1;frame<=48;frame++){
        int x=dx*frame/48, y=dy*frame/48;
        step(x-lastX,y-lastY,frame<48,grade);
        lastX=x; lastY=y;
    }
}
static void expectJump(int dx,int dy,int want){
    memset(SRAM_BASE,0,sizeof SRAM_BASE);
    money=0; nbT.cur=1;
    jump(dx,dy,2);
    if(gpDone(nbT.cur)!=want || money!=(want ? 2400 : 0)){
        fprintf(stderr,"gap dx=%d dy=%d: paid %d, expected %d\n",dx,dy,money,want?2400:0);
        assert(0);
    }
}
static void drawGoals(void){
    keys=0;
    memset(rows,0,sizeof rows); memset(rightEdge,0,sizeof rightEdge);
    goalsScreen();
}
static void rewardLabels(void){
    memset(SRAM_BASE,0,sizeof SRAM_BASE);
    nbT.cur=1; nbT.lot[1].on=1;
    strcpy(nbT.lot[1].name,"RAIL PARK");
    money=0; tgSeen(); drawGoals();
    int advert[6];
    for(int i=0;i<6;i++){
        const char *line=rows[34+12*i], *plus=strchr(line,'+');
        assert(plus && strstr(line,"NOT YET"));
        advert[i]=atoi(plus+1);
    }
    for(int g=0;g<4;g++){
        int before=money;
        tgDone(1<<g); tgDone(1<<g);
        assert(money-before==advert[g]+(g==3 ? advert[5] : 0));
    }
    int before=money;
    jump(1280,0,3); assert(money-before==advert[4]);
    drawGoals();
    for(int i=0;i<6;i++) assert(strstr(rows[34+12*i],"DONE"));
    clLive=0; bestScore=0; drawGoals();
    assert(strstr(rows[36],"NOTHING TO SKATE HERE") && strstr(rows[104],"NONE"));
}
int main(void){
    lskate=1;
    expectJump(-1152,0,0); /* Four and a half tiles west. */
    for(int sign=-1;sign<=1;sign+=2){
        expectJump(sign*1279,0,0); expectJump(0,sign*1279,0);
        expectJump(sign*1280,0,1); expectJump(0,sign*1280,1);
        expectJump(sign*1281,0,1); expectJump(0,sign*1281,1);
    }
    expectJump(1024,-1024,0); expectJump(-1280,256,1);
    jump(1280,0,3); assert(money==2400);  /* Already paid on this lot. */
    nbT.cur=2;
    jump(1280,0,0); jump(1280,0,1); assert(!gpDone(nbT.cur));
    lskate=0; jump(1280,0,3); assert(!gpDone(nbT.cur));
    lskate=1; jump(1280,0,3); assert(gpDone(nbT.cur) && money==4800);
    rewardLabels();
}
'''
with tempfile.TemporaryDirectory() as td:
    source = Path(td) / "skategap.c"
    source.write_text("\n".join((fixture, measure, screen, number, absolute, goal_code, step, cases)))
    binary = source.with_suffix("")
    subprocess.run([os.environ.get("CC", "cc"), "-std=c11", "-O2", "-I", str(root/"source"),
                    "-Werror=implicit-function-declaration", str(source), "-o", str(binary)], check=True)
    subprocess.run([str(binary)], check=True)
    print("GBA gap distance, one-time payouts, goal labels and screen bounds passed")
