// Shared civic events on the DS, DSi and New 3DS world layouts.
#define PCTEST 1
#include "source/main.c"

static int failures;
#define CHECK(condition, message) do { \
    if(!(condition)){ fprintf(stderr,"FAIL: %s\n",message); failures++; } \
} while(0)

static void resetPlanet(void){
    cLife=0;
    rs=4242;
    newWorld();
    worldSeed=0; // Deterministic Dark age for the scheduled-event seeds.
    tick=year=0;
    gx.dis=0;
    weather=WX_CLEAR;
    weatherT=900;
    for(int y=0;y<WH;y++)for(int x=0;x<WW;x++)world[y][x]=T_GRASS;
}

static void scheduledEvent(int at,u32 seed){
    tick=at;
    rs=seed;
    eventTick();
}

static int populatedTown(int race,int x,int y){
    int town=vilFound(race,x,y);
    if(town<0||addCr(race,x,y)<0){
        fprintf(stderr,"Could not populate a civic event fixture at %d,%d\n",x,y);
        exit(2);
    }
    vilTick(town);
    return town;
}

static void ruinPlot(int x,int y,int owner){
    world[y][x]=T_DIRT;
    bld[y][x]=B_RUIN;
    bldv[y][x]=(u8)(owner+1);
}

static void emptyPlanetEvents(void){
    static const struct { u32 seed; const char *description; } civic[]={
        {3,"an empty world has no harvest to announce"},
        {7,"an empty world has no creatures to give munchies to"},
        {15,"an empty world has no festival to announce"},
        {1,"an empty world has no golden age to announce or record"},
    };
    resetPlanet();
    for(unsigned i=0;i<sizeof civic/sizeof *civic;i++){
        strcpy(info,"VISIBLE STATUS");
        scheduledEvent(1500*(i+1),civic[i].seed);
        CHECK(!strcmp(info,"VISIBLE STATUS")&&jrN==0,civic[i].description);
    }
    jrN=0;
    scheduledEvent(7500,2);
    CHECK(weather==WX_SNOW&&weatherT==1800&&jrN==1&&strstr(jr[0],"COLD SNAP"),
          "an empty world still gets a cold snap and its journal entry");
}

static void inhabitedPlanetEvents(void){
    resetPlanet();
    int first=populatedTown(0,24,32);
    int second=populatedTown(1,84,32);
    vil[first].stock=80;
    vil[second].stock=380;
    scheduledEvent(1500,3);
    CHECK(vil[first].stock==180&&vil[second].stock==400,
          "a harvest restocks existing towns up to capacity");
    scheduledEvent(3000,423);
    CHECK(HAS(&cr[0],TR_MUNCH)&&cr[0].food==200,
          "the Great Munchies feeds an eligible inhabitant");

    int firstKing=kdFound(first),secondKing=kdFound(second);
    if(firstKing<0||secondKing<0){
        fprintf(stderr,"Could not found kingdoms for the civic event fixture\n");
        exit(2);
    }
    kdWar(firstKing,secondKing,1);
    vil[first].foe=(u8)(second+1);
    vil[second].foe=(u8)(first+1);
    warMatrix();
    scheduledEvent(4500,15);
    CHECK(!vil[first].foe&&!vil[second].foe&&!kd[firstKing].war&&!kd[secondKing].war&&!warM[0][1],
          "a festival ends village feuds and kingdom wars");

    vilL[first]=37;
    vilL[second]=95;
    jrN=0;
    scheduledEvent(6000,1);
    CHECK(vilL[first]==52&&vilL[second]==100&&jrN==1&&strstr(jr[0],"GOLDEN AGE"),
          "a golden age raises city loyalty and records the event");
}

static void abandonedPlanetEvents(void){
    static const int events[]={EV_HARVEST,EV_FEST,EV_GOLDEN};
    resetPlanet();
    int town=populatedTown(0,40,40);
    int king=kdFound(town);
    CHECK(king>=0,"found a kingdom before abandonment");
    killCr(0);
    CHECK(vil[town].pop>0&&!cr[0].alive,"the last death leaves a stale census temporarily");
    for(int census=0;census<2;census++){
        if(census){compact();vilTick(town);}
        CHECK(vil[town].on&&kd[king].on,"empty town and kingdom have not been removed yet");
        for(unsigned e=0;e<sizeof events/sizeof *events;e++){
            strcpy(info,"VISIBLE STATUS");jrN=0;fxQ=-1;
            eventDo(events[e]);
            CHECK(!strcmp(info,"VISIBLE STATUS")&&jrN==0&&fxQ==-1,
                  "recently abandoned communities do not announce civic benefits");
        }
    }
}

static void reconstructionFullCycle(void){
    static const int centers[]={20,48,76,104};
    int visits[4]={0,0,0,0};
    resetPlanet();
    for(int city=0;city<4;city++)populatedTown(0,centers[city],32);
    for(int attempt=1;attempt<=40;attempt++){
        for(int city=0;city<4;city++){
            vil[city].stock=100;
            ruinPlot(centers[city]-4,28,-1);
        }
        scheduledEvent(attempt*1500,14);
        for(int city=0;city<4;city++)visits[city]+=vil[city].stock==92;
    }
    CHECK(visits[0]==10&&visits[1]==10&&visits[2]==10&&visits[3]==10,
          "sparse towns receive equal turns over complete reconstruction cycles");
}

static void reconstructionRotates(void){
    static const int centers[]={20,48,76,104};
    static const struct { int at; u16 stocks[4]; } expected[]={
        {1500,{100,92,100,100}},
        {3000,{100,92,92,100}},
        {4500,{100,92,92,92}},
    };
    resetPlanet();
    for(int city=0;city<4;city++){
        int town=populatedTown(0,centers[city],32);
        vil[town].stock=100;
    }
    jrN=0;
    for(unsigned i=0;i<sizeof expected/sizeof *expected;i++){
        // Every town still has an eligible ruin when the next caravan is due.
        for(int city=0;city<4;city++)ruinPlot(centers[city]-4,28,-1);
        scheduledEvent(expected[i].at,14);
        int stockMatches=1;
        for(int city=0;city<4;city++)stockMatches&=vil[city].stock==expected[i].stocks[city];
        if(!stockMatches){
            fprintf(stderr,"Tick %d stocks %u %u %u %u, wanted %u %u %u %u\n",
                    tick,vil[0].stock,vil[1].stock,vil[2].stock,vil[3].stock,
                    expected[i].stocks[0],expected[i].stocks[1],expected[i].stocks[2],expected[i].stocks[3]);
        }
        CHECK(stockMatches,"scheduled reconstruction rotates among available towns");
        CHECK(jrN==(int)i+1&&strstr(jr[i],"REBUILDS"),"each reconstruction records work in the journal");
    }
}

static void reconstructionRespectsPlots(void){
    resetPlanet();
    int town=populatedTown(0,40,40);
    int neighbor=populatedTown(1,84,40);
    if(addCr(0,36,36)<0){
        fprintf(stderr,"Could not occupy a civic event fixture plot\n");
        exit(2);
    }
    ruinPlot(36,36,-1);
    ruinPlot(37,36,neighbor);
    ruinPlot(38,36,town);
    ruinPlot(39,36,-1);
    ruinPlot(40,36,-1);
    vil[town].stock=56;
    jrN=0;

    lw[LW_GROWTH]=1;
    eventDo(EV_REBUILD);
    CHECK(vil[town].stock==56&&bld[36][38]==B_RUIN&&jrN==0,
          "reconstruction skips work when City Growth is off");
    lw[LW_GROWTH]=0;
    scheduledEvent(1500,14);
    CHECK(bld[36][36]==B_RUIN&&occ[36][36]&&bld[36][37]==B_RUIN&&bldv[36][37]==neighbor+1,
          "reconstruction leaves occupied and foreign ruins intact");
    CHECK(bld[36][38]==B_NONE&&world[36][38]==T_GRASS&&bldv[36][38]==0&&
          bld[36][39]==B_NONE&&bld[36][40]==B_RUIN&&vil[town].stock==40&&jrN==1,
          "reconstruction reclaims only as many plots as the supply reserve allows");
}

int main(void){
    makeSpecies();
    makeItems();
    emptyPlanetEvents();
    inhabitedPlanetEvents();
    abandonedPlanetEvents();
    reconstructionRotates();
    reconstructionFullCycle();
    reconstructionRespectsPlots();
    printf("Civic events (%d town slots): %d failures\n",VIL_N,failures);
    return failures!=0;
}
