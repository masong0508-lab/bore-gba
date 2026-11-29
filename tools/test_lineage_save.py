#!/usr/bin/env python3
"""Exercise the production family lineage ledger against host SRAM."""

import os
from pathlib import Path
import re
import subprocess
import tempfile


SOURCE = Path(__file__).resolve().parents[1] / "source"


def source(name):
    return (SOURCE / name).read_text(encoding="utf-8")


def select(pattern, body):
    match = re.search(pattern, body, re.M)
    assert match, f"Missing production definition: {pattern}"
    return match[0]


main = source("main.c")
house = source("house.h")
weed = source("weed.h")
expansion = source("expand.h")
definitions = "\n".join((
    *[select(r"^enum \{ " + name + r"\b[\s\S]+?\};", main)
      for name in ("LK_SHAPE", "AG_BABY", "SX_FEMALE", "TR_NEAT", "AS_FORTUNE")],
    select(r"^enum \{ HN_FOOD\b.*?\};", house),
    select(r"^enum \{ KN_NONE\b[\s\S]+?\};", house),
    *re.findall(r"^#define LK(?:_N|PK).*", main, re.M),
    *re.findall(r"^#define (?:HH_(?:OFF|NM|MAX\w*|REC|RELB)|HU_N|NR_[NB]|PET_(?:MAX|B)) +.*", house, re.M),
    *re.findall(r"^#define SL_(?:HH|GP|LN)_\w+ +.*", source("slots.h"), re.M),
    *re.findall(r"^#define WD_[A-Z]+ +.*", weed, re.M),
    *re.findall(r"^#define EX_(?:OFF|LEN) +.*", expansion, re.M),
    select(r"^#define STM_OFF +.*", source("story.h")),
))

household_validation = select(r"^static int hhUidsOf\([\s\S]+?(?=^static int hhLoadFrom)", house)
lineage = select(r"^// ---- THE LINEAGE:[\s\S]+?(?=^// ---- THE TREE)", source("famtree.h"))
neighbor_saves = "\n".join((
    select(r"^static u16 wdG\[[^\n]*", weed),
    select(r"^static void wdSave\([\s\S]+?(?=^static int wdLoadFrom)", weed),
    select(r"^static u8 exP, exM[^\n]*", expansion),
    select(r"^static u8 exSum\([\s\S]+?(?=^static int exLoadFrom)", expansion),
))

game_load = select(r"^static int sgLoadPlayer\([\s\S]+?^\}", source("savegame.h"))
continue_writes = " ".join(re.findall(r"\b(?:wd|ex)(?:Clear|Save)\(\);", game_load))
boot = main[main.index("int boreMain(void){"):]
startup = select(r"^    hhLoad\(\);[^\n]*\n(?:    [^\n]+\n)*?    mainMenu\(\);", boot)
startup_continue = f"""
/* Execute the boot tail after loading an already compact household. */
static void hhLoad(void){{ assert(hhBlockLen(SRAM_BASE+HH_OFF,SL_HH_LEN)); }}
static void goalBoot(void){{}}
static void mainMenu(void){{ {continue_writes} }}
static void boot_and_continue(void){{
{startup}
}}
"""

prefix = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t u8;
typedef uint16_t u16;
#define EWRAM_BSS
static u8 SRAM_BASE[8192];
'''

household_state = r'''
static int hhN, hhPUid;
static char hhPLast[HH_NM];
static struct { char name[HH_NM], last[HH_NM]; u8 look[LK_N], stage, uid; } hhM[HH_MAX];
static u8 kin[HU_N][HU_N];
static const char *uName(int uid){ return uid==hhPUid?"PLAYER":hhM[uid-1].name; }
'''

tests = r'''
enum { LEGACY_LINEAGE = 7100, CURRENT_LINEAGE = 7000, RECORDS = 12, RECORD_BYTES = 32 };
static LnE expected[RECORDS];

static void reboot(void){
    memset(lnT,0,sizeof(lnT)); lnCnt=lnKeyV=lnLoaded=0;
}
static void fixtures(void){
    memset(SRAM_BASE,0xFF,sizeof(SRAM_BASE)); reboot();
    strcpy(hhPLast,"OLD FAMILY");
    for(int i=0;i<RECORDS;i++){
        LnE *e=&expected[i];
        snprintf(e->name,sizeof(e->name),"Relative %02d",i);
        e->sex=(u8)(i%3); e->stage=(u8)(i%5); e->cause=(u8)(1+i%2); e->nk=8;
        for(int j=0;j<8;j++){
            e->kh[j]=(u8)(40+2*i+j); e->kr[j]=(u8)(KN_MOTHER+j);
        }
    }
}
static void put_legacy(int n){
    u8 *m=SRAM_BASE+LEGACY_LINEAGE;
    m[0]='L'; m[1]='N'; m[2]=(u8)n; m[3]=0xAB;
    memcpy(m+4,expected,(size_t)n*RECORD_BYTES);
    u8 sum=0x4E;
    for(int i=2;i<4+n*RECORD_BYTES;i++) sum+=m[i];
    m[4+n*RECORD_BYTES]=sum;
}
static void save_current(int n){
    lnCnt=(u8)n; lnKeyV=lnNh(hhPLast);
    memcpy(lnT,expected,(size_t)n*RECORD_BYTES);
    lnSave();
}
static void expect_records(int n,u8 family){
    assert(lnCnt==n&&lnKeyV==family && "Lineage lost existing records or their family key");
    assert(!memcmp(lnT,expected,(size_t)n*RECORD_BYTES));
}
static void full_write(void){
    fixtures();
    memset(SRAM_BASE+WD_OFF,0xA7,WD_LEN);
    memset(SRAM_BASE+EX_OFF,0xE5,EX_LEN);
    SRAM_BASE[STM_OFF]=0x6A;
    save_current(RECORDS);
    for(int i=0;i<WD_LEN;i++) assert(SRAM_BASE[WD_OFF+i]==0xA7 && "Lineage changed the weed stash");
    for(int i=0;i<EX_LEN;i++) assert(SRAM_BASE[EX_OFF+i]==0xE5 && "Lineage changed the expansion mission");
    assert(SRAM_BASE[STM_OFF]==0x6A && "Lineage changed story memory");
    reboot(); lnLoad(); expect_records(RECORDS,lnNh(hhPLast));
    assert(lnShown());
    strcpy(hhPLast,"NEXT FAMILY"); assert(!lnShown());
    strcpy(hhPLast,"OLD FAMILY");
    hhN=1; hhM[0].uid=1; strcpy(hhM[0].name,"Youngest"); kin[1][0]=KN_CHILD;
    linRecord(0,1); reboot(); lnLoad();
    assert(lnCnt==RECORDS && !memcmp(lnT,expected+1,(RECORDS-1)*RECORD_BYTES));
    assert(!strcmp(lnT[RECORDS-1].name,"Youngest") && lnT[RECORDS-1].kr[0]==KN_CHILD);
    hhN=0;
}
static void migrate_full_legacy(void){
    fixtures(); put_legacy(RECORDS);
    const u8 previous_story=SRAM_BASE[STM_OFF];
    u8 previous_stash[WD_LEN], previous_mission[EX_LEN];
    memcpy(previous_stash,SRAM_BASE+WD_OFF,WD_LEN);
    memcpy(previous_mission,SRAM_BASE+EX_OFF,EX_LEN);
    lnLoad(); expect_records(RECORDS,0xAB);
    assert(SRAM_BASE[CURRENT_LINEAGE]=='L' && SRAM_BASE[CURRENT_LINEAGE+1]=='2' && "Legacy lineage was not migrated");
    assert(!memcmp(SRAM_BASE+WD_OFF,previous_stash,WD_LEN));
    assert(!memcmp(SRAM_BASE+EX_OFF,previous_mission,EX_LEN));
    assert(SRAM_BASE[STM_OFF]==previous_story);
    reboot(); lnLoad(); expect_records(RECORDS,0xAB);
}
static void reject_corruption(void){
    fixtures(); put_legacy(2); save_current(1);
    SRAM_BASE[CURRENT_LINEAGE+4]^=1;
    reboot(); lnLoad(); assert(!lnCnt && "A corrupt current payload revived the older ledger");
    SRAM_BASE[CURRENT_LINEAGE]=SRAM_BASE[CURRENT_LINEAGE+1]=0xFF;
    reboot(); lnLoad(); assert(!lnCnt && "A corrupt current tag revived the older ledger");
}
static void clear_new_player(void){
    fixtures(); put_legacy(2);
    lnClear(); assert(!lnCnt && !lnShown());
    reboot(); lnLoad(); assert(!lnCnt && "New player reloaded the previous lineage");
    SRAM_BASE[CURRENT_LINEAGE]=SRAM_BASE[CURRENT_LINEAGE+1]=0xFF;
    reboot(); lnLoad(); assert(!lnCnt && "A damaged empty current record revived the previous lineage");
}
static void reject_legacy_household_tail(void){
    fixtures();
    u8 *h=SRAM_BASE+HH_OFF;
    enum { OLD_MEMBER_BYTES=LK_N9+40, OLD_MEMBER_START=4+24, OLD_HH_BYTES=2047 };
    memset(h,0,OLD_HH_BYTES);
    h[0]='H'; h[1]='8'; h[2]=13;
    for(int i=0;i<13;i++) h[OLD_MEMBER_START+(i+1)*OLD_MEMBER_BYTES-1]=(u8)(i+1);
    /* These values occupy the relationship triples of a large active H8. */
    put_legacy(1);
    u8 check=0x48;
    for(int i=2;i<OLD_HH_BYTES-1;i++) check+=h[i];
    h[OLD_HH_BYTES-1]=check;
    assert(hhBlockLen(h,SL_HH_LEN)==OLD_HH_BYTES);
    lnLoad(); assert(!lnCnt && "Active household relationships were read as lineage");
    assert(hhBlockLen(h,SL_HH_LEN)==OLD_HH_BYTES && "Lineage changed the active household");
}
static void put_compact_household(void){
    u8 *h=SRAM_BASE+HH_OFF;
    memset(h,0,HH_MAXB); h[0]='H'; h[1]='D';
    int end=hhSumAt(h,HH_MAXB,LKPK);
    assert(end>0 && HH_OFF+end<CURRENT_LINEAGE);
    h[end]=0x48;
    assert(hhBlockLen(h,SL_HH_LEN)==end+1);
}
static void migrate_before_continue(void){
    fixtures(); put_compact_household(); put_legacy(RECORDS);
    boot_and_continue();
    assert(SRAM_BASE[WD_OFF]=='W' && SRAM_BASE[EX_OFF]=='X');
    reboot(); lnLoad(); expect_records(RECORDS,0xAB);
}
static void ignore_stale_current_tag(void){
    fixtures();
    /* A previous H8 household left relationship bytes beyond the shorter HD record. */
    u8 *h=SRAM_BASE+HH_OFF;
    memset(h,0,2047);
    h[0]='H'; h[1]='8'; h[2]=13;
    for(int i=0;i<13;i++) h[28+(i+1)*(LK_N9+40)-1]=(u8)(i+1);
    u8 *stale=SRAM_BASE+CURRENT_LINEAGE;
    stale[0]='L'; stale[1]='2'; stale[2]=0; stale[3]=0; stale[4]=0xC2;
    u8 sum=0x48;
    for(int i=2;i<2046;i++) sum+=h[i];
    h[2046]=sum;
    assert(hhBlockLen(h,SL_HH_LEN)==2047);

    put_compact_household();
    put_legacy(2);
    lnLoad(); expect_records(2,0xAB);
    reboot(); lnLoad(); expect_records(2,0xAB);
}
static void reject_malformed_legacy(void){
    fixtures(); put_legacy(1);
    u8 *m=SRAM_BASE+LEGACY_LINEAGE;
    m[4+15]=9; m[4+RECORD_BYTES]+=1; /* Invalid kin count with the original sum still valid. */
    lnLoad(); assert(!lnCnt && "Legacy lineage exposed an out-of-bounds kin count");
}
int main(int argc,char **argv){
    const struct { const char *name; void (*test)(void); } cases[]={
        {"full-write",full_write}, {"full-migration",migrate_full_legacy},
        {"corruption",reject_corruption}, {"new-player-clear",clear_new_player},
        {"active-legacy-household",reject_legacy_household_tail},
        {"startup-continue",migrate_before_continue}, {"stale-current-tag",ignore_stale_current_tag},
        {"malformed-legacy",reject_malformed_legacy},
    };
    assert(argc==2);
    for(unsigned i=0;i<sizeof(cases)/sizeof(*cases);i++) if(!strcmp(argv[1],cases[i].name)){
        cases[i].test(); return 0;
    }
    return 2;
}
'''

with tempfile.TemporaryDirectory(prefix="bore-lineage-save-") as directory:
    harness = Path(directory) / "lineage.c"
    binary = Path(directory) / "lineage"
    harness.write_text("\n".join((prefix, definitions, household_state, household_validation,
                                  lineage, neighbor_saves, startup_continue, tests)),
                       encoding="utf-8")
    subprocess.run([
        os.environ.get("HOST_CC", "cc"), "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror",
        "-Wno-misleading-indentation", "-Wno-sign-compare", "-fsanitize=undefined",
        "-fno-sanitize-recover=all", str(harness), "-o", str(binary),
    ], check=True)
    failures = []
    for case in ("full-write", "full-migration", "corruption", "new-player-clear",
                 "active-legacy-household", "startup-continue", "stale-current-tag", "malformed-legacy"):
        result = subprocess.run([str(binary), case], cwd=directory, capture_output=True, text=True)
        if result.returncode:
            failures.append(case)
            print(f"FAIL {case}: {result.stderr.strip()}")
    if failures:
        raise SystemExit(f"{len(failures)} lineage save regression(s) failed")

print("BORE lineage save: PASS (12 records, startup and legacy migration, corruption, new player clear, household and adjacent saves)")
