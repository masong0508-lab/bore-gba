// BOREPILOGUE's field notes live with EP8, not in the shared save/UI data.
// This entry is called only for the installed, currently active EP8 mission.
// All information uses existing mission state; opening the journal pays nothing
// and never awards a task, chapter, song or scenario item.
static const char exEpiHints[20][2][53]={
    {"Work a shift through your job.","Watch EARNED; spending lowers it."},
    {"Pool: cannonball. Cinema: a movie.","Then try karaoke at the bar."},
    {"Plant the mailed seeds and harvest.","Read a book to finish the chapter."},
    {"Invite a visitor to your own home.","Choose FLIRT in their social menu."},
    {"Invite friends to join your household.","Decorate until the room score is 80."},
    {"Choose SAY SORRY with a neighbour.","Keep three friendships going."},
    {"Use the library counter for both books.","Creative activities build creativity."},
    {"Fourth meal: Taco Bore, 6 PM to 4 AM.","The latte and checkup can wait."},
    {"Stay downstairs at night for the ghost.","Then use a bed to sleep it off."},
    {"Welcome a visitor into your own home.","Use the stereo and keep five friends."},
    {"Library: study. Social: compliment.","Watch EARNED; spending lowers it."},
    {"Pool: laps. Gym: spin and a shake.","Use A below to reach the next stop."},
    {"Welcome an old friend at home; hug.","Keep six friendships going."},
    {"Visit the pool and the cafe.","Keep playing until the day changes."},
    {"Bring a board to the skate park.","Catch air and land the combo safely."},
    {"At the lounge, choose ARGUE, then JOKE.","A kind audience is still an audience."},
    {"Buy groceries at the checkout.","Eat, then welcome a guest at home."},
    {"Build a room score of 80; keep friends.","Watch EARNED; spending lowers it."},
    {"Hug, then compliment someone.","Come home when the goodbyes are done."},
    {"Reach elder age and keep eight friends.","All twenty chapters open the finale."}
};
_Static_assert(sizeof(exEpiHints)/sizeof(exEpiHints[0])==sizeof(xmEpi)/sizeof(xmEpi[0]),"each EP8 chapter has field notes");
static int exEpiEarnings(int goal){   // preview without stbEarned's optional old-baseline repair write
    money_t gain=(money_t)simMoneyI()-stbGet();
    return gain<=0?0:gain>=goal?goal:(int)gain;
}
XPF static void exEpiJournal(int m,const XMs*x){
    if(m<0||m>=20||!x) return;
    text(16,111,exEpiHints[m][0],RGB(17,29,31),1);
    text(16,121,exEpiHints[m][1],RGB(17,29,31),1);
    for(int i=0;i<exTkN(x);i++) if(x->t[i].k==QK_MONEY){
        int goal=(int)x->t[i].n, value=(exTk&(1<<i))?goal:exEpiEarnings(goal);
        if(value<0) value=0; if(value>goal) value=goal;
        char b[36]; char*e=slCat(b,"EARNED "); e=slNum(e,value); e=slCat(e," / "); slNum(e,goal);
        text(16,132,b,(exTk&(1<<i))?RGB(10,28,12):GOLD,1);
        rect(16,140,208,3,RGB(5,10,17));
        if(goal>0&&value>0) rect(16,140,value*208/goal,3,RGB(10,25,18));
        break;
    }
}

#include "epi_watch.h"
/* Original EP8 watch boards, drawn with current native menu primitives.
   Play is a read-only diversion from the active mission. No rewards or
   progress flags are written and the user's active Bore is unchanged. */
XPF static void exEpiWatch(int chapter){
    static const char* const appointments[6]={"LAST BUS","BAKERY WINDOW","PLATFORM CHANGE","DOUBLE FEATURE","KETTLE QUARTET","SUNDAY SERVICE"};
    static const char* const arrow[4]={"UP","RIGHT","DOWN","LEFT"};
    int level=chapter>=0&&chapter<20?chapter:0,sel=0,steps=0,dirty=1;
    unsigned state=ewDeck[level].start;
    u8 history[EW_LIMIT];u16 prev=keyNow();
    for(;;){
        const EpiWatch*d=&ewDeck[level];
        u16 k=keyNow(),pr=k&~prev;prev=k;
        if(pr&(K_B|K_START))return;
        if(pr&(K_L|K_R)){
            level=(level+((pr&K_R)?1:EW_DECKS-1))%EW_DECKS;
            state=ewDeck[level].start;steps=sel=0;dirty=1;d=&ewDeck[level];
        }else if(pr&K_LEFT){sel=(sel+d->n-1)%d->n;dirty=1;}
        else if(pr&K_RIGHT){sel=(sel+1)%d->n;dirty=1;}
        else if(pr&K_UP){if(steps){state=history[--steps];dirty=1;}}
        else if(pr&K_DOWN){state=d->start;steps=0;dirty=1;}
        else if(pr&K_SEL){int hint;ewDistance(d,state,&hint);if(hint>=0)sel=hint;dirty=1;}
        else if(pr&K_A){
            if(state==d->goal){level=(level+1)%EW_DECKS;state=ewDeck[level].start;steps=sel=0;d=&ewDeck[level];dirty=1;}
            else if(steps<EW_LIMIT){history[steps++]=(u8)state;state=ewTurn(state,d->mask[sel]);dirty=1;}
        }
        if(!dirty){vsync();continue;}dirty=0;
        int distance=ewDistance(d,state,0);char b[40],*e=slCat(b,"GOLD WATCH  ");e=slNum(e,level+1);e=slCat(e,"/");slNum(e,EW_DECKS);
        box(3,1,234,157);text(12,8,b,GOLD,1);
        text(12,22,level<20?xmEpi[level].nm:appointments[level-20],WHITE,1);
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
}
