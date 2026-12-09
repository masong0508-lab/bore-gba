// horde.h - HORDE MODE: the BOREZIES! pack's endless mode (opens when all five of its missions are done; expand.h).
//
// WAVES   Borezies pour in wave after wave while you stand your ground on your own lot or an arena (the MAP row, arena.h): 100 WAVES (win at the hundredth) or ENDLESS (until you are
//         bored stiff). Each wave is a count of enemies (hzCount: grows with the wave, at most 48), let in a few at a time up to the HORDE SIZE
//         (hzCap: 3, 4 or 6 on the lot at once, never more than the household leaves free places for: the fewer Sims you live with, the bigger the
//         crowd). Between waves a breather: a supply drop (a little FUN and HEALTH back, the clock for a snack) and every five waves a PERK to pick.
// ENEMIES BOREZIE (the shambler), FIDGETY BOREZIE (a sprinter, from wave 3), HEAVY BOREZIE (a brute, from wave 6), PATIENT ZERO (a boss every ten waves).
//         They bite FUN (expand.h: a wind-up groan, then the bite; block it with L, parry it by raising the guard as the groan starts). Fists and fun
//         both work: a knock-out is a kill, a joke / hug / high five / compliment cures one (and cheers you up). The score counts both.
// LIVES   Fun at zero costs a life (the crowd is shoved back, your Fun comes back to 60); out of lives, the run ends. ENDLESS lives = practice (no record).
// OPTIONS fourteen mutators on the set-up screen (hzoNm): horde size, pace, toughness, bite, lives, how a fight is won, the clock, the special meter,
//         boss waves, supply drops, needs, who comes, how fast the waves grow, which wave to start at. They are remembered (HZ block).
// PERKS   ten, one of three offered every five waves, kept for the run (hzPerkNm).
// SAVED   HZ_OFF: 'H' 'Z', version, flags (bit 0: the hundred waves beaten), best wave and best score for each mode, the options, a sum. 21 bytes in the
//         free end of the handheld's block (gotchi.h keeps its 20 at GO_OFF; the board block starts at BD_OFF). Not part of the player save chunks.
// Needs before it: expand.h (the hostile visitors, hzOn and the forward declarations), house.h (twLim, the visitor places), mood.h, the UI kit.
#define HZ_OFF 7524
#define HZ_LEN 21
_Static_assert(HZ_OFF>=GO_OFF+GO_LEN&&HZ_OFF+HZ_LEN<=BD_OFF,"the HORDE record block must sit in the free end of the handheld's block");
_Static_assert(TK_OFF>=HZ_OFF+HZ_LEN&&TK_OFF+TK_LEN<=BD_OFF,"the ticket block must sit after the HORDE record and before the board block");
enum { HZO_DENS, HZO_SPEED, HZO_TOUGH, HZO_BITE, HZO_LIVES, HZO_CURE, HZO_TIME, HZO_SPECIAL, HZO_BOSS, HZO_DROP, HZO_NEEDS, HZO_KIND, HZO_RAMP, HZO_START, HZO_N };
static const char* const hzoNm[HZO_N]={"HORDE SIZE","ENEMY PACE","ENEMY TOUGHNESS","BITE STRENGTH","LIVES","HOW A FIGHT IS WON","TIME OF DAY","SPECIAL METER","BOSS WAVES","SUPPLY DROPS","NEEDS","WHO COMES","WAVES GROW","START AT WAVE"};
static const char* const hzoCh[HZO_N][4]={
    {"SPARSE","NORMAL","SWARM",0}, {"SLOW","NORMAL","FAST","FRANTIC"}, {"SOFT","NORMAL","TOUGH","BRUTAL"}, {"LIGHT","NORMAL","HEAVY","DEADLY"},
    {"ONE","THREE","FIVE","ENDLESS"}, {"FISTS OR FUN","FUN ONLY","FISTS ONLY",0}, {"AS IT COMES","ALWAYS DAY","ALWAYS NIGHT",0}, {"NORMAL","ALWAYS FULL","NONE",0},
    {"ON","OFF",0,0}, {"ON","OFF",0,0}, {"FROZEN","DRAINING","FROZEN  1 SURVIVOR","FROZEN  2 SURVIVORS"}, {"EVERYONE","SHAMBLERS","SPRINTERS","BRUTES"}, {"GENTLE","NORMAL","STEEP",0}, {"WAVE 1","WAVE 10","WAVE 25","WAVE 50"}};
static const u8 hzoN[HZO_N]={3,4,4,4,4,3,3,3,2,3,4,4,3,4};
static const u8 hzoDef[HZO_N]={1,1,1,1,1,0,0,0,0,0,0,0,1,0};
static const char* const hzoDesc[HZO_N]={"HOW MANY ON THE LOT AT ONCE","HOW FAST THEY SHAMBLE","HOW MUCH PUNISHMENT THEY SOAK","HOW MUCH FUN A BITE TAKES","A BORED STIFF SIM COSTS A LIFE","A PUNCH OR A JOKE  OR ONLY ONE","FREEZE THE CLOCK AT NOON OR MIDNIGHT","THE SPECIAL METER AS YOU LIKE IT","PATIENT ZERO EVERY TEN WAVES","A BREATHER AND A SNACK BETWEEN WAVES","HUNGER AND SLEEP WAIT  OR DO NOT","THE WHOLE ZOO  OR ONE KIND","HOW FAST THE CROWD GETS BIGGER","SKIP AHEAD  FOR THE BRAVE"};
#define HZW_OFF 7550   // SRAM: the FRONT LINE's best wave (100 waves, endless): two bytes in the gap after the ticket block
_Static_assert(TK_OFF+TK_LEN<=HZW_OFF&&HZW_OFF+2<=BD_OFF,"the FRONT LINE's two bytes must sit between the tickets and the board block");
static u8 hzOpt[HZO_N];                        // the chosen option of each mutator
static u8 hzMode;                              // set-up: 0 a hundred waves, 1 endless
static u8 hzMap;                               // set-up: where it is fought: 0 your own lot, 1..AR_N an arena (arena.h)
static const u8 hzStartW[4]={1,10,25,50};
// ---- the run ----
enum { HZP_SKIN, HZP_FISTS, HZP_CHEER, HZP_WIND, HZP_SLOW, HZP_CHARGE, HZP_HEART, HZP_KING, HZP_ANTI, HZP_LUNCH, HZP_N };
static const char* const hzPerkNm[HZP_N]={"THICK SKIN","IRON FISTS","CHEERFUL","SECOND WIND","SLOW-MO FOES","FULL CHARGE","BIG HEART","COMBO KING","ANTIBODIES","PACKED LUNCH"};
static const char* const hzPerkDs[HZP_N]={"BITES TAKE 30% LESS FUN","YOUR BLOWS LAND 25% HARDER","CURING ONE CHEERS YOU UP MORE","ONE EXTRA LIFE  AT ONCE","NEW ENEMIES 15% SLOWER","SPECIAL FULL AT ONCE  FILLS FAST","FUN BACK TO FULL  REGROWS FASTER","COMBOS LAST AND SCORE 50% MORE","INFECTION BUILDS HALF AS FAST","SUPPLY DROPS HEAL TWICE AS MUCH"};
static u16 hzSpawnLeft, hzKills, hzCures, hzT, hzSpT, hzComboT;
static u16 hzPerks; static u8 hzInf, hzInfT; static const char* hzOutNote;   // (INFECTION out of 100: bites add to it, cures and time take it away; at 100 you turn and a life goes)
static u16 hzWave, hzLastCleared, hzPendingAge;
static u8 hzPhase, hzLives, hzCombo, hzBossLeft, hzBites, hzLot, hzDeadSeen, hzStartWave, hzExtraLeft, hzSquadLimit;
static u8 hzPerkOpt[3], hzFlags, hzBestW[4], hzOpA, hzOpB, hzPerkDue;   // (0, 1: the horde's 100 waves and endless; 2, 3: the FRONT LINE's)
static u32 hzBestS[4];   // (the front line's scores are not kept past the run)
// EP2 short contracts: flags bits 2..7 are six persistent completion medals.
// Run configuration is transient; the normal 14 mutators, mode and map are
// saved unchanged even if the player leaves or powers off mid-contract.
#define HZC_N 6
typedef struct { const char*name,*rules; u8 map,waves,cures,density,pace,tough,bite,lives,win,drop,needs,ramp; } HzContract;
static const HzContract hzContracts[HZC_N]={
    {"CUL-DE-SAC CALL","5 WAVES  CURE 12  FUN ONLY",1,5,12,0,1,0,1,1,1,0,0,0},
    {"PUB CLOSING TIME","6 WAVES  ONE LIFE",2,6,0,1,1,1,1,0,0,0,0,0},
    {"LAB CONTAINMENT","8 WAVES  CURE 20",3,8,20,1,1,2,1,1,0,0,0,1},
    {"ARCADE REMATCH","10 WAVES  PATIENT ZERO",4,10,0,1,1,1,1,1,0,0,0,1},
    {"SCRAPYARD RESCUE","7 WAVES  CURE 10  ONE SURVIVOR",5,7,10,0,1,1,1,1,0,0,2,0},
    {"CAR PARK LOCKDOWN","12 WAVES  NO SUPPLY DROPS",6,12,0,2,2,2,1,1,0,1,1,1},
};
// Twelve replayable field scenarios. Their grade is a run result, never a
// new save bit: the original six contract medals own all remaining HZ flags.
#define HZS_N 12
typedef struct { const char*name,*brief,*hint; u8 war,map,waves,cures,clean,theme; u8 opt[HZO_N]; } HzScenario;
static const HzScenario hzScenarios[HZS_N]={
    {"FLOODGATE FEVER","6 WAVES  CURE 18","FUN ONLY  UP TO 1 ALLY  BLOAT WAVES",0,7,6,18,0,XH_BLOAT,
     {0,1,0,1,1,1,1,0,0,0,2,0,0,0}},
    {"DEPOT NIGHT SHIFT","8 WAVES  2 CLEAN WAVES","FAST SPRINTERS  PARRY TO STAY CLEAN",0,8,8,0,2,XH_SPRINT,
     {1,2,1,1,1,0,2,0,0,0,0,0,0,0}},
    {"GLASSHOUSE RECOVERY","7 WAVES  CURE 24","FUN ONLY  UP TO 2 ALLIES  SLOW FOES",0,9,7,24,0,XH_BORE,
     {1,0,1,1,1,1,1,0,0,0,3,0,1,0}},
    {"SIGNAL STATIC","10 WAVES  PATIENT ZERO","SCREAMER WAVES  NO SUPPLY DROPS",0,10,10,0,0,XH_SCREAM,
     {1,1,1,1,1,0,2,0,0,1,0,0,1,0}},
    {"TRIAGE RUN","9 WAVES  CURE 30","UP TO 2 ALLIES  EARLY HEAVIES",0,11,9,30,0,XH_BRUTE,
     {1,1,1,1,1,0,1,0,0,0,3,0,1,0}},
    {"LAST STOP OUTBREAK","15 WAVES  CURE 20","FAST CROWD  FINAL PATIENT ZERO",0,12,15,20,0,XH_NONE,
     {2,2,1,1,1,0,2,0,0,0,2,0,1,0}},
    {"FLOODGATE RELIEF","6 WAVES  8 SURRENDERS","UP TO 2 ALLIES  SCOUT WAVES",1,7,6,8,0,XH_SPRINT,
     {0,1,0,1,1,0,1,0,0,0,1,0,0,0}},
    {"DEPOT SUPPLY LINE","8 WAVES  2 CLEAN WAVES","8 RECRUITS  UP TO 2 ALLIES  SCOUTS",1,8,8,0,2,XH_SPRINT,
     {1,1,1,1,1,0,1,0,0,2,1,0,0,0}},
    {"GLASSHOUSE TRUCE","7 WAVES  18 SURRENDERS","SLOW ARMY  UP TO 2 ALLIES  HUGS",1,9,7,18,0,XH_BORE,
     {1,0,0,1,1,0,1,0,0,0,1,0,1,0}},
    {"SIGNAL BLACKOUT","10 WAVES  THE GENERAL","SOLO  NO SPECIAL METER  ONE LIFE",1,10,10,0,0,XH_BRUTE,
     {0,1,1,1,0,1,2,2,0,2,2,0,0,0}},
    {"TRIAGE ESCORT","9 WAVES  12 SURRENDERS","UP TO 3 ALLIES  EIGHT RECRUITS",1,11,9,12,0,XH_BRUTE,
     {1,1,1,1,1,0,1,0,0,2,0,0,1,0}},
    {"LAST TRAIN HOME","15 WAVES  20 SURRENDERS","UP TO 3 ALLIES  FINAL GENERAL",1,12,15,20,0,XH_NONE,
     {2,2,1,1,1,0,2,0,0,0,0,0,1,0}},
};
static u8 hzContract,hzRContract,hzSavedOpt[HZO_N],hzSavedMode,hzSavedMap,hzRNew;
static u8 hzScenario,hzRScenario,hzClean,hzLosses,hzRGrade;
static int hzScenarioValid(int id){ return id>=1&&id<=HZS_N&&hzScenarios[id-1].war==hzWar; }
static int hzScenarioApply(int id){
    if(!hzScenarioValid(id)||hzContract||hzScenario||hzOn) return 0;
    const HzScenario*c=&hzScenarios[id-1];
    for(int o=0;o<HZO_N;o++){ hzSavedOpt[o]=hzOpt[o]; hzOpt[o]=c->opt[o]; }
    hzSavedMode=hzMode; hzSavedMap=hzMap; hzScenario=(u8)id; hzMode=0; hzMap=c->map;
    return 1;
}
static int hzScenarioDue(void){ return hzScenarioValid(hzScenario)&&hzLastCleared>=hzScenarios[hzScenario-1].waves; }
static int hzScenarioFinish(int res){
    if(!hzScenarioValid(hzScenario)||res!=1) return res;
    const HzScenario*c=&hzScenarios[hzScenario-1];
    if(!hzScenarioDue()||hzCures<c->cures||hzClean<c->clean) return 5;
    return 1;
}
static int hzContractApply(int id){
    if(id<1||id>HZC_N||hzContract||hzScenario||hzWar||hzOn) return 0;
    const HzContract*c=&hzContracts[id-1];
    for(int o=0;o<HZO_N;o++){ hzSavedOpt[o]=hzOpt[o]; hzOpt[o]=hzoDef[o]; }
    hzSavedMode=hzMode; hzSavedMap=hzMap; hzContract=(u8)id; hzMode=0; hzMap=c->map;
    hzOpt[HZO_DENS]=c->density; hzOpt[HZO_SPEED]=c->pace; hzOpt[HZO_TOUGH]=c->tough;
    hzOpt[HZO_BITE]=c->bite; hzOpt[HZO_LIVES]=c->lives; hzOpt[HZO_CURE]=c->win;
    hzOpt[HZO_DROP]=c->drop; hzOpt[HZO_NEEDS]=c->needs; hzOpt[HZO_RAMP]=c->ramp;
    return 1;
}
static void hzContractRestore(void){
    if(!hzContract&&!hzScenario) return;
    for(int o=0;o<HZO_N;o++) hzOpt[o]=hzSavedOpt[o];
    hzMode=hzSavedMode; hzMap=hzSavedMap; hzContract=hzScenario=0;
}
static int hzContractMedal(int id){ return id>=1&&id<=HZC_N&&(hzFlags&(1u<<(id+1))); }
static int hzContractDue(void){ return hzContract&&hzLastCleared>=hzContracts[hzContract-1].waves; }
static int hzContractFinish(int res){
    if(!hzContract||res!=1) return res;
    const HzContract*c=&hzContracts[hzContract-1];
    if(!hzContractDue()||hzCures<c->cures) return 5;
    if(!hzContractMedal(hzContract)){ hzFlags|=(u8)(1u<<(hzContract+1)); hzRNew|=4; }
    return 1;
}
static u16 hzClock0;
// the last run's result card (exModal 6)
static u8 hzRes, hzRMode; static u16 hzRWave; static u32 hzRScore; static u16 hzRKills, hzRCures;
static int hzBossWave(int w){ return w>0&&hzOpt[HZO_BOSS]==0&&hzOpt[HZO_KIND]==0&&(w%10==0||(hzScenarioValid(hzScenario)&&(hzScenario==6||hzScenario==12)&&w==hzScenarios[hzScenario-1].waves)); }
static int hzCount(int w){ static const u8 g[3]={3,4,6}; int n=3+w*g[hzOpt[HZO_RAMP]]/2; if(hzBossWave(w)) n=n*3/5; return n>48?48:n; }   // enemies in wave w
static int hzField(void){ int n=0; for(int k=0;k<TW_N;k++) if(exHT[k]&&twOn[k]&&!exHDie[k]&&!exAlly[k]) n++; return n; }
static int hzAllies(void){ int n=0; for(int k=0;k<TW_N;k++) if(exAlly[k]&&twOn[k]&&!exHDie[k]) n++; return n; }   // FRONT LINE: the squad on the lot
static int hzAllyPending(void){ int n=0; for(int k=0;k<TW_N;k++) if(exHPend[k]==XH_ALLY&&!twOn[k]) n++; return n; }
static int hzSquadN(void){ static const u8 t[3]={3,2,0}, h[4]={0,0,1,2};
    int n=hzWar?t[hzOpt[HZO_NEEDS]<3?hzOpt[HZO_NEEDS]:0]:h[hzOpt[HZO_NEEDS]<4?hzOpt[HZO_NEEDS]:0];
    int free=HH_MAX-hhN-1; if(free<0) free=0; if(free>TW_N-1) free=TW_N-1;
    if(hzOn&&free>hzSquadLimit) free=hzSquadLimit;
    return n>free?free:n; }   // the squad you asked for (the NEEDS mutator's slot)
static int hzPending(void){ int n=0; for(int k=0;k<TW_N;k++) if(exHPend[k]&&exHPend[k]!=XH_ALLY&&!twOn[k]) n++; return n; }
static int hzLeft(void){ return hzSpawnLeft+hzPending()+hzField(); }
static int hzCapMax(void){ static const u8 t[3]={3,4,6}; int c=t[hzOpt[HZO_DENS]], fr=HH_MAX-hhN; if(c>fr) c=fr; if(c>TW_N) c=TW_N; return c<1?1:c; }   // the most the horde size allows (and the places there are)
static int hzCap(void){ int c=hzCapMax(), w=2+hzWave/3; return c>w?w:c; }   // how many at once right now: two to start with, one more every three waves

static int hzSpeedPct(void){ if(!hzOn) return 100; static const u8 t[4]={70,100,130,160}; int p=t[hzOpt[HZO_SPEED]], g=hzWave>1?(hzWave-1)*12/10:0; if(g>60) g=60; p=p*(100+g)/100; if(hzPerks&(1<<HZP_SLOW)) p=p*85/100; return p; }
static int hzToughPct(void){ if(!hzOn) return 100; static const u8 t[4]={50,100,200,255}; int p=t[hzOpt[HZO_TOUGH]], g=(hzWave-1)*2; if(g>150) g=150; return p*(100+g)/100; }
static int hzBiteMul(void){ if(!hzOn) return 100; static const u8 t[4]={40,70,110,200}; int p=t[hzOpt[HZO_BITE]]; if(hzPerks&(1<<HZP_SKIN)) p=p*70/100; return p; }   // (NORMAL: a bite takes 7 of the 100)
static int hzCureRule(void){ return hzOn?hzOpt[HZO_CURE]:0; }
static int hzCureAssist(void){   // survivors leave a dazed foe for you when the run still needs cures
    return hzOn&&((hzScenarioValid(hzScenario)&&hzCures<hzScenarios[hzScenario-1].cures)||(!hzWar&&(hzCureRule()==1||(hzContract>=1&&hzContract<=HZC_N&&hzCures<hzContracts[hzContract-1].cures))));
}
static int hzDmgPct(void){ return hzOn&&(hzPerks&(1<<HZP_FISTS))?125:100; }
static int hzUnlockedP(int p){ return xpHave(p)&&(sUnlock||exPackDone(p)>=exPackPlay(p)); }
static int hzUnlocked(void){ return hzUnlockedP(hzWar?XP_WAR:XP_ZOMB); }
static int hzNOf(int o){ if(o==HZO_NEEDS) return hzWar?3:4; if(o==HZO_DROP) return hzWar?3:2; if(hzWar&&o==HZO_CURE) return 2; return hzoN[o]; }   // (the front line's "how a fight is won" has two choices: hugs accepted, or to the end)
// Front Line and Horde share the old saved mutator bytes, but not all choices.
static void hzNormalizeOptions(void){ for(int o=0;o<HZO_N;o++) if(hzOpt[o]>=hzNOf(o)) hzOpt[o]=hzoDef[o]; }
static void hzCycleOpt(int o,int d){ int n=hzNOf(o); hzOpt[o]=(u8)((hzOpt[o]+d+n)%n); }
static const char* hzNmOf(int o){ static const char* const w[HZO_N]={"ARMY SIZE","MARCH PACE","ARMOUR","HIT STRENGTH",0,"SURRENDERS",0,0,"GENERAL WAVES","RECRUITS","SQUAD","WHO COMES","ARMY GROWS",0}; return hzWar&&w[o]?w[o]:hzoNm[o]; }
static const char* hzChOf(int o,int v){ if(hzWar){ if(o==HZO_CURE) return v?"TO THE END":"HUGS ACCEPTED"; if(o==HZO_NEEDS){ static const char* const q[3]={"SQUAD OF THREE","FIRE TEAM","SOLO"}; return q[v<3?v:0]; } if(o==HZO_DROP){ static const char* const q[3]={"20 RECRUITS","ENDLESS","8 RECRUITS"}; return q[v<3?v:0]; } if(o==HZO_KIND){ static const char* const k[4]={"EVERYONE","PRIVATES","SCOUTS","SERGEANTS"}; return k[v]; } if(o==HZO_BITE){ static const char* const b[4]={"LIGHT","NORMAL","HEAVY","DEADLY"}; return b[v]; } } return hzoCh[o][v]; }
static const char* hzDescOf(int o){ if(!hzWar&&o==HZO_NEEDS) return "HUNGER AND SLEEP  AND SURVIVORS WHO HELP"; if(hzWar){ switch(o){ case HZO_DENS: return "HOW MANY SOLDIERS ON THE LOT AT ONCE"; case HZO_SPEED: return "HOW FAST THEY MARCH AND SWING"; case HZO_TOUGH: return "HOW MUCH PUNISHMENT THEY SOAK"; case HZO_BITE: return "HOW MUCH HEALTH A HIT TAKES"; case HZO_LIVES: return "A KNOCK-OUT COSTS A LIFE"; case HZO_CURE: return "A BEATEN SOLDIER YIELDS TO A SORRY OR A HUG"; case HZO_BOSS: return "THE GENERAL EVERY TEN WAVES"; case HZO_NEEDS: return "RECRUITS FIGHTING BESIDE YOU"; case HZO_DROP: return "HOW MANY RECRUITS THE ARMY CAN SPARE"; case HZO_KIND: return "THE WHOLE ARMY  OR ONE RANK"; case HZO_RAMP: return "HOW FAST THE ARMY GETS BIGGER"; } } return hzoDesc[o]; }
static const char* hzPerkDsOf(int p){ if(hzWar){ if(p==HZP_SKIN) return "HITS TAKE 30% LESS HEALTH"; if(p==HZP_CHEER) return "A SURRENDER CHEERS YOU UP MORE"; if(p==HZP_HEART) return "HEALTH BACK TO FULL  REGROWS FASTER"; } return hzPerkDs[p]; }
static const char* hzTitle(void){ return hzScenario?(hzWar?"FRONT LINE OPERATION":"BOREZIES OUTBREAK"):hzWar?"FRONT LINE":hzContract?"HORDE CONTRACT":"HORDE MODE"; }
// ---- records ----
static u8 hzSum(volatile const u8*m){ u8 s=0x6B; for(int i=2;i<HZ_LEN-1;i++) s=(u8)(s*7+m[i]); return s; }
static void hzSave(void){
    volatile u8*m=SRAM_BASE+HZ_OFF; m[0]='H'; m[1]='Z'; m[2]=1; m[3]=hzFlags; m[4]=hzBestW[0]; m[5]=hzBestW[1];
    for(int i=0;i<4;i++){ m[6+i]=(u8)(hzBestS[0]>>(8*i)); m[10+i]=(u8)(hzBestS[1]>>(8*i)); m[14+i]=0; }
    for(int o=0;o<HZO_N;o++) m[14+o/4]=(u8)(m[14+o/4]|(((hzContract||hzScenario)?hzSavedOpt[o]:hzOpt[o])&3)<<(2*(o&3)));
    m[18]=(hzContract||hzScenario)?hzSavedMode:hzMode; m[19]=(hzContract||hzScenario)?hzSavedMap:hzMap; m[20]=hzSum(m);
    { volatile u8*w=SRAM_BASE+HZW_OFF; w[0]=hzBestW[2]; w[1]=hzBestW[3]; }
}
static void hzLoad(void){
    hzContract=hzRContract=hzScenario=hzRScenario=hzClean=hzLosses=hzRGrade=0;
    for(int o=0;o<HZO_N;o++) hzOpt[o]=hzoDef[o];
    hzMode=0; hzMap=0; hzFlags=0; for(int i=0;i<4;i++){ hzBestW[i]=0; hzBestS[i]=0; }
    { volatile const u8*w=SRAM_BASE+HZW_OFF; hzBestW[2]=w[0]<=100?w[0]:0; hzBestW[3]=w[1]==255?0:w[1]>250?250:w[1]; }
    volatile const u8*m=SRAM_BASE+HZ_OFF; if(m[0]!='H'||m[1]!='Z'||m[2]!=1||m[20]!=hzSum(m)) return;
    hzFlags=m[3]; hzBestW[0]=m[4]>100?100:m[4]; hzBestW[1]=m[5]>250?250:m[5];
    for(int i=0;i<4;i++){ hzBestS[0]|=(u32)m[6+i]<<(8*i); hzBestS[1]|=(u32)m[10+i]<<(8*i); }
    for(int i=0;i<2;i++) if(hzBestS[i]>2147483647u) hzBestS[i]=2147483647u;
    for(int o=0;o<HZO_N;o++){ int v=(m[14+o/4]>>(2*(o&3)))&3; hzOpt[o]=(u8)(v<hzoN[o]?v:hzoDef[o]); }
    hzMode=m[18]&1; hzMap=m[19]<=AR_N?m[19]:0;
}
// ---- the HUD text and the score ----
static const char* hzHudText(void){   // 54 px inside the clock cell: wave, lives (* = endless), enemies; extra counters only when they fit
    static char b[28] EWRAM_BSS; char*e=simCatN(simCat(b,"W"),hzWave); char*phase=e;
    if(hzPhase==0||hzPhase==2){
        simCat(e,hzPhase==0?" READY":" CLEAR");
        if(tw(b,1)>54) simCat(phase,hzPhase==0?" RDY":" CLR");
        return b;
    }
    int left=hzLeft(); e=simCat(e," L");
    if(hzLives==255) e=simCat(e,"*"); else e=simCatN(e,hzLives);
    e=simCatN(simCat(e," "),left);
    if(tw(b,1)>54){   // only oversized transient counters need this compact wave/lives/enemies form; '+' means the counter exceeds its cell
        e=simCatN(simCat(b,"W"),hzWave); *e++='/';
        if(hzLives==255) e=simCat(e,"*"); else if(hzLives>9) e=simCat(e,"+"); else e=simCatN(e,hzLives);
        *e++='/'; if(left>99) e=simCat(e,"+"); else e=simCatN(e,left);
    }
    if(hzInf&&!hzWar){ char*old=e; e=simCatN(simCat(e," I"),hzInf); if(tw(b,1)>54){ e=old; *e=0; } }
    if(hzSquadN()){ char*old=e; e=simCatN(simCat(e," S"),hzAllies()); *e++="FHC"[hzOrder<3?hzOrder:0]; *e=0; if(tw(b,1)>54){ e=old; *e=0; } }
    if(hzCombo>=3){ char*old=e; e=simCatN(simCat(e," X"),hzCombo); if(tw(b,1)>54){ e=old; *e=0; } }
    return b;
}
static const char* hzHudGoal(int maxw,unsigned*key){   // the next unmet finite-run objective, inside the existing idle HUD cell
    *key=0; if(!hzOn) return 0;
    int goalW,goalC,progress,id; const char*shortLabel,*longLabel;
    if(hzScenarioValid(hzScenario)){
        const HzScenario*c=&hzScenarios[hzScenario-1]; goalW=c->waves;
        goalC=c->cures?c->cures:c->clean; progress=c->cures?hzCures:hzClean;
        shortLabel=c->cures?(hzWar?"S":"C"):"N";
        longLabel=c->cures?(hzWar?"YIELD ":"CURE "):"CLEAN "; id=hzScenario+8;
    } else {
        if(hzWar||hzContract<1||hzContract>HZC_N) return 0;
        const HzContract*c=&hzContracts[hzContract-1]; goalW=c->waves; goalC=c->cures;
        progress=hzCures; shortLabel="C"; longLabel="CURE "; id=hzContract;
    }
    int waves=hzLastCleared<goalW?hzLastCleared:goalW;
    if(progress>goalC) progress=goalC;
    *key=(unsigned)id+(unsigned)waves*32u+(unsigned)progress*4096u;
    static char b[28] EWRAM_BSS; char*e;
    if(goalC){
        e=simCatN(simCat(b,"W"),waves); *e++='/'; e=simCatN(e,goalW);
        *e++=' '; e=simCatN(simCat(e,shortLabel),progress); *e++='/'; simCatN(e,goalC);
        if(tw(b,1)<=maxw) return b;
        if(progress<goalC){
            e=simCatN(simCat(b,longLabel),progress); *e++='/'; simCatN(e,goalC);
            if(tw(b,1)>maxw){ e=simCatN(simCat(b,shortLabel),progress); *e++='/'; simCatN(e,goalC); }
            return tw(b,1)<=maxw?b:0;
        }
    }
    e=simCatN(simCat(b,"WAVES "),waves); *e++='/'; simCatN(e,goalW);
    if(tw(b,1)>maxw){ e=simCatN(simCat(b,"W"),waves); *e++='/'; simCatN(e,goalW); }
    return tw(b,1)<=maxw?b:0;
}
// Keep long endless runs inside the existing score/record representations.
static void hzAddScore(u32 points){ hzScore=points>2147483647u-hzScore?2147483647u:hzScore+points; }
static void hzAddReq(int points){ int n=hzReq+points; hzReq=(u16)(n>60000?60000:n); }
static int hzRecordWave(int w){ return w>250?250:w; }
static void hzKillScore(int kind,int cured){   // exCure / exKO: one down. cured: it laughed (else it was knocked out)
    static const u16 pt[XH_N]={0,100,0,0,150,400,3000,200,250};
    int p=pt[kind]; if(!cured) p=p*4/5;
    if(hzWar&&!cured&&lnoteT<=0&&(rnd8()&3)==0){ lnote="TANGO DOWN"; lnoteT=40; }
    if(hzWar) hzAddReq(p/8);   // (requisition points to spend at COMMAND between waves)
    int m=100+25*(hzCombo<12?hzCombo:12); if(hzPerks&(1<<HZP_KING)) m=m*3/2;
    hzAddScore((u32)p*(u32)m/100u); if(hzCombo<250) hzCombo++; hzComboT=(hzPerks&(1<<HZP_KING))?360:200;
    if(cured){ if(hzCures<65535) hzCures++; moodFun=moodClamp(moodFun+((hzPerks&(1<<HZP_CHEER))?10:4)*MOOD_ONE); } else if(hzKills<65535) hzKills++;
    if(kind==XH_BOSS){ lnote=hzWar?"THE GENERAL IS DOWN  +BIG":"PATIENT ZERO IS DOWN  +BIG"; lnoteT=150; sfxPlay(SFX_KO); }
}
static void hzEnd(int res);
static void hzBiteTaken(void){ if(hzOn&&hzBites<255) hzBites++; }
static void hzFunOut(void){   // exBite: Fun ran out
    hzBiteTaken(); if(hzOn&&hzLosses<255) hzLosses++; hzCombo=0; hzComboT=0;
    if(hzLives!=255&&(!hzLives||--hzLives==0)){ hzOutNote=0; hzEnd(0); return; }
    moodFun=moodClamp(60*MOOD_ONE); lstun=50; exIF=140; moodEvent(M_SPOOK); sfxPlay(SFX_NEARLY); if(hzWar&&lhp<60) lhp=60;
    for(int k=0;k<TW_N;k++) if(exHT[k]&&twOn[k]){ s32 dx=hhM[TW_V(k)].fx-lfx, dy=hhM[TW_V(k)].fy-lfy; if((int)((dx*dx+dy*dy)>>8)<(800*800>>8)){ exHS[k]=90; exHA[k]=0; exHW[k]=0; } }   // (the crowd reels back for a moment)
    lnote=hzOutNote?hzOutNote:hzWar?"KNOCKED OUT  A LIFE LOST":"BORED STIFF  A LIFE LOST"; lnoteT=150; hzOutNote=0;
}
// ---- starting and ending a run ----
static int hzCanStart(const char**why){
    if(!hzUnlocked()){ *why=hzWar?"FINISH ALL TEN WAR MISSIONS FIRST":"FINISH ALL FIVE BOREZIES MISSIONS FIRST"; return 0; }
    if(stage<AG_TEEN){ *why=hzWar?"TOO YOUNG FOR A WAR":"TOO YOUNG FOR A HORDE"; return 0; }
    if(curFl||prIn()||prHere()){ *why="NOT FROM UPSTAIRS OR A PRISON CELL"; return 0; }
    if(HH_MAX-hhN<1){ *why="NO ROOM  A SMALLER HOUSEHOLD FIRST"; return 0; }
    return 1;
}
XPF static int hzStartRun(void){   // 1 = it started
    hzNormalizeOptions();
    const char*why; if(!hzCanStart(&why)){ toast(why); return 0; }
    if(exP){ static const char* const yn[2]={"END MISSION AND START","KEEP MY MISSION"};
        if(menu("LEAVE YOUR CURRENT MISSION?",yn,2)!=0) return 0; }
    exHClearAll();
    for(int k=0;k<TW_N;k++){ exHPend[k]=0; exHT[k]=0; exHDie[k]=exHDz[k]=0; }
    hzSquadLimit=TW_N; hzOn=(u8)(hzMode?2:1); twLim=(u8)hzCapMax(); if(twLim<2) twLim=2; twKeep=0;
    hzInf=0; hzInfT=0;
    if(hzWar||hzSquadN()){ int n=hzCapMax()+hzSquadN(); if(n>TW_N) n=TW_N; if(n>HH_MAX-hhN) n=HH_MAX-hhN; twLim=(u8)(n<2?2:n); static const u8 rs[3]={20,255,8}; hzReserves=hzWar?rs[hzOpt[HZO_DROP]<3?hzOpt[HZO_DROP]:0]:8; hzOrder=0; hzFallen=0; hzReq=0; hzStrike=0; hzRecruitT=60; hzOpA=(u8)(rnd8()&7); hzOpB=(u8)(rnd8()&7); hzHoldX=(u8)(lfx>>8); hzHoldY=(u8)(lfy>>8); } hhBakeAll(); ldEnd(); liveInvalidate();   // (a place for each one of the crowd: the first time in a session they are baked, about a second each; the same faces come back after that)
    { int any=0; for(int k=0;k<TW_N;k++) if(twHas[k]&&TW_V(k)>=hhN) any++; hzSquadLimit=(u8)(any>0?any-1:0); if(!any){ hzOn=0; twLim=2; for(int k=2;k<TW_N;k++) twHas[k]=0; toast("NOBODY CAME  THE TOWN IS TOO QUIET"); return 0; } }
    if(exP) exQuit(); /* Only abandon the old mission after visitors were available. */
    for(int k=0;k<TW_N;k++){ twOn[k]=0; twWait[k]=30000; }
    hzStartWave=hzStartW[hzOpt[HZO_START]]; hzWave=hzStartWave; hzLastCleared=hzStartWave-1;
    hzPendingAge=0; hzExtraLeft=0; hzBossLeft=0; hzPerkDue=0; hzOutNote=0; hzPhase=0; hzT=300; hzSpT=0; hzScore=0; hzKills=hzCures=0; hzCombo=0; hzComboT=0; hzPerks=0; hzBites=0; hzClean=hzLosses=hzRGrade=0; hzDeadSeen=0; exIF=60; hzSpawnLeft=0;
    { static const u8 lv[4]={1,3,5,255}; hzLives=lv[hzOpt[HZO_LIVES]]; }
    hzLot=nbOk?nbT.cur:0; hzClock0=(u16)simMin;
    moodFun=moodClamp(85*MOOD_ONE); lstun=0; if(lhp<60) lhp=60;
    arPend=(u8)(hzMap?hzMap+1:(arOn?1:0)); hzSave(); exModal=4; return 1;   // (the arena goes up once the first card is read)
}
static void hzCleanup(void){
    for(int k=0;k<TW_N;k++){ exHPend[k]=0; if(exHT[k]) exHGone(k); else { exHDie[k]=exHDz[k]=0; } }
    hzOn=0; twLim=2; for(int k=0;k<TW_N;k++){ if(k>=2) twHas[k]=0; twOn[k]=0; twWait[k]=(short)(400+k*500); }
    if(hzOpt[HZO_TIME]) simMin=hzClock0;
    exIF=0; if(arOn) arPend=1; hzContractRestore(); liveInvalidate();   // (and the lot comes back after the result card)
}
static int hzRecOk(void){ return !hzContract&&!hzScenario&&hzOpt[HZO_LIVES]!=3&&hzStartWave==1; }   // a practice run (endless lives, or a start past wave 1) leaves no record
static void hzEnd(int res){   // 0 bored stiff, 1 the hundred waves beaten, 2 left the lot, 3 gave up
    if(!hzOn) return;
    int mode=hzOn-1+(hzWar?2:0), wave=hzLastCleared;   // (the wave you were in does not count until it is cleared)
    hzRNew=0; hzRContract=hzContract; hzRScenario=hzScenario; res=hzScenarioFinish(hzContractFinish(res));
    hzRGrade=0; if(hzRScenario&&res==1){ const HzScenario*c=&hzScenarios[hzRScenario-1]; hzRGrade=(u8)(!hzLosses&&hzClean*2>=c->waves&&(!hzWar||!hzFallen)?2:1); }
    hzRes=(u8)res; hzRWave=(u16)wave; hzRMode=(u8)mode; hzRScore=hzScore; hzRKills=hzKills; hzRCures=hzCures;
    if(hzRecOk()){
        if(hzRecordWave(wave)>hzBestW[mode]){ hzBestW[mode]=(u8)hzRecordWave(wave); hzRNew|=1; }
        if(hzScore>hzBestS[mode]){ hzBestS[mode]=hzScore; hzRNew|=2; }
        if(res==1&&mode==0) hzFlags|=1; else if(res==1&&mode==2) hzFlags|=2;
    }
    hzSave(); hzCleanup(); exModal=6; sgDirty=1;
    if(res==1) voxPlay(V_yahoo);
}
static void hzNextWave(void){ if(hzWave<9999) hzWave++; hzPhase=0; hzT=300; }
// The existing five enemy types get their own mixed-wave themes, without
// changing saved option numbers or the separate Front Line progression.
static int hzTheme(int w){
    if(hzScenarioValid(hzScenario)&&!hzOpt[HZO_KIND]&&w>=2&&(w&1)==0) return hzScenarios[hzScenario-1].theme;
    if(hzWar||hzOpt[HZO_KIND]||w<3) return XH_NONE;
    switch(w%10){ case 3:return XH_SPRINT; case 6:return XH_BRUTE; case 8:return XH_SCREAM; case 9:return XH_BLOAT; default:return XH_NONE; }
}
static const char* hzThemeName(int theme){ switch(theme){
    case XH_BORE:return hzWar?"PRIVATE PATROL":"SLOW MARCH";
    case XH_SPRINT:return hzWar?"SCOUT ADVANCE":"QUICK STEP"; case XH_BRUTE:return hzWar?"SERGEANT COLUMN":"HEAVY TRAFFIC";
    case XH_SCREAM:return "NOISE COMPLAINT"; case XH_BLOAT:return "BLOAT PARADE"; default:return 0;
} }
XPF static void hzBegin(void){
    int w=hzWave, n=hzCount(w); hzSpawnLeft=(u16)n; hzBossLeft=0;
    if(hzBossWave(w)){ hzBossLeft=(u8)(1+(w-10)/30); if(hzBossLeft>3) hzBossLeft=3; if(hzBossLeft>hzSpawnLeft) hzSpawnLeft=hzBossLeft; }
    hzPhase=1; hzSpT=20; hzBites=0; hzPendingAge=0; hzExtraLeft=6;
    const char*theme=hzThemeName(hzTheme(w));
    char*e=simCat(exB,"WAVE "); e=simCatN(e,w); if(hzBossLeft) e=simCat(e,hzWar?"  THE GENERAL IS COMING":"  PATIENT ZERO IS COMING"); else { e=simCat(e,"  "); if(theme){ e=simCat(e,theme); e=simCat(e,"  "); } e=simCatN(e,n); e=simCat(e,hzWar?" SOLDIERS":" BOREZIES"); }
    lnote=exB; lnoteT=140; sfxPlay(SFX_BELL);
}
static int hzPick(void){
    int f=hzOpt[HZO_KIND], w=hzWave;
    if(hzBossLeft&&f==0){ hzBossLeft--; return XH_BOSS; }
    if(f==1) return XH_BORE; if(f==2) return XH_SPRINT; if(f==3) return XH_BRUTE;
    int r=rnd8()*100>>8, sp=w>=3?(w-2)*4:0, br=w>=6?(w-5)*3:0, bl=w>=5?(w-4)*2:0, sc=w>=8?(w-7)*2:0; if(sp>40) sp=40; if(br>25) br=25; if(bl>16) bl=16; if(sc>12) sc=12;
    int theme=hzTheme(w); if(theme){ if(r<50) return theme; r=(r-50)*2; }
    if(hzWar){ if(r<br) return XH_BRUTE; if(r<br+sp) return XH_SPRINT; return XH_BORE; }
    if(r<br) return XH_BRUTE; r-=br; if(r<sc) return XH_SCREAM; r-=sc; if(r<bl) return XH_BLOAT; r-=bl; if(r<sp) return XH_SPRINT; return XH_BORE;
}
XPF static void hzClear(void){   // the wave is over
    if(!hzOn||hzPhase!=1) return;   // a duplicate clear must never award credit twice
    if(!hzBites&&hzClean<255) hzClean++;
    int bonus=250*hzWave+(hzBites==0?500:0);
    if(hzPerks&(1<<HZP_KING)) bonus=bonus*3/2; hzAddScore((u32)bonus); hzLastCleared=hzWave;
    hzPhase=2; hzT=360; hzCombo=0; hzComboT=0; if(arOn) arScatter(1);   // (the breather: new barrels and canisters in new places)
    if(hzWar||hzOpt[HZO_DROP]==0){ int mul=(hzPerks&(1<<HZP_LUNCH))?2:1; moodFun=moodClamp(moodFun+30*mul*MOOD_ONE); hpHeal((hzWar?60:30)*mul); sSoc=sSoc<90?sSoc+10:100; }
    char*e=simCat(exB,"WAVE "); e=simCatN(e,hzWave); e=simCat(e," CLEAR  +"); e=simCatN(e,bonus); lnote=exB; lnoteT=150; sfxPlay(SFX_CASH);
    if(hzSquadN()){ for(int k=0;k<TW_N;k++) if(exAlly[k]&&twOn[k]&&!exHDie[k]){ HhSim*a=&hhM[TW_V(k)]; if(!(a->act==HA_SOC&&a->t>=500)) a->hp=HP_MAX; } }
    if(hzWar){ hzStrike=0; hzAddReq(bonus/10); }   // (the squad is patched up, the air strike is spent)
    if(hzContractDue()||hzScenarioDue()||(!hzContract&&!hzScenario&&hzOn==1&&hzWave>=100)){ hzEnd(1); return; }
    if(hzRecOk()){ int m=hzOn-1+(hzWar?2:0); if(hzRecordWave(hzWave)>hzBestW[m]) hzBestW[m]=(u8)hzRecordWave(hzWave); if(hzScore>hzBestS[m]) hzBestS[m]=hzScore; hzSave(); }   // (saved as each wave is cleared: a power cut keeps it)
    if(hzWave%5==0){   // a perk: three of the ones you do not have
        int c[HZP_N], n=0; for(int i=0;i<HZP_N;i++) if(!(hzPerks&(1<<i))&&!(hzWar&&i==HZP_ANTI)) c[n++]=i;
        if(n){ for(int i=0;i<3;i++){ int j=n>0?rnd8()%n:0; hzPerkOpt[i]=(u8)(n>0?c[j]:255); if(n>0){ c[j]=c[--n]; } } exModal=hzWar?7:5; hzPerkDue=hzWar; }
    }
    if(hzWar&&exModal!=7) exModal=7;   // (FRONT LINE: COMMAND between every wave, the perk after it)
}
static int hzInfect(int kind){   // 1 = a life was lost; the caller must stop processing that bite
    if(!hzOn||hzWar) return 0; int v=kind>=0&&kind<XH_N?exHInf[kind]:6; if(hzPerks&(1<<HZP_ANTI)) v=(v+1)/2; if(v<1) v=1;
    hzInfT=240; if(hzInf+v>=100){ hzInf=0; hzOutNote="INFECTED  YOU TURNED  A LIFE LOST"; hzFunOut(); return 1; } hzInf=(u8)(hzInf+v); return 0;
}
static void hzInfCure(void){ if(!hzOn||hzWar) return; hzInf=(u8)(hzInf>8?hzInf-8:0); }   // (curing one keeps you human)
static int hzScreamCall(void){ if(!hzOn||hzWar||hzPhase!=1||!hzExtraLeft||hzSpawnLeft>40||hzLeft()>=hzCount(hzWave)+6) return 0; hzExtraLeft--; hzSpawnLeft++; return 1; }   // a screamer: one more for the wave
static void hzTick(void){   // once per logic step in the life game (main.c, next to exTick)
    if(!hzOn) return;
    if(exIF) exIF--;
    if(nbOk&&nbT.cur!=hzLot){ hzEnd(2); return; }
    if(curFl||prIn()) return;
    if(!(lfr&15)){   // the mutators that hold something still
        if(hzWar||hzOpt[HZO_NEEDS]!=1){ sNrg=sHyg=sCom=100; lfood=100; lbl=0; }
        if(hzOpt[HZO_SPECIAL]==1) lspec=SPEC_MAX; else if(hzOpt[HZO_SPECIAL]==2){ lspec=0; lspecOn=0; }
        if(hzOpt[HZO_TIME]&&!(lfr&63)) simMin=hzOpt[HZO_TIME]==1?720:1380;
        if((hzPerks&(1<<HZP_CHARGE))&&lspec<SPEC_MAX) lspec=lspec+30>SPEC_MAX?SPEC_MAX:lspec+30;
    }
    if(hzComboT&&!--hzComboT) hzCombo=0;
    if(hzInf){ if(hzInfT) hzInfT--; else if(!(lfr&127)) hzInf--; }   // (infection fades when nobody has bitten you for a while)
    if(hzWar&&!(lfr&127)) hpHeal((hzPerks&(1<<HZP_HEART))?4:2);   // (the front line: a little health comes back too)
    if(!(lfr&127)&&!exIF&&moodFunPct()<100) moodFun=moodClamp(moodFun+((hzPerks&(1<<HZP_HEART))?2:1)*MOOD_ONE);   // a little Fun comes back between bites
    if(ldead){ if(!hzDeadSeen){ hzDeadSeen=1; hzFunOut(); } } else hzDeadSeen=0;
    if(!hzOn) return;
    if(hzSquadN()&&!ldead){   // the squad (or the survivors): keep it up to strength while there are recruits to spare
        if(hzRecruitT) hzRecruitT--;
        else if(hzAllies()+hzAllyPending()<hzSquadN()&&hzReserves){
            for(int k=0;k<TW_N;k++){ if(!twHas[k]||TW_V(k)<hhN||twOn[k]||exHT[k]||exHPend[k]) continue; exHPend[k]=XH_ALLY; twWait[k]=0; if(hzReserves!=255) hzReserves--; hzRecruitT=80; break; } } }
    switch(hzPhase){
    case 0: if(hzT&&!--hzT) hzBegin(); break;
    case 1: {
        int pending=hzPending();
        // A custom lot can have no walkable route. Stop cleanly instead of
        // hanging the run forever or awarding an unearned clear.
        if(pending){ if(++hzPendingAge>=1200){ hzEnd(4); return; } }
        else hzPendingAge=0;
        if(hzSpT) hzSpT--;
        else if(hzSpawnLeft>0&&!pending&&hzField()<hzCap()){
            for(int k=0;k<TW_N;k++){ if(!twHas[k]||TW_V(k)<hhN||twOn[k]||exHT[k]||exHPend[k]) continue;
                exHPend[k]=(u8)hzPick(); twWait[k]=0; hzSpawnLeft--; pending=1; { int g=34-hzWave/3; hzSpT=(u16)(g<10?10:g); } break; }
        }
        if(!hzSpawnLeft&&!pending&&!hzField()) hzClear();
        break; }
    case 2: if(hzT&&!--hzT) hzNextWave(); break;
    }
}
static void hzReset(void){ hzContractRestore(); if(hzOn){ hzOn=0; twLim=2; } for(int k=0;k<TW_N;k++){ exHPend[k]=0; exHDie[k]=exHDz[k]=0; } exIF=0; }   // (entering the life game: a run does not survive a load)
static void hzOrderCycle(void){   // FRONT LINE: SELECT gives the squad its next order
    static const char* const n[3]={"SQUAD  FOLLOW ME","SQUAD  HOLD THIS POSITION","SQUAD  CHARGE"};
    hzOrder=(u8)((hzOrder+1)%3); if(hzOrder==1){ hzHoldX=(u8)(lfx>>8); hzHoldY=(u8)(lfy>>8); }
    // A new order replaces the old route immediately. Planning still shares
    // the one-per-step budget in exAllyStay; enemies keep their own routes.
    for(int k=0;k<TW_N;k++) if(exAlly[k]&&twOn[k]&&!exHDie[k]){
        HhSim*s=&hhM[TW_V(k)]; if(s->act==HA_SOC) continue;
        s->pn=s->pi=s->gok=0; s->act=HA_IDLE; exHR[k]=12;
    }
    lnote=n[hzOrder]; lnoteT=70; sfxPlay(SFX_POP);
}
static const char* const hzOpAN[8]={"SILENT","BROKEN","GOLDEN","SOGGY","ANGRY","POLITE","HEDGED","MIDNIGHT"}, * const hzOpBN[8]={"PRIVET","TROWEL","BIRDBATH","GNOME","LAWN","CASSEROLE","DRAWBRIDGE","BISCUIT"};
static const char* hzOpName(void){ static char b[32]; char*e=simCat(b,"OPERATION "); e=simCat(e,hzOpAN[hzOpA&7]); *e++=' '; simCat(e,hzOpBN[hzOpB&7]); return b; }   // a codename for the run: OPERATION SOGGY GNOME
static int hzTrainTarget(void){   // a lieutenant must not block the rest of the squad's promotions
    int best=-1, kills=-1;
    for(int k=0;k<TW_N;k++) if(exAlly[k]&&twOn[k]&&!exHDie[k]&&exAKills[k]<12&&exAKills[k]>kills){
        const HhSim*s=&hhM[TW_V(k)]; if(s->act==HA_SOC&&s->t>=500) continue;
        best=k; kills=exAKills[k];
    }
    return best;
}
static void hzSquadReport(void){
    char title[32], labels[TW_N][28]; const char*items[TW_N+2]; int n=0;
    char*e=simCat(title,"RESERVES ");
    e=hzReserves==255?simCat(e,"ENDLESS"):simCatN(e,hzReserves);
    e=simCat(e,"  INCOMING "); simCatN(e,hzAllyPending());
    for(int k=0;k<TW_N;k++) if(exAlly[k]&&twOn[k]&&!exHDie[k]){
        const HhSim*s=&hhM[TW_V(k)]; char*q=simCat(labels[n],exARankNm[exARank(exAKills[k])]);
        *q++=' '; q=simCat(q,s->name);
        if(s->act==HA_SOC&&s->t>=500) simCat(q,"  DOWN");
        else simCatN(simCat(q,"  HP "),s->hp);
        items[n]=labels[n]; n++;
    }
    if(!n) items[n++]="NO SQUAD ON THE FIELD";
    items[n++]="BACK TO COMMAND"; menu(title,items,n);
}
XPF static void hzCommandCard(void){   // FRONT LINE, between waves: spend REQUISITION on the squad and the next wave, then the perk if one is due
    static const char* const it[6]={"MEDICS  HEAL ALL  80","TRAIN  PROMOTE ONE  100","RECRUITS  +6  90","AIR STRIKE  200","SQUAD REPORT","NEXT WAVE  GO"};
    static const u16 cost[4]={80,100,90,200};
    for(;;){
        char t[32];
        char*e=simCat(t,"COMMAND  REQUISITION "); simCatN(e,hzReq);
        int c=menu(t,it,6); if(c<0||c==5) break;
        if(c==4){ hzSquadReport(); continue; }
        if(hzReq<cost[c]){ toast("NOT ENOUGH REQUISITION"); continue; }
        if(c==0){
            int need=lhp<HP_MAX||moodFun<100*MOOD_ONE;
            for(int k=0;k<TW_N;k++) if(exAlly[k]&&twOn[k]&&!exHDie[k]){ const HhSim*s=&hhM[TW_V(k)]; if(s->hp<HP_MAX&&!(s->act==HA_SOC&&s->t>=500)) need=1; }
            if(!need){ toast("EVERYONE IS ALREADY PATCHED UP"); continue; }
            hpHeal(100); moodFun=moodClamp(100*MOOD_ONE);
            for(int k=0;k<TW_N;k++) if(exAlly[k]&&twOn[k]&&!exHDie[k]){ HhSim*s=&hhM[TW_V(k)]; if(!(s->act==HA_SOC&&s->t>=500)) s->hp=HP_MAX; }
            toast("MEDICS PATCH EVERYONE UP"); }
        else if(c==1){ int bk=hzTrainTarget();
            if(bk<0){ toast("NO RECRUIT CAN BE PROMOTED"); continue; }
            { static const u8 th[3]={3,7,12}; int r=exARank(exAKills[bk]); exAKills[bk]=th[r]; char*q=simCat(exB,exARankNm[r+1]); *q++=' '; q=simCat(q,hhM[TW_V(bk)].name); simCat(q,"  PROMOTED"); toast(exB); } }
        else if(c==2){
            if(!hzSquadN()){ toast("SOLO RUN  NO RECRUITS NEEDED"); continue; }
            if(hzReserves==255){ toast("THE RESERVES ARE ENDLESS"); continue; }
            if(hzReserves>244){ toast("NOT ENOUGH ROOM FOR SIX RECRUITS"); continue; }
            hzReserves=(u8)(hzReserves+6); toast("SIX MORE RECRUITS ARE COMING"); }
        else { if(hzStrike){ toast("THE STRIKE IS ALREADY CALLED"); continue; } hzStrike=1; toast("AIR STRIKE CALLED  THE NEXT WAVE STARTS HURT"); }
        hzReq=(u16)(hzReq-cost[c]); sfxPlay(SFX_CASH);
    }
    if(hzPerkDue){ hzPerkDue=0; hzPerkCard(); }
}
// ---- the set-up screen ----
static void hzPill(int x,int y,const char*s,int on){ int w=tw(s,1)+8; s2rr(x,y,w,9,on?GOLD:RGB(10,20,30)); s2rr(x+1,y+1,w-2,7,on?RGB(13,18,28):RGB(3,9,17)); text(x+4,y+1,s,on?WHITE:RGB(17,29,31),1); }
// From the ordinary Horde setup, R opens six finite arena contracts.
// A earned medal is separate from the original 100-wave/endless records.
static int hzContractPick(void){
    const char*items[HZC_N]; char labels[HZC_N][32];
    for(int i=0;i<HZC_N;i++){ char*e=simCat(labels[i],hzContractMedal(i+1)?"+ ":"- "); simCat(e,hzContracts[i].name); items[i]=labels[i]; }
    int c=menu("HORDE CONTRACTS",items,HZC_N); if(c<0||c>=HZC_N) return 0;
    static const char* const yn[2]={"START CONTRACT","BACK"};
    if(menu(hzContracts[c].rules,yn,2)!=0) return 0;
    if(hhN>=HH_MAX-1&&hzContracts[c].needs>=2){ toast("MAKE ROOM FOR A SURVIVOR FIRST"); return 0; }
    return c+1;
}
static int hzScenarioPick(void){
    const char*items[6]; int first=hzWar?6:0;
    for(int i=0;i<6;i++) items[i]=hzScenarios[first+i].name;
    int n=menu(hzWar?"FRONT LINE OPERATIONS":"BOREZIES OUTBREAKS",items,6);
    if(n<0||n>=6) return 0;
    const HzScenario*c=&hzScenarios[first+n];
    char team[40]; const char*review[8];
    int requested=hzWar?(c->opt[HZO_NEEDS]==0?3:c->opt[HZO_NEEDS]==1?2:0):(c->opt[HZO_NEEDS]>=2?c->opt[HZO_NEEDS]-1:0);
    int room=HH_MAX-hhN-1; if(room<0) room=0; if(room>requested) room=requested;
    char*e=simCatN(simCat(team,"TEAM ROOM "),room); e=simCatN(simCat(e," OF "),requested); simCat(e,"  SUBJECT TO VISITORS");
    review[0]=c->brief; review[1]=c->hint; review[2]=team;
    review[3]="CLEAN = NO ENEMY HIT OR LIFE LOST";
    review[4]="A GRADE: NO LIFE LOST, HALF CLEAN";
    review[5]=hzWar?"A NEEDS NO SQUAD LOSS  NO SAVED MEDAL":"REPLAYABLE  NO SAVED MEDAL";
    review[6]="START THIS RUN"; review[7]="BACK";
    for(;;){ int pick=menu(c->name,review,8); if(pick<0||pick==7) return 0;
        if(pick==6){
            if(!hzWar&&c->opt[HZO_NEEDS]>=2&&hhN>=HH_MAX-1){ toast("MAKE ROOM FOR A SURVIVOR FIRST"); return 0; }
            return first+n+1;
        }
    }
}
XPF static int hzSetup(void){   // 1 = a run starts (the pause menu closes behind it)
    hzNormalizeOptions();
    const char*why; if(!hzCanStart(&why)){ toast(why); return 0; }
    int sel=HZO_N+2, top=0, rows=HZO_N+3; u16 prev=keyNow(); u32 cnt=0; int dirty=1;   // (rows: MODE, MAP, the mutators, START)
    for(;;){
        u16 k=keyNow(), pr=k&~prev; prev=k; cnt++;
        if(pr&(K_B|K_START)){ hzSave(); return 0; }
        if(pr&K_L){ int c=hzScenarioPick();
            if(c&&hzScenarioApply(c)){ if(hzStartRun()) return 1; hzContractRestore(); }
            dirty=1; prev=keyNow(); continue; }
        if(!hzWar&&(pr&K_R)){ int c=hzContractPick();
            if(c&&hzContractApply(c)){ if(hzStartRun()) return 1; hzContractRestore(); }
            dirty=1; prev=keyNow(); continue; }
        if(pr&K_DOWN){ sel=(sel+1)%rows; dirty=1; } if(pr&K_UP){ sel=(sel+rows-1)%rows; dirty=1; }
        if(pr&(K_LEFT|K_RIGHT)){ int d=(pr&K_RIGHT)?1:-1;
            if(sel==0){ hzMode^=1; dirty=1; }
            else if(sel==1){ hzMap=(u8)((hzMap+d+AR_N+1)%(AR_N+1)); dirty=1; }
            else if(sel<=HZO_N+1){ int o=sel-2; hzCycleOpt(o,d); dirty=1; } }
        if(pr&K_SEL){ for(int o=0;o<HZO_N;o++) hzOpt[o]=hzoDef[o]; hzMode=0; hzMap=0; dirty=1; }
        if(pr&K_A){ if(sel==HZO_N+2){ hzSave(); if(hzStartRun()) return 1; dirty=1; prev=keyNow(); continue; } if(sel==0){ hzMode^=1; dirty=1; } else if(sel==1){ hzMap=(u8)arPick(hzMap); dirty=1; prev=keyNow(); } else if(sel<=HZO_N+1){ int o=sel-2; hzCycleOpt(o,1); dirty=1; } }
        if(!dirty&&(cnt&15)){ vsync(); continue; }
        dirty=0;
        if(sel<top) top=sel; if(sel>=top+9) top=sel-8;
        stBack(hzTitle(),(int)cnt);
        for(int r=0;r<9&&top+r<rows;r++){ int i=top+r, y=21+r*11, on=i==sel;
            if(on) s2grad(8,y-1,224,11,6,16,26,3,9,17);
            if(i==0){ text(14,y,"MODE",on?WHITE:GOLD,1); text(229-tw(hzMode?"ENDLESS":"100 WAVES",1),y,hzMode?"ENDLESS":"100 WAVES",on?WHITE:RGB(14,30,10),1); continue; }
            if(i==1){ const char*v=hzMap?arNm[hzMap-1]:"YOUR OWN LOT"; text(14,y,"MAP",on?WHITE:RGB(20,26,31),1); int x=229-tw(v,1); text(x,y,v,on?WHITE:hzMap?RGB(31,24,8):RGB(17,29,31),1); if(on){ text(x-8,y,"<",GOLD,1); text(229+2,y,">",GOLD,1); } continue; }
            if(i==HZO_N+2){ text(14,y,hzWar?"START THE BATTLE":"START THE HORDE",on?WHITE:GOLD,1); if(on) text(229-tw("A",1),y,"A",GOLD,1); continue; }
            int o=i-2; const char*v=hzChOf(o,hzOpt[o]); u16 vc=hzOpt[o]==hzoDef[o]?RGB(17,29,31):RGB(31,24,8);
            text(14,y,hzNmOf(o),on?WHITE:RGB(20,26,31),1);
            { int x=229-tw(v,1); text(x,y,v,on?WHITE:vc,1); if(on){ text(x-8,y,"<",GOLD,1); text(229+2,y,">",GOLD,1); } } }
        rect(8,121,224,1,RGB(14,26,31));
        if(sel>=2&&sel<=HZO_N+1) text(12,125,hzDescOf(sel-2),RGB(20,26,31),1); else if(sel==0) text(12,125,"A HUNDRED WAVES TO WIN  OR NO END AT ALL",RGB(20,26,31),1); else if(sel==1) text(12,125,hzMap?arBl[hzMap-1]:"YOUR OWN LOT  A  PICKS A MAP WITH A PICTURE",RGB(20,26,31),1); else text(12,125,hzWar?"L: SIX OPERATIONS  A: CUSTOM BATTLE":"L: SIX OUTBREAKS  R: SIX CONTRACTS",RGB(20,26,31),1);
        { char b[40]; char*e=simCat(b,hzMode?"BEST ENDLESS  WAVE ":"BEST 100  WAVE "); int bi=hzMode+(hzWar?2:0); e=simCatN(e,hzBestW[bi]); if(hzBestW[bi]==250) e=simCat(e,"+"); if(!hzWar){ e=simCat(e,"  SCORE "); simCatN(e,(int)hzBestS[bi]); } text(12,134,b,GOLD,1); }
        if(hzWar){ const char*a="A PICK",*b="< > CHANGE",*c="L OPERATIONS"; int x=5; s2pill(x,147,tw(a,1)+10,a); x+=tw(a,1)+14; s2pill(x,147,tw(b,1)+10,b); x+=tw(b,1)+14; s2pill(x,147,tw(c,1)+10,c); }
        else { const char*a="A PICK",*b="L OUTBREAKS",*c="R CONTRACTS"; int x=5; s2pill(x,147,tw(a,1)+10,a); x+=tw(a,1)+14; s2pill(x,147,tw(b,1)+10,b); x+=tw(b,1)+14; s2pill(x,147,tw(c,1)+10,c); }
        present();
    }
}
// ---- the cards: the run starts (exModal 4), a perk (5), the run is over (6) ----
XPF static void hzIntroCard(void){
    u16 prev=keyNow(); u32 cnt=0;
    for(;;){
        u16 k=keyNow(), pr=k&~prev; prev=k; cnt++;
        if(pr&(K_A|K_B|K_START)) return;
        if(cnt>1&&(cnt&31)){ exBannerLive(hzWar?XP_WAR:XP_ZOMB,3,3,234,19,(int)cnt,hzTitle(),0); continue; }   // (the card does not change: only its banner moves)
        stBack(hzTitle(),(int)cnt); exBanner(hzWar?XP_WAR:XP_ZOMB,3,3,234,19,(int)cnt,hzTitle(),0);
        s2rr(8,22,224,118,RGB(16,27,31)); s2rr(9,23,222,116,RGB(2,6,13)); s2grad(10,24,220,114,3,9,19,1,4,10);
        { int pk=hzWar?XP_WAR:XP_ZOMB; exIcon(pk,16,30,4,xPk[pk].b); }
        if(hzScenarioValid(hzScenario)){ const HzScenario*c=&hzScenarios[hzScenario-1];
            text(60,30,c->name,GOLD,1); text(60,40,c->brief,RGB(17,29,31),1);
        } else if(hzWar){ text(60,30,hzOpName(),GOLD,1); text(60,40,hzOn==1?"A HUNDRED WAVES  EASTERN ARMY":"ENDLESS  EASTERN ARMY",RGB(17,29,31),1); } else { text(60,30,hzContract?hzContracts[hzContract-1].name:hzOn==1?"A HUNDRED WAVES":"ENDLESS",GOLD,1); text(hzContract?16:60,hzContract?77:40,hzContract?hzContracts[hzContract-1].rules:"BOREZIES  PUNCH OR CHEER THEM UP",RGB(17,29,31),1); }
        { char b[40]; char*e=simCat(b,"START AT WAVE "); simCatN(e,hzStartWave); e=simCat(e,"  "); simCat(e,hzMap?arNm[hzMap-1]:"YOUR LOT"); text(60,52,b,WHITE,1); }
        { char b[40]; char*e=simCat(b,hzLives==255?"ENDLESS LIVES":"LIVES  "); if(hzLives!=255) e=simCatN(e,hzLives); if(hzWar||hzScenario){ e=simCat(e,"  TEAM "); simCatN(e,hzSquadN()); } text(60,62,b,WHITE,1); }
        rect(14,72,212,1,RGB(14,26,31));
        if(hzScenarioValid(hzScenario)){ const HzScenario*c=&hzScenarios[hzScenario-1];
            text(16,77,c->hint,RGB(31,24,8),1);
            text(16,88,"CLEAN = NO ENEMY HIT OR LIFE LOST",RGB(20,26,31),1);
            text(16,99,hzWar?"SELECT ORDERS  KIND WORDS TO YIELD":"L GUARDS  KIND WORDS CURE THE DAZED",RGB(20,26,31),1);
            text(16,110,"A GRADE: NO LIFE LOST, HALF CLEAN",RGB(17,29,31),1);
            text(16,121,hzWar?"A ALSO NEEDS NO SQUAD LOSS  NO MEDAL":"REPLAYABLE  NORMAL RECORDS UNAFFECTED",RGB(17,29,31),1);
        } else { int y=hzContract?87:77; for(int o=0;o<HZO_N&&y<118;o++) if(hzOpt[o]!=hzoDef[o]&&o!=HZO_START&&o!=HZO_LIVES){ char b[40]; char*e=simCat(b,hzNmOf(o)); e=simCat(e,"  "); simCat(e,hzChOf(o,hzOpt[o])); text(16,y,b,RGB(31,24,8),1); y+=9; }
          if(y==77) text(16,77,"EVERYTHING AS IT COMES",RGB(20,26,31),1);
          if(hzContract) text(16,121,"EARN A MEDAL  NORMAL RECORDS UNAFFECTED",RGB(17,29,31),1);
          else if(hzOpt[HZO_LIVES]==3||hzStartWave!=1) text(16,121,"PRACTICE RUN  NO RECORD",RGB(31,12,8),1); else text(16,121,hzWar?(hzSquadN()?"SELECT GIVES ORDERS  L GUARDS":"HOLD L TO GUARD  HIYAH MEANS SWING"):"HOLD L TO GUARD  GROAN MEANS BITE",RGB(20,26,31),1); }
        s2pill(5,147,40,"A GO");
        present();
    }
}
static int hzTakePerk(int p){
    if(p<0||p>=HZP_N||(hzPerks&(1u<<p))) return 0;
    hzPerks|=(u16)(1u<<p);
    if(p==HZP_WIND&&hzLives!=255&&hzLives<250) hzLives++;
    if(p==HZP_CHARGE) lspec=SPEC_MAX;
    if(p==HZP_HEART){ moodFun=moodClamp(100*MOOD_ONE); if(hzWar) hpHeal(100); }
    return 1;
}
XPF static void hzPerkCard(void){
    int sel=0; u16 prev=keyNow(); u32 cnt=0; int n=0; for(int i=0;i<3;i++) if(hzPerkOpt[i]<HZP_N) n++;
    if(!n) return;
    for(;;){
        u16 k=keyNow(), pr=k&~prev; prev=k; cnt++;
        if(pr&K_DOWN) sel=(sel+1)%n; if(pr&K_UP) sel=(sel+n-1)%n;
        if(pr&K_A){ int p=hzPerkOpt[sel]; if(hzTakePerk(p)) sfxPlay(SFX_STICK); return; }
        if(cnt>1&&!(pr&(K_UP|K_DOWN))&&(cnt&15)){ exBannerLive(hzWar?XP_WAR:XP_ZOMB,3,3,234,19,(int)cnt,"A PERK",0); continue; }
        stBack("A PERK",(int)cnt); exBanner(hzWar?XP_WAR:XP_ZOMB,3,3,234,19,(int)cnt,"A PERK",0);
        s2rr(8,22,224,118,RGB(16,27,31)); s2rr(9,23,222,116,RGB(2,6,13)); s2grad(10,24,220,114,3,9,19,1,4,10);
        { char b[28]; char*e=simCat(b,"WAVE "); e=simCatN(e,hzWave); simCat(e," CLEAR"); text(16,30,b,GOLD,1); } text(16,40,"PICK ONE  IT STAYS FOR THE RUN",RGB(17,29,31),1);
        for(int i=0;i<n;i++){ int y=56+i*26, on=i==sel, p=hzPerkOpt[i]; if(on) s2grad(12,y-3,216,24,6,16,26,3,9,17);
            text(18,y,hzPerkNm[p],on?WHITE:GOLD,1); text(18,y+10,hzPerkDsOf(p),on?RGB(20,28,31):RGB(14,22,28),1); }
        s2pill(5,147,tw("A TAKE IT",1)+10,"A TAKE IT");
        present();
    }
}
XPF static void hzResultCard(void){
    u16 prev=keyNow(); u32 cnt=0;
    for(;;){
        u16 k=keyNow(), pr=k&~prev; prev=k; cnt++;
        if(cnt>30&&(pr&(K_A|K_B|K_START))) return;
        { const char*rt=hzRScenario?(hzRes==1?"FIELD MISSION COMPLETE":"FIELD MISSION OVER"):hzRContract?(hzRes==1?"CONTRACT COMPLETE":"CONTRACT OVER"):hzWar?(hzRes==1?"THE HEDGE HOLDS":"BATTLE OVER"):(hzRes==1?"HORDE BEATEN":"HORDE OVER"); stBack(rt,(int)cnt); exBanner(hzWar?XP_WAR:XP_ZOMB,3,3,234,19,(int)cnt,rt,0); }
        s2rr(8,22,224,118,RGB(16,27,31)); s2rr(9,23,222,116,RGB(2,6,13)); s2grad(10,24,220,114,3,9,19,1,4,10);
        if(hzRes==1) stSparkle(cnt,12,26,216,100);
        { int pk=hzWar?XP_WAR:XP_ZOMB; exIcon(pk,16,30,4,xPk[pk].b); }
        text(60,30,hzRScenario?hzScenarios[hzRScenario-1].name:hzRContract?hzContracts[hzRContract-1].name:hzRes==1?"A HUNDRED WAVES  DONE":hzRes==0?(hzWar?"KNOCKED OUT":"BORED STIFF"):hzRes==2?"YOU LEFT THE LOT":hzRes==4?"NO WALKABLE ENEMY ROUTE":"YOU GAVE UP",hzRes==1?GOLD:WHITE,1);
        { char b[12]; text(60,42,"WAVES CLEARED",WHITE,1); simCatN(b,hzRWave); text(60,53,b,WHITE,2); }
        rect(14,72,212,1,RGB(14,26,31));
        { char b[40]; char*e=simCat(b,"SCORE  "); simCatN(e,(int)hzRScore); text(16,78,b,GOLD,1); if(hzRNew&2) text(229-tw("NEW BEST",1),78,"NEW BEST",RGB(10,28,12),1); }
        { char b[44]; char*e=simCat(b,hzWar?"DOWN  ":"KNOCKED OUT  "); e=simCatN(e,hzRKills); e=simCat(e,hzWar?"  YIELDED  ":"   CHEERED UP  "); e=simCatN(e,hzRCures); if(hzWar){ e=simCat(e,"  LOST  "); simCatN(e,hzFallen); } text(16,90,b,RGB(20,26,31),1); }
        if(hzRScenario){ const HzScenario*c=&hzScenarios[hzRScenario-1]; char b[44];
            char*e=simCatN(simCat(b,"W "),hzRWave); *e++='/'; e=simCatN(e,c->waves);
            if(c->cures){ e=simCatN(simCat(e,hzWar?"  YIELD ":"  CURE "),hzRCures); *e++='/'; e=simCatN(e,c->cures); }
            e=simCatN(simCat(e,"  CLEAN "),hzClean); if(c->clean){ *e++='/'; simCatN(e,c->clean); }
            text(16,102,b,RGB(20,26,31),1);
        } else if(hzRContract){ const HzContract*c=&hzContracts[hzRContract-1]; char b[40]; char*e=simCat(b,"GOAL  "); e=simCatN(e,hzRWave); e=simCat(e,"/"); e=simCatN(e,c->waves); e=simCat(e," WAVES"); if(c->cures){ e=simCat(e,"  "); e=simCatN(e,hzRCures); e=simCat(e,"/"); e=simCatN(e,c->cures); simCat(e," CURES"); } text(16,102,b,RGB(20,26,31),1); }
        else { char b[40]; char*e=simCat(b,"BEST WAVE  "); e=simCatN(e,hzBestW[hzRMode]); if(hzBestW[hzRMode]==250) simCat(e,"+"); if(hzRNew&1) text(229-tw("NEW BEST",1),102,"NEW BEST",RGB(10,28,12),1); text(16,102,b,RGB(20,26,31),1); }
        if(hzRScenario){ const char*msg=hzRes==1?(hzRGrade==2?"GRADE A  EXEMPLARY FIELD WORK":"GRADE B  OBJECTIVE COMPLETE"):hzRes==5?"OBJECTIVE MISSED  REPLAY TO IMPROVE":hzRes==4?"NO WALKABLE ENEMY ROUTE":hzRes==2?"YOU LEFT THE LOT":hzRes==3?"YOU GAVE UP":hzWar?"KNOCKED OUT":"BORED STIFF";
            text(16,118,msg,hzRes==1?GOLD:RGB(17,29,31),1);
        } else if(hzRContract){ const char*msg=hzRes==1?(hzRNew&4?"NEW MEDAL EARNED":"MEDAL ALREADY EARNED"):hzRes==5?"CURE GOAL MISSED  TRY AGAIN":hzRes==4?"NO WALKABLE ENEMY ROUTE":hzRes==2?"YOU LEFT THE LOT":hzRes==3?"YOU GAVE UP":"BORED STIFF"; text(16,118,msg,hzRes==1?GOLD:RGB(17,29,31),1); }
        else if(hzWar&&hzFallen){ char b[44]; char*e=simCat(b,"BOOT HILL  "); for(int i=0;i<hzFallen&&i<3;i++){ if(i) *e++=' '; e=simCat(e,hzFallenNm[i]); } if(hzFallen>3) simCat(e," ..."); text(16,118,b,WHITE,1); }
        else if(hzRes==1){ text(16,118,hzWar?"THE HEDGE IS SAFE  FOR NOW":"THE TOWN IS SAFE  FOR NOW",WHITE,1); }
        else text(16,118,hzRNew?"A PERSONAL BEST":hzWar?"THE ARMY WILL BE BACK":"THEY WILL BE BACK",RGB(17,29,31),1);
        s2pill(5,147,40,"A OK");
        present();
    }
}
