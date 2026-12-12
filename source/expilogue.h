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

