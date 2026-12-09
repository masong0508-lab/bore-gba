#!/usr/bin/env python3
"""Execute the shipped Horde formatters and HUD update with the shipped font."""
from pathlib import Path
import os
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
H = (ROOT / 'source/horde.h').read_text()
HUD = (ROOT / 'source/hud.h').read_text()
MAIN = (ROOT / 'source/main.c').read_text()
SIMS = (ROOT / 'source/sims.h').read_text()


def fn(source, name):
    match = re.search(r'^static [^()\n]*\b' + name + r'\([^()\n]*\)\s*\{', source, re.M)
    assert match, name
    depth = 1
    for i in range(match.end(), len(source)):
        depth += (source[i] == '{') - (source[i] == '}')
        if not depth:
            return source[match.start():i + 1] + '\n'
    raise AssertionError(name)


prefix = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32;
#define EWRAM_BSS
#define SW 240
#define SH 160
#define RGB(r,g,b) ((r)|((g)<<5)|((b)<<10))
#define WHITE RGB(31,31,31)
#define GOLD RGB(31,26,7)
#define SPEC_MAX 1000
#define XO_CLOCK 0
#define TW_N 6
#define HH_MAX 7
#define XH_ALLY 99
enum { XH_NONE,XH_BORE,XH_SOLD,XH_CHAL,XH_SPRINT,XH_BRUTE,XH_BOSS,XH_SCREAM,XH_BLOAT };
#include "fontdata.h"
static signed char fAsc[128]; static u8 fAscOk;
static u8 hzOn,hzWar,hzPhase,hzLives,hzInf,hzOrder,hzCombo,hzContract,hzSquadLimit,hzScenario,hzClean;
static u16 hzWave,hzLastCleared,hzCures,hzSpawnLeft;
static u32 hzScore;
static u8 twOn[TW_N],exHT[TW_N],exHDie[TW_N],exAlly[TW_N],exHPend[TW_N];
static int hhN,hudFormats,goalFormats,leftCalls,fieldCalls,pendingCalls,allyCalls;
static int lscore,lspec,lspecOn,lfr,lskl,lskate,lhave,ldead,lnear,lcamF,simAct,lstun;
static int lnoteT,lnPerf,lpts,trnOn,trnMode,trnLeft,lcN,lcNmN,lcPts,lcBankT,lcBank;
static int sHud,lsw,curFl,pkHome=-1,simMin,xo[1];
static uint64_t simMoney;
static char lnBuf[64]; static const char*lnote; static const char*lcNm[8];
static struct {char name[24];} hhM[HH_MAX];
static int pipeOk(void){return 1;}
static const char*ctrHint(void){return "R COUNTER";}
static const char*htBlockHint(void){return 0;}
static const char*venueHint(void){return 0;}
static const char*wdHint(void){return 0;}
static const char*jbHint(void){return 0;}
static const char*trnGoalHint(void){return "GOAL";}
static int hhNearest(void){return -1;}
static int simInShift(void){return 0;}
static int simIsNight(void){return 0;}
static int fxWxHud(void){return 0;}
static void fxWxIcon(int x,int y){(void)x;(void)y;}
static const char*simsClock(void){return "NOON";}
static u16 lite(u16 c,int v){(void)v;return c;}
static int cx0,cx1=SW,rects,draws;
static struct {char str[160];int x,xr,clip0,clip1;} drawn[64];
static void rect(int x,int y,int w,int h,u16 c){(void)x;(void)y;(void)w;(void)h;(void)c;rects++;}
static void clipSet(int x,int y,int xr,int yr){(void)y;(void)yr;cx0=x;cx1=xr;}
static void clipAll(void){cx0=0;cx1=SW;}
'''

font = ''.join(fn(MAIN, name) for name in ('fIdx', 'fCode', 'fNext', 'tw'))
strings = fn(SIMS, 'simCat') + fn(SIMS, 'simCatN')
draw = r'''
static int text(int x,int y,const char*s,u16 c,int sc){
    (void)y;(void)c;assert(draws<64);assert(strlen(s)<sizeof drawn[0].str);
    strcpy(drawn[draws].str,s);drawn[draws].x=x;drawn[draws].xr=x+tw(s,sc);
    drawn[draws].clip0=cx0;drawn[draws].clip1=cx1;draws++;return x+tw(s,sc);
}
static int numText(int x,int y,int n,u16 c){char b[16];simCatN(b,n);return text(x,y,b,c,1);}
static char*simCatShort(char*b,uint64_t n){return simCatN(b,(int)n);}
'''
defs = re.search(r'^enum \{ HZO_DENS[^\n]*', H, re.M).group() + '\n'
defs += 'static u8 hzOpt[HZO_N];\n#define HZC_N 6\n'
start = H.index('typedef struct { const char*name,*rules;')
end = H.index('\n};', start) + 3
defs += H[start:end] + '\n'
defs += H[H.index('#define HZS_N'):H.index('static u8 hzContract,')] + '\n'
defs += fn(H, 'hzScenarioValid')
body = ''
for name in ('hzField', 'hzAllies', 'hzPending', 'hzSquadN', 'hzLeft', 'hzHudText', 'hzHudGoal'):
    actual = fn(H, name)
    counter = {'hzField': 'fieldCalls', 'hzAllies': 'allyCalls', 'hzPending': 'pendingCalls',
               'hzLeft': 'leftCalls', 'hzHudText': 'hudFormats', 'hzHudGoal': 'goalFormats'}.get(name)
    if counter:
        actual = actual.replace('{', '{' + counter + '++;', 1)
    body += actual
top = HUD[:HUD.index('// ---- bottom panel ----')]
cases = r'''
static void defaults(void){
    memset(hudKeys,0,sizeof hudKeys);memset(hzOpt,0,sizeof hzOpt);
    memset(twOn,0,sizeof twOn);memset(exHT,0,sizeof exHT);memset(exHDie,0,sizeof exHDie);
    memset(exAlly,0,sizeof exAlly);memset(exHPend,0,sizeof exHPend);
    hzOn=1;hzWar=0;hzContract=1;hzScenario=hzClean=0;hzPhase=1;hzLives=3;hzWave=1;
    hzInf=hzOrder=hzCombo=0;hzLastCleared=hzCures=0;hzSpawnLeft=12;hzSquadLimit=6;
    ldead=lnear=lcamF=simAct=lstun=lnoteT=lcN=lcNmN=lcBankT=lspecOn=0;
    lsw=lskate=curFl=sHud=trnOn=lfr=0;pkHome=-1;hhN=0;lnote=0;clipAll();
}
static void frame(int all){
    hudFormats=goalFormats=leftCalls=fieldCalls=pendingCalls=allyCalls=0;
    rects=draws=hudRcN=0;hudTopUpdate(all);
    assert(hudFormats==(hzOn?1:0));
    assert(leftCalls==(hzOn&&hzPhase!=0&&hzPhase!=2?1:0));
    assert(fieldCalls==leftCalls&&pendingCalls==leftCalls&&allyCalls<=1);
    for(int i=0;i<draws;i++)if(drawn[i].x>=182){assert(drawn[i].xr<=238);}
}
static int saw(const char*s){for(int i=0;i<draws;i++)if(!strcmp(drawn[i].str,s))return i+1;return 0;}
static void widths(void){
    const int waves[]={0,1,9,10,99,100,999,1000,9999,65535};
    const int lives[]={0,1,3,5,6,9,10,250,254,255};
    const int enemies[]={0,1,9,10,48,54,99,100,65535};
    const int phases[]={0,1,2,255};
    int checked=0;defaults();
    /* Exercise all three optional fields together, including invalid/transient maxima. */
    hzInf=255;hzCombo=255;hzOpt[HZO_NEEDS]=3;hzOrder=255;
    twOn[0]=exHT[0]=1;exHPend[1]=1;twOn[2]=exAlly[2]=1;
    for(unsigned w=0;w<sizeof waves/sizeof *waves;w++)
    for(unsigned l=0;l<sizeof lives/sizeof *lives;l++)
    for(unsigned n=0;n<sizeof enemies/sizeof *enemies;n++)
    for(unsigned p=0;p<sizeof phases/sizeof *phases;p++)
    for(int war=0;war<2;war++){
        hzWave=waves[w];hzLives=lives[l];hzSpawnLeft=enemies[n];hzPhase=phases[p];hzWar=war;
        const char*s=hzHudText();assert(strlen(s)<28);assert(tw(s,1)<=54);checked++;
    }
    defaults();hzWave=9999;hzLives=6;hzSpawnLeft=54;
    assert(!strcmp(hzHudText(),"W9999 L6 54"));
    hzLives=255;assert(strstr(hzHudText(),"L*"));
    defaults();hzSpawnLeft=7;twOn[0]=exHT[0]=1;exHPend[1]=1;
    exHPend[2]=XH_ALLY;twOn[3]=exHT[3]=exHDie[3]=1;twOn[4]=exAlly[4]=1;
    assert(!strcmp(hzHudText(),"W1 L3 9"));
    printf("%d right-cell width cases, exact normal counters and pending/ally exclusions passed\n",checked);
}
static void goals(void){
    const int widths[]={76,60,59,43};unsigned key=0,prior=0;int checked=0;defaults();
    for(int id=1;id<=HZC_N;id++){
        hzContract=id;const HzContract*c=&hzContracts[id-1];
        for(int w=0;w<=c->waves+2;w++)for(int cure=0;cure<=c->cures+2;cure++)
        for(unsigned width=0;width<sizeof widths/sizeof *widths;width++){
            hzLastCleared=w;hzCures=cure;
            const char*s=hzHudGoal(widths[width],&key);
            assert(s&&strlen(s)<28&&tw(s,1)<=widths[width]&&key);checked++;
        }
        hzLastCleared=hzCures=65535;const char*s=hzHudGoal(76,&key);
        assert(s&&tw(s,1)<=76);assert(key!=prior);prior=key;
    }
    defaults();hzCures=3;assert(!strcmp(hzHudGoal(76,&key),"W0/5 C3/12"));
    assert(!strcmp(hzHudGoal(43,&key),"CURE 3/12"));
    hzCures=11;assert(!strcmp(hzHudGoal(43,&key),"C11/12"));
    hzCures=12;hzLastCleared=2;assert(!strcmp(hzHudGoal(43,&key),"W2/5"));
    for(int id=0;id<=255;id++){hzContract=id;if(id<1||id>HZC_N)assert(!hzHudGoal(76,&key)&&!key);}
    hzContract=1;hzWar=1;assert(!hzHudGoal(76,&key)&&!key);
    hzWar=0;hzOn=0;assert(!hzHudGoal(76,&key)&&!key);
    hzOn=1;assert(!hzHudGoal(0,&key));
    printf("%d contract/font/badge width cases, clamped completion and invalid IDs passed\n",checked);
}
static void updates(void){
    defaults();frame(1);assert(saw("W0/5 C0/12"));
    for(int i=0;i<64;i++){lfr++;frame(0);assert(!rects&&!draws&&!hudRcN);}
    hzCures=1;frame(0);assert(saw("W0/5 C1/12"));assert(hudRcN==1&&hudRc[0].x0==102);
    hzLastCleared=1;frame(0);assert(saw("W1/5 C1/12"));assert(hudRcN==1&&hudRc[0].x0==102);
    unsigned old=hudKeys[HK_MSG];hzContract=5;frame(0);assert(hudKeys[HK_MSG]!=old);
    lnote="KEEP NOTE";lnoteT=10;frame(0);assert(saw("KEEP NOTE")&&!goalFormats);
    lnoteT=0;lnear=1;frame(0);assert(saw("R OPEN FRIDGE")&&!goalFormats);
    lnear=0;lcN=2;frame(0);assert(saw("COMBO X2")&&!goalFormats);
    lcN=0;lcBankT=10;frame(0);assert(saw("COMBO")&&!goalFormats);
    lcBankT=0;lcamF=1;frame(0);assert(saw("BIG COMBO")&&!goalFormats);
    lcamF=0;lspecOn=1;frame(0);assert(saw("SPECIAL")&&!goalFormats);
    lspecOn=0;lsw=lskate=1;curFl=2;frame(0);
    int at=saw("CURE 1/10");assert(at);at--;
    assert(drawn[at].x>=drawn[at].clip0&&drawn[at].xr<=drawn[at].clip1);
    assert(saw("SW")&&saw("F3"));
    frame(0);assert(!rects&&!draws&&!hudRcN);
    hzWar=1;frame(0);assert(!saw("CURE 1/10"));
    for(int i=0;i<16;i++){frame(0);assert(!rects&&!draws&&!hudRcN);}
    old=hudKeys[HK_MSG];hzPhase=0;frame(0);assert(!leftCalls&&!fieldCalls&&!pendingCalls);
    assert(hudKeys[HK_MSG]==old&&hudRcN==1&&hudRc[0].x0==182);
    hzPhase=2;frame(0);assert(!leftCalls&&hudKeys[HK_MSG]==old&&hudRcN==1&&hudRc[0].x0==182);
    hzOn=0;frame(0);assert(!hudFormats&&!goalFormats&&!leftCalls);
    puts("prompt/note/combo priority, contract/progress invalidation, Front Line isolation, one-format frames and unchanged-frame no-redraw passed");
}
int main(void){widths();goals();updates();return 0;}
'''

with tempfile.TemporaryDirectory() as directory:
    source = Path(directory) / 'horde_hud.c'
    executable = Path(directory) / 'horde_hud'
    source.write_text(prefix + font + strings + draw + defs + body + top + cases)
    subprocess.run([os.environ.get('CC', 'cc'), *os.environ.get('BORE_HOST_SANITIZER_FLAGS', '').split(), '-std=c11', '-O1',
                    '-Werror=implicit-function-declaration', '-fsanitize=address,undefined',
                    '-fno-sanitize-recover=undefined', '-I', str(ROOT / 'source'),
                    str(source), '-o', str(executable)], check=True)
    # This harness allocates no heap data. Disable LeakSanitizer, which cannot
    # inspect threads under a traced runner; retain address/undefined checks.
    env = dict(os.environ)
    env['ASAN_OPTIONS'] = env.get('ASAN_OPTIONS', '') + ':detect_leaks=0'
    subprocess.run([str(executable)], check=True, env=env)
