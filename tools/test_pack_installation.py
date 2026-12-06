#!/usr/bin/env python3
"""Exercise the actual pack-detection and suspended-mission save code."""
import os,re,subprocess,tempfile,struct
from pathlib import Path
from make_packs import FILES,SLOTS,PACK_IDS,ROM0,check_pack_header
ROOT=Path(__file__).resolve().parents[1]
s=(ROOT/'source/expand.h').read_text()
venue=(ROOT/'source/venues.h').read_text()
gotchi=(ROOT/'source/gotchi.h').read_text()
modes=(ROOT/'source/xmodes.h').read_text()
def fn(name):
    m=re.search(r'^static [^()\n]*\b'+name+r'\([^()\n]*\)\s*\{',s,re.M);assert m,name
    depth=1
    for i in range(m.end(),len(s)):
        depth+=(s[i]=='{')-(s[i]=='}')
        if not depth:return s[m.start():i+1]+'\n'
    raise AssertionError(name)
# Only resolve the ROM address through a host fixture rather than dereference
# GBA memory on the host. Keep the real ID/version/address checks unchanged.
xp=fn('xpHave')
anchor='const volatile u32*h=(const volatile u32*)at[p];'
assert xp.count(anchor)==1
xp=xp.replace(anchor,'const volatile u32*h=headers[p];')
enum=re.search(r'^enum \{ XP_SPACE.*$',s,re.M).group()
prefix=r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t u8;typedef uint32_t u32;
#define EX_OFF 7472
#define EX_LEN 9
#define XP_MAGIC 0x4b505842u
#define XS_SOON 1
static u8 SRAM_BASE[8192];
'''
for i,(addr,_) in enumerate(SLOTS):prefix+=f'#define XP_AT{i} 0x{addr:08x}u\n'
prefix+=enum+'\n'+r'''
static u32 headers[XP_N][4];
typedef struct {int sc;} XMs;
typedef struct {const XMs*ms;int n;} XPk;
static const XMs missions[3]={{0},{0},{XS_SOON}};
static XPk xPk[XP_N];
static u8 exP,exM,exTk,exCnt,exDay=255;
'''
actual=xp+''.join(fn(n) for n in ('exMs','exSoon','exSum','exSave','exClear','exLoadFrom','exLoad'))
# Exercise the exact new entry guard using the production venue enum.
venum=re.search(r'enum \{ VS_NONE,.*?\};',venue,re.S).group()
prefix+=venum+'\n'+r'''static const char*lnote;static int lnoteT,vox;enum { V_nah };static void voxPlay(int v){(void)v;vox++;}'''
actual+=fn('exVenuePack')+fn('exVenuePackReady')
# The missing-pack check must run before any possible transaction effect.
body=venue[venue.index('static void venueDo(const VAct*a){'):venue.index('static int venueUse(void)')]
assert body.index('if(!exVenuePackReady(a->sp)) return;')<body.index('int price=a->price;')
assert 'if((p==XP_GOTCHI||p==XP_FIGHT||p==XP_KING)&&!xpHave(p))' in modes
assert 'if(!xpHave(XP_GOTCHI)||!(go.fl&GF_ON)) return;' in gotchi
assert 'return xpHave(XP_GOTCHI)&&(go.fl&GF_ON)' in gotchi
cases=r'''
static const int ids[7]={0,1,2,3,4,5,7};
static const u32 slots[7]={XP_AT0,XP_AT1,XP_AT2,XP_AT3,XP_AT4,XP_AT5,XP_AT6};
static void install(int i){int p=ids[i];headers[p][0]=XP_MAGIC;headers[p][1]=p;headers[p][2]=1;headers[p][3]=slots[i];}
int main(void){
    for(int p=0;p<XP_N;p++)xPk[p]=(XPk){missions,3};
    for(int mask=0;mask<128;mask++){
        memset(headers,0xff,sizeof headers);
        for(int i=0;i<7;i++)if(mask&(1<<i))install(i);
        assert(xpHave(XP_BASE)&&!xpHave(-1)&&!xpHave(XP_N));
        for(int i=0;i<7;i++)assert(!!xpHave(ids[i])==!!(mask&(1<<i)));
    }
    for(int i=0;i<7;i++){
        int p=ids[i];
        memset(headers,0xff,sizeof headers);install(i);
        for(int field=0;field<4;field++){
            u32 old=headers[p][field];headers[p][field]^=1;
            assert(!xpHave(p));headers[p][field]=old;assert(xpHave(p));
        }
        memset(SRAM_BASE,0xa5,sizeof SRAM_BASE);
        exP=p+1;exM=1;exTk=0x82;exCnt=7;exDay=42;exSave();
        u8 record[EX_LEN];memcpy(record,SRAM_BASE+EX_OFF,EX_LEN);
        memset(headers[p],0xff,sizeof headers[p]);xPk[p].ms=0;
        exLoad();assert(exP==p+1&&exM==1&&exTk==0x82&&exCnt==7&&exDay==42&&!exMs());
        exSave();assert(!memcmp(record,SRAM_BASE+EX_OFF,EX_LEN));
        install(i);xPk[p].ms=missions;exLoad();
        assert(exMs()==&missions[1]&&exTk==0x82&&exCnt==7);
        exSave();assert(!memcmp(record,SRAM_BASE+EX_OFF,EX_LEN));
        for(int j=0;j<8192;j++)if(j<EX_OFF||j>=EX_OFF+EX_LEN)assert(SRAM_BASE[j]==0xa5);
        exM=2;exSave();exLoad();assert(!exP); /* installed placeholder is not playable */
    }
    memset(headers,0xff,sizeof headers); vox=0;
    int ep1[]={VS_LAUNCH,VS_SPACEWALK,VS_SYSJOB,VS_SATJOB,VS_FUND,VS_GAUGE,VS_REFUEL10,VS_REFUEL35};
    for(unsigned n=0;n<sizeof(ep1)/sizeof(*ep1);n++){ assert(exVenuePack(ep1[n])==XP_SPACE);assert(!exVenuePackReady(ep1[n])); }
    assert(!exVenuePackReady(VS_FIGHTER)&&vox==9&&lnoteT==100);
    assert(exVenuePackReady(VS_NONE)&&exVenuePackReady(VS_HOME)&&exVenuePackReady(VS_SPAR)&&vox==9);
    install(0);for(unsigned n=0;n<sizeof(ep1)/sizeof(*ep1);n++)assert(exVenuePackReady(ep1[n]));
    assert(!exVenuePackReady(VS_FIGHTER));install(3);assert(exVenuePackReady(VS_FIGHTER));
    puts("128 runtime installation subsets, 28 damaged header fields, seven suspended/resumed mission records and all venue entry guards passed");
    return 0;
}
'''
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/'install.c';exe=Path(td)/'install'
    p.write_text(prefix+actual+cases)
    subprocess.run([os.environ.get('CC','cc'),'-std=c11','-O2','-Werror=implicit-function-declaration','-fsanitize=undefined',str(p),'-o',str(exe)],check=True)
    subprocess.run([str(exe)],check=True)
# Check the actual release-tool validator separately for each pack header.
buf=bytearray(SLOTS[-1][0]-ROM0+SLOTS[-1][1])
for i,(addr,size) in enumerate(SLOTS):
    off=addr-ROM0
    struct.pack_into('<4I',buf,off,0x4b505842,PACK_IDS[i],1,addr)
    check_pack_header(buf,i)
    for field in range(4):
        j=off+4*field;buf[j]^=1
        try:check_pack_header(buf,i)
        except ValueError:pass
        else:raise AssertionError((FILES[i],field))
        finally:buf[j]^=1
print('All seven release-tool headers and 28 corrupted fields passed')
