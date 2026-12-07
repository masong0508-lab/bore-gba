#!/usr/bin/env python3
"""Run the production venue menus and transactions for the community activities."""
import hashlib
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
venue = (ROOT / "source/venues.h").read_text()
expand = (ROOT / "source/expand.h").read_text()
sims = (ROOT / "source/sims.h").read_text()
neighborhood = (ROOT / "source/neighborhood.h").read_text()
main = (ROOT / "source/main.c").read_text()
mood = (ROOT / "source/mood.h").read_text()


def section(source, start, end):
    first = source.index(start)
    return source[first:source.index(end, first)]


def fn(source, name):
    match = re.search(r"^static [^()\n]*\b" + name + r"\([^()\n]*\)\s*\{", source, re.M)
    assert match, name
    depth = 1
    for i in range(match.end(), len(source)):
        depth += (source[i] == "{") - (source[i] == "}")
        if not depth:
            return source[match.start():i + 1] + "\n"
    raise AssertionError(name)


def enum(source, first):
    return re.search(r"enum \{ " + first + r".*?\};", source, re.S).group() + "\n"


# Rows 0..96 predate this expansion: all 84 town actions and all 13 lunar/
# funding actions must retain their exact data and event/save identifiers.
table = section(venue, "static const VAct vAct[]={", "\n};")
rows = [line.strip() for line in table.splitlines() if line.strip().startswith("{")]
assert len(rows) == 105, len(rows)
assert hashlib.sha256("\n".join(rows[:97]).encode()).hexdigest() == (
    "4c70eb66599102b2dee728d70d888f7050aa4a165c8caabcfd721179874e3f1c"
), "an existing venue action was moved or changed"

prefix = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;
typedef int64_t money_t;
#define EWRAM_BSS
#define RGB(r,g,b) ((r)|((g)<<5)|((b)<<10))
#define MONEY_CAP 999999999999LL
#define REG_KEYINPUT 0x3ff
#define NB_LOTS 3
'''
definitions = "".join((
    enum(neighborhood, "CT_PARK"), enum(neighborhood, "LKIND_RES"),
    enum(sims, "SK_COOK"), enum(main, "AG_BABY"), enum(mood, "M_TRICK"),
    enum(expand, "XP_SPACE"),
    section(neighborhood, "static const char* const ctNm", "static const char* const seasNm"),
    section(venue, "#define VF_ADULT", "static const Venue* venueOf"),
    fn(venue, "venueOf"),
    fn(sims, "simCat"), fn(sims, "simCatN"),
    section(sims, "static const money_t simP10", "static char* simCatShort"),
))
fixture = r'''
typedef struct { int on,kind,type; } NbLot;
static struct { int cur; NbLot lot[NB_LOTS]; } nbT;
static int nbOk, nearCounter, moon, shut, fuel, installed;
static int stage, simMin, simDay, lfood, sNrg, sHyg, sCom, sSoc, lstun, lsp, lgrind;
static int lnoteT, lchill, lhp, tvClip, camSnap, exTake, bdOwn, hhN, petN;
static money_t simMoney;
static u32 vWorkAt;
static const char *lnote;
static char vMsg[80];
static int vTix, look[2], stMaskHair[AG_N], stSwatches[AG_N];
static struct { u8 need[2],love; } hhM[1], petM[1];
enum { HP_MAX=100, NHAIR=1, LK_HSTYLE=0, LK_HCOL=1, HN_FOOD=0, PN_FOOD=0, PN_FUN=1 };
enum { V_nah, V_yahoo, V_laughing_small_or_not, V_yeha, V_shriek, SFX_MUNCH };
enum { EXT_LAUNCH, EXT_SWTRAIN, EXT_FIGHTER, QE_VACT };
static int moodSeen, moodCalls, skillSeen, skillPoints, skillCalls, saveCalls, eventSeen, eventCalls;
static int lastSpecial, voiceCalls, menuChoice, menuCount, arcadeCalls, prizeCalls;
static char menuItems[10][40], menuTitle[40];
static void unexpected(void){ assert(!"unrelated special action ran"); }
static void voxPlay(int n){ (void)n; voiceCalls++; }
static void sfxPlay(int n){ (void)n; unexpected(); }
static void simMoneyAdd(money_t n){ (void)n; unexpected(); }
static void moodEvent(int n){ moodSeen=n; moodCalls++; }
static void moodEventN(int n,int c){ (void)n; (void)c; unexpected(); }
static void skGain(int sk,int n){ skillSeen=sk; skillPoints=n; skillCalls++; }
static int skLvl(int n){ (void)n; unexpected(); return 0; }
static int rnd8(void){ unexpected(); return 0; }
static void simsSave(void){ saveCalls++; }
static void stQEvent(int kind,int row){ assert(kind==QE_VACT); eventSeen=row; eventCalls++; }
static int xpHave(int p){ return p==XP_BASE || (p>=0 && p<XP_N && (installed&(1<<p))); }
static int djCanDo(int sp){ assert(sp==VS_NONE || sp==VS_HOME); return 1; }
static int lnrCanDo(int sp){ assert(sp==VS_NONE || sp==VS_HOME); return 1; }
static int exSeatFree(void){ unexpected(); return 0; }
static void exSparCall(void){ unexpected(); }
static void djDo(int sp){ (void)sp; unexpected(); }
static void lnrDo(int sp){ assert(sp==VS_HOME); lastSpecial=sp; }
static void bdGot(int n,const char *s){ (void)n; (void)s; unexpected(); }
static void petAdopt(void){ unexpected(); }
static void copCrime(int n){ (void)n; unexpected(); }
static void fixLook(void){ unexpected(); }
static void buildLook(void){ unexpected(); }
static void setColors(void){ unexpected(); }
static void persSave(void){ unexpected(); }
static void bakeSprites(void){ unexpected(); }
static void liveInvalidate(void){}
static void vsync(void){ unexpected(); }
static void vTixEarn(int row){ (void)row; unexpected(); }
static int vNear(void){ return nearCounter; }
static int lnrHere(void){ return moon; }
static int lnrShut(void){ return shut; }
static int lnrFuel(void){ return fuel; }
static void arcadeGames(void){ arcadeCalls++; }
static void arcadePrizes(void){ prizeCalls++; }
static int menu(const char *title,const char *const *items,int n){
    assert(n>0 && n<=10 && strlen(title)<sizeof menuTitle);
    strcpy(menuTitle,title); menuCount=n;
    for(int i=0;i<n;i++){
        assert(strlen(items[i])<sizeof menuItems[i]); strcpy(menuItems[i],items[i]);
    }
    assert(menuChoice>=-1 && menuChoice<n);
    return menuChoice;
}
'''
actual = "".join((
    fn(venue, "venueHere"), fn(venue, "vAdd"),
    fn(expand, "exVenuePack"), fn(expand, "exVenuePackReady"),
    fn(venue, "venueDo"), fn(venue, "venueExtra"), fn(venue, "venueUse"),
))
cases = r'''
typedef struct { int ct,row,price,needs[5],mood,sk,points,stun; const char *name; } Activity;
static const Activity activities[]={
    {CT_TACO,97,12,{20,-6,-4,0,10},M_WANT,SK_COOK,2,180,"COOKING WORKSHOP"},
    {CT_GYM,98,4,{0,8,0,18,4},M_SOFA,SK_BODY,1,100,"STRETCH AND RECOVER"},
    {CT_CAFE,99,5,{0,-4,0,5,15},M_WANT,SK_CREAT,2,150,"SKETCHBOOK CIRCLE"},
    {CT_BAR,100,3,{0,-6,0,0,18},M_COMBO,SK_LOGIC,2,150,"TRIVIA NIGHT"},
    {CT_LIBRARY,101,0,{-3,-10,0,0,15},M_WANT,SK_LOGIC,2,180,"STUDY GROUP"},
    {CT_CINEMA,102,2,{0,-3,0,10,12},M_SOFA,SK_CHARM,1,120,"FILM DISCUSSION"},
    {CT_POOL,103,4,{-4,-8,12,6,8},M_WANT,SK_BODY,2,150,"AQUA AEROBICS"},
    {CT_SKSHOP,104,8,{0,-6,0,0,10},M_WANT,SK_CREAT,2,180,"BOARD ART WORKSHOP"}
};
static void reset(int ct){
    nbOk=nearCounter=1; nbT.cur=0; nbT.lot[0]=(NbLot){1,LKIND_COMM,ct};
    moon=shut=0; fuel=35; stage=AG_ADULT; simMin=19*60; simDay=3; simMoney=100;
    lfood=sNrg=sHyg=sCom=sSoc=50; lstun=lsp=lgrind=7; lnote="BEFORE"; lnoteT=9;
    moodSeen=skillSeen=eventSeen=lastSpecial=-1;
    moodCalls=skillCalls=saveCalls=eventCalls=voiceCalls=arcadeCalls=prizeCalls=0;
    skillPoints=0; menuCount=0; menuChoice=-1; camSnap=0; vWorkAt=99999; vTix=9999;
}
static void unchanged(money_t cash){
    assert(simMoney==cash && lfood==50 && sNrg==50 && sHyg==50 && sCom==50 && sSoc==50);
    assert(lstun==7 && lsp==7 && lgrind==7 && vWorkAt==99999);
    assert(!moodCalls && !skillCalls && !saveCalls && !eventCalls && lastSpecial==-1);
}
static int clamp(int n){ return n<0?0:n>100?100:n; }
static void checkEffects(const Activity *a,int before,money_t cash){
    int needs[]={lfood,sNrg,sHyg,sCom,sSoc};
    assert(simMoney==cash-a->price);
    for(int i=0;i<5;i++) assert(needs[i]==clamp(before+a->needs[i]));
    assert(moodCalls==1 && moodSeen==a->mood);
    assert(skillCalls==1 && skillSeen==a->sk && skillPoints==a->points);
    assert(lstun==a->stun && !lsp && !lgrind && vWorkAt==99999);
    assert(saveCalls==1 && eventCalls==1 && eventSeen==a->row && lastSpecial==-1);
    assert(lnote==vAct[a->row].say && lnoteT==110 && !voiceCalls);
}
int main(void){
    assert(VA_LUN==84 && VA_COOKCLASS==97 && VA_BOARDART==104);
    assert(strcmp(vAct[VA_LUN+3].nm,"RETURN TO EARTH")==0 && vAct[VA_LUN+3].sp==VS_HOME);
    assert(venueExtra(CT_PARK)==-1 && venueExtra(-1)==-1);
    /* Every menu retains its original sequence; extra rows fit the 10-item UI. */
    for(int i=0;i<NVEN;i++){
        const Venue *v=&venues[i]; reset(v->ct); assert(venueUse()==1);
        int n=v->an+(venueExtra(v->ct)>=0)+(v->ct==CT_ARCADE?2:v->ct==CT_SPACE?3:0);
        assert(menuCount==n && menuCount<=10);
        for(int j=0;j<v->an;j++) assert(strncmp(menuItems[j],vAct[v->a0+j].nm,strlen(vAct[v->a0+j].nm))==0);
        unchanged(100);
    }
    /* Run every new action in every optional-pack combination through the real menu. */
    for(int mask=0;mask<128;mask++){
        static const int packs[7]={0,1,2,3,4,5,7}; installed=0;
        for(int p=0;p<7;p++) if(mask&(1<<p)) installed|=1<<packs[p];
        for(unsigned i=0;i<sizeof activities/sizeof *activities;i++){
            const Activity *a=&activities[i]; reset(a->ct);
            const Venue *v=venueOf(a->ct); menuChoice=v->an;
            assert(venueExtra(a->ct)==a->row && exVenuePack(vAct[a->row].sp)==XP_BASE);
            assert(venueUse()==1 && camSnap==1); checkEffects(a,50,100);
            char label[32]; strcpy(label,a->name);
            if(a->price) sprintf(label+strlen(label),"  \xC2\xA7%d",a->price);
            assert(strlen(label)<sizeof label && strcmp(menuItems[menuChoice],label)==0);
        }
    }
    installed=0;
    for(unsigned i=0;i<sizeof activities/sizeof *activities;i++){
        const Activity *a=&activities[i];
        /* Need clamps and the exact-price/zero-purse boundary use actual vAdd/venueDo. */
        for(int initial=0;initial<=100;initial+=50){
            reset(a->ct); simMoney=a->price; lfood=sNrg=sHyg=sCom=sSoc=initial;
            venueDo(&vAct[a->row]); checkEffects(a,initial,a->price);
        }
        if(a->price){
            reset(a->ct); simMoney=a->price-1; venueDo(&vAct[a->row]);
            unchanged(a->price-1); assert(strcmp(lnote,"NOT ENOUGH SIMOLEONS")==0 && voiceCalls==1);
        }
        /* These shared activities are available at each existing age stage. */
        for(int age=AG_BABY;age<AG_N;age++){
            reset(a->ct); stage=age; venueDo(&vAct[a->row]); checkEffects(a,50,100);
        }
    }
    for(int minute=0;minute<1440;minute++){
        reset(CT_BAR); simMin=minute; venueDo(&vAct[VA_TRIVIA]);
        if(minute<240 || minute>=1080) checkEffects(&activities[3],50,100);
        else { unchanged(100); assert(strcmp(lnote,"COME BACK AFTER 6 PM")==0 && !voiceCalls); }
    }
    /* Existing lunar and arcade auxiliary choices retain their original routing. */
    reset(CT_SPACE); moon=1; menuChoice=3; assert(venueUse()==1 && menuCount==9);
    assert(strcmp(menuItems[3],"RETURN TO EARTH")==0 && lastSpecial==VS_HOME && eventSeen==87);
    assert(simMoney==100 && saveCalls==1);
    for(int closed=0;closed<2;closed++){
        reset(CT_SPACE); shut=closed; assert(venueUse()==1 && menuCount==9+closed);
        assert(strncmp(menuItems[menuCount-3],"FUEL GAUGE  35 TRIPS",19)==0);
        if(closed) assert(strncmp(menuItems[6],"FUND THE SPACEPORT",17)==0);
        unchanged(100);
    }
    reset(CT_ARCADE); menuChoice=5; assert(venueUse()==1 && arcadeCalls==1 && !prizeCalls); unchanged(100);
    reset(CT_ARCADE); menuChoice=6; assert(venueUse()==1 && prizeCalls==1 && !arcadeCalls); unchanged(100);
    reset(CT_TACO); nearCounter=0; assert(!venueUse() && !menuCount); unchanged(100);
    reset(CT_TACO); nbOk=0; assert(!venueUse() && !menuCount); unchanged(100);
    reset(CT_TACO); nbT.cur=NB_LOTS; assert(!venueUse() && !menuCount); unchanged(100);
    puts("97 unchanged action rows; eight activities across 128 pack subsets; payment, needs, skills, age and 1440-minute night gates; 18 menus and lunar/arcade routing passed");
    return 0;
}
'''

with tempfile.TemporaryDirectory() as directory:
    source = Path(directory) / "venues.c"
    executable = Path(directory) / "venues"
    source.write_text(prefix + definitions + fixture + actual + cases)
    subprocess.run([
        os.environ.get("CC", "cc"), *os.environ.get("BORE_HOST_SANITIZER_FLAGS", "").split(),
        "-std=c11", "-O2", "-Werror=implicit-function-declaration",
        "-fsanitize=address,undefined", "-fno-sanitize-recover=all", str(source), "-o", str(executable),
    ], check=True)
    environment = os.environ.copy()
    # This fixture allocates no heap; leak scanning cannot run under traced hosts.
    environment["ASAN_OPTIONS"] = environment.get("ASAN_OPTIONS", "") + ":detect_leaks=0"
    subprocess.run([str(executable)], check=True, env=environment)
