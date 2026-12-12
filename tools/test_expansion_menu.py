#!/usr/bin/env python3
"""Exercise the GBA mission journal, pack menu and space homecoming with simulated input and SRAM."""
import os
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
expand = (root / "source/expand.h").read_text()
slots = (root / "source/slots.h").read_text()
house = (root / "source/house.h").read_text()


def lines(pattern, source=expand):
    found = re.findall("^" + pattern + ".*$", source, re.MULTILINE)
    assert found, pattern
    return "\n".join(found)


def section(start, end, source=expand):
    first = source.index(start)
    return source[first:source.index(end, first)]


types = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;
#define EWRAM_BSS
'''
definitions = "\n".join((
    lines(r"#define EX_(?:OFF|LEN) "), lines(r"enum \{ XP_SPACE"), lines(r"enum \{ XS_NONE"),
    lines(r"#define UL_", (root / "source/sims.h").read_text()),
    lines(r"enum \{ XMODE_NONE"), lines(r"typedef struct .*\} (?:XT|XMs|XPk);"),
    lines(r"static const char\* const xpFile"), lines(r"static u8 exP,"),
    lines(r"static char\* sl(?:Num|Cat)\(", slots),
    lines(r"enum \{ K_A=", (root / "source/main.c").read_text()),
    lines(r"#define (?:HH_MAX |HU_N |TW_N |GU0 |RU_N |TW_V\()", house),
    section("enum { QK_NONE", "typedef struct", (root / "source/story.h").read_text()),
    section("enum { QK_PETS", "// the handheld"),
    lines(r"#define (?:XMS|TA|TE|TD|TS|TL)\("),
    "enum { AMAP_HOME, SE_SHIFT, VA_STUDY, SK_LOGIC, VA_LIFT, VA_SHAKE, SK_BODY, "
    "CT_SPACE, VA_CENTRI, QE_SPACEWALK, QE_LAUNCH, SC_HUG, QE_SOC, QE_VACT, QE_PET, "
    "QE_GOTCHI, SE_TRICK, QE_BOUGHT };",
    section("static const char xns1In[]", "// ---- 2 BOREZIES!"),
))

fixture = r'''
static u8 SRAM_BASE[8192];
static int installed, selectOnEntry, keyRead, doneBits = 1, reads, beforeFrame, bannerFrames;
static int missingCard, patchName, storyMenu, journalCards, packInput, storyReads, activeToast;
static void exTell(int p,int m,int outro){ assert(p==XP_KING && m==1); storyReads++; (void)outro; }
static const char *expectedProgress;
static int epiChoice,epiRows,watchCalls,watchChapter,creditCalls;
static void exCredits(void){ assert(epiRows==2&&epiChoice==1);creditCalls++; }
static XMs epiMissions[2]={{.nm="WATCH FIRST"},{.nm="WATCH SECOND"}};
static XMs missions[3] = {{.nm="FIRST"}, {.nm="SECOND", .ar=2}, {.nm="SOON", .sc=XS_SOON}};
static XPk xPk[XP_N] = {
    [XP_SPACE] = {.nm="BORE-OUT MAN!", .ms=xmSpace, .n=sizeof(xmSpace)/sizeof(xmSpace[0])},
    [XP_KING] = {.nm="BOREFORE TIME", .sub="KINGDOM", .ms=missions, .n=3},
    [XP_EPI] = {.nm="BOREPILOGUE", .sub="WATCH", .ms=epiMissions, .n=2},
    [XP_BASE] = {.nm="BORE", .sub="BASE GAME", .ms=missions, .n=3}
};
static int xpHave(int p){ return p==XP_BASE || ((p==XP_KING || p==XP_SPACE || p==XP_EPI) && installed); }
static int exDone(int p,int m){ (void)p; reads++; return (doneBits>>m)&1; }
#define EXD_OFF 7482
#define KD_OFF 7607
static const u8 xpBase[XP_N]={0,5,10,20,25,40,0,60};
static int bmDoneBits(void){ reads++; return doneBits; }
static int kdBitsOf(const volatile u8*m){ (void)m; reads++; return doneBits; }
static u16 keyNow(void){
    beforeFrame=reads;
    assert(keyRead<30);
    int call=keyRead++;
    if(packInput==3&&call==1) return K_L;
    if(packInput==3&&call==3) return K_A;
    if(packInput==1&&call==1) return K_A;
    if(packInput==2&&call==1) return K_SEL;
    if(selectOnEntry && call==1) return K_SEL;
    return call==20 ? K_B : 0;
}
static int menu(const char *title,const char *const *items,int n){
    if(!strcmp(title,"BOREPILOGUE ACTIVITIES")){epiRows=n;assert(!strcmp(items[0],"GOLD WATCH"));return epiChoice;}
    assert(strcmp(title,"STORIES AND PACKS")==0 && n==3);
    if(storyMenu++) return -1;
    assert(strstr(items[0],"MISSION"));
    assert(strstr(items[0],selectOnEntry ? "NOT INSTALLED" : "SECOND"));
    return 0;
}
static void text(int x,int y,const char *s,int color,int scale){
    if(strcmp(s,"NOT INSTALLED")==0) missingCard++;
    if(strcmp(s,"BORE-EP6-BOREFORE-TIME.BPS")==0) patchName++;
}
static void exBanner(int p,int x,int y,int w,int h,int t,const char *title,const char *tag){
    if(expectedProgress) assert(tag && strcmp(tag,expectedProgress)==0);
}
static void exBannerLive(int p,int x,int y,int w,int h,int t,const char *title,const char *tag){
    exBanner(p,x,y,w,h,t,title,tag);
    if(expectedProgress){
        assert(reads==beforeFrame && "idle banner read mission completion flags");
        bannerFrames++;
    }
}
static void exCardBody(int p,int m,int y,int live){
    assert(p==exP-1 && m==1 && live && strcmp(xPk[p].ms[m].nm,"SECOND")==0);
    journalCards++;
}
#define RGB(r,g,b) 0
enum { GOLD, WHITE, DIMC, AG_ADULT, MS_HAPPY };
static u8 exHT[TW_N], exSpar, exStoryOn, arPend, exShown, exModal, hzOn, hzWar;
static int sUnlock, stage=AG_ADULT, curFl;
static const char *ctNm[1], *exCntJn[1];
static struct { int cur, home; } nbT;
static struct { u8 uid; } hhM[HH_MAX];
static u8 twHas[TW_N], twOn[TW_N], exIF, bfChamp, goStage;
static int hhN, nbOk, prDays, sRoom, lnoteT, completions;
static char exB[52];
static const char *lnote;
#define simCat slCat
#define stBack(...) ((void)0)
#define exIcon(...) ((void)0)
#define rect(...) ((void)0)
#define s2rr(...) ((void)0)
#define s2grad(...) ((void)0)
#define s2pill(...) ((void)0)
#define present() ((void)0)
#define tw(s,scale) ((int)strlen(s))
#define vsOver(s,w,rows) ((int)strlen(s) > (w))
#define vsDraw(...) ((void)0)
#define hzReset() ((void)0)
#define exAnnounce(...) ((void)0)
#define exCounts() 0
#define exPlace(ct) 0
#define prHere() 0
#define prIn() 0
#define trvPlace(ct) 0
#define trvGo(lot) 0
#define sfxPlay(...) ((void)0)
static void toast(const char*s){ if(!strcmp(s,"MISSION ALREADY ACTIVE")) activeToast++; }
#define exQuit() assert(0)
#define hzSetup() 0
#define hzUnlockedP(p) 1
#define hzUnlocked() 1
#define exStart(p,m) assert(0)
#define exModeRun(p) assert(0)
#define hzEnd(...) assert(0)
#define exShelf(...) assert(0)
#define storyScreen() assert(0)
#define trvHere(ct) 0
#define moodState() 0
#define exVal(t) (-1)
#define exkIs(k) 0
#define exDay8() 42
#define exDayStart() (exDay=42)
#define exEpiJournal(...) ((void)0)
static void exEpiWatch(int chapter){watchCalls++;watchChapter=chapter;}
#define exFieldNotes(...) ((void)0)
static void exFieldGuide(int p){ assert(!"unexpected field guide in unrelated pack"); (void)p; }
#define exScTick(x) ((void)0)
#define exComplete() (completions++)
#define exCountUp(k) assert(0)
'''

actual = "\n".join((
    lines(r"static inline int uGuest\(", house),
    lines(r"static int guestHere\(", house),
    section("static const XMs* exMs(", "static int exDoneBit("),
    section("static int exPackDone(", "static int exNext("),
    section("static void exEnter(void){", "// ---- the look"),
    re.sub(r'^#include "expcredits.h"[^\n]*', '', section("static void exNotIn(", "// ---- THE SHELF"), flags=re.M),
    section("static void exJournal(", "// ---- a screen that takes over"),
    section("static int exEvKind(", "static void exTkText("),
    section("static void exTick(void){", "static void hzReset("),
))

cases = r'''
static void journal(int giveUp){
    selectOnEntry=giveUp;
    keyRead=storyMenu=0;
    exStoryTile();
    assert(storyMenu==2);
}
static void savedMission(void){
    installed=1;
    exP=XP_KING+1; exM=1; exTk=0x82; exCnt=7; exDay=42;
    exSave();
    u8 saved[EX_LEN];
    memcpy(saved,SRAM_BASE+EX_OFF,sizeof saved);

    installed=0;
    xPk[XP_KING].ms=NULL;
    exEnter();
    journal(1);
    assert(missingCard && patchName && !journalCards);
    assert(!exModal && !arPend);
    exSave();
    assert(!memcmp(saved,SRAM_BASE+EX_OFF,sizeof saved));

    installed=1;
    xPk[XP_KING].ms=missions;
    exEnter();
    assert(exModal==1 && arPend==3);
    journal(0);
    assert(journalCards && exTk==0x82 && exCnt==7 && exDay==42);
    installed=0; xPk[XP_KING].ms=NULL;
    exP=XP_BASE+1; journalCards=0;
    journal(0);
    assert(journalCards);
}
static void packBanner(void){
    installed=1;
    expectedProgress="1 OF 2 DONE";
    exPackScreen(XP_KING,0);
    assert(bannerFrames>1);

    doneBits=3; keyRead=bannerFrames=0;
    expectedProgress="2 OF 2 DONE";
    exPackScreen(XP_KING,0);
    assert(bannerFrames>1);
}
static void activePack(void){
    installed=1; exP=XP_KING+1; exM=1; exTk=0x82; exCnt=7; exDay=42; exSave();
    u8 saved[EX_LEN]; memcpy(saved,SRAM_BASE+EX_OFF,EX_LEN);
    packInput=1; keyRead=0; exPackScreen(XP_KING,1);
    assert(activeToast==1 && exTk==0x82 && exCnt==7 && !memcmp(saved,SRAM_BASE+EX_OFF,EX_LEN));
    packInput=2; keyRead=0; exPackScreen(XP_KING,1);
    assert(storyReads==1 && exTk==0x82 && exCnt==7 && !memcmp(saved,SRAM_BASE+EX_OFF,EX_LEN));
}
static void watchShelf(void){
    installed=1;packInput=3;doneBits=0;epiChoice=0;
    exP=XP_EPI+1;exM=1;exTk=3;exCnt=7;exDay=42;exSave();
    u8 before[8192];memcpy(before,SRAM_BASE,sizeof before);
    keyRead=0;exPackScreen(XP_EPI,1);
    assert(epiRows==1&&watchCalls==1&&watchChapter==1&&!creditCalls);
    assert(exP==XP_EPI+1&&exM==1&&exTk==3&&exCnt==7&&!memcmp(before,SRAM_BASE,sizeof before));
    doneBits=3;volatile u8*m=SRAM_BASE+EXD_OFF;m[0]='X';m[1]='D';m[7]=3;m[10]=0x3c^3;
    exP=0;epiChoice=1;keyRead=0;exPackScreen(XP_EPI,1);
    assert(epiRows==2&&creditCalls==1&&watchCalls==1);
    epiChoice=0;keyRead=0;exPackScreen(XP_EPI,1);
    assert(epiRows==2&&watchCalls==2&&watchChapter==0);
}
static void missionSecond(void){
    for(int frame=0; frame<60; frame++) exTick();
}
static void homecoming(void){
    installed=1; exP=XP_SPACE+1; exM=4; exDay=42;
    assert(strcmp(exMs()->nm,"PLANET EARTH IS BLUE")==0);
    nbOk=1; nbT.home=1; nbT.cur=2;   /* At the spaceport with a friendly visitor. */
    hhM[TW_V(0)].uid=GU0; twHas[0]=1; twOn[0]=2;
    missionSecond();
    assert(exTk==0 && "an encounter away from home counted as having someone over");

    nbT.cur=nbT.home; twOn[0]=1;
    missionSecond(); assert(exTk==1);   /* Home, visitor still walking in. */
    twOn[0]=2; exHT[0]=1;
    missionSecond(); assert(exTk==1);
    exHT[0]=0; hhM[TW_V(0)].uid=1;   /* A household member occupies that slot. */
    missionSecond(); assert(exTk==1);
    hhM[TW_V(0)].uid=GU0;
    missionSecond(); assert((exTk&7)==5 && !completions);
    twOn[0]=0; exClear(); exLoad();   /* The visitor has left. The hug is still open. */
    assert(exP==XP_SPACE+1 && exM==4 && (exTk&7)==5);
    exQEvent(QE_SOC,SC_HUG);
    missionSecond(); assert((exTk&7)==7 && completions==1);

    exTk=0x82; exSave(); exClear(); exLoad();   /* An older save recorded a visit and a hug. */
    missionSecond(); assert((exTk&7)==7 && completions==2);
    exTk=2; nbOk=0; twOn[0]=2;                 /* Single-lot play also has a home. */
    missionSecond(); assert((exTk&7)==7 && completions==3);
}
int main(int argc,char **argv){
    if(argc==2 && strcmp(argv[1],"journal")==0) savedMission();
    else if(argc==2 && strcmp(argv[1],"homecoming")==0) homecoming();
    else if(argc==2 && strcmp(argv[1],"active")==0) activePack();
    else if(argc==2 && strcmp(argv[1],"watch")==0) watchShelf();
    else packBanner();
    return 0;
}
'''
with tempfile.TemporaryDirectory() as directory:
    source = Path(directory) / "menu.c"
    binary = source.with_suffix("")
    source.write_text("\n".join((types, definitions, fixture, actual, cases)))
    subprocess.run([os.environ.get("CC", "cc"), "-std=c11", "-O2",
                    "-Werror=implicit-function-declaration", str(source), "-o", str(binary)], check=True)
    for scenario in ("journal", "banner", "homecoming", "active", "watch"):
        subprocess.run([str(binary), scenario], check=True)
        print(f"GBA expansion {scenario} passed")
