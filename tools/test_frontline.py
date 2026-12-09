#!/usr/bin/env python3
"""Execute Front Line command purchases, reports and squad orders from production C."""
from pathlib import Path
import os
import re
import shlex
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
H = (ROOT / 'source/horde.h').read_text()
E = (ROOT / 'source/expand.h').read_text()
MAIN = (ROOT / 'source/main.c').read_text()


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
#define XPF
#define EWRAM_BSS
#define HH_MAX 7
#define TW_N 6
#define TW_V(k) (HH_MAX-1-(k))
#define HP_MAX 100
#define MOOD_ONE 256
#define EX_BITE 300
#define XH_ALLY 9
enum {HA_IDLE,HA_WALK,HA_SOC};
enum {SFX_POP,SFX_CASH,SFX_HIT};
typedef struct {int uid,act,t,hp,bubT,pi,pn,gok; s32 fx,fy;char name[12];} HhSim;
static HhSim hhM[HH_MAX];
static u8 hzOn,hzWar,hzOpt[14],hzSquadLimit,twOn[TW_N],exHT[TW_N],exAlly[TW_N];
static u8 exHDie[TW_N],exHDz[TW_N],exHPend[TW_N],exAKills[TW_N],exAHit[TW_N],exHHp[TW_N];
static u8 exHS[TW_N],exHR[TW_N],exHTx[TW_N],exHTy[TW_N],hzOrder,hzHoldX,hzHoldY;
static u8 hzReserves,hzStrike,hzPerkDue;
static u16 hzReq;
static short twWait[TW_N];
static int hhN,lhp,moodFun,lnoteT,lfr,curFl,ldead,fgMul,hhGX,hhGY;
static s32 lfx,lfy;
static char exB[80];
static const char*lnote;
static int menuChoices[16],choiceN,choiceI,menus,toasts,cash,heals,perks;
static int plans,moves,nudges,hits,falls,gone,lastPlanX,lastPlanY,reportMenus;
static char lastToast[100],reportTitle[100],reportRows[TW_N+2][100];
static int reportN;
static int tw(const char*s,int sc);
static char*simCat(char*d,const char*s){while(*s)*d++=*s++;*d=0;return d;}
static char*simCatN(char*d,int n){return d+sprintf(d,"%d",n);}
static int moodClamp(int n){return n<0?0:n>100*MOOD_ONE?100*MOOD_ONE:n;}
static void hpHeal(int n){lhp=lhp+n>HP_MAX?HP_MAX:lhp+n;heals++;}
static void sfxPlay(int s){if(s==SFX_CASH)cash++;}
static void toast(const char*s){assert(strlen(s)<sizeof lastToast);strcpy(lastToast,s);toasts++;}
static int menu(const char*t,const char*const*it,int n){
    assert(strlen(t)<100);assert(tw(t,1)<=220);assert(n>=1&&n<=TW_N+2);menus++;
    for(int i=0;i<n;i++)assert(it[i]&&strlen(it[i])<100&&tw(it[i],1)<=216);
    if(strstr(t,"RESERVES")){
        reportMenus++;strcpy(reportTitle,t);reportN=n;
        for(int i=0;i<n;i++)strcpy(reportRows[i],it[i]);
    }
    assert(choiceI<choiceN);int c=menuChoices[choiceI++];assert(c<0||c<n);return c;
}
static void hzPerkCard(void){perks++;}
static void exHGone(int k){gone++;exHT[k]=0;}
static void exAllyFall(int k){(void)k;falls++;}
static void exHMove(int k,HhSim*s){(void)k;(void)s;moves++;}
static int exHNudge(int k,HhSim*s,s32 x,s32 y){(void)k;(void)s;(void)x;(void)y;nudges++;return 0;}
static int exHDetour(HhSim*s,s32 x,s32 y){(void)s;(void)x;(void)y;return 0;}
static int hhPlan(HhSim*s,int n){(void)n;plans++;lastPlanX=hhGX;lastPlanY=hhGY;s->pi=0;s->pn=3;s->gok=0;return 4;}
static void exFaceTo(HhSim*s,s32 x,s32 y){(void)s;(void)x;(void)y;}
static int wallClear(s32 x,s32 y,s32 a,s32 b){(void)x;(void)y;(void)a;(void)b;return 1;}
static void fightHit(int a,int b){(void)a;(void)b;hits++;}
static void exAllyKill(int k,int j){(void)k;(void)j;}
'''
font = '#include "fontdata.h"\nstatic signed char fAsc[128]; static u8 fAscOk;\n'
font += ''.join(fn(MAIN, name) for name in ('fIdx', 'fCode', 'fNext', 'tw'))
defs = re.search(r'^enum \{ HZO_DENS[^\n]*', H, re.M).group() + '\n'
defs += re.search(r'^static const char\* const exARankNm\[[^\n]*', E, re.M).group() + '\n'
body = fn(E, 'exARank')
for name in ('hzAllyPending', 'hzSquadN', 'hzOrderCycle', 'hzTrainTarget', 'hzSquadReport'):
    if re.search(r'^static [^()\n]*\b' + name + r'\(', H, re.M):
        body += fn(H, name)
body += fn(H, 'hzCommandCard') + fn(E, 'exAllyStay')
cases = r'''
static void reset(void){
    memset(hhM,0,sizeof hhM);memset(hzOpt,0,sizeof hzOpt);memset(twOn,0,sizeof twOn);
    memset(exHT,0,sizeof exHT);memset(exAlly,0,sizeof exAlly);memset(exHDie,0,sizeof exHDie);
    memset(exHDz,0,sizeof exHDz);memset(exHPend,0,sizeof exHPend);memset(exAKills,0,sizeof exAKills);
    memset(exAHit,0,sizeof exAHit);memset(exHHp,HP_MAX,sizeof exHHp);memset(exHS,0,sizeof exHS);
    memset(exHR,0,sizeof exHR);memset(exHTx,0,sizeof exHTx);memset(exHTy,0,sizeof exHTy);
    hzOn=hzWar=1;hzSquadLimit=TW_N;hhN=1;lhp=HP_MAX;moodFun=100*MOOD_ONE;
    hzReq=1000;hzReserves=20;hzOrder=hzHoldX=hzHoldY=hzStrike=hzPerkDue=0;
    lnoteT=0;lfr=1;curFl=ldead=fgMul=hhGX=hhGY=0;lfx=lfy=128;lnote=0;
    choiceN=choiceI=menus=toasts=cash=heals=perks=plans=moves=nudges=hits=falls=gone=reportMenus=reportN=0;
    lastToast[0]=reportTitle[0]=0;
    for(int k=0;k<TW_N;k++){HhSim*s=&hhM[TW_V(k)];s->uid=10+k;s->hp=HP_MAX;snprintf(s->name,sizeof s->name,"RECRUIT%d",k);}
}
static void ally(int k,int kills){exAlly[k]=twOn[k]=1;exHT[k]=2;exAKills[k]=kills;}
static void command(int c){menuChoices[0]=c;menuChoices[1]=-1;choiceN=2;choiceI=0;hzCommandCard();assert(choiceI==2);}
static void training(void){
    reset();ally(0,12);ally(1,6);command(1);
    assert(exAKills[0]==12&&exAKills[1]==7&&hzReq==900&&cash==1);
    int cases=0;
    for(int a=0;a<=15;a++)for(int b=0;b<=15;b++)for(int block=0;block<4;block++){
        reset();ally(0,a);ally(1,b);
        if(block==1)exHDie[0]=1;
        if(block==2){hhM[TW_V(0)].act=HA_SOC;hhM[TW_V(0)].t=600;}
        if(block==3)twOn[0]=0;
        int expected=-1;
        if(a<12&&!block)expected=0;
        if(b<12&&(expected<0||b>a))expected=1;
        command(1);
        static const u8 thresholds[3]={3,7,12};
        assert(exAKills[0]==(expected==0?thresholds[exARank(a)]:a));
        assert(exAKills[1]==(expected==1?thresholds[exARank(b)]:b));
        assert(hzReq==(expected<0?1000:900)&&cash==(expected>=0));cases++;
    }
    reset();ally(0,7);hzReq=99;command(1);assert(hzReq==99&&exAKills[0]==7&&!cash);
    printf("%d training eligibility/rank/tie cases and insufficient-funds route passed\n",cases);
}
static void purchases(void){
    reset();ally(0,12);command(0);assert(hzReq==1000&&!heals&&!cash);
    reset();lhp=70;command(0);assert(lhp==100&&hzReq==920&&heals==1&&cash==1);
    reset();moodFun=100*MOOD_ONE-1;command(0);assert(moodFun==100*MOOD_ONE&&hzReq==920);
    reset();ally(0,1);hhM[TW_V(0)].hp=45;command(0);assert(hhM[TW_V(0)].hp==100&&hzReq==920);
    for(int blocked=0;blocked<3;blocked++){
        reset();ally(0,1);hhM[TW_V(0)].hp=45;
        if(!blocked)exHDie[0]=5;
        else if(blocked==1){hhM[TW_V(0)].act=HA_SOC;hhM[TW_V(0)].t=600;}
        else twOn[0]=0;
        command(0);assert(hzReq==1000&&hhM[TW_V(0)].hp==45&&!heals&&!cash);
    }
    int checked=0;
    for(int reserves=0;reserves<=255;reserves++)for(int solo=0;solo<2;solo++){
        reset();hzReserves=reserves;hzOpt[HZO_NEEDS]=solo?2:0;command(2);
        int bought=reserves<=244&&!solo;
        assert(hzReserves==reserves+(bought?6:0)&&hzReq==(bought?910:1000)&&cash==bought);checked++;
    }
    reset();hzSquadLimit=0;command(2);assert(hzReq==1000&&hzReserves==20);
    reset();hzReq=89;command(2);assert(hzReq==89&&hzReserves==20);
    reset();command(3);assert(hzStrike&&hzReq==800&&cash==1);
    command(3);assert(hzReq==800&&cash==1);
    reset();hzPerkDue=1;menuChoices[0]=-1;choiceN=1;hzCommandCard();assert(perks==1&&!hzPerkDue);
    printf("%d recruit-cap/solo cases; useful medics, unavailable bodies, funds, duplicate strike and perk exit passed\n",checked);
}
static void orders(void){
    int checked=0;
    for(int mode=0;mode<2;mode++)for(int order=0;order<3;order++){
        reset();hzWar=mode;hzOrder=order;lfx=9*256+60;lfy=12*256+200;
        for(int k=0;k<TW_N;k++){ally(k,k);HhSim*s=&hhM[TW_V(k)];s->act=HA_WALK;s->pi=1;s->pn=8;s->gok=1;exHR[k]=0;exAHit[k]=20;}
        exAlly[3]=0;exHDie[4]=5;twOn[5]=0;
        hzOrderCycle();assert(hzOrder==(order+1)%3);
        if(hzOrder==1)assert(hzHoldX==9&&hzHoldY==12);
        for(int k=0;k<TW_N;k++){
            HhSim*s=&hhM[TW_V(k)];
            if(k<3)assert(!s->pi&&!s->pn&&!s->gok&&exHR[k]>=10&&s->act==HA_IDLE);
            else assert(s->pi==1&&s->pn==8&&s->gok==1&&!exHR[k]);
        }
        assert(!plans&&strstr(lnote,"SQUAD"));checked++;
    }
    /* Following a moved player replans from a tile boundary; completing the
       current tile is allowed. The shared budget still permits one plan. */
    reset();ally(0,0);HhSim*s=&hhM[TW_V(0)];s->fx=128;s->fy=128;s->pi=0;s->pn=8;
    exHTx[0]=2;exHTy[0]=0;lfx=10*256+128;lfy=8*256+128;exHR[0]=10;
    int planned=0;exAllyStay(0,&planned);assert(plans==1&&!moves&&planned&&lastPlanX==10&&lastPlanY==8);
    assert(exHTx[0]==10&&exHTy[0]==8);
    ally(1,0);hhM[TW_V(1)].fx=128;hhM[TW_V(1)].fy=128;exHR[1]=20;
    exAllyStay(1,&planned);assert(plans==1);
    planned=0;exAllyStay(1,&planned);assert(plans==2&&planned);
    reset();ally(0,0);s=&hhM[TW_V(0)];s->pi=0;s->pn=8;s->gok=1;exHR[0]=10;lfx=3000;lfy=2000;
    planned=0;exAllyStay(0,&planned);assert(moves==1&&!plans);
    /* A sub-two-tile goal movement keeps a useful existing path. */
    reset();ally(0,0);s=&hhM[TW_V(0)];s->pi=0;s->pn=8;exHTx[0]=8;exHTy[0]=8;lfx=9*256;lfy=8*256;
    planned=0;exAllyStay(0,&planned);assert(moves==1&&!plans);
    printf("%d Horde/Front Line order transitions, stale follow destinations and shared one-plan budget passed\n",checked);
}
static void report(void){
    for(int reserve=0;reserve<=255;reserve++){
        reset();hzReserves=reserve;
        for(int k=0;k<TW_N;k++){ally(k,k*3);strcpy(hhM[TW_V(k)].name,"WWWWWWWWWWW");hhM[TW_V(k)].hp=100-k;}
        menuChoices[0]=4;menuChoices[1]=-1;menuChoices[2]=-1;choiceN=3;hzCommandCard();
        assert(choiceI==3&&reportMenus==1&&reportN==TW_N+1&&hzReq==1000&&!cash);
        assert(strstr(reportRows[0],"PVT")&&strstr(reportRows[0],"HP 100"));
        assert(strstr(reportRows[5],"LT")&&strstr(reportRows[5],"HP 95"));
        assert(strstr(reportRows[6],"BACK"));
        if(reserve==255)assert(strstr(reportTitle,"ENDLESS"));
    }
    reset();exHPend[0]=XH_ALLY;exHPend[1]=XH_ALLY;twOn[1]=1;
    menuChoices[0]=4;menuChoices[1]=-1;menuChoices[2]=-1;choiceN=3;hzCommandCard();
    assert(reportMenus==1&&reportN==2&&strstr(reportRows[0],"NO SQUAD")&&strstr(reportTitle,"INCOMING 1"));
    reset();ally(0,3);hhM[TW_V(0)].act=HA_SOC;hhM[TW_V(0)].t=600;
    menuChoices[0]=4;menuChoices[1]=-1;menuChoices[2]=-1;choiceN=3;hzCommandCard();
    assert(strstr(reportRows[0],"DOWN")&&hzReq==1000);
    puts("258 squad-report cases: six widest names, shipped-font bounds, ranks/health, empty roster, pending arrivals and endless reserves passed");
}
static void observe(void){
    reset();ally(0,12);ally(1,6);command(1);printf("LT + CPL training: CPL progress=%d requisition=%d notice=%s\n",exAKills[1],hzReq,lastToast);
    reset();command(0);printf("Healthy medics: requisition=%d heal calls=%d\n",hzReq,heals);
    reset();hzReserves=250;command(2);printf("Full reserves: reserves=%d requisition=%d\n",hzReserves,hzReq);
    reset();ally(0,0);HhSim*s=&hhM[TW_V(0)];s->pi=1;s->pn=8;s->gok=1;hzOrderCycle();
    printf("New HOLD order: stale route=%d/%d mid-step=%d replan=%d\n",s->pi,s->pn,s->gok,exHR[0]);
}
int main(int argc,char**argv){if(argc>1&&!strcmp(argv[1],"--observe")){observe();return 0;}training();purchases();orders();report();return 0;}
'''

with tempfile.TemporaryDirectory() as directory:
    source = Path(directory) / 'frontline.c'
    executable = Path(directory) / 'frontline'
    source.write_text(prefix + font + defs + body + cases)
    subprocess.run([os.environ.get('CC', 'cc'), '-std=c11', '-O2',
                    '-Werror=implicit-function-declaration', '-fsanitize=address,undefined',
                    '-fno-sanitize-recover=undefined',
                    *shlex.split(os.environ.get('BORE_HOST_SANITIZER_FLAGS', '')),
                    '-I', str(ROOT / 'source'), str(source), '-o', str(executable)], check=True)
    environment = dict(os.environ)
    environment['ASAN_OPTIONS'] = environment.get('ASAN_OPTIONS', '') + ':detect_leaks=0'
    subprocess.run([str(executable), *sys.argv[1:]], check=True, env=environment)
