#!/usr/bin/env python3
"""Execute complete production Horde/Front Line state, finite scenarios and cards.

The combat/map boundaries are controlled; no replacement scenario logic is used.
Every scenario runs through hzStartRun, all clears, hzEnd and hzCleanup.  The
existing shipped font verifies drawn text and menu rows, including failure and
cancellation routes.  These are host controller fixtures, not an emulator run.
"""
from pathlib import Path
import os
import re
import shlex
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
MAIN = (ROOT / 'source/main.c').read_text()
SIMS = (ROOT / 'source/sims.h').read_text()
ARENAS = (ROOT / 'source/arenas.h').read_text()


def fn(source, name):
    match = re.search(r'^(?:XPF )?static [^()\n]*\b' + name + r'\([^()\n]*\)\s*\{', source, re.M)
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
#include <stdlib.h>
#include <string.h>
typedef uint8_t u8;typedef uint16_t u16;typedef uint32_t u32;typedef int32_t s32;
#define XPF
#define EWRAM_BSS
#define GO_OFF 7502
#define GO_LEN 20
#define BD_OFF 7552
#define TK_OFF 7545
#define TK_LEN 5
#define TW_N 6
#define HH_MAX 7
#define TW_V(k) (HH_MAX-1-(k))
#define HP_MAX 100
#define MOOD_ONE 256
#define SPEC_MAX 1000
#define RGB(r,g,b) ((r)|((g)<<5)|((b)<<10))
#define WHITE RGB(31,31,31)
#define GOLD RGB(31,26,7)
#define K_A 1
#define K_B 2
#define K_START 8
#define K_SEL 4
#define K_RIGHT 16
#define K_LEFT 32
#define K_UP 64
#define K_DOWN 128
#define K_R 256
#define K_L 512
#define XP_ZOMB 1
#define XP_WAR 2
#define AG_TEEN 2
enum {HA_IDLE,HA_WALK,HA_SOC};
enum {XH_NONE,XH_BORE,XH_SOLD,XH_CHAL,XH_SPRINT,XH_BRUTE,XH_BOSS,XH_SCREAM,XH_BLOAT,XH_N};
#define XH_ALLY 99
enum {SFX_KO,SFX_NEARLY,SFX_BELL,SFX_CASH,SFX_POP,SFX_STICK,M_SPOOK,V_yahoo};
typedef struct {int uid,act,t,hp,pi,pn,gok;s32 fx,fy;char name[12];}HhSim;
static HhSim hhM[HH_MAX];
static u8 SRAM_BASE[8192],hzOn,hzWar,hzOrder,hzHoldX,hzHoldY,hzStrike,hzReserves;
static u16 hzFallen,hzRecruitT,hzReq;
static u32 hzScore;
static char hzFallenNm[6][12];
static u8 exHT[TW_N],exHDie[TW_N],exHDz[TW_N],exAlly[TW_N],exHPend[TW_N],exHS[TW_N],exHA[TW_N],exHW[TW_N],exHR[TW_N],exAKills[TW_N];
static u8 twOn[TW_N],twHas[TW_N],twLim,twKeep,exIF;
static short twWait[TW_N];
static int hhN,moodFun,lhp,lstun,lnoteT,sUnlock,stage,curFl,simMin,exModal,sgDirty;
static int sSoc,sNrg,sHyg,sCom,lfood,lbl,lspec,lspecOn,lfr,ldead,nbOk,exP,arOn,arPend;
static s32 lfx,lfy;
static struct {int cur;}nbT;
static struct {u16 b;}xPk[8];
static char exB[80];static const char*lnote;
static const u8 exHInf[XH_N]={0,6,0,0,4,12,20,10,16};
static const char* const exARankNm[4]={"PVT","CPL","SGT","LT"};
static unsigned randomByte;
static int havePacks,donePack,visitorReady,quitCalls,saveFlags,draws,menus,sounds,scatters;
static int keyReads,keyPulseAt,keyPulse,keySecondAt,keySecond,menuChoices[32],menuN,menuI,strictDraw,blankScreens;
static int forcePr,forcePrHere,lastStartFailure;
static char reviewTeam[80],introTeam[80];
static int xpHave(int p){return (havePacks&(1<<p))!=0;}
static int exPackDone(int p){(void)p;return donePack;}
static int exPackPlay(int p){return p==XP_ZOMB?5:10;}
static int prIn(void){return forcePr;}
static int prHere(void){return forcePrHere;}
static int moodClamp(int n){return n<0?0:n>100*MOOD_ONE?100*MOOD_ONE:n;}
static int moodFunPct(void){return moodFun/MOOD_ONE;}
static void hpHeal(int n){lhp=lhp+n>HP_MAX?HP_MAX:lhp+n;}
static u8 rnd8(void){return (u8)randomByte;}
static int exARank(int n){return n>=12?3:n>=7?2:n>=3?1:0;}
static void sfxPlay(int n){(void)n;sounds++;}
static void voxPlay(int n){(void)n;}
static void moodEvent(int n){(void)n;}
static void exHClearAll(void){}
static void exHGone(int k){exHT[k]=exAlly[k]=exHDie[k]=exHDz[k]=0;}
static void hhBakeAll(void){for(int k=0;k<TW_N;k++)twHas[k]=(u8)(k<visitorReady&&TW_V(k)>=hhN);}
static void ldEnd(void){}
static void liveInvalidate(void){}
static void exQuit(void){exP=0;quitCalls++;}
static void arScatter(int n){(void)n;scatters++;}
static int arPick(int n){return n;}
static void vsync(void){}
static void present(void){blankScreens++;}
static u16 keyNow(void){assert(keyReads<1000);int at=keyReads++;return at==keyPulseAt?(u16)keyPulse:at==keySecondAt?(u16)keySecond:0;}
static void stBack(const char*t,int c){(void)t;(void)c;}
static void exBannerLive(int a,int b,int c,int d,int e,int f,const char*g,int h){(void)a;(void)b;(void)c;(void)d;(void)e;(void)f;(void)g;(void)h;}
static void exBanner(int a,int b,int c,int d,int e,int f,const char*g,int h){(void)a;(void)b;(void)c;(void)d;(void)e;(void)f;(void)g;(void)h;}
static void exIcon(int a,int b,int c,int d,int e){(void)a;(void)b;(void)c;(void)d;(void)e;}
static void stSparkle(int a,int b,int c,int d,int e){(void)a;(void)b;(void)c;(void)d;(void)e;}
static void s2rr(int a,int b,int c,int d,int e){(void)a;(void)b;(void)c;(void)d;(void)e;}
static void s2grad(int a,int b,int c,int d,int e,int f,int g,int h,int i,int j){(void)a;(void)b;(void)c;(void)d;(void)e;(void)f;(void)g;(void)h;(void)i;(void)j;}
static void rect(int a,int b,int c,int d,int e){(void)a;(void)b;(void)c;(void)d;(void)e;}
static int tw(const char*s,int sc);
static void text(int x,int y,const char*s,u16 c,int sc){(void)c;draws++;if(y==62&&strstr(s,"TEAM"))strcpy(introTeam,s);assert(strlen(s)<80);if(strictDraw&& (x<0||y<0||x+tw(s,sc)>238||y+7*sc>147)){fprintf(stderr,"overflow (%d,%d) %d: %s\\n",x,y,tw(s,sc),s);abort();}}
static void s2pill(int x,int y,int w,const char*s){(void)y;(void)s;assert(x>=0&&x+w<=240);}
static void toast(const char*s){assert(s&&strlen(s)<80);}
static int menu(const char*t,const char*const*it,int n){
    menus++;assert(strlen(t)<64&&tw(t,1)<=220);assert(n>0&&n<=8);
    for(int i=0;i<n;i++){assert(it[i]&&strlen(it[i])<80);if(tw(it[i],1)>216){fprintf(stderr,"menu overflow: %s\\n",it[i]);abort();}}
    if(n==8&&strstr(it[2],"TEAM ROOM"))strcpy(reviewTeam,it[2]);
    assert(menuI<menuN);int c=menuChoices[menuI++];assert(c<0||c<n);return c;
}
static void hzPerkCard(void);
'''
font = '#include "fontdata.h"\nstatic signed char fAsc[128]; static u8 fAscOk;\n'
font += ''.join(fn(MAIN, name) for name in ('fIdx', 'fCode', 'fNext', 'tw'))
strings = fn(SIMS, 'simCat') + fn(SIMS, 'simCatN')
ar_names = re.search(r'^#define AR_N[^\n]*', ARENAS, re.M).group() + '\n'
for name in ('arNm', 'arBl'):
    start = re.search(r'^static const char\* const ' + name + r'\[', ARENAS, re.M).start()
    end = ARENAS.index(';', start) + 1
    ar_names += ARENAS[start:end] + '\n'

cases = r'''
static void reset(void){
    hzContract=hzScenario=hzRContract=hzRScenario=0;
    memset(hzOpt,0,sizeof hzOpt);memcpy(hzOpt,hzoDef,sizeof hzOpt);
    memset(hhM,0,sizeof hhM);memset(twOn,0,sizeof twOn);memset(twHas,0,sizeof twHas);
    memset(exHT,0,sizeof exHT);memset(exHDie,0,sizeof exHDie);memset(exHDz,0,sizeof exHDz);
    memset(exAlly,0,sizeof exAlly);memset(exHPend,0,sizeof exHPend);memset(hzBestW,0,sizeof hzBestW);memset(hzBestS,0,sizeof hzBestS);
    memset(SRAM_BASE,0xA5,sizeof SRAM_BASE);
    hzOn=hzWar=hzMode=hzMap=hzFlags=hzClean=hzLosses=hzRGrade=hzFallen=0;hzSquadLimit=TW_N;
    hhN=1;moodFun=100*MOOD_ONE;lhp=HP_MAX;lspec=0;stage=AG_TEEN;curFl=forcePr=forcePrHere=0;
    havePacks=(1<<XP_ZOMB)|(1<<XP_WAR);donePack=10;sUnlock=0;visitorReady=TW_N;quitCalls=0;
    exP=exModal=sgDirty=arOn=arPend=nbOk=0;simMin=321;hzLastCleared=hzCures=hzKills=hzScore=0;
    hzBites=hzInf=hzInfT=hzPerks=hzReserves=hzStrike=hzReq=0;lnoteT=0;lspecOn=ldead=lstun=0;
    hzPhase=0;hzWave=1;hzLives=3;hzStartWave=1;hzPerkDue=0;
    reviewTeam[0]=introTeam[0]=0;draws=menus=sounds=scatters=menuN=menuI=keyReads=blankScreens=0;strictDraw=1;randomByte=137;
    keyPulseAt=35;keyPulse=K_A;keySecondAt=-1;keySecond=0;
    for(int k=0;k<TW_N;k++){HhSim*s=&hhM[TW_V(k)];s->uid=k+10;s->hp=HP_MAX;strcpy(s->name,"RECRUIT");}
}
static void saved_settings(int id){
    reset();hzWar=hzScenarios[id-1].war;hzOpt[HZO_SPEED]=3;hzOpt[HZO_LIVES]=2;hzMode=1;hzMap=5;
    hzBestW[0]=42;hzBestS[0]=123456;hzBestW[2]=19;hzFlags=0xA7;hzSave();
}
static void same_battery(const u8*before){
    assert(!memcmp(before,SRAM_BASE,sizeof SRAM_BASE));
}
static void configurations(void){
    int checked=0;
    for(int war=0;war<2;war++)for(int id=-2;id<=HZS_N+2;id++){
        reset();hzWar=war;int ok=id>=1&&id<=HZS_N&&hzScenarios[id-1].war==war;
        assert(hzScenarioApply(id)==ok);
        if(ok){const HzScenario*c=&hzScenarios[id-1];assert(c->map>=7&&c->map<=AR_N);assert(hzMode==0&&hzMap==c->map);
            for(int o=0;o<HZO_N;o++)assert(hzOpt[o]<hzNOf(o));assert(hzOpt[HZO_START]==0&&hzOpt[HZO_LIVES]<3);
            assert(c->cures==0||hzOpt[HZO_CURE]==(war?0:c->opt[HZO_CURE]));
            int total=0;for(int w=1;w<=c->waves;w++)total+=hzCount(w);assert(total>=c->cures&&c->clean<=c->waves);
            assert(!hzScenarioApply(id)&&!hzContractApply(1));
        }checked++;
    }
    for(int id=1;id<=HZS_N;id++){
        saved_settings(id);u8 before[sizeof SRAM_BASE];memcpy(before,SRAM_BASE,sizeof before);
        assert(hzScenarioApply(id));hzSave();same_battery(before);
        hzOn=1;assert(!hzRecOk());hzOn=0;hzContractRestore();
        assert(!hzScenario&&hzOpt[HZO_SPEED]==3&&hzOpt[HZO_LIVES]==2&&hzMode==1&&hzMap==5);
        hzSave();same_battery(before);
        assert(hzScenarioApply(id));hzSave();hzLoad();assert(!hzScenario&&hzMode==1&&hzMap==5&&hzOpt[HZO_SPEED]==3);same_battery(before);
        reset();hzContract=1;assert(!hzScenarioApply(id));
    }
    printf("%d cross-pack scenario ID checks, 12 save/reset configuration roundtrips and preserved adjacent bytes passed\n",checked);
}
static void exhaustive_save_flags(void){
    int cases=0;
    for(int id=1;id<=HZS_N;id++)for(int flags=0;flags<256;flags++){
        saved_settings(id);hzFlags=(u8)flags;hzMode=(u8)(flags&1);hzMap=(u8)(flags%(AR_N+1));
        for(int o=0;o<HZO_N;o++)hzOpt[o]=(u8)((flags>>(o&3))%hzNOf(o));
        hzSave();u8 before[sizeof SRAM_BASE];memcpy(before,SRAM_BASE,sizeof before);
        assert(hzScenarioApply(id));hzSave();same_battery(before);hzContractRestore();hzSave();same_battery(before);
        assert(hzFlags==flags);cases++;
    }
    for(int id=1;id<=HZS_N;id++)for(int o=0;o<HZO_N;o++)for(int v=0;v<4;v++)for(int map=0;map<=AR_N;map++)for(int mode=0;mode<2;mode++){
        saved_settings(id);if(v>=hzNOf(o))continue;hzOpt[o]=(u8)v;hzMode=(u8)mode;hzMap=(u8)map;hzSave();
        u8 before[sizeof SRAM_BASE];memcpy(before,SRAM_BASE,sizeof before);
        assert(hzScenarioApply(id));hzSave();same_battery(before);hzLoad();same_battery(before);
        assert(hzOpt[o]==v&&hzMode==mode&&hzMap==map&&!hzScenario);cases++;
    }
    printf("%d all-flag, every legal mutator, map, mode and scenario save/checksum roundtrips passed\n",cases);
}
static void legacy_and_replay(void){
    for(int war=0;war<2;war++)for(int endless=0;endless<2;endless++){
        reset();hzWar=(u8)war;hzMode=(u8)endless;hzFlags=0xFC;assert(hzStartRun());
        for(int w=1;w<=100;w++){
            hzWave=(u16)w;hzBegin();hzClear();
            if(w<100){assert(hzOn&&hzLastCleared==w);hzNextWave();}
        }
        int m=endless+2*war;
        assert(hzBestW[m]==100&&hzBestS[m]>0&&!hzRScenario&&!hzRContract);
        if(endless){assert(hzOn==2&&hzFlags==0xFC);hzNextWave();assert(hzWave==101);hzEnd(3);}
        else assert(!hzOn&&hzRes==1&&hzFlags==(0xFC|(war?2:1)));
    }
    reset();
    for(int run=0;run<24;run++){
        int id=run%12+1;hzWar=hzScenarios[id-1].war;assert(hzScenarioApply(id));assert(hzStartRun());
        const HzScenario*c=&hzScenarios[id-1];hzWave=c->waves;hzCures=c->cures;hzClean=c->clean;hzBegin();hzClear();
        assert(hzRScenario==id&&hzRes==1&&!hzScenario&&!hzOn);
        hzWar^=1;assert(!hzScenarioApply(id));hzWar^=1;
    }
    puts("two 100-wave finishes, two endless continuations and 24 cross-pack replay/result transitions passed");
}
static void starts_and_cancel(void){
    int checked=0;
    for(int id=1;id<=HZS_N;id++)for(int fail=0;fail<8;fail++){
        saved_settings(id);assert(hzScenarioApply(id));exP=1;
        if(fail==1)havePacks=0;if(fail==2)donePack=0;if(fail==3)stage=AG_TEEN-1;
        if(fail==4)curFl=1;if(fail==5)hhN=HH_MAX;if(fail==6)visitorReady=0;
        menuChoices[0]=fail==7?1:0;menuN=1;
        int ok=hzStartRun();assert(ok==(fail==0));
        if(ok){assert(!exP&&quitCalls==1&&hzOn==1&&hzScenario==id&&exModal==4&&hzWave==1&&hzLastCleared==0);hzReset();}
        else {assert(exP==1&&!quitCalls&&!hzOn);hzContractRestore();}
        assert(!hzScenario&&hzMode==1&&hzMap==5&&hzOpt[HZO_SPEED]==3);checked++;
    }
    for(int war=0;war<2;war++)for(int which=0;which<6;which++){
        reset();hzWar=war;menuChoices[0]=which;menuChoices[1]=0;menuChoices[2]=1;menuChoices[3]=6;menuN=4;
        assert(hzScenarioPick()==1+which+6*war&&menuI==4&&!hzScenario&&!hzOn);
        reset();hzWar=war;menuChoices[0]=which;menuChoices[1]=7;menuN=2;assert(!hzScenarioPick()&&!hzScenario);
    }
    printf("%d actual start/gate/abandon-failure routes and 24 review/start/back menu routes passed\n",checked);
}
static void setup_controls(void){
    for(int id=1;id<=HZS_N;id++){
        reset();hzWar=hzScenarios[id-1].war;keyPulseAt=2;keyPulse=K_L;
        menuChoices[0]=(id-1)%6;menuChoices[1]=6;menuN=2;
        assert(hzSetup()==1&&hzScenario==id&&hzOn&&menuI==2);
        hzEnd(3);assert(!hzScenario&&!hzOn);
        reset();hzWar=hzScenarios[id-1].war;keyPulseAt=2;keyPulse=K_L;keySecondAt=5;keySecond=K_B;
        menuChoices[0]=(id-1)%6;menuChoices[1]=7;menuN=2;
        assert(hzSetup()==0&&!hzScenario&&!hzOn&&menuI==2);
    }
    for(int id=1;id<=HZC_N;id++){
        reset();keyPulseAt=2;keyPulse=K_R;menuChoices[0]=id-1;menuChoices[1]=0;menuN=2;
        assert(hzSetup()==1&&hzContract==id&&hzOn&&!hzScenario);hzEnd(3);
    }
    puts("24 actual L setup launch/back routes and all six retained R contract launches passed");
}
static void team_disclosure(void){
    int checked=0;
    for(int id=1;id<=HZS_N;id++)for(int family=1;family<HH_MAX;family++)for(int visitors=1;visitors<=TW_N;visitors++){
        reset();hhN=family;visitorReady=visitors;hzWar=hzScenarios[id-1].war;
        const HzScenario*c=&hzScenarios[id-1];
        int requested=hzWar?(c->opt[HZO_NEEDS]==0?3:c->opt[HZO_NEEDS]==1?2:0):(c->opt[HZO_NEEDS]>=2?c->opt[HZO_NEEDS]-1:0);
        int room=HH_MAX-family-1;if(room>requested)room=requested;
        menuChoices[0]=(id-1)%6;menuChoices[1]=7;menuN=2;assert(!hzScenarioPick());
        char expected[80];snprintf(expected,sizeof expected,"TEAM ROOM %d OF %d  SUBJECT TO VISITORS",room,requested);assert(!strcmp(reviewTeam,expected));
        assert(hzScenarioApply(id)&&hzStartRun());int actual=HH_MAX-family;if(actual>visitors)actual=visitors;actual--;if(actual>room)actual=room;
        assert(hzSquadN()==actual);hzIntroCard();
        snprintf(expected,sizeof expected,"  TEAM %d",actual);assert(strstr(introTeam,expected));hzEnd(3);checked++;
    }
    printf("%d household/visitor-capacity cases disclose requested room and actual baked team count\n",checked);
}
static void complete_runs(void){
    int waves=0,results=0;
    for(int id=1;id<=HZS_N;id++)for(int ending=0;ending<7;ending++){
        saved_settings(id);u8 before[sizeof SRAM_BASE];memcpy(before,SRAM_BASE,sizeof before);
        assert(hzScenarioApply(id));assert(hzStartRun());const HzScenario*c=&hzScenarios[id-1];
        hzIntroCard();assert(draws>0);arOn=c->map;arPend=0;simMin=999;
        for(int w=1;w<=c->waves;w++){
            hzWave=w;hzPhase=0;hzBegin();assert(hzPhase==1&&hzSpawnLeft>0&&hzSpawnLeft<=48);
            int bosses=hzBossLeft;int enemy=hzPick();if(bosses)assert(enemy==XH_BOSS);
            hzCures=(u16)(ending==1&&c->cures?c->cures-1:c->cures);
            hzBites=(u8)(ending==2?1:ending==3&&w%2?1:0);
            if(ending==4)hzLosses=1;
            if(ending==5&&hzWar)hzFallen=1;
            if(ending==6&&w==c->waves){hzEnd(3);break;}
            hzClear();waves++;
            if(w<c->waves){assert(hzOn&&hzLastCleared==w&&hzPhase==2);u32 score=hzScore;u8 clean=hzClean;hzClear();assert(hzScore==score&&hzClean==clean);hzNextWave();}
        }
        int missed=(ending==1&&c->cures)||(ending==2&&c->clean);
        assert(hzRes==(ending==6?3:missed?5:1));assert(!hzOn&&!hzScenario&&hzRScenario==id&&hzRContract==0&&exModal==6);
        int a=hzRes==1&&!hzLosses&&hzClean*2>=c->waves&&(!hzWar||!hzFallen);
        assert(hzRGrade==(hzRes==1?(a?2:1):0));same_battery(before);
        assert(hzMode==1&&hzMap==5&&hzOpt[HZO_SPEED]==3&&hzOpt[HZO_LIVES]==2&&arPend==1&&simMin==321);
        keyReads=0;keyPulseAt=35;draws=0;hzResultCard();assert(draws>0);results++;
    }
    printf("%d actual finite waves, %d complete/failure/abandon results, objective enforcement, grades and duplicate-clear guards passed\n",waves,results);
}
static void terminal_routes(void){
    for(int id=1;id<=HZS_N;id++)for(int route=0;route<4;route++){
        saved_settings(id);u8 before[sizeof SRAM_BASE];memcpy(before,SRAM_BASE,sizeof before);
        assert(hzScenarioApply(id)&&hzStartRun());arOn=hzMap;arPend=0;simMin=999;hzPhase=1;hzLastCleared=2;
        if(route==0){hzLives=1;hzFunOut();assert(hzRes==0);}
        if(route==1){nbOk=1;nbT.cur=hzLot+1;hzTick();assert(hzRes==2);}
        if(route==2){hzEnd(3);assert(hzRes==3);}
        if(route==3){hzPendingAge=1199;exHPend[0]=XH_BORE;twOn[0]=0;hzTick();assert(hzRes==4);}
        assert(!hzOn&&!hzScenario&&hzRScenario==id&&hzRGrade==0&&arPend==1&&simMin==321&&exModal==6);
        assert(hzMode==1&&hzMap==5&&hzOpt[HZO_SPEED]==3);same_battery(before);
        for(int k=0;k<TW_N;k++)assert(!exHPend[k]&&!twOn[k]);
    }
    puts("48 death, lot-leave, abandon and blocked-route exits restore setup, clock and pending home map without record credit");
}
static void roster_and_hud(void){
    int checked=0;
    for(int id=1;id<=HZS_N;id++){
        reset();hzWar=hzScenarios[id-1].war;assert(hzScenarioApply(id));hzOn=1;
        const HzScenario*c=&hzScenarios[id-1];
        for(int w=1;w<=c->waves;w++)for(int r=0;r<256;r++){
            hzWave=w;hzBossLeft=0;randomByte=(unsigned)r;int k=hzPick();assert(k>=XH_BORE&&k<XH_N);
            if(hzWar)assert(k==XH_BORE||k==XH_SPRINT||k==XH_BRUTE);
            if(c->theme&&w>=2&&(w&1)==0&&r<128)assert(k==c->theme);checked++;
        }
        for(int w=0;w<=c->waves+1;w++)for(int n=0;n<=c->cures+c->clean+1;n++)for(int width=1;width<=76;width++){
            hzLastCleared=(u16)w;hzCures=(u16)n;hzClean=(u8)n;unsigned key=0;const char*t=hzHudGoal(width,&key);
            if(t)assert(tw(t,1)<=width&&strlen(t)<28);assert(key);
        }
        hzCures=0;assert(hzCureAssist()==(c->cures>0||(!hzWar&&hzOpt[HZO_CURE]==1)));
        hzCures=c->cures;assert(hzCureAssist()==(!hzWar&&hzOpt[HZO_CURE]==1));
    }
    reset();hzOn=1;hzBites=0;for(int i=0;i<300;i++)hzBiteTaken();assert(hzBites==255);
    hzLives=255;for(int i=0;i<300;i++)hzFunOut();assert(hzLosses==255);
    printf("%d scenario enemy-mix samples, bounded live-goal formatting, cure/surrender assistance and saturated counters passed\n",checked);
}
int main(void){configurations();exhaustive_save_flags();starts_and_cancel();setup_controls();team_disclosure();complete_runs();legacy_and_replay();terminal_routes();roster_and_hud();return 0;}
'''

with tempfile.TemporaryDirectory(prefix='bore-horde-operations-') as td:
    src = Path(td) / 'operations.c'
    exe = Path(td) / 'operations'
    src.write_text(prefix + font + strings + ar_names + '#include "horde.h"\n' + cases)
    flags = shlex.split(os.environ.get('BORE_HOST_SANITIZER_FLAGS', ''))
    subprocess.run([os.environ.get('CC', 'cc'), '-std=c11', '-O1', '-g',
                    '-Werror=implicit-function-declaration', '-fsanitize=address,undefined',
                    '-fno-sanitize-recover=all', *flags, '-I', str(ROOT/'source'),
                    str(src), '-o', str(exe)], check=True)
    env = os.environ.copy()
    env['ASAN_OPTIONS'] = 'detect_leaks=0'
    subprocess.run([str(exe)], check=True, env=env)
