#!/usr/bin/env python3
"""Exercise the real BORE expansion history capture and the portable wire."""
from pathlib import Path
import os
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parents[1]
source=(ROOT/"source/expand.h").read_text()
capture=source[source.index("static int exLegacyCapture("):source.index("static void exLegacyArchive(")]
fixture=r'''
#include <assert.h>
#include <stdio.h>
#include "legacy_expansion.h"
typedef uint8_t u8;typedef uint16_t u16;
enum { XP_SPACE,XP_ZOMB,XP_WAR,XP_FIGHT,XP_GOTCHI,XP_EPI,XP_BASE,XP_KING,XP_N };
static const struct {int no;} xPk[XP_N]={{1},{2},{3},{4},{7},{8},{0},{6}};
static u8 sgPid=7,bfWins=42,bfChamp=1;
static unsigned installed=255;
static uint32_t bits[XP_N];
static NightRecord nightRecord;
static Ep9Passport ep9Passport;
static u8 sourcePet[20]={'G','O',4,2,0x12,0x34,4,3,100,99,3,32,12,15,25,24,7,0,0,0};
static int xpHave(int p){return (installed>>p)&1u;}
static int exDone(int p,int m){return (bits[p]>>m)&1u;}
static int ltBound(int n,int hi){return n<0?0:n>hi?hi:n;}
static void goPack(volatile u8*m){for(int i=0;i<20;i++)m[i]=sourcePet[i];}
static void petChecksum(void){u8 s=0x47;for(int i=2;i<19;i++)s=(u8)(s*5+sourcePet[i]);sourcePet[19]=s;}
'''
tests=r'''
static void checkWire(LaArchive*a,const LtRecord*r){
    uint8_t b[LT_MAX],re[LT_MAX],bad[LT_MAX];LaArchive decoded;
    int n=la_encode(a,b,sizeof b);
    assert(n==(int)la_size(a->present)&&la_decode(b,n,&decoded)&&la_matches(&decoded,r));
    assert(n==la_encode(&decoded,re,sizeof re)&&!memcmp(b,re,n));
    LtPages pages={0};char page[LT_PAGE_CHARS+1];
    for(int i=lt_page_count(n)-1;i>=0;i--){
        assert(lt_page(b,n,i,page)&&lt_page_add(&pages,page)&&lt_page_add(&pages,page));
        if(i)assert(!la_complete(&pages,&decoded));
    }
    assert(la_complete(&pages,&decoded));
    LtRecord person;assert(!lt_complete(&pages,&person));
    for(int i=0;i<n;i++){
        memcpy(bad,b,n);bad[i]^=1;assert(!la_decode(bad,n,&decoded));
        assert(!la_decode(b,i,&decoded));
    }
    assert(!la_encode(a,re,n-1));
}
int main(void){
    LtRecord r={0};memcpy(r.first,"ORIGINAL",9);r.stage=3;
    LaArchive a;
    petChecksum();
    for(int i=0;i<XP_N;i++)bits[i]=0x55555;
    NightProgress p={0};p.best[0]=4;p.best[29]=29;p.gold=1u|(1u<<29);p.clean=1;
    assert(nightRecordStore(&nightRecord,7,&p));
    assert(ep9PassportStore(&ep9Passport,7,"22222S3Y"));
    NightRecord nightBefore=nightRecord;Ep9Passport tripBefore=ep9Passport;
    uint32_t bitsBefore[XP_N];memcpy(bitsBefore,bits,sizeof bits);
    u8 petBefore[20];memcpy(petBefore,sourcePet,20);
    for(int mask=0;mask<256;mask++){
        installed=(unsigned)mask;
        assert(exLegacyCapture(&a,&r)&&a.present==7);
        unsigned want=256u;for(int j=0;j<XP_N;j++)if(xPk[j].no&&xpHave(j))want|=1u<<(xPk[j].no-1);
        if(xpHave(XP_FIGHT))want|=16;
        assert(a.installed==want);
        assert(a.done[0]==(bits[XP_BASE]&1023)&&a.done[4]==(bits[XP_FIGHT]&31)&&a.done[7]==bits[XP_EPI]);
        assert(a.fighter_wins==42&&a.fighter_champ&&a.night.best[29]==29&&!strcmp(a.tram,"22222S3Y"));
        assert(!memcmp(a.pet,sourcePet,20));
        checkWire(&a,&r);
    }
    assert(!memcmp(&nightRecord,&nightBefore,sizeof nightRecord)&&!memcmp(&ep9Passport,&tripBefore,sizeof ep9Passport));
    assert(!memcmp(bits,bitsBefore,sizeof bits)&&!memcmp(sourcePet,petBefore,20)&&sgPid==7);
    for(int mask=0;mask<8;mask++){
        sourcePet[11]=(mask&LA_PET)?32:0;petChecksum();
        nightRecord.owner=(mask&LA_NIGHT)?7:8;
        ep9Passport.owner=(mask&LA_TRAM)?7:8;
        assert(exLegacyCapture(&a,&r)&&a.present==mask);checkWire(&a,&r);
    }
    LtRecord other=r;other.age++;assert(!la_matches(&a,&other));
    a.done[4]|=32;assert(!la_valid(&a));a.done[4]&=31;
    a.night.clean=2;assert(!la_valid(&a));a.night.clean=1;
    a.tram[0]='?';assert(!la_valid(&a));
    sgPid=0;assert(!exLegacyCapture(&a,&r));
    puts("Expansion archive: 256 installation states, 8 optional layouts, exact progress, owner isolation, reverse pages, all byte mutations and truncation passed");
}
'''
with tempfile.TemporaryDirectory() as d:
    c=Path(d)/"archive.c";exe=Path(d)/"archive"
    c.write_text(fixture+capture+tests)
    subprocess.run([os.environ.get("CC","cc"),"-std=c11","-O2","-fsanitize=address,undefined","-fno-sanitize-recover=all","-fno-pie","-no-pie","-I"+str(ROOT/"source"),str(c),"-o",str(exe)],check=True)
    subprocess.run([str(exe)],check=True,env=dict(os.environ,ASAN_OPTIONS="detect_leaks=0"))
