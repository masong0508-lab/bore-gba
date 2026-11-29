#!/usr/bin/env python3
"""Run the GBA save probe, household load, and skate ledgers against actual SRAM bytes."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = root / "source"
save = (source / "save.h").read_text()
goals = (source / "goals.h").read_text()
game = (source / "main.c").read_text()
house = (source / "house.h").read_text()
slots = (source / "slots.h").read_text()
players = (source / "savegame.h").read_text()
bank = (source / "households.h").read_text()


def section(source_text, start, end):
    first = source_text.index(start)
    return source_text[first:source_text.index(end, first)]


def macros(source_text, *names):
    lines = source_text.splitlines()
    return "\n".join(line for line in lines
                     if any(line.startswith(f"#define {name} ") for name in names))


fixture = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;
typedef int32_t s32;
#define EWRAM_BSS
#define IWRAM_THUMB
static u8 chip[131072], svLow[4096];
static volatile u8 *svBase=chip;
#define SRAM_BASE svBase
#define SVB chip
enum { SV_SRAM=1, SV_FLASH=2 };
static u8 svType=SV_SRAM, svErr;
static u32 svSize=32768, svScr;
static int svBank;
static void svWaitFrames(int n){}
static void flBankRaw(int n){}
static int flProgRaw(int a,int v){ chip[a]=(u8)v; return 1; }
static void svShadLoad(void){}
static void svRecover(void){}
static int nbOk=1, money;
static struct { int cur; u16 key; } nbT;
#define nbKey(t) ((t)->key)
#define CL_ON 1
static void simMoneyAdd(int n){ money+=n; }
static char* simCat(char* a,const char* b){ strcpy(a,b); return a+strlen(a); }
static char* simCatN(char* a,int n){ return a+sprintf(a,"%d",n); }
'''

actual_map = "\n".join((
    macros(save, "SV_BK", "SV_BK_OLD", "SV_SEC", "SV_LOW0", "SV_LOWN",
           "GV_OFF", "GV_LEN", "GV_SEED"),
    macros(game, "STORY_OFF", "SET_OFF", "OPT_OFF"),
    macros(slots, "SLOT_DIR", "SL_HH_OFF", "SL_HH_LEN", "SL_TG_OFF", "SL_TG_LEN",
           "SL_TG_MARK", "SL_GP_OFF", "SL_GP_LEN", "SL_GP_MARK", "SL_LN_OFF",
           "SL_LN_OFF_OLD", "SL_HH_ACTIVE_MAX",
           "SLOT_BASE", "SLOT_SZ"),
    macros((source / "timedrun.h").read_text(), "TRN_OFF", "TRN_LEN"),
    macros((source / "neighborhood.h").read_text(), "NB_LOTS"),
    macros(house, "HH_FY_OFF"),
))

save_code = "\n".join((
    section(save, "IWRAM_THUMB static void flCmd", "IWRAM_THUMB static int flWait"),
    section(save, "static void svBankTo", "static int svEraseSec"),
    section(save, "static void svInit", "static const char* svName"),
))
goal_code = section(goals, "#define TG_OFF", "static void tgMark")
cases = r'''
static void clearChip(void){
    memset(chip,0,sizeof chip); money=0; nbT.key=42; nbT.cur=5;
}
static void formatsLegacy(u8 tg[39],u8 gp[15]){
    /* Town 42 has a tape and a gap on lot 5. Use known pre-upgrade offsets. */
    memset(tg,0,39); tg[0]='G'; tg[1]='V'; tg[2]=42; tg[4]=32; tg[6]=32; tg[38]=0xba;
    memset(gp,0,15); gp[0]='G'; gp[1]='2'; gp[2]=42; gp[4]=32; gp[14]=0x91;
}
static void migrateBootProbe(void){
    clearChip();
    chip[4840]='S'; chip[4841]='K'; chip[4842]=0xa1; chip[4843]=0xb2;
    svInit();
    assert(chip[0x2aaa]==0xa1 && chip[0x5555]==0xb2);
    assert(svWr(0x2aaa,0xc3) && svWr(0x5555,0xd4));
    tgSeen(); tgDone(TGF_TAPE); tgGap(5);
    svInit(); tgSeen();
    if(chip[0x2aaa]!=0xc3 || chip[0x5555]!=0xd4){
        fprintf(stderr,"skate goals corrupted old SRAM probe backup on reboot\n");
        assert(0);
    }
    assert(tgFound() && gpDone(nbT.cur));
    tgDone(TGF_TAPE); tgGap(5); assert(money==3400);
}
static void importLegacyLedgers(void){
    clearChip();
    u8 tg[39],gp[15];
    formatsLegacy(tg,gp);
    memcpy(chip+4825,tg,sizeof tg); memcpy(chip+4976,gp,sizeof gp);
    svInit(); goalBoot();
    assert(!memcmp(chip+4825,tg,sizeof tg) && !memcmp(chip+4976,gp,sizeof gp));
    tgSeen(); assert(tgFound() && gpDone(nbT.cur));
    tgDone(TGF_TAPE); tgGap(5); assert(!money);
    nbT.cur=47;
    tgSeen(); tgDone(TGF_TAPE); tgGap(5); assert(money==3400);
    svInit(); goalBoot();
    tgSeen(); assert(tgFound() && gpDone(nbT.cur));
    nbT.cur=5; tgSeen(); assert(tgFound() && gpDone(nbT.cur));
    chip[6898]^=1; chip[6925]^=1;
    svInit(); goalBoot();
    tgSeen(); assert(!tgFound() && !gpDone(nbT.cur));
}
static void ignoreAccidentalBackupTag(void){
    clearChip();
    u8 tg[39],gp[15];
    formatsLegacy(tg,gp);
    /* The overlapping bytes can look exactly like SK in a legitimate GV. */
    tg[14]=1; tg[15]='S'; tg[16]='K'; tg[17]=0xa1; tg[18]=0xb2;
    unsigned checksum=0x50;
    for(unsigned i=2;i<38;i++) checksum+=tg[i];
    tg[38]=(u8)checksum;
    memcpy(chip+4825,tg,sizeof tg);
    svInit(); goalBoot(); tgSeen();
    assert(!memcmp(chip+4825,tg,sizeof tg) && tgFound());
    assert(chip[0x2aaa]!=0xa1 && chip[0x5555]!=0xb2);
}
static void legacyGoalsSurviveAnOldHouseholdTail(void){
    clearChip();
    u8 tg[39],gp[15];
    formatsLegacy(tg,gp);
    memcpy(chip+4825,tg,sizeof tg); memcpy(chip+4976,gp,sizeof gp);
    writeShortHouseholdOverLegacyTail();
    svInit(); hhLoad(); goalBoot(); tgSeen();
    assert(tgFound() && gpDone(nbT.cur));
    tgDone(TGF_TAPE); tgGap(5); assert(!money);
    chip[6800]=0; chip[6900]='X';  /* Lost regular magic, damaged gap version. */
    svInit(); goalBoot(); tgSeen();
    assert(!tgFound() && !gpDone(nbT.cur));
    assert(!memcmp(chip+4825,tg,sizeof tg) && !memcmp(chip+4976,gp,sizeof gp));
}
static void keepFamilyAnnex(void){
    clearChip();
    /* A valid FY annex is separate from G2. Its ages and pending child survive. */
    u8 annex[16]={'F','Y',12,19,0,0,0,0,0,3,0,1,0x73,2,0,0};
    u8 checksum=0x46;
    for(unsigned i=2;i<15;i++) checksum=(u8)(3*checksum+annex[i]);
    annex[15]=checksum;
    memcpy(chip+4976,annex,sizeof annex);
    goalBoot(); tgSeen(); tgDone(TGF_TAPE); tgGap(5);
    assert(!memcmp(chip+4976,annex,sizeof annex));
    assert(hhFyOk(chip+4976,0x73,2));
    assert(gpDone(nbT.cur));
}
static void keepThreeTownsPerLedger(void){
    clearChip();
    for(u16 town=1;town<=3;town++){
        nbT.key=town; nbT.cur=47;
        tgSeen(); tgDone(TGF_TAPE); tgGap(5);
    }
    assert(money==10200);
    for(u16 town=1;town<=3;town++){
        nbT.key=town; tgSeen(); assert(tgFound() && gpDone(47));
        tgDone(TGF_TAPE); tgGap(5);
    }
    assert(money==10200);
    /* Move town 1 ahead in the ordinary ledger only, then add a fourth. */
    nbT.key=1; tgSeen(); tgDone(TGF_SCORE);
    nbT.key=4; tgSeen(); tgGap(5);
    nbT.key=1; assert(!gpDone(47)); tgSeen(); assert(tgFound());
    nbT.key=2; assert(gpDone(47)); tgSeen(); assert(!tgFound());
}
int main(void){
    compactActiveHousehold();
    importHouseholdSlotWithoutOverwritingGoals();
    importPlayerWithoutOverwritingGoals();
    restoreBankWithoutOverwritingGoals();
    restoreOriginalFamilyLifeBank();
    restoreStandaloneFamilyLifeSlot();
    refuseDamagedBankWithoutReplacingLiveData();
    legacyGoalsSurviveAnOldHouseholdTail();
    migrateBootProbe();
    importLegacyLedgers();
    ignoreAccidentalBackupTag();
    keepFamilyAnnex();
    keepThreeTownsPerLedger();
    puts("GBA skate ledgers preserve reboot, authentic legacy bytes and independent town history");
}
'''

house_types = "\n".join((
    section(game, "enum { LK_SHAPE", "static inline int slidePos"),
    *(line for line in game.splitlines()
      if line.startswith(("enum { AG_BABY", "enum { SX_FEMALE", "enum { AS_FORTUNE",
                          "enum { TR_NEAT"))),
    macros(game, "FLR_N", "HP_MAX"),
    macros(house, "HH_MAX", "HH_MAX9", "HH_MAXOLD", "HH_NM", "HH_PATH", "PET_MAX", "PET_B",
           "HU_N", "TW_N", "GU0", "RU_N", "NR_N", "NR_B", "NR_MARK", "HH_OFF"),
    *(line for line in house.splitlines()
      if line.startswith(("enum { HA_IDLE", "enum { HN_FOOD", "typedef struct { u8 lot, mem"))),
    section(house, "typedef struct {\n    u8 look", "static u16 hhUp"),
    section(house, "static signed char relD", "static const char* const kinNm"),
    section(house, "static int kinSex(int r)", "// TOWN RELATIONSHIPS"),
))
house_fixture = r'''
/* The parser's UI and live foreign Sims aren't needed to load saved records. */
enum { XO_MULTIFL, SLE_OK=0, SLE_EMPTY=-1, SLE_BAD=-2, SLE_FMT=-5, SLK_HHOLD=2 };
static u8 xo[]={1}, look[LK_N], hhFl[HH_MAX], hhFlLd[HH_MAX], twHas[TW_N];
static int hhPUid;
static char hhPName[HH_NM], hhPLast[HH_NM];
static NrE nrT[NR_N];
static u8 nrN;
static u16 nrKey;
#define TW_V(k) (HH_MAX-1-(k))
static void nrSync(void){}
static void nrGuestIn(int k){}
static void prSave(void){}
static void stUidMap(const u8 *map,int len){}
static int rnd8(void){ return 123; }
static int sexGuess(const u8 *sim){ return SX_NB; }
static int uSex(int uid){ return SX_NB; }
static int petSaveTo(volatile u8 *m){ m[0]=0; return 1; }
static int petLoadFrom(volatile u8 *m,int n,int avail){ return m?1:0; }
static void svCommit(void){}
typedef struct { int len,kind,sum,pid; } SlInfo;
static SlInfo importedFile;
static int slInfo(int slot,SlInfo *info){ *info=importedFile; return slot==0; }
#define SLOT_HDR 32
#define SLB(slot) (SVB+SLOT_BASE)
#define SL_HHBLK (SRAM_BASE+SL_HH_OFF)
'''
house_code = section(house, "#define HH_REC", "static int hhMoveIn")
load_slot = section(slots, "static int slLoadHH(int slot){", "static void slDelete")
family_cases = r'''
static void clearChip(void);
static int legacyHousehold(u8 *p){
    memset(p,0,SL_HH_LEN);
    p[0]='H'; p[1]='8'; p[2]=13; p[3]=0;
    memcpy(p+4,"ARCHIVE",7);
    int pos=4+2*HH_NM;
    for(int i=0;i<13;i++){
        p[pos]=5+i;
        pos+=LK_N9;
        p[pos++]=2*64+AG_CHILD; p[pos++]=AS_GROW; p[pos++]=0;
        for(int q=0;q<TR_N;q++) p[pos++]=5;
        p[pos]='A'+i; pos+=2*HH_NM;
        for(int q=0;q<HN_N;q++) p[pos++]=60+i;
        p[pos++]=i+1;
    }
    p[pos+3]=11; /* Daily relationship from the player to the first member. */
    pos+=3*14*14;
    /* An active archive owns these bytes, even if they resemble new ledger tags. */
    p[SL_TG_OFF-SL_HH_OFF]='G'; p[SL_TG_OFF-SL_HH_OFF+1]='W';
    p[SL_GP_OFF-SL_HH_OFF]='G'; p[SL_GP_OFF-SL_HH_OFF+1]='3';
    p[SL_LN_OFF-SL_HH_OFF]='L'; p[SL_LN_OFF-SL_HH_OFF+1]='2';
    p[SL_LN_OFF_OLD-SL_HH_OFF]='L'; p[SL_LN_OFF_OLD-SL_HH_OFF+1]='N';
    u8 sum=0x48;
    for(int i=2;i<pos;i++) sum+=p[i];
    p[pos++]=sum;
    assert(pos==2047);
    return pos;
}
static int makeFamilyLifeHousehold(u8 *p,u8 *annex){
    /* Original PR26 packed format-12 picks, then sex, then packed sliders. */
    memset(p,0,512); memset(annex,0,16);
    p[0]='H'; p[1]='='; p[2]=2;
    memcpy(p+4,"FAMILY LIFE",11);
    int k=4+2*HH_NM;
    for(int i=0;i<2;i++){
        p[k]=7+i; p[k+LK_N12-LK_NSL12]=(u8)i;
        k+=66;
        p[k++]=AG_ADULT; p[k++]=AS_HOME; p[k++]=0;
        k+=TR_N;
        p[k]='Q'+i; k+=2*HH_NM;
        for(int n=0;n<HN_N;n++) p[k++]=70;
        p[k++]=i+1;
    }
    k+=3*8*8;
    u8 sum=0x48;
    for(int i=2;i<k;i++) sum+=p[i];
    p[k++]=sum;
    annex[0]='F'; annex[1]='Y'; annex[2]=12; annex[3]=19;
    annex[9]=3; annex[10]=0; annex[11]=1; annex[12]=sum; annex[13]=2;
    sum=0x46;
    for(int i=2;i<15;i++) sum=(u8)(3*sum+annex[i]);
    annex[15]=sum;
    return k;
}
static void writeShortHouseholdOverLegacyTail(void){
    legacyHousehold(chip+5216);
    hhN=0; hhPUid=0; nrN=0;
    hhSave();  /* Old HD was shorter and left the H8 relationship tail intact. */
    assert(chip[5217]=='D' && chip[6800]=='G' && chip[6801]=='W');
    assert(chip[6899]=='G' && chip[6900]=='3');
}
static void assertFamilyRetained(void){
    assert(hhN==7 && !strcmp(hhPName,"ARCHIVE"));
    assert(hhM[0].look[LK_SHAPE]==5 && hhM[6].look[LK_SHAPE]==11);
    assert(hhM[0].name[0]=='A' && hhM[6].name[0]=='G');
    assert(hhM[0].need[HN_FOOD]==60 && hhM[6].need[HN_SOC]==66);
    assert(hhFlLd[0]==2 && hhFlLd[6]==2 && relD[0][1]==11);
}
static void compactActiveHousehold(void){
    clearChip();
    legacyHousehold(chip+5216);
    xo[XO_MULTIFL]=0;
    hhLoad();
    assertFamilyRetained();
    if(chip[5217]!='D'){
        fprintf(stderr,"active legacy household still occupies the new ledger area\n");
        assert(0);
    }
    assert(!chip[SL_TG_OFF] && !chip[SL_GP_OFF]);
    assert(!chip[SL_LN_OFF] && !chip[SL_LN_OFF_OLD]);
    goalBoot(); tgSeen(); tgDone(TGF_TAPE); tgGap(5);
    hhLoad(); assertFamilyRetained();
    assert(tgFound() && gpDone(nbT.cur));
    xo[XO_MULTIFL]=1;
}
static void importHouseholdSlotWithoutOverwritingGoals(void){
    clearChip();
    nbT.cur=47; tgSeen(); tgDone(TGF_TAPE); tgGap(5);
    chip[SL_LN_OFF]=0x76; chip[SL_LN_OFF_OLD]=0x45;
    u8 record[SL_HH_LEN];
    int size=legacyHousehold(record);
    memcpy(chip+SLOT_BASE+SLOT_HDR,record,size);
    importedFile=(SlInfo){size,SLK_HHOLD,slSumOf(record,size),0};
    assert(slLoadHH(0)==SLE_OK);
    assertFamilyRetained();
    assert(!memcmp(chip+SLOT_BASE+SLOT_HDR,record,size));
    assert(chip[SL_LN_OFF]==0x76 && chip[SL_LN_OFF_OLD]==0x45);
    tgSeen(); assert(tgFound() && gpDone(nbT.cur));
    tgDone(TGF_TAPE); tgGap(5); assert(money==3400);
}
'''
player_fixture = r'''
enum { SLK_PLAYER=4, STY_TVSHOW=8, SK_N=8, LS_N=18, LS_CH=8 };
static int pDna,pUnl,sgPlHome,sgPlCur,sgPlSlot,sgPlKey;
static int stId,stCh,stKidDay,stShown,twKeep,sprKey,sgPid,sgDirty,lscore,simLastScore;
static int lsInit,lsDirty,bdOwn,bfWins,bfChamp,vTix;
static int goStage;
static struct { int fl,stage; } go;
static int hhKey[HH_MAX],skPts[SK_N];
static u32 lsFlat[LS_N*LS_CH];
#define STB_OFF 8189
#define WD_LEN 31
#define BF_LEN 8
#define GO_LEN 20
#define GF_ON 1
#define EX_LEN 9
#define TK_LEN 5
#define stLoad()
#define ageLoad()
#define ageSave()
#define persLoad()
#define persSave()
#define stmPut(x)
#define stbSet()
#define fxGhostLoad(x)
#define fxGhostSave(x)
#define lsSave()
#define wdLoadFrom(p) 0
#define wdSave()
#define bfLoadFrom(p) 0
#define bfSave()
#define goClear()
#define goUnpack(p) 0
#define goSave()
#define bdLoadFrom(p) 0
#define bdSave()
#define exLoadFrom(p) 0
#define exClear()
#define exSave()
#define tkLoadFrom(p) 0
#define tkSave()
#define skReset()
#define skSave()
#define lsReset()
#define memReset()
#define wdClear()
#define exHClearAll()
#define hhSlotsFree()
#define moodReset()
#define sgEnterTown()
#define SIM_SRAM ((volatile u8*)0)
#define SIM_BLOCK 52
static int slDecPerson(SlR*c,int apply){ return c->len==1 && c->p[0]==1; }
static int slDecLife(SlR*c,int apply){ return 0; }
static int sgDecMems(volatile u8*p,int n,int apply){ return 0; }
'''
slot_reader = section(slots, "typedef struct { volatile u8*p; int pos,len,bad; } SlR;",
                      "// ---------- chunks: ROOM")
player_code = "\n".join((
    macros(slots, "SLC_PERSON", "SLC_LIFE", "SLC_STATS"),
    section(players, "#define SLC_PLACE", "static void fxGhostSave"),
    player_fixture,
    section(players, "static int sgParse(", "static int sgSave(void)"),
    section(players, "static int sgLoadPlayer(", "static int sgDeletePid("),
))
bank_fixture = r'''
static int slN=8,pAsp,pLtw,stage;
static u8 pTr[TR_N];
#define AGE_OFF 5008
#define PERS_OFF 5024
#define PERS_LEN 14
#undef SIM_SRAM
#define SIM_SRAM (SRAM_BASE+5136)
#define simsNewLife()
#define stOff()
#define exQuit()
#define fixLook()
#define buildLook()
#define setColors()
#define simsSaveNow()
static int custom;
'''
bank_code = "\n".join((
    bank_fixture,
    macros(bank, "BK_HDR", "BK_SZ"),
    section(bank, "static u32 bkOff(", "static void bkInit("),
    section(bank, "static int bkOk(", "static int bkFind("),
    section(bank, "static void bkName(", "static u16 nbKeyS("),
    section(bank, "static void bkSex(", "static int bkPutMine("),
    "static void bkDel(int i){ chip[bkOff(i)]=0; }",
    section(bank, "static void hhRelClear(", "static void exQuit(void);"),
    section(bank, "static void hhAfterSwitch(", "static void stOff(void);"),
))
external_cases = r'''
static void assertGoalsRetained(void){
    tgSeen();
    assert(tgFound() && gpDone(nbT.cur));
    tgDone(TGF_TAPE); tgGap(5);
    assert(money==3400);
}
static void importPlayerWithoutOverwritingGoals(void){
    clearChip();
    nbT.cur=47; tgSeen(); tgDone(TGF_TAPE); tgGap(5);
    u8 record[SL_HH_LEN];
    int size=legacyHousehold(record);
    u8 *p=chip+SLOT_BASE+SLOT_HDR, *body=p;
    const u8 fields[]={'P',6,0,1,0,47,0,42,0,'C',1,0,1,'F',(u8)size,(u8)(size>>8)};
    memcpy(p,fields,sizeof fields); p+=sizeof fields;
    memcpy(p,record,size); p+=size; *p++=0;
    int len=(int)(p-body);
    importedFile=(SlInfo){len,SLK_PLAYER,slSumOf(body,len),9};
    assert(sgLoadPlayer(0)==SLE_OK && sgPid==9);
    assertFamilyRetained();
    assert(!memcmp(body+sizeof fields,record,size));
    assertGoalsRetained();
}
static void bankPayloadChecksum(u8*slot,int len){
    u16 sum=0;
    for(int i=0;i<len;i++) sum=(u16)(sum+slot[BK_HDR+i]);
    slot[6]=(u8)len; slot[7]=(u8)(len>>8); slot[8]=(u8)sum; slot[9]=(u8)(sum>>8);
}
static u8* makeBankHousehold(void){
    u8 record[SL_HH_LEN];
    int size=legacyHousehold(record);
    u8 *slot=chip+bkOff(0), *body=slot+BK_HDR;
    u8 *p=body+LK_N+5+PERS_LEN+SIM_BLOCK+8;
    memset(body,0x45,(size_t)(p-body));
    *p++=(u8)size; *p++=(u8)(size>>8);
    memcpy(p,record,size);
    slot[0]='H'; slot[1]='B'; slot[2]=1; slot[35]=LK_N;
    bankPayloadChecksum(slot,(int)(p+size-body));
    return slot;
}
static void restoreBankWithoutOverwritingGoals(void){
    for(int option=0;option<=1;option++){
        clearChip();
        xo[XO_MULTIFL]=(u8)option;
        memset(hhFl,1,sizeof hhFl);  /* Outgoing Sims were on floor 1. */
        nbT.cur=47; tgSeen(); tgDone(TGF_TAPE); tgGap(5);
        makeBankHousehold(); assert(bkTake(0));
        assertFamilyRetained();
        hhLoad();                 /* Reread the final HD written by hhAfterSwitch. */
        assertFamilyRetained();
        assertGoalsRetained();
    }
}
static void restoreOriginalFamilyLifeBank(void){
    clearChip();
    nbT.cur=47; tgSeen(); tgDone(TGF_TAPE); tgGap(5);
    u8 *slot=chip+bkOff(0), *body=slot+BK_HDR, data[512], annex[16];
    int size=makeFamilyLifeHousehold(data,annex);
    u8 *p=body+LK_N12+1+5+PERS_LEN+SIM_BLOCK+8;
    body[LK_N12]=SX_MALE;
    *p++=(u8)size; *p++=(u8)(size>>8);
    memcpy(p,data,size); p+=size; memcpy(p,annex,sizeof annex); p+=sizeof annex;
    slot[0]='H'; slot[1]='B'; slot[2]=1; slot[35]=LK_N12+1;
    bankPayloadChecksum(slot,(int)(p-body));
    u8 oldGap[16]={0x47,0x32,0x19};
    memcpy(chip+4976,oldGap,sizeof oldGap);
    assert(bkTake(0));
    assert(!memcmp(chip+4976,oldGap,sizeof oldGap) && look[LK_SEX]==SX_MALE);
    hhLoad();
    assert(hhN==2 && !strcmp(hhPName,"FAMILY LIFE"));
    assert(hhM[0].look[LK_SEX]==SX_FEMALE && hhM[1].look[LK_SEX]==SX_MALE);
    assert(famAge[1]==12 && famAge[2]==19 && famDue==3 && famPa==0 && famPb==1);
    assertGoalsRetained();
}
static void restoreStandaloneFamilyLifeSlot(void){
    clearChip();
    u8 annex[16], *body=chip+SLOT_BASE+SLOT_HDR;
    int size=makeFamilyLifeHousehold(body,annex);
    importedFile=(SlInfo){size,SLK_HHOLD,slSumOf(body,size),0};
    assert(slLoadHH(0)==SLE_OK);
    hhLoad();
    assert(hhN==2 && !strcmp(hhPName,"FAMILY LIFE"));
    assert(hhM[0].look[LK_SEX]==SX_FEMALE && hhM[1].look[LK_SEX]==SX_MALE);
    assert(!famDue && !famAge[1] && !famAge[2]);
}
static void refuseDamagedBankWithoutReplacingLiveData(void){
    for(int kind=0;kind<7;kind++){
        clearChip();
        hhN=0; hhPUid=0; nrN=0;
        strcpy(hhPName,"ACTIVE");
        hhSave();
        memset(look,0x24,sizeof look);
        memset(chip+5008,0x33,5);
        memset(chip+5024,0x3b,14);
        memset(chip+5136,0x42,52);
        memset(chip+4968,0x27,8);
        u8 *slot=makeBankHousehold(), *p=slot+BK_HDR+LK_N+5+PERS_LEN+SIM_BLOCK+8+2;
        int len=slot[6]|slot[7]<<8, size=p[-2]|p[-1]<<8;
        switch(kind){
            case 0: slot[35]=LK_N10; break;    /* Bank header byte is outside the payload checksum. */
            case 1: p[size-1]^=1; break;       /* Real outer sum, wrong inner sum. */
            case 2: p[4+2*HH_NM+LK_N9]=63; break;
            case 3: p[4+2*HH_NM+LK_N9+1]=255; break;
            case 4: p[4+2*HH_NM+LK_N9+3+TR_N+2*HH_NM+HN_N]=0; break;
            case 5: len=32; break;            /* Truncated fixed prefix. */
            case 6: slot[2]=2; break;        /* A whole household mislabeled as one Sim. */
        }
        if(kind>=2&&kind<=4){
            u8 sum=0x48;
            for(int i=2;i<size-1;i++) sum+=p[i];
            p[size-1]=sum;
        }
        bankPayloadChecksum(slot,len);
        u8 live[4096], original[BK_SZ], lookBefore[LK_N];
        memcpy(live,chip+4096,sizeof live); memcpy(original,slot,sizeof original);
        memcpy(lookBefore,look,sizeof lookBefore);
        assert(!bkTake(0));
        assert(!memcmp(chip+4096,live,sizeof live));
        assert(!memcmp(look,lookBefore,sizeof lookBefore));
        assert(!memcmp(slot,original,sizeof original));
        assert(hhN==0 && !strcmp(hhPName,"ACTIVE"));
    }
}

'''
with tempfile.TemporaryDirectory() as td:
    fixture_path = Path(td) / "skategoals_save.c"
    fixture_path.write_text("\n".join((fixture, actual_map, save_code, goal_code,
                                        slot_reader, house_types, house_fixture, house_code,
                                        load_slot, player_code, bank_code, family_cases,
                                        external_cases, cases)))
    binary = fixture_path.with_suffix("")
    subprocess.run([os.environ.get("CC", "cc"), "-std=c11", "-O2",
                    "-fsanitize=undefined", "-fno-sanitize-recover=undefined",
                    "-Werror=implicit-function-declaration", str(fixture_path),
                    "-o", str(binary)], check=True)
    subprocess.run([str(binary)], check=True)
