#!/usr/bin/env python3
"""Execute production combat AI, wall geometry, detours and support moves.

The fixture substitutes world storage, input-independent actor movement and
sound/UI sinks. It keeps the actual planner, collision geometry, AI updates,
support attacks, knockout/cure handling and scenario assistance policy.
--expand FILE runs the same behavioral checks on a prior expand.h.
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
parser.add_argument('--expand', type=Path, default=ROOT / 'source/expand.h')
args = parser.parse_args()
E = args.expand.read_text()
H = (ROOT / 'source/horde.h').read_text()
MAIN = (ROOT / 'source/main.c').read_text()
HOUSE = (ROOT / 'source/house.h').read_text()


def fn(source, name):
    match = re.search(r'^(?:XPF )?static (?:inline )?[^()\n]*\b' + name +
                      r'\([^()\n]*\)\s*\{', source, re.M)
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
#define MOOD_ONE 256
#define EX_BITE 300
#define MW 40
#define MH 40
#define HH_PATH 96
#define EWRAM_BSS
#define XPF
enum {HA_IDLE,HA_WALK,HA_SOC};
enum {IC_STAR,IC_SAD,IC_SKULL,IC_ANGRY,M_WANT,SFX_STICK,SFX_CRY,SFX_HIT,SFX_GASP,V_lost_the_fight};
enum {QE_SOC,QE_KO,QE_ZCURE,QE_ZERO};
enum {SC_SORRY,SC_HUG,SC_HIGH5,SC_COMPL,SC_PASS,SC_JOKE,SC_TRICK,SC_TALK,SC_SHOVE};
#define SA_MEAN 1
static struct {int fl;}socT[16];
typedef struct {int uid,act,t,hp,bub,bubT,hd,pi,pn,gok; s32 fx,fy; u8 path[HH_PATH];char name[12];}HhSim;
static HhSim hhM[HH_MAX];
static signed char relD[RU_N][RU_N],relL[RU_N][RU_N];
static u8 hzOn,hzWar,hzContract,hzScenario,hzOpt[14],exHT[TW_N],exAlly[TW_N],exHDie[TW_N],exHDz[TW_N];
static u8 exHN[TW_N],exHHp[TW_N],exHW[TW_N],exHA[TW_N],exAKills[TW_N],exAHit[TW_N],exHVar[TW_N];
static u8 exHS[TW_N],exHTx[TW_N],exHTy[TW_N],exHR[TW_N],exHScr[TW_N],hzOrder,hzHoldX,hzHoldY;
static u8 twOn[TW_N];
static u16 exHPc[TW_N],exHAr[TW_N],hzCures,hzWave,hzPerks,hzFallen,hzRecruitT;
static short twWait[TW_N];
static char hzFallenNm[6][12],exB[80];
static int hhPUid,lnoteT,lfr,curFl,ldead,simAct,hhGX,hhGY,fgFoeT,fgFoe,fgMode,fgMul,moodFun,lstun;
static s32 lfx,lfy;
static const char*lnote;
static int kills,cures,restores,counts,infCures,bites,groans,plans,detours,moves,hits,calls,fallCalls,damageTicks;
static int allowCall,lifeRemains,forceWall,squadCount;
static u16 hhDist[MW*MH],hhQ[MW*MH];
static u8 hhWm[MW*MH];
static char lifeMap[MH][MW];
static const signed char hhDx[4]={1,0,-1,0},hhDy[4]={0,1,0,-1};
static char*simCat(char*d,const char*s){while(*s)*d++=*s++;*d=0;return d;}
static int clampR(int n){return n<-100?-100:n>100?100:n;}
static int uGuest(int u){return u>=GU0&&u<GU0+TW_N;}
static int moodClamp(int n){return n<0?0:n>100*MOOD_ONE?100*MOOD_ONE:n;}
static void hhSay(int u,int ic,const char*s){(void)u;(void)ic;(void)s;}
static void stQEvent(int e,int n){(void)e;(void)n;}
static void moodEvent(int e){(void)e;}
static void voxSay(int u,int s){(void)u;(void)s;}
static void sfxPlay(int s){(void)s;}
static void simMoneyAdd(int n){(void)n;}
static void fightHit(int a,int b){(void)a;(void)b;hits++;}
static u8 rnd8(void){return 0;}
static void exRestorePal(int k){(void)k;restores++;}
static void exUntint(int k){exHT[k]=0;}
static void exCountUp(int k){(void)k;counts++;}
static void hzKillScore(int k,int c){(void)k;if(c){cures++;if(hzCures<65535)hzCures++;}else kills++;}
static void hzInfCure(void){infCures++;}
static int hzSquadN(void){return squadCount;}
static int hzScreamCall(void){calls++;return allowCall;}
static void exGroan(int u){(void)u;groans++;}
static void exHGone(int k){exHT[k]=0;}
static int prIn(void){return 0;}
static void exHMove(int k,HhSim*s){
    (void)k;moves++;
    if(s->pi<s->pn){int d=s->path[s->pi++];s->fx=((s->fx>>8)+hhDx[d])*256+128;s->fy=((s->fy>>8)+hhDy[d])*256+128;}
}
static int exHNudge(int k,HhSim*s,s32 x,s32 y){(void)k;(void)s;(void)x;(void)y;return 0;}
static int hhPlan(HhSim*s,int n){(void)s;(void)n;plans++;return 1;}
static void exFaceTo(HhSim*s,s32 x,s32 y){(void)s;(void)x;(void)y;}
static void exBite(int k,HhSim*s){(void)k;(void)s;bites++;}
static int fgOk(void){return 1;}
static void socDo(int a,int b,int c){(void)a;(void)b;(void)c;}
static int wallTall(char c){return c=='#'||c=='w';}
static int isWallCh(char c){return c=='#'||c=='w';}
static int hhWalk(int x,int y){return (unsigned)x<MW&&(unsigned)y<MH&&!wallTall(lifeMap[y][x]);}
static int hhOut(HhSim*s){(void)s;return 0;}
static void hzBiteTaken(void){damageTicks++;}
static void hzFunOut(void){
    fallCalls++;if(lifeRemains)moodFun=60*MOOD_ONE;
    else {hzOn=0;memset(exHT,0,sizeof exHT);memset(exAlly,0,sizeof exAlly);}
}
'''
defs = ''.join(re.search(pattern, source, re.M).group() + '\n' for source, pattern in (
    (H, r'^enum \{ HZO_DENS[^\n]*'),
    (H, r'^enum \{ HZP_SKIN[^\n]*'),
    (E, r'^enum \{ XH_NONE[^\n]*')))
defs += '#define HZC_N 6\n'
start = H.index('typedef struct { const char*name,*rules;')
defs += H[start:H.index('\n};', start) + 3] + '\n'
defs += H[H.index('#define HZS_N'):H.index('static u8 hzContract,')] + '\n'
for name in ('exHStg', 'exHNeed', 'exARankNm'):
    defs += re.search(r'^static const [^\n]*\b' + name + r'\[[^\n]*', E, re.M).group() + '\n'
body = fn(MAIN, 'segArm') + fn(MAIN, 'wallClear')
body = body.replace('static int wallClear(', 'static int realWallClear(')
body += 'static int wallClear(s32 a,s32 b,s32 c,s32 d){return forceWall?0:realWallClear(a,b,c,d);}\n'
body += fn(HOUSE, 'hhWalkM')
body += fn(H, 'hzCureRule') + fn(H, 'hzScenarioValid') + fn(H, 'hzCureAssist')
body += fn(E, 'exBz') + fn(E, 'exARank')
if re.search(r'^static int exHDetour\(', E, re.M):
    body += fn(E, 'exHDetour').replace('{', '{detours++;', 1)
else:
    body += 'static int exHDetour(HhSim*s,s32 tx,s32 ty){(void)s;(void)tx;(void)ty;return 0;}\n'
if re.search(r'^static void exHSupport\(', E, re.M):
    body += fn(E, 'exHSupport')
else:
    body += 'static void exHSupport(int k,HhSim*s,int t,s32 x,s32 y,int d){(void)k;(void)s;(void)t;(void)x;(void)y;(void)d;}\n'
for name in ('exBurst', 'exAllyKill', 'exAllyFall', 'exFoeAlly', 'exAllyStay', 'exHStay', 'exCure', 'exSoc', 'exKO'):
    body += fn(E, name)

cases = r'''
static void reset(void){
    memset(hzOpt,0,sizeof hzOpt);memset(hhM,0,sizeof hhM);memset(exHT,0,sizeof exHT);
    memset(exAlly,0,sizeof exAlly);memset(exHDie,0,sizeof exHDie);memset(exHDz,0,sizeof exHDz);
    memset(exHN,0,sizeof exHN);memset(exHHp,HP_MAX,sizeof exHHp);memset(exHW,0,sizeof exHW);
    memset(exHA,0,sizeof exHA);memset(exAKills,0,sizeof exAKills);memset(exAHit,60,sizeof exAHit);
    memset(exHVar,0,sizeof exHVar);memset(exHS,0,sizeof exHS);memset(exHR,0,sizeof exHR);
    memset(exHTx,0,sizeof exHTx);memset(exHTy,0,sizeof exHTy);
    memset(exHScr,0,sizeof exHScr);memset(twWait,0,sizeof twWait);memset(twOn,0,sizeof twOn);
    memset(lifeMap,'.',sizeof lifeMap);memset(hhWm,0,sizeof hhWm);
    hzOn=1;hzWar=hzContract=hzScenario=0;hzCures=hzFallen=hzRecruitT=hzPerks=0;hzWave=1;
    hhPUid=0;hzOrder=hzHoldX=hzHoldY=0;
    kills=cures=restores=counts=infCures=bites=groans=plans=detours=moves=hits=calls=fallCalls=damageTicks=0;
    lnote=0;lnoteT=lfr=curFl=ldead=simAct=fgFoeT=fgMul=lstun=0;lfx=lfy=0;
    allowCall=lifeRemains=1;forceWall=squadCount=0;moodFun=100*MOOD_ONE;
    for(int k=0;k<TW_N;k++){HhSim*s=&hhM[TW_V(k)];s->uid=GU0+k;s->hp=HP_MAX;strcpy(s->name,"BUDDY");}
}
static HhSim* actor(int k,int kind,int x,int y){
    exHT[k]=kind;twOn[k]=1;HhSim*s=&hhM[TW_V(k)];s->fx=x;s->fy=y;exHN[k]=exHNeed[kind];return s;
}
static void wall_fixture(void){
    for(int y=7;y<=13;y++)lifeMap[y][11]='#';
    lfx=12*256+16;lfy=10*256+128;
}
static int reference(HhSim*s,s32 tx,s32 ty){
    int dist[MW*MH],q[MW*MH],head=0,tail=0;
    for(int p=0;p<MW*MH;p++)dist[p]=-1;
    int sx=s->fx>>8,sy=s->fy>>8,start=sy*MW+sx,target=(ty>>8)*MW+(tx>>8);
    if(!hhWalk(sx,sy))return 0;
    q[tail++]=start;dist[start]=0;
    while(head<tail){int p=q[head++],x=p%MW,y=p/MW;
        s32 fx=p==start?s->fx:x*256+128,fy=p==start?s->fy:y*256+128,dx=fx-tx,dy=fy-ty;
        if(dx*dx+dy*dy<=EX_BITE*EX_BITE&&wallClear(fx,fy,tx,ty))return dist[p]+1;
        if(dist[p]==HH_PATH)continue;
        for(int d=3;d>=0;d--){int nx=x+hhDx[d],ny=y+hhDy[d],np=ny*MW+nx;
            if(hhWalk(nx,ny)&&np!=target&&dist[np]<0){dist[np]=dist[p]+1;q[tail++]=np;}}
    }
    return 0;
}
static u32 seed=0xBADB04E;
static u32 random32(void){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed;}
static void validate_path(const HhSim*s,s32 tx,s32 ty,int n){
    if(n<1)return;
    assert(s->pn==n-1&&!s->pi&&!s->gok);int x=s->fx>>8,y=s->fy>>8;
    for(int i=0;i<s->pn;i++){assert(s->path[i]<4);x+=hhDx[s->path[i]];y+=hhDy[s->path[i]];assert(hhWalk(x,y));assert(x!=(tx>>8)||y!=(ty>>8));}
    s32 fx=s->pn?x*256+128:s->fx,fy=s->pn?y*256+128:s->fy,dx=fx-tx,dy=fy-ty;
    assert(dx*dx+dy*dy<=EX_BITE*EX_BITE&&wallClear(fx,fy,tx,ty));
}
static void detour_paths(void){
    reset();wall_fixture();HhSim*s=actor(0,XH_BORE,10*256+240,10*256+128);
    assert(!wallClear(s->fx,s->fy,lfx,lfy));int n=exHDetour(s,lfx,lfy);
    assert(n>1&&n==reference(s,lfx,lfy));validate_path(s,lfx,lfy,n);
    int checked=0;
    for(int trial=0;trial<768;trial++){
        reset();for(int y=0;y<MH;y++)for(int x=0;x<MW;x++)if(random32()%5==0)lifeMap[y][x]=(random32()&1)?'#':'w';
        int sx=1+random32()%(MW-2),sy=1+random32()%(MH-2),tx=1+random32()%(MW-2),ty=1+random32()%(MH-2);
        lifeMap[sy][sx]=lifeMap[ty][tx]='.';s=actor(0,XH_BORE,sx*256+(random32()&255),sy*256+(random32()&255));
        lfx=tx*256+(random32()&255);lfy=ty*256+(random32()&255);int want=reference(s,lfx,lfy);n=exHDetour(s,lfx,lfy);
        assert(n==want);validate_path(s,lfx,lfy,n);checked++;
    }
    reset();s=actor(0,XH_BORE,128,128);lfx=39*256+128;lfy=39*256+128;
    n=exHDetour(s,lfx,lfy);assert(n>1&&n<=HH_PATH+1);validate_path(s,lfx,lfy,n);
    reset();s=actor(0,XH_BORE,128,128);lifeMap[0][0]='#';assert(!exHDetour(s,512,512));
    printf("%d bounded detours match an independent BFS; actual thin/solid wall geometry, board bounds, path lengths and goal visibility checked\n",checked);
}
static void combat_routes(void){
    int checked=0;
    for(int war=0;war<2;war++)for(int ally=0;ally<2;ally++){
        reset();wall_fixture();hzWar=war;hzOrder=2;HhSim*s=actor(0,war||ally?XH_SOLD:XH_BORE,10*256+240,10*256+128);
        exHR[0]=12;
        if(ally){exAlly[0]=1;actor(1,war?XH_SOLD:XH_BORE,lfx,lfy);}
        int planned=0;exHStay(0,&planned);assert(planned&&detours==1&&s->pn>0&&!hits&&!bites&&!fgFoeT);
        for(int i=0;i<180&&!hits&&!bites&&!fgFoeT;i++){planned=0;exHStay(0,&planned);}
        assert((ally&&hits)||(!ally&&!war&&bites)||(!ally&&war&&fgFoeT));checked++;
    }
    reset();wall_fixture();actor(0,XH_BORE,10*256+240,10*256+128);actor(1,XH_BORE,10*256+240,10*256+128);
    exHR[0]=exHR[1]=12;int planned=0;exHStay(0,&planned);exHStay(1,&planned);assert(detours==1&&planned);
    planned=0;exHStay(1,&planned);assert(detours==2&&planned);
    /* Behind a completely enclosed wall, no attack and no unbounded replanning. */
    reset();wall_fixture();for(int x=0;x<MW;x++)lifeMap[0][x]=lifeMap[MH-1][x]='#';
    for(int y=0;y<MH;y++)lifeMap[y][11]='#';HhSim*s=actor(0,XH_BORE,10*256+240,10*256+128);
    for(int i=0;i<240;i++){planned=0;exHStay(0,&planned);}assert(!bites&&!s->pn&&detours<=60);
    printf("%d Horde/Front Line enemy/ally routes walk around a blocking wall and attack; shared plan budget and sealed-room failure passed\n",checked);
}
static void support_moves(void){
    reset();lfx=lfy=8*256+128;HhSim*s=actor(0,XH_SCREAM,4*256+128,lfy);
    for(int i=0;i<159;i++)exHSupport(0,s,XH_SCREAM,lfx,lfy,4096);
    assert(!calls&&!lnote);exHSupport(0,s,XH_SCREAM,lfx,lfy,4096);assert(!calls&&strstr(lnote,"INTERRUPT"));
    for(int i=160;i<200;i++)exHSupport(0,s,XH_SCREAM,lfx,lfy,4096);
    assert(calls==1&&!exHScr[0]);
    exHScr[0]=175;s->hp=99;exHHp[0]=100;int planned=0;exHStay(0,&planned);assert(!exHScr[0]&&!plans);
    exHS[0]=0;s->hp=exHHp[0];exHScr[0]=199;forceWall=1;exHSupport(0,s,XH_SCREAM,lfx,lfy,4096);assert(!exHScr[0]&&calls==1);
    forceWall=0;exHScr[0]=199;exHSupport(0,s,XH_SCREAM,lfx,lfy,6401);assert(!exHScr[0]&&calls==1);
    hzOn=0;exHScr[0]=199;exHSupport(0,s,XH_SCREAM,lfx,lfy,4096);assert(calls==1&&exHScr[0]==199);
    hzOn=1;allowCall=0;exHSupport(0,s,XH_SCREAM,lfx,lfy,4096);assert(calls==2&&!exHScr[0]);
    int checked=0;
    for(int reason=0;reason<9;reason++){
        reset();hzWar=1;lfx=lfy=8*256+128;s=actor(0,XH_SOLD,lfx-256,lfy);exHVar[0]=XH_BOSS;s->hp=50;
        HhSim*o=actor(1,XH_SOLD,lfx,lfy+256);o->hp=reason==8?96:50;exHHp[1]=(u8)o->hp;
        if(reason==1)exAlly[1]=1;else if(reason==2)exHDie[1]=5;else if(reason==3)exHDz[1]=20;
        else if(reason==4){o->act=HA_SOC;o->t=600;}else if(reason==5)twOn[1]=0;
        else if(reason==6)o->fx+=2000;else if(reason==7)exHT[1]=XH_BORE;
        exHScr[0]=199;exHSupport(0,s,XH_SOLD,lfx,lfy,256);
        assert(s->hp==50&&o->hp==(reason==0?60:reason==8?100:50)&&!exHScr[0]);checked++;
    }
    reset();hzWar=1;lfx=lfy=2048;s=actor(0,XH_SOLD,1792,2048);exHVar[0]=XH_BOSS;
    HhSim*o=actor(1,XH_SOLD,1792,2304);o->hp=40;exHScr[0]=159;exHSupport(0,s,XH_SOLD,lfx,lfy,256);
    assert(strstr(lnote,"GENERAL")&&strstr(lnote,"INTERRUPT"));
    exHScr[0]=190;exHHp[0]=100;s->hp=99;planned=0;exHStay(0,&planned);assert(!exHScr[0]&&o->hp==40);
    /* A leader acting first must not erase another actor's pending hit.
       The wounded recipient reacts on its own turn, then may be healed later. */
    for(int general=0;general<2;general++){
        reset();hzWar=1;lfx=lfy=2048;s=actor(0,XH_SOLD,1792,2048);exHVar[0]=XH_BOSS;
        o=actor(1,XH_SOLD,1792,2304);exHVar[1]=general?XH_BOSS:XH_BORE;
        o->hp=95;exHHp[1]=100;exHScr[1]=190;exHA[1]=20;exHW[1]=1;exHScr[0]=199;
        exHSupport(0,s,XH_SOLD,lfx,lfy,256);
        assert(o->hp==95&&exHHp[1]==100);planned=0;exHStay(1,&planned);
        assert(!exHScr[1]&&!exHA[1]&&!exHW[1]&&exHS[1]==exHStg[XH_SOLD]-1&&exHHp[1]==95);
        exHScr[0]=199;exHSupport(0,s,XH_SOLD,lfx,lfy,256);
        assert(o->hp==100&&exHS[1]==exHStg[XH_SOLD]-1&&!exHScr[1]);
    }
    puts("Same-step General rallies preserve pending-hit stagger and support interruption for privates and other Generals");
    puts("Screamer 40-step warning, interruptions, range/LOS, call-budget rejection, and disabled-run gates passed");
    printf("%d General rally eligibility/cap routes plus hit-interruption and warning passed; no self-heal, friendly heal or resurrection\n",checked);
}
static void bloater_routes(void){
    for(int run=0;run<2;run++){
        reset();hzOn=run;HhSim*b=actor(0,XH_BLOAT,128,128);lfx=lfy=128;
        HhSim*a=actor(1,XH_SOLD,256,128);exAlly[1]=1;a->hp=60;exCure(0);
        assert(moodFun==100*MOOD_ONE&&a->hp==60&&!damageTicks&&!fallCalls);assert(run?cures==1:!exHT[0]);(void)b;
    }
    reset();actor(0,XH_BLOAT,128,128);lfx=lfy=128;HhSim*a=actor(1,XH_SOLD,256,128);exAlly[1]=1;a->hp=60;
    exKO(GU0);assert(kills==1&&moodFun==86*MOOD_ONE&&a->hp==40&&damageTicks==1&&!fallCalls);
    reset();actor(0,XH_BLOAT,128,128);lfx=lfy=128;moodFun=7*MOOD_ONE;exKO(GU0);
    assert(kills==1&&fallCalls==1&&hzOn&&moodFun==60*MOOD_ONE);
    reset();actor(0,XH_BLOAT,128,128);lfx=lfy=128;moodFun=7*MOOD_ONE;lifeRemains=0;exKO(GU0);
    assert(!hzOn&&fallCalls==1&&!kills&&!exHDie[0]);
    reset();actor(0,XH_SOLD,128,128);exAlly[0]=1;actor(1,XH_BLOAT,128,128);lfx=lfy=128;
    moodFun=7*MOOD_ONE;lifeRemains=0;exAllyKill(0,1);assert(!hzOn&&fallCalls==1&&!kills&&!exHDie[1]&&!exAKills[0]);
    for(int d=479;d<=481;d++){
        reset();actor(0,XH_BLOAT,0,0);lfx=d;lfy=0;exBurst(0);
        assert(damageTicks==(d<480)&&moodFun==(d<480?86:100)*MOOD_ONE);
    }
    reset();actor(0,XH_BLOAT,0,0);lfx=1000;lfy=0;a=actor(1,XH_SOLD,128,128);exAlly[1]=1;
    exBurst(0);assert(!damageTicks&&a->hp==80);
    puts("Bloater cure disarms blast; knockout radius, collateral, clean-wave damage, one life loss and no post-run scoring passed");
}
static void surrender_assistance(void){
    int checked=0;
    for(int id=1;id<=HZS_N;id++)for(int atGoal=0;atGoal<2;atGoal++){
        reset();hzScenario=id;hzWar=hzScenarios[id-1].war;hzCures=atGoal?hzScenarios[id-1].cures:0;
        actor(0,XH_SOLD,128,128);exAlly[0]=1;HhSim*e=actor(1,hzWar?XH_SOLD:XH_BRUTE,256,128);e->hp=30;
        int expected=hzCureAssist();exHScr[1]=190;exAllyKill(0,1);
        assert(kills==!expected&&exHDz[1]==(expected?110:0));
        if(expected){assert(!exHScr[1]&&!exAKills[0]&&!exHDie[1]);
            if(hzWar){assert(e->hp<HP_MAX/2);exSoc(hhPUid,GU0+1,SC_HUG,1);assert(cures==1&&!kills&&exHDie[1]==36);}
        }
        checked++;
    }
    reset();hzWar=1;hzScenario=7;actor(0,XH_SOLD,128,128);exAlly[0]=1;HhSim*e=actor(1,XH_SOLD,256,128);
    exAllyKill(0,1);assert(e->hp==49&&exHDz[1]==110);int planned=0;
    for(int i=0;i<110;i++)exHStay(1,&planned);assert(!exHDz[1]&&e->hp==70&&!kills&&!cures);
    puts("Surrender setup preserves a finite, non-scoring 110-step window and restores a missed target to combat");
    printf("%d scenario objective/threshold assistance routes preserve normal kills and cures\n",checked);
}
int main(void){combat_routes();detour_paths();support_moves();bloater_routes();surrender_assistance();return 0;}
'''

with tempfile.TemporaryDirectory() as directory:
    source = Path(directory) / 'borezies_war_combat.c'
    executable = Path(directory) / 'borezies_war_combat'
    source.write_text(prefix + defs + body + cases)
    subprocess.run([os.environ.get('CC', 'cc'), '-std=c11', '-O2',
                    '-Werror=implicit-function-declaration', '-fsanitize=address,undefined',
                    '-fno-sanitize-recover=undefined',
                    *shlex.split(os.environ.get('BORE_HOST_SANITIZER_FLAGS', '')),
                    str(source), '-o', str(executable)], check=True)
    environment = dict(os.environ)
    environment['ASAN_OPTIONS'] = environment.get('ASAN_OPTIONS', '') + ':detect_leaks=0'
    subprocess.run([str(executable)], check=True, env=environment)
