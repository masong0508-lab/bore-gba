#!/usr/bin/env python3
"""Drive the production original-Bore export against a read-only life fixture.
The real game header and frozen source field dictionary are used; only the
controller, UI and live-state storage are substituted."""
from pathlib import Path
import os
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parents[1]
MAIN=(ROOT/"source/main.c").read_text()
a=MAIN.index("enum { LK_SHAPE")
b=MAIN.index("LK_N };",a)+len("LK_N };")
ENUM=MAIN[a:b]
PRE=r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t u8;typedef uint16_t u16;typedef uint32_t u32;
#define HH_MAX 7
#define HU_N 8
#define LS_CH 8
#define LT_SNAPSHOT_BYTES 768
#define GOLD 1
#define WHITE 2
#define DIMC 3
#define RGB(r,g,b) ((u16)((r)|((g)<<5)|((b)<<10)))
enum { K_A=1,K_B=2,K_START=8,K_RIGHT=16,K_LEFT=32,K_R=256,K_L=512 };
static u8 look[LK_N],pTr[5]={5,8,6,3,3},stage=3,ageDays=12,pAsp=2,pLtw=1,sgPid=1;
static char hhPName[12]="ORIGINAL",hhPLast[12]="BORE";
typedef struct { u8 look[LK_N],stage,asp,ltw,tr[5],uid,need[7];char name[12],last[12]; } HhSim;
static HhSim hhM[HH_MAX];static int hhN=2,hhPUid=0;
static u8 famAge[HU_N],skPts[8]={5,15,30,55,90,250,80,11};
static u32 lsAll[8][18];static int lsInit=1;
static int lfood=12,lbl=23,sNrg=34,sHyg=45,sCom=56,sSoc=67,sRoom=78,skillPts=200;
static int simAsp=9999,simMeter=700,simFlags=7,jobTrack=8,jobLvl=5,jobBr=1,jobNone=0;
static u16 pDna=9999,pUnl=65535;
static int moodFunPct(void){return 89;}static int abOf10(int i){return i+6;}
static char*slCat(char*d,const char*s){while(*s)*d++=*s++;*d=0;return d;}
static char*slNum(char*d,int n){return d+sprintf(d,"%d",n);}
static void box(int x,int y,int w,int h){assert(x>=0&&y>=0&&x+w<=240&&y+h<=160);}
static void rect(int x,int y,int w,int h,u16 c){(void)c;box(x,y,w,h);}
static void toast(const char*s){(void)s;}
static void vsync(void){}
static int picks[2],menus,frame,keysAt,keys[40],keyCount;
static char page[90];
static int menu(const char*t,const char*const*it,int n){
    assert(menus<2);if(!menus){assert(!strcmp(t,"EXPORT WHICH BORE?")&&n==3&&!strcmp(it[1],"MOSS"));}
    else assert(!strcmp(t,"HOW MUCH TO TRANSFER?")&&n==4);
    return picks[menus++];
}
static u16 keyNow(void){assert(keysAt<keyCount);return (u16)keys[keysAt++];}
static int text(int x,int y,const char*s,u16 c,int z){
    (void)c;(void)z;assert(x>=0&&y>=0&&y<160);
    if(y==53||y==67||y==81){assert(strlen(page)+strlen(s)<sizeof page);strcat(page,s);}
    return x;
}
#include "legacy_transfer.h"
static LtPages received;
static void uiPresent(void){
    assert(lt_page_add(&received,page));page[0]=0;frame++;
}
'''
TEST=r'''
#include "legacy_export.h"
static void exercise(int member,int kind,int count,unsigned mask){
    LtRecord wanted,actual;
    ltCapture(&wanted,member?member-1:-1);
    if(kind==1)wanted.present&=LT_NEEDS|LT_SKILLS|LT_EFFECTS;
    if(kind==2)wanted.present=0;
    unsigned char before[sizeof look+sizeof hhM+sizeof skPts+sizeof lsAll];
    memcpy(before,look,sizeof look);memcpy(before+sizeof look,hhM,sizeof hhM);
    memcpy(before+sizeof look+sizeof hhM,skPts,sizeof skPts);
    memcpy(before+sizeof look+sizeof hhM+sizeof skPts,lsAll,sizeof lsAll);
    picks[0]=member;picks[1]=kind;menus=frame=keysAt=keyCount=0;page[0]=0;memset(&received,0,sizeof received);
    keys[keyCount++]=0;keys[keyCount++]=0;
    for(int i=1;i<count;i++){keys[keyCount++]=K_R;keys[keyCount++]=0;}
    keys[keyCount++]=K_B;
    ltExport();
    assert(menus==2&&frame==count&&keysAt==keyCount);
    assert(lt_complete(&received,&actual)&&actual.present==mask);
    u8 a[LT_MAX],b[LT_MAX];int n=lt_encode(&wanted,a,sizeof a);
    assert(n==lt_encode(&actual,b,sizeof b)&&!memcmp(a,b,(size_t)n));
    assert(!memcmp(before,look,sizeof look));assert(!memcmp(before+sizeof look,hhM,sizeof hhM));
    assert(!memcmp(before+sizeof look+sizeof hhM,skPts,sizeof skPts));
    assert(!memcmp(before+sizeof look+sizeof hhM+sizeof skPts,lsAll,sizeof lsAll));
    assert(sgPid==1&&hhPUid==0&&simAsp==9999&&skillPts==200);
}
int main(void){
    for(int i=0;i<108;i++)look[i]=(u8)(lt_limits[i]-1);
    strcpy(hhM[0].name,"MOSS");strcpy(hhM[0].last,"BORE");
    strcpy(hhM[1].name,"BEEP");strcpy(hhM[1].last,"BORE");
    for(int i=0;i<2;i++){hhM[i].uid=(u8)(i+1);hhM[i].stage=3;hhM[i].asp=1;famAge[i+1]=7;
        memcpy(hhM[i].tr,pTr,5);for(int k=0;k<7;k++)hhM[i].need[k]=(u8)(10+k);}
    for(int i=0;i<8;i++)for(int j=0;j<18;j++)lsAll[i][j]=(u32)(i*1000+j);
    exercise(0,0,10,15);exercise(0,1,7,11);exercise(0,2,5,0);
    exercise(1,0,9,5);exercise(1,1,6,1);exercise(1,2,5,0);
    puts("Original export: all six resident/card-size routes, every displayed page and live-state nonmutation passed");
}
'''
with tempfile.TemporaryDirectory() as d:
    src=Path(d)/"export.c"
    # The enum is needed before the fixture's declarations.
    src.write_text(ENUM+"\n"+PRE+TEST)
    exe=Path(d)/"export"
    subprocess.run([os.environ.get("CC","cc"),"-std=c11","-O2","-fno-pie","-no-pie","-fsanitize=address,undefined","-fno-sanitize-recover=all","-I"+str(ROOT/"source"),str(src),"-o",str(exe)],check=True)
    subprocess.run([str(exe)],check=True,env=dict(os.environ,ASAN_OPTIONS="detect_leaks=0"))
