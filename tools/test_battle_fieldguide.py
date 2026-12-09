#!/usr/bin/env python3
"""Run the actual EP2/EP3 guide reader, chapter hints and player damage hook.

The host replaces display/input boundaries but uses the shipped font widths,
guide content, navigation and fightHurt routine. This is not a GBA playthrough.
--main accepts an older main.c to reproduce the missed Front Line hit counter.
"""
from pathlib import Path
import argparse
import os
import re
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--main', type=Path, default=ROOT / 'source/main.c')
args = parser.parse_args()
main = args.main.read_text()
expand = (ROOT / 'source/expand.h').read_text()
slots = (ROOT / 'source/slots.h').read_text()
sims = (ROOT / 'source/sims.h').read_text()


def fn(source, name):
    m = re.search(r'^(?:XPF )?static [^;\n]+\b' + name + r'\([^;{}\n]*\)\s*\{', source, re.M)
    assert m, name
    depth = 0
    tokens = re.compile(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|//[^\n]*|/\*[\s\S]*?\*/|[{}]')
    for t in tokens.finditer(source, m.end() - 1):
        depth += (t[0] == '{') - (t[0] == '}')
        if depth == 0:
            return source[m.start():t.end()] + '\n'
    raise AssertionError(name)


def line(source, pattern):
    m = re.search('^' + pattern + '.*$', source, re.M)
    assert m, pattern
    return m[0] + '\n'


c = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32;
#define EWRAM_BSS
#define XPF
#define RGB(r,g,b) ((r)|((g)<<5)|((b)<<10))
#define WHITE RGB(31,31,31)
#define GOLD RGB(31,26,7)
#include "fontdata.h"
static signed char fAsc[128]; static u8 fAscOk;
'''
c += line(expand, r'enum \{ XP_SPACE') + line(main, r'enum \{ K_A=')
c += ''.join(fn(main, name) for name in ('fIdx', 'fCode', 'fNext', 'tw'))
c += ''.join(fn(slots, name) for name in ('slNum', 'slCat'))
c += ''.join(fn(sims, name) for name in ('simCat', 'simCatN'))
c += r'''
static const char xmZomb[5], xmWar[10];
static int installedMask, keys[512], keyN, keyAt, paints, banners, texts, notes, pageSeen[64], pageN;
static int xpHave(int p){return p==XP_BASE || (p>=0&&p<XP_N&&(installedMask&(1<<p)));}
static u16 keyNow(void){assert(keyAt<keyN);return (u16)keys[keyAt++];}
static void stBack(const char*s,int cnt){assert(!strcmp(s,"FIELD GUIDE"));assert(cnt>0);paints++;}
static void exBanner(int p,int x,int y,int w,int h,int cnt,const char*s,const char*tag){
    assert(xpHave(p));assert(x==3&&y==3&&w==234&&h==19&&cnt>0);assert(!strcmp(s,"FIELD GUIDE"));assert(!tag);
}
static void exBannerLive(int p,int x,int y,int w,int h,int cnt,const char*s,const char*tag){
    exBanner(p,x,y,w,h,cnt,s,tag);banners++;
}
static void rect(int x,int y,int w,int h,int color){(void)color;assert(x>=0&&y>=0&&w>=0&&h>=0&&x+w<=240&&y+h<=160);}
static void s2pill(int x,int y,int w,const char*s){assert(w>=tw(s,1)+8);rect(x,y,w,10,0);}
static void present(void){}
static int text(int x,int y,const char*s,int color,int scale){
    (void)color;assert(scale==1);int w=tw(s,scale);assert(x>=0&&y>=0&&x+w<=240&&y+9<=160);
    if(y==30&&x!=16){assert(pageN<64);int p=0;sscanf(s,"%d",&p);pageSeen[pageN++]=p;}
    if(y==123||y==133){assert(x==16&&w<=208);notes++;}
    texts++;return x+w;
}
#include "exfieldguide.h"
static void resetUi(void){keyAt=keyN=paints=banners=texts=notes=pageN=0;memset(keys,0,sizeof keys);}
static void push(int key){assert(keyN<512);keys[keyN++]=key;}
static void guideTests(void){
    int checks=0;
    for(int mask=0;mask<256;mask++)for(int p=-1;p<=XP_N;p++){
        installedMask=mask;int n=777;const ExFieldPage*g=exFieldPages(p,&n);
        int allowed=(p==XP_ZOMB||p==XP_WAR)&&xpHave(p);
        assert((g!=0)==allowed);assert(n==(allowed?10:0));
        if(!allowed){resetUi();exFieldGuide(p);exFieldNotes(p,0);assert(!keyAt&&!texts&&!paints);}
        checks++;
    }
    installedMask=255;
    for(int p=XP_ZOMB;p<=XP_WAR;p++){
        int n;const ExFieldPage*g=exFieldPages(p,&n);assert(n==10);
        for(int i=0;i<n;i++){
            assert(tw(g[i].title,1)<=160);
            for(int j=0;j<6;j++){assert(g[i].line[j][0]);assert(tw(g[i].line[j],1)<=208);}
        }
        resetUi();push(0);push(0); // initial read, then first paint
        for(int i=0;i<10;i++){push(K_R);push(K_R);push(K_R);push(0);} // held R moves once
        push(K_L);push(0);push(K_A);push(0);push(K_RIGHT);push(0);push(K_LEFT);push(0);push(K_B);
        exFieldGuide(p);assert(keyAt==keyN);assert(pageN==15&&paints==15&&banners==34);
        for(int i=0;i<=10;i++)assert(pageSeen[i]==i%10+1);
        assert(pageSeen[11]==10&&pageSeen[12]==1&&pageSeen[13]==2&&pageSeen[14]==1);
        resetUi();push(K_R);push(K_R);push(0);push(K_START);exFieldGuide(p);
        assert(pageN==1&&pageSeen[0]==1); // a held entry button never skips page one
        int chapters=p==XP_ZOMB?5:10;
        resetUi();for(int m=-1;m<=chapters;m++)exFieldNotes(p,m);assert(notes==chapters*2);
    }
    printf("Battle guide: %d pack gates, 20 pages, 15 chapter hints and held/navigation/exit routes passed\n",checks);
}
static int hzOn,hzWar,lhp,lsp,lgrind,lstun,lnoteT,fgMode,xo[1],mul,hitCount,outCount;
static const char*lnote;
enum {XO_HURT,V_lost_the_fight,V_losing_the_fight,SFX_HIT,M_HURT_BIG};
static int hzBiteMul(void){return mul;}
static void hzBiteTaken(void){hitCount++;}
static void hzFunOut(void){outCount++;}
static void sfxPlay(int s){assert(s==SFX_HIT);}
static void voxPlay(int s){assert(s==V_lost_the_fight||s==V_losing_the_fight);}
static void moodEvent(int m){assert(m==M_HURT_BIG);}
static void htKnocked(void){}
'''
c += fn(main, 'fightHurt')
c += r'''
static void damageTests(void){
    int checks=0;const int powers[]={40,70,110,200};
    for(int on=0;on<3;on++)for(int war=0;war<2;war++)for(int gentle=0;gentle<3;gentle++)
    for(int pow=0;pow<4;pow++)for(int hp=1;hp<=100;hp+=11)for(int d=0;d<=100;d+=5){
        hzOn=on;hzWar=war;xo[0]=gentle;mul=powers[pow];lhp=hp;lsp=6;lgrind=1;lstun=0;hitCount=outCount=0;
        int damage=gentle==1?d/2:d;if(on&&war){damage=damage*mul/70;if(damage<1)damage=1;}
        fightHurt(d);assert(hitCount==!!(on&&war&&damage>0));
        int expected=hp-damage;
        assert(outCount==!!(expected<=0&&on&&war));
        if(expected<=0)expected=on&&war?70:25;
        assert(lhp==expected&&!lsp&&!lgrind&&fgMode==300);checks++;
    }
    puts("Front Line player-hit counting: positive damage marks a wave; inherited HP/KO behavior unchanged");
    printf("%d actual fightHurt routes passed\n",checks);
}
int main(void){guideTests();damageTests();return 0;}
'''

# Preserve actual caller gates and separately placed pack data.
pack = fn(expand, 'exPackScreen')
journal = fn(expand, 'exJournal')
assert pack.index('if(!xpHave(p))') < pack.index('exFieldGuide(p)')
assert journal.index('if(!x)') < journal.index('exFieldGuide(p)')
assert 'exFieldNotes(p,exM)' in journal
import sys
sys.path.insert(0, str(ROOT / 'tools'))
from make_packs import pack_names
assert {'exBzGuide', 'exBzHints'} <= set(pack_names(1))
assert {'exWarGuide', 'exWarHints'} <= set(pack_names(2))
assert not {'exFieldGuide', 'exFieldPages', 'exFieldNotes'} & set(pack_names(1) + pack_names(2))

with tempfile.TemporaryDirectory(prefix='bore-fieldguide-') as d:
    src = Path(d) / 'test.c'; binary = Path(d) / 'test'
    src.write_text(c)
    command = [os.environ.get('CC', 'cc'), '-std=c11', '-O1', '-g', '-Wall', '-Wextra', '-Werror',
               '-Wno-unused-function', '-Wno-unused-const-variable', '-fsanitize=address,undefined',
               '-fno-omit-frame-pointer', *shlex.split(os.environ.get('BORE_HOST_SANITIZER_FLAGS', '')),
               '-I', str(ROOT / 'source'), str(src), '-o', str(binary)]
    subprocess.run(command, check=True)
    env = os.environ.copy(); env.setdefault('ASAN_OPTIONS', 'detect_leaks=0')
    subprocess.run([str(binary)], env=env, check=True)
