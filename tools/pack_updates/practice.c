#include "../../source/rival_circuit.h"
/* One-round practice uses the same match controller, pauses and result
   banners as the ladder. The round ends via normal cleanup BEFORE either
   win/continue route. No ladder event or save is issued here.
   The marker uses byte 484 of bzHW, a retired 45x45 circle table. Its row
   10, column 34 is above the triangle written on the first BALLZ launch. */
#define trial (*(volatile unsigned char*)0x02001840)
#define menu ((int(*)(const char*,const char*const*,int))0x098e8469)
#define ladder ((const char*const*)0x098e3d58)
/* While fighting, bits 0..3 select a rival. Comeback starts at 25 HP, while
   Circuit requests a single full-health round. Finishing either records
   32 + player round wins in this byte, bypassing ladder events and saves.
   Quitting the VS card or the pause screen never reaches that hook. */
enum { COMEBACK = 16, COMPLETE = 32, CIRCUIT = 64 };
static const char *const results[]={"REMATCH","CHANGE RIVAL","LEAVE PRACTICE"};
static const char *const briefing[]={"25 VS 100 HP / L OR R GUARDS","25 VS 100 HP / R GUARDS"};
static const char *const circuits[]={"LOCAL OPEN / 3","CLUB CUP / 3","MASTERS / 3",
                                    "COMEBACK CUP / 5","GRAND CIRCUIT / 9"};
_Static_assert(sizeof circuits/sizeof *circuits==BF_CIRCUITS,"circuit menu");
#define CIRCUIT_CODE __attribute__((section(".scout_code"),noinline))
typedef struct {
    BfCircuit run;
    char sheet[BF_CIRCUIT_MAX*2];  /* one W/L/- per bout, separated by spaces */
} CircuitCard;
#define backdrop ((void(*)(const char*))0x08038fed)
#define banner ((void(*)(int,int,int,const char*,const char*))0x08050281)
#define text ((int(*)(int,int,const char*,unsigned short,int))0x0300072d)

static const char scout_tips[9][40] __attribute__((section(".scout_data")))={
    "Slow approach. Jab as he steps in.",
    "Quick feet. Guard, then punch.",
    "Heavy hits. Block before you answer.",
    "Keep room to step back after a kick.",
    "Slow and strong. Let him miss first.",
    "Fastest rival. Guard his approach.",
    "Fast pressure. Hold the ring center.",
    "Strong counters. Use short attacks.",
    "Frequent guard. Throw close with A+B."
};

static CIRCUIT_CODE int circuit_menu(const char *heading,const char *const *options,int count,
                                     int mode,const CircuitCard *card,int rival,int report){
    backdrop("BORTUA FIGHTER");
    banner(3,30,card?30*card->run.card:0,"RIVAL CIRCUIT","BORTUA FIGHTER");
    if(card)text(10,38,circuits[card->run.card],0x7fff,1);
    if(mode>=0)text(165,38,mode?"BALLZ 3D":"ARCADE 2D",0x7fff,1);
    if(report){
        text(10,108,scout_tips[rival],0x7fff,1);
        text(10,122,mode?"R guards.":"L or R guards.",0x5ef7,1);
        text(10,135,"A+B up close throws.",0x5ef7,1);
    }else{
        if(card){
            text(10,114,"BOUT RESULTS",0x233f,1);
            text(77,114,card->sheet,0x7fff,1);
        }
        if(rival>=0){
            text(10,126,"RIVAL SCOUT",0x233f,1);
            text(10,136,scout_tips[rival],0x7fff,1);
        }else text(10,129,"One round per rival. Win a majority.",0x7fff,1);
    }
    if(card && rival>=0 && bfCircuitRule(&card->run)==BF_RULE_COMEBACK)
        text(10,148,"25 VS 100 HP",0x233f,1);
    else if(card && card->run.card==3)
        text(10,148,"Win 3 of 5. Finale starts at 25 HP.",0x5ef7,1);
    else if(card && card->run.card==4)
        text(10,148,"Win 5 of 9. No ladder records.",0x5ef7,1);
    else text(10,148,"No ladder records.",0x5ef7,1);
    return menu(heading,options,count);
}

static unsigned play_round(int mode, int marker){
    trial=marker;
    /* Both entries apply and restore the session costume. */
    ((void(*)(void))(mode?BALLZ_ENTRY:ARCADE_ENTRY))();
    unsigned result=trial;
    trial=0;
    return result;
}

static char *copy_label(char *out,const char *in){
    while((*out=*in++))++out;
    return out;
}

static CIRCUIT_CODE int play_circuit(int mode,int chosen){
    static const char *const quit[]={"KEEP FIGHTING","LEAVE CIRCUIT"};
    static const char *const finish[]={"RUN IT BACK","CHANGE CIRCUIT","FIGHT MODES"};
    static const char *const back[]={"BACK TO MATCHUP"};
    CircuitCard card;
    BfCircuit *run=&card.run;
    if(!bfCircuitStart(run,chosen))return -1;
    int length=bfCircuitLength(run);
    for(int i=0;i<length;i++){card.sheet[2*i]='-';card.sheet[2*i+1]=' ';}
    card.sheet[2*length-1]=0;

    char heading[32],opponent[40];
    copy_label(heading,"BOUT 1/3   WINS 0/3");
    heading[7]=heading[18]='0'+length;
    while(run->bout<length){
        int rival=bfCircuitRival(run);
        int handicap=bfCircuitRule(run)==BF_RULE_COMEBACK;
        char *end=copy_label(opponent,ladder[5*rival]);
        if(handicap)copy_label(end," / 25 HP");
        const char *choices[]={opponent,"SCOUTING REPORT",quit[1]};
        heading[5]='1'+run->bout;
        heading[16]='0'+run->wins;
        int choice=circuit_menu(heading,choices,3,mode,&card,rival,0);
        if(choice==1){
            circuit_menu("RIVAL SCOUT",back,1,mode,&card,rival,1);
            continue;
        }
        if(choice==0){
            int marker=(CIRCUIT | (handicap?COMEBACK:0))+rival+1;
            unsigned result=play_round(mode,marker);
            if(result>=COMPLETE && result<CIRCUIT){
                int won=result>COMPLETE;
                card.sheet[2*run->bout]=won?'W':'L';
                bfCircuitResult(run,won);
                continue;
            }
        }
        if(circuit_menu("LEAVE THIS RUN?",quit,2,mode,&card,-1,0)==1)return 1;
    }
    const char *verdict=run->wins==length?"CIRCUIT SWEEP ":
                        run->wins>=bfCircuitTarget(run)?"CIRCUIT WON ":"CIRCUIT LOST ";
    char *end=copy_label(heading,verdict);
    *end++='0'+run->wins;*end++='/';*end++='0'+length;*end=0;
    return circuit_menu(heading,finish,3,mode,&card,-1,0);
}

static void choose_circuit(const char *const *modes){
    for(;;){
        int mode=circuit_menu("RIVAL CIRCUIT",modes,2,-1,0,-1,0);
        if(mode<0)return;
        for(;;){
            int card=circuit_menu("WIN A MAJORITY OF BOUTS",circuits,BF_CIRCUITS,mode,0,-1,0);
            if(card<0)break;
            int next;
            do {next=play_circuit(mode,card);} while(next==0);
            if(next!=1)return;
        }
    }
}

/* Survival borrows Circuit's single-round controllers. Only completed
   bouts consume kits. Scores live in choose_mode's stack frame. */
enum { SURVIVORS=9, KITS=3, GOLD=0x233f, MINT=0x63ca, WHITE=0x7fff };
typedef struct {
    int mode,wins,kits,score;
    unsigned char points[SURVIVORS];
} Survival;

static CIRCUIT_CODE void stat(int x,const char *label,int number,int color){
    char line[20];
    char *p=copy_label(line,label);
    *p++='0'+(number>=10);
    *p++='0'+(number>=10?number-10:number);
    *p=0;
    text(x,38,line,color,1);
}

static CIRCUIT_CODE void survival_card(const Survival *s,int best,int lost){
    backdrop("BORTUA FIGHTER");
    banner(3,30,30*s->wins,"SURVIVAL","BORTUA FIGHTER");
    text(10,38,s->mode?"BALLZ 3D":"ARCADE 2D",WHITE,1);
    char kits[7];
    copy_label(kits,"KITS 0");
    kits[5]+=s->kits;
    text(67,38,kits,MINT,1);
    stat(118,"SCORE ",s->score,GOLD);
    stat(183,"BEST ",best,WHITE);
    /* Nine slots in the same back buffer used by the native menu.
       One bar per point, a bright outline for the next opponent. */
    unsigned short *fb=(unsigned short*)0x02027270;
    for(int i=0;i<SURVIVORS;i++){
        int edge=i==s->wins?(lost?0x39bf:WHITE):0x4d66;
        for(int y=0;y<7;y++)for(int x=0;x<22;x++){
            int c=0x1c83;
            if(x==0||y==0||x==21||y==6)c=edge;
            else if(y!=3 && i<s->wins){
                if(s->points[i]==2)c=GOLD;
                else if(y>3)c=MINT;
            }
            fb[(115+y)*240+13+i*24+x]=c;
        }
    }
    if(s->wins<SURVIVORS){
        text(10,127,scout_tips[s->wins],WHITE,1);
        text(10,138,s->mode?"R guards.":"L or R guards.",MINT,1);
        text(86,138,"A+B throws up close.",MINT,1);
        text(10,148,lost?"Defeated by":s->wins==8?"FINAL RIVAL":"UP NEXT",GOLD,1);
        text(70,148,ladder[5*(s->wins+(!lost&&s->wins<8))],WHITE,1);
    }else{
        text(10,128,s->kits==KITS?"PERFECT SCORE   18/18":"ALL NINE RIVALS BEATEN",GOLD,1);
        text(10,139,s->kits==KITS?"Nine wins at 25 HP. Even BORAL fell.":
                                      "Try a sweep without using a kit.",WHITE,1);
        text(10,149,"Rematch starts a new run.",MINT,1);
    }
}

static CIRCUIT_CODE int play_survival(int mode,int *best){
    static const char *const choices[]={"FIGHT  25 HP   /   2 PTS","KIT  100 HP   /   1 PT","LEAVE RUN"};
    static const char *const empty[]={"FIGHT  25 HP   /   2 PTS","LEAVE RUN"};
    static const char *const quit[]={"KEEP FIGHTING","LEAVE RUN"};
    static const char *const finish[]={"REMATCH","CHANGE MODE","FIGHT MODES"};
    Survival s;
    s.mode=mode;s.wins=s.score=0;s.kits=KITS;
    char title[32];
    while(s.wins<SURVIVORS){
        survival_card(&s,*best,0);
        char *end=copy_label(title,"1/9   ");
        title[0]+=s.wins;
        copy_label(end,ladder[5*s.wins]);
        int choice=s.kits?menu(title,choices,3):menu(title,empty,2);
        if(choice==0 || (choice==1 && s.kits)){
            int marker=(CIRCUIT | (choice?0:COMEBACK))+s.wins+1;
            unsigned result=play_round(mode,marker);
            if(result>=COMPLETE && result<CIRCUIT){
                s.kits-=choice;
                if(result==COMPLETE)break;
                s.points[s.wins++]=2-choice;
                s.score+=2-choice;
                if(s.score>*best)*best=s.score;
                continue;
            }
        }
        survival_card(&s,*best,0);
        if(menu("LEAVE THIS RUN?",quit,2)==1)return 1;
    }
    int lost=s.wins<SURVIVORS;
    survival_card(&s,*best,lost);
    char *end=copy_label(title,lost?"RUN OVER   ":s.kits==KITS?"NO KIT SWEEP   ":"SURVIVED   ");
    *end++='0'+s.wins;
    copy_label(end,"/9");
    return menu(title,finish,3);
}

static CIRCUIT_CODE void choose_survival(const char *const *modes,int *best){
    for(;;){
        backdrop("BORTUA FIGHTER");
        banner(3,30,0,"SURVIVAL","BORTUA FIGHTER");
        stat(10,"ARCADE BEST ",best[0],GOLD);
        stat(135,"BALLZ BEST ",best[1],GOLD);
        text(10,112,"Nine rivals. One round each. Three kits.",WHITE,1);
        text(10,124,"Win at 25 HP for 2 points.",GOLD,1);
        text(10,136,"Use a kit for 100 HP and win 1 point.",MINT,1);
        text(10,148,"Bests reset when you exit Fight Modes.",WHITE,1);
        int mode=menu("ONE LOSS ENDS THE RUN",modes,2);
        if(mode<0)return;
        int next;
        do {next=play_survival(mode,&best[mode]);} while(next==0);
        if(next!=1)return;
    }
}

/* Six rounds alternate between the two original controllers. Each has
   one triple attempt. A VS / pause exit posts no result and spends none. */
enum { CUP_BOUTS=6, CUP_GOAL=7, CUP_MAX=10 };
static const unsigned char cup_rivals[CUP_BOUTS]={0,4,2,5,6,8};
typedef struct {
    int first,bout,points,spent;
    unsigned char earned[CUP_BOUTS];
} Cup;

static int cup_mode(const Cup *cup,int index){
    return cup->first^(index&1);
}

static CIRCUIT_CODE void cup_background(int index){
    backdrop("BORTUA FIGHTER");
    banner(3,30,30*index,"CROSSOVER CUP","BORTUA FIGHTER");
}

/* The six tabs stay in fight order on the matchup, report and results. */
static CIRCUIT_CODE void cup_tally(const Cup *cup,int selected){
    unsigned short *fb=(unsigned short*)0x02027270;
    for(int i=0;i<CUP_BOUTS;i++){
        int x=10+37*i;
        int points=i<cup->bout?cup->earned[i]:-1;
        int color=points<0?0x5ef7:points==3?GOLD:points?MINT:0x4dff;
        char label[8];
        char *end=copy_label(label,cup_mode(cup,i)?"3D ":"2D ");
        copy_label(end,points<0?"-":points==3?"+3":points?"+1":"L");
        for(int j=0;j<34;j++){
            fb[114*240+x+j]=i==selected?WHITE:0x4d66;
            fb[115*240+x+j]=i==selected?GOLD:0x1c83;
        }
        text(x+5,118,label,i==selected && points<0?WHITE:color,1);
    }
}

static CIRCUIT_CODE int cup_bout(const Cup *cup,int index,int report){
    static const char *const choices[]={"FIGHT   100 HP / 1 PT","TRIPLE   25 HP / 3 PTS","SCOUT CARD"};
    static const char *const spent[]={"FIGHT   100 HP / 1 PT","SCOUT CARD"};
    static const char *const back[]={"BACK TO CARD"};
    int mode=cup_mode(cup,index),rival=cup_rivals[index];
    int ready=!(cup->spent & (1<<mode));
    cup_background(index);
    text(10,38,mode?"BALLZ 3D":"ARCADE 2D",WHITE,1);
    text(65,38,ready?"TRIPLE READY":"TRIPLE USED",ready?MINT:0x5ef7,1);
    stat(143,"PTS ",cup->points,GOLD);
    text(191,38,"GOAL 7",WHITE,1);
    cup_tally(cup,index);
    text(10,128,scout_tips[rival],WHITE,1);
    text(10,138,mode?"R guards.":"L or R guards.",MINT,1);
    text(86,138,"A+B throws up close.",MINT,1);
    if(index+1<CUP_BOUTS){
        text(10,148,mode?"NEXT IN 2D":"NEXT IN 3D",GOLD,1);
        text(70,148,ladder[5*cup_rivals[index+1]],WHITE,1);
    }else{
        text(10,148,"FINAL RIVAL",GOLD,1);
        if(!report){
            int needed=CUP_GOAL-cup->points;
            text(77,148,needed<=0?"Cup secured. Play for points.":
                        needed==1?"Any win takes the Cup.":
                        ready && needed<=3?"Only a triple can win the Cup.":
                        "Cup out of reach. Finish strong.",WHITE,1);
        }
    }
    char heading[32];
    char *end=copy_label(heading,"1/6   ");
    heading[0]+=index;
    copy_label(end,ladder[5*rival]);
    if(report)return menu(heading,back,1);
    int choice=ready?menu(heading,choices,3):menu(heading,spent,2);
    return !ready && choice==1?2:choice;
}

static CIRCUIT_CODE void scout_cup(const Cup *cup){
    char labels[CUP_BOUTS][24];
    const char *rows[CUP_BOUTS];
    for(int i=0;i<CUP_BOUTS;i++){
        char *end=copy_label(labels[i],cup_mode(cup,i)?"3D   ":"2D   ");
        copy_label(end,ladder[5*cup_rivals[i]]);
        rows[i]=labels[i];
    }
    for(;;){
        cup_background(cup->bout);
        text(10,133,"A for advice. B returns to the current bout.",WHITE,1);
        text(10,146,"One triple per mode, win or lose.",MINT,1);
        int index=menu("SCOUT A RIVAL",rows,CUP_BOUTS);
        if(index<0)return;
        cup_bout(cup,index,1);
    }
}

static CIRCUIT_CODE int play_cup(int first,int *best){
    static const char *const quit[]={"KEEP FIGHTING","LEAVE RUN"};
    static const char *const finish[]={"REMATCH","CHANGE OPENER","FIGHT MODES"};
    Cup cup;
    cup.first=first;
    cup.bout=cup.points=cup.spent=0;
    while(cup.bout<CUP_BOUTS){
        int choice=cup_bout(&cup,cup.bout,0);
        if(choice==2){
            scout_cup(&cup);
            continue;
        }
        if(choice>=0){
            int mode=cup_mode(&cup,cup.bout);
            int marker=(CIRCUIT | (choice?COMEBACK:0))+cup_rivals[cup.bout]+1;
            unsigned result=play_round(mode,marker);
            if(result>=COMPLETE && result<CIRCUIT){
                if(choice)cup.spent|=1<<mode;
                int points=result==COMPLETE?0:choice?3:1;
                cup.earned[cup.bout++]=points;
                cup.points+=points;
                continue;
            }
        }
        cup_background(cup.bout);
        cup_tally(&cup,cup.bout);
        text(10,132,"Leaving discards this run.",WHITE,1);
        text(10,145,"Unfinished bouts cost no triple.",MINT,1);
        if(menu("LEAVE THIS RUN?",quit,2)==1)return 1;
    }
    if(cup.points>*best)*best=cup.points;
    cup_background(CUP_BOUTS);
    stat(10,"PTS ",cup.points,GOLD);
    text(89,38,"GOAL 7 PTS",WHITE,1);
    stat(184,"BEST ",*best,MINT);
    cup_tally(&cup,-1);
    int arcade=0;
    for(int i=first;i<CUP_BOUTS;i+=2)arcade+=cup.earned[i];
    char split[32];
    copy_label(split,"ARCADE  0/5    BALLZ  0/5");
    split[8]+=arcade;
    split[22]+=cup.points-arcade;
    text(10,130,split,WHITE,1);
    text(10,144,cup.points==CUP_MAX?"Six straight wins. Both triples landed.":
                cup.points>=CUP_GOAL?"Cup secured. Can you score all 10?":
                "Aim for 7. A triple win is worth 3.",MINT,1);
    return menu(cup.points==CUP_MAX?"PERFECT CUP":cup.points>=CUP_GOAL?"CUP WON":"CUP LOST",finish,3);
}

static CIRCUIT_CODE void choose_cup(const char *const *modes,int *best){
    for(;;){
        cup_background(0);
        text(10,38,"GOAL 7 PTS",GOLD,1);
        text(86,38,"WIN A TRIPLE",WHITE,1);
        stat(184,"BEST ",*best,MINT);
        text(10,112,"Six bouts. Switch modes after each fight.",WHITE,1);
        text(10,124,"Win at 100 HP for 1 point or 25 HP for 3.",GOLD,1);
        text(10,136,"One triple per mode, win or lose.",MINT,1);
        text(10,148,"Face BORAL in the other mode.",WHITE,1);
        int first=menu("CHOOSE OPENER",modes,2);
        if(first<0)return;
        int next;
        do {next=play_cup(first,best);} while(next==0);
        if(next!=1)return;
    }
}

__attribute__((section(".entry")))
int choose_mode(const char *title,const char *const *modes,int count){
    const char *picks[]={modes[0],modes[1],"CREATE A BORE","RIVAL PRACTICE","RIVAL CIRCUIT","SURVIVAL","CROSSOVER CUP"};
    int best[2]={0,0},cup_best=0;
    const char *rules[4]={modes[0],modes[1],"ARCADE COMEBACK / 25 HP","BALLZ COMEBACK / 25 HP"};
    trial=0;
    for(;;){
        int choice=menu(title,picks,7);
        if(choice<2)return choice;
        if(choice==2){
            ((void(*)(void))0x0999f001)();
            continue;
        }
        if(choice>=4){
            if(choice==6)choose_cup(modes,&cup_best);
            else if(choice==5)choose_survival(modes,best);
            else choose_circuit(modes);
            backdrop(title);
            banner(3,30,0,title,"FIGHT MODES");
            continue;
        }
        int rule=menu("PRACTICE / NO RECORDS",rules,count+2);
        if(rule<0)continue;
        const char* roster[9];
        for(int i=0;i<9;i++)roster[i]=ladder[5*i];
        int mode=rule&1;
        for(;;){
            int stage=menu(rule<2?"PICK A RIVAL":briefing[mode],roster,9);
            if(stage<0)break;
            if(rule<2){trial=stage+1;return mode;}
            int next;
            do {
                unsigned result=play_round(mode,COMEBACK+stage+1);
                if(result<COMPLETE)return -1;
                next=menu(result>COMPLETE?"COMEBACK CLEARED":"COMEBACK LOST",results,3);
            } while(next==0);
            if(next!=1)return -1;
        }
    }
}
/* These two sites are the first HUD paint after the fighters reset. Pausing,
   taking damage and repainting the HUD mid-round do not reset either bar. */
static void set_health(int *hp){
    if(trial&COMEBACK)hp[0]=hp[1]=25; /* health and trailing bar */
}
void arcade_hud(int seconds){
    set_health((int*)0x02001e60);
    ((void(*)(int))0x098e0b09)(seconds);
}
void ballz_hud(int seconds){
    set_health((int*)0x0203c368);
    ((void(*)(int))0x098e70bd)(seconds);
}
/* The December 9 controllers each keep both stage and stage*4 in their
   stack frame. Initialize that pair together before the first VS card. */
#define PICK_STAGE(a,b) __asm__ volatile(\
    "ldr r3, =0x02001840\n ldrb r3, [r3]\n lsl r3,r3,#28\n lsr r3,r3,#28\n beq 1f\n sub r3,#1\n"\
    "1: str r3,[sp,#" #a "]\n lsl r3,r3,#2\n str r3,[sp,#" #b "]\n bx lr\n .ltorg")
__attribute__((naked)) void pick_arcade(void){PICK_STAGE(100,172);}
__attribute__((naked)) void pick_ballz(void){PICK_STAGE(84,128);}
__attribute__((naked)) void leave_arcade(void){
    __asm__ volatile("ldr r3,=0x02001840\n ldrb r3,[r3]\n cmp r3,#0\n bne 1f\n"
                     "mov r3,r9\n ldr r3,[r3,#48]\n bx lr\n"
                     "1: cmp r3,#16\n blo 2f\n mov r2,r9\n ldr r3,[r2,#48]\n add r3,#32\n"
                     "ldr r2,=0x02001840\n strb r3,[r2]\n"
                     "2: mov sl,r9\n mov fp,r7\n mov r6,#0\n ldr r3,=0x098e3213\n bx r3\n .ltorg");
}
__attribute__((naked)) void leave_ballz(void){
    __asm__ volatile("ldr r3,=0x02001840\n ldrb r3,[r3]\n cmp r3,#0\n bne 1f\n"
                     "ldr r3,[r5,#68]\n cmp r3,#1\n bx lr\n"
                     "1: cmp r3,#16\n blo 2f\n ldr r3,[r5,#68]\n add r3,#32\n"
                     "ldr r2,=0x02001840\n strb r3,[r2]\n"
                     "2: ldr r3,=0x098e7e21\n bx r3\n .ltorg");
}
