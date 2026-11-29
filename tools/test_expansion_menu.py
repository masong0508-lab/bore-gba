#!/usr/bin/env python3
"""Run the GBA mission journal and pack menu with scripted buttons and a simulated ROM slot."""
import os
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
expand = (root / "source/expand.h").read_text()
slots = (root / "source/slots.h").read_text()


def lines(pattern, source=expand):
    found = re.findall("^" + pattern + ".*$", source, re.MULTILINE)
    assert found, pattern
    return "\n".join(found)


def section(start, end):
    first = expand.index(start)
    return expand[first:expand.index(end, first)]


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
    lines(r"enum \{ XMODE_NONE"), lines(r"typedef struct .*\} (?:XT|XMs|XPk);"),
    lines(r"static const char\* const xpFile"), lines(r"static u8 exP,"),
    lines(r"static char\* sl(?:Num|Cat)\(", slots),
    lines(r"enum \{ K_A=", (root / "source/main.c").read_text()),
))

fixture = r'''
static u8 SRAM_BASE[8192];
static int installed, selectOnEntry, keyRead, doneBits = 1, reads, beforeFrame, bannerFrames;
static int missingCard, patchName, storyMenu, journalCards;
static const char *expectedProgress;
static XMs missions[3] = {{.nm="FIRST"}, {.nm="SECOND", .ar=2}, {.nm="SOON", .sc=XS_SOON}};
static XPk xPk[XP_N] = {
    [XP_KING] = {.nm="BOREFORE TIME", .sub="KINGDOM", .ms=missions, .n=3},
    [XP_BASE] = {.nm="BORE", .sub="BASE GAME", .ms=missions, .n=3}
};
static int xpHave(int p){ return p==XP_BASE || (p==XP_KING && installed); }
static int exDone(int p,int m){ (void)p; reads++; return (doneBits>>m)&1; }
static u16 keyNow(void){
    beforeFrame=reads;
    assert(keyRead<30);
    int call=keyRead++;
    if(selectOnEntry && call==1) return K_SEL;
    return call==20 ? K_B : 0;
}
static int menu(const char *title,const char *const *items,int n){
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
enum { GOLD, WHITE, DIMC, TW_N=3, AG_ADULT };
static u8 exHT[TW_N], exSpar, exStoryOn, arPend, exShown, exModal, hzOn, hzWar;
static int sUnlock, stage=AG_ADULT, curFl;
static const char *ctNm[1], *exCntJn[1];
static struct { int home; } nbT;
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
#define toast(...) ((void)0)
#define exQuit() assert(0)
#define hzSetup() 0
#define hzUnlockedP(p) 1
#define hzUnlocked() 1
#define exStart(p,m) assert(0)
#define exModeRun(p) assert(0)
#define hzEnd(...) assert(0)
#define exShelf(...) assert(0)
#define storyScreen() assert(0)
'''

actual = "\n".join((
    section("static const XMs* exMs(", "static int exDoneBit("),
    section("static int exPackDone(", "static int exNext("),
    section("static void exEnter(void){", "// ---- the look"),
    section("static void exNotIn(", "// ---- THE SHELF"),
    section("static void exJournal(", "// ---- a screen that takes over"),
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
int main(int argc,char **argv){
    if(argc==2 && strcmp(argv[1],"journal")==0) savedMission();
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
    for scenario in ("journal", "banner"):
        subprocess.run([str(binary), scenario], check=True)
        print(f"GBA expansion {scenario} passed")
