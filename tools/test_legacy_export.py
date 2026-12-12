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
#include <stdlib.h>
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
enum { K_A=1,K_B=2,K_SEL=4,K_START=8,K_RIGHT=16,K_LEFT=32,K_UP=64,K_DOWN=128,K_R=256,K_L=512 };
static u8 look[LK_N],pTr[5]={5,8,6,3,3},stage=3,ageDays=12,pAsp=2,pLtw=1,sgPid=1;
static char hhPName[12]="ORIGINAL",hhPLast[12]="BORE";
typedef struct { u8 look[LK_N],stage,asp,ltw,tr[5],uid,need[7];char name[12],last[12]; } HhSim;
static HhSim hhM[HH_MAX];static int hhN=2,hhPUid=0;
static signed char relD[HU_N][HU_N],relL[HU_N][HU_N];static u8 relF[HU_N][HU_N],kin[HU_N][HU_N];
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
static int picks[3],menus,frame,keysAt,keys[128],keyCount;
static char page[90];
static int fixtureGroup=-1;
static int reviewMode,reviewFrames,reviewMask,reviewSeen,houseReview,houseFrames,houseScores,houseWarnings;
static unsigned reviewMax;
static int trackerMode,trackerN,trackerPage,trackerMarked,trackerYes,trackerTotal;
static int expectPage[64],expectMarked[64],expectYes[64];
static const char*const reviewTitles[]={"IDENTITY AND NEEDS","SKILL HISTORY","SOURCE EFFECT HISTORY","LIFETIME RECORD 1/2","LIFETIME RECORD 2/2"};
static int menu(const char*t,const char*const*it,int n){
    assert(menus<3);if(!menus){assert(!strcmp(t,"EXPORT WHICH BORE?")&&n==4&&!strcmp(it[1],"MOSS")&&!strcmp(it[3],"ENTIRE HOUSEHOLD"));}
    else if(picks[0]==3)assert(!strcmp(t,"HOUSEHOLD LEGACY CARDS")&&n==5&&!strcmp(it[0],"RELATIONSHIP COMPANION")&&!strcmp(it[4],"REVIEW FAMILY LINKS"));
    else assert(!strcmp(t,"HOW MUCH TO TRANSFER?")&&n==4);
    return picks[menus++];
}
static u16 keyNow(void){assert(keysAt<keyCount);return (u16)keys[keysAt++];}
static int text(int x,int y,const char*s,u16 c,int z){
    (void)c;(void)z;assert(x>=0&&y>=0&&y<160);
    if(trackerMode&&y==36){int n,total;assert(sscanf(s,"PAGE %d OF %d",&n,&total)==2&&total==trackerTotal);trackerPage=n-1;}
    if(trackerMode&&y==104){int n,total;char flag[4];assert(sscanf(s,"MARKED %d/%d THIS: %3s",&n,&total,flag)==3&&total==trackerTotal);trackerMarked=n;trackerYes=!strcmp(flag,"YES");}
    if(houseReview){
        if(!strcmp(s,"DAILY -100  LIFE 100")||!strcmp(s,"DAILY 73  LIFE -21"))houseScores++;
        if(!strcmp(s,"PARENT/PARTNER AGE CONFLICT"))houseWarnings++;
        return x;
    }
    if(reviewMode&&y==8){
        for(int i=0;i<5;i++)if(!strcmp(s,reviewTitles[i]))reviewSeen|=1<<i;
    }
    if(reviewMode&&x==159&&!strcmp(s,"4294967295"))reviewMax++;
    if(reviewMode&&strstr(s,"NOT INCLUDED")){
        if(!strcmp(s,"NEEDS NOT INCLUDED"))reviewMask|=1;
        if(!strcmp(s,"SKILLS NOT INCLUDED"))reviewMask|=2;
        if(!strcmp(s,"LIFETIME STATS NOT INCLUDED"))reviewMask|=4;
        if(!strcmp(s,"EFFECT HISTORY NOT INCLUDED"))reviewMask|=8;
    }
    if(y==53||y==67||y==81){assert(strlen(page)+strlen(s)<sizeof page);strcat(page,s);}
    return x;
}
#include "legacy_transfer.h"
static LtPages received;
static void uiPresent(void){
    if(houseReview){houseFrames++;return;}
    if(!page[0]){assert(reviewMode);reviewFrames++;return;}
    assert(lt_page_add(&received,page));
    /* Copy the real displayed characters, never regenerate a page for the
       receiving game. Only whitespace and presentation separators vanish. */
    if(fixtureGroup>=0){
        printf("GBA_PAGE %d ",fixtureGroup);
        for(const char*p=page;*p;p++){int d=lt_digit((unsigned char)*p);if(d>=0)putchar(lt_alphabet[d]);}
        putchar('\n');
    }
    page[0]=0;
    if(trackerMode){assert(frame<trackerN&&trackerPage==expectPage[frame]&&trackerMarked==expectMarked[frame]&&trackerYes==expectYes[frame]);}
    frame++;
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
static void exerciseHouse(void){
    LhHouse h,decoded;int members[LH_N];LtRecord r;
    /* Distinct asymmetric scores and reciprocal parent/child roles. */
    relD[0][1]=-100;relD[1][0]=73;relL[0][1]=100;relL[1][0]=-21;
    relF[0][1]=16;relF[1][0]=64;kin[0][1]=7;kin[1][0]=10;
    assert(ltCaptureHouse(&h,members)&&h.count==3);
    assert(members[0]==-1&&members[1]==0&&members[2]==1);
    for(int i=0;i<h.count;i++){ltCapture(&r,members[i]);assert(lh_card_slot(&h,&r)==i);}
    LhHouse before=h;
    picks[0]=3;picks[1]=0;picks[2]=-1;menus=frame=keysAt=keyCount=0;
    page[0]=0;memset(&received,0,sizeof received);
    keys[keyCount++]=0;keys[keyCount++]=0;keys[keyCount++]=K_R;keys[keyCount++]=0;keys[keyCount++]=K_B;
    ltExport();
    assert(menus==3&&frame==2&&keysAt==keyCount);
    assert(lh_complete(&received,&decoded));
    u8 a[LT_MAX],b[LT_MAX];int n=lh_encode(&before,a,sizeof a);
    assert(n==44&&n==lh_encode(&decoded,b,sizeof b)&&!memcmp(a,b,(size_t)n));
    assert(ltCaptureHouse(&h,members)&&n==lh_encode(&h,b,sizeof b)&&!memcmp(a,b,(size_t)n));
    assert(relD[0][1]==-100&&relD[1][0]==73&&kin[0][1]==7&&kin[1][0]==10&&hhPUid==0);
    /* Changed card, duplicate live UID, contradictory kin reject. */
    ltCapture(&r,-1);r.age++;assert(lh_card_slot(&h,&r)<0);
    hhM[1].uid=1;assert(!ltCaptureHouse(&h,members));hhM[1].uid=2;
    kin[1][0]=13;assert(!ltCaptureHouse(&h,members));kin[1][0]=10;
}
static void exerciseHouseReview(void){
    LhHouse h;int members[LH_N];assert(ltCaptureHouse(&h,members));
    assert(ltHousePreflight(&h,members)==LHP_OK);
    u8 original=stage;stage=1;
    assert(ltCaptureHouse(&h,members)&&ltHousePreflight(&h,members)==LHP_AGE);
    LhHouse before=h;houseReview=1;houseFrames=houseScores=houseWarnings=0;
    picks[0]=3;picks[1]=4;picks[2]=-1;menus=frame=keysAt=keyCount=0;
    keys[keyCount++]=0;keys[keyCount++]=0;
    keys[keyCount++]=K_R;keys[keyCount++]=0;
    keys[keyCount++]=K_R;keys[keyCount++]=0;
    keys[keyCount++]=K_R;keys[keyCount++]=0;
    keys[keyCount++]=K_L;keys[keyCount++]=0;
    keys[keyCount++]=K_B;
    ltExport();
    assert(menus==3&&houseFrames==5&&houseScores==4&&houseWarnings==5&&keysAt==keyCount);
    assert(ltCaptureHouse(&h,members)&&!memcmp(&h,&before,sizeof h));
    houseReview=0;stage=original;
}
static void exerciseHouseWire(void){
    LhHouse h={0},out={0};h.count=LH_N;
    for(int i=0;i<LH_N;i++){
        h.card[i]=0xabcdef00u+(unsigned)i;
        for(int j=0;j<LH_N;j++)if(i!=j){
            h.edge[i][j].daily=(int8_t)(i*23-j*13);
            h.edge[i][j].lifetime=(int8_t)(j*14-i*14);
            h.edge[i][j].flags=(uint8_t)((i*19+j*7)&127);
            h.edge[i][j].kin=1;
        }
    }
    /* Stay inside source [-100,100], including both extremes. */
    for(int i=0;i<LH_N;i++)for(int j=0;j<LH_N;j++)if(i!=j){
        h.edge[i][j].daily=(int8_t)(i*13-j*13);
        h.edge[i][j].lifetime=(int8_t)(j*14-i*14);
    }
    h.edge[0][1].daily=-100;h.edge[1][0].daily=100;
    h.edge[0][1].kin=3;h.edge[1][0].kin=27;
    u8 a[LT_MAX],b[LT_MAX];int n=lh_encode(&h,a,sizeof a);
    assert(n==239&&lh_decode(a,n,&out)&&lh_encode(&out,b,sizeof b)==n&&!memcmp(a,b,n));
    LtPages pages={0};char code[LT_PAGE_CHARS+1];
    for(int i=lt_page_count(n)-1;i>=0;i--){
        assert(lt_page(a,n,i,code)&&lt_page_add(&pages,code)&&lt_page_add(&pages,code));
        if(i)assert(!lh_complete(&pages,&out));
    }
    assert(lh_complete(&pages,&out));LtRecord person;assert(!lt_complete(&pages,&person));
    for(int i=0;i<n;i++){
        memcpy(b,a,n);b[i]^=1;assert(!lh_decode(b,n,&out));
    }
    for(int i=0;i<n;i++)assert(!lh_decode(a,i,&out));
    h.edge[0][1].kin=7;assert(!lh_encode(&h,b,sizeof b));
    h.edge[0][1].kin=3;h.card[1]=h.card[0];assert(!lh_encode(&h,b,sizeof b));
}
static void exerciseReview(int kind){
    LtRecord r,decoded;ltCapture(&r,-1);r.stats[0]=0xffffffffu;
    if(kind==1)r.present&=LT_NEEDS|LT_SKILLS|LT_EFFECTS;
    if(kind==2)r.present=0;
    u8 encoded[LT_MAX],after[LT_MAX];int n=lt_encode(&r,encoded,sizeof encoded);
    assert(n>0);
    reviewMode=1;reviewFrames=reviewMask=reviewSeen=reviewMax=0;
    frame=keysAt=keyCount=0;page[0]=0;memset(&received,0,sizeof received);
    keys[keyCount++]=0;keys[keyCount++]=0;keys[keyCount++]=K_SEL;
    keys[keyCount++]=K_SEL;keys[keyCount++]=0;
    for(int i=1;i<5;i++){keys[keyCount++]=K_R;keys[keyCount++]=0;}
    keys[keyCount++]=K_B;keys[keyCount++]=K_B;keys[keyCount++]=0;keys[keyCount++]=K_B;
    ltShow(&r,0);
    assert(keysAt==keyCount&&frame==2&&reviewFrames==5&&reviewSeen==31);
    assert(reviewMask==(kind==0?0:kind==1?4:15)&&reviewMax==(unsigned)(kind==0));
    assert(lt_encode(&r,after,sizeof after)==n&&!memcmp(encoded,after,n));
    assert(received.seen==1&&lt_page_count(n)==received.total);
    reviewMode=0;(void)decoded;
}
static void trackerStep(int key,int p,int marked,int yes){
    assert(trackerN<64&&keyCount+2<128);
    if(key){keys[keyCount++]=key;keys[keyCount++]=0;}
    expectPage[trackerN]=p;expectMarked[trackerN]=marked;expectYes[trackerN++]=yes;
}
static void exerciseChecklist(int kind){
    LtRecord r,decoded;ltCapture(&r,-1);
    if(kind==1)r.present&=LT_NEEDS|LT_SKILLS|LT_EFFECTS;
    if(kind==2)r.present=0;
    u8 before[LT_MAX],after[LT_MAX];int n=lt_encode(&r,before,sizeof before);
    assert(n>0);trackerTotal=lt_page_count(n);assert(trackerTotal>=5);
    trackerMode=1;trackerN=frame=keysAt=keyCount=0;page[0]=0;memset(&received,0,sizeof received);
    keys[keyCount++]=0;keys[keyCount++]=0;
    trackerStep(0,0,0,0);
    trackerStep(K_DOWN,0,1,1);
    trackerStep(K_UP,1,1,0);
    trackerStep(K_DOWN,1,2,1);
    trackerStep(K_L,0,2,1);
    trackerStep(K_DOWN,0,1,0);
    trackerStep(K_UP,2,1,0); /* skip marked page 2 */
    trackerStep(K_DOWN,2,2,1);
    for(int p=3;p<trackerTotal;p++){trackerStep(K_UP,p,p-1,0);trackerStep(K_DOWN,p,p,1);}
    trackerStep(K_UP,0,trackerTotal-1,0); /* wrap to first unmarked */
    trackerStep(K_DOWN,0,trackerTotal,1);
    trackerStep(K_UP,0,trackerTotal,1); /* all marked: keep current page */
    keys[keyCount++]=K_B;
    ltShow(&r,0);
    assert(keysAt==keyCount&&frame==trackerN&&lt_complete(&received,&decoded));
    assert(n==lt_encode(&decoded,after,sizeof after)&&!memcmp(before,after,n));
    /* A new viewing session never claims pages have already been copied. */
    trackerN=frame=keysAt=keyCount=0;page[0]=0;memset(&received,0,sizeof received);
    keys[keyCount++]=0;keys[keyCount++]=0;trackerStep(0,0,0,0);keys[keyCount++]=K_B;
    ltShow(&r,0);assert(frame==1&&keysAt==keyCount&&received.seen==1);
    trackerMode=0;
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
    exerciseHouse();exerciseHouseReview();exerciseHouseWire();
    for(int kind=0;kind<3;kind++){exerciseReview(kind);exerciseChecklist(kind);}
    const char*fixture=getenv("BORE_CROSSPORT_FIXTURE");
    if(fixture&&!strcmp(fixture,"1")){
        fixtureGroup=0;exercise(0,0,10,15);
        fixtureGroup=1;exercise(1,0,9,5);
        fixtureGroup=2;exercise(2,0,9,5);
        fixtureGroup=3;exerciseHouse();
        fixtureGroup=-1;
    }
    puts("Copied-page guide: all three card lengths, toggling, skipped marks, wraparound, completion, new-session reset and unchanged packet bytes passed");
    puts("Original export: all six resident/card-size routes, household companion, bidirectional link review, age warnings, maximum-size wire round trips and all 15 selected-card review pages passed");
}
'''
with tempfile.TemporaryDirectory() as d:
    src=Path(d)/"export.c"
    # The enum is needed before the fixture's declarations.
    src.write_text(ENUM+"\n"+PRE+TEST)
    exe=Path(d)/"export"
    subprocess.run([os.environ.get("CC","cc"),"-std=c11","-O2","-fno-pie","-no-pie","-fsanitize=address,undefined","-fno-sanitize-recover=all","-I"+str(ROOT/"source"),str(src),"-o",str(exe)],check=True)
    subprocess.run([str(exe)],check=True,env=dict(os.environ,ASAN_OPTIONS="detect_leaks=0"))
