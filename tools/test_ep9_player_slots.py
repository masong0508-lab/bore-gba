#!/usr/bin/env python3
"""Exercise the production player-slot serializer, parser, allocation and reload.

The cartridge's save chip and unrelated gameplay subsystems are represented
by deterministic host fixtures. The chunk writer, header/checksum, slot scan,
player-file allocation, two-pass parser and player load are extracted directly
from the native source. No substitute implementation of those routines.
"""
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SLOTS = (ROOT / "source/slots.h").read_text()
SAVE = (ROOT / "source/savegame.h").read_text()


def fn(source, name):
    # Match the definition, not a forward declaration. These routines either
    # end on their first line or have a closing brace at column zero.
    m = re.search(r"^static [^\n;]*\b" + re.escape(name) +
                  r"\([^;\n]*\)\s*\{[^\n]*", source, re.M)
    assert m, name
    first = m[0].split("//", 1)[0]
    if first.count("{") == first.count("}"):
        return m[0]
    end = re.search(r"^}", source[m.end():], re.M)
    assert end, name
    return source[m.start():m.end()+end.end()]


def span(source, start, end):
    a = source.index(start)
    return source[a:source.index(end,a)]


PREFIX = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define BORE_NATIVE_EP9 1
#define EWRAM_BSS
#include "ep9_passport.h"
#include "night_record.h"
#include "watch_record.h"
typedef uint8_t u8;
typedef int8_t s8;
typedef uint16_t u16;
typedef uint32_t u32;
enum { MW=40, MH=40, SLOT_BASE=8192, SLOT_SZ=2048, SLOT_HDR=32,
       SLOT_NAME=10, SLOT_MAX=12, SLOT_N=12, SLK_ROOM=0, SLK_PLAYER=4, SLK_KING=5,
       SLE_OK=0, SLE_EMPTY=-1, SLE_BAD=-2, SLE_BIG=-3, SLE_FMT=-5,
       SLE_NOSRAM=-8, SLE_NOROOM=-9 };
#define SLO(s) (SLOT_BASE+(u32)(s)*SLOT_SZ)
static u8 battery[32768];
#define SRAM_BASE battery
static int svErr, failAt=-1, commits;
static u8 svRd(u32 o){assert(o<sizeof battery);return battery[o];}
static volatile u8 *svPtr(u32 o){assert(o<sizeof battery);return battery+o;}
static void svWr(u32 o,int b){
 assert(o<sizeof battery);
 if(failAt>=0&&o>=(u32)failAt&&o<(u32)failAt+SLOT_SZ){svErr=1;return;}
 battery[o]=(u8)b;
}
static void svErase(u32 o,u32 n){assert(o+n<=sizeof battery);memset(battery+o,255,n);}
static void svCommit(void){commits++;}
static u8 sgPid,slHPid;
static int sgDirty;
static Ep9Passport ep9Passport;
static NightRecord nightRecord;
static WatchRecord watchRecord;
#define SLC_PERSON 'C'
#define SLC_LIFE 'L'
#define SLC_STATS 'T'
enum { SK_N=8, LS_N=4, LS_CH=2, WD_OFF=128, WD_LEN=8,
       STORY_OFF=192, STB_OFF=208, BF_LEN=8, GO_LEN=20,
       EX_LEN=9, TK_LEN=4, SIM_BLOCK=16, STY_TVSHOW=1, HH_MAX=7, SL_HH_LEN=32 };
#define SIM_SRAM (battery+256)
#define SL_HHBLK (battery+512)
static u16 pDna,pUnl,vTix;
static u8 skPts[SK_N],bdOwn,goStage,bfWins,bfChamp;
static struct {u8 fl,stage;} go;
#define GF_ON 1
static u32 lsFlat[LS_N*LS_CH];
static int lsInit,lsDirty,sgPlHome,sgPlCur,sgPlSlot,stId,stCh,stKidDay,stShown;
static u16 sgPlKey;
static int twKeep,sprKey,hhKey[HH_MAX],lscore,simLastScore;
static char hhPName[11]="PLAYER";
static u8 person[25],familyState[SL_HH_LEN],lifeState[SIM_BLOCK],mission[EX_LEN];
static int extraMem,restoreFails,applies,enterTown;
static int simsCheck(volatile u8*p){(void)p;return 1;}
static int hhBlockLen(volatile u8*p,int n){return n==SL_HH_LEN&&p[0]=='H'?n:0;}
static int hhRestore(volatile u8*p,int n){
 if(restoreFails||!hhBlockLen(p,n))return 0;
 for(int i=0;i<n;i++)familyState[i]=p[i];
 applies++;return 1;
}
static void hhLoad(void){memset(familyState,0,sizeof familyState);}
static void simsSaveNow(void){memcpy(SIM_SRAM,lifeState,sizeof lifeState);}
static void hhSave(void){memcpy(SL_HHBLK,familyState,sizeof familyState);}
#define NOOP(name) static void name(void){}
NOOP(ageSave) NOOP(persSave) NOOP(stSave) NOOP(skReset) NOOP(lsReset)
NOOP(memReset) NOOP(wdClear) NOOP(wdSave) NOOP(exHClearAll) NOOP(bdSave)
NOOP(goClear) NOOP(goSave) NOOP(bfSave) NOOP(tkSave) NOOP(stLoad)
NOOP(ageLoad) NOOP(hhSlotsFree) NOOP(moodReset) NOOP(skSave) NOOP(lsSave)
NOOP(exSave) NOOP(stbSet)
static void exClear(void){memset(mission,0,sizeof mission);}
static void stmPut(int n){battery[220]=(u8)n;}
static void fxGhostLoad(volatile u8*p){(void)p;}
static void fxGhostSave(volatile u8*p){for(int i=0;i<12;i++)p[i]=0;}
static int wdLoadFrom(volatile u8*p){(void)p;return 1;}
static int bfLoadFrom(volatile u8*p){(void)p;return 1;}
static int goUnpack(volatile u8*p){(void)p;return 1;}
static int bdLoadFrom(volatile u8*p){bdOwn=p[0];return 1;}
static int exLoadFrom(volatile u8*p){for(int i=0;i<EX_LEN;i++)mission[i]=p[i];return 1;}
static int tkLoadFrom(volatile u8*p){(void)p;return 1;}
static int sgDecMems(volatile u8*p,int n,int apply){(void)apply;return n>=1&&p[0]==1;}
static void sgEnterTown(void){enterTown++;}
'''

FIXTURES = r'''
static void bytes(SlW*w,const u8*p,int n){for(int i=0;i<n;i++)slwPut(w,p[i]);}
static void zeros(SlW*w,int n){for(int i=0;i<n;i++)slwPut(w,0);}
static void sgEncPlace(SlW*w){slwPut(w,1);slwPut(w,3);slwPut(w,4);slwPut(w,5);slwPut16(w,0x1234);}
static void slEncPerson(SlW*w){bytes(w,person,sizeof person);}
static int slDecPerson(SlR*r,int apply){
 if(r->len!=sizeof person||r->p[0]!=17)return 0;
 if(apply){for(unsigned i=0;i<sizeof person;i++)person[i]=r->p[i];applies++;}
 return 1;
}
static void slEncLife(SlW*w){bytes(w,lifeState,sizeof lifeState);}
static int slDecLife(SlR*r,int apply){
 if(r->len!=sizeof lifeState)return 0;
 if(apply){for(unsigned i=0;i<sizeof lifeState;i++)lifeState[i]=r->p[i];applies++;}
 return 1;
}
static void sgEncDna(SlW*w){slwPut16(w,pDna);slwPut16(w,pUnl);}
static void sgEncFamily(SlW*w){bytes(w,familyState,sizeof familyState);}
static void sgEncStory(SlW*w){slwPut(w,'S');slwPut(w,'Y');zeros(w,10);}
static void sgEncGhost(SlW*w){zeros(w,12);}
static void sgEncSkills(SlW*w){bytes(w,skPts,SK_N);}
static void sgEncWeed(SlW*w){zeros(w,WD_LEN);}
static void sgEncExp(SlW*w){bytes(w,mission,EX_LEN);}
static void sgEncBoard(SlW*w){slwPut(w,bdOwn);zeros(w,3);}
static void sgEncGotchi(SlW*w){zeros(w,GO_LEN);}
static void sgEncArcade(SlW*w){zeros(w,BF_LEN);}
static void sgEncTix(SlW*w){zeros(w,TK_LEN);}
static void sgEncStats(SlW*w){zeros(w,4*LS_N*LS_CH);}
static void sgEncMems(SlW*w){slwPut(w,1);zeros(w,extraMem);}
'''

TESTS = r'''
static NightProgress makeNight(unsigned seed){
 NightProgress p={0};
 int bay=seed%NIGHT_BAYS;
 p.best[bay]=4;p.gold=1u<<bay;p.clean=p.gold;
 return p;
}
static void setup(int id,unsigned seed,const char*card){
 sgPid=(u8)id;
 ep9PassportReset(&ep9Passport,sgPid);
 nightRecordReset(&nightRecord,sgPid);
 watchRecordReset(&watchRecord,sgPid);
 if(card){
  assert(ep9PassportStore(&ep9Passport,sgPid,card));
  NightProgress p=makeNight(seed);assert(nightRecordStore(&nightRecord,sgPid,&p));
  unsigned board=seed%WATCH_BOARDS;watchRecord.best[board]=watchPar[board];
 }
 for(unsigned i=0;i<sizeof person;i++)person[i]=(u8)(seed+i*3);
 person[0]=17;
 for(unsigned i=0;i<sizeof lifeState;i++)lifeState[i]=(u8)(seed+i*5);
 for(unsigned i=0;i<sizeof familyState;i++)familyState[i]=(u8)(seed+i*7);
 familyState[0]='H';
 for(unsigned i=0;i<sizeof mission;i++)mission[i]=(u8)(seed+i*11);
 pDna=(u16)seed;pUnl=(u16)(seed*2);
 extraMem=0;sgDirty=1;
}
static void expect(int id,unsigned seed,const char*card){
 assert(sgPid==id&&!sgDirty&&pDna==seed&&pUnl==seed*2);
 assert(person[0]==17&&familyState[0]=='H');
 for(unsigned i=1;i<sizeof person;i++)assert(person[i]==(u8)(seed+i*3));
 for(unsigned i=0;i<sizeof lifeState;i++)assert(lifeState[i]==(u8)(seed+i*5));
 for(unsigned i=1;i<sizeof familyState;i++)assert(familyState[i]==(u8)(seed+i*7));
 for(unsigned i=0;i<sizeof mission;i++)assert(mission[i]==(u8)(seed+i*11));
 assert(ep9PassportPresent(&ep9Passport,sgPid)==(card!=0));
 if(card)assert(!strcmp(ep9Passport.code,card));
 assert(nightRecordPresent(&nightRecord,sgPid)==(card!=0));
 if(card){NightProgress expected=makeNight(seed);assert(nightProgressEqual(&nightRecord.progress,&expected));}
 assert(watchRecordPresent(&watchRecord,sgPid)==(card!=0));
 for(int i=0;i<WATCH_BOARDS;i++)assert(watchRecord.best[i]==(card&&i==(int)(seed%WATCH_BOARDS)?watchPar[i]:0));
}
static int load(int id){
 slScan();int slot=sgFind(id);assert(slot>=0);
 return sgLoadPlayer(slot);
}
static void reboot(void){
 memset(person,0,sizeof person);memset(familyState,0,sizeof familyState);
 memset(lifeState,0,sizeof lifeState);memset(mission,0,sizeof mission);
 ep9PassportReset(&ep9Passport,0);nightRecordReset(&nightRecord,0);watchRecordReset(&watchRecord,0);sgPid=0;sgDirty=0;pDna=pUnl=0;
 memset(slI,0,sizeof slI);memset(slGood,0,sizeof slGood);
 memset(slOwner,0,sizeof slOwner);
}
static int chunk_offset(const volatile u8*p,int len,int tag){
 for(int at=0;at+3<=len&&p[at];){
  if(p[at]==tag)return at;
  at+=3+(p[at+1]|p[at+2]<<8);
 }
 return -1;
}
static void damaged(int slot,int tag,int duplicate){
 SlInfo i;assert(slInfo(slot,&i));
 u8 body[SLOT_SZ];
 int size=tag=='J'?WATCH_RECORD_BYTES+3:tag=='N'?NIGHT_RECORD_BYTES+3:12;
 assert(i.span==1&&i.len+size<=(int)sizeof body);
 volatile u8*p=SLB(slot)+SLOT_HDR;
 for(int n=0;n<i.len;n++)body[n]=p[n];
 int at=chunk_offset(body,i.len,tag);assert(at>=0);
 int n=i.len;
 if(duplicate){memcpy(body+n-1,body+at,size);n+=size;body[n-1]=0;}
 else body[at+3]=2; /* wrong version, valid outer checksum */
 for(int k=0;k<n;k++)svWr(SLO(slot)+SLOT_HDR+k,body[k]);
 slHPid=i.pid;slHeader(slot,SLK_PLAYER,1,0,n,slSumOf(body,n),i.seq,i.name);
}
int main(void){
 const char *a="22222S3Y",*b="5ZZZZZZY";
 memset(battery,255,sizeof battery);
 setup(1,33,a);assert(!sgSaveI());
 setup(2,77,b);assert(!sgSaveI());
 setup(3,121,0);assert(!sgSaveI()); /* legacy file: no V chunk */
 reboot();
 assert(!load(1));expect(1,33,a);
 assert(!load(2));expect(2,77,b);
 assert(!load(3));expect(3,121,0);
 assert(!load(1));expect(1,33,a);
 /* Write a new trip into a fresh slot, not the other player's record. */
 assert(ep9PassportStore(&ep9Passport,1,b));
 slScan();int old=sgFind(1);u8 snapshot[SLOT_SZ];
 memcpy(snapshot,battery+SLO(old),sizeof snapshot);
 int freeSlot=-1;
 for(int s=0;s<SLOT_N;s++)if(slOwner[s]<0){freeSlot=s;break;}
 assert(freeSlot>=0);failAt=(int)SLO(freeSlot);
 assert(sgSaveI()==SLE_NOSRAM);
 assert(!memcmp(snapshot,battery+SLO(old),sizeof snapshot));
 failAt=-1;
 assert(!load(1));expect(1,33,a);
 assert(ep9PassportStore(&ep9Passport,1,b));assert(!sgSaveI());
 reboot();assert(!load(1));expect(1,33,b);assert(!load(2));expect(2,77,b);
 /* Late household failure must not replace the outgoing passport. */
 Ep9Passport before=ep9Passport;NightRecord beforeNight=nightRecord;WatchRecord beforeWatch=watchRecord;restoreFails=1;
 assert(load(1)==SLE_FMT);restoreFails=0;
 assert(!memcmp(&before,&ep9Passport,sizeof before)&&sgPid==2);
 assert(nightRecord.owner==beforeNight.owner&&nightProgressEqual(&beforeNight.progress,&nightRecord.progress));
 assert(!memcmp(&beforeWatch,&watchRecord,sizeof watchRecord));
 assert(!load(2));expect(2,77,b);
 /* The malformed trip is rejected in the first, non-applying pass. */
 slScan();int bad=sgFind(1);
 memcpy(snapshot,battery+SLO(bad),sizeof snapshot);
 int applied=applies;
 for(int kind=0;kind<3;kind++)for(int duplicate=0;duplicate<2;duplicate++){
  damaged(bad,kind==2?'J':kind?'N':'V',duplicate);
  assert(sgLoadPlayer(bad)==SLE_FMT&&applies==applied);
  assert(!memcmp(&before,&ep9Passport,sizeof before)&&sgPid==2);
  assert(nightRecord.owner==beforeNight.owner&&nightProgressEqual(&beforeNight.progress,&nightRecord.progress));
 assert(!memcmp(&beforeWatch,&watchRecord,sizeof watchRecord));
  memcpy(battery+SLO(bad),snapshot,sizeof snapshot);
 }
 assert(!sgDeletePid(1));assert(!sgDeletePid(2));
 assert(!ep9PassportPresent(&ep9Passport,2)&&!nightRecordPresent(&nightRecord,2)&&!watchRecordPresent(&watchRecord,2)&&!sgPid);
 /* A nearly full old single-slot player cannot silently be overwritten
    when the optional 12-byte chunk requires a second slot. */
 memset(battery,255,sizeof battery);setup(1,19,0);
 /* Stage the exact same household/life bytes as sgSaveI before measuring. */
 simsSaveNow();hhSave();
 SlW dry;slwInit(&dry,0,1<<20);sgBuild(&dry);
 extraMem=SLOT_SZ-SLOT_HDR-8-dry.pos;assert(extraMem>0);
 assert(!sgSaveI());slScan();old=sgFind(1);assert(old==0&&slI[old].span==1);
 memcpy(snapshot,battery+SLO(old),sizeof snapshot);
 for(int s=1;s<SLOT_N;s++){
  slOpen(s,1);svWr(SLO(s)+SLOT_HDR,0);slHeader(s,SLK_ROOM,1,0,1,0,1,"ROOM");
 }
 assert(ep9PassportStore(&ep9Passport,1,a));
 assert(sgSaveI()==SLE_NOROOM);
 assert(!memcmp(snapshot,battery+SLO(old),sizeof snapshot));
 ep9PassportReset(&ep9Passport,1);
 NightProgress progress=makeNight(19);assert(nightRecordStore(&nightRecord,1,&progress));
 assert(sgSaveI()==SLE_NOROOM);
 assert(!memcmp(snapshot,battery+SLO(old),sizeof snapshot));
 nightRecordReset(&nightRecord,1);watchRecordReset(&watchRecord,1);watchRecord.best[0]=watchPar[0];
 assert(sgSaveI()==SLE_NOROOM);
 assert(!memcmp(snapshot,battery+SLO(old),sizeof snapshot));
 reboot();assert(!load(1));expect(1,19,0);
 puts("Production slot writer/parser: EP5/EP8/EP9 player reload, legacy file, retry, duplicate rejection, failed household load, delete and capacity guards passed");
 return 0;
}
'''


def main():
    chunks = "\n".join(re.findall(r"^#define SLC_\w+.*", SAVE, re.M))
    writer = span(SLOTS, "typedef struct { u32 off; int pos,cap,over;", "\n// ----------",)
    # The exact reader/writer definitions end at the checksum helper.
    writer = writer[:writer.index("static int slSumOf")]
    writer += fn(SLOTS, "slSumOf")
    header = span(SLOTS, "typedef struct { u8 ok,kind,span,has,mw,mh;", "static int slActive(")
    native = "\n".join((PREFIX,chunks,writer,fn(SLOTS,"slChunk"),header,
                         fn(SLOTS,"slHdrWrite"),fn(SLOTS,"slHeader"),fn(SLOTS,"slVerify"),
                         "static void slDelete(int s){svWr(SLO(s),0);svWr(SLO(s)+1,0);}",
                         FIXTURES,fn(SAVE,"sgEncTrip"),fn(SAVE,"sgEncNight"),fn(SAVE,"sgEncWatch"),fn(SAVE,"sgBuild"),fn(SAVE,"sgFind"),
                         fn(SAVE,"sgSaveI"),fn(SAVE,"sgParse"),fn(SAVE,"sgLoadPlayer"),
                         fn(SAVE,"sgDeletePid"),TESTS))
    with tempfile.TemporaryDirectory() as tmp:
        source=Path(tmp)/"ep9_slot.c"
        exe=Path(tmp)/"ep9_slot"
        source.write_text(native)
        subprocess.run([os.environ.get("CC","cc"),"-std=c11","-O2","-g",
                        "-fsanitize=address,undefined","-fno-sanitize-recover=all",
                        "-fno-pie","-no-pie","-I",str(ROOT/"source"),str(source),"-o",str(exe)],check=True)
        subprocess.run([str(exe)],env=dict(os.environ,ASAN_OPTIONS="detect_leaks=0"),check=True)


if __name__ == "__main__":
    main()
