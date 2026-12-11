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
static const char *const circuits[]={"LOCAL OPEN / EASY","CLUB CUP / MEDIUM","MASTERS / HARD"};
/* Native rival AI ratings rise 0/1/2, 2/3/4, and 5/5/6 respectively. */
static const unsigned char lineups[][3]={{0,1,2},{4,3,5},{6,7,8}};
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

__attribute__((section(".scout_code"),noinline))
static int circuit_menu(const char *heading,const char *const *options,int count,int mode,int card,int rival){
    backdrop("BORTUA FIGHTER");
    banner(3,30,card<0?0:30*card,"RIVAL CIRCUIT","BORTUA FIGHTER");
    if(card>=0)text(10,38,circuits[card],0x7fff,1);
    if(mode>=0)text(165,38,mode?"BALLZ 3D":"ARCADE 2D",0x7fff,1);
    if(rival>=0){
        text(10,118,"RIVAL SCOUT",0x233f,1);
        text(10,131,scout_tips[rival],0x7fff,1);
    }else text(10,124,"One round per rival. Win two of three.",0x7fff,1);
    text(10,145,"Full HP each bout. No ladder records.",0x5ef7,1);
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

static int play_circuit(int mode, int card){
    static const char *const quit[]={"KEEP FIGHTING","LEAVE CIRCUIT"};
    static const char *const finish[]={"RUN IT BACK","CHANGE CIRCUIT","FIGHT MODES"};
    static const char *const verdict[]={"CIRCUIT LOST  0/3","CIRCUIT LOST  1/3",
                                        "CIRCUIT WON  2/3","CIRCUIT SWEEP  3/3"};
    static const char pattern[]="BOUT 1/3   WINS 0/3";
    char heading[sizeof pattern];
    for(unsigned i=0;i<sizeof pattern;i++)heading[i]=pattern[i];
    int wins=0;
    for(int bout=0;bout<3;){
        int rival=lineups[card][bout];
        const char *choices[]={ladder[5*rival],quit[1]};
        heading[5]='1'+bout;
        heading[16]='0'+wins;
        if(circuit_menu(heading,choices,2,mode,card,rival)==0){
            unsigned result=play_round(mode,CIRCUIT+rival+1);
            if(result<CIRCUIT){
                wins+=result>COMPLETE;
                ++bout;
                continue;
            }
        }
        if(circuit_menu("LEAVE THIS RUN?",quit,2,mode,card,-1)==1)return 1;
    }
    return circuit_menu(verdict[wins],finish,3,mode,card,-1);
}

static void choose_circuit(const char *const *modes){
    for(;;){
        int mode=circuit_menu("RIVAL CIRCUIT",modes,2,-1,-1,-1);
        if(mode<0)return;
        for(;;){
            int card=circuit_menu("3 BOUTS / WIN 2",circuits,3,mode,-1,-1);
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
