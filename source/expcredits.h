// EP8 closing rolls. Rewards are already saved by exComplete before this screen
// opens. No song-unlocked pop-up interrupts the ending. The shelf can replay it.
// The first roll spans CORPORATIONS (YOU'RE WINNER), then WORTHLESS CLOUDS plays
// in full. A muted game uses the same sample-derived duration and VBlank clock.
static const char* const exCreditCast[]={
    "BORE", "THE LAST CHAPTER", "", "A LIFE IN SMALL MOMENTS", "",
    "STARRING", "YOU", "AND EVERYONE YOU MADE ROOM FOR", "",
    "HOME CONSTRUCTION", "THE WALL THAT ALMOST FIT", "THE DOOR YOU MOVED THREE TIMES", "",
    "NEIGHBORHOOD RELATIONS", "THE FRIEND WHO KEPT VISITING", "THE HEDGE THAT STARTED A WAR", "",
    "SPACE PROGRAM", "ONE VERY PATIENT ROCKET", "BRENDA THE PRINTER", "",
    "BOREZIE REHABILITATION", "THE SURVIVORS", "ONE LAST WELL-TIMED JOKE", "",
    "KINGDOM PLANNING", "THREE HUNDRED TINY OPINIONS", "A CROWN MADE FROM A BOTTLE CAP", "",
    "PET CARE", "A VERY SMALL PIXEL BLOB", "WHO STILL EXPECTS DINNER", "",
    "SETTLED SCORES", "THE HAND YOU FINALLY SHOOK", "THE FIGHT YOU WALKED AWAY FROM", "",
    "THE THINGS YOU LEFT BEHIND", "A HOME", "A FAMILY", "A STORY WORTH RETELLING", "",
    "SPECIAL THANKS", "THE PEOPLE WHO STAYED", "THE PEOPLE YOU REMEMBER", "",
    "YOU'RE WINNER", "TAKE YOUR TIME", "THE NEIGHBORHOOD WILL WAIT"
};
static const char* const exCreditDawn[]={
    "WORTHLESS CLOUDS", "", "MORNING, AGAIN", "",
    "THE LIGHT COMES THROUGH THE WINDOW", "THE STREET IS STILL THERE", "",
    "SOMEONE IS MAKING BREAKFAST", "SOMEONE IS LATE FOR WORK", "",
    "SOMEONE HAS A STORY ABOUT YOU", "", "THANK YOU FOR PLAYING", "",
    "YOUR LIFE GOES ON", "", "BORE"
};
static const Song* exCreditSong(int phase){
    const XmSong*xm=phase?&xm_worthless_clouds:&xm_winner_koala;
    for(int i=0;i<NSONGS;i++) if(songs[i].xm==xm) return &songs[i];
    return 0;
}
static int exCreditOffset(u32 elapsed,u32 total,int rows){
    int span=104+rows*14;
    if(!total||elapsed>=total) return span;
    return (int)((uint64_t)elapsed*(u32)span/total);
}
static void exCreditDraw(const Song*sg,int phase,int offset,int rows){
    const char* const*lines=phase?exCreditDawn:exCreditCast;
    rect(0,0,240,160,RGB(1,2,6));
    text(12,8,phase?"A NEW MORNING":"BOREPILOGUE",GOLD,1);
    jbCol(12,21,216,sg->name,RGB(19,26,31),-1);
    text(12,31,songArtist(sg),DIMC,1);
    rect(12,43,216,1,RGB(10,15,23));
    clipSet(10,48,230,143);
    for(int i=0;i<rows;i++){
        int y=144+i*14-offset;
        if(y>=40&&y<143) text((240-tw(lines[i],1))/2,y,lines[i],i==0?GOLD:WHITE,1);
    }
    clipAll();
    text(12,150,"B / START  RETURN",DIMC,1);
}
XPF static void exCredits(void){
    int wasGame=gMusic, wasMenu=menuOn, wasCreator=creOn, oldCur=gmCur;
    u8 oldStation=radioSt; int leave=0;
    gmStop(); menuOn=creOn=0; mGain=mGainT=256;
    for(int phase=0;phase<2&&!leave;phase++){
        const Song*sg=exCreditSong(phase); if(!sg) break;
        u32 total=jbTotalSamp(sg), start=vblN, endAt=0;
        int endSeen=0, last=-1;
        int rows=phase?(int)(sizeof(exCreditDawn)/sizeof(*exCreditDawn)):(int)(sizeof(exCreditCast)/sizeof(*exCreditCast));
        if(sSnd) musBegin(sg->adp?1:0,sg->adp,sg->xm); else musStop();
        u16 prev=keyNow();
        for(;;){
            u16 k=keyNow(), pr=k&~prev; prev=k;
            if(pr&(K_B|K_START)){ leave=1; break; }
            u32 elapsed;
            if(sSnd) elapsed=jbElapsedSamp(sg);
            else { u32 frames=vblN-start; elapsed=frames>total/MUS_N?total:frames*MUS_N; }
            if(elapsed>=total){
                if(!endSeen){ endSeen=1; endAt=vblN; }
                if(vblN-endAt>=2) break;   // let the two primed sound buffers finish before changing the deck
            }
            int offset=exCreditOffset(elapsed,total,rows);
            if(offset!=last){ exCreditDraw(sg,phase,offset,rows); present(); last=offset; }
            else vsync();
        }
    }
    musStop(); mGain=mGainT=256;
    if(wasGame&&sSnd&&oldCur>=0&&oldCur<jbN){ gmCur=oldCur; radioSt=oldStation; gMusic=1; gmPlay(); }
    else if(wasMenu) menuMusStart();
    else if(wasCreator) creatorMusStart();
}
