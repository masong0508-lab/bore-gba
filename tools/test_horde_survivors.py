#!/usr/bin/env python3
"""Run production Horde assistance, hostile timing, and friendly-loss routes."""
from pathlib import Path
import os
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
H = (ROOT / 'source/horde.h').read_text()
E = (ROOT / 'source/expand.h').read_text()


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
#include <string.h>
typedef uint8_t u8;typedef uint16_t u16;typedef uint32_t u32;typedef int32_t s32;
#define HH_MAX 7
#define TW_N 6
#define TW_V(k) (HH_MAX-1-(k))
#define GU0 10
#define RU_N 16
#define HP_MAX 100
#define EX_BITE 300
#define XPF
enum {HA_IDLE,HA_WALK,HA_SOC};
enum {IC_STAR,IC_SAD,IC_SKULL,IC_ANGRY,M_WANT,SFX_STICK,SFX_CRY,SFX_HIT,V_lost_the_fight};
enum {QE_SOC,QE_KO,QE_ZCURE,QE_ZERO};
enum {SC_SORRY,SC_HUG,SC_HIGH5,SC_COMPL,SC_PASS,SC_JOKE,SC_TRICK,SC_TALK,SC_SHOVE};
#define SA_MEAN 1
static struct {int fl;}socT[16];
typedef struct {int uid,act,t,hp,bub,bubT,hd,pi,pn,gok; s32 fx,fy; char name[12];}HhSim;
static HhSim hhM[HH_MAX];
static signed char relD[RU_N][RU_N],relL[RU_N][RU_N];
static u8 hzOn,hzWar,hzContract,hzScenario,hzOpt[14],exHT[TW_N],exAlly[TW_N],exHDie[TW_N],exHDz[TW_N];
static u8 exHN[TW_N],exHHp[TW_N],exHW[TW_N],exHA[TW_N],exAKills[TW_N],exAHit[TW_N],exHVar[TW_N];
static u8 exHS[TW_N],exHTx[TW_N],exHTy[TW_N],exHR[TW_N],exHScr[TW_N],hzOrder;
static u16 exHPc[TW_N],exHAr[TW_N],hzCures,hzWave,hzPerks,hzFallen,hzRecruitT;
static short twWait[TW_N];
static char hzFallenNm[6][12],exB[80];
static int hhPUid,lnoteT,lfr,curFl,ldead,simAct,hhGX,hhGY,fgFoeT,fgFoe,fgMode;
static s32 lfx,lfy;
static const char*lnote;
static int kills,cures,bursts,restores,untints,counts,infCures,speedCalls,bites,groans;
static char*simCat(char*d,const char*s){while(*s)*d++=*s++;*d=0;return d;}
static int clampR(int n){return n<-100?-100:n>100?100:n;}
static int uGuest(int u){return u>=GU0&&u<GU0+TW_N;}
static void hhSay(int u,int ic,const char*s){(void)u;(void)ic;(void)s;}
static void stQEvent(int e,int n){(void)e;(void)n;}
static void moodEvent(int e){(void)e;}
static void voxSay(int u,int s){(void)u;(void)s;}
static void sfxPlay(int s){(void)s;}
static void simMoneyAdd(int n){(void)n;}
static void fightHit(int a,int b){(void)a;(void)b;}
static u8 rnd8(void){return 0;}
static void exBurst(int k){(void)k;bursts++;}
static void exRestorePal(int k){(void)k;restores++;}
static void exUntint(int k){exHT[k]=0;untints++;}
static void exCountUp(int k){(void)k;counts++;}
static void hzKillScore(int k,int c){(void)k;if(c){cures++;if(hzCures<65535)hzCures++;}else kills++;}
static void hzInfCure(void){infCures++;}
static int hzSquadN(void){return 0;}
static int hzScreamCall(void){return 0;}
static int exHDetour(HhSim*s,s32 x,s32 y){(void)s;(void)x;(void)y;return 0;}
static void exHSupport(int k,HhSim*s,int kind,s32 tx,s32 ty,int d2){(void)k;(void)s;(void)kind;(void)tx;(void)ty;(void)d2;}
static void exGroan(int u){(void)u;groans++;}
static int exAllyStay(int k,int*p){(void)k;(void)p;return 1;}
static void exHGone(int k){exHT[k]=0;}
static int exFoeAlly(int k,const HhSim*s,s32*x,s32*y){(void)k;(void)s;(void)x;(void)y;return -1;}
static int prIn(void){return 0;}
static void exHMove(int k,HhSim*s){(void)k;(void)s;}
static int exHNudge(int k,HhSim*s,s32 x,s32 y){(void)k;(void)s;(void)x;(void)y;return 0;}
static int hhPlan(HhSim*s,int n){(void)s;(void)n;return 0;}
static void exFaceTo(HhSim*s,s32 x,s32 y){(void)s;(void)x;(void)y;}
static int wallClear(s32 x,s32 y,s32 a,s32 b){(void)x;(void)y;(void)a;(void)b;return 1;}
static void exBite(int k,HhSim*s){(void)k;(void)s;bites++;}
static int fgOk(void){return 1;}
static void socDo(int a,int b,int c){(void)a;(void)b;(void)c;}
'''
defs = re.search(r'^enum \{ HZO_DENS[^\n]*', H, re.M).group() + '\n'
defs += re.search(r'^enum \{ HZP_SKIN[^\n]*', H, re.M).group() + '\n'
defs += re.search(r'^enum \{ XH_NONE[^\n]*', E, re.M).group() + '\n'
defs += '#define HZC_N 6\n'
start = H.index('typedef struct { const char*name,*rules;')
defs += H[start:H.index('\n};', start) + 3] + '\n'
defs += H[H.index('#define HZS_N'):H.index('static u8 hzContract,')] + '\n'
for name in ('exHSpd', 'exHStg', 'exHCdT', 'exHArmT', 'exHNeed', 'exARankNm'):
    defs += re.search(r'^static const [^\n]*\b' + name + r'\[[^\n]*', E, re.M).group() + '\n'
body = fn(H, 'hzSpeedPct').replace('{', '{speedCalls++;', 1)
body += fn(H, 'hzToughPct') + fn(H, 'hzCureRule') + fn(H, 'hzScenarioValid')
# Keeping the pre-fix source executable makes the failure demonstrable: the
# old ally routine ignores the policy and fails the first behavior assertion.
if re.search(r'^static int hzCureAssist\(', H, re.M):
    body += fn(H, 'hzCureAssist')
for name in ('exBz', 'exARank', 'exHStats', 'exAllyKill', 'exAllyFall', 'exCure', 'exSoc', 'exKO', 'exHStay'):
    body += fn(E, name)
cases = r'''
static void reset(void){
    memset(hzOpt,0,sizeof hzOpt);memset(hhM,0,sizeof hhM);memset(exHT,0,sizeof exHT);
    memset(exAlly,0,sizeof exAlly);memset(exHDie,0,sizeof exHDie);memset(exHDz,0,sizeof exHDz);
    memset(exHN,0,sizeof exHN);memset(exHHp,0,sizeof exHHp);memset(exHW,0,sizeof exHW);
    memset(exHA,0,sizeof exHA);memset(exAKills,0,sizeof exAKills);memset(exAHit,0,sizeof exAHit);
    memset(exHVar,0,sizeof exHVar);memset(exHS,0,sizeof exHS);memset(exHR,0,sizeof exHR);
    memset(exHScr,0,sizeof exHScr);memset(twWait,0,sizeof twWait);
    hzOn=1;hzWar=hzContract=hzScenario=0;hzCures=hzFallen=hzRecruitT=hzPerks=0;hzWave=1;
    hzOpt[HZO_SPEED]=hzOpt[HZO_TOUGH]=1;hhPUid=0;
    kills=cures=bursts=restores=untints=counts=infCures=speedCalls=bites=groans=0;
    lnote=0;lnoteT=lfr=curFl=ldead=simAct=fgFoeT=0;lfx=lfy=0;
    for(int k=0;k<TW_N;k++){HhSim*s=&hhM[TW_V(k)];s->uid=GU0+k;s->hp=30;strcpy(s->name,"BUDDY");}
}
static void survivor(int kind){
    exAlly[0]=1;exHT[0]=XH_SOLD;exAKills[0]=2;
    exHT[1]=kind;exHN[1]=exHNeed[kind];exHW[1]=1;exHA[1]=10;
}
static void assistance(void){
    const int family[]={XH_BORE,XH_SPRINT,XH_BRUTE,XH_BOSS,XH_SCREAM,XH_BLOAT};int tested=0;
    for(unsigned i=0;i<sizeof family/sizeof *family;i++){
        reset();hzOpt[HZO_CURE]=1;survivor(family[i]);exAllyKill(0,1);
        assert(!kills&&!cures&&!bursts&&!restores);
        assert(exHDz[1]==110&&!exHDie[1]&&exAKills[0]==2&&!exHW[1]&&!exHA[1]);
        assert(hhM[TW_V(1)].act==HA_SOC&&exHHp[1]==30&&strstr(lnote,"CURE"));
        exSoc(hhPUid,GU0+1,SC_JOKE,1);
        if(exHNeed[family[i]]>2){assert(!cures&&exHN[1]==exHNeed[family[i]]-2);exSoc(hhPUid,GU0+1,SC_HUG,1);}
        assert(cures==1&&!kills&&exHDie[1]==36&&!exHDz[1]&&infCures==1);tested++;
    }
    for(int id=1;id<=HZC_N;id++)for(int done=0;done<2;done++){
        reset();hzContract=id;const HzContract*c=&hzContracts[id-1];
        hzOpt[HZO_CURE]=c->win;hzCures=done?c->cures:c->cures?c->cures-1:0;
        survivor(XH_BLOAT);exAllyKill(0,1);
        int help=c->win==1||(c->cures&&!done);
        assert(kills==!help&&exHDie[1]==(help?0:44)&&exHDz[1]==(help?110:0));
        assert(exAKills[0]==(help?2:3));tested++;
    }
    /* The final required cure changes what the next survivor knockout does. */
    reset();hzContract=5;hzCures=9;survivor(XH_BRUTE);exAllyKill(0,1);
    exSoc(hhPUid,GU0+1,SC_HIGH5,1);assert(hzCures==10);
    exHT[2]=XH_BORE;exAllyKill(0,2);assert(kills==1&&cures==1&&exHDie[2]==44);
    for(int war=0;war<2;war++)for(int rule=0;rule<3;rule++){
        reset();hzWar=war;hzOpt[HZO_CURE]=rule;survivor(war?XH_SOLD:XH_BORE);exAllyKill(0,1);
        assert(kills==(war||rule!=1));tested++;
    }
    for(int id=7;id<=255;id++){
        reset();hzContract=id;survivor(XH_BORE);exAllyKill(0,1);assert(kills==1);
    }
    printf("%d survivor/cure-policy routes, cure-target crossing and invalid contract IDs passed\n",tested);
}
static void friendly_loss(void){
    for(int war=0;war<2;war++){
        reset();hzWar=war;exAlly[0]=1;exHT[0]=XH_SOLD;hhM[TW_V(0)].hp=1;
        exSoc(hhPUid,GU0,SC_HUG,1);assert(!kills&&!cures&&!exHDie[0]&&!restores);
        exKO(GU0);assert(hzFallen==1&&hzRecruitT==150&&exHDie[0]==50);
        assert(!kills&&!cures&&!counts&&!untints);exKO(GU0);assert(hzFallen==1);
    }
    for(int hp=49;hp<=50;hp++){
        reset();hzWar=1;exHT[1]=XH_SOLD;hhM[TW_V(1)].hp=hp;
        exSoc(hhPUid,GU0+1,SC_SORRY,1);assert(cures==(hp<50));assert(!kills);
        exSoc(hhPUid,GU0+1,SC_SORRY,1);assert(cures==(hp<50));
    }
    reset();hzWar=1;hzOpt[HZO_CURE]=1;exHT[1]=XH_SOLD;
    exSoc(hhPUid,GU0+1,SC_HUG,1);assert(!cures);exKO(GU0+1);assert(kills==1);
    reset();exHT[1]=XH_BORE;exKO(GU0+1);assert(kills==1);
    reset();hzOn=0;exHT[1]=XH_BORE;exKO(GU0+1);assert(!kills&&exHDz[1]==150);
    puts("Horde/Front Line ally surrender guards, friendly loss, repeat-KO and original enemy/mission routes passed");
}
static int original_delay(int kind,int war,int speed,int variant){
    int n=exHCdT[kind];n=n*100/(speed<60?60:speed);
    if(war)n=variant==XH_SPRINT?n*65/100:variant==XH_BRUTE?n*115/100:variant==XH_BOSS?n*80/100:n;
    return n;
}
static void timing(void){
    int checked=0;reset();
    const int variants[]={XH_BORE,XH_SPRINT,XH_BRUTE,XH_BOSS};
    for(int w=1;w<=9999;w++)for(int pace=0;pace<4;pace++)for(int slow=0;slow<2;slow++){
        hzWave=w;hzOpt[HZO_SPEED]=pace;hzPerks=slow?1u<<HZP_SLOW:0;
        int speed=hzSpeedPct();
        for(int kind=XH_BORE;kind<XH_N;kind++){
            hzWar=0;exHStats(0,kind);
            assert(exAHit[0]==original_delay(kind,0,speed,0)&&exAHit[0]>16&&exAHit[0]<255);checked++;
        }
        hzWar=1;
        for(unsigned v=0;v<sizeof variants/sizeof *variants;v++){
            exHVar[0]=variants[v];exHStats(0,XH_SOLD);
            assert(exAHit[0]==original_delay(XH_SOLD,1,speed,variants[v]));checked++;
        }
    }
    reset();hzOn=0;for(int kind=XH_BORE;kind<XH_N;kind++){exHStats(0,kind);assert(exAHit[0]==exHCdT[kind]);}
    reset();exAlly[0]=1;exAHit[0]=99;exHStats(0,XH_SOLD);assert(!exAHit[0]);
    reset();exHT[0]=XH_BORE;exHStats(0,XH_BORE);HhSim*s=&hhM[TW_V(0)];
    s->fx=256;exHHp[0]=s->hp;int delay=exAHit[0];speedCalls=0;
    for(int tick=0;tick<10000;tick++){int planned=0;assert(exHStay(0,&planned));}
    assert(bites==10000/delay&&speedCalls==0&&groans==10000/delay+((10000%delay)>=delay-16));
    printf("%d exact wave/mutator/rank cooldown cases; 10,000 real hostile updates made zero speed recalculations with identical bite/wind-up cadence\n",checked);
}
static void baseline(void){
    reset();hzOpt[HZO_CURE]=1;survivor(XH_BORE);exAllyKill(0,1);
    printf("FUN ONLY survivor: kills=%d dazed=%d removed=%d\n",kills,exHDz[1],exHDie[1]);
    reset();hzWar=1;exAlly[0]=1;exHT[0]=XH_SOLD;hhM[TW_V(0)].hp=1;
    exSoc(hhPUid,GU0,SC_HUG,1);printf("Allied surrender: cures=%d removed=%d\n",cures,exHDie[0]);
    reset();hzWar=1;exAlly[0]=1;exHT[0]=XH_SOLD;exKO(GU0);
    printf("Allied KO: kills=%d fallen=%d\n",kills,hzFallen);
    reset();exHT[0]=XH_BORE;exHStats(0,XH_BORE);hhM[TW_V(0)].fx=256;exHHp[0]=30;speedCalls=0;
    for(int tick=0;tick<10000;tick++){int planned=0;exHStay(0,&planned);}
    printf("10,000 hostile updates: speed recalculations=%d bites=%d groans=%d\n",speedCalls,bites,groans);
}
int main(int argc,char**argv){
    if(argc>1&&!strcmp(argv[1],"--observe")){baseline();return 0;}
    assistance();friendly_loss();timing();return 0;
}
'''

with tempfile.TemporaryDirectory() as directory:
    source = Path(directory) / 'horde_survivors.c'
    executable = Path(directory) / 'horde_survivors'
    source.write_text(prefix + defs + body + cases)
    subprocess.run([os.environ.get('CC', 'cc'), '-std=c11', '-O2',
                    '-Werror=implicit-function-declaration', '-fsanitize=undefined',
                    '-fno-sanitize-recover=undefined', str(source), '-o', str(executable)], check=True)
    import sys
    subprocess.run([str(executable), *sys.argv[1:]], check=True)
