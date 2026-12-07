#!/usr/bin/env python3
"""Run the actual music selection, unlock rebuild and chapter-card C on a host.

The shipped song/unlock catalogs and SRAM routines are included unchanged.
Audio output, drawing and controller input are fixture boundaries; this checks
song identity and the rendered reward notice, not audible playback timing.
"""
from pathlib import Path
import os
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
MAIN = (ROOT / "source/main.c").read_text(encoding="utf-8")
STORY = (ROOT / "source/story.h").read_text(encoding="utf-8")
SIMS = (ROOT / "source/sims.h").read_text(encoding="utf-8")


def pick(pattern, source):
    match = re.search(pattern, source, re.M)
    assert match, pattern
    return match[0]


def function(name, source):
    match = re.search(r"^static [^;\n]+\b" + re.escape(name) + r"\([^;{}\n]*\)\s*\{", source, re.M)
    assert match, name
    tokens = re.compile(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|//[^\n]*|/\*[\s\S]*?\*/|[{}]')
    depth = 0
    for token in tokens.finditer(source, match.end() - 1):
        if token[0] == "{":
            depth += 1
        elif token[0] == "}":
            depth -= 1
            if not depth:
                return source[match.start():token.end()]
    raise AssertionError(name)


PREFIX = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32;
#define EWRAM_BSS
#define R_TM2D 0u
#define XF_SONG 1
static u8 SRAM_BASE[8192], dbgOn, random_byte;
static u32 lrng, uiTicks;
static int sSnd=1, menuOn, creOn, jbPlaying, audio_calls, fade_calls;
static u8 rnd8(void){ return random_byte; }
typedef struct { int marker; } XmSong;
typedef struct { const char *name; const u8 *adp; const XmSong *xm; } Song;
#define SONG_XM(id,name,file) static const XmSong xm_##id={0};
#define SONG_ADP(id,name,file) static const u8 adp_##id[1]={0};
#include "source/songs.h"
#undef SONG_XM
#undef SONG_ADP
#define SONG_XM(id,name,file) {name,0,&xm_##id},
#define SONG_ADP(id,name,file) {name,adp_##id,0},
static const Song songs[]={
#include "source/songs.h"
};
#undef SONG_XM
#undef SONG_ADP
#define NSONGS ((int)(sizeof songs/sizeof songs[0]))
static const XmSong *played_xm;
static const u8 *played_adp;
static void musBegin(int kind,const u8 *adp,const XmSong *xm){
    assert(kind==!!adp); played_xm=xm; played_adp=adp; audio_calls++;
}
static void musFadeTo(int kind,const u8 *adp,const XmSong *xm,int fade){
    assert(fade==XF_SONG); fade_calls++; musBegin(kind,adp,xm);
}
#include "source/jukebox.h"
/* Expansion ledger reconciliation has its own production-C suite. */
static int exSongEarned(void){ return 0; }
'''

MUSIC_CASES = r'''
static int raw_named(const char *name){
    for(int i=0;i<NSONGS;i++) if(!strcmp(songs[i].name,name)) return i;
    assert(!"Missing catalog song"); return -1;
}
static void reset_music(int bits){
    memset(SRAM_BASE,0xa5,sizeof SRAM_BASE); dbgOn=0; jbN=jbAll=0;
    jbLast=gmCur=jbCur=-1; jbHN=jbPlaying=audio_calls=fade_calls=0;
    sSnd=1; random_byte=0; jbUl=(u8)bits; jbUlSave();
    jbMode=2; jbModeSave(); jbDr=0x2d3; jbDrSave();
    u8 before[sizeof SRAM_BASE]; memcpy(before,SRAM_BASE,sizeof before);
    jbSetup(); assert(!memcmp(before,SRAM_BASE,sizeof before));
    assert(jbLast==-1&&gmCur==-1&&jbCur==-1&&jbHN==0);
    for(int i=0;i<NSONGS;i++) jbOn[i]=(u8)(i%3!=1);
    jbSave();
}
static void check_catalog(void){
    int n=0;
    for(int i=0;i<NSONGS;i++){
        int visible=songs[i].xm!=&xm_the_dipper_man&&(dbgOn||(!isDbgSong(i)&&!isLockedSong(i)));
        assert((jbVisible(i)>=0)==visible);
        if(visible){ assert(jbMap[n]==i); n++; }
    }
    assert(jbN==n&&jbAll==NSONGS);
}
static void unlock_rebuilds(void){
    int checks=0;
    const int bits[]={UL_CLOUDS,UL_CLOSER,UL_TREE,UL_HERETODAY,UL_BOREZIES,UL_GOTCHI,UL_KING,UL_EPILOGUE};
    for(int mask=0;mask<256;mask++) for(int b=0;b<8;b++) if(!(mask&bits[b])){
        reset_music(mask); int old_n=jbN;
        for(int at=0;at<old_n;at++){
            reset_music(mask);
            gmCur=at; jbCur=(at+1)%jbN; jbLast=(at+2)%jbN; jbPlaying=1;
            int raw_game=jbRaw(gmCur), raw_cur=jbRaw(jbCur), raw_last=jbRaw(jbLast), raw_hist[8];
            jbHN=8;
            for(int h=0;h<8;h++){ jbHist[h]=(u8)((at+3*h)%jbN); raw_hist[h]=jbRaw(jbHist[h]); }
            u8 before[sizeof SRAM_BASE], flags[JB_MAX];
            memcpy(before,SRAM_BASE,sizeof before); memcpy(flags,jbOn,sizeof flags);
            assert(jbUnlock(bits[b])==1&&jbUl==(mask|bits[b]));
            assert(jbN>old_n&&jbRaw(gmCur)==raw_game&&jbRaw(jbCur)==raw_cur&&jbRaw(jbLast)==raw_last);
            assert(jbHN==8&&jbPlaying==1&&audio_calls==0);
            for(int h=0;h<8;h++) assert(jbRaw(jbHist[h])==raw_hist[h]);
            assert(!memcmp(flags,jbOn,sizeof flags)&&jbMode==2&&jbDr==0x2d3);
            for(unsigned i=0;i<sizeof SRAM_BASE;i++)
                if(i<JB_OFF+16||i>=JB_OFF+20) assert(SRAM_BASE[i]==before[i]);
            check_catalog();
            memcpy(before,SRAM_BASE,sizeof before);
            assert(jbUnlock(bits[b])==0&&!memcmp(before,SRAM_BASE,sizeof before));
            checks++;
        }
    }
    printf("%d catalog-unlock cases preserve gameplay/current/shuffle/history identities, flags and neighboring save bytes\n",checks);
}
static void rebuilt_visibility(void){
    reset_music(0);
    int keep=raw_named("EARTH AND THE SPACE CITIZENS"), second=raw_named("AMIGA MUSIC");
    int secret=raw_named("EMERGENCY (ORIGINAL)"), locked=raw_named("TREE-AGE IN ACTION");
    gmCur=jbCur=jbLast=jbVisible(keep); jbHN=1; jbHist[0]=(u8)gmCur;
    dbgOn=1; jbSetup(); check_catalog();
    assert(jbRaw(gmCur)==keep&&jbRaw(jbCur)==keep&&jbRaw(jbLast)==keep&&jbRaw(jbHist[0])==keep);
    gmCur=jbVisible(secret); jbCur=jbVisible(locked); jbLast=jbVisible(keep);
    const int history[]={keep,secret,locked,second,secret,keep,locked,second};
    jbHN=8; for(int h=0;h<8;h++) jbHist[h]=(u8)jbVisible(history[h]);
    dbgOn=0; jbSetup(); check_catalog();
    assert(gmCur==-1&&jbCur==-1&&jbRaw(jbLast)==keep&&jbHN==4);
    const int kept[]={keep,second,keep,second};
    for(int h=0;h<4;h++) assert(jbRaw(jbHist[h])==kept[h]);
    assert(jbVisible(raw_named("THE DIPPER MAN"))==-1);
    puts("debug reveal/relock preserves retained identities and removes only hidden history entries");
}
static void legacy_story_unlock(void){
    reset_music(0); gmCur=jbCur=jbLast=jbN-1;
    int raw=jbRaw(gmCur), old_n=jbN;
    u8 *m=SRAM_BASE+JB_OFF+40; memset(m,0,11); m[0]='M'; m[1]='S'; m[2+(54>>3)]=(u8)(1<<(54&7));
    u8 sum=0x5a; for(int i=0;i<8;i++) sum^=m[2+i]; m[10]=sum;
    jbSetup(); assert(jbUl==UL_HERETODAY&&jbN==old_n+3);
    assert(jbRaw(gmCur)==raw&&jbRaw(jbCur)==raw&&jbRaw(jbLast)==raw); check_catalog();
    jbUl=0; jbUlSave(); m[10]^=1; jbSetup(); assert(jbUl==0&&jbN==old_n);
    puts("legacy TV finale ledger unlock and checksum rejection retain the existing save format");
}
static void shuffle_and_modes(void){
    reset_music(15); memset(jbOn,1,sizeof jbOn); jbMode=0; int checks=0;
    for(int cur=0;cur<jbN;cur++) for(int r=0;r<256;r++){
        random_byte=(u8)r; jbLast=(cur+1)%jbN; jbHN=0; jbPlaying=0;
        jbGo(cur); assert(jbCur==cur&&jbLast==cur&&jbPlaying);
        assert(played_xm==songs[jbMap[cur]].xm&&played_adp==songs[jbMap[cur]].adp);
        int next=jbNextSong(cur,0); assert(next>=0&&next<jbN&&next!=cur); checks++;
    }
    jbHN=0; jbPlaying=0; jbGo(0); jbGo(1);
    assert(jbHN==1&&jbHist[0]==0);
    jbStart(jbHist[--jbHN],0); assert(jbCur==0&&jbLast==0&&jbNextSong(0,0)!=0);
    jbStart(1,1); assert(fade_calls==1&&jbLast==1);
    int prior_calls=audio_calls; sSnd=0; jbStart(0,0);
    assert(!jbPlaying&&jbLast==1&&audio_calls==prior_calls); sSnd=1;
    memset(jbOn,0,sizeof jbOn); jbOn[jbMap[2]]=1;
    jbStart(2,0); assert(jbNextSong(2,0)==2); /* only checked song may repeat */
    jbStart(0,0); assert(jbNextSong(0,0)==2); /* manually played unchecked song */
    memset(jbOn,0,sizeof jbOn); jbStart(0,0); assert(jbNextSong(0,0)!=0); /* none checked: all count */
    jbOn[jbMap[1]]=jbOn[jbMap[3]]=1; jbMode=1;
    assert(jbNextSong(1,0)==3&&jbNextSong(3,0)==1);
    jbMode=2; assert(jbNextSong(1,0)==1&&jbNextSong(1,1)==3);
    jbN=0; jbMode=0; jbStart(-1,0); assert(!jbPlaying&&pickSong()==-1&&jbNextSong(-1,0)==-1);
    printf("%d manual-play shuffle cases, L-history, sole/unchecked songs, silence and all three play modes passed\n",checks);
}
'''

STORY_BOUNDARIES = r'''
typedef struct { const char *br[2]; } StB;
static int stModal, stId, stCh, stKidDay, stGuest, stPending, sgDirty, stGotN;
static u8 csStoryMemory;
static const char *stGotP[2], *stNm[STY_N], *stTag[STY_N];
static StCh stRows[STY_N][8];
static const StCh *stChs[STY_N];
static int key_calls, frames, notice_count, film_count, films[4];
static char notice[80];
#define K_A 1
#define K_B 2
#define K_START 4
#define GOLD 1
#define WHITE 2
#define RGB(r,g,b) 0
#define stPlugLose() ((void)0)
#define stmPut(n) ((void)0)
#define stbSet() ((void)0)
#define stqStartDay() ((void)0)
#define stSave() ((void)0)
#define stPlaces() ((void)0)
#define stBack(...) ((void)0)
#define s2rr(...) ((void)0)
#define s2grad(...) ((void)0)
#define stIcon(...) ((void)0)
#define rect(...) ((void)0)
#define stSparkle(...) ((void)0)
#define stTkList(...) ((void)0)
#define stqList(...) ((void)0)
#define s2pill(...) ((void)0)
static int stmGet(void){ return 0; }
static void csPlay(int scene){ assert(film_count<4); films[film_count++]=scene; }
static u16 keyNow(void){ return key_calls++>=2?K_A:0; }
static void present(void){ frames++; }
static const StB *stBkNow(void){ return 0; }
static int stTkPlace(int *ct){ (void)ct; return 0; }
static int stRew(int chapter){ assert(chapter>=0); return 100; }
static int tw(const char *s,int scale){ return (int)strlen(s)*6*scale; }
static char *slCat(char *out,const char *s){ while((*out=*s++)) out++; return out; }
static char *simCat(char *out,const char *s){ return slCat(out,s); }
static char *slNum(char *out,int n){ return out+sprintf(out,"%d",n); }
static const char *stqWhyNow(void){ return ""; }
static int stProg(const StCh *c,char *out){ (void)c; (void)out; return 0; }
static void text(int x,int y,const char *s,u16 color,int scale){
    (void)y; (void)color;
    if(!strncmp(s,"NEW SONGS",9)){
        assert(strlen(s)<sizeof notice&&x+tw(s,scale)<=240);
        strcpy(notice,s); notice_count++;
    }
}
'''

STORY_CASES = r'''
static void story_notices(void){
    int cases=0;
    for(int id=1;id<STY_N;id++){
        assert(stLen[id]<=8); stChs[id]=stRows[id]; stNm[id]=stTag[id]="STORY";
        for(int ch=0;ch<stLen[id];ch++){
            stRows[id][ch].nm="CHAPTER";
            stRows[id][ch].goal=(u8)(ch==stLen[id]-1?SG_END:SG_FRIEND);
        }
    }
    for(int id=1;id<STY_N;id++) for(int kind=1;kind<=2;kind++) for(int ch=(kind==2);ch<stLen[id];ch++){
        reset_music(0); stId=id; stCh=ch; stModal=kind; stKidDay=0; stPending=0;
        key_calls=frames=notice_count=film_count=0; notice[0]=0;
        stRunModal0(); assert(frames==1&&stModal==0);
        int earned=(id==STY_TVSHOW&&kind==2&&ch==5);
        assert(notice_count==earned&&!!(jbUl&UL_HERETODAY)==earned);
        if(earned){
            assert(!strcmp(notice,"NEW SONGS  3 HERE TODAY VERSIONS"));
            assert(film_count==2&&films[0]==11&&films[1]==5);
            int unlocked=0;
            for(const UnlockRow *row=unlockRows;row->song;row++) if(row->bit&UL_HERETODAY){
                assert(jbVisible(raw_named(row->song))>=0); unlocked++;
            }
            assert(unlocked==3);
            for(int i=0;i<NSONGS;i++) if(isDbgSong(i)) assert(jbVisible(i)<0);
        }
        cases++;
    }
    printf("%d chapter-card routes render the HERE TODAY reward only for the TV finale and keep originals secret\n",cases);
}
int main(void){ unlock_rebuilds(); rebuilt_visibility(); legacy_story_unlock(); shuffle_and_modes(); story_notices(); return 0; }
'''


def program():
    constants = "\n".join(pick(r"^#define " + name + r" .*", SIMS) for name in (
        "UL_CLOUDS", "UL_CLOSER", "UL_TREE", "UL_HERETODAY", "UL_BOREZIES", "UL_GOTCHI", "UL_KING", "UL_EPILOGUE",
    ))
    references = MAIN[MAIN.index("// Playback references use visible rows."):MAIN.index("// The SECRET songs:")]
    unlock_rows = MAIN[MAIN.index("typedef struct { const char*song; u8 bit; } UnlockRow;"):MAIN.index("#undef UNLOCK") + len("#undef UNLOCK")]
    routines = "\n\n".join(function(name, MAIN) for name in (
        "isDbgSong", "jbNameHash", "isLockedSong", "jbEarnedOld", "jbSetup", "jbUnlock",
        "pickSong", "jbStart", "jbGo", "jbNextOrder", "jbNextSong",
    ))
    story_types = "\n".join(pick(pattern, STORY) for pattern in (
        r"^enum \{ STY_NONE,[\s\S]*?\};", r"^enum \{ SG_FRIEND,[\s\S]*?\};",
        r"^typedef struct \{[^\n]+\} StCh;", r"^static const u8 stLen\[STY_N\]=[^;]+;",
    ))
    return "\n".join((PREFIX, constants, references, unlock_rows, routines, MUSIC_CASES,
                       story_types, STORY_BOUNDARIES, function("stRunModal0", STORY), STORY_CASES))


def main():
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "music_selection.c"
        exe = Path(tmp) / "music_selection"
        source.write_text(program(), encoding="utf-8")
        subprocess.run([os.environ.get("CC", "cc"), "-std=c11", "-O2", "-I", str(ROOT), "-I", str(ROOT / "source"),
                        "-Werror=implicit-function-declaration", "-fsanitize=undefined",
                        "-fno-sanitize-recover=undefined", str(source), "-o", str(exe)], check=True)
        subprocess.run([str(exe)], check=True)


if __name__ == "__main__":
    main()
