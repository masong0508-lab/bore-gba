/* One-round practice uses the same match controller, pauses and result
   banners as the ladder. The round ends via normal cleanup BEFORE either
   win/continue route. No ladder event or save is issued here.
   The marker uses byte 484 of bzHW, a retired 45x45 circle table. Its row
   10, column 34 is above the triangle written on the first BALLZ launch. */
#define trial (*(volatile unsigned char*)0x02001840)
#define menu ((int(*)(const char*,const char*const*,int))0x098e8469)
#define ladder ((const char*const*)0x098e3d58)
/* While fighting, bits 0..3 select a rival and bit 4 enables Comeback.
   A completed Comeback replaces the marker with 32 + player round wins.
   Quitting the VS card or the pause screen never reaches that hook. */
enum { COMEBACK = 16, COMPLETE = 32 };
static const char *const results[]={"REMATCH","CHANGE RIVAL","LEAVE PRACTICE"};
static const char *const briefing[]={"25 VS 100 HP / L OR R GUARDS","25 VS 100 HP / R GUARDS"};
__attribute__((section(".entry")))
int choose_mode(const char *title,const char *const *modes,int count){
    const char *picks[5]={modes[0],modes[1],"EP5 NIGHT SHIFT","CREATE A BORE","RIVAL PRACTICE"};
    const char *rules[4]={modes[0],modes[1],"ARCADE COMEBACK / 25 HP","BALLZ COMEBACK / 25 HP"};
    trial=0;
    for(;;){
        int choice=menu(title,picks,5);
        if(choice<2)return choice;
        if(choice==2){
            ((void(*)(void))0x099b8009)();
            return -1;
        }
        if(choice==3){
            ((void(*)(void))0x0999f001)();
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
                trial=COMEBACK+stage+1;
                /* Both entries apply and restore the session costume. */
                ((void(*)(void))(mode?BALLZ_ENTRY:ARCADE_ENTRY))();
                unsigned result=trial;
                trial=0;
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
