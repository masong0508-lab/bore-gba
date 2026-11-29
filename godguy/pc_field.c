// Exercise the shared sandbox actions and DS-style controls on the host shim.
#define UI_NOTRANS 1
#define main ds_main
#include "source/main.c"
#undef main

void shimPresent(void){}

static void check(int ok,const char *message){
    if(ok) return;
    fprintf(stderr,"FAIL: %s\n",message);
    exit(1);
}

static int ledgerFeedback(int color){
    for(int y=160;y<176;y++) for(int x=8;x<230;x++)
        if(uiBuf[y*256+x]==color) return 1;
    return 0;
}

static void checkLedgerLinks(int city,int capital,int kingdom){
    static const int badOwners[]={0,KN_N,KN_N+1};
    for(unsigned i=0;i<sizeof badOwners/sizeof *badOwners;i++){
        vilK[city]=(u8)badOwners[i];
        wTab=wTabPrev=2; wCity=city; wSel=5;
        worldInput(KEY_A); hud();
        check(wTab==2&&wCity==city&&ledgerFeedback(U_RED),
              "independent, fallen and invalid owners leave visible city feedback");
    }
    vilK[city]=(u8)(kingdom+1);
    int caps[]={0,VIL_N+1,capital+1,city+1};
    for(unsigned i=0;i<sizeof caps/sizeof *caps;i++){
        kd[kingdom].cap=(u8)caps[i];
        if(i==2) vil[capital].on=0;
        if(i==3) vilK[city]=0;
        wTab=wTabPrev=3; wKing=kingdom; wSel=7;
        worldInput(KEY_A); hud();
        check(wTab==3&&wKing==kingdom&&ledgerFeedback(U_RED),
              "missing, invalid, dead and transferred capitals leave visible kingdom feedback");
    }
    vil[capital].on=1;
    vilK[city]=(u8)(kingdom+1);
    kd[kingdom].cap=(u8)(capital+1);
    wSel=7; worldInput(KEY_A); hud();
    check(wTab==2&&wCity==capital&&!ledgerFeedback(U_RED),"capital opens its city and clears the failed link feedback");
}

static void checkLedgerAid(int city,int neighbor,int person,int visitor,int kingdom,int other){
    int folk[10]={person};
    for(int i=1;i<10;i++){
        folk[i]=addCr(1,42+i,48);
        check(folk[i]>=0,"stage hungry residents");
    }
    for(int i=0;i<10;i++) cr[folk[i]].food=50;
    cr[visitor].food=50;
    vil[neighbor].x=56;
    int otherResident=addCr(1,52,50);
    check(otherResident>=0,"stage a same-race resident closer to the other city");
    cr[otherResident].food=50;
    vil[city].stock=20;
    wTab=wTabPrev=2; wCity=city; wSel=6;
    u32 uses=stUse;
    fxQ=-1;
    worldInput(KEY_A); hud();
    int fed=0;
    for(int i=0;i<10;i++) fed+=cr[folk[i]].food==85;
    check(fed==8&&vil[city].stock==12&&cr[visitor].food==50&&cr[otherResident].food==50,
          "ledger rations spend one stock per fed resident, add 35 food and stop at eight");
    killNat(otherResident);
    vil[neighbor].x=65;
    check(stUse==uses+1&&fxQ==FX_BLESS&&ledgerFeedback(U_GREEN),
          "successful rations record one use, request the field sound and show feedback");
    worldInput(KEY_DOWN); hud();
    check(!ledgerFeedback(U_GREEN),"changing the selected action clears ration feedback");
    vil[city].stock=0; wSel=6;
    fxQ=-1; worldInput(KEY_A); hud();
    check(stUse==uses+1&&fxQ!=FX_BLESS&&ledgerFeedback(U_RED),"empty stores do not issue or count rations");
    wCity=neighbor; hud();
    check(!ledgerFeedback(U_RED),"changing the city clears feedback on the same row");
    wCity=city;
    vil[city].stock=12;
    for(int i=0;i<10;i++) cr[folk[i]].food=65;
    worldInput(KEY_A); hud();
    check(vil[city].stock==12&&stUse==uses+1&&ledgerFeedback(U_RED),"sated residents are ineligible for rations");
    cr[person].food=50;
    fieldMode=FIELD_RATIONS;
    fxQ=-1; usePower(47,50,1);
    check(cr[person].food==85&&vil[city].stock==11&&stUse==uses+2&&fxQ==FX_BLESS,
          "map rations have the same cost, food gain, stat and sound as ledger rations");

    wSel=7;
    vil[city].stock=12; vil[neighbor].stock=250;
    kd[other].war=0;
    worldInput(KEY_A); hud();
    check(vil[city].stock==12&&vil[neighbor].stock==250&&ledgerFeedback(U_RED),"disabled relief routes prevent ledger shipments");
    lw[LW_RELIEF]=1;
    kd[other].allies=0;
    worldInput(KEY_A); hud();
    check(vil[city].stock==12&&vil[neighbor].stock==250&&ledgerFeedback(U_RED),"a one-sided alliance cannot supply relief");
    kd[other].allies=(u16)(1u<<kingdom);
    kd[other].war=(u16)(1u<<kingdom);
    worldInput(KEY_A); hud();
    check(vil[city].stock==12&&vil[neighbor].stock==250&&ledgerFeedback(U_RED),"an ally at war with the selected kingdom cannot supply relief");
    kd[other].war=0;
    vil[neighbor].x=72;
    worldInput(KEY_A); hud();
    check(vil[city].stock==12&&vil[neighbor].stock==250&&ledgerFeedback(U_RED),"relief respects the route distance limit");
    vil[neighbor].x=65;
    vil[neighbor].stock=159;
    worldInput(KEY_A); hud();
    check(vil[city].stock==12&&vil[neighbor].stock==159&&ledgerFeedback(U_RED),"relief requires a donor with surplus stock");
    vil[neighbor].stock=250;
    vil[city].pop=0;
    worldInput(KEY_A); hud();
    check(vil[city].stock==44&&vil[neighbor].stock==218&&ledgerFeedback(U_GREEN),"living residents receive up to 32 stock from a real donor");
    worldInput(KEY_A); hud();
    check(vil[city].stock==64&&vil[neighbor].stock==198&&ledgerFeedback(U_GREEN),"a shipment fills the remaining shortfall only");
    worldInput(KEY_A); hud();
    check(vil[city].stock==64&&vil[neighbor].stock==198&&ledgerFeedback(U_RED),"a stocked city cannot request another shipment");
    vil[city].stock=12;
    vil[city].pop=10;
    cr[person].sick&=(u8)~ST_INVINCIBLE;
    for(int i=0;i<10;i++) killNat(folk[i]);
    check(!cr[person].alive,"stage an empty city despite its stale population tally");
    worldInput(KEY_A); hud();
    check(vil[city].stock==12&&vil[neighbor].stock==198&&ledgerFeedback(U_RED),"a stale population tally cannot supply an empty city");
    worldInput(KEY_X); hud();
    check(!ledgerFeedback(U_RED),"changing tabs clears the relief feedback");
}

static void checkLedgerTargets(int city,int kingdom){
    for(hwUiScale=0;hwUiScale<3;hwUiScale++){
        for(int tab=2;tab<=3;tab++){
            wTab=wTabPrev=tab; wCity=city; wKing=kingdom; wSel=0;
            hud();
            int rows=tab==2?8:9;
            check(wn==rows,"civic links fit in the existing ledger row count");
            for(int row=tab==2?5:7;row<rows;row++){
                int y=31+12*row+6;
                int hit=uiHitSlop(hwUiScale?2:4,y);
                check(hit>=0&&uiBtns[hit].sp==&wSel&&uiBtns[hit].sv==row&&uiBtns[hit].key==KEY_A,
                      "civic row hit targets activate the intended action at each touch scale");
            }
        }
        wTab=wTabPrev=0;
        hud();
        for(int y=39;y<=53;y++) for(int x=240;x<=254;x++)
            if((x-247)*(x-247)+(y-46)*(y-46)<=49)
                check(uiHitSlop(x,y)<0,"the little globe stays outside all expanded action targets");
    }
    hwUiScale=0;
}

static int checkFieldTools(void){
    mapPtr=(u16*)bgGetMapPtr(0);
    mapPtr1=(u16*)bgGetMapPtr(1);
    makeSpecies();
    makeItems();
    cLife=0;
    newWorld();
    memset(world,T_GRASS,sizeof world);
    bioClear();

    check(!LAWON(LW_RELIEF)&&!LAWON(LW_GREENBELT),"new policies default to off");
    int field=-1,construction=-1,special=-1;
    for(int i=0;i<PW_N;i++){
        if(pw[i].kind==PK_FIELD)field=i;
        if(pw[i].kind==PK_BUILD)construction=i;
        if(pw[i].kind==PK_SPECIAL)special=i;
    }
    check(field>=0&&construction>=0&&special>=0,"find Field Tools, Build and Special Event");
    power=field;
    tbBuild();
    check(tbN<12&&tbPos(power)>=0,"field tools are in the starter kit");
    check(tbPos(construction)<0&&tbHome(construction)==4,"construction starts in Folk");
    tbStep(1);
    check(pw[power].kind==PK_INSPECT,"R wraps inside the Kit");
    tbStep(-1);
    check(pw[power].kind==PK_FIELD,"L wraps inside the Kit");
    for(int i=0;i<PW_N;i++){
        check((unsigned)uiIconForKind(pw[i].kind)<sizeof icon10/sizeof *icon10,"every power has a valid icon");
        tbCat=tbHome(i);
        tbBuild();
        check(tbPos(i)>=0,"every power is reachable from its tab");
    }
    tbCat=0;
    favPow[special]=1;
    tbBuild();
    check(tbPos(special)>=0,"starred powers appear in Kit");
    tbCat=0;
    tbBuild();

    int city=vilFound(1,47,50), neighbor=vilFound(1,65,50);
    check(city>=0&&neighbor>=0,"set up nearby cities");
    putBld(city,40,51,B_HOUSE);
    titleOn=paused=0;
    fieldMode=FIELD_SURVEY;
    usePower(40,51,1);
    check(fieldLedgerOpen&&extrasView&&paused&&wTab==2&&wCity==city,"survey opens the building owner's ledger");
    check(closeFieldLedger(KEY_B)&&!paused&&!extrasView,"survey returns to the running map");
    paused=1;
    usePower(47,50,1);
    check(closeFieldLedger(KEY_START)&&paused,"survey preserves an already paused map");

    int person=addCr(1,47,51), visitor=addCr(2,48,51);
    check(person>=0&&visitor>=0,"stage two creatures");
    cr[person].food=cr[visitor].food=50;
    vil[city].stock=5;
    fieldMode=FIELD_RATIONS;
    usePower(47,50,0);
    check(vil[city].stock==5,"holding the stylus doesn't spend rations");
    usePower(47,50,1);
    check(vil[city].stock==4&&cr[person].food==85&&cr[visitor].food==50,"rations spend city stock on eligible folk");

    cr[person].sick=1|ST_ASH_FEVER|ST_COUGH|ST_INVINCIBLE;
    fieldMode=FIELD_CLINIC;
    usePower(47,50,1);
    check(cr[person].sick==(2|ST_INVINCIBLE),"clinic cures disease and preserves unrelated status");

    setCell(47,52,T_DIRT);
    bioSet(47,52,1);
    bld[52][47]=B_RUIN;
    bioSet(47,50,2);
    fieldMode=FIELD_RESTORE;
    usePower(47,52,1);
    check(world[52][47]==T_GRASS&&bioAt(47,52)==0&&bld[52][47]==B_NONE,"restore clears ruined soil");
    check(bld[50][47]==B_HALL&&bioAt(47,50)==2,"restore preserves occupied infrastructure");

    vil[city].stock=12; vil[neighbor].stock=250;
    int k=kdFound(city), other=kdFound(neighbor);
    check(k>=0&&other>=0&&other!=k,"stage two kingdoms");
    kd[k].allies|=(u16)(1u<<other);
    check(!villageRelief(city),"one-sided alliances cannot send supplies");
    kd[other].allies|=(u16)(1u<<k);
    check(villageRelief(city)==32&&vil[city].stock==44&&vil[neighbor].stock==218,"allied relief conserves stock and caps a shipment");
    kd[other].war|=(u16)(1u<<k);
    check(!villageRelief(city)&&vil[city].stock==44,"wartime rivals withhold relief");

    extrasView=1; page=14;
    checkLedgerAid(city,neighbor,person,visitor,k,other);
    checkLedgerLinks(city,neighbor,other);
    checkLedgerTargets(city,other);

    for(int y=44;y<=56;y++) for(int x=41;x<=53;x++) setCell(x,y,T_DIRT);
    vil[city].farms=1;
    u32 rng=rs;
    check(villageGreenbelt(city)==1&&rs==rng,"greenbelt restores land without drawing RNG");
    int restored=0;
    for(int y=44;y<=56;y++) for(int x=41;x<=53;x++) restored+=world[y][x]==T_GRASS;
    check(restored==1,"one greenbelt site on each city turn");

    wTab=wTabPrev=5;
    camX=90; camY=65;
    wSel=1; worldInput(KEY_A);
    check(mapPinMask==1,"pin is stored through world menu");
    camX=131; camY=153;
    wSel=2; worldInput(KEY_A);
    check(camX==90&&camY==65&&!extrasView,"pin recall returns the camera to the saved view");
    wSel=3; worldInput(KEY_A);
    check(!mapPinMask,"clear removes the pin");

    // Run from a temporary directory like the other shim benchmarks.
    const char *save="field-test.sav";
    lw[LW_RELIEF]=lw[LW_GREENBELT]=favPow[field]=favPow[construction]=1;
    int savedStock=vil[city].stock, savedOwner=vilK[city];
    check(saveGameRaw(save),"field save is writable");
    gxDefaults();
    favPow[field]=favPow[construction]=0;
    vil[city].stock=400; vilK[city]=0;
    mapPinMask=1;
    check(loadGameRaw(save),"field save is readable");
    remove(save);
    check(LAWON(LW_RELIEF)&&LAWON(LW_GREENBELT)&&favPow[field]&&favPow[construction],
          "policy and power favorites round-trip");
    check(vil[city].stock==savedStock&&vilK[city]==savedOwner,"city stock and kingdom ownership round-trip after ledger actions");
    check(!mapPinMask,"session pins reset when another world is loaded");

    stUse=0;
    startWorld(0);
    check(tbCat==0&&pw[power].kind==PK_PAINT&&pw[power].arg==T_GRASS,"new worlds start at the Grass tool in Kit");
    check(starterHint()!=NULL&&spSel==0,"opening hint explains the next action and SPAWN defaults to folk");
    check((unsigned)camX<=WW*8-256&&(unsigned)camY<=WH*8-192,"starter camera stays inside the world");
    check(tbStamp==tbDrawKey(),"toolbar draw key is current");
    puts("FIELD TOOLS, CARE POLICIES AND MAP PINS OK");
    return 0;
}

static int keyCity,keyCapital;
static u32 touchUses;
enum { KEY_KINGDOM=6 };
static int menuStart,flatStart,inspectionFinished;
#ifdef GG_HAS_GLOBE
static int globeStart,globeSurveyFrame,ledgerRotX,ledgerRotY,ledgerCamX,ledgerCamY;
#endif

static void stageLedger(void){
    cLife=0;
    newWorld();
    memset(world,T_GRASS,sizeof world);
    bioClear();
    keyCity=vilFound(1,47,50);
    keyCapital=vilFound(1,65,50);
    int first=vilFound(1,91,50);
    check(keyCity>=0&&keyCapital>=0&&first>=0&&kdFound(first)==0,"stage the first live kingdom");
    int second=kdFound(keyCapital);
    check(second==1,"stage the second live kingdom");
    kd[KEY_KINGDOM]=kd[second]; kd[second].on=0;
    vilK[keyCity]=vilK[keyCapital]=KEY_KINGDOM+1;
    for(int i=0;i<10;i++){
        int person=addCr(1,42+i,49);
        check(person>=0,"stage a resident for held-touch rations");
        cr[person].food=50;
    }
    vil[keyCity].stock=20;
    for(int i=0;i<PW_N;i++) if(pw[i].kind==PK_FIELD) power=i;
    fieldMode=FIELD_SURVEY;
    titleOn=paused=0;
    camX=304; camY=352;
    storyOn=1; chapter=1; dlgPend=-1; storyGoalT=60;
    kingSel=0;
    touchUses=stUse;
    usePower(47,50,1);
    hud();
}

static int checkJumpInput(int frame,int *held){
    static const struct { int zoom, survey, go; } cases[]={
        {Z_CLOSE,1,0},  // links and B leave this inspection camera in place
        {Z_CLOSE,1,1},
        {Z_MICRO,0,1},
#ifdef GG_HAS_GLOBE
        {Z_PLANET,1,1},
#endif
    };
    static unsigned current;
    static int start;
    int zoom=cases[current].zoom, go=cases[current].go;
    if(!start){
        zSet(Z_NORMAL);
        camX=184; camY=363;
        zSet(zoom);
        if(cases[current].survey) usePower(go?65:47,50,1);
        else { menuOpenPage(14); wTab=wTabPrev=2; wCity=keyCapital; }
        wSel=go?4:5;
        hud();
        start=shimFrame+2;
        return 0;
    }
    int step=frame-start;
    if(step==0) *held=KEY_A;
    if(!go&&step==2){
        check(wTab==3&&wKing==KEY_KINGDOM&&camX==184&&camY==363&&zl==Z_CLOSE,
              "the kingdom link preserves the Close camera");
        wSel=7;
        *held=KEY_A;
    }
    if(!go&&step==4){
        check(wTab==2&&wCity==keyCapital&&camX==184&&camY==363&&zl==Z_CLOSE,
              "the capital link preserves the Close camera");
        *held=KEY_B;
    }
    if(step<7) return 0;
    check(!fieldLedgerOpen&&!extrasView&&paused&&!shimSwap,"the ledger has returned to the paused map");
    if(!go) check(zl==Z_CLOSE&&camX==184&&camY==363,"B restores the same Close camera after following links");
    else {
        check(inspKind==2&&inspIdx==keyCapital,"Go There inspects the selected city");
        if(camX!=392||camY!=304)
            fprintf(stderr,"Go There zoom %d camera %d,%d, expected 392,304\n",zoom,camX,camY);
        check(camX==392&&camY==304,"Go There reaches the selected city after drawing subsequent frames");
        check(zl==Z_NORMAL&&!zBmp&&!view3d,"Go There presents the destination on the normal map");
    }
    start=0;
    return ++current==sizeof cases/sizeof *cases;
}

void shimInput(int frame,int*held,int*x,int*y){
    *held=0; *x=*y=0;
    check(frame<1000,"ledger input script finished");
    if(frame==6) stageLedger();
    if(frame<6) return;
    if(frame<=83) check(camX==304&&camY==352&&pw[power].kind==PK_FIELD&&fieldMode==FIELD_SURVEY
                        &&storyOn&&chapter==1&&dlgPend==-1&&storyGoalT==60,
                        "ledger links preserve camera, power and the active story handoff");
    if(frame==7||frame==9||frame==11||frame==15) *held=KEY_UP;
    if(frame==13||frame==17||frame==19) *held=KEY_A;
    if(frame==14) check(page==14&&wTab==3&&wKing==KEY_KINGDOM&&paused,"city action follows the live kingdom slot by key");
    if(frame==18) check(page==10&&kingSel==1&&uiBuf[17*256+7]==40+KEY_KINGDOM&&paused,
                        "culture shows the sparse kingdom in its dense list position");
    if(frame==20) check(page==14&&wTab==3&&wKing==KEY_KINGDOM&&paused,
                        "culture A returns to the kingdom without leaking into pause");
    if(frame>=21&&frame<25){ *held=KEY_TOUCH; *x=100; *y=121; }
    if(frame==25) check(page==14&&wTab==2&&wCity==keyCapital&&paused,"capital touch selects the capital ledger");
    if(frame==26) *held=KEY_LEFT;
    if(frame>=28&&frame<67){ *held=KEY_TOUCH; *x=110; *y=109; }
    if(frame==67) check(wCity==keyCity&&vil[keyCity].stock==12&&stUse==touchUses+1&&ledgerFeedback(U_GREEN),
                        "held stylus issues a single batch and leaves visible feedback");
    if(frame>=68&&frame<72){ *held=KEY_TOUCH; *x=110; *y=97; }
    if(frame>=73&&frame<77){ *held=KEY_TOUCH; *x=110; *y=133; }
    if(frame>=78&&frame<82){ *held=KEY_TOUCH; *x=211; *y=6; }
    if(frame==82) check(page==14&&wTab==3&&wKing==KEY_KINGDOM&&paused,
                        "the Culture Tree touch button returns to its kingdom");
    if(frame>=83&&frame<87){ *held=KEY_TOUCH; *x=128; *y=185; }
    if(frame==87){
        check(!fieldLedgerOpen&&!extrasView&&!paused,"Survey footer returns to the running map after following links");
        paused=1;
        usePower(47,50,1); hud();
        wSel=5;
        *held=KEY_A;
    }
    if(frame==89) *held=KEY_B;
    if(frame>=90&&!menuStart){
        check(!fieldLedgerOpen&&!extrasView&&paused,"B returns to the already paused map after following a link");
        mScr=2; mSel=3; menuOpenPage(14);
        wTab=wTabPrev=3; wKing=KEY_KINGDOM; wSel=8;
        hud();
        menuStart=shimFrame+2;
    }
    if(!menuStart) return;
    int step=frame-menuStart;
    if(step==0) *held=KEY_A;
    if(step==2){
        check(page==10&&extrasView&&paused,"regular menu entry can follow the Culture Tree link");
        *held=KEY_A;
    }
    if(step==4){
        check(page==14&&extrasView&&paused,"Culture returns to the standard World page");
        *held=KEY_R;
    }
    if(step==6){
        check(page==7&&extrasView&&paused,"R still moves to the neighboring Extras page");
        *held=KEY_L;
    }
    if(step==8){
        check(page==14&&extrasView&&paused,"L still returns to World from the neighboring Extras page");
        *held=KEY_START;
    }
    if(step<11) return;
    if(!flatStart){
        check(!extrasView&&menuOn&&mScr==2&&mSel==3&&paused,
              "linked Culture retains the standard World's original menu return");
        menuOn=0;
        camX=184; camY=363;
        hud();
        flatStart=shimFrame+2;
    }
    step=frame-flatStart;
    if(step>=0&&step<34){ *held=KEY_TOUCH; *x=192; *y=37; }
    if(step==30){
        check(fieldLedgerOpen&&wTab==2&&wCity==keyCity&&paused&&shimSwap,
              "holding the map touch that opened Survey does not change its selected city");
    }
    if(step>=30&&step<34) *held|=KEY_B;
    if(step>=31&&step<34){ *x=198; *y=40; }
    if(step<36) return;
    if(!inspectionFinished){
#ifdef GG_HAS_GLOBE
        if(!globeStart){
            check(!fieldLedgerOpen&&paused&&!shimSwap&&camX==184&&camY==363,
                  "closing Survey consumes its opening touch until release instead of panning the map");
            zSet(Z_PLANET);
            faceTile(vil[keyCity].x,vil[keyCity].y,&rotX,&rotY);
            hud();
            globeStart=shimFrame+2;
        }
        step=frame-globeStart;
        if(step>=0&&step<28){ *held=KEY_TOUCH; *x=128; *y=96; }
        if(step>=3&&fieldLedgerOpen&&!globeSurveyFrame){
            check(wTab==2&&wCity==keyCity&&paused&&shimSwap,"globe touch displays the city ledger on the touch LCD");
            ledgerRotX=rotX; ledgerRotY=rotY; ledgerCamX=camX; ledgerCamY=camY;
            globeSurveyFrame=frame;
        }
        if(globeSurveyFrame&&step<=38){
            check(view3d&&zl==Z_PLANET&&rotX==ledgerRotX&&rotY==ledgerRotY&&camX==ledgerCamX&&camY==ledgerCamY,
                  "Survey keeps the globe camera fixed until it returns to play");
        }
        if(step==29) check(globeSurveyFrame&&wTab==2&&wCity==keyCity,"held globe touch opens Survey only once");
        if(step>=31&&step<36){ *held=KEY_TOUCH; *x=110; *y=97; }
        if(step==37) check(wTab==3&&wKing==KEY_KINGDOM&&extrasView&&paused,"globe Survey routes a fresh touch to the live kingdom action");
        if(step==38) *held=KEY_START;
        if(step<41) return;
        check(!extrasView&&paused&&!shimSwap&&view3d&&zl==Z_PLANET,"Start returns to the paused globe after following a link");
#else
        check(!fieldLedgerOpen&&paused&&!shimSwap&&camX==184&&camY==363,
              "closing Survey consumes its opening touch until release instead of panning the map");
#endif
        inspectionFinished=1;
    }
    if(!checkJumpInput(frame,held)) return;
    puts("CIVIC LEDGER CAMERA JUMPS OK");
    puts("CIVIC LEDGER KEY AND TOUCH OK");
    zSet(Z_NORMAL);
    checkFieldTools();
    exit(0);
}

int main(void){ return ds_main(); }
