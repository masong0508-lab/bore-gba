#!/usr/bin/env python3
"""Cartridge arena layouts, real walkability/exit search, restore and picker checks.

The six original authored maps are pinned to their delivered content hashes.
The new maps are exercised using production tile heights, hhWalk/hhFindExits,
arena constructors/scatter, font widths, preview and picker controller code.
This is a host fixture, not an emulator playthrough or a hardware FPS test.
"""
from pathlib import Path
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
GEN = (ROOT / 'tools/make_arenas.py').read_text()
A = (ROOT / 'source/arena.h').read_text()
H = (ROOT / 'source/house.h').read_text()
M = (ROOT / 'source/main.c').read_text()
S = (ROOT / 'source/sims.h').read_text()
R = (ROOT / 'source/ramps.h').read_text()


def fn(source, name):
    match = re.search(r'^(?:XPF )?static [^\n]*\b' + name + r'\([^()\n]*\)\s*\{', source, re.M)
    assert match, name
    depth = 1
    for i in range(match.end(), len(source)):
        depth += (source[i] == '{') - (source[i] == '}')
        if not depth:
            return source[match.start():i + 1] + '\n'
    raise AssertionError(name)


def authored_checks():
    subprocess.run(['python3', str(ROOT / 'tools/make_arenas.py'), '--check'], check=True)
    ns = {'__file__': str(ROOT / 'tools/make_arenas.py')}
    exec(GEN[:GEN.index('for m in MAPS:')], ns)
    old = (
        '74188a55e48f2f1f6820c4916fe24671f92d46d21990ae8f3c24dbf6ee0e8949',
        '8a294958434284a61b803796c4ada007201c2ab6bee4dba07b7519f5bd25c013',
        '0e5799be432680bcd145e99cf2395c7e663abb89ba67b55e1a91ad7c7fba7930',
        '8eabc1d056e2bc5134fa2e5cdc911b46d32df2a691dc505b281c8f15ac46f34b',
        'f37de406a876f8e6b21c152736abc9ac4c7dd69928bed63ddc0c4bc4c74c585b',
        'a9827ec163190bc717b478ee1386ff696ff9a2fd879c91f2b7ac234fb5564d1f',
    )
    digests = []
    for a in ns['MAPS']:
        data = {'name': a.name, 'blurb': a.blurb, 'count': a.scatter_n,
                'kinds': [ns['CAT'][k][:2] for k in a.kinds],
                'cells': [[a.t[y][x], a.f[y][x], a.w[y][x], a.z[y][x], a.c[y][x]]
                          for y in range(40) for x in range(40)]}
        digests.append(hashlib.sha256(json.dumps(data, separators=(',', ':')).encode()).hexdigest())
    assert tuple(digests[:6]) == old, 'a delivered original arena changed'
    assert len(digests) == 12 and len(set(digests)) == 12
    print('6 original arena content hashes retained; 12 distinct generated maps match source')
    return ns['FLC']


PREFIX = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t u8;typedef uint16_t u16;typedef uint32_t u32;typedef int16_t s16;typedef int32_t s32;
#define XPF
#define MW 40
#define MH 40
#define SW 240
#define SH 160
#define NFL 80
#define FL_AIR 15
#define FL_W0 72
#define FL_WN 8
#define CC 8
#define TW_N 6
#define HH_MAX 7
#define TW_V(k) (HH_MAX-1-(k))
#include "rampdata.h"
#define WHITE RGB(31,31,31)
#define GOLD RGB(31,26,7)
#define RGB(r,g,b) ((r)|((g)<<5)|((b)<<10))
#define K_A 1
#define K_B 2
#define K_START 8
#define K_UP 64
#define K_DOWN 128
static char lifeMap[MH][MW+1];static u8 floorMap[MH][MW],wallMap[MH][MW];
static int spx,spy,bdx,bdy,arOn,wDirty,camSnap,curFl;
static s32 lfx,lfy;
static struct {u32 before;u8 data[6000];u32 after;} backup;
#define inmS backup.data
static struct {s32 fx,fy;} hhM[7];static int hhN;
static u8 twOn[TW_N];
static struct {struct {s32 fx,fy;}w;} petM[2];static int petN;
static int invalidations;
static void liveInvalidate(void){invalidations++;}
static unsigned rng=1,rndCalls;static int rngConstant=-1;
static u8 rnd8(void){rndCalls++;rng=rng*1664525u+1013904223u;return rngConstant>=0?(u8)rngConstant:(u8)(rng>>24);}
static void arTank(void);
static int rampTop(int x,int y,char c){(void)x;(void)y;(void)c;assert(!"arenas must not contain ramps");return 99;}
static s16 thTab[256];static u8 thOk;
static u16 hhDist[MW*MH],hhQ[MW*MH],hhEx[16];static u8 hhWm[MW*MH];
static int hhExN,hhExX,hhExY;static const int hhDx[4]={1,0,-1,0},hhDy[4]={0,1,0,-1};
#include "fontdata.h"
static signed char fAsc[128];static u8 fAscOk;
static u16 pixels[SH][SW],reference[SH][SW];static int rectCalls;
static void rect(int x,int y,int w,int h,u16 c){
    assert(x>=0&&y>=0&&w>0&&h>0&&x+w<=SW&&y+h<=SH);rectCalls++;
    for(int yy=y;yy<y+h;yy++)for(int xx=x;xx<x+w;xx++)pixels[yy][xx]=c;
}
static u16 keys[64];static int keyN,keyI,cardRows,selectedRows,presented;
static u16 keyNow(void){assert(keyI<keyN);return keys[keyI++];}
static void stBack(const char*s,int t){(void)s;(void)t;cardRows=selectedRows=0;}
static void s2grad(int x,int y,int w,int h,int a,int b,int c,int d,int e,int f){
    (void)a;(void)b;(void)c;(void)d;(void)e;(void)f;
    assert(x>=0&&y>=0&&x+w<=SW&&y+h<=SH);
}
static void s2pill(int x,int y,int w,const char*s){(void)s;assert(x>=0&&y>=0&&x+w<=SW&&y+9<=SH);}
static void vsync(void){}
static void present(void){assert(cardRows==7&&selectedRows==1);presented++;}
'''


CASES = r'''
static void home(void){
    arOn=0;arPosN=arTankOn=0;spx=11;spy=12;bdx=21;bdy=22;lfx=11*256+128;lfy=12*256+128;
    memset(twOn,0,sizeof twOn);
    backup.before=0x13243546u;backup.after=0x65768798u;memset(backup.data,0xA7,sizeof backup.data);
    for(int y=0;y<MH;y++){
        for(int x=0;x<MW;x++){lifeMap[y][x]=(x+y)%11==0?'W':'.';floorMap[y][x]=(u8)((x*3+y*5)%NFL);wallMap[y][x]=(u8)(x*7+y*11);}
        lifeMap[y][MW]=0;
    }
    for(int i=0;i<7;i++){hhM[i].fx=(3+i)*256+128;hhM[i].fy=5*256+128;}
    petM[0].w.fx=8*256;petM[0].w.fy=8*256;petM[1].w.fx=32*256;petM[1].w.fy=32*256;
    curFl=0;
}
static void backupOk(void){
    assert(backup.before==0x13243546u&&backup.after==0x65768798u);
    for(int i=3*MW*MH;i<(int)sizeof backup.data;i++)assert(backup.data[i]==0xA7);
}
static void connectivity(int all){
    assert(hhWalk(spx,spy));
    for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++)assert(hhWalk(spx+dx,spy+dy));
    hhFindExits();assert(hhExN>=4&&hhExN<=16);
    int n=0,edges=0;
    for(int y=0;y<MH;y++)for(int x=0;x<MW;x++)if(hhWalk(x,y)){
        n++;if(!x||!y||x==MW-1||y==MH-1){assert(hhDist[y*MW+x]!=0xFFFF);edges++;}
        if(all&&hhDist[y*MW+x]==0xFFFF){fprintf(stderr,"disconnected %d at %d,%d\n",arOn,x,y);assert(0);}
    }
    assert(n>700&&edges>=12);
}
static void authoredLive(void){
    int ps=0,marked[MW*MH]={0};
    assert(arPosN<=AR_SC_MAX&&arPosN<=arCount[arOn-1]);
    for(int i=0;i<arPosN;i++){
        int x=arPos[i][0],y=arPos[i][1],at=y*MW+x;assert(!marked[at]);marked[at]=1;
        assert(arSym[arCell[arOn-1][at]].sc&&lifeMap[y][x]!='.');
        assert(!arNear(x,y,lfx,lfy,3)&&!arNear(x,y,spx*256,spy*256,5));
        for(int j=0;j<hhN;j++)assert(!arNear(x,y,hhM[j].fx,hhM[j].fy,3));
        for(int j=0;j<TW_N;j++)if(twOn[j]&&TW_V(j)>=hhN)assert(!arNear(x,y,hhM[TW_V(j)].fx,hhM[TW_V(j)].fy,3));
        for(int j=0;j<petN;j++)assert(!arNear(x,y,petM[j].w.fx,petM[j].w.fy,3));
        for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++)if(dx||dy)assert(lifeMap[y+dy][x+dx]=='.');
    }
    for(int y=0;y<MH;y++){
        assert(lifeMap[y][MW]==0);
        for(int x=0;x<MW;x++){
            const ArSym*s=&arSym[arCell[arOn-1][y*MW+x]];
            assert(floorMap[y][x]==s->fl&&s->fl<NFL);ps+=lifeMap[y][x]=='P';
            if(!marked[y*MW+x])assert(lifeMap[y][x]==s->t&&wallMap[y][x]==s->wl);
        }
    }
    assert(ps==1&&bdx==-1&&bdy==-1);backupOk();
}
static void visitor(void){
    if(hhN>=HH_MAX)return;
    int x=-1,y=-1;
    for(int yy=3;yy<=MH-4&&x<0;yy++)for(int xx=3;xx<=MW-4;xx++)if(arSpot(xx,yy,0)){x=xx;y=yy;break;}
    assert(x>=0);hhM[TW_V(0)].fx=x*256+128;hhM[TW_V(0)].fy=y*256+128;
    for(int on=1;on<=2;on++){twOn[0]=(u8)on;assert(!arSpot(x,y,0));}
    twOn[0]=0;assert(arSpot(x,y,0));twOn[0]=2;
}
static void maps(void){
    int checked=0;
    for(int a=1;a<=AR_N;a++)for(unsigned seed=0;seed<64;seed++){
        home();hhN=seed%8;petN=seed%3;rng=seed+17;unsigned before=rndCalls;
        char lt[MH][MW+1];u8 lf[MH][MW],lw[MH][MW];
        memcpy(lt,lifeMap,sizeof lt);memcpy(lf,floorMap,sizeof lf);memcpy(lw,wallMap,sizeof lw);
        arLoad(a);assert(rndCalls-before<=arCount[a-1]*180u);authoredLive();connectivity(a>6);
        visitor();
        for(int again=0;again<4;again++){before=rndCalls;arScatter(1);assert(rndCalls-before<=arCount[a-1]*180u);authoredLive();connectivity(a>6);checked++;}
        arLoad(a==AR_N?1:a+1);authoredLive();connectivity(arOn>6);
        arRestore();assert(!arOn&&!arPosN&&!arTankOn&&camSnap);
        assert(!memcmp(lt,lifeMap,sizeof lt)&&!memcmp(lf,floorMap,sizeof lf)&&!memcmp(lw,wallMap,sizeof lw));
        assert(spx==11&&spy==12&&bdx==21&&bdy==22);backupOk();
        arRestore();assert(!memcmp(lt,lifeMap,sizeof lt));
    }
    for(int a=1;a<=AR_N;a++)for(int b=0;b<256;b++){
        home();hhN=petN=0;rngConstant=b;unsigned before=rndCalls;arLoad(a);
        assert(rndCalls-before<=arCount[a-1]*180u);authoredLive();connectivity(a>6);
    }
    rngConstant=-1;home();char old[sizeof lifeMap];memcpy(old,lifeMap,sizeof old);
    arLoad(0);arLoad(-1);arLoad(AR_N+1);assert(!arOn&&!memcmp(old,lifeMap,sizeof old));
    printf("12 maps: 768 load/switch/restore routes, %d rescatter cases, 3072 constant-RNG routes passed\n",checked);
}
/* Independent prior per-cell drawing, kept as the pixel oracle. */
static void referenceThumb(int a,int x0,int y0,int sc){
    for(int y=0;y<MH;y++)for(int x=0;x<MW;x++){
        u16 c;
        if(a)c=arSym[arCell[a-1][y*MW+x]].col;
        else{char ch=arOn?(char)arSt[0][y*MW+x]:lifeMap[y][x];int fl=arOn?arSt[1][y*MW+x]:floorMap[y][x];if(fl>=NFL)fl=0;
            c=(ch=='.'||ch=='P')?flTex[fl].c[0]:isWallCh(ch)?RGB(12,12,14):RGB(20,16,10);}
        rect(x0+x*sc,y0+y*sc,sc,sc,c);
    }
}
static void thumbs(void){
    int frames=0,total=0;home();hhN=petN=0;
    for(int live=0;live<2;live++){
        if(live)arLoad(9);
        for(int a=0;a<=AR_N;a++)for(int sc=1;sc<=3;sc++){
            memset(pixels,0x77,sizeof pixels);rectCalls=0;referenceThumb(a,12,16,sc);assert(rectCalls==1600);
            memcpy(reference,pixels,sizeof pixels);memset(pixels,0x77,sizeof pixels);rectCalls=0;
            arThumb(a,12,16,sc);assert(!memcmp(reference,pixels,sizeof pixels));assert(rectCalls<=1600);
            if(a&&sc==1&&!live)total+=rectCalls;
            frames++;
        }
    }
    printf("%d pixel-exact preview cases; twelve map previews: 19200 old rectangles -> %d\n",frames,total);
    arRestore();
}
static int pick(int cur,int steps,int direction,int exitKey){
    keyN=keyI=0;keys[keyN++]=0;keys[keyN++]=0;
    for(int i=0;i<steps;i++){keys[keyN++]=(u16)direction;keys[keyN++]=0;}
    keys[keyN++]=(u16)exitKey;presented=0;int got=arPick(cur);assert(presented>0);return got;
}
static void picker(void){
    int n=0;home();
    assert(!strcmp(arName(0),"YOUR OWN LOT")&&!strcmp(arName(-1),"YOUR OWN LOT")&&!strcmp(arName(13),"YOUR OWN LOT"));
    for(int a=0;a<=AR_N;a++)for(int steps=0;steps<=AR_N;steps++){
        assert(pick(a,steps,K_DOWN,K_A)==(a+steps)%(AR_N+1));
        assert(pick(a,steps,K_UP,K_START)==(a-steps+AR_N+1)%(AR_N+1));
        assert(pick(a,steps,K_DOWN,K_B)==a);n+=3;
    }
    assert(pick(-1,1,K_DOWN,K_A)==1&&pick(99,1,K_UP,K_B)==0);n+=2;
    printf("%d actual map-picker controller routes passed with bounded seven-row layout\n",n);
}
int main(void){maps();thumbs();picker();return 0;}
'''


def main():
    floors = authored_checks()
    # Only palette entries are needed by the preview. The values come directly
    # from the game's floor table, rather than a hand-maintained substitute.
    palette = 'static const struct{u16 c[4];}flTex[NFL]={\n' + ',\n'.join(
        '{{RGB(%d,%d,%d),0,0,0}}' % tuple(c) for c in floors) + '\n};\n'
    common = ''.join(fn(M, n) for n in ('isWaterFl', 'isWinCh', 'isWallCh'))
    common += ''.join(fn(R, n) for n in ('isLaunch', 'isRamp'))
    common += ''.join(fn(M, n) for n in ('tileHc', 'tileH'))
    common += ''.join(fn(H, n) for n in ('hhWalk', 'hhWalkM', 'hhFindExits'))
    common += ''.join(fn(M, n) for n in ('fIdx', 'fCode', 'fNext', 'tw'))
    common += ''.join(fn(S, n) for n in ('simCat', 'simCatN'))
    text = r'''
static int text(int x,int y,const char*s,u16 c,int sc){
    assert(x>=0&&y>=0&&x+tw(s,sc)<=SW&&y+FH_s<=SH);
    if(x==12&&y>=24&&y<=108){assert((y-24)%14==0&&x+tw(s,sc)<=124);cardRows++;if(c==WHITE)selectedRows++;}
    return x+tw(s,sc);
}
'''
    arena = A[A.index('#include "arenas.h"'):A.index('static int arKindN')]
    arena += ''.join(fn(A, n) for n in ('arKindN', 'arNear', 'arSpot', 'arScatter'))
    if '--old-visitor-placement' in sys.argv:
        # Reproduce the delivered omission only in this private host fixture.
        # The old arSpot used all the same checks except the active visitors.
        line = next(line for line in fn(A, 'arSpot').splitlines(True) if 'twOn[k]' in line)
        arena = arena.replace(line, '')
    arena += 'static void arTank(void){arTankOn=arTx=arTy=0;}\n'
    arena += ''.join(fn(A, n) for n in ('arLoad', 'arRestore', 'arDot', 'arThumb', 'arPick'))
    with tempfile.TemporaryDirectory(prefix='bore-arenas-') as td:
        src = Path(td) / 'check.c'
        src.write_text(PREFIX + palette + common + text + arena + CASES)
        exe = Path(td) / 'check'
        flags = shlex.split(os.environ.get('BORE_HOST_SANITIZER_FLAGS', ''))
        subprocess.run([os.environ.get('CC', 'cc'), '-std=c11', '-O1', '-g', '-Wall', '-Wextra',
                        '-Werror', '-Wno-unused-function', '-Wno-unused-const-variable',
                        '-fsanitize=address,undefined', '-fno-omit-frame-pointer', *flags,
                        '-I', str(ROOT / 'source'), str(src), '-o', str(exe)], check=True)
        env = dict(os.environ)
        env['ASAN_OPTIONS'] = 'detect_leaks=0:halt_on_error=1'
        env['UBSAN_OPTIONS'] = 'halt_on_error=1'
        subprocess.run([str(exe)], env=env, check=True)


if __name__ == '__main__':
    main()
