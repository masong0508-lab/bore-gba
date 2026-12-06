// Shared Field Hospital regression using the actual save, ledger and input code.
#define UI_NOTRANS 1
#define main ds_main
#include "source/main.c"
#undef main

static void check(int ok,const char *message){
    if(!ok){ fprintf(stderr,"HOSPITAL FAIL: %s\n",message); exit(1); }
}

static int city,neighbor,patient;
enum { WARD_X=54, WARD_Y=50, WARD_CHOICE=15 };

static void stageCities(void){
    cLife=0; planetSize=128;
    newWorld();
    memset(world,T_GRASS,sizeof world);
    bioClear();
    city=vilFound(1,47,50);
    neighbor=vilFound(1,63,50);
    patient=addCr(1,48,50);
    check(city>=0&&neighbor>=0&&patient>=0,"stage two cities and a known resident");
    lw[LW_GROWTH]=1;
    titleOn=menuOn=storyOn=extrasView=0;
    camX=38*8; camY=40*8;
    power=PW_N-1;
    constructionTurn=-1;
}

static int textMatches(int x,int y,const char *expected,int color){
    for(;*expected;expected++,x+=6){
        const unsigned char *glyph=font5x7[(unsigned char)*expected-32];
        for(int row=0;row<7;row++)for(int col=0;col<6;col++){
            int lit=col<5&&((glyph[row]>>(4-col))&1);
            if((uiBuf[(y+row)*256+x+col]==color)!=lit)return 0;
        }
    }
    return 1;
}

static void ledger(int citySlot){
    page=14; extrasView=1;
    wTab=wTabPrev=2; wCity=citySlot; wSel=0;
    hud();
    check(wn==8,"City Ledger retains its eight action rows");
}

static void checkClinicLedger(void){
    stageCities();
    vil[city].stock=30;
    vilSick[city]=1;
    cr[patient].sick=1|ST_ASH_FEVER|ST_COUGH|ST_INVINCIBLE;
    ledger(city);
    check(textMatches(8,151,"FOOD 30  SICK 1",U_DIM),"the ledger renders an actively sick resident");
    int hp=cr[patient].hp;
    u32 uses=stUse;
    fieldMode=FIELD_CLINIC;
    power=PW_N-2;
    usePower(48,50,1);
    check(cr[patient].sick==(2|ST_INVINCIBLE)&&cr[patient].hp==hp&&
          vil[city].stock==30&&stUse==uses+1&&fxQ==FX_BLESS,
          "the free Clinic preserves HP, stock, unrelated status, stat and sound");
    ledger(city);
    check(vilSick[city]==1,"the clinic must leave the simulation sickness cache alone");
    check(textMatches(8,151,"FOOD 30  SICK 0",U_DIM),"the actual ledger remains stale after the free Clinic");
    puts("HOSPITAL CLINIC LEDGER OK");
}

static void checkLoadedLedger(void){
    const char *path="hospital-ledger.sav";
    stageCities();
    vil[city].stock=30;
    int other=addCr(1,56,50), foreign=addCr(2,52,52), zombie=addCr(1,50,52);
    check(other>=0&&foreign>=0&&zombie>=0,"stage an overlapping city, foreign people and a zombie");
    cr[patient].sick=cr[other].sick=cr[foreign].sick=1;
    cr[zombie].sick=3;
    check(saveGameRaw(path),"write the Growth-off ledger fixture");
    cr[patient].sick=0; lw[LW_GROWTH]=0;
    check(loadGameRaw(path),"load the Growth-off ledger fixture");
    remove(path);
    check(!LAWON(LW_GROWTH),"Growth remains off after load");
    ledger(city);
    check(textMatches(8,151,"FOOD 30  SICK 1",U_DIM),"actual ledger after Growth-off load misses active plague");
    ledger(neighbor);
    check(textMatches(8,151,"FOOD 30  SICK 1",U_DIM),"only the nearest same-people city counts the overlap patient");
    puts("HOSPITAL LOADED LEDGER OK");
}

static void checkCatalog(void){
    static const int oldTypes[]={2,12,13,14,16,15,18,19,20,17,29,30,31,27,28};
    for(int i=0;i<15;i++){
        int type=constructionTypes[i];
        if(type>=B_N)type=29+type-GG_MARKET_SQUARE;
        check(type==oldTypes[i],"all fifteen old choices keep their index");
    }
    check(B_WARD==29&&B_WARD==B_N-1,"ward appends saved building ID 29");
    check(GG_CONSTRUCTION_N==WARD_CHOICE+1,"Field Hospital is missing after the fifteen existing BUILD choices");
    check(!strcmp(constructionName(WARD_CHOICE),"FIELD HOSPITAL"),"the appended choice is named FIELD HOSPITAL");
    puts("HOSPITAL CATALOG OK");
}

static void stageBuild(void){
    constructionCancelAim();
    zSet(Z_NORMAL);
    stageCities();
    constructionMode=WARD_CHOICE;
    constructionTurn=0;
    for(int y=WARD_Y-4;y<=WARD_Y+4;y++)for(int x=WARD_X-4;x<=WARD_X+4;x++){
        bld[y][x]=bldv[y][x]=0;
    }
    vil[city].stock=88;
}

static void checkRecipe(const GgBuildPlan *plan,int turn){
    static const char rows[6][6]={"..=..",".===.","O=H=F",".===.","..=..","..L.."};
    static const int kinds[256]={['=']=B_PAVING,['O']=B_WELL,
        ['H']=B_WARD,['F']=B_FARM};
    int n=0;
    for(int dy=-2;dy<=3;dy++)for(int dx=-2;dx<=2;dx++){
        char part=rows[dy+2][dx+2];
        if(part=='.')continue;
        int x=turn==0?dx:turn==1?-dy:turn==2?-dx:dy;
        int y=turn==0?dy:turn==1?dx:turn==2?-dy:-dx;
        int found=0;
        for(int i=0;i<plan->count;i++)
            found+=plan->cell[i].dx==x&&plan->cell[i].dy==y&&
                   plan->cell[i].kind==kinds[(unsigned char)part];
        check(found==1,"every rotated ward, well, farm, court and landing tile must match the recipe");
        n++;
    }
    check(plan->count==n,"only the specified footprint cells are occupied");
}

static void checkBuild(void){
    check(GG_CONSTRUCTION_N>WARD_CHOICE,"the funded Field Hospital recipe is missing");
    for(int turn=0;turn<4;turn++){
        stageBuild();
        constructionTurn=turn;
        GgBuildPlan plan={0};
        check(constructionPlan(&plan,WARD_X,WARD_Y)==GG_SITE_CLEAR,"the whole rotated hospital previews on clear land");
        checkRecipe(&plan,turn);
        int wx=WARD_X+(turn==0?0:turn==1?-3:turn==2?0:3);
        int wy=WARD_Y+(turn==0?3:turn==1?0:turn==2?-3:0);
        world[wy][wx]=T_SAND;
        check(constructionPlan(&plan,WARD_X,WARD_Y)==GG_SITE_CLEAR,"sand can host the unchanged landing grade");
        u32 uses=stUse;
        int farms=vil[city].farms;
        fxQ=-1;
        constructionFinish(&plan,WARD_X,WARD_Y);
        check(vil[city].stock==40&&vil[neighbor].stock==30&&stUse==uses+1&&fxQ==FX_BLESS&&
              vil[city].farms==farms+1,"construction charges 48 once and records one Build and one farm");
        for(int i=0;i<plan.count;i++){
            const GgPlanCell *part=&plan.cell[i];
            int x=WARD_X+part->dx,y=WARD_Y+part->dy;
            check(bld[y][x]==(part->kind?part->kind:B_PAVING)&&bldv[y][x]==city+1,
                  "every accepted footprint cell gets the correct city and building");
        }
        check(world[wy][wx]==T_SAND,"the landing preserves its grade");
        fxQ=-1;
        constructionFinish(&plan,WARD_X,WARD_Y);
        check(vil[city].stock==40&&stUse==uses+1&&fxQ==-1,"a duplicate release charges and plays nothing");
    }
    stageBuild();
    constructionTurn=-1;
    world[WARD_Y+3][WARD_X]=T_MOUNT;
    GgBuildPlan autoPlan={0};
    check(constructionPlan(&autoPlan,WARD_X,WARD_Y)==GG_SITE_CLEAR,"Auto finds an accessible hospital orientation");
    checkRecipe(&autoPlan,1);

    stageBuild();
    vil[city].stock=0;
    constructionMode=0;
    constructionTurn=0;
    GgBuildPlan oldPlan={0};
    check(constructionPlan(&oldPlan,WARD_X,WARD_Y)==GG_SITE_CLEAR,"Family House still previews with an empty store");
    constructionFinish(&oldPlan,WARD_X,WARD_Y);
    check(bld[WARD_Y][WARD_X]==B_HOUSE_EW&&vil[city].stock==0,"old choices keep their original no-stock construction behavior");
    puts("HOSPITAL RECIPE AND COST OK");
}

static void cityBoundary(void){
    tick=640; vilCur=VIL_N-1;
    for(int i=0;i<nCr;i++)cr[i].t=0;
    simulate();
}

static void checkScheduledCare(void){
    stageCities();
    check(!LAWON(LW_GROWTH),"build care fixture with Growth off");
    putBld(city,45,50,B_WARD);
    putBld(city,51,50,B_WARD);
    int next=addCr(1,49,50), third=addCr(1,52,50), fourth=addCr(1,53,50);
    check(next>=0&&third>=0&&fourth>=0,"stage four distinct residents in deterministic order");
    cr[patient].sick=1|ST_ASH_FEVER|ST_COUGH|ST_INVINCIBLE|ST_MOTIVATED;
    cr[next].sick=3|ST_HANDSOME;
    cr[third].sick=ST_COUGH;
    cr[fourth].sick=1;
    cr[patient].hp=cr[next].hp=1;
    cr[third].hp=(u8)(maxHp(&cr[third])-1);
    vil[city].stock=46;
    u32 uses=stUse;
    paused=1;
    cityBoundary();
    check(vil[city].stock==46&&cr[patient].hp==1,"paused simulation does not provide treatment");
    paused=0; tick=639;
    simulate();
    check(vil[city].stock==46&&cr[patient].hp==1,"treatment waits until the city schedule");
    cityBoundary();
    check(vil[city].stock==40&&cr[patient].hp==13&&cr[next].hp==13&&
          cr[third].hp==maxHp(&cr[third])&&cr[fourth].sick==1,
          "the city turn with Growth off spends six stock on at most three distinct patients");
    check(cr[patient].sick==(2|ST_INVINCIBLE|ST_MOTIVATED)&&cr[next].sick==ST_HANDSOME&&cr[third].sick==0,
          "care cures Clinic conditions and leaves every unrelated status");
    check(stUse==uses,"automatic care never records a power use");
    vil[city].stock=100;
    cr[patient].hp=cr[next].hp=cr[third].hp=1;
    ggWardCareTick(city);
    check(vil[city].stock==94&&cr[fourth].sick==1,
          "even a well-funded city can treat at most three patients each turn");
    puts("HOSPITAL SCHEDULED CARE OK");
}

static void checkWardTile(void){
    int ward=B_WARD;
    for(int race=0;race<8;race++){
        int medical=0,walls=0,roof=0,door=0;
        int distant=bZoomCol(ward,race);
        check(distant!=bZoomCol(B_FARM,race)&&distant!=bZoomCol(B_PAVING,race)&&
              distant!=bZoomCol(B_WELL,race),"the small view distinguishes ward, farm, paving and well");
        for(int y=0;y<8;y++)for(int x=0;x<8;x++){
            int pix=bldPix(ward,race,x,y);
            medical+=pix==140; walls+=pix==143||pix==136;
            roof+=pix==PX_ROOFL+race||pix==128+race;
            door+=pix==SH(T_DIRT,1);
        }
        check(medical>=5&&walls>=6&&roof>=4&&door>=2,
              "Ward lacks its shared pale walls, green medical mark, roof or doorway");
    }
    puts("HOSPITAL SHARED TILE ART OK");
}

static u8 beforeTerrain[sizeof world],beforeBuildings[sizeof bld],beforeOwners[sizeof bldv];
static u16 beforeStock[VIL_N];
static u32 beforeUses;

static void snapshotBuild(void){
    memcpy(beforeTerrain,world,sizeof world);
    memcpy(beforeBuildings,bld,sizeof bld);
    memcpy(beforeOwners,bldv,sizeof bldv);
    for(int v=0;v<VIL_N;v++)beforeStock[v]=vil[v].stock;
    beforeUses=stUse;
    fxQ=-1;
}

static void noBuild(const char *message){
    check(!memcmp(beforeTerrain,world,sizeof world)&&
          !memcmp(beforeBuildings,bld,sizeof bld)&&
          !memcmp(beforeOwners,bldv,sizeof bldv)&&stUse==beforeUses&&fxQ!=FX_BLESS,message);
    for(int v=0;v<VIL_N;v++)check(beforeStock[v]==vil[v].stock,message);
}

static void refuse(const GgBuildPlan *plan,int x,int y,int status,const char *message){
    snapshotBuild();
    constructionFinish(plan,x,y);
    noBuild(message);
    check(!strcmp(info,constructionIssue(status))&&fxQ==-1,message);
}

static void checkInvalidBuilds(void){
    GgBuildPlan plan={0};
    stageBuild();
    check(constructionPlan(&plan,WARD_X,WARD_Y)==GG_SITE_CLEAR,"stage a fully visible funded proposal");
    vil[city].stock=87;
    refuse(&plan,WARD_X,WARD_Y,GG_SITE_STOCK,"release cannot spend the reserve after stores fall");

    stageBuild();
    vil[city].stock=87;
    check(constructionPlan(&plan,WARD_X,WARD_Y)==GG_SITE_STOCK,"short stores show a preview error");
    vil[city].stock=88;
    refuse(&plan,WARD_X,WARD_Y,GG_SITE_STOCK,"an invalid preview cannot build after a deposit just before release");

    stageBuild();
    check(constructionPlan(&plan,WARD_X,WARD_Y)==GG_SITE_CLEAR,"stage a resident-backed proposal");
    vil[city].pop=200;
    killNat(patient);
    refuse(&plan,WARD_X,WARD_Y,GG_SITE_RESIDENTS,"cached population cannot fund an abandoned city");

    stageBuild();
    check(constructionPlan(&plan,81,54)==GG_SITE_CITY,"no live city gives a distinct preview error");
    refuse(&plan,81,54,GG_SITE_CITY,"unowned wilderness cannot build a paid hospital");

    stageBuild();
    check(constructionPlan(&plan,WARD_X,WARD_Y)==GG_SITE_CLEAR,"stage a dry proposal");
    world[WARD_Y][WARD_X]=T_WATER;
    refuse(&plan,WARD_X,WARD_Y,GG_SITE_LAND,"release rechecks flooding at the ward");

    stageBuild();
    check(constructionPlan(&plan,WARD_X,WARD_Y)==GG_SITE_CLEAR,"stage an empty proposal");
    check(addCr(1,WARD_X-2,WARD_Y)>=0,"stage an arrival on the well plot");
    refuse(&plan,WARD_X,WARD_Y,GG_SITE_BUSY,"release rechecks creature occupancy in every plot");

    stageBuild();
    check(constructionPlan(&plan,WARD_X,WARD_Y)==GG_SITE_CLEAR,"stage a clear landing");
    world[WARD_Y+3][WARD_X]=T_MOUNT;
    refuse(&plan,WARD_X,WARD_Y,GG_SITE_ACCESS,"release rechecks the landing grade");

    stageBuild();
    check(constructionPlan(&plan,WARD_X,WARD_Y)==GG_SITE_CLEAR,"stage a clear castle approach");
    putBld(city,WARD_X+2,WARD_Y-1,B_GATE_NS);
    refuse(&plan,WARD_X,WARD_Y,GG_SITE_FORT,"release protects an adjacent gate approach");

    stageBuild();
    vil[city].x=9;
    moveTo(&cr[patient],patient,9,50);
    check(constructionPlan(&plan,3,50)==GG_SITE_EDGE,"the full footprint respects the existing two-tile margin");
    refuse(&plan,3,50,GG_SITE_EDGE,"release cannot place a partial footprint at a map edge");

    stageBuild();
    putBld(-1,WARD_X,WARD_Y+3,B_PAVING);
    putBld(-1,WARD_X+1,WARD_Y,B_PAVING);
    check(constructionPlan(&plan,WARD_X,WARD_Y)==GG_SITE_CLEAR,"reused public paving and landing are allowed");
    constructionFinish(&plan,WARD_X,WARD_Y);
    check(vil[city].stock==40&&bldv[WARD_Y+3][WARD_X]==0&&bldv[WARD_Y][WARD_X+1]==0,
          "reused public paving stays public after building");

    for(int i=0;i<2;i++){
        stageBuild();
        check(constructionPlan(&plan,WARD_X,WARD_Y)==GG_SITE_CLEAR,"stage a proposal before another city paves");
        putBld(neighbor,WARD_X+(i?0:1),WARD_Y+(i?3:0),B_PAVING);
        refuse(&plan,WARD_X,WARD_Y,GG_SITE_FOREIGN,"release refuses foreign reused paving or landing");
        check(constructionPlan(&plan,WARD_X,WARD_Y)==GG_SITE_FOREIGN,"foreign paving also marks the preview invalid");
    }

    stageBuild();
    check(constructionPlan(&plan,WARD_X,WARD_Y)==GG_SITE_CLEAR,"stage the original city slot");
    Vil original=vil[city];
    vilRaze(city,0);
    check(vilFound(original.race,original.x,original.y)==city,"recreate city in the same slot and position");
    vil[city].nm1=original.nm1; vil[city].nm2=original.nm2; vil[city].stock=88;
    refuse(&plan,WARD_X,WARD_Y,GG_SITE_CHANGED,"release cannot debit even an identically named replacement city");

    stageBuild();
    int k=kdFound(city);
    check(k>=0,"stage a kingdom backing the proposal");
    check(constructionPlan(&plan,WARD_X,WARD_Y)==GG_SITE_CLEAR,"stage the original kingdom slot");
    Kd previous=kd[k];
    kdDie(k);
    kd[k]=previous;
    refuse(&plan,WARD_X,WARD_Y,GG_SITE_CHANGED,"release refuses a retired and reused kingdom slot");

    stageBuild();
    camX=WARD_X*8-4;
    check(constructionPlan(&plan,WARD_X,WARD_Y)==GG_SITE_VIEW,"partially clipped normal footprint shows a preview error");
    camX=38*8;
    refuse(&plan,WARD_X,WARD_Y,GG_SITE_VIEW,"a clipped proposal cannot build just because the camera moves on release");

    stageBuild();
    int scale=hwUiScale;
    hwUiScale=0;
    zSet(Z_MICRO);
    zcx=WARD_X*8+4; zcy=WARD_Y*8+5; zClamp(); zSyncCam();
    check(constructionPlan(&plan,WARD_X,WARD_Y)==GG_SITE_VIEW,"Micro refuses a partial six-row upright footprint");
    constructionTurn=-1;
    check(constructionPlan(&plan,WARD_X,WARD_Y)==GG_SITE_CLEAR,"Micro Auto chooses a fully visible horizontal footprint");
    checkRecipe(&plan,1);
    zSet(Z_NORMAL);
    hwUiScale=scale;
    puts("HOSPITAL REVALIDATES EVERY FOOTPRINT, OWNER AND RESERVE OK");
}

static void checkCareEligibility(void){
    stageCities();
    putBld(city,WARD_X,WARD_Y,B_WARD);
    int other=addCr(1,56,50),foreign=addCr(2,53,52),outside=addCr(1,47,50);
    int dead=addCr(1,51,51),missing=addCr(1,52,51),healthy=addCr(1,49,51);
    check(other>=0&&foreign>=0&&outside>=0&&dead>=0&&missing>=0&&healthy>=0,
          "stage city, foreign, outside, dead, missing and healthy residents");
    for(int i=0;i<nCr;i++) if(i!=healthy)cr[i].sick=1;
    occ[51][52]=0;
    cr[dead].alive=0;
    cr[healthy].hp=(u8)(maxHp(&cr[healthy])+1);
    int healthyHp=cr[healthy].hp;
    u32 rng=rs,uses=stUse;
    fxQ=-1;
    for(int stock=40;stock<=42;stock++){
        vil[city].stock=(u16)stock;
        ggWardCareTick(city);
        check(vil[city].stock==(stock==42?40:stock)&&DISEASE(&cr[patient])==(stock==42?2:1),
              "only 42 stock funds a treatment while preserving the 40-stock reserve");
    }
    check(cr[other].sick==1&&cr[foreign].sick==1&&cr[outside].sick==1&&cr[dead].sick==1&&
          cr[missing].sick==1&&cr[healthy].hp==healthyHp,"only a living city member within ward range improves");
    vil[city].stock=46;
    ggWardCareTick(city);
    check(vil[city].stock==46&&rs==rng&&stUse==uses&&fxQ==-1,
          "healthy patients and absent candidates cost no stock or RNG, sound or power use");

    static const int invalidGround[]={T_WATER,T_DEEP,T_MOUNT,T_LAVA,255};
    cr[patient].sick=1;
    for(unsigned i=0;i<sizeof invalidGround/sizeof *invalidGround;i++){
        world[WARD_Y][WARD_X]=(u8)invalidGround[i];
        ggWardCareTick(city);
        check(vil[city].stock==46&&cr[patient].sick==1,"a ward in invalid terrain immediately stops service");
    }
    world[WARD_Y][WARD_X]=T_WATER;
    ledger(city);
    check(textMatches(8,151,"FOOD 46  SICK 2  WARDS 1",U_DIM),
          "the ledger shows the physically intact ward during a flood");
    for(int i=0;i<3;i++){
        world[WARD_Y][WARD_X]=T_SNOW;
        bld[WARD_Y][WARD_X]=(u8)(i==2?B_RUIN:B_WARD);
        bldv[WARD_Y][WARD_X]=(u8)(i==0?0:i==1?neighbor+1:city+1);
        ggWardCareTick(city);
        check(vil[city].stock==46&&cr[patient].sick==1,"unowned, foreign and ruined ward tiles give no care");
    }
    bld[WARD_Y][WARD_X]=B_WARD;
    ggWardCareTick(city);
    check(vil[city].stock==44&&cr[patient].sick==2,"restored valid land resumes care at the six-tile boundary");

    static const u8 land[]={T_GRASS,T_FOREST,T_HILL,T_SAND,T_DESERT,T_SWAMP,T_JUNGLE,T_SNOW,T_DIRT};
    for(unsigned i=0;i<sizeof land/sizeof *land;i++){
        world[WARD_Y][WARD_X]=land[i];
        vil[city].stock=42;
        cr[patient].sick=1;
        ggWardCareTick(city);
        check(vil[city].stock==40&&cr[patient].sick==2,"each M_LAND terrain supports an intact city ward");
    }

    int k=kdFound(city),otherK=kdFound(neighbor);
    check(k>=0&&otherK>=0,"stage capture of a ward town");
    kd[otherK].war=(u16)(1u<<k);
    vil[city].stock=84;
    cr[patient].sick=1;
    check(vilConquer(city,neighbor)&&vilK[city]==otherK+1,"the town is captured without razing its hospital");
    ggWardCareTick(city);
    check(vil[city].stock==40&&cr[patient].sick==2,"the conquered ward treats residents from the city's remaining stores");

    stageCities();
    putBld(city,58,50,B_WARD);
    int nearWard=addCr(1,54,50);
    check(nearWard>=0,"stage a member near an out-of-range ward");
    cr[nearWard].sick=1;
    vil[city].stock=46;
    ggWardCareTick(city);
    check(cr[nearWard].sick==1&&vil[city].stock==46,"owned wards outside the city's radius cannot treat");
    putBld(city,WARD_X,WARD_Y,B_WARD);
    killNat(patient); killNat(nearWard);
    ggWardCareTick(city);
    check(vil[city].stock==46,"an abandoned city does not pay for treatment");
    puts("HOSPITAL CARE ELIGIBILITY AND RESERVES OK");
}

static void checkWardSave(void){
    const char *path="hospital-ward.sav";
    stageBuild();
    GgBuildPlan plan={0};
    check(constructionPlan(&plan,WARD_X,WARD_Y)==GG_SITE_CLEAR,"stage ward through Build for save round trip");
    constructionFinish(&plan,WARD_X,WARD_Y);
    cr[patient].sick=1|ST_ASH_FEVER;
    cr[patient].hp=2;
    vil[city].stock=44;
    tick=639; vilCur=VIL_N-1;
    check(saveGameRaw(path),"save the ward through the v14 writer");
    FILE *f=fopen(path,"rb");
    SaveHdr h;
    check(f&&fread(&h,sizeof h,1,f)==1&&h.ver==14&&h.szCr==sizeof(Cr)&&h.szVil==sizeof(Vil),
          "v14 header and record sizes remain valid");
    long pos=(long)sizeof h+WARD_Y*3*h.gw+h.gw+WARD_X;
    check(!fseek(f,pos,SEEK_SET)&&fgetc(f)==B_WARD&&
          !fseek(f,pos+h.gw,SEEK_SET)&&fgetc(f)==city+1,
          "ward and owner remain in the existing tile row bytes");
    check(!fseek(f,0,SEEK_END),"read v14 save extent");
    long wardLength=ftell(f);
    fclose(f);
    bld[WARD_Y][WARD_X]=B_NONE;
    bldv[WARD_Y][WARD_X]=0;
    check(saveGameRaw("hospital-base.sav"),"write a matching world without a ward");
    f=fopen("hospital-base.sav","rb");
    check(f&&!fseek(f,0,SEEK_END)&&ftell(f)==wardLength,"the ward adds no extra raw save bytes");
    long end=wardLength-8-(long)sizeof rz;
    for(int ver=13;ver>=11;ver--){
        if(ver==12)end-=20; // GGF1 and its 16 power favorites.
        if(ver==11)end-=8;  // GGU1 and its high trait bits.
        h.ver=(u16)ver;
        FILE *old=fopen("hospital-legacy.sav","wb");
        check(old&&!fseek(f,sizeof h,SEEK_SET)&&fwrite(&h,sizeof h,1,old)==1,
              "write matching legacy header");
        for(long left=end-(long)sizeof h;left>0;){
            u8 buf[512];
            size_t bytes=left>(long)sizeof buf?sizeof buf:(size_t)left;
            check(fread(buf,1,bytes,f)==bytes&&fwrite(buf,1,bytes,old)==bytes,
                  "copy existing legacy records and trailers");
            left-=(long)bytes;
        }
        check(fclose(old)==0,"close legacy save");
        check(loadGameRaw("hospital-legacy.sav")&&bld[WARD_Y][WARD_X]==B_NONE&&
              DISEASE(&cr[patient])==1,"v11, v12 and v13 continue to load");
    }
    fclose(f);
    remove("hospital-base.sav");
    remove("hospital-legacy.sav");

    check(loadGameRaw(path)&&bld[WARD_Y][WARD_X]==B_WARD&&bldv[WARD_Y][WARD_X]==city+1&&
          vil[city].stock==44&&cr[patient].sick==(1|ST_ASH_FEVER)&&
          tick==639&&vilCur==VIL_N-1&&!LAWON(LW_GROWTH),"v14 reload restores a funded ward and its existing schedule");
    remove(path);
    paused=0;
    tick++;
    cr[patient].t=0;
    simulate();
    check(vil[city].stock==42&&cr[patient].sick==2&&cr[patient].hp==14,
          "care resumes at the saved city boundary without a new timer");
    ledger(city);
    check(textMatches(8,151,"FOOD 42  SICK 0  WARDS 1",U_DIM),"ledger shows the ward and cured plague immediately");
    puts("HOSPITAL V14 SAVE, RESUME AND V11-13 LOAD OK");
}

static const char *captureDir;
static void capture(const char *name,int map){
    if(!captureDir)return;
    char path[512];
    static u8 rgb[320*240*3];
    check(snprintf(path,sizeof path,"%s/%s.ppm",captureDir,name)<(int)sizeof path,"capture filename fits");
    memset(rgb,0,sizeof rgb);
    if(map){
        shimLut(shimLutM,BG_PALETTE);
        shimLut(shimLutP,SPRITE_PALETTE);
        shimDrawMain(rgb,320,32);
    }else{
        shimLut(shimLutS,BG_PALETTE_SUB);
        shimDrawSub(rgb,320,32);
    }
    FILE *f=fopen(path,"wb");
    check(f!=NULL,"open framebuffer capture");
    fprintf(f,"P6\n256 192\n255\n");
    for(int y=24;y<216;y++)check(fwrite(rgb+(y*320+32)*3,1,256*3,f)==256*3,"write framebuffer");
    check(fclose(f)==0,"close framebuffer capture");
}

static int cityKing,neighborKing;
static void stageTouchBuild(void){
    stageBuild();
    page=0; paused=1; winX=-99;
    tick=2048; weather=WX_CLEAR; applyLight();
    tbCat=tbHome(power); tbBuild();
}

void shimInput(int videoFrame,int *held,int *x,int *y){
    // Presenting a new LCD layout can advance VBlank without polling input.
    // Run the fixture by input polls so every press is delivered.
    static int nextFrame;
    int frame=nextFrame++;
    (void)videoFrame;
    *held=0; *x=WARD_X*8+4-camX; *y=WARD_Y*8+4-camY;
    if(frame==6){
        stageTouchBuild();
        constructionMode=WARD_CHOICE-1;
        cityKing=kdFound(city); neighborKing=kdFound(neighbor);
        check(cityKing>=0&&neighborKing>=0,"stage kingdoms for a conquest during a held preview");
        kd[neighborKing].war=(u16)(1u<<cityKing);
        vil[city].stock=180;
    }
    if(frame==7)*held=KEY_X;
    if(frame==8){
        check(constructionMode==WARD_CHOICE&&constructionTurn==-1,"X selects the appended hospital in Auto");
        toastT=0; hud();
        check(textMatches(24,166,"COST 48 STOCK. KEEP 40 IN STORE",U_DIM),"hospital tool renders cost and store reserve");
        capture("ward-build-help",0);
    }
    if(frame>=9&&frame<=13)*held=KEY_TOUCH;
    if(frame==12){
        check(constructionAimPending&&constructionGhostValid&&bld[WARD_Y][WARD_X]==B_NONE&&
              vil[city].stock==180,"held contact previews all plots before spending any stock");
        check(vilConquer(city,neighbor),"conquer the city after the accepted preview");
        snapshotBuild();
    }
    if(frame==13)check(constructionAimPending&&!constructionGhostValid&&strstr(info,"CITY CHANGED"),
                       "the same held anchor cannot silently bind the new kingdom");
    if(frame==15)noBuild("release after conquest does not change any terrain, building, store or statistic");

    if(frame>=18&&frame<=25){
        *held=KEY_TOUCH;
        if(frame<21){ *x-=8; *y-=8; }
    }
    if(frame==20)check(constructionGhostValid&&constructionGhostX==WARD_X-1&&
                       constructionGhostY==WARD_Y-1,"a fresh contact can aim near the captured city");
    if(frame==24){
        check(constructionGhostValid&&constructionGhostX==WARD_X&&constructionGhostY==WARD_Y&&
              vil[city].stock==90,"moving the stylus creates a fresh proposal at the new anchor");
        capture("ward-preview-normal",1);
    }
    if(frame==28){
        check(bld[WARD_Y][WARD_X]==B_WARD&&vil[city].stock==42&&stUse==beforeUses+1,
              "the actual lift builds and charges exactly once");
        capture("ward-built-normal",1);
        cr[patient].sick=1;
        openFieldLedger(city); hud();
        capture("ward-city-ledger",0);
        check(closeFieldLedger(KEY_B),"Survey ledger still returns to the map");
        zSet(Z_CLOSE);
        zcx=WARD_X*8+4; zcy=WARD_Y*8+4; zClamp(); zSyncCam();
    }
    if(frame==31){
        capture("ward-built-close",1);
        zSet(Z_MICRO);
        zcx=WARD_X*8+4; zcy=WARD_Y*8+4; zClamp(); zSyncCam();
    }
    if(frame==34)capture("ward-built-micro",1);

    if(frame>=36&&frame<84){
        int test=(frame-36)/12,step=(frame-36)%12;
        if(step==0){ stageTouchBuild(); snapshotBuild(); }
        if(step>=1&&step<=5)*held=KEY_TOUCH;
        if(step==4&&test!=1)check(constructionGhostValid,"stage a valid preview before the cancellation");
        if(test==0&&step==5)*held|=KEY_B;
        if(test==1&&step<4)*y=TB_Y+1;
        if(test==2&&step==5)*held|=KEY_START;
        if(test==3&&step==5)*held|=KEY_R;
        if(step==8){
            check(!constructionAimPending&&!constructionGhostShown,"canceled stroke leaves no live preview");
            noBuild("panning, toolbar origin, menu and power switch do not build or spend stock");
            if(test==3)check(pw[power].kind!=PK_BUILD,"power switch is delivered by R");
        }
    }
    if(frame==84){
        puts("HOSPITAL HELD STYLUS, RELEASE AND CANCELLATION OK");
        exit(0);
    }
}
void shimPresent(void){}

int main(int argc,char **argv){
    if(argc>2){ fprintf(stderr,"usage: %s [CAPTURE_DIRECTORY]\n",argv[0]); return 2; }
    if(argc==2)captureDir=argv[1];
    mapPtr=(u16*)bgGetMapPtr(0); mapPtr1=(u16*)bgGetMapPtr(1);
    makeSpecies(); makeItems();
    checkClinicLedger();
    checkLoadedLedger();
    checkCatalog();
    checkBuild();
    checkInvalidBuilds();
    checkScheduledCare();
    checkCareEligibility();
    checkWardSave();
    checkWardTile();
    return ds_main();
}
