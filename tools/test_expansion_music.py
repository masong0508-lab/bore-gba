#!/usr/bin/env python3
"""Execute expansion reward/migration and closing-roll C with bounded fixtures.

Mission/SRAM/song catalogs and production routines are used directly. Hardware
audio, VBlank, input and draw primitives are instrumented boundaries; this suite
does not claim to verify audible mixer output or emulator playback quality.
"""
from pathlib import Path
import os
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
MAIN = (ROOT / 'source/main.c').read_text()
EXPAND = (ROOT / 'source/expand.h').read_text()
SIMS = (ROOT / 'source/sims.h').read_text()
JBOX = (ROOT / 'source/jukebox.h').read_text()


def fn(source, name):
    match = re.search(r'^(?:XPF )?static [^;\n]+\b' + name + r'\([^;{}\n]*\)\s*\{', source, re.M)
    assert match, name
    tokens = re.compile(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|//[^\n]*|/\*[\s\S]*?\*/|[{}]')
    depth = 0
    for token in tokens.finditer(source, match.end() - 1):
        if token[0] == '{':
            depth += 1
        elif token[0] == '}':
            depth -= 1
            if not depth:
                return source[match.start():token.end()] + '\n'
    raise AssertionError(name)


def line(source, pattern):
    match = re.search('^' + pattern + '.*$', source, re.M)
    assert match, pattern
    return match.group() + '\n'


TYPES = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t u8;typedef uint16_t u16;typedef uint32_t u32;typedef int8_t s8;
typedef long long money_t;
#define EWRAM_BSS
#define XPF
#define RGB(r,g,b) ((r)|((g)<<5)|((b)<<10))
#define GOLD RGB(31,26,7)
#define WHITE RGB(31,31,31)
#define DIMC RGB(15,17,20)
static u8 SRAM_BASE[8192];
static u8 rnd8(void){return 0;}
/* Song identities/names are shipped data; row timing is a deterministic mixer fixture. */
typedef struct {const u8*order;const u16*rows;int nord,loop,rowN,rfr;}XmSong;
typedef struct {const char*name;const u8*adp;const XmSong*xm;}Song;
static const u8 fixtureOrder[2]={0,1};
static const u16 fixtureRows[2]={113,147};
#define SONG_XM(id,n,file) static const XmSong xm_##id={fixtureOrder,fixtureRows,2,0,1703+(int)sizeof(n)*7,173};
#define SONG_ADP(id,n,file) static const u32 adp_##id[2]={182175,0};
#include "source/songs.h"
#undef SONG_XM
#undef SONG_ADP
#define SONG_XM(id,n,file) {n,0,&xm_##id},
#define SONG_ADP(id,n,file) {n,(const u8*)adp_##id,0},
static const Song songs[]={
#include "source/songs.h"
};
#undef SONG_XM
#undef SONG_ADP
#define NSONGS ((int)(sizeof songs/sizeof songs[0]))
static int raw_named(const char*n){for(int i=0;i<NSONGS;i++)if(!strcmp(songs[i].name,n))return i;assert(0);return -1;}
'''
BITS = '\n'.join(re.findall(r'^#define UL_.*$', SIMS, re.M)) + '\n'

REWARD_DEFS = line(EXPAND, r'enum \{ XP_SPACE')
REWARD_DEFS += line(EXPAND, r'enum \{ XS_NONE') + line(EXPAND, r'enum \{ XMODE_NONE')
for pattern in (r'#define EX_OFF ', r'#define EX_LEN ', r'#define EXD_OFF ', r'#define EXD_LEN ',
                r'#define BM_OFF ', r'typedef struct .*\} XT;', r'typedef struct .*\} XMs;',
                r'typedef struct .*\} XPk;', r'static const u8 xpBase\['):
    REWARD_DEFS += line(EXPAND, pattern)
for name, count in re.findall(r'XN\((xm\w+)\)==(\d+)', EXPAND):
    REWARD_DEFS += f'static const XMs {name}[{count}]={{0}};\n'
start = EXPAND.index('static const XPk xPk[')
REWARD_DEFS += '#define XN(a) ((u8)(sizeof(a)/sizeof(a[0])))\n'
# Changing const only permits poisoning absent-ROM pointers; all real metadata remains exact.
REWARD_DEFS += EXPAND[start:EXPAND.index('\n};', start) + 3].replace('static const XPk', 'static XPk') + '\n'
REWARD_DEFS += r'''
#include "source/kingdone.h"
#include "source/jukebox.h"
typedef struct{const char*song;u8 bit;}UnlockRow;
#define UNLOCK(s,b) {s,(u8)(b)},
static const UnlockRow unlockRows[]={
#include "source/unlocks.h"
{0,0}};
#undef UNLOCK
static unsigned installed=127;
static int xpHave(int p){if(p==XP_BASE)return 1;int slot=p==XP_KING?6:p;return slot>=0&&slot<7&&((installed>>slot)&1);}
static u8 exP,exM,exTk,exCnt,exDay,exShown,exLastP,exLastM,exModal;
static int arOn,arPend,sgDirty,setupCalls,paid,dna,cheers;
static void simMoneyAdd(money_t n){paid+=(int)n;}
static void dnaAdd(int n){dna+=n;}
static void persSave(void){}
static void simsSave(void){}
static void exHClearAll(void){}
static void exScSetup(const XMs*x){assert(x);}
static u8 exDay8(void){return 42;}
static void exDayStart(void){exDay=42;}
enum {V_yahoo};
static void voxPlay(int n){assert(n==V_yahoo);cheers++;}
static void jbSetup(void);
'''
REWARD_BODY = ''.join(fn(EXPAND, name) for name in (
    'exDoneBit', 'exDoneSet', 'bmDoneBits', 'bmDoneSet', 'exDone', 'exPackDone', 'exSongBit',
    'exSongEarned', 'exSum', 'exSave', 'exClear', 'exMs', 'exSoon', 'exNext'))
REWARD_BODY += fn(MAIN, 'jbEarnedOld')
REWARD_BODY += 'static void jbSetup(void){setupCalls++;jbUlLoad();jbEarnedOld();}\n'
REWARD_BODY += fn(MAIN, 'jbUnlock') + fn(MAIN, 'isLockedSong') + fn(MAIN, 'isDbgSong')
REWARD_BODY += fn(EXPAND, 'exComplete')
REWARD_CASES = r'''
static const int rewardPacks[4]={XP_ZOMB,XP_GOTCHI,XP_KING,XP_EPI};
static const int rewardBits[4]={UL_BOREZIES,UL_GOTCHI,UL_KING,UL_EPILOGUE};
static void reset(void){
    memset(SRAM_BASE,0xa5,sizeof SRAM_BASE);jbUl=0;jbUlSave();installed=127;
    exClear();setupCalls=paid=dna=cheers=sgDirty=arOn=arPend=exModal=0;
}
static void mark(int p,int m){if(p==XP_KING)kdSet(m);else if(p==XP_BASE)bmDoneSet(m);else exDoneSet(xpBase[p]+m);}
static void all_except(int skipPack,int skipMission){
    for(int b=0;b<4;b++){int p=rewardPacks[b];for(int m=0;m<xPk[p].n;m++)if(p!=skipPack||m!=skipMission)mark(p,m);}
}
static void only_ul_changed(const u8*before){
    for(int i=0;i<8192;i++)if(i<JB_OFF+16||i>=JB_OFF+20)assert(SRAM_BASE[i]==before[i]);
}
static void missing_missions(void){
    int cases=0;
    assert(UL_CLOUDS==1&&UL_CLOSER==2&&UL_TREE==4&&UL_HERETODAY==8);
    assert(UL_BOREZIES==16&&UL_GOTCHI==32&&UL_KING==64&&UL_EPILOGUE==128);
    assert(EX_OFF==7472&&EX_LEN==9&&EXD_OFF==7482&&EXD_LEN==11&&KD_OFF==7607&&KD_LEN==3&&JB_OFF==5056);
    for(int b=0;b<4;b++)for(int m=0;m<xPk[rewardPacks[b]].n;m++){
        reset();int p=rewardPacks[b];all_except(p,m);
        assert(exSongEarned()==(240^rewardBits[b]));
        u8 before[8192];memcpy(before,SRAM_BASE,sizeof before);jbEarnedOld();
        assert(jbUl==(240^rewardBits[b]));only_ul_changed(before);
        mark(p,m);jbEarnedOld();assert(jbUl==240);cases++;
    }
    for(int p=0;p<XP_N;p++)if(p!=XP_ZOMB&&p!=XP_GOTCHI&&p!=XP_KING&&p!=XP_EPI)assert(!exSongBit(p));
    printf("%d individual missing-mission cases require all four packs' exact completion counts\n",cases);
}
static void installed_subsets(void){
    const XMs*saved[XP_N];for(int p=0;p<XP_N;p++)saved[p]=xPk[p].ms;
    reset();all_except(-1,-1);
    for(int mask=0;mask<128;mask++){
        installed=mask;for(int p=0;p<XP_N;p++)xPk[p].ms=xpHave(p)?saved[p]:0;
        jbUl=7;jbUlSave();u8 before[8192];memcpy(before,SRAM_BASE,sizeof before);
        assert(exSongEarned()==240);jbEarnedOld();assert(jbUl==247);only_ul_changed(before);
        jbUl=0;jbUlLoad();assert(jbUl==247);
    }
    for(int p=0;p<XP_N;p++)xPk[p].ms=saved[p];installed=127;
    puts("128 installation subsets retain completed rewards without reading absent mission tables or writing new SRAM");
}
static void corrupt_and_old(void){
    u8 clean[8192];reset();all_except(-1,-1);memcpy(clean,SRAM_BASE,sizeof clean);
    int checks=0;
    for(int at=EXD_OFF;at<EXD_OFF+EXD_LEN;at++)for(int bit=0;bit<8;bit++){
        memcpy(SRAM_BASE,clean,sizeof clean);SRAM_BASE[at]^=(u8)(1u<<bit);jbUl=0;
        jbEarnedOld();assert(jbUl==UL_KING);checks++;
    }
    for(int at=KD_OFF;at<KD_OFF+KD_LEN;at++)for(int bit=0;bit<8;bit++){
        memcpy(SRAM_BASE,clean,sizeof clean);SRAM_BASE[at]^=(u8)(1u<<bit);jbUl=0;
        jbEarnedOld();assert(jbUl==(240^UL_KING));checks++;
    }
    for(int at=JB_OFF+16;at<JB_OFF+20;at++)for(int bit=0;bit<8;bit++){
        reset();jbUl=255;jbUlSave();SRAM_BASE[at]^=(u8)(1u<<bit);jbUlLoad();assert(!jbUl);checks++;
    }
    reset();all_except(-1,-1);jbUl=7;jbUlSave();
    u8*m=SRAM_BASE+JB_OFF+40;memset(m,0,11);m[0]='M';m[1]='S';m[2+(54>>3)]=1u<<(54&7);
    m[10]=0x5a;for(int i=0;i<8;i++)m[10]^=m[2+i];
    u8 before[8192];memcpy(before,SRAM_BASE,sizeof before);jbEarnedOld();assert(jbUl==255);only_ul_changed(before);
    memcpy(before,SRAM_BASE,sizeof before);jbEarnedOld();assert(!memcmp(before,SRAM_BASE,sizeof before));
    jbUl=0;jbUlSave();m[10]^=1;jbEarnedOld();assert(jbUl==240); /* bad TV does not block valid pack migration */
    reset();jbUl=255;jbUlSave();jbEarnedOld();assert(jbUl==255); /* permanent earned rewards never get cleared */
    printf("%d damaged signature/checksum cases plus legacy TV/pack migration, monotonic rewards and adjacent bytes passed\n",checks);
}
static void assignments(void){
    static const struct{const char*name;int any;}want[]={
        {"WORTHLESS CLOUDS",UL_CLOUDS},{"CLOSER TO THE END",UL_CLOSER},{"TREE-AGE IN ACTION",UL_TREE},
        {"HERE TODAY GONE TOMORROW",UL_HERETODAY},{"HERE TODAY (FULL VERSION)",UL_HERETODAY},
        {"HERE TODAY (MISSY'S SONG)",UL_HERETODAY|UL_EPILOGUE},
        {"STAGED THE FULL PERFORMANCE",UL_BOREZIES},{"OHIO HOE",UL_GOTCHI},{"HOT DAMN",UL_KING},
        {"CORPORATIONS (YOU'RE WINNER)",UL_EPILOGUE},{"DUCK & COVER",UL_EPILOGUE}};
    for(int mask=0;mask<256;mask++){
        jbUl=mask;
        for(unsigned i=0;i<sizeof want/sizeof *want;i++)assert(isLockedSong(raw_named(want[i].name))==!(mask&want[i].any));
        for(int i=0;i<NSONGS;i++)if(strstr(songs[i].name," (ORIGINAL)"))assert(isDbgSong(i));
    }
    puts("all 256 reward-byte states preserve exact song assignments, TV-or-EP8 Missy access and secret originals");
}
static void completion(void){
    for(int b=0;b<4;b++){
        int p=rewardPacks[b],last=xPk[p].n-1;reset();
        exP=p+1;exM=last;exComplete(); /* debug jump: earlier missions absent */
        assert(!(jbUl&rewardBits[b])&&exModal==3&&!setupCalls&&dna==15&&cheers==1);
        reset();for(int m=0;m<last;m++)mark(p,m);exP=p+1;exM=last;
        u8 before[8192];memcpy(before,SRAM_BASE,sizeof before);exComplete();
        assert(jbUl==rewardBits[b]&&exModal==3&&setupCalls==1&&exLastP==p&&exLastM==last&&!exP);
        assert(dna==15&&cheers==1&&sgDirty);
        for(int i=0;i<8192;i++){
            int allowed=(i>=JB_OFF+16&&i<JB_OFF+20)||(i>=EX_OFF&&i<EX_OFF+EX_LEN)||
                (p==XP_KING?(i>=KD_OFF&&i<KD_OFF+KD_LEN):(i>=EXD_OFF&&i<EXD_OFF+EXD_LEN));
            if(!allowed)assert(SRAM_BASE[i]==before[i]);
        }
        reset();exP=p+1;exM=0;exComplete();assert(!jbUl&&exModal==2&&exM==1&&exP==p+1);
        reset();installed=0;exP=p+1;exM=last;memcpy(before,SRAM_BASE,sizeof before);exComplete();
        assert(!dna&&!cheers&&!exModal&&!memcmp(before,SRAM_BASE,sizeof before));
    }
    puts("production exComplete final, debug-skipped, continuing and absent-pack paths award only complete packs");
}
int main(void){missing_missions();installed_subsets();corrupt_and_old();assignments();completion();return 0;}
'''

CREDIT_DEFS = r'''
#define SW 240
#define SH 160
#define MUS_N 304
#define K_B 2
#define K_START 8
#define XF_SONG 90
#include "source/fontdata.h"
static signed char fAsc[128];static u8 fAscOk;
static int sSnd=1,gMusic,menuOn,creOn,gmCur,jbN=4,mGain,mGainT,menuRestores,creatorRestores;
static u8 radioSt,jbMap[64];
static u32 vblN,aPos;static int mPlay,mKind,mDone,aSlow,mLaps,mOrd,mRow;
static const XmSong*mSong;
static int begins,stops,presents,idles,frameCount,keyExitAt=-1,keyReads,creditDraws[2];
static u16 exitKey;
static u32 mixed,played,startFrame,totalAtStart,beginFrames[8];
static const Song*activeSong,*begun[8];
static int clipX0,clipY0,clipX1=240,clipY1=160,clipped,drawPhase;
static u32 jbTotalSamp(const Song*sg);
static void mixer_position(void){
    if(!mPlay||!activeSong)return;
    u32 total=jbTotalSamp(activeSong);mLaps=mixed>=total;mOrd=mRow=0;
    if(mLaps)return;
    u32 rows=0;
    for(int o=0;o<mSong->nord;o++)for(int r=0;r<mSong->rows[mSong->order[o]];r++){
        u32 n=rows+1,bound=n*(u32)mSong->rowN+((n*(u32)mSong->rfr)>>8);
        if(mixed<bound){mOrd=o;mRow=r;return;}rows=n;
    }
}
static void musBegin(int kind,const u8*adp,const XmSong*xm){
    assert(kind==!!adp&&begins<8);
    if(begins&&keyExitAt<0)assert(played>=totalAtStart); /* no cut before the prior full song */
    const Song*found=0;for(int i=0;i<NSONGS;i++)if(songs[i].xm==xm&&songs[i].adp==adp){found=&songs[i];break;}
    assert(found);begun[begins]=found;beginFrames[begins]=vblN;begins++;
    activeSong=found;mSong=xm;mKind=kind;mPlay=1;mDone=mLaps=mOrd=mRow=aSlow=0;
    mixed=2*MUS_N;played=0;startFrame=vblN;totalAtStart=jbTotalSamp(found);mixer_position();
}
static void musFadeTo(int kind,const u8*adp,const XmSong*xm,int frames){assert(frames==XF_SONG);musBegin(kind,adp,xm);}
static void musStop(void){mPlay=0;stops++;}
static void menuMusStart(void){menuRestores++;menuOn=sSnd?1:0;creOn=0;}
static void creatorMusStart(void){creatorRestores++;creOn=sSnd?1:0;menuOn=0;}
static u16 keyNow(void){keyReads++;return keyExitAt>=0&&frameCount>=keyExitAt?exitKey:0;}
static void frame(void){
    assert(++frameCount<20000);vblN++;
    assert(!gMusic&&!menuOn&&!creOn); /* background owners cannot steal the ending deck */
    if(mPlay){played+=MUS_N;mixed+=MUS_N;mixer_position();}
}
static void present(void){presents++;frame();}
static void vsync(void){idles++;frame();}
static void rect(int x,int y,int w,int h,u16 c){(void)c;assert(x>=0&&y>=0&&x+w<=240&&y+h<=160);}
static void clipSet(int x,int y,int xr,int yr){assert(x>=0&&y>=0&&xr<=240&&yr<=160&&x<xr&&y<yr);clipX0=x;clipY0=y;clipX1=xr;clipY1=yr;clipped=1;}
static void clipAll(void){clipX0=clipY0=0;clipX1=240;clipY1=160;clipped=0;}
static int tw(const char*s,int sc);
static int text(int x,int y,const char*s,u16 c,int sc){
    (void)c;assert(s);int width=tw(s,sc);
    if(!strcmp(s,"BOREPILOGUE")){drawPhase=0;creditDraws[0]++;}
    if(!strcmp(s,"A NEW MORNING")){drawPhase=1;creditDraws[1]++;}
    if(clipped){assert(clipX0==10&&clipY0==48&&clipX1==230&&clipY1==143);assert(y>=40&&y<143&&x>=clipX0&&x+width<=clipX1);}
    else assert(x>=0&&y>=0&&y<160&&x+width<=240);
    return x+width;
}
static void jbCol(int x,int y,int w,const char*s,u16 c,int pulse){(void)c;assert(s&&x==12&&y==21&&w==216&&pulse==-1);}
'''
CREDIT_BODY = ''.join(fn(MAIN, name) for name in ('fIdx', 'fCode', 'fNext', 'tw', 'jbRowsTo', 'jbRowSamp', 'jbTotalSamp', 'jbElapsedSamp', 'gmStop', 'gmPlay'))
# The actual gameplay restart honors the existing crossfade preference.
CREDIT_DEFS += '#define XO_GAMEXF 0\nstatic int xo[1];\n'
artist_start = MAIN.index('typedef struct { const char*song; const char*artist; } ArtistRow;')
CREDIT_BODY += MAIN[artist_start:MAIN.index('// genres ', artist_start)]
CREDIT_BODY += '#include "source/expcredits.h"\n'
CREDIT_CASES = r'''
static void reset_credit(int sound,int owner,int exitAt,u16 key){
    memset(SRAM_BASE,0x5a,sizeof SRAM_BASE);sSnd=sound;gMusic=owner==1;menuOn=owner==2;creOn=owner==3;
    gmCur=2;jbN=4;radioSt=owner==1?5:0;for(int i=0;i<4;i++)jbMap[i]=raw_named("AMIGA MUSIC");
    mGain=80;mGainT=90;begins=stops=presents=idles=frameCount=keyReads=menuRestores=creatorRestores=0;
    memset(creditDraws,0,sizeof creditDraws);mPlay=0;activeSong=0;vblN=0xfffff000u;
    keyExitAt=exitAt;exitKey=key;clipAll();xo[XO_GAMEXF]=0;
}
static void full_rolls(void){
    for(int sound=0;sound<2;sound++){
        reset_credit(sound,0,-1,0);u8 before[8192];memcpy(before,SRAM_BASE,sizeof before);
        u32 total=jbTotalSamp(exCreditSong(0)),dawn=jbTotalSamp(exCreditSong(1));assert(total!=dawn);
        exCredits();assert(!memcmp(before,SRAM_BASE,sizeof before));assert(!clipped&&!mPlay);
        assert(creditDraws[0]>0&&creditDraws[1]>0&&idles>0);
        assert(creditDraws[0]<=105+(int)(sizeof exCreditCast/sizeof *exCreditCast)*14);
        assert(creditDraws[1]<=105+(int)(sizeof exCreditDawn/sizeof *exCreditDawn)*14);
        if(sound){
            assert(begins==2&&begun[0]->xm==&xm_winner_koala&&begun[1]->xm==&xm_worthless_clouds);
            assert(beginFrames[1]-beginFrames[0]>=(total+MUS_N-1)/MUS_N);
            assert(played>=dawn);assert(mGain==256&&mGainT==256);
        }else{assert(!begins);assert((u32)frameCount==(total+MUS_N-1)/MUS_N+(dawn+MUS_N-1)/MUS_N+4);}
    }
    puts("production two-song credits use whole-song sample duration, drain two primed buffers, run muted through VBlank wrap, and never write SRAM");
}
static void exits_and_owners(void){
    for(int owner=0;owner<4;owner++)for(int key=0;key<2;key++)for(int sound=0;sound<2;sound++){
        reset_credit(sound,owner,3,key?K_START:K_B);exCredits();assert(frameCount==3&&!clipped);
        assert(creditDraws[0]>0&&!creditDraws[1]);
        if(sound){
            assert(begins==(owner==1?2:1));
            if(owner==1){assert(gMusic&&radioSt==5&&gmCur==2&&begun[1]->xm==&xm_amiga_music);}
            else assert(!gMusic&&!radioSt);
            assert(menuOn==(owner==2)&&creOn==(owner==3));
        }else assert(!begins&&!gMusic&&!menuOn&&!creOn);
        assert(menuRestores==(owner==2)&&creatorRestores==(owner==3));
    }
    reset_credit(1,1,3,K_B);xo[XO_GAMEXF]=1;exCredits();assert(gMusic&&radioSt==5&&begins==2);
    reset_credit(1,1,3,K_START);gmCur=-1;exCredits();assert(!gMusic&&!radioSt&&begins==1);
    puts("B/START exits restore game/radio/menu/creator owners, honor crossfade and keep muted/invalid owners stopped");
}
static void scroll_bounds(void){
    const int rows[2]={(int)(sizeof exCreditCast/sizeof *exCreditCast),(int)(sizeof exCreditDawn/sizeof *exCreditDawn)};
    const u32 totals[]={0,1,304,182175,0xffffffffu};int checked=0;
    for(int p=0;p<2;p++)for(unsigned t=0;t<sizeof totals/sizeof *totals;t++){
        int prior=-1,span=104+rows[p]*14;
        for(int q=0;q<=1000;q++){
            u32 elapsed=(u32)(((uint64_t)totals[t]*(u32)q)/1000u);
            int off=exCreditOffset(elapsed,totals[t],rows[p]);assert(off>=prior&&off>=0&&off<=span);prior=off;
            exCreditDraw(exCreditSong(p),p,off,rows[p]);assert(!clipped);checked++;
        }
        assert(prior==span);assert(exCreditOffset(0xffffffffu,totals[t],rows[p])==span);
    }
    printf("%d proportional-font drawing/scroll cases remain bounded and monotonic through full u32 timing range\n",checked);
}
int main(void){full_rolls();exits_and_owners();scroll_bounds();return 0;}
'''


def run(directory, name, source):
    path = Path(directory) / (name + '.c')
    executable = Path(directory) / name
    path.write_text(source)
    subprocess.run([os.environ.get('CC', 'cc'), '-std=c11', '-O2',
                    '-Werror=implicit-function-declaration', '-fsanitize=undefined',
                    '-fno-sanitize-recover=undefined', '-I', str(ROOT), '-I', str(ROOT / 'source'),
                    str(path), '-o', str(executable)], check=True)
    subprocess.run([str(executable)], check=True)


with tempfile.TemporaryDirectory() as directory:
    run(directory, 'rewards', TYPES + BITS + REWARD_DEFS + REWARD_BODY + REWARD_CASES)
    run(directory, 'credits', TYPES + CREDIT_DEFS + CREDIT_BODY + CREDIT_CASES)
