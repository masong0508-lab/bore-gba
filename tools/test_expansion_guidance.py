#!/usr/bin/env python3
"""Run production expansion clocks, routing, ledgers and EP8 journal drawing.

--expand can point at an older expand.h to reproduce the day-255 regression.
The UI fixture checks the shipped font metrics and every draw boundary; it is
not an emulator or a physical-console performance measurement.
"""
from pathlib import Path
import argparse
import os
import re
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
args = argparse.ArgumentParser()
args.add_argument('--expand', type=Path, default=ROOT / 'source/expand.h')
opt = args.parse_args()
EXP = opt.expand.read_text()
STORY = (ROOT / 'source/story.h').read_text()
MAIN = (ROOT / 'source/main.c').read_text()
VEN = (ROOT / 'source/venues.h').read_text()
SLOTS = (ROOT / 'source/slots.h').read_text()


def fn(source, name):
    m = re.search(r'^(?:XPF )?static [^;\n]+\b' + name + r'\([^;{}\n]*\)\s*\{', source, re.M)
    assert m, name
    tokens = re.compile(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|//[^\n]*|/\*[\s\S]*?\*/|[{}]')
    depth = 0
    for t in tokens.finditer(source, m.end() - 1):
        depth += (t[0] == '{') - (t[0] == '}')
        if depth == 0:
            return source[m.start():t.end()] + '\n'
    raise AssertionError(name)


def line(source, pattern):
    m = re.search('^' + pattern + '.*$', source, re.M)
    assert m, pattern
    return m[0] + '\n'


def section(source, start, end):
    lo = source.index(start)
    return source[lo:source.index(end, lo)]


defs = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef uint8_t u8;typedef uint16_t u16;typedef uint32_t u32;
typedef long long money_t;
#define EWRAM_BSS
#define XPF
#define RGB(r,g,b) ((r)|((g)<<5)|((b)<<10))
#define GOLD RGB(31,26,7)
static u8 SRAM_BASE[8192];
'''
for pattern in (r'enum \{ XP_SPACE', r'enum \{ XS_NONE', r'enum \{ XMODE_NONE',
                r'typedef struct .*\} XT;', r'typedef struct .*\} XMs;', r'typedef struct .*\} XPk;',
                r'static const u8 xpBase\[', r'#define EX_OFF ', r'#define EX_LEN ',
                r'#define EXD_OFF ', r'#define BM_OFF '):
    defs += line(EXP, pattern)
defs += section(STORY, 'enum { QK_NONE', 'typedef struct')
defs += section(EXP, 'enum { QK_PETS', '// the handheld')
defs += section(VEN, 'enum { VA_FOURTH', '#undef NO')
ep = section(EXP, '// ---- 8 BOREpilogue', '// ---- THE BASE GAME')
venue_rows = section(VEN, 'typedef struct { u8 ct, wp, fl;', '#define NVEN')
symbols = sorted(set(re.findall(r'\b(?:SE_|QE_|CT_|SC_|SK_|AG_|AMAP_)[A-Z0-9_]+', ep + venue_rows + fn(EXP,'exQEvent'))))
defs += 'enum {' + ','.join(symbols) + '};\n'
for macro in ('XMS', 'TA', 'TE', 'TD', 'TS', 'TK', 'TL'):
    defs += line(EXP, r'#define ' + macro + r'\(')
defs += ep + venue_rows
defs += r'''
static XPk xPk[XP_N];
static u8 exP,exM,exTk,exCnt,exDay=255,exShown,exLastP,exLastM,exModal;
static int simDay,sgDirty,nbOk,installed=1,reads,setupCalls,paid;
static struct {int home,cur;} nbT;
static int here=-1;static int trvHere(int ct){return ct==here;}
static int hhPUid,petN,bfWins,hhN,skillLvl,jobLvl,simTricks,simDone;
static money_t cash;
static money_t simMoneyI(void){return cash;}
#define HU_N 10
#define RF_FRIEND 1
static u8 relF[HU_N][HU_N];
static int exKv[1];
static int exPetBest(int k){(void)k;return 0;}
static int secCount(int k){(void)k;return 0;}
static int skLvl(int k){(void)k;return 0;}
static int exkIs(int k){(void)k;return 0;}
static int exkVal(int k,int a,const int*v){(void)k;(void)a;(void)v;return 0;}
static int xpHave(int p){return p==XP_BASE||installed;}
static void exHClearAll(void){}
static void exScSetup(const XMs*x){assert(x);setupCalls++;}
static int arOn,arPend;
static void simMoneyAdd(money_t n){paid+=(int)n;}
static void dnaAdd(int n){assert(n==15);}
static void persSave(void){}
static void simsSave(void){}
static int exSongBit(int p){(void)p;return 0;}
static void jbUnlock(int b){assert(!b);}
enum {V_yahoo};static void voxPlay(int v){assert(v==V_yahoo);}
#include "source/kingdone.h"
static u8 readByte(volatile const u8*p){assert(p>=SRAM_BASE&&p<SRAM_BASE+8192);reads++;return *p;}
'''
defs += line(STORY, r'#define STB_OFF ')
defs += ''.join(fn(STORY,name) for name in ('stbGet','stbSet','stbEarned'))
if '#define EX_DAY255 ' in EXP:
    defs += line(EXP, r'#define EX_DAY255 ')
defs += fn(EXP, 'exDay8')
for optional in ('exDayStart', 'exDays'):
    if re.search(r'\b' + optional + r'\(void\)\{', EXP):
        defs += fn(EXP, optional)
for name in ('exMs','exTkN','exSoon','exSum','exSave','exClear','exLoadFrom','exLoad',
             'exDoneBit','exDoneSet','bmDoneBits','bmDoneSet','exDone','exPackDone','exNext',
             'exVal','exStart','exComplete'):
    body = fn(EXP, name)
    if name in ('exDoneBit','exPackDone'):
        body = re.sub(r'\bm\[([^\]]+)\]', r'readByte(m+(\1))', body)
    defs += body
if 'static int exActionPlace(' in EXP:
    defs += fn(EXP, 'exActionPlace')
else:
    defs += 'static int exActionPlace(int a){(void)a;return -1;}\n'  # old-source clock reproduction only
defs += fn(EXP, 'exPlace')
defs += fn(SLOTS, 'slNum') + fn(SLOTS, 'slCat')
defs += r'''
#define simCat slCat
static char exB[52];static const char*lnote;static int lnoteT;
enum {SFX_STICK};static void sfxPlay(int n){assert(n==SFX_STICK);}
static void exCountUp(int k){(void)k;assert(!"recipe must not use unrelated counters");}
'''
defs += ''.join(fn(EXP,name) for name in ('exEvKind','exTkDone','exQEvent','exTkText'))
defs += '#include "source/fontdata.h"\n'
defs += line(MAIN, r'static signed char fAsc\[')
for name in ('fIdx','fCode','fNext','tw'):
    defs += fn(MAIN, name)
defs += r'''
static int texts,rects,barWidth;static char moneyLine[64];
static void text(int x,int y,const char*s,u16 c,int scale){
    (void)c;assert(scale==1);assert(x==16&&x+tw(s,scale)<=224);
    assert(y>=111&&y+9<=141);texts++;
    if(!strncmp(s,"EARNED ",7)){assert(strlen(s)<sizeof moneyLine);strcpy(moneyLine,s);}
}
static void rect(int x,int y,int w,int h,u16 c){
    (void)c;assert(x>=16&&x+w<=224&&w>=0&&y==140&&h==3);rects++;
    if(c==RGB(10,25,18))barWidth=w;
}
#include "source/expilogue.h"
static void init(void){
    static const int count[XP_N]={5,5,10,5,15,20,10,16};
    for(int p=0;p<XP_N;p++){xPk[p].ms=xmEpi;xPk[p].n=count[p];}
    nbOk=1;nbT.home=1;nbT.cur=2;installed=1;
}
static void clocks(void){
    const XT t={.k=QK_DAYS,.n=1};int cases=0;
    for(int day=0;day<1024;day++){
        memset(SRAM_BASE,0xa5,sizeof SRAM_BASE);simDay=day;exStart(XP_EPI,13);
        assert(exVal(&t)==0&&"a newly started day mission counted a day immediately");
        exTk|=0x83;exSave();u8 saved[EX_LEN];memcpy(saved,SRAM_BASE+EX_OFF,EX_LEN);
        exClear();exLoad();assert(exVal(&t)==0&&(exTk&0x83)==0x83);
        installed=0;xPk[XP_EPI].ms=0;exClear();exLoad();assert(!exMs());exSave();
        assert(!memcmp(saved,SRAM_BASE+EX_OFF,EX_LEN));
        installed=1;xPk[XP_EPI].ms=xmEpi;exLoad();
        for(int elapsed=0;elapsed<256;elapsed++){
            simDay=day+elapsed;assert(exVal(&t)==elapsed);cases++;
        }
        for(int i=0;i<8192;i++)if(i<EX_OFF||i>=EX_OFF+EX_LEN)assert(SRAM_BASE[i]==0xa5);
    }
    for(int anchor=0;anchor<255;anchor++){
        exDay=anchor;exTk=0x82;simDay=anchor;assert(exVal(&t)==0);
        simDay=anchor+1;assert(exVal(&t)==1); /* legacy visit and task bits */
    }
    simDay=255;exStart(XP_EPI,12);exComplete();
    assert(exM==13&&exVal(&t)==0&&exModal==2); /* automatic next chapter */
    printf("%d elapsed-day cases, 1,024 save/suspend/resume routes, legacy bits and next-chapter day255 passed\n",cases);
}
static int oldCount(int p){int n=0;for(int i=0;i<xPk[p].n;i++)n+=exDone(p,i);return n;}
static void ledgers(void){
    unsigned rng=0x12345678;int checks=0;
    for(int trial=0;trial<4096;trial++){
        u8*m=SRAM_BASE+EXD_OFF;m[0]='X';m[1]='D';u8 c=0x3c;
        for(int b=0;b<8;b++){rng=rng*1664525u+1013904223u;m[2+b]=rng>>24;c^=m[2+b];}m[10]=c;
        SRAM_BASE[BM_OFF]='N';SRAM_BASE[BM_OFF+1]=rng;SRAM_BASE[BM_OFF+2]=rng>>8;
        SRAM_BASE[BM_OFF+3]=(u8)(0x4d^SRAM_BASE[BM_OFF+1]^SRAM_BASE[BM_OFF+2]);
        SRAM_BASE[KD_OFF]=rng>>16;SRAM_BASE[KD_OFF+1]=rng>>24;
        SRAM_BASE[KD_OFF+2]=kdSumOf(SRAM_BASE[KD_OFF],SRAM_BASE[KD_OFF+1]);
        if(trial&1)m[10]^=1;
        if(trial&2)SRAM_BASE[BM_OFF+3]^=1;
        if(trial&4)SRAM_BASE[KD_OFF+2]^=1;
        for(int p=0;p<XP_N;p++){xPk[p].ms=0;assert(exPackDone(p)==oldCount(p));checks++;}
    }
    for(int p=0;p<XP_N;p++)xPk[p].ms=xmEpi;
    memset(SRAM_BASE+EXD_OFF,0,11);for(int b=0;b<60;b++)exDoneSet(b);
    reads=0;assert(oldCount(XP_EPI)==20);int before=reads;
    reads=0;assert(exPackDone(XP_EPI)==20);int after=reads;assert(after==11&&before==240);
    assert(exPackDone(-1)==0&&exPackDone(XP_N)==0);
    printf("%d valid/damaged/absent-table completion comparisons; EP8 ledger reads %d -> %d\n",checks,before,after);
}
static void routes(void){
    int ct=-99;exP=XP_EPI+1;exM=1;exTk=0;exCnt=9;exDay=42;exSave();
    u8 saved[8192];memcpy(saved,SRAM_BASE,sizeof saved);
    assert(exPlace(&ct)&&ct==CT_POOL);assert(!memcmp(saved,SRAM_BASE,sizeof saved));
    here=CT_POOL;assert(!exPlace(&ct)); /* already at the next action: no duplicate cab ride */
    exTk=1;assert(exPlace(&ct)&&ct==CT_CINEMA);
    here=-1;
    exTk=3;assert(exPlace(&ct)&&ct==CT_BAR);
    exTk=7;ct=-99;assert(!exPlace(&ct)&&ct==-99);
    exM=16;exTk=0;assert(xmEpi[16].t[0].k==QK_DO&&xmEpi[16].t[0].a==VA_GROCER);
    assert(exPlace(&ct)&&ct==CT_GROCER);
    exQEvent(QE_VACT,VA_LATTE);assert(!exTk);
    exQEvent(QE_VACT,VA_GROCER);assert(exTk==1);exClear();exLoad();assert(exM==16&&exTk==1);
    exQEvent(SE_EAT,1);assert(exTk==3);
    exM=18;exTk=3;assert(exPlace(&ct)&&ct==-2);nbT.cur=nbT.home;assert(!exPlace(&ct));
    nbT.cur=2;installed=0;xPk[XP_EPI].ms=0;assert(!exPlace(&ct));
    installed=1;xPk[XP_EPI].ms=xmEpi;
    for(unsigned i=0;i<sizeof venues/sizeof *venues;i++)for(int a=venues[i].a0;a<venues[i].a0+venues[i].an;a++)assert(exActionPlace(a)==venues[i].ct);
    assert(exActionPlace(-1)==-1&&exActionPlace(255)==-1);
    puts("venue action destinations, completed-task skipping, actual grocery purchase, home return and missing-pack gates passed");
}
static void guidance(void){
    exTk=0;int cases=0;
    memset(SRAM_BASE+STB_OFF,0,3);
    for(int m=0;m<20;m++)for(int v=0;v<5;v++){
        int earned=(int[]){0,1234,50000,100000,200000}[v];cash=earned;texts=rects=barWidth=0;moneyLine[0]=0;
        u8 saved[8192];memcpy(saved,SRAM_BASE,sizeof saved);exEpiJournal(m,&xmEpi[m]);
        assert(!memcmp(saved,SRAM_BASE,sizeof saved)&&texts>=2);
        int money=0;
        for(int i=0;i<exTkN(&xmEpi[m]);i++)if(xmEpi[m].t[i].k==QK_MONEY){
            int goal=(int)xmEpi[m].t[i].n;int value=earned<goal?earned:goal;
            char expected[64];snprintf(expected,sizeof expected,"EARNED %d / %d",value,goal);
            assert(!strcmp(moneyLine,expected)&&barWidth==value*208/goal);money=1;
        }
        assert(texts==2+money);cases++;
    }
    cash=0;exTk=7;texts=rects=barWidth=0;exEpiJournal(19,&xmEpi[19]);
    assert(!strcmp(moneyLine,"EARNED 100000 / 100000")&&barWidth==208);
    cash=400000;stbSet();cash=5;exTk=0;
    u8 saved[8192];memcpy(saved,SRAM_BASE,sizeof saved);
    char task[60];exTkText(&xmEpi[19].t[1],0,task);exEpiJournal(19,&xmEpi[19]);
    assert(!strcmp(moneyLine,"EARNED 0 / 100000")&&!memcmp(saved,SRAM_BASE,sizeof saved));
    assert(stbEarned()==0&&memcmp(saved,SRAM_BASE,sizeof saved)); /* real progression may repair; display must not */
    texts=rects=0;exEpiJournal(-1,&xmEpi[0]);exEpiJournal(20,&xmEpi[0]);exEpiJournal(0,0);assert(!texts&&!rects);
    printf("%d actual EP8 chapter/progress draws fit shipped font, read only, clamp earnings, and retain completed goals\n",cases);
}
int main(void){init();clocks();ledgers();routes();guidance();return 0;}
'''

# The new helpers must belong to EP8's fixed slot, with the caller gated by exMs.
if opt.expand == ROOT / 'source/expand.h':
    from make_packs import pack_names
    assert {'exEpiJournal', 'exEpiHints'} <= set(pack_names(5))
    journal = fn(EXP, 'exJournal')
    assert journal.index('if(!x)') < journal.index('if(p==XP_EPI) exEpiJournal(')

with tempfile.TemporaryDirectory() as td:
    src = Path(td) / 'guidance.c'
    exe = Path(td) / 'guidance'
    src.write_text(defs)
    subprocess.run([os.environ.get('CC','cc'),'-std=c11','-O2','-g','-fsanitize=address,undefined',
                    '-fno-sanitize-recover=all','-Werror=implicit-function-declaration',
                    *shlex.split(os.environ.get('BORE_HOST_SANITIZER_FLAGS','')),
                    '-I',str(ROOT),str(src),'-o',str(exe)],check=True)
    env = dict(os.environ)
    env['ASAN_OPTIONS'] = 'detect_leaks=0:halt_on_error=1'
    subprocess.run([str(exe)],env=env,check=True)
