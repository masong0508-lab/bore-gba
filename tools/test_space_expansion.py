#!/usr/bin/env python3
"""Exercise EP1's production repair/spacewalk loops at host input/draw boundaries.

The real font, gauge, timing, movement, rewards and modal entry guard run here.
Framebuffer comparisons verify dirty updates; byte counts measure display work,
not hardware frame rate. --old-console demonstrates the visible-cursor regression
against release 21877e5 (when that commit is available) without changing files.
"""
from pathlib import Path
import os
import re
import shlex
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SPACE = (ROOT / 'source/space.h').read_text()
LUNAR = (ROOT / 'source/lunrado.h').read_text()
EXPAND = (ROOT / 'source/expand.h').read_text()
MAIN = (ROOT / 'source/main.c').read_text()


def fn(source, name):
    m = re.search(r'^(?:XPF )?static [^()\n]*\b' + name + r'\([^()\n]*\)\s*\{', source, re.M)
    assert m, name
    depth = 1
    for i in range(m.end(), len(source)):
        depth += (source[i] == '{') - (source[i] == '}')
        if not depth:
            return source[m.start():i + 1] + '\n'
    raise AssertionError(name)


PREFIX = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32;
typedef int16_t s16; typedef int32_t s32;
#define XPF
#define IWRAM_THUMB
#define SW 240
#define SH 160
#define RGB(r,g,b) ((u16)((r)|((g)<<5)|((b)<<10)))
#define WHITE RGB(31,31,31)
#define GOLD RGB(31,26,6)
enum {K_A=1,K_B=2,K_START=8,K_RIGHT=16,K_LEFT=32,K_UP=64,K_DOWN=128,K_L=512};
enum {SK_LOGIC,SFX_STICK,SFX_TICK,V_yahoo,V_nah,M_PROMO,M_PAY,QE_SPACEWALK};
enum {EXT_NONE,EXT_LAUNCH,EXT_SWTRAIN,EXT_FIGHTER,EXT_GOTCHI,EXT_ARCADE,EXT_SYSJOB,EXT_SATJOB};
enum {XP_SPACE,XP_ZOMB,XP_WAR,XP_FIGHT,XP_GOTCHI};
static u16 fb[SW*SH],lcd[SW*SH];
static int cX0,cY0; static unsigned cW=SW,cH=SH;
static u32 vblN;
static int frames,step=1,logic,driver,winMask,held,fireMask,cancelRound,cancelResult,cancelAfter;
static u16 cancelKey,lastKey;
static int mode=-1,visible=-1,modeFrame,astrX=120,astrY=100,panels,swDone;
static int events,saves,extraDone,missing,installed=1,sNrg,money,gains;
static int strictLcd,checkLamps,fullCopies,partialCopies;
static uint64_t copied;
static char lnFb[44];
static u8 rnd8(void){return 100;}
static int skLvl(int s){(void)s;return logic;}
static void px(int x,int y,u16 c){if((unsigned)x<SW&&(unsigned)y<SH)fb[y*SW+x]=c;}
static void rect(int x,int y,int w,int h,u16 c){
    int x0=x<0?0:x,x1=x+w>SW?SW:x+w,y0=y<0?0:y,y1=y+h>SH?SH:y+h;
    for(int yy=y0;yy<y1;yy++)for(int xx=x0;xx<x1;xx++)fb[yy*SW+xx]=c;
}
static void disc(int x,int y,int r,u16 c){
    for(int dy=-r;dy<=r;dy++)for(int dx=-r;dx<=r;dx++)if(dx*dx+dy*dy<=r*r)px(x+dx,y+dy,c);
}
static void line(int x0,int y0,int x1,int y1,u16 c){
    int dx=abs(x1-x0),dy=-abs(y1-y0),sx=x0<x1?1:-1,sy=y0<y1?1:-1,e=dx+dy;
    for(;;){px(x0,y0,c);if(x0==x1&&y0==y1)break;int e2=2*e;if(e2>=dy){e+=dy;x0+=sx;}if(e2<=dx){e+=dx;y0+=sy;}}
}
static void capture(void){
    if(mode!=visible){visible=mode;modeFrame=frames;}
    if(checkLamps&&visible>=0&&visible<3){
        for(int j=0;j<visible;j++){
            u16 want=(winMask&(1<<j))?RGB(6,28,10):RGB(31,10,8);
            assert(lcd[(SH-18)*SW+96+j*24]==want);
        }
    }
}
static void vsync(void){assert(++frames<5000);vblN+=(u32)step;}
static void present(void){vsync();memcpy(lcd,fb,sizeof fb);copied+=sizeof fb;fullCopies++;capture();}
static void vramCopy(int x0,int y0,int x1,int y1){
    assert(x0>=0&&x1<=SW&&y0>=0&&y1<=SH&&x0<x1&&y0<y1);
    for(int y=y0;y<y1;y++)memcpy(lcd+y*SW+x0,fb+y*SW+x0,(size_t)(x1-x0)*2);
    copied+=(uint64_t)(x1-x0)*(y1-y0)*2;partialCopies++;capture();
}
static int cursor(void){
    int lo=-1,hi=-1;
    for(int x=14;x<226;x++)if(lcd[81*SW+x]==WHITE){if(lo<0)lo=x;hi=x;}
    assert(lo>=0&&hi-lo==8);return (lo+hi)/2;
}
static u16 keyNow(void){
    if(strictLcd&&frames)assert(!memcmp(lcd,fb,sizeof fb));
    u16 k=0;
    if(driver==1){
        if(cancelAfter&&frames>=cancelAfter)k=cancelKey;
        else if(cancelRound>=0&&visible==cancelRound&&frames>modeFrame)k=cancelKey;
        else if(cancelResult>=0&&visible==10+cancelResult&&frames>modeFrame)k=cancelKey;
        else if(held&&fireMask)k=K_A;
        else if(visible>=0&&visible<3&&frames>modeFrame&&!(fireMask&(1<<visible))){
            int x=cursor(),zw=20+logic*7,zx=20+100%(200-zw),hit;
            if(winMask==32)hit=x==zx-1; /* visible non-green pixel before the zone */
            else if(winMask==8)hit=x==zx+zw-1; /* final visible green pixel */
            else if(winMask==16)hit=x==zx+zw; /* first non-green pixel */
            else hit=(winMask&(1<<visible))?(x>=zx&&x<zx+zw):(x<zx||x>=zx+zw);
            if(hit){k=K_A;fireMask|=1<<visible;}
        }
    }else if(driver==2){
        if(cancelAfter&&frames>=cancelAfter)k=cancelKey;
        else if(visible==20&&frames>modeFrame)k=K_A;
        else if(frames==2)k=K_A;
        else if(panels<3){
            static const int x[3]={57,173,113},y[3]={40,40,8};
            int dx=x[panels]-astrX,dy=y[panels]-astrY;
            if(dx*dx+dy*dy<11*11)k=K_L|K_A;
            else {if(dx<-2)k|=K_LEFT;if(dx>2)k|=K_RIGHT;if(dy<-2)k|=K_UP;if(dy>2)k|=K_DOWN;}
        }
        if(cancelRound>=0&&panels>=cancelRound&&visible!=20)k=cancelKey;
    }
    lastKey=k;return k;
}
static void sfxPlay(int s){if(driver==2&&s==SFX_STICK)panels++;}
static void voxPlay(int s){(void)s;}
static void moodEvent(int s){(void)s;}
static void vAdd(int*p,int n){*p+=n;}
static void simMoneyAdd(int n){money+=n;}
static void skGain(int s,int n){(void)s;gains+=n;}
static void toast(const char*s){(void)s;}
static void simsSave(void){saves++;}
static void stQEvent(int e,int n){assert(e==QE_SPACEWALK&&n==1);events++;}
static int xpHave(int p){(void)p;return installed;}
static void exNotIn(int p){assert(p==XP_SPACE);missing++;}
static void hhExtraDone(void){extraDone++;}
static void exLaunch(void){abort();}
static void exModeRun(int p){(void)p;abort();}
static void arcGameRun(void){abort();}
'''
font_start = MAIN.index('#include "fontdata.h"')
font = MAIN[font_start:MAIN.index('static void num(', font_start)]
font = font.replace('static int text(', 'static int fontText(')
FONT_WRAPPER = r'''
static int text(int x,int y,const char*s,u16 c,int sc){
    if(!strcmp(s,"FUEL VALVE"))mode=0;
    if(!strcmp(s,"GUIDANCE"))mode=1;
    if(!strcmp(s,"LANDING GEAR"))mode=2;
    if(!strcmp(s,"FIXED")||!strcmp(s,"BOTCHED")){if(mode<10)mode+=10;}
    if(!strcmp(s,"ALL FIXED")||!strcmp(s,"MISSION CONTROL REELS YOU IN"))mode=20;
    assert(x>=0&&x+tw(s,sc)<=SW); /* real font catches cropped instructions/results */
    return fontText(x,y,s,c,sc);
}
'''
slots = (ROOT / 'source/slots.h').read_text()
actual = fn(slots, 'slCat') + fn(slots, 'slNum')
actual += '#define simCat slCat\n#define simCatN slNum\n'
actual += re.search(r'^static const signed char exS64\[64\].*$', (ROOT / 'source/exart.h').read_text(), re.M).group() + '\n'
actual += fn(EXPAND, 'exMix')
for name in ('swHash', 'swNoise', 'swBg', 'swRestore', 'swCopy', 'swGuy', 'swBrake', 'swCoast', 'exSpacewalk'):
    code = fn(SPACE, name)
    if name == 'swGuy':
        code = code.replace('{', '{ astrX=x; astrY=y;', 1)
    actual += code
for name in ('spGlyph', 'spPanel', 'spDamageAlert', 'spRepairLights', 'spRepairGauge', 'lnConsole'):
    source = LUNAR
    if name == 'lnConsole' and '--old-console' in sys.argv:
        source = subprocess.check_output(['git', 'show', '21877e5ed6b34cdd57a2a5d3cba59022e62b169d:source/lunrado.h'], cwd=ROOT, text=True)
    actual += fn(source, name)
actual += fn(LUNAR, 'lnJobRun') + fn(EXPAND, 'exTakeRun')

CASES = r'''
static void reset(int which){
    memset(fb,0,sizeof fb);memset(lcd,0,sizeof lcd);
    frames=0;vblN=0;step=1;logic=0;driver=which;winMask=7;held=fireMask=0;
    cancelRound=cancelResult=-1;cancelAfter=0;cancelKey=K_B;lastKey=0;
    mode=visible=-1;modeFrame=0;astrX=120;astrY=100;panels=swDone=0;
    events=saves=extraDone=missing=money=gains=0;installed=1;sNrg=100;
    strictLcd=which!=0;checkLamps=fullCopies=partialCopies=0;copied=0;
}
static void console_routes(void){
    /* First round reaches these exact edges at one pixel per frame. */
    reset(1);winMask=32;cancelRound=1;assert(lnConsole()==0);
    reset(1);winMask=8;cancelRound=1;assert(lnConsole()==1);
    reset(1);winMask=16;cancelRound=1;assert(lnConsole()==0);
    int routes=3;
    for(int mask=0;mask<8;mask++)for(int dt=1;dt<=6;dt++)for(int lv=0;lv<=10;lv+=5){
        reset(1);winMask=mask;step=dt;logic=lv;checkLamps=1;
        int want=(mask&1)+((mask>>1)&1)+((mask>>2)&1);
        assert(lnConsole()==want);assert(fireMask==7);routes++;
    }
    for(int key=0;key<2;key++)for(int n=0;n<3;n++){
        reset(1);cancelKey=key?K_START:K_B;cancelRound=n;assert(lnConsole()==n);routes++;
        reset(1);cancelKey=key?K_START:K_B;cancelResult=n;assert(lnConsole()==n+1);routes++;
    }
    reset(1);held=1;assert(lnConsole()==1&&fireMask==1);routes++;
    reset(1);winMask=0;cancelAfter=601;fireMask=7;assert(lnConsole()==0);
    assert(fullCopies==1&&partialCopies>600);
    uint64_t baseline=(uint64_t)frames*SW*SH*2;
    assert(copied<baseline/4);
    printf("%d repair input/result routes; 600 gauge frames copy %llu vs %llu bytes at full refresh\n",routes,(unsigned long long)copied,(unsigned long long)baseline);
}
static void gauge_pixels(void){
    u16 prior[SW*SH],want[SW*SH];
    reset(0);spPanel(0);memcpy(prior,fb,sizeof fb);
    int cases=0;
    for(int lv=0;lv<=10;lv++)for(int x=20;x<=220;x++){
        int zw=20+lv*7,zx=20+(x*19)%(200-zw);s16 tr[5];for(int i=0;i<5;i++)tr[i]=(s16)(20+(x+i*31)%201);
        memcpy(fb,prior,sizeof fb);spRepairGauge(zx,zw,x,tr);memcpy(want,fb,sizeof fb);
        /* Every old cursor/trail position must disappear on the dirty pass. */
        for(int i=0;i<5;i++)tr[i]=(s16)(220-i*29);
        spRepairGauge(31,20,220,tr);for(int i=0;i<5;i++)tr[i]=(s16)(20+(x+i*31)%201);
        spRepairGauge(zx,zw,x,tr);assert(!memcmp(want,fb,sizeof fb));cases++;
    }
    printf("%d pixel-exact console dirty-restoration cases with the production font\n",cases);
}
static void space_routes(void){
    for(int v=-519;v<=519;v++){
        int a=swBrake(v),b=swBrake(-v);assert(a==-b&&abs(a)<=abs(v));
        int n=v;for(int i=0;i<32;i++)n=swBrake(n);assert(!n);
        int magnitude=abs(v)-abs(v)/128;if(magnitude>512)magnitude=512;
        assert(swCoast(v)==(v<0?-magnitude:magnitude));assert(swCoast(v)==-swCoast(-v));
    }
    for(int real=0;real<2;real++){
        reset(2);int r=exSpacewalk(real);assert(r==1&&swDone==(real?3:2));
        for(int key=0;key<2;key++){
            reset(2);cancelAfter=2;cancelKey=key?K_START:K_B;assert(!exSpacewalk(real)&&!swDone);
            reset(2);cancelRound=1;cancelKey=key?K_START:K_B;assert(!exSpacewalk(real)&&swDone==1);
        }
    }
    puts("1039 signed drift/brake cases and 10 complete/briefing/partial spacewalk routes passed");
}
static void jobs_and_gates(void){
    reset(1);cancelRound=1;exTakeRun(EXT_SYSJOB);assert(money==350&&sNrg==88&&gains==1&&saves==1&&extraDone==1&&!events);
    reset(1);exTakeRun(EXT_SYSJOB);assert(money==1350&&sNrg==88&&gains==1&&saves==1&&extraDone==1);
    reset(2);cancelRound=1;exTakeRun(EXT_SATJOB);assert(money==500&&sNrg==88&&saves==1&&extraDone==1&&!events);
    reset(2);exTakeRun(EXT_SATJOB);assert(money==1900&&sNrg==88&&saves==1&&extraDone==1&&!events);
    reset(2);cancelRound=1;exTakeRun(EXT_SWTRAIN);assert(!events&&extraDone==1);
    reset(2);exTakeRun(EXT_SWTRAIN);assert(events==1&&extraDone==1);
    const int entries[]={EXT_LAUNCH,EXT_SWTRAIN,EXT_SYSJOB,EXT_SATJOB};
    for(unsigned i=0;i<sizeof entries/sizeof *entries;i++){
        reset(2);installed=0;exTakeRun(entries[i]);assert(missing==1&&extraDone==1&&!frames&&!money&&!events&&!saves&&sNrg==100);
    }
    puts("10 actual job/reward/training/missing-pack entry routes passed");
}
int main(void){console_routes();gauge_pixels();space_routes();jobs_and_gates();return 0;}
'''

# Every modal still returns through the existing life-loop owner restoration.
take_start = MAIN.index('if(exTake&&lcamF==0)')
take_end = MAIN.index('if(lcamF>0)', take_start)
take = MAIN[take_start:take_end]
assert take.index('exTakeRun(t);') < take.index('mGainT=256; gmSync();') < take.index('tmStart();')
assert 'case VS_HOME:' not in fn(EXPAND, 'exVenuePack')
with tempfile.TemporaryDirectory() as td:
    p = Path(td) / 'space.c'
    exe = Path(td) / 'space'
    p.write_text(PREFIX + font + FONT_WRAPPER + actual + CASES)
    flags = shlex.split(os.environ.get('BORE_HOST_SANITIZER_FLAGS', ''))
    subprocess.run([os.environ.get('CC', 'cc'), '-std=c11', '-O2', '-g', '-Werror=implicit-function-declaration',
                    '-fsanitize=address,undefined', '-fno-sanitize-recover=all', '-fno-omit-frame-pointer', *flags,
                    '-I', str(ROOT / 'source'), str(p), '-o', str(exe)], check=True)
    # There is no heap allocation under test; traced hosts cannot run leak
    # scanning. Address/undefined-behavior checks remain enabled and fatal.
    environment = dict(os.environ)
    environment['ASAN_OPTIONS'] = environment.get('ASAN_OPTIONS', '') + ':detect_leaks=0'
    subprocess.run([str(exe)], check=True, env=environment, timeout=60)
