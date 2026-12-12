#include "epi_watch.h"
/* Original EP8 watch boards, drawn with current native menu primitives.
   Play is independent of the active mission and writes no campaign flags
   or rewards. The native edition can retain best scores per player. */
XPF static void exEpiWatch(int chapter){
    static const char* const appointments[6]={"LAST BUS","BAKERY WINDOW","PLATFORM CHANGE","DOUBLE FEATURE","KETTLE QUARTET","SUNDAY SERVICE"};
    static const char* const arrow[4]={"UP","RIGHT","DOWN","LEFT"};
    int level=chapter>=0&&chapter<20?chapter:0,sel=0,steps=0,dirty=1;
    unsigned state=ewDeck[level].start;
    u8 history[EW_LIMIT];EwProgress progress={0};u16 prev=keyNow();
#ifdef BORE_NATIVE_EP9
    u8 owner=sgPid;
    _Static_assert(EW_DECKS==WATCH_BOARDS&&EW_LIMIT==WATCH_MAX_TURNS,"watch save ABI");
    if(watchRecordPresent(&watchRecord,owner))memcpy(progress.best,watchRecord.best,EW_DECKS);
#endif
    for(;;){
        const EpiWatch*d=&ewDeck[level];
        u16 k=keyNow(),pr=k&~prev;prev=k;
        if(pr&(K_B|K_START))break;
        if(pr&(K_L|K_R)){
            level=(level+((pr&K_R)?1:EW_DECKS-1))%EW_DECKS;
            state=ewDeck[level].start;steps=sel=0;dirty=1;d=&ewDeck[level];
        }else if(pr&K_LEFT){sel=(sel+d->n-1)%d->n;dirty=1;}
        else if(pr&K_RIGHT){sel=(sel+1)%d->n;dirty=1;}
        else if(pr&K_UP){if(steps){state=history[--steps];dirty=1;}}
        else if(pr&K_DOWN){state=d->start;steps=0;dirty=1;}
        else if(pr&K_SEL){int hint;ewDistance(d,state,&hint);if(hint>=0)sel=hint;dirty=1;}
        else if(pr&K_A){
            if(state==d->goal){level=ewNextGoal(&progress,level);state=ewDeck[level].start;steps=sel=0;d=&ewDeck[level];dirty=1;}
            else if(steps<EW_LIMIT){history[steps++]=(u8)state;state=ewTurn(state,d->mask[sel]);ewRecord(&progress,level,state,steps);dirty=1;}
        }
        if(!dirty){vsync();continue;}dirty=0;
        int distance=ewDistance(d,state,0);char b[40],*e=slCat(b,"GOLD WATCH  ");e=slNum(e,level+1);e=slCat(e,"/");slNum(e,EW_DECKS);
        box(3,1,234,157);text(12,8,b,GOLD,1);
        text(12,22,level<20?xmEpi[level].nm:appointments[level-20],WHITE,1);
        e=slCat(b,"SOLVED ");e=slNum(e,ewSolved(&progress));e=slCat(e,"/26  GOLD ");slNum(e,ewGold(&progress));
        text(12,34,b,GOLD,1);
        e=slCat(b,"BEST ");if(progress.best[level])slNum(e,progress.best[level]);else slCat(e,"--");
        text(12,44,b,DIMC,1);
        for(int i=0;i<d->n;i++){
            int x=120+(2*i-d->n+1)*27,y=76;
            int hand=(state>>(2*i))&3,goal=(d->goal>>(2*i))&3;
            u16 rim=i==sel?GOLD:RGB(14,22,27),ink=hand==goal?RGB(9,30,19):WHITE;
            disc(x,y,24,rim);disc(x,y,21,RGB(3,8,13));
            static const signed char dx[4]={0,1,0,-1},dy[4]={-1,0,1,0};
            rect(x+dx[goal]*18-2,y+dy[goal]*18-2,5,5,RGB(9,30,19));
            for(int r=0;r<15;r++)rect(x+dx[hand]*r-1,y+dy[hand]*r-1,3,3,ink);
            disc(x,y,3,GOLD);
            text(x-tw(arrow[goal],1)/2,104,arrow[goal],hand==goal?RGB(9,30,19):DIMC,1);
            if(d->mask[sel]&(1u<<i))rect(x-9,114,19,2,GOLD);
        }
        e=slCat(b,"TURNS ");e=slNum(e,steps);e=slCat(e,"  PAR ");e=slNum(e,d->par);e=slCat(e,"  LEFT ");slNum(e,distance);
        text(12,120,b,WHITE,1);
        text(12,130,state==d->goal?(steps<=d->par?"GOLD  A NEXT":"FIXED  A NEXT"):steps+distance>EW_LIMIT?"UNDO OR RETRY  99 TURN LIMIT":steps+distance>d->par?"PAR LOST  UNDO OR RETRY":"MATCH THE GREEN MARKS",GOLD,1);
        text(12,140,"A TURN  UP UNDO  DOWN RESET",DIMC,1);
        text(12,149,"L/R BOARD  SEL HINT  B BACK",DIMC,1);
        uiPresent();
    }
#ifdef BORE_NATIVE_EP9
    if(owner==sgPid&&watchRecordImprove(&watchRecord,owner,progress.best)){
        sgDirty=1;toast("WATCH RECORD READY  SAVE GAME");
    }
#endif
}
