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

__attribute__((section(".entry")))
int choose_mode(const char *title,const char *const *modes,int count){
    const char *picks[]={modes[0],modes[1],"CREATE A BORE","RIVAL PRACTICE","RIVAL CIRCUIT"};
    const char *rules[4]={modes[0],modes[1],"ARCADE COMEBACK / 25 HP","BALLZ COMEBACK / 25 HP"};
    trial=0;
    for(;;){
        int choice=menu(title,picks,5);
        if(choice<2)return choice;
        if(choice==2){
            ((void(*)(void))0x0999f001)();
            continue;
        }
        if(choice==4){
            choose_circuit(modes);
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
