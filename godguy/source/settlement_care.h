#ifndef GG_SETTLEMENT_CARE_H
#define GG_SETTLEMENT_CARE_H

enum { GG_CITY_REACH=10, GG_WARD_REACH=6, GG_WARD_PATIENTS=3,
       GG_WARD_BUILD_COST=48, GG_WARD_RESERVE=40, GG_WARD_PATIENT_COST=2,
       GG_WARD_HEAL=12 };

static int ggCureConditions(Cr *c){
    u8 before=c->sick;
    if(DISEASE(c)==1) SET_DISEASE(c,2);
    else if(DISEASE(c)==3) SET_DISEASE(c,0);
    c->sick&=(u8)~(ST_ASH_FEVER|ST_COUGH);
    return before!=c->sick;
}

static int ggCareCityLive(int v){
    return (unsigned)v<VIL_N&&vil[v].on&&vil[v].race<8;
}

static int ggCityResident(int v,int x,int y){
    int i=occ[y][x]-1;
    if((unsigned)i>=(unsigned)nCr)return -1;
    const Cr *c=&cr[i];
    int race=vil[v].race;
    return c->alive&&c->x==x&&c->y==y&&sp[c->sp].a==race&&
           vilNear(race,x,y,GG_CITY_REACH)==v?i:-1;
}

static int ggCityHasResident(int v){
    if(!ggCareCityLive(v))return 0;
    const Vil *V=&vil[v];
    for(int dy=-GG_CITY_REACH;dy<=GG_CITY_REACH;dy++){
        int y=V->y+dy,half=ggCircleHalfWidth10(dy);
        if((unsigned)y>=WH)continue;
        for(int x=V->x-half;x<=V->x+half;x++)
            if((unsigned)x<WW&&ggCityResident(v,x,y)>=0)return 1;
    }
    return 0;
}

static int ggCityOwnsWard(int v,int x,int y){
    return bld[y][x]==B_WARD&&bldv[y][x]==v+1;
}

#ifndef PCTEST
static void ggCityHealth(int v,int *sick,int *wards){
    *sick=*wards=0;
    if(!ggCareCityLive(v))return;
    const Vil *V=&vil[v];
    for(int dy=-GG_CITY_REACH;dy<=GG_CITY_REACH;dy++){
        int y=V->y+dy,half=ggCircleHalfWidth10(dy);
        if((unsigned)y>=WH)continue;
        for(int x=V->x-half;x<=V->x+half;x++){
            if((unsigned)x>=WW)continue;
            *wards+=ggCityOwnsWard(v,x,y);
            int i=occ[y][x]-1;
            if((unsigned)i<(unsigned)nCr&&DISEASE(&cr[i])==1&&ggCityResident(v,x,y)>=0)
                ++*sick;
        }
    }
}
#endif

static void ggWardCareTick(int v){
    if(!ggCareCityLive(v))return;
    Vil *V=&vil[v];
    int budget=(V->stock-GG_WARD_RESERVE)/GG_WARD_PATIENT_COST;
    if(budget<=0)return;
    if(budget>GG_WARD_PATIENTS)budget=GG_WARD_PATIENTS;
    int treated[GG_WARD_PATIENTS],count=0;
    // Ward tiles and patients are both visited north to south, west to east.
    for(int dy=-GG_CITY_REACH;dy<=GG_CITY_REACH;dy++){
        int wy=V->y+dy,half=ggCircleHalfWidth10(dy);
        if((unsigned)wy>=WH)continue;
        for(int wx=V->x-half;wx<=V->x+half;wx++){
            if((unsigned)wx>=WW||!ggCityOwnsWard(v,wx,wy))continue;
            int terrain=world[wy][wx];
            if(terrain>=T_N||!((M_LAND>>terrain)&1))continue;
            for(int y=wy-GG_WARD_REACH;y<=wy+GG_WARD_REACH;y++){
                if((unsigned)y>=WH)continue;
                for(int x=wx-GG_WARD_REACH;x<=wx+GG_WARD_REACH;x++){
                    int ax=x-wx,ay=y-wy;
                    if((unsigned)x>=WW||ax*ax+ay*ay>GG_WARD_REACH*GG_WARD_REACH)continue;
                    int i=ggCityResident(v,x,y),prior=0;
                    if(i<0)continue;
                    while(prior<count&&treated[prior]!=i)prior++;
                    if(prior<count)continue;
                    Cr *c=&cr[i];
                    int hp=maxHp(c),helped=ggCureConditions(c);
                    if(c->hp<hp){
                        int raised=c->hp+GG_WARD_HEAL;
                        c->hp=(u8)(raised<hp?raised:hp);
                        helped=1;
                    }
                    if(!helped)continue;
                    treated[count++]=i;
                    V->stock-=GG_WARD_PATIENT_COST;
                    if(count==budget)return;
                }
            }
        }
    }
}

#endif
