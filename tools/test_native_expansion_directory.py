#!/usr/bin/env python3
"""Replay the actual native nine-pack directory with isolated UI boundaries."""
from pathlib import Path
import os
import subprocess
import tempfile
ROOT=Path(__file__).resolve().parents[1]
source=(ROOT/"source/expand.h").read_text()
actual=source[source.index("static void exAllPacks(void){"):source.index("\n#endif\nstatic void exStoryTile",source.index("static void exAllPacks(void){"))]
prefix=r'''
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "ep9_passport.h"
#include "night_record.h"
#include "watch_record.h"
enum {XP_SPACE,XP_ZOMB,XP_WAR,XP_FIGHT,XP_GOTCHI,XP_EPI,XP_BASE,XP_KING,XP_N};
static unsigned installed,owner=7;
static unsigned char sgPid=7,exP,exModal;
static int menuInit,selected,menus,expectedCursor=-1;
static int enteredPack=-1,nightCalls,tramCalls,legacyCalls,archiveCalls,shelfCalls,toasts,missionReads;
static NightRecord nightRecord;
static WatchRecord watchRecord;
static Ep9Passport ep9Passport;
static const int order[9]={XP_SPACE,XP_ZOMB,XP_WAR,XP_FIGHT,-1,XP_KING,XP_GOTCHI,XP_EPI,-1};
static const int counts[XP_N]={5,5,10,5,15,20,10,16};
static char *slCat(char*d,const char*s){while((*d=*s++))d++;return d;}
static char *slNum(char*d,int n){return d+sprintf(d,"%d",n);}
static int xpHave(int p){assert(p>=0&&p<XP_N);return (installed>>p)&1u;}
static int exPackDone(int p){assert(xpHave(p));missionReads++;return counts[p]-1;}
static int exPackPlay(int p){assert(xpHave(p));missionReads++;return counts[p];}
static void ltExport(void){legacyCalls++;}
static void exLegacyArchive(void){archiveCalls++;}
static void exShelf(int in){assert(in);shelfCalls++;}
static void nightOpenNative(void){assert(xpHave(XP_FIGHT));nightCalls++;}
static void ep9OpenNative(void){tramCalls++;}
static void exPackScreen(int p,int in){assert(in&&p>=0&&p<XP_N);enteredPack=p;}
static void toast(const char*s){assert(!strcmp(s,"INSTALL BORTUA FIGHTER FIRST"));toasts++;}
static int menu(const char*title,const char*const*rows,int n){
 assert(!strcmp(title,"EXPANSION PACKS 1-9")&&n==13);
 if(expectedCursor>=0){assert(menuInit==expectedCursor);expectedCursor=-1;}
 for(int i=0;i<9;i++){
  assert(rows[i][0]=='1'+i&&rows[i][1]==' '&&strlen(rows[i])<48);
  if(order[i]>=0){
   if(xpHave(order[i])){char count[12];sprintf(count,"%d/%d",counts[order[i]]-1,counts[order[i]]);assert(strstr(rows[i],count));}
   else assert(strstr(rows[i],"PATCH"));
  }
 }
 assert(strstr(rows[4],"5 Doin' BorverTime")&&strstr(rows[8],"9 Bore 1.5"));
 if(!xpHave(XP_FIGHT))assert(strstr(rows[4],"NEEDS EP4"));
 else assert(strstr(rows[4],sgPid==owner?"2/30 G1 C1":"0/30 G0 C0"));
 if(xpHave(XP_EPI)&&sgPid==owner)assert(strstr(rows[7],"W2 G1"));
 else assert(!strstr(rows[7],"W2 G1"));
 assert(strstr(rows[8],sgPid==owner?"DAY 31 ENCORE":"NEW TRIP"));
 assert(!strcmp(rows[9],"LEGACY TRANSFER TO BORE 2")&&!strcmp(rows[10],"EXPORT EXPANSION HISTORY")&&!strcmp(rows[11],"CLASSIC PACK SHELF"));
 return menus++?12:selected;
}
'''
tests=r'''
static void run(int choice){
 selected=choice;menus=nightCalls=tramCalls=legacyCalls=archiveCalls=shelfCalls=toasts=missionReads=0;
 enteredPack=-1;exModal=0;exAllPacks();
 assert(menus==2);
 if(choice==4)assert(nightCalls==xpHave(XP_FIGHT)&&toasts==!xpHave(XP_FIGHT));
 else if(choice==8)assert(tramCalls==1);
 else if(choice==9)assert(legacyCalls==1);
 else if(choice==10)assert(archiveCalls==1);
 else if(choice==11)assert(shelfCalls==1);
 else assert(enteredPack==order[choice]);
}
int main(void){
 NightProgress p={0};p.best[0]=4;p.best[29]=29;p.gold=p.clean=1;
 assert(nightRecordStore(&nightRecord,7,&p));assert(ep9PassportStore(&ep9Passport,7,"5ZZZZZZY"));
 watchRecordReset(&watchRecord,7);watchRecord.best[0]=watchPar[0];watchRecord.best[1]=watchPar[1]+4;
 WatchRecord savedWatch=watchRecord;
 NightRecord savedNight=nightRecord;Ep9Passport savedTram=ep9Passport;
 int cases=0;
 for(int mask=0;mask<256;mask++){
  installed=(unsigned)mask;
  for(int i=0;i<12;i++){run(i);cases++;}
 }
 installed=255;exP=XP_KING+1;expectedCursor=5;run(9);
 sgPid=8;run(4);run(8);
 assert(!memcmp(&savedNight,&nightRecord,sizeof nightRecord)&&!memcmp(&savedTram,&ep9Passport,sizeof ep9Passport)&&!memcmp(&savedWatch,&watchRecord,sizeof watchRecord));
 printf("Native nine-pack directory: %d installation/selection routes, correct episode progress, owner isolation and active mission cursor passed\n",cases);
}
'''
with tempfile.TemporaryDirectory() as d:
 c=Path(d)/"directory.c";exe=Path(d)/"directory";c.write_text(prefix+actual+tests)
 subprocess.run([os.environ.get("CC","cc"),"-std=c11","-O2","-fno-pie","-no-pie","-fsanitize=address,undefined","-fno-sanitize-recover=all","-I"+str(ROOT/"source"),str(c),"-o",str(exe)],check=True)
 subprocess.run([str(exe)],check=True,env=dict(os.environ,ASAN_OPTIONS="detect_leaks=0"))
