/* One-round practice uses the same match controller, pauses and result
   banners as the ladder. The round ends via normal cleanup BEFORE either
   win/continue route. No ladder event or save is issued here.
   The marker uses byte 484 of bzHW, a retired 45x45 circle table. Its row
   10, column 34 is above the triangle written on the first BALLZ launch. */
#define trial (*(volatile unsigned char*)0x02001840)
#define menu ((int(*)(const char*,const char*const*,int))0x098e8469)
#define sig ((const volatile unsigned*)0x099eb000)
#define ladder ((const char*const*)0x098e3d58)
__attribute__((section(".entry")))
int choose_mode(const char *title,const char *const *modes,int count){
    const char *picks[4]={modes[0],modes[1],"RIVAL PRACTICE","RIVAL PRACTICE"};
    trial=0;
    int night=sig[0]==0x45524f42 && sig[1]==0x41424735;
    if(night)picks[2]="EP5 NIGHT SHIFT";
    for(;;){
        int choice=menu(title,picks,3+night);
        if(choice<2)return choice;
        if(night && choice==2){
            ((void(*)(void))0x099eb009)();
            return -1;
        }
        int mode=menu("PRACTICE / NO RECORDS",modes,count);
        if(mode<0)continue;
        const char* roster[9];
        for(int i=0;i<9;i++)roster[i]=ladder[5*i];
        int stage=menu("PICK A RIVAL",roster,9);
        if(stage<0)continue;
        trial=stage+1;
        return mode;
    }
}
/* The December 9 controllers each keep both stage and stage*4 in their
   stack frame. Initialize that pair together before the first VS card. */
#define PICK_STAGE(a,b) __asm__ volatile(\
    "ldr r3, =0x02001840\n ldrb r3, [r3]\n cmp r3,#0\n beq 1f\n sub r3,#1\n"\
    "1: str r3,[sp,#" #a "]\n lsl r3,r3,#2\n str r3,[sp,#" #b "]\n bx lr\n .ltorg")
__attribute__((naked)) void pick_arcade(void){PICK_STAGE(100,172);}
__attribute__((naked)) void pick_ballz(void){PICK_STAGE(84,128);}
__attribute__((naked)) void leave_arcade(void){
    __asm__ volatile("ldr r3,=0x02001840\n ldrb r3,[r3]\n cmp r3,#0\n bne 1f\n"
                     "mov r3,r9\n ldr r3,[r3,#48]\n bx lr\n"
                     "1: mov sl,r9\n mov fp,r7\n mov r6,#0\n ldr r3,=0x098e3213\n bx r3\n .ltorg");
}
__attribute__((naked)) void leave_ballz(void){
    __asm__ volatile("ldr r3,=0x02001840\n ldrb r3,[r3]\n cmp r3,#0\n bne 1f\n"
                     "ldr r3,[r5,#68]\n cmp r3,#1\n bx lr\n"
                     "1: ldr r3,=0x098e7e21\n bx r3\n .ltorg");
}
