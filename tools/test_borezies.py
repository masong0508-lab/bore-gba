#!/usr/bin/env python3
"""Execute production GBA horde routines with controlled host-side state."""
from pathlib import Path
import os,re,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[1]
H=(ROOT/'source/horde.h').read_text()
E=(ROOT/'source/expand.h').read_text()
A=(ROOT/'source/arena.h').read_text()
def fn(s,name):
    m=re.search(r'^(?:XPF )?static [^()\n]*\b'+name+r'\([^()\n]*\)\s*\{',s,re.M)
    assert m,name
    depth=1
    for i in range(m.end(),len(s)):
        depth+=(s[i]=='{')-(s[i]=='}')
        if not depth:return s[m.start():i+1]+'\n'
    raise AssertionError(name)
prefix=r'''
#include <assert.h>
#include <stdint.h>
#include <string.h>
#include <stdio.h>
typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32; typedef int32_t s32;
#define XPF
#define HH_MAX 7
#define TW_N 6
#define TW_V(k) (HH_MAX-1-(k))
#define GO_OFF 7502
#define GO_LEN 20
#define BD_OFF 7552
#define TK_OFF 7545
#define TK_LEN 5
#define AR_N 12
#define MOOD_ONE 1
#define SPEC_MAX 1000
#define FG_PARRY 8
enum { M_SPOOK, SFX_NEARLY, SFX_HIT, IC_SAD, IC_BAIL, QE_PARRY, SFX_STICK, V_yahoo, SFX_BELL, SFX_CASH };
enum { XH_NONE, XH_BORE, XH_SOLD, XH_CHAL, XH_SPRINT, XH_BRUTE, XH_BOSS, XH_SCREAM, XH_BLOAT, XH_N };
#define XH_ALLY 99
static u8 hzOn=1,hzWar,twOn[TW_N],twHas[TW_N],exHT[TW_N],exHDie[TW_N],exAlly[TW_N],exHPend[TW_N],exHS[TW_N],exHA[TW_N],exHW[TW_N],exIF;
static u16 hzReq;
static u32 hzScore; /* main.c owns this global in the cartridge */
static int hhN, moodFun=100,lspec,lhp=100,lstun,lnoteT,fgG,fgCd,fgGT,fgPar,lsp,lgrind,sSoc=100,parries,pushes,ended=-1,heal,full;
static s32 lfx,lfy;
static const char*lnote;
static u8 SRAM_BASE[8192],random_byte;
static char exB[52];
typedef struct {int uid; s32 fx,fy;} HhSim;
static HhSim hhM[HH_MAX];
static int moodClamp(int x){return x<0?0:x>100?100:x;}
static void hpHeal(int n){heal+=n;}
static u8 rnd8(void){return random_byte;}
static void hzEnd(int r){ended=r;hzOn=0;}
static void wpAim(int n,int*x,int*y){(void)n;*x=1;*y=0;}
static void hhSay(int u,int i,const char*s){(void)u;(void)i;(void)s;}
static void exGroan(int u){(void)u;}
static void exPush(s32 x,s32 y,int n){(void)x;(void)y;(void)n;pushes++;}
static void specAdd(int n){lspec+=n;}
static void stQEvent(int e,int n){if(e==QE_PARRY)parries+=n;}
#define sfxPlay(...) ((void)0)
#define moodEvent(...) ((void)0)
static int exHFull(void){return full;}
static char*simCat(char*d,const char*s){while(*s)*d++=*s++;*d=0;return d;}
static char*simCatN(char*d,int n){return d+sprintf(d,"%d",n);}
'''
defs=H[H.index('#define HZ_OFF'):H.index('static int hzBossWave')]
bites=re.search(r'^static const u8\s+exHBite\[XH_N\].*$',E,re.M).group()
inf=re.search(r'^static const u8\s+exHInf\[XH_N\].*$',E,re.M).group()
names=('hzBossWave','hzCount','hzField','hzAllies','hzAllyPending','hzSquadN','hzPending','hzLeft',
       'hzCapMax','hzCap','hzSpeedPct','hzToughPct','hzBiteMul','hzNOf','hzNormalizeOptions','hzCycleOpt',
       'hzSum','hzSave','hzLoad','hzAddScore','hzAddReq','hzRecordWave','hzKillScore','hzBiteTaken','hzFunOut',
       'hzNextWave','hzTheme','hzThemeName','hzBegin','hzPick','hzInfect','hzInfCure','hzScreamCall','hzTakePerk')
# The life-loss routine uses the game mood/sound boundaries, stubbed above.
body='\n'.join(fn(H,n) for n in names)
body+=fn(E,'exHFullFor')+fn(E,'exBite')
# Use the actual arena tank function with a deliberately adversarial RNG:
# the single eligible candidate is never sampled in the first 600 tries.
arena=r'''
#define MW 40
#define MH 40
#define AR_TANK_T 'T'
#define AR_TANK_LK 27
#define QK_EV 1
#define QE_TANK 2
typedef struct {int k,a;} XT;
typedef struct {int ar;XT t[3];} XMs;
static XMs mission={3,{{QK_EV,QE_TANK},{0,0},{0,0}}};
static const XMs*exMs(void){return &mission;}
static int exTk,arTankOn,arTx,arTy,allowFar=1,probe;
static char lifeMap[MH][MW]; static u8 wallMap[MH][MW];
static int arSpot(int x,int y,int far){probe++;return x==34&&y==34&&(!far||allowFar);}
'''
arena+=fn(A,'arTank')
cases=r'''
static void defaults(void){hzContractRestore();memcpy(hzOpt,hzoDef,sizeof hzOpt);hzWar=0;hzOn=1;hzSquadLimit=TW_N;hhN=0;hzPerks=0;}
static void settings(void){
    int checks=0;
    for(int mode=0;mode<2;mode++)for(int value=0;value<256;value++){
        hzWar=mode;memset(hzOpt,value,sizeof hzOpt);hzNormalizeOptions();
        for(int i=0;i<HZO_N;i++){
            int n=hzNOf(i);assert(hzOpt[i]<n);
            for(int j=0;j<n;j++){hzCycleOpt(i,1);assert(hzOpt[i]<n);}
            hzCycleOpt(i,-1);assert(hzOpt[i]<n);checks++;
        }
    }
    defaults();
    hzOpt[HZO_NEEDS]=3;hhN=6;assert(hzSquadN()==0);
    hhN=0;hzSquadLimit=1;assert(hzSquadN()==1);
    hzWar=1;hzOpt[HZO_NEEDS]=0;assert(hzSquadN()==1);
    printf("%d cross-mode mutator cases passed\n",checks);
}
static void waves(void){
    defaults();
    assert(hzTheme(3)==XH_SPRINT&&hzTheme(6)==XH_BRUTE&&hzTheme(8)==XH_SCREAM&&hzTheme(9)==XH_BLOAT);
    for(int mode=0;mode<2;mode++)for(int kind=0;kind<4;kind++)for(int w=1;w<=9999;w++){
        hzWar=mode;hzOpt[HZO_KIND]=kind;hzWave=w;hzBossLeft=0;
        assert(hzCount(w)>0&&hzCount(w)<=48);assert(hzCap()>=1&&hzCap()<=6);
        assert(hzBossWave(w)==(w%10==0&&kind==0));
        if(kind||mode)assert(hzTheme(w)==0);
        random_byte=0;int pick=hzPick();
        assert(pick>=XH_BORE&&pick<XH_N);
        if(kind==1)assert(pick==XH_BORE);
        if(kind==2)assert(pick==XH_SPRINT);
        if(kind==3)assert(pick==XH_BRUTE);
        if(hzTheme(w))assert(pick==hzTheme(w));
    }
    defaults();hzWave=10;hzBegin();assert(hzBossLeft==1&&hzPick()==XH_BOSS);
    hzOpt[HZO_KIND]=1;hzBegin();assert(!hzBossLeft&&hzPick()==XH_BORE);
    hzOpt[HZO_KIND]=0;hzWave=9;hzBegin();assert(hzExtraLeft==6&&strstr(exB,"BLOAT PARADE"));
    for(int i=0;i<6;i++){hzSpawnLeft=0;assert(hzScreamCall());}
    hzSpawnLeft=0;assert(!hzScreamCall());
    hzWave=255;hzNextWave();assert(hzWave==256);
    hzWave=9999;hzNextWave();assert(hzWave==9999);
    assert(hzRecordWave(9999)==250);
    hzScore=2147483640u;hzAddScore(100);assert(hzScore==2147483647u);
    hzReq=59990;hzAddReq(100);assert(hzReq==60000);
    memset(exHPend,0,sizeof exHPend);assert(exHFullFor(0));
    exHPend[0]=XH_BORE;full=0;assert(!exHFullFor(0));full=1;assert(exHFullFor(0));
    exHPend[0]=XH_ALLY;assert(!exHFullFor(0));hzOn=0;exHPend[0]=0;full=0;assert(!exHFullFor(0));
    puts("79,992 wave/roster cases, boss rules, bounded reinforcements, score and scheduled-arrival checks passed");
}
static void perks_and_bites(void){
    defaults();hzLives=3;hzBites=0;
    for(int p=0;p<HZP_N;p++){assert(hzTakePerk(p));assert(hzPerks&(1u<<p));assert(!hzTakePerk(p));}
    assert(hzPerks==1023&&hzLives==4&&lspec==SPEC_MAX);
    hzInf=0;assert(!hzInfect(XH_BOSS)&&hzInf==8);hzInfCure();assert(!hzInf);
    hzPerks=0;hzInf=95;hzLives=3;hzBites=0;moodFun=5;exIF=0;fgG=0;pushes=0;
    HhSim *s=&hhM[TW_V(0)];s->uid=5;s->fx=128;s->fy=0;exHT[0]=XH_BOSS;
    exBite(0,s);assert(hzLives==2&&hzInf==0&&moodFun==60&&pushes==0);
    assert(strstr(lnote,"INFECTED")&&hzBites>0);
    hzInf=95;hzLives=1;exIF=0;exBite(0,s);assert(ended==0&&!hzOn&&hzOutNote==0);
    defaults();hzLives=3;hzBites=0;exIF=0;moodFun=1;fgG=1;fgGT=FG_PARRY+1;fgCd=0;
    exBite(0,s);assert(hzLives==2&&moodFun==60&&hzBites>0);
    defaults();hzLives=3;hzBites=0;exIF=0;moodFun=100;fgG=1;fgGT=0;parries=0;
    exBite(0,s);assert(hzLives==3&&hzBites==0&&parries==1&&moodFun==100);
    fgG=0;exIF=0;exBite(0,s);assert(hzBites==1&&moodFun<100);
    hzBites=255;hzBiteTaken();assert(hzBites==255);
    puts("ten retained perks, repeat-selection guards and single-life infection/block/parry routes passed");
}
static void saves(void){
    defaults();memset(SRAM_BASE,0xa5,sizeof SRAM_BASE);
    hzMode=1;hzMap=6;hzFlags=3;hzBestW[0]=100;hzBestW[1]=250;hzBestW[2]=100;hzBestW[3]=250;
    hzBestS[0]=90000;hzBestS[1]=2147483647u;hzOpt[HZO_NEEDS]=3;
    hzSave();u8 saved[HZ_LEN];memcpy(saved,SRAM_BASE+HZ_OFF,HZ_LEN);
    for(int i=0;i<8192;i++)if(!(i>=HZ_OFF&&i<HZ_OFF+HZ_LEN)&&!(i>=HZW_OFF&&i<HZW_OFF+2))assert(SRAM_BASE[i]==0xa5);
    memset(hzOpt,0,sizeof hzOpt);hzLoad();assert(hzMode==1&&hzMap==6&&hzBestW[1]==250&&hzBestS[1]==2147483647u&&hzOpt[HZO_NEEDS]==3);
    hzSave();assert(!memcmp(saved,SRAM_BASE+HZ_OFF,HZ_LEN));
    SRAM_BASE[HZ_OFF+20]^=1;hzLoad();assert(!hzFlags&&hzOpt[HZO_NEEDS]==0);
    puts("legacy 21-byte horde record roundtrip, checksum failure and adjacent save bytes passed");
}
static void contracts(void){
    defaults(); hzOn=0; hzMode=1; hzMap=2; hzOpt[HZO_SPEED]=3; hzOpt[HZO_LIVES]=2;
    hzFlags=3; hzBestW[0]=100; hzBestW[1]=250; hzBestS[0]=123456; hzBestS[1]=654321;
    hzSave(); u8 old[HZ_LEN]; memcpy(old,SRAM_BASE+HZ_OFF,HZ_LEN);
    assert(!hzContractApply(0)&&!hzContractApply(HZC_N+1)); hzWar=1;assert(!hzContractApply(1));hzWar=0;
    const int waves[6]={5,6,8,10,7,12}, cures[6]={12,0,20,0,10,0};
    for(int id=1;id<=HZC_N;id++){
        assert(hzContractApply(id)); assert(hzContract==id&&hzMode==0&&hzMap==id&&hzOpt[HZO_START]==0);
        assert(!hzContractApply(id)); assert(hzContracts[id-1].waves==waves[id-1]&&hzContracts[id-1].cures==cures[id-1]);
        for(int o=0;o<HZO_N;o++) assert(hzOpt[o]<hzNOf(o));
        hzSave(); assert(!memcmp(old+4,SRAM_BASE+HZ_OFF+4,HZ_LEN-5));
        hzLastCleared=waves[id-1]-1; hzCures=cures[id-1]; hzRNew=0;
        assert(!hzContractDue()&&hzContractFinish(1)==5&&!hzContractMedal(id));
        hzLastCleared=waves[id-1]; assert(hzContractDue());
        if(cures[id-1]){ hzCures--;assert(hzContractFinish(1)==5&&!hzContractMedal(id));hzCures++; }
        assert(hzContractFinish(3)==3&&!hzContractMedal(id));
        assert(hzContractFinish(1)==1&&hzContractMedal(id)&&(hzRNew&4));
        hzRNew=0;assert(hzContractFinish(1)==1&&hzRNew==0);
        hzSave(); assert(!memcmp(old+4,SRAM_BASE+HZ_OFF+4,HZ_LEN-5));
        hzContractRestore();assert(!hzContract&&hzMode==1&&hzMap==2&&hzOpt[HZO_SPEED]==3&&hzOpt[HZO_LIVES]==2);
    }
    assert(hzFlags==255); hzLoad(); assert(hzFlags==255&&hzMode==1&&hzMap==2);
    for(int id=1;id<=HZC_N;id++) assert(hzContractMedal(id));
    puts("six contract rules, objective failures, separate medals, restored settings and old record roundtrip passed");
}
static void tank(void){
    hzOn=0; /* Lab campaign objective is deliberately absent in Horde Mode. */
    random_byte=0;arTank();assert(arTankOn&&arTx==34&&arTy==34&&lifeMap[34][34]=='T'&&wallMap[34][34]==27);
    memset(lifeMap,0,sizeof lifeMap);allowFar=0;probe=0;arTank();assert(arTankOn&&probe<=600+2*34*34);
    exTk=1;probe=0;arTank();assert(!arTankOn&&!probe);
    puts("white tank bounded fallback and already-completed objective passed");
}
int main(void){settings();waves();perks_and_bites();saves();contracts();tank();return 0;}
'''
# A macro for the otherwise unused static time/character constants is not
# needed: compile with unused warnings disabled, all actual routines intact.
with tempfile.TemporaryDirectory() as td:
    src=Path(td)/'horde.c';exe=Path(td)/'horde'
    src.write_text(prefix+defs+bites+'\n'+inf+'\n'+body+arena+cases)
    subprocess.run([os.environ.get('CC','cc'),'-std=c11','-O2','-Werror=implicit-function-declaration','-fsanitize=undefined','-fno-sanitize-recover=undefined',str(src),'-o',str(exe)],check=True)
    subprocess.run([str(exe)],check=True)
