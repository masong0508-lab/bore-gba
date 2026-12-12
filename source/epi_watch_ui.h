#include "epi_watch.h"
#include "epi_portrait.h"
static void ephEdit(u8*v,u16 skin,u16 hair,u16 coat){
    u8 draft[EPH_ROWS];memcpy(draft,v,EPH_ROWS);
    int row=0,dirty=1;u16 prev=keyNow();
    for(;;){
        if(dirty){
            box(3,1,234,157);text(12,8,"WATCH PORTRAIT",GOLD,1);text(145,8,"THIS VISIT",DIMC,1);
            disc(57,77,48,EPH_GOLD);disc(57,77,46,EPH_OCEAN);
            ephPortrait(21,43,4,draft,skin,hair,coat);
            for(int i=0;i<EPH_ROWS;i++){
                int y=22+17*i;
                rect(110,y,122,15,i==row?RGB(10,20,24):RGB(5,9,15));
                text(114,y+4,ephFields[i],i==row?GOLD:DIMC,1);
                text(158,y+4,ephStyles[i][draft[i]],WHITE,1);
            }
            text(12,130,"UP/DOWN PICK  LEFT/RIGHT CHANGE",DIMC,1);
            text(12,145,"A WEAR  B CANCEL",GOLD,1);uiPresent();dirty=0;
        }else vsync();
        u16 k=keyNow(),pr=k&~prev;prev=k;
        if(pr&(K_B|K_START))return;
        if(pr&K_A){memcpy(v,draft,EPH_ROWS);return;}
        if(pr&(K_UP|K_DOWN))row=(row+(pr&K_UP?EPH_ROWS-1:1))%EPH_ROWS;
        else if(pr&(K_LEFT|K_RIGHT))draft[row]=(draft[row]+(pr&K_LEFT?ephCount[row]-1:1))%ephCount[row];
        else continue;
        dirty=1;
    }
}
/* Browsing medals or editing the portrait never resets the active puzzle.
 * A opens the selected board; B retains the previous state and history. */
static const char* ephBoardName(int level){
    static const char* const appointments[6]={"LAST BUS","BAKERY WINDOW","PLATFORM CHANGE","DOUBLE FEATURE","KETTLE QUARTET","SUNDAY SERVICE"};
    return level<20?xmEpi[level].nm:appointments[level-20];
}
static int ephNotebook(const EwProgress*p,int level,u8*portrait,u16 skin,u16 hair,u16 coat){
    enum {ROWS=5,PAGES=(EW_DECKS+ROWS-1)/ROWS};
    int at=level,dirty=1;u16 prev=keyNow();
    for(;;){
        if(dirty){
            box(3,1,234,157);text(12,8,"WATCH JOURNAL",GOLD,1);
            char line[32],*e=slNum(line,ewSolved(p));e=slCat(e,"/26  GOLD ");slNum(e,ewGold(p));
            text(136,8,line,WHITE,1);
            int top=(at/ROWS)*ROWS;
            for(int i=top;i<top+ROWS&&i<EW_DECKS;i++){
                int y=22+(i-top)*22,score=p->best[i],par=ewDeck[i].par;
                rect(9,y-2,222,21,i==at?RGB(10,20,24):RGB(5,9,15));
                slNum(line,i+1);text(13,y,line,GOLD,1);text(34,y,ephBoardName(i),WHITE,1);
                e=slCat(line,"PAR ");e=slNum(e,par);e=slCat(e,"  BEST ");
                if(score)slNum(e,score);else slCat(e,"--");
                text(34,y+10,line,DIMC,1);
                text(177,y+10,!score?"NEW":score<=par?"GOLD":"SOLVED",!score?DIMC:score<=par?GOLD:WHITE,1);
            }
            text(12,137,"UP/DOWN BOARD  L/R PAGE  A OPEN",DIMC,1);
            text(12,149,"SEL NEXT GOAL  START LOOK  B BACK",DIMC,1);
            uiPresent();dirty=0;
        }else vsync();
        u16 k=keyNow(),pr=k&~prev;prev=k;
        if(pr&K_B)return -1;
        if(pr&K_A)return at;
        if(pr&K_START){ephEdit(portrait,skin,hair,coat);prev=keyNow();dirty=1;continue;}
        if(pr&K_SEL)at=ewNextGoal(p,at);
        else if(pr&(K_UP|K_DOWN))at=(at+(pr&K_UP?EW_DECKS-1:1))%EW_DECKS;
        else if(pr&(K_LEFT|K_RIGHT|K_L|K_R)){
            int nextPage=(at/ROWS+(pr&(K_LEFT|K_L)?PAGES-1:1))%PAGES;
            at=nextPage*ROWS+at%ROWS;if(at>=EW_DECKS)at=EW_DECKS-1;
        }else continue;
        dirty=1;
    }
}
/* Original EP8 watch boards, drawn with current native menu primitives.
   Play is independent of the active mission and writes no campaign flags
   or rewards. The native edition can retain best scores per player. */
XPF static void exEpiWatch(int chapter){
    static const char* const arrow[4]={"UP","RIGHT","DOWN","LEFT"};
    int level=chapter>=0&&chapter<20?chapter:0,sel=0,steps=0,dirty=1;
    unsigned state=ewDeck[level].start;
    u8 history[EW_LIMIT],portrait[EPH_ROWS];EwProgress progress={0};u16 prev=keyNow();
    ephSeed(portrait,look[LK_HSTYLE],look[LK_HAT],look[LK_BEARD],look[LK_GLASS],look[LK_EYES],look[LK_TOPSTY]);
    u16 skin=base[1],hair=base[5],coat=base[6];
#ifdef BORE_NATIVE_EP9
    u8 owner=sgPid;
    _Static_assert(EW_DECKS==WATCH_BOARDS&&EW_LIMIT==WATCH_MAX_TURNS,"watch save ABI");
    if(watchRecordPresent(&watchRecord,owner))memcpy(progress.best,watchRecord.best,EW_DECKS);
#endif
    for(;;){
        const EpiWatch*d=&ewDeck[level];
        u16 k=keyNow(),pr=k&~prev;prev=k;
        if(pr&K_B)break;
        if(pr&K_START){
            int picked=ephNotebook(&progress,level,portrait,skin,hair,coat);prev=keyNow();
            if(picked>=0&&picked!=level){level=picked;state=ewDeck[level].start;steps=sel=0;}
            dirty=1;continue;
        }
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
        rect(212,4,22,19,EPH_OCEAN);ephPortrait(214,5,1,portrait,skin,hair,coat);
        text(12,22,ephBoardName(level),WHITE,1);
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
        text(12,149,"L/R BOARD  SEL HINT  START JOURNAL",DIMC,1);
        uiPresent();
    }
#ifdef BORE_NATIVE_EP9
    if(owner==sgPid&&watchRecordImprove(&watchRecord,owner,progress.best)){
        sgDirty=1;toast("WATCH RECORD READY  SAVE GAME");
    }
#endif
}
