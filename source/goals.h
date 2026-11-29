// goals.h - the GOALS of a lot (roadmap #2 and #3): four goals per lot, saved per town, each paid once.
//   TAPE: take the hidden tape. SKATE: spell S K A T E. CLEAR: take every letter and the tape in one run.
//   SCORE: reach 2000 points in one run. Each pays tgPay. Finishing all four also pays TG_MASTER.
// The tape also stays found: it does not come back on a lot where it was taken. Only lots with something to skate have goals (clLive).
// VIEW GOALS (PAUSE > WANTS) lists them for the lot you stand on, the TIMED RUN best, and the totals of the town.
// Each SRAM ledger holds three town keys and six-byte lot masks, newest town first, followed by a checksum.
// 'GW' holds tape found, lots played, SKATE, CLEAR and SCORE. 'G3' holds gap awards on a separate history.
// The old 'GV' and 'G2' ledgers had two-byte masks. Boot imports checksummed records from those offsets.
// Separate format markers distinguish obsolete household tails from published ledgers with damaged headers.
// Not built yet: goals that unlock parts or maps (the pay is cash for now), a wallride goal; the GAP bonus goal is in (gpLoad). The intro flyover (introFly) is at the end.
// Needs before it: nbOk, nbT, nbKey, NB_LOTS (neighborhood.h, households.h), stBack (story.h), clLive / clTook / clReal / clGot / CL_ON (main.c),
// trnBestGet (timedrun.h), simMoney, simCat / simCatN, the UI kit.
#define TG_OFF SL_TG_OFF
#define TG_LEN SL_TG_LEN
#define GP_OFF SL_GP_OFF
#define GP_LEN SL_GP_LEN
#define GP_OFF_OLD 4976
#define GP_LEN_OLD 15
#define GOAL_TOWNS 3
#define GOAL_MASK_BYTES 6
#define TG_MASKS 5
#define TGF_TAPE  1
#define TGF_SKATE 2
#define TGF_CLEAR 4
#define TGF_SCORE 8
#define TG_MASTER 6000  // the bonus for all four
#define GP_NEED 5     // tiles (the two kickers that face each other in the rail park are 5 apart)
#define GP_PAY  2400
_Static_assert(NB_LOTS<=GOAL_MASK_BYTES*8,"the skating ledgers must cover the whole town");
_Static_assert(TG_LEN==3+GOAL_TOWNS*(2+TG_MASKS*GOAL_MASK_BYTES)&&GP_LEN==3+GOAL_TOWNS*(2+GOAL_MASK_BYTES),"wrong skating ledger size");
_Static_assert(TRN_OFF+TRN_LEN<=GV_OFF&&GV_OFF+GV_LEN<=SET_OFF&&STORY_OFF+8<=GP_OFF_OLD&&GP_OFF_OLD+GP_LEN_OLD<=SLOT_DIR,"legacy skating ledgers cannot be read from these offsets");
static const u16 tgPay[4]={1000,2000,2000,3000};
static const u8 tgIx[4]={0,2,3,4};   // goal -> its mask (1 is 'lots played')
static u16 tgKey[GOAL_TOWNS] EWRAM_BSS, gpKey[GOAL_TOWNS] EWRAM_BSS;
static uint64_t tgM[GOAL_TOWNS][TG_MASKS] EWRAM_BSS, gpM[GOAL_TOWNS] EWRAM_BSS;
static u8 tgHave EWRAM_BSS;   // the goals done on the lot in play (bits TGF_*), read when the lot opens
static const char* tgPend EWRAM_BSS; static char tgMsg[28] EWRAM_BSS;   // a goal note waits until the note line is free

static uint64_t goalLotBit(int lot){ return (unsigned)lot<NB_LOTS?UINT64_C(1)<<lot:0; }
static uint64_t goalMaskRead(const volatile u8*p,int bytes){
    uint64_t value=0;
    for(int i=bytes-1;i>=0;i--) value=(value<<8)|p[i];
    return value;
}
static void goalMaskWrite(volatile u8*p,uint64_t value){
    for(int i=0;i<GOAL_MASK_BYTES;i++){ p[i]=(u8)value; value>>=8; }
}
static int goalTagged(const volatile u8*p,int version){ return p[0]=='G'&&p[1]==version; }
static u8 goalSum(const volatile u8*p,int len,unsigned seed){
    for(int i=2;i<len-1;i++) seed+=p[i];
    return (u8)seed;
}
static int goalValid(const volatile u8*p,int len,int version,unsigned seed){
    return goalTagged(p,version)&&p[len-1]==goalSum(p,len,seed);
}
static void goalFinish(volatile u8*p,int len,int version,unsigned seed,volatile u8*mark){
    p[len-1]=goalSum(p,len,seed); p[1]=(u8)version; p[0]='G';
    if(!goalTagged(mark,version)){ mark[1]=(u8)version; mark[0]='G'; }
}
static void tgRead(const volatile u8*p,int bytes){
    for(int i=0;i<GOAL_TOWNS;i++){
        tgKey[i]=p?(u16)(p[0]|p[1]<<8):0;
        for(int k=0;k<TG_MASKS;k++) tgM[i][k]=p?goalMaskRead(p+2+k*bytes,bytes):0;
        if(p) p+=2+TG_MASKS*bytes;
    }
}
static void tgLoad(void){
    const volatile u8*p=SRAM_BASE+TG_OFF;
    tgRead(goalTagged(SRAM_BASE+SL_TG_MARK,'W')&&goalValid(p,TG_LEN,'W',GV_SEED)?p+2:0,GOAL_MASK_BYTES);
}
static void tgSave(void){
    volatile u8*m=SRAM_BASE+TG_OFF, *p=m+2; m[0]=0;
    for(int i=0;i<GOAL_TOWNS;i++){
        p[0]=(u8)tgKey[i]; p[1]=(u8)(tgKey[i]>>8);
        for(int k=0;k<TG_MASKS;k++) goalMaskWrite(p+2+k*GOAL_MASK_BYTES,tgM[i][k]);
        p+=2+TG_MASKS*GOAL_MASK_BYTES;
    }
    goalFinish(m,TG_LEN,'W',GV_SEED,SRAM_BASE+SL_TG_MARK);
}
static void gpRead(const volatile u8*p,int bytes){
    for(int i=0;i<GOAL_TOWNS;i++){
        gpKey[i]=p?(u16)(p[0]|p[1]<<8):0;
        gpM[i]=p?goalMaskRead(p+2,bytes):0;
        if(p) p+=2+bytes;
    }
}
static void gpLoad(void){
    const volatile u8*p=SRAM_BASE+GP_OFF;
    gpRead(goalTagged(SRAM_BASE+SL_GP_MARK,'3')&&goalValid(p,GP_LEN,'3',0x47)?p+2:0,GOAL_MASK_BYTES);
}
static void gpSave(void){
    volatile u8*m=SRAM_BASE+GP_OFF, *p=m+2; m[0]=0;
    for(int i=0;i<GOAL_TOWNS;i++){
        p[0]=(u8)gpKey[i]; p[1]=(u8)(gpKey[i]>>8); goalMaskWrite(p+2,gpM[i]);
        p+=2+GOAL_MASK_BYTES;
    }
    goalFinish(m,GP_LEN,'3',0x47,SRAM_BASE+SL_GP_MARK);
}
static void goalBoot(void){   // after hhLoad compacted any active large legacy household
    const volatile u8*t=SRAM_BASE+GV_OFF, *g=SRAM_BASE+GP_OFF_OLD;
    if(!goalTagged(SRAM_BASE+SL_TG_MARK,'W')){
        tgRead(goalValid(t,GV_LEN,'V',GV_SEED)?t+2:0,2);
        tgSave();
    }
    if(!goalTagged(SRAM_BASE+SL_GP_MARK,'3')){
        gpRead(goalValid(g,GP_LEN_OLD,'2',0x47)?g+2:0,2);
        gpSave();
    }
}
static u16 tgKeyNow(void){ return nbOk?nbKey(&nbT):0; }
static int tgLotNow(void){ return (nbOk&&nbT.cur<NB_LOTS)?nbT.cur:0; }
static int tgAt(u16 key){
    for(int i=0;i<GOAL_TOWNS;i++){
        if(tgKey[i]!=key) continue;
        for(int k=0;k<TG_MASKS;k++) if(tgM[i][k]) return i;
    }
    return -1;
}
static int tgBitsOf(int i,int lot){
    uint64_t b=goalLotBit(lot); int have=0;
    for(int g=0;g<4;g++) if(tgM[i][tgIx[g]]&b) have|=1<<g;
    return have;
}
static int tgFound(void){ return tgHave&TGF_TAPE; }   // (tgSeen read it when the lot opened)
static void tgTouch(int j,uint64_t b){   // set this mask and 'played'; the town's entry moves to the front
    tgLoad(); u16 key=tgKeyNow(); int at=tgAt(key); uint64_t m[TG_MASKS]={0};
    if(at>=0){ for(int k=0;k<TG_MASKS;k++) m[k]=tgM[at][k]; } else at=GOAL_TOWNS-1;
    m[j]|=b; m[1]|=b;
    for(int i=at;i>0;i--){
        tgKey[i]=tgKey[i-1];
        for(int k=0;k<TG_MASKS;k++) tgM[i][k]=tgM[i-1][k];
    }
    tgKey[0]=key; for(int k=0;k<TG_MASKS;k++) tgM[0][k]=m[k];
    tgSave();
}
static void tgSeen(void){   // the lot in play has things to skate, so it has goals
    int lot=tgLotNow(); uint64_t b=goalLotBit(lot); tgLoad(); int i=tgAt(tgKeyNow());
    tgHave=(u8)(i>=0?tgBitsOf(i,lot):0);
    if(i<0||!(tgM[i][1]&b)) tgTouch(1,b);
}
static void tgDone(int bit){   // a goal was reached; each goal pays once per lot
    if(!CL_ON||(tgHave&bit)) return;
    int g=bit==TGF_TAPE?0:bit==TGF_SKATE?1:bit==TGF_CLEAR?2:3, pay=tgPay[g];
    tgHave|=(u8)bit; tgTouch(tgIx[g],goalLotBit(tgLotNow()));
    char*e=simCat(tgMsg,"GOAL DONE  +");
    if(tgHave==15){ pay+=TG_MASTER; simCatN(simCat(tgMsg,"LOT MASTERED  +"),pay); } else simCatN(e,pay);
    simMoneyAdd(pay);
    tgPend=tgMsg;
}
// One clean board landing at least GP_NEED tiles from takeoff earns the independent gap bonus.
static int gpAt(u16 key){ for(int i=0;i<GOAL_TOWNS;i++) if(gpM[i]&&gpKey[i]==key) return i; return -1; }
static int gpDone(int lot){ gpLoad(); int i=gpAt(tgKeyNow()); return i>=0&&(gpM[i]&goalLotBit(lot)); }
static void tgGap(int tiles){
    int lot=tgLotNow(); if(tiles<GP_NEED||!CL_ON||gpDone(lot)) return;
    u16 key=tgKeyNow(); uint64_t m=goalLotBit(lot); int at=gpAt(key);
    if(at>=0) m|=gpM[at]; else at=GOAL_TOWNS-1;
    for(int i=at;i>0;i--){ gpKey[i]=gpKey[i-1]; gpM[i]=gpM[i-1]; }
    gpKey[0]=key; gpM[0]=m; gpSave();
    simCatN(simCat(tgMsg,"GAP GOAL  +"),GP_PAY);
    simMoneyAdd(GP_PAY);
    tgPend=tgMsg;
}
static void tgMark(void){ tgDone(TGF_TAPE); }   // the tape of the lot in play was just taken
static void tgPump(void){ if(tgPend&&lnoteT<=0){ lnote=tgPend; lnoteT=100; tgPend=0; sfxPlay(SFX_STICK); } }   // (from clTick, every step)
static void tgGoalRow(int y,const char*label,int pay,int done,u16 doneColor){
    const u16 lab=RGB(22,25,28);
    const char*status=done?"DONE":"NOT YET";
    int x=text(10,y,label,lab,1);
    numText(x,y,pay,lab);
    text(230-tw(status,1),y,status,done?doneColor:RGB(12,14,16),1);
}
static void goalsScreen(void){
    static char b[12] EWRAM_BSS;
    static const char* const gn[4]={"FIND THE HIDDEN TAPE  +","SPELL S K A T E  +","CLEAR THE LOT  +","SCORE 2000 IN A RUN  +"};
    tgLoad(); int ti=tgAt(tgKeyNow()), lots=0, tapes=0, mast=0, lot=tgLotNow();
    if(nbOk&&ti>=0){ for(int i=0;i<NB_LOTS;i++) if(nbT.lot[i].on&&(tgM[ti][1]&goalLotBit(i))){ lots++; int h=tgBitsOf(ti,i); if(h&TGF_TAPE) tapes++; if(h==15) mast++; } }
    int live=clLive!=0, have=ti>=0?tgBitsOf(ti,lot):0, best=trnBestGet(); u16 prev=keyNow(); u32 cnt=0;
    int gapDone=live&&gpDone(lot);
    for(;;){
        u16 k=keyNow(), pr=k&~prev; prev=k; cnt++;
        if(pr&(K_B|K_START|K_A)) return;
        if(cnt&7){ vsync(); continue; }
        stBack("GOALS",(int)cnt);
        const u16 lab=RGB(22,25,28), ok=RGB(14,30,14), no=RGB(12,14,16);
        text(10,21,nbOk&&nbT.cur<NB_LOTS&&nbT.lot[nbT.cur].on?nbT.lot[nbT.cur].name:"THIS LOT",GOLD,1);
        if(!live){ text(10,36,"NOTHING TO SKATE HERE",lab,1); text(10,48,"BUILD A RAMP OR RAIL FOR GOALS",no,1); }
        else {
            for(int g=0;g<4;g++) tgGoalRow(34+g*12,gn[g],tgPay[g],(have>>g)&1,ok);
            tgGoalRow(82,"JUMP A 5 TILE GAP  +",GP_PAY,gapDone,ok);
            tgGoalRow(94,"ALL FOUR  LOT MASTERED  +",TG_MASTER,have==15,GOLD);
        }
        text(10,104,"TIMED RUN  HIGH SCORE",lab,1); if(best) numText(190,104,best,GOLD); else text(230-tw("NONE",1),104,"NONE",no,1);
        { char*e=simCatN(b,tapes); e=simCat(e," OF "); simCatN(e,lots); text(10,114,"TAPES FOUND IN TOWN",lab,1); text(230-tw(b,1),114,b,tapes&&tapes==lots?ok:WHITE,1); }
        { char*e=simCatN(b,mast); e=simCat(e," OF "); simCatN(e,lots); text(10,124,"LOTS MASTERED",lab,1); text(230-tw(b,1),124,b,mast&&mast==lots?GOLD:WHITE,1); }
        text(10,134,"ONLY LOTS YOU HAVE SKATED COUNT",no,1);
        text(10,144,"A OR B BACK",RGB(12,14,16),1);
        present();
    }
}
// ---- the INTRO FLYOVER (roadmap #4): when a lot opens, the camera pans to the goal spots, each with a banner in the top bar ----
// It only visits the goals that are still open on this lot (the saved goal bits, tgHave): the tape spot if the tape is not found, the first and last
// letter if SKATE is not done, then back to you (with the score goal when that is open). Any of A, B, START skips it. The world holds still meanwhile.
// It plays once per lot per session (flySeen: gone at power off); a lot visited again, or the same lot after a retry, goes straight to play.
// camFollow looks at flyX / flyY instead of the skater while flyOn is set (main.c).
static uint64_t flySeen EWRAM_BSS; static u16 flyKey EWRAM_BSS;   // the lots whose flyover already played since power on (a bit per lot) and the town they belong to
static void introFly(void){
    if(!CL_ON||tutOn||tutModal!=TM_NONE||stModal||tgHave==15) return;
    { u16 key=tgKeyNow(); uint64_t b=goalLotBit(tgLotNow()); if(key!=flyKey){ flyKey=key; flySeen=0; } if(flySeen&b) return; flySeen|=b; }   // once per lot per session
    s32 sx[4], sy[4]; const char* tx[4]; int n=0;
    if(!(tgHave&TGF_TAPE)&&!(clGot&32)){ sx[n]=clx[5]*256+128; sy[n]=cly[5]*256+128; tx[n++]="FIND THE HIDDEN TAPE"; }
    if(!(tgHave&TGF_SKATE)){
        if(!(clGot&1)){ sx[n]=clx[0]*256+128; sy[n]=cly[0]*256+128; tx[n++]="SKATE  FIRST LETTER"; }
        if(!(clGot&16)){ sx[n]=clx[4]*256+128; sy[n]=cly[4]*256+128; tx[n++]="SKATE  LAST LETTER"; } }
    if(!n) return;
    sx[n]=lfx; sy[n]=lfy; tx[n++]=(tgHave&TGF_SCORE)?"GOOD LUCK":"SCORE 2000 FOR A GOAL";
    u16 prev=keyNow(); int skip=0; flyOn=1; flyX=lfx; flyY=lfy; camSnap=1; lifeDraw();   // (first picture: at the skater)
    for(int i=0;i<n&&!skip;i++){
        flyX=sx[i]; flyY=sy[i]; lnote=tx[i]; lnoteT=200;
        for(int f=0;f<80&&!skip;f++){
            u16 k=keyNow(), pr=k&~prev; prev=k; if(pr&(K_A|K_B|K_START)) skip=1;
            vsync(); gmTick(); lifeDraw();
        }
    }
    flyOn=0; camSnap=1; lnote=""; lnoteT=0;
    if(skip) while((~REG_KEYINPUT)&0x3FF) vsync();
}
