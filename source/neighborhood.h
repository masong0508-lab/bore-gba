// neighborhood.h - THE NEIGHBORHOOD: a town of lots to live in, visit and build on (The Sims 1 neighbourhood screen, with the later games'
// town editing: paint the land, lay roads, plant trees, place and remove lots, seasons and the time of day).
//
// THE TOWN   a grid of cells (SMALL 24 x 24, MEDIUM 32, LARGE 40, HUGE 48, MASSIVE 64: picked when the town is made, nbT.w / nbT.h), each a terrain (grass, dirt, sand, water, plaza, road) and an optional decoration (tree, pine, bush,
//            flowers, rock, lamp, bench, fountain).
// LOTS       up to 48 rectangles of 4 to 10 cells a side (a bigger town gets whole districts of them: nbDistricts). A cell is 4 x 4 tiles of the room map, so lots run from 16 x 16 to 40 x 40 tiles.
//            RESIDENTIAL (a house to live in; one of them is your HOME) or COMMUNITY (park, skate park, plaza, lounge, old town).
// THE LIVE MAP  the room you play and build always belongs to one lot (nbT.cur). Going to another lot first stores this one in a HOUSE slot
//            (all three floors, named after the lot; slots.h finds a free run), then loads the other lot's slot, or builds its starting layout.
//            The room builder keeps its cursor inside the lot (edX0..edY1); its RESET rebuilds the lot's starting layout.
// MONEY      MOVE IN buys the lot (land + everything built on it) and sells your old home for its value, from the life's cash (sims.h).
// SAVED      in a TOWN slot run (slots.h, kind 3: one slot, two for a big town), found by its kind; written when you leave the screen and after every
//            lot change. 'TWN2': the header, the size, the cells actually used, every lot and its roof (nbPack). An old 'TWN1' (24 x 24, 16 lots) still loads.
// HOOK       nbDrawLotModel() draws a lot's building as a small icon. A later version can draw the real house there (every floor of its slot).
//
// Needs before it: the map and floors (lifeMap, floorMap, wallMap, mapGen, gRoom, gBox, gPut, gLine, mapSave, mapScan, flHome, flBlankUpper,
// flEnsure, flPlaneAt, curFl), slots.h, lifeMode, mapEditor, the UI kit (box, menu, toast, helpScreen, text, rect, px, line, disc, present,
// keyNow), sims.h (simsDefaults, simsLoad, simsSaveNow, simMoney).
#define NB_WMAX 64
#define NB_HMAX 64
#define NB_W (nbT.w)   // the live town's size (every town keeps its own)
#define NB_H (nbT.h)
#define NB_LOTS 48
#define NB_LOTS1 16   // lots a 'TWN1' town held
#define NB_NAME 10
enum { NT_GRASS, NT_DIRT, NT_SAND, NT_WATER, NT_PLAZA, NT_ROAD, NT_AVENUE, NT_N };   // (AVENUE last: a saved town keeps its land)
#define NB_RD(t) ((t)==NT_ROAD||(t)==NT_AVENUE)   // a road of any kind
enum { DC_NONE, DC_TREE, DC_PINE, DC_BUSH, DC_FLOWER, DC_ROCK, DC_LAMP, DC_BENCH, DC_FOUNTAIN, DC_SIGNAL, DC_STOP, DC_BUSSTOP, DC_HYDRANT, DC_CONE, DC_OWE, DC_OWW, DC_OWS, DC_OWN, DC_PARKING, DC_N };   // (new ones at the end: a saved town keeps its decor)
#define NB_ONEWAY(d) ((d)>=DC_OWE&&(d)<=DC_OWN)   // a one-way arrow: DC_OWE + the direction (0 +x, 1 -x, 2 +y, 3 -y, as nbCarTurn's table)
#define NB_ROADDC(d) ((d)==DC_LAMP||(d)==DC_FOUNTAIN||(d)==DC_SIGNAL||(d)==DC_STOP||(d)==DC_CONE||NB_ONEWAY(d))   // what may stand on a road cell
static u8 nbNlW=4, nbNlH=4;   // NEW LOT: the size you set (cells of 4 x 4 tiles; 3 .. 10 each way)
static u8 nbBrush, nbUndoOk; static u8 nbUndo[NB_HMAX][NB_WMAX] EWRAM_BSS;   // the brush (0 one cell, 1 three by three) and the last stroke's undo
enum { LKIND_RES, LKIND_COMM };
enum { CT_PARK, CT_SKATE, CT_PLAZA, CT_LOUNGE, CT_OLDTOWN, CT_BOTH, CT_PRISON, CT_ARMS, CT_DISP,
       CT_TACO, CT_GYM, CT_ARCADE, CT_CLUB, CT_GROCER, CT_BANK, CT_HOSPITAL, CT_CAFE, CT_BAR, CT_SALON, CT_PETSHOP, CT_LIBRARY, CT_CASINO, CT_CINEMA, CT_POOL,   // venues.h
       CT_SPACE, CT_DOJO,   // venues.h too: the packs' places (expand.h)
       CT_SKSHOP,   // venues.h: the SKATE SHOP (board.h: where boards come from)
       CT_N };   // CT_BOTH: a park and a skate park in one (what a community flag and a skate flag together make)
static const char* const ntNm[NT_N]={"GRASS","DIRT","SAND","WATER","PLAZA","ROAD","AVENUE"};
static const char* const dcNm[DC_N]={"CLEAR","TREE","PINE","BUSH","FLOWERS","ROCK","LAMP","BENCH","FOUNTAIN","TRAFFIC LIGHT","STOP SIGN","BUS STOP","HYDRANT","ROAD CONE","ONE WAY","ONE WAY","ONE WAY","ONE WAY","PARKING"};
static const char* const ctNm[CT_N]={"PARK","SKATE PARK","PLAZA","LOUNGE","OLD TOWN","PARK + SKATE","PRISON","ARMS SHOP","DISPENSARY",
    "TACO BORE","GYM","ARCADE","NIGHTCLUB","GROCERY","BANK","HOSPITAL","CAFE","BAR","SALON","PET SHOP","LIBRARY","CASINO","CINEMA","POOL","SPACEPORT","DOJO","SKATE SHOP"};
static const char* const seasNm[4]={"SPRING","SUMMER","FALL","WINTER"};
static const char* const todNm[3]={"DAY","DUSK","NIGHT"};
typedef struct { u8 on,x,y,w,h,kind,type; s8 slot; char name[NB_NAME+1]; u8 floors; u16 value; } NbLot;   // value: what it sells for, in units of NB_UNIT simoleons
typedef struct { char tag[4]; char name[NB_NAME+1]; u8 season,tod,home,cur,zoom,pad[3]; u8 w,h,ver,spare; u8 cell[NB_HMAX][NB_WMAX]; NbLot lot[NB_LOTS]; u8 roof[NB_LOTS][5]; } Town;   // (in RAM: room for the biggest town)
typedef struct { char tag[4]; char name[NB_NAME+1]; u8 season,tod,home,cur,zoom,pad[3]; u8 cell[24][24]; NbLot lot[NB_LOTS1]; u8 roof[NB_LOTS1][5]; } TownV1;   // a 'TWN1' town as it was saved   // roof (APPENDED, older towns have none: zeros = the old automatic roof): per lot [0] style (low nibble: PYRAMID FLAT HIP SHED) + colour (high nibble: 0 auto, 1-8 palette, 9 custom), [1] height 0 auto / 1-15, [2] overhang 0-7, [3..4] custom RGB555
#define NB_TOWN_V1 ((unsigned)__builtin_offsetof(TownV1,roof))   // the size of a town saved before roofs existed: still loads, its roofs are all automatic
static Town nbT EWRAM_BSS;
#define NB_UNIT 40   // a lot's saved value is in units of this many simoleons (a u16 then reaches 2.6 million; an old town's numbers just scale up)
static int nbPrice(const NbLot*L){ return (int)L->value*NB_UNIT; }   // what the lot costs / sells for
static int nbWho(int li,char*nm); static int nbLives(int li); static int hhPlayAt(int li); static int hhNewAt(int li);   // households.h: who lives on a lot, playing them, new Sims
static u8 nbOk;                  // nbT holds a town
static int nbTS=-1;              // the slot nbT was loaded from (or -1: a new town, it gets a free slot)
typedef struct { char tag[4]; char name[NB_NAME+1]; u8 season,tod,home,cur,zoom,pad[3]; } TownHd;   // the start of a Town: enough to know a town by name and whether it is the live one
_Static_assert(sizeof(TownHd)==__builtin_offsetof(Town,w),"TownHd must be the start of Town");
#define NB_ACT pad[0]            // bit 0: 1 = the live room belongs to this town (its lot cur). Bit 1: a BLANK town (grows as empty land, see nbGenS / nbExpand). Test bit 0 only: (x.NB_ACT&1)
#define NB_GR(c) ((c)&7)
#define NB_DC(c) ((c)>>3)

// ---------- lots and the room map ----------
static void nbRect(const NbLot*L,int*x0,int*y0,int*x1,int*y1){ int tw=L->w*4, th=L->h*4; *x0=(MW-tw)/2; *y0=(MH-th)/2; *x1=*x0+tw-1; *y1=*y0+th-1; }
static void nbBounds(void){   // the room builder's cursor stays on the live lot
    edX0=0; edY0=0; edX1=MW-1; edY1=MH-1;
    if(nbOk&&nbT.cur<NB_LOTS&&nbT.lot[nbT.cur].on) nbRect(&nbT.lot[nbT.cur],&edX0,&edY0,&edX1,&edY1);
}
static u8 nbEditPass;   // 1 only while the town view's BUILD opens a lot: the one way into a community lot's room builder
static int nbBarred(void){   // 1 = the live room is a COMMUNITY lot and you got there by visiting it. Like the Sims, a community lot is built from the neighborhood view, never while you are standing in it:
    // the builder, the pause menu's EDIT MAP, BUILD ROOM in the main menu, the creator's BUILD button and loading a blueprint over it all say no
    return nbOk&&!nbEditPass&&nbT.cur<NB_LOTS&&nbT.lot[nbT.cur].on&&nbT.lot[nbT.cur].kind==LKIND_COMM;
}
static int nbFlagOk(void){ return nbOk&&nbEditPass&&nbT.cur<NB_LOTS&&nbT.lot[nbT.cur].on&&nbT.cur!=nbT.home&&!nbLives(nbT.cur); }   // flags can only be placed while the town view's BUILD has a free lot open (never in your home, never in normal play)
static int nbFlagsOn(void){ return nbOk&&nbT.cur<NB_LOTS&&nbT.lot[nbT.cur].on&&nbT.lot[nbT.cur].kind==LKIND_COMM; }   // flags only do anything on a community lot
static void lnrBuild(int x0,int y0,int x1,int y1);   // lunrado.h
static int lnLot(const NbLot*L);   // lunrado.h: the moonbase is a hidden lot (not on the map, not under the cursor)
static int nbAt(int cx,int cy){ for(int i=0;i<NB_LOTS;i++){ const NbLot*L=&nbT.lot[i]; if(L->on&&!lnLot(L)&&cx>=L->x&&cy>=L->y&&cx<L->x+L->w&&cy<L->y+L->h) return i; } return -1; }
static int nbItemValue(char c){   // what a tile of c is worth in simoleons: the catalog price (main.c palPrice); anything that is not in the catalog counts a little
    if(c=='.'||c=='P') return 0;
    int i=palIdx(c); return i<0?50:(int)palPrice[i];
}
static void nbValueLive(int j){   // land (20 simoleons a tile) + everything built on every floor of the live map
    NbLot*L=&nbT.lot[j]; u32 v=(u32)L->w*L->h*8*NB_UNIT; int fl=1;
    flEnsure();
    for(int f=0;f<FLR_N;f++){ int any=0; for(int i=0;i<MSZ;i++){ char c=(char)flPlaneAt(f,0,i), w=(char)flPlaneAt(f,2,i); int id=catIdOf(c,(u8)w); v+=id?catTab[id-1].price:(u32)nbItemValue(c); /* (a catalog look: its own price) */ if(f&&c!='.'&&c!='w') any=1; } if(any) fl=f+1; }
    v=(v+NB_UNIT/2)/NB_UNIT; L->value=(u16)(v>65535?65535:v); L->floors=(u8)fl;
}
static const char* nbErr;
static void prisonBuild(int x0,int y0,int x1,int y1);   // prison.h
static void armsBuild(int x0,int y0,int x1,int y1); static int armsLotGet(void);   // prison.h: the compound of a PRISON lot
static void dispBuild(int x0,int y0,int x1,int y1);   // weed.h
static void venueBuild(int x0,int y0,int x1,int y1,int ct); static void parkBuild(int x0,int y0,int x1,int y1); static void plazaBuild(int x0,int y0,int x1,int y1); static void loungeBuild(int x0,int y0,int x1,int y1); static void venueDrawIcon(int ct,int sx,int sy,int k,int hw2);   // venues.h
static void nbTemplate(int i){   // a lot's starting layout: the land, the street in front, and what its kind brings
    NbLot*L=&nbT.lot[i]; flEnsure(); flHome();
    if(L->kind==LKIND_COMM&&L->type==CT_OLDTOWN) mapGen();
    else {
        int x0,y0,x1,y1; nbRect(L,&x0,&y0,&x1,&y1); wDirty=1;
        for(int y=0;y<MH;y++){ for(int x=0;x<MW;x++){ int e=(x==0||y==0||x==MW-1||y==MH-1), in=x>=x0&&x<=x1&&y>=y0&&y<=y1, ring=!in&&x>=x0-1&&x<=x1+1&&y>=y0-1&&y<=y1+1;
            lifeMap[y][x]=e?'w':'.'; wallMap[y][x]=(u8)(e?13:0); floorMap[y][x]=(u8)(ring?7:11);   // grass all round, a pavement ring at the lot line
            if(!in&&!ring&&!e&&y>y1+1&&y<=y1+3) floorMap[y][x]=12;                                   // the street in front
            if(!in&&!ring&&!e&&((x*7+y*13)%23)==0&&!(y>y1&&y<=y1+3)) lifeMap[y][x]='Z'; }               // planters on the verges
          lifeMap[y][MW]=0; }
        int cx=(x0+x1)/2;
        if(L->kind==LKIND_COMM){
            if(L->type==CT_PARK){ parkBuild(x0,y0,x1,y1); gPut(x0+1,y0+1,'a'); }   // (a community flag: visitors come and go there) (venues.h)
            else if(L->type==CT_SKATE||L->type==CT_BOTH){ gBox(x0,y0,x1,y1,12); gLine(x0+2,y0+2,x1-2,y0+2,'=',0); gPut(x0+2,y1-3,'1'); gPut(x1-2,y1-3,'3');
                for(int x=x0+3;x<=x1-3;x++) gPut(x,y0+1,'5');
                gPut(cx,(y0+y1)/2,'X'); gPut(cx+1,(y0+y1)/2,'X'); gPut(cx,(y0+y1)/2+1,'9'); gPut(x0+1,(y0+y1)/2,'L'); gPut(x1-1,(y0+y1)/2,'M'); gPut(x0+1,y0+1,'k');   // (a skate flag: a skater starts there)
                if(L->type==CT_BOTH){ gPut(x1-1,y0+1,'a'); for(int x=x0+3;x<=x1-3;x+=5){ gFree(x,y1-1,(x/5)&1?'Z':'N'); } gFree(cx-3,y1-3,'K'); gFree(x1-3,y1-4,'Y'); } }   // + a community flag, benches, planters and a picnic table
            else if(L->type==CT_PLAZA) plazaBuild(x0,y0,x1,y1);   // venues.h
            else if(L->type==CT_LOUNGE) loungeBuild(x0,y0,x1,y1);
            else if(L->type==CT_PRISON) prisonBuild(x0,y0,x1,y1);
            else if(L->type==CT_ARMS) armsBuild(x0,y0,x1,y1);   // armsshop.h
            else if(L->type==CT_DISP) dispBuild(x0,y0,x1,y1);   // weed.h
            else if(L->type>=CT_TACO){ if(lnLot(L)) lnrBuild(x0,y0,x1,y1); else venueBuild(x0,y0,x1,y1,L->type); }   // venues.h; lunrado.h: the moonbase mall (two floors)
        }
        if(L->kind==LKIND_COMM){   // sound pack: a RADIO / SOUND SYSTEM on the community lots (only onto empty floor; R next to one tunes a station)
            int my=(y0+y1)/2;
            if(L->type==CT_LOUNGE){ gFree(cx-1,y0+2,'A'); gFree(cx+1,y0+2,'R'); }
            else if(L->type==CT_PLAZA||L->type==CT_PARK) gFree(cx,my+1,'R');
            else if(L->type==CT_SKATE||L->type==CT_BOTH) gFree(x0+1,y1-2,'R');
        }
        gPut(cx,y1-1,'P'); if(lifeMap[y1-1][cx+1]=='.') gPut(cx+1,y1-1,'B');   // you arrive at the front, your board beside you
    }
    if(!(L->kind==LKIND_COMM&&lnLot(L))) flBlankUpper();   // (the moonbase mall keeps its second floor)
    mapSave(); mapScan(); hhSlotsFree(); liveInvalidate(); camSnap=1;
    L->floors=(L->kind==LKIND_COMM&&lnLot(L))?2:1; nbValueLive(i);
}
static void nbFlagSync(int j){   // the flags on the live lot j (main.c, FLAGS) say what kind of place it is. No flags: nothing changes
    NbLot*L=&nbT.lot[j]; int f=0, conv=0;
    for(int y=0;y<MH;y++) for(int x=0;x<MW;x++){ char c=lifeMap[y][x]; if(c=='a') f|=1; else if(c=='k') f|=2; }
    if(!f) return;
    if(L->kind==LKIND_RES){   // a free lot becomes a community lot; a home or a lot where a household lives stays one (the flags are only decoration there)
        if(j==nbT.home||nbLives(j)){ toast("FLAGS NEED A FREE LOT"); return; }
        L->kind=LKIND_COMM; L->type=CT_PARK; conv=1; }
    int t=f==3?CT_BOTH:f==2?CT_SKATE:(L->type==CT_SKATE||L->type==CT_BOTH)?CT_PARK:L->type;   // (community flags alone: a skate park turns into a park, any other kind stays)
    if(t==L->type&&!conv) return;
    L->type=(u8)t; char q[24]; slCat(slCat(q,"NOW  "),ctNm[t]); toast(q);
}
// A failed relocation may leave a run occupied. Retry only the exact heads
// written by this session, with the previous valid record still available.
typedef struct { int slot; SlInfo info; } NbSaveHead;
static struct { NbSaveHead old, staged; int town, lot, published; } nbHouseMove={.staged={.slot=-1}};
static struct { NbSaveHead old, staged; } nbTownMove={.staged={.slot=-1}};
static int nbHeadMatches(const NbSaveHead*head){   // needs a fresh slScan
    int s=head->slot;
    if(s<0||s>=SLOT_N||slOwner[s]!=s) return 0;
    const SlInfo*a=&head->info, *b=&slI[s];
    if(a->kind!=b->kind||a->span!=b->span||a->has!=b->has||a->mw!=b->mw||a->mh!=b->mh||
       a->len!=b->len||a->sum!=b->sum||a->seq!=b->seq||a->pid!=b->pid) return 0;
    for(int i=0;i<=SLOT_NAME;i++){ if(a->name[i]!=b->name[i]) return 0; if(!a->name[i]) break; }
    return 1;
}
static int nbHouseMoveHere(void){
    int j=nbHouseMove.lot;
    if(nbHouseMove.staged.slot<0||nbHouseMove.town!=nbTS||j!=nbT.cur||!nbT.lot[j].on) return 0;
    int ref=nbT.lot[j].slot;
    return ref==nbHouseMove.old.slot||ref==nbHouseMove.staged.slot;
}
static void nbUseTownSlot(int s){
    if(nbHouseMoveHere()) nbHouseMove.town=s;
    nbTS=s;
}
static int nbSave(void);
static int nbPublishHouse(NbLot*L,int fresh){
    int s=nbHouseMove.staged.slot, ref=L->slot;
    L->slot=(s8)s;
    int e=nbSave();
    if(e){
        L->slot=(s8)ref;
        if(e==SLE_NOROOM&&fresh){   // this new HOUSE was never referenced by a town write
            slDelete(s); slScan();
            if(!nbHeadMatches(&nbHouseMove.staged)) nbHouseMove.staged.slot=-1;
        }
        return e;
    }
    nbHouseMove.published=1;
    slScan();
    if(nbHeadMatches(&nbHouseMove.old)){
        svErr=0; slDelete(nbHouseMove.old.slot);
        if(svErr){ slScan(); if(nbHeadMatches(&nbHouseMove.old)) return SLE_NOSRAM; }
    }
    nbHouseMove.staged.slot=-1;
    return 0;
}
static int nbStore(void){   // store the live map in the active lot's house slot, or find a free run
    int j=nbT.cur;
    if(j>=NB_LOTS||!nbT.lot[j].on) return 0;
    if(arOn) arRestore();   // (a BOREZIES arena is never a lot: whatever got us here, the real lot is put back first)
    NbLot*L=&nbT.lot[j]; nbValueLive(j); slScan();
    int old=L->slot;
    if(nbHouseMove.staged.slot>=0&&!nbHeadMatches(&nbHouseMove.staged)){
        if(nbHouseMove.published){   // a durable lot still refers to this index; never save over the new occupant
            if(old==nbHouseMove.staged.slot||nbHouseMoveHere()) return SLE_NOSRAM;
        }else nbHouseMove.staged.slot=-1;
    }
    if(nbHouseMoveHere()){
        if(old==nbHouseMove.old.slot&&slOwner[old]>=0&&!nbHeadMatches(&nbHouseMove.old)) return SLE_NOSRAM;
        int s=nbHouseMove.staged.slot;
        int e=houseSave(s,L->name);   // refresh the same run with edits made since the last attempt
        slScan();
        if(slOwner[s]==s&&slI[s].kind==SLK_HOUSE) nbHouseMove.staged.info=slI[s];
        else { if(!nbHouseMove.published) nbHouseMove.staged.slot=-1; return e?e:SLE_NOSRAM; }
        return e?e:nbPublishHouse(L,0);
    }
    if(nbHouseMove.staged.slot>=0&&(old==nbHouseMove.old.slot||old==nbHouseMove.staged.slot)) return SLE_NOSRAM;
    if(old>=0&&old<SLOT_N&&slOwner[old]==old&&slI[old].kind==SLK_HOUSE){
        int e=houseSave(old,L->name);
        if(e!=SLE_NOROOM) return e;   // (no room for the larger HOUSE: the old record is still intact)
        if(nbHouseMove.staged.slot>=0) return SLE_NOSRAM;   // resolve the previous relocation before starting another one
    } else { old=-1; L->slot=-1; }
    for(int s=0;s<SLOT_N;s++) if(slOwner[s]<0){
        int e=houseSave(s,L->name);
        if(e==SLE_NOROOM) continue;
        if(old>=0&&(!e||e==SLE_NOSRAM)){
            slScan();   // capture even a damaged head created by this attempt, so it cannot block a retry
            if(slOwner[s]==s&&slI[s].kind==SLK_HOUSE){
                nbHouseMove.old=(NbSaveHead){old,slI[old]};
                nbHouseMove.staged=(NbSaveHead){s,slI[s]};
                nbHouseMove.town=nbTS; nbHouseMove.lot=j; nbHouseMove.published=0;
                return e?e:nbPublishHouse(L,1);
            }
            return SLE_NOSRAM;
        }
        if(!e) L->slot=(s8)s;
        return e;
    }
    return SLE_NOROOM;
}
static int nbFree(int x,int y,int w,int h,int skip);
// THE PLACES' SIZES: a hall (venues.h) wants room, so a new place gets its size from this table where there is land.
// On entry a place without a saved layout can also grow into free land before its room is generated.
static const u8 nbVDim[CT_N][2]={ [CT_TACO]={8,5}, [CT_GYM]={7,5}, [CT_ARCADE]={8,6}, [CT_CLUB]={8,6}, [CT_GROCER]={7,5}, [CT_BANK]={6,5}, [CT_HOSPITAL]={7,5}, [CT_CAFE]={7,5}, [CT_BAR]={8,6},
    [CT_SALON]={6,5}, [CT_PETSHOP]={6,5}, [CT_LIBRARY]={7,6}, [CT_CASINO]={8,6}, [CT_CINEMA]={8,6}, [CT_POOL]={8,6}, [CT_LOUNGE]={7,5}, [CT_PLAZA]={6,5}, [CT_PARK]={7,5}, [CT_DOJO]={6,5}, [CT_SKSHOP]={6,5}, [CT_SPACE]={7,5} };
static int nbRoomFor(int x,int y,int w,int h);
static void nbVenueFit(int t,int x,int y,int*w,int*h){   // a new place: the biggest of its size and the ones just under it that fits here and is no smaller than what the town gave it
    if(t<0||t>=CT_N||!nbVDim[t][0]) return; int tw=nbVDim[t][0], th=nbVDim[t][1];
    for(int sum=0;sum<=4;sum++) for(int a=0;a<=sum;a++){ int ww=tw-a, hh=th-(sum-a); if(ww>=*w&&hh>=*h&&nbRoomFor(x,y,ww,hh)){ *w=ww; *h=hh; return; } }
}
static void nbVenueUp(int i){   // give a place about to receive a starting layout more room where there is land
    NbLot*L=&nbT.lot[i]; if(!L->on||L->kind!=LKIND_COMM||L->type>=CT_N||!nbVDim[L->type][0]||lnLot(L)) return;
    int tw=nbVDim[L->type][0], th=nbVDim[L->type][1]; if(L->w>=tw&&L->h>=th) return;
    for(int k=0;k<3;k++){ int w=tw-k>L->w?tw-k:L->w, h=th-k>L->h?th-k:L->h; if(w==L->w&&h==L->h) continue;
        for(int oy=0;oy<=h-L->h;oy++) for(int ox=0;ox<=w-L->w;ox++){ int x=L->x-ox, y=L->y-oy; if(x<0||y<0||!nbFree(x,y,w,h,i)) continue;
            int ok=1; for(int j=y-1;j<=y+h&&ok;j++) for(int q=x-1;q<=x+w;q++){ int o=(q>=0&&j>=0&&q<NB_W&&j<NB_H)?nbAt(q,j):-1; if(o>=0&&o!=i){ ok=0; break; } }
            if(!ok) continue;
            L->x=(u8)x; L->y=(u8)y; L->w=(u8)w; L->h=(u8)h; return; } }
}
static int nbGo(int i){   // make lot i the live map. 1 = done (nbErr says why not)
    if(nbT.cur==i) return 1;
    box(60,64,120,24); text(76,72,"MOVING...",WHITE,1); present();
    ldShow("SAVING THE LOT YOU LEAVE",0,3);
    NbLot*L=&nbT.lot[i]; int slot=L->slot;
    if(slot>=0&&slot<SLOT_N){   // check before departure storage can reuse a vacant slot
        slScan();
        if(slOwner[slot]!=slot||slI[slot].kind!=SLK_HOUSE) slot=-1;
    } else slot=-1;
    L->slot=(s8)slot;   // departure may save the town before opening this lot
    int e=nbStore(); if(e){ nbErr=e==SLE_NOROOM?"NO FREE SLOTS FOR THIS LOT":slErrMsg(e); ldEnd(); return 0; }
    ldShow("OPENING THE NEW LOT",1,3);
    if(slot<0||houseLoad(slot)!=SLE_OK){ L->slot=-1; nbVenueUp(i); nbTemplate(i); }
    ldShow("SAVING THE TOWN",2,3);
    nbT.cur=(u8)i; nbBounds(); nbSave(); twKeep=0; ldEnd(); return 1;   // (another lot: other passers-by)   // (ldEnd: the loading screen is over, the music may come back)
}

// ---------- the town on the save chip ----------
static int nbTownList(int*l,int max){
    slScan();
    int staged=nbTownMove.staged.slot;
    int hide=nbHeadMatches(&nbTownMove.staged)&&nbHeadMatches(&nbTownMove.old)&&slGood[nbTownMove.old.slot];
    int n=0;
    for(int i=0;i<SLOT_N&&n<max;i++)
        if(!(hide&&i==staged)&&slOwner[i]==i&&slI[i].kind==SLK_TOWN&&slGood[i]&&slI[i].len>=(int)sizeof(TownHd)) l[n++]=i;
    return n;
}
#define NB_PHDR 28   // a 'TWN2' town: the TownHd (23 bytes), then w, h, lots, version, reserved
static int nbPackLen(const Town*t){ return NB_PHDR+t->w*t->h+NB_LOTS*(int)sizeof(NbLot)+NB_LOTS*5; }
_Static_assert(NB_PHDR+NB_WMAX*NB_HMAX+NB_LOTS*sizeof(NbLot)+NB_LOTS*5<=3*SLOT_SZ-SLOT_HDR,"the biggest town must fit three slots");
// ONE SCRATCH for the town's three short-lived uses (they never overlap: none of them calls another): a town packed for the save chip (nbSave), the lot of every cell
// while the town is drawn (nbDrawTown), and a second town read only to be shown (the PLAY screen's plDraw, which used to keep a whole Town on the stack).
typedef union { Town t; u8 pack[NB_PHDR+NB_WMAX*NB_HMAX+NB_LOTS*sizeof(NbLot)+NB_LOTS*5]; signed char lm[NB_HMAX][NB_WMAX]; } NbScratch;
static NbScratch nbScr EWRAM_BSS;
#define nbBuf (nbScr.pack)
static int nbPack(const Town*t,u8*b){   // -> the length
    const u8*h=(const u8*)t; for(unsigned i=0;i<sizeof(TownHd);i++) b[i]=h[i];
    b[0]='T'; b[1]='W'; b[2]='N'; b[3]='2'; b[23]=t->w; b[24]=t->h; b[25]=NB_LOTS; b[26]=2; b[27]=t->spare;
    int k=NB_PHDR; for(int y=0;y<t->h;y++) for(int x=0;x<t->w;x++) b[k++]=t->cell[y][x];
    const u8*L=(const u8*)t->lot; for(unsigned i=0;i<NB_LOTS*sizeof(NbLot);i++) b[k++]=L[i];
    for(int i=0;i<NB_LOTS;i++) for(int q=0;q<5;q++) b[k++]=t->roof[i][q];
    return k;
}
static int nbRead(int s,Town*t){   // a town from its slot (1 = ok): 'TWN2', or an old 'TWN1' turned into one
    volatile u8*b=SLB(s)+SLOT_HDR; unsigned n=(unsigned)slI[s].len; u8*d=(u8*)t;
    for(unsigned i=0;i<sizeof(Town);i++) d[i]=0;
    if(n<sizeof(TownHd)||b[0]!='T'||b[1]!='W'||b[2]!='N'||(b[3]!='1'&&b[3]!='2')) return 0;
    for(unsigned i=0;i<sizeof(TownHd);i++) d[i]=b[i];
    if(b[3]=='1'){   // 24 x 24, 16 lots, the roofs if it was saved with them
        if(n>sizeof(TownV1)) return 0;
        static TownV1 o EWRAM_BSS; u8*q=(u8*)&o; for(unsigned i=0;i<sizeof(TownV1);i++) q[i]=i<n?b[i]:0;
        t->w=t->h=24; for(int y=0;y<24;y++) for(int x=0;x<24;x++) t->cell[y][x]=o.cell[y][x];
        for(int i=0;i<NB_LOTS1;i++){ t->lot[i]=o.lot[i]; for(int c=0;c<5;c++) t->roof[i][c]=o.roof[i][c]; }
        for(int i=NB_LOTS1;i<NB_LOTS;i++) t->lot[i].slot=-1;
    } else {
        int w=b[23], h=b[24], nl=b[25]; if(w<8||h<8||w>NB_WMAX||h>NB_HMAX||nl>NB_LOTS||(unsigned)(NB_PHDR+w*h+nl*(int)sizeof(NbLot)+nl*5)>n) return 0;
        t->w=(u8)w; t->h=(u8)h; t->spare=b[27]; int k=NB_PHDR;
        for(int y=0;y<h;y++) for(int x=0;x<w;x++) t->cell[y][x]=b[k++];
        u8*L=(u8*)t->lot; for(unsigned i=0;i<(unsigned)nl*sizeof(NbLot);i++) L[i]=b[k++];
        for(int i=0;i<nl;i++) for(int q=0;q<5;q++) t->roof[i][q]=b[k++];
        for(int i=nl;i<NB_LOTS;i++) t->lot[i].slot=-1;
    }
    t->tag[3]='2'; t->ver=2; t->name[NB_NAME]=0;
    for(int i=0;i<NB_LOTS;i++){ NbLot*L=&t->lot[i]; L->name[NB_NAME]=0; if(L->on&&(L->x+L->w>t->w||L->y+L->h>t->h)) L->on=0; }
    return 1;
}
static int nbReadHd(int s,TownHd*t){   // only the start of a town (its name, and whether the live room is there): no copy of the whole town for that (1 = ok)
    volatile u8*b=SLB(s)+SLOT_HDR; u8*d=(u8*)t; for(unsigned i=0;i<sizeof(TownHd);i++) d[i]=b[i];
    if(t->tag[0]!='T'||t->tag[1]!='W'||t->tag[2]!='N'||(t->tag[3]!='1'&&t->tag[3]!='2')) return 0;
    t->name[NB_NAME]=0; return 1;
}
static int nbLoad(void){   // the town the live room belongs to (or the first one)
    int l[SLOT_MAX], n=nbTownList(l,SLOT_MAX), pick=-1; TownHd h;
    for(int i=0;i<n&&pick<0;i++){ if(nbReadHd(l[i],&h)&&(h.NB_ACT&1)) pick=l[i]; }
    if(pick<0&&n) pick=l[0];
    if(pick<0||!nbRead(pick,&nbT)) return 0;
    nbT.NB_ACT|=1; nbTS=pick; return 1;
}
static int nbRollbackTown(void){   // do not allocate a third town while a known staged head remains
    if(!nbHeadMatches(&nbTownMove.staged)){ nbTownMove.staged.slot=-1; return 0; }
    int old=nbTownMove.old.slot, s=nbTownMove.staged.slot;
    int sameOld=nbHeadMatches(&nbTownMove.old);
    if(slGood[s]&&!(sameOld&&slGood[old])){
        // The staged record is the surviving good copy. Never follow it from a reused old slot.
        if(nbTS==old){
            if(old>=0&&!sameOld&&slOwner[old]>=0) return SLE_NOSRAM;
            nbUseTownSlot(s);
        }
    }else{
        slDelete(s); slScan();
        if(nbHeadMatches(&nbTownMove.staged)) return SLE_NOSRAM;
        if(nbTS==s&&sameOld) nbUseTownSlot(old);
    }
    nbTownMove.staged.slot=-1;
    return 0;
}
static int nbFailedTownMove(int old,const SlInfo*before,int s){
    slScan();
    if(slOwner[s]!=s||slI[s].kind!=SLK_TOWN) return SLE_NOSRAM;
    if(old<0&&slGood[s]){ nbUseTownSlot(s); return 0; }   // a valid new town with no previous record
    nbTownMove.old.slot=old;
    if(old>=0) nbTownMove.old.info=*before;
    nbTownMove.staged=(NbSaveHead){s,slI[s]};
    int e=nbRollbackTown();
    return e?e:nbTS==s?0:SLE_NOSRAM;
}
static int nbSave(void){   // into its slot run (one slot, two for a big town); a town that grew past its run moves to a free one
    int len=nbPack(&nbT,nbBuf), span=(SLOT_HDR+len+SLOT_SZ-1)/SLOT_SZ;
    slScan();
    if(nbTownMove.staged.slot>=0){ int e=nbRollbackTown(); if(e) return e; }
    int s=nbTS; SlInfo old; int had=s>=0&&s<SLOT_N&&slOwner[s]==s&&slInfo(s,&old)&&old.kind==SLK_TOWN;
    int fits=had&&slFits(s,span); if(fits) for(int k=0;k<span;k++) if(slOwner[s+k]>=0&&slOwner[s+k]!=s) fits=0;
    int at=fits?s:-1;
    if(at<0) for(int i=0;i+span<=SLOT_N&&at<0;i++){ if(!slFits(i,span)) continue; int ok=1; for(int k=0;k<span;k++) if(slOwner[i+k]>=0) ok=0; if(ok) at=i; }
    if(at<0) return SLE_NOROOM;
    int oldspan=had?old.span:1;
    slOpen(at,span); for(int i=0;i<len;i++) svWr(SLO(at)+SLOT_HDR+(u32)i,nbBuf[i]);
    slHeader(at,SLK_TOWN,span,0,len,slSumOf(nbBuf,len),had?old.seq+1:1,nbT.name);
    int e=slVerify(at);
    if(e) return at==s?e:nbFailedTownMove(had?s:-1,&old,at);
    if(at==s) for(int k=span;k<oldspan&&s+k<SLOT_N;k++){ svWr(SLO(s+k),0); svWr(SLO(s+k)+1,0); }   // (a town that got smaller gives its spare slot back)
    else if(had) slDelete(s);   // (moved: the old run is free again)
    if(svErr) return at==s?SLE_NOSRAM:nbFailedTownMove(had?s:-1,&old,at);
    nbUseTownSlot(at); return 0;
}

// ---------- a new town ----------
static void nbLotAdd(int i,const char*nm,int x,int y,int w,int h,int kind,int type){
    NbLot*L=&nbT.lot[i]; L->on=1; L->x=(u8)x; L->y=(u8)y; L->w=(u8)w; L->h=(u8)h; L->kind=(u8)kind; L->type=(u8)type; L->slot=-1; L->floors=1; for(int q=0;q<5;q++) nbT.roof[i][q]=0;
    int k=0; for(;nm[k]&&k<NB_NAME;k++) L->name[k]=nm[k]; L->name[k]=0; L->value=(u16)(w*h*8);
}
enum { NS_SUBURB, NS_DESERT, NS_LAKE, NS_EMPTY, NS_BLANK, NS_N };
static const char* const nsNm[NS_N]={"GREEN SUBURB","DESERT TOWN","LAKESIDE","EMPTY LAND","BLANK 16 X 16"};
static const char* const nsTown[NS_N]={"BOREVILLE","MESA FLATS","PINE COVE","NEW TOWN","BLANK TOWN"};
static void nbDistricts(int style,int ox,int oy); static void nbEnsureHomes(int want);
static u8 nbStarterOn;   // 1 while a STARTER town is made (nbGenStart): it must always have homes to pick from
static void nbGenS(int style,const char*name,int size){   // a new town in nbT (not saved), size x size cells. Its live lot is none yet (cur 255): going there builds the home lot
    u8*z=(u8*)&nbT; for(unsigned i=0;i<sizeof(Town);i++) z[i]=0;
    nbT.tag[0]='T'; nbT.tag[1]='W'; nbT.tag[2]='N'; nbT.tag[3]='2'; if(size<16) size=16; if(size>NB_WMAX) size=NB_WMAX; nbT.w=nbT.h=(u8)size; nbT.ver=2;
    { int k=0; for(;name[k]&&k<NB_NAME;k++) nbT.name[k]=name[k]; }
    nbT.season=(u8)(style==NS_LAKE?2:1); nbT.home=0; nbT.cur=255;
    for(int i=0;i<NB_LOTS;i++) nbT.lot[i].slot=-1;
    int rx=11, ry=11, base=style==NS_DESERT?NT_SAND:NT_GRASS;
    if(style==NS_DESERT){ rx=8; ry=15; } else if(style==NS_LAKE){ rx=5; ry=13; } else if(style==NS_EMPTY){ rx=-1; ry=12; } else if(style==NS_BLANK){ rx=-1; ry=-1; nbT.pad[0]|=2; }   // BLANK: no road at all, and the town is marked blank (it grows as empty land)
    for(int y=0;y<NB_H;y++)for(int x=0;x<NB_W;x++) nbT.cell[y][x]=(u8)((x==rx||y==ry)?NT_ROAD:base);
    if(style==NS_SUBURB){
        nbLotAdd(0,"YOUR PLACE",1,1,5,5,LKIND_RES,0); nbLotAdd(10,"ELM 1",7,0,3,4,LKIND_RES,0); nbLotAdd(11,"ELM 3",0,7,4,3,LKIND_RES,0); nbLotAdd(12,"ELM 5",5,7,5,3,LKIND_RES,0); nbLotAdd(1,"MAPLE 2",12,0,4,4,LKIND_RES,0); nbLotAdd(2,"MAPLE 4",17,0,6,6,LKIND_RES,0);
        nbLotAdd(3,"OAK 1",12,5,5,5,LKIND_RES,0); nbLotAdd(4,"OAK 3",18,7,5,4,LKIND_RES,0); nbLotAdd(5,"TOWN PARK",0,12,6,6,LKIND_COMM,CT_PARK);
        nbLotAdd(6,"CHILL SPOT",7,12,4,4,LKIND_COMM,CT_LOUNGE); nbLotAdd(7,"MAIN SQUARE",7,17,4,4,LKIND_COMM,CT_PLAZA);
        nbLotAdd(8,"SKATE PARK",0,19,7,5,LKIND_COMM,CT_SKATE); nbLotAdd(9,"OLD TOWN",13,13,10,10,LKIND_COMM,CT_OLDTOWN);
        for(int y=21;y<NB_H;y++)for(int x=8;x<11;x++) if(x+y>=30) nbT.cell[y][x]=NT_WATER;   // a pond
    } else if(style==NS_DESERT){
        nbLotAdd(0,"YOUR PLACE",1,1,6,6,LKIND_RES,0); nbLotAdd(1,"MESA 1",10,1,5,5,LKIND_RES,0); nbLotAdd(2,"MESA 3",16,1,4,4,LKIND_RES,0);
        nbLotAdd(3,"MESA 5",20,1,4,6,LKIND_RES,0); nbLotAdd(4,"CACTUS 2",10,8,6,5,LKIND_RES,0); nbLotAdd(5,"DRY CREEK",0,8,7,6,LKIND_COMM,CT_SKATE);
        nbLotAdd(6,"OASIS",17,9,5,5,LKIND_COMM,CT_LOUNGE); nbLotAdd(7,"OLD MINE",10,16,10,8,LKIND_COMM,CT_OLDTOWN); nbLotAdd(8,"TOWN PLAZA",1,17,6,6,LKIND_COMM,CT_PLAZA);
        for(int y=17;y<21;y++)for(int x=21;x<24;x++) nbT.cell[y][x]=NT_WATER;   // the oasis spring
        for(int y=0;y<NB_H;y++)for(int x=0;x<NB_W;x++) if(nbT.cell[y][x]==NT_SAND&&((x*7+y*3)%11)==0) nbT.cell[y][x]=NT_DIRT;
    } else if(style==NS_LAKE){
        nbLotAdd(0,"YOUR PLACE",0,0,5,5,LKIND_RES,0); nbLotAdd(1,"SHORE 1",6,0,6,4,LKIND_RES,0); nbLotAdd(2,"SHORE 3",6,6,5,5,LKIND_RES,0);
        nbLotAdd(3,"BIRCH 2",0,6,4,6,LKIND_RES,0); nbLotAdd(4,"HARBOR PARK",0,15,5,6,LKIND_COMM,CT_PARK); nbLotAdd(5,"BOARDWALK",14,15,6,4,LKIND_COMM,CT_PLAZA);
        nbLotAdd(6,"CABIN",20,15,4,4,LKIND_COMM,CT_LOUNGE); nbLotAdd(7,"OLD DOCKS",6,17,8,5,LKIND_COMM,CT_OLDTOWN); nbLotAdd(8,"RIDGE SKATE",14,20,6,4,LKIND_COMM,CT_SKATE);
        for(int y=0;y<NB_H;y++)for(int x=0;x<NB_W;x++) if(nbAt(x,y)<0&&nbT.cell[y][x]!=NT_ROAD&&(x-17)*(x-17)+(y-6)*(y-6)*3/2<34) nbT.cell[y][x]=NT_WATER;   // the lake
    } else if(style==NS_BLANK) nbLotAdd(0,"YOUR PLACE",5,5,6,6,LKIND_RES,0);   // (the one lot to start on, in the middle of the 16 x 16)
    else nbLotAdd(0,"YOUR PLACE",2,3,6,6,LKIND_RES,0);
    if(nbT.w>24||nbT.h>24) nbDistricts(style,24,24);   // a bigger town: more streets, more homes, more places to go
    if(nbStarterOn) nbEnsureHomes(12);   // (a starter town: homes for the new players)
    u32 r=0x2F6E2B1u+(u32)style*7919u; int dens=style==NS_BLANK?0:style==NS_EMPTY?25:style==NS_DESERT?45:70;
    for(int y=0;y<NB_H;y++)for(int x=0;x<NB_W;x++){
        r=r*1103515245u+12345u; int v=(int)(r>>16)&255;
        if(nbAt(x,y)>=0) continue;
        u8 t=nbT.cell[y][x];
        if(t==NT_ROAD){ if(((x==rx&&(y%4)==2)||(y==ry&&(x%4)==2))&&!(x==rx&&y==ry)) nbT.cell[y][x]=(u8)(NT_PLAZA|(DC_LAMP<<3)); continue; }   // street lamps
        if(t==NT_WATER){ continue; }
        if(v<dens){ int d;
            if(style==NS_DESERT) d=v<12?DC_TREE:v<30?DC_ROCK:DC_BUSH;
            else if(style==NS_LAKE) d=v<38?DC_PINE:v<52?DC_TREE:v<62?DC_ROCK:DC_BUSH;
            else d=v<30?DC_TREE:v<45?DC_PINE:v<58?DC_BUSH:DC_FLOWER;
            nbT.cell[y][x]|=(u8)(d<<3); }
    }
    if(style==NS_SUBURB){ nbT.cell[22][7]=(u8)(NT_SAND); nbT.cell[23][7]=(u8)(NT_SAND|(DC_ROCK<<3)); nbT.cell[20][9]=(u8)(NT_GRASS|(DC_BENCH<<3)); nbT.cell[10][4]=(u8)(NT_PLAZA|(DC_FOUNTAIN<<3)); }
}
static void nbGen(int style,const char*name){ nbGenS(style,name,24); }
static void nbGenStart(int style,const char*name){ nbStarterOn=1; nbGenS(style,name,32); nbStarterOn=0; }   // the town a new game starts with: 32 x 32 (MEDIUM), with room for plenty of homes
// DISTRICTS: the land past the first 24 x 24 of a bigger town gets a grid of streets (every 12 cells) and is filled with lots: mostly homes
// on tree-named streets, every fourth or so a public place, the kinds in turn (so a big town has several parks, skate parks, lounges, dispensaries ...).
static const char* const nbStreet[12]={"ELM","BIRCH","CEDAR","WILLOW","ASPEN","HOLLY","IVY","LARCH","ALDER","POPLAR","SPRUCE","HAZEL"};
static int nbFree(int x,int y,int w,int h,int skip);
static int nbRoomFor(int x,int y,int w,int h){   // free, and a cell of space from every other lot
    if(!nbFree(x,y,w,h,-1)) return 0;
    for(int j=y-1;j<=y+h;j++) for(int i=x-1;i<=x+w;i++) if(i>=0&&j>=0&&i<nbT.w&&j<nbT.h&&nbAt(i,j)>=0) return 0;
    return 1;
}
static void nbDistricts(int style,int ox,int oy){   // the land past ox / oy (the first 24 x 24 of a new town, or what a town had before it grew)
    int tw_=nbT.w, th_=nbT.h, n=0; u32 r=0x51ED27u+(u32)style*131u+(u32)tw_*977u+(u32)ox*31u;
    for(int i=0;i<NB_LOTS;i++) if(nbT.lot[i].on) n++;
    for(int x=ox+5;x<tw_;x+=12) for(int y=0;y<th_;y++) if((x>=ox||y>=oy)&&nbAt(x,y)<0&&NB_GR(nbT.cell[y][x])!=NT_WATER) nbT.cell[y][x]=NT_ROAD;   // the new streets
    for(int y=oy+5;y<th_;y+=12) for(int x=0;x<tw_;x++) if((x>=ox||y>=oy)&&nbAt(x,y)<0&&NB_GR(nbT.cell[y][x])!=NT_WATER) nbT.cell[y][x]=NT_ROAD;
    static const u8 kinds[]={CT_TACO,CT_PARK,CT_SKSHOP,CT_GYM,CT_DISP,CT_ARCADE,CT_SKATE,CT_CAFE,CT_CLUB,CT_GROCER,CT_LOUNGE,CT_BAR,CT_PETSHOP,CT_CINEMA,CT_BANK,CT_POOL,CT_LIBRARY,CT_HOSPITAL,CT_CASINO,CT_SALON,CT_PLAZA,CT_ARMS,CT_DOJO,CT_SPACE};
    int kc=n, homes[12]={0}, fi=0;   // (the kinds go on from where the town's count is: a grown town gets the next ones)
    for(int y=0;y<th_&&n<NB_LOTS;y++) for(int x=0;x<tw_&&n<NB_LOTS;x++){
        if(x<ox&&y<oy) continue;
        r=r*1103515245u+12345u;
        static const u8 shp[12][2]={{4,4},{4,5},{5,4},{6,4},{5,5},{4,6},{6,5},{7,4},{5,6},{6,6},{7,5},{8,5}};   // the lot shapes, smallest first (a lot that does not fit takes the next one down)
        if(((r>>26)&7)==0) continue;   // now and then a gap of green: more room between the lots
        int w=0, h2=0; for(int q=(int)((r>>16)%12);q>=0;q--){ if(nbRoomFor(x,y,shp[q][0],shp[q][1])){ w=shp[q][0]; h2=shp[q][1]; break; } }
        if(!w) continue;
        while(nbT.lot[fi].on) fi++;   // n < NB_LOTS guarantees a free entry
        int comm=((r>>12)&3)==0;
        if(comm){ int t=kinds[kc++%(int)sizeof(kinds)]; nbVenueFit(t,x,y,&w,&h2); nbLotAdd(fi,ctNm[t],x,y,w,h2,LKIND_COMM,t); }   // (the places are big: nbVDim)
        else { int st=(int)((r>>24)%12); char nm[NB_NAME+1]; char*e=nm; for(const char*p=nbStreet[st];*p;) *e++=*p++; *e++=' '; homes[st]+=2; int no=homes[st]; if(no>=10) *e++=(char)('0'+no/10); *e++=(char)('0'+no%10); *e=0;
            nbLotAdd(fi,nm,x,y,w,h2,LKIND_RES,0); }
        n++; }
}
// STARTER HOMES: every third home lot of a town stands empty (households.h nbFamOf: the others have a family), and those are the houses a new player can move
// into (an empty lot with its own furnished house, or just the land). A starter town is made with at least 12 home lots, so there are always 3 or more to pick
// from (4 with the home lot, which a new player can take too). The extra lots are small (4 x 4 to 5 x 5): with the house they cost less than the starting cash.
static void nbEnsureHomes(int want){
    static const u8 sz[4][2]={{5,5},{4,4},{5,4},{4,5}};
    int r=0, n=0; for(int i=0;i<NB_LOTS;i++) if(nbT.lot[i].on){ n++; if(nbT.lot[i].kind==LKIND_RES) r++; }
    for(int p=0;p<4&&r<want;p++){ int w=sz[p][0], h=sz[p][1];
        for(int y=0;y+h<=nbT.h&&r<want&&n<NB_LOTS;y++) for(int x=0;x+w<=nbT.w&&r<want&&n<NB_LOTS;x++){
            if(!nbRoomFor(x,y,w,h)) continue;
            int i=0; while(i<NB_LOTS&&nbT.lot[i].on) i++; if(i>=NB_LOTS) return;
            char nm[NB_NAME+1]; char*e=nm; for(const char*q=nbStreet[(i*5)%12];*q;) *e++=*q++; *e++=' ';
            int no=2*r+1; if(no>=10) *e++=(char)('0'+no/10%10); *e++=(char)('0'+no%10); *e=0;
            nbLotAdd(i,nm,x,y,w,h,LKIND_RES,0);
            for(int j=y;j<y+h;j++) for(int k=x;k<x+w;k++) nbT.cell[j][k]&=7;   // (what stood there is cleared)
            r++; n++; } }
}
// GROW THE TOWN (the town menu; the cab when it needs land for a new place): 8 more cells each way, up to 64. The new land takes the ground of
// the old town's far corner, the streets that ran to the old edge go on, new districts fill it, and it gets its trees.
static int nbExpand(void){
    int ow=nbT.w, oh=nbT.h; if(ow>=NB_WMAX&&oh>=NB_HMAX) return 0;
    int nw=ow+8>NB_WMAX?NB_WMAX:ow+8, nh=oh+8>NB_HMAX?NB_HMAX:oh+8, g=NB_GR(nbT.cell[oh-1][ow-1]); if(g!=NT_SAND&&g!=NT_DIRT) g=NT_GRASS;
    for(int y=0;y<nh;y++) for(int x=0;x<nw;x++) if(x>=ow||y>=oh) nbT.cell[y][x]=(u8)g;
    for(int x=0;x<ow;x++) if(NB_RD(NB_GR(nbT.cell[oh-1][x]))) for(int y=oh;y<nh;y++) nbT.cell[y][x]=(u8)NB_GR(nbT.cell[oh-1][x]);
    for(int y=0;y<oh;y++) if(NB_RD(NB_GR(nbT.cell[y][ow-1]))) for(int x=ow;x<nw;x++) nbT.cell[y][x]=(u8)NB_GR(nbT.cell[y][ow-1]);
    nbT.w=(u8)nw; nbT.h=(u8)nh; if(!(nbT.pad[0]&2)) nbDistricts(g==NT_SAND?NS_DESERT:NS_SUBURB,ow,oh);   // (a BLANK town grows as empty land: no districts, no trees)
    u32 r=0x7E57u+(u32)nw*131u;
    for(int y=0;y<nh;y++) for(int x=0;x<nw;x++){ if(x<ow&&y<oh) continue; r=r*1103515245u+12345u; int v=(int)(r>>16)&255;
        if((nbT.pad[0]&2)||nbAt(x,y)>=0||NB_GR(nbT.cell[y][x])!=g) continue;
        if(v<50) nbT.cell[y][x]|=(u8)((g==NT_SAND?(v<10?DC_TREE:v<30?DC_ROCK:DC_BUSH):(v<20?DC_TREE:v<32?DC_PINE:v<42?DC_BUSH:DC_FLOWER))<<3); }
    nbSave(); return 1;
}
// SHRINK THE TOWN (the town menu): 8 cells less each way, down to 16 x 16: the way back from GROW THE TOWN. Every lot that is not wholly inside what stays is
// deleted: its house slot is freed and the household that lived there leaves the bank. Your HOME and the lot you are standing in are never cut (it says so, and
// nothing changes): move home, or go to another lot, first. (The moonbase is not on the map: it stays.)
static int bkFind(u16 key,int lot); static void bkDel(int i); static u16 nbKey(const Town*t);   // households.h
static int nbCutOff(const NbLot*L,int nw,int nh){ return L->on&&!lnLot(L)&&(L->x+L->w>nw||L->y+L->h>nh); }
static int nbShrink(void){   // 1 = shrunk, 0 = nothing happened (it said why)
    int ow=nbT.w, oh=nbT.h; if(ow<=16&&oh<=16){ toast("THE TOWN IS AS SMALL AS IT GETS"); return 0; }
    int nw=ow-8<16?16:ow-8, nh=oh-8<16?16:oh-8, cut=0;
    for(int i=0;i<NB_LOTS;i++){ if(!nbCutOff(&nbT.lot[i],nw,nh)) continue;
        if(i==nbT.home){ toast("YOUR HOME IS IN THE WAY"); return 0; }
        if(i==nbT.cur){ toast("GO TO ANOTHER LOT FIRST"); return 0; }
        cut++; }
    if(cut){   // the warning: which lots, what is built on them, who lives there; then a NO / YES that starts on NO
        static char b[14][52]; const char*ln[18]; int n=0, nb=0, built=0, fam=0, shown=0; char*e;
        for(int i=0;i<NB_LOTS;i++){ const NbLot*L=&nbT.lot[i]; if(!nbCutOff(L,nw,nh)) continue; if(L->slot>=0) built++; if(bkFind(nbKey(&nbT),i)>=0||nbWho(i,0)) fam++; }
        ln[n++]=">This cannot be undone";
        e=slCat(b[nb],"The town goes from "); e=slNum(e,ow); e=slCat(e," x "); e=slNum(e,oh); e=slCat(e," to "); e=slNum(e,nw); e=slCat(e," x "); slNum(e,nh); ln[n++]=b[nb++];
        ln[n++]=">Lots that will be deleted";
        for(int i=0;i<NB_LOTS;i++){ const NbLot*L=&nbT.lot[i]; if(!nbCutOff(L,nw,nh)) continue;
            if(shown<4){ e=slCat(b[nb],"- "); e=slCat(e,L->name); e=slCat(e,L->kind==LKIND_COMM?"  PUBLIC":"  HOME LOT"); slCat(e,L->slot>=0?"  BUILT ON":"  EMPTY"); ln[n++]=b[nb++]; }
            shown++; }
        if(shown>4){ e=slCat(b[nb],"...and "); e=slNum(e,shown-4); slCat(e," more"); ln[n++]=b[nb++]; }
        ln[n++]=">What you lose";
        e=slNum(b[nb],built); e=slCat(e,built==1?" lot has a house or build on it":" lots have a house or build on them"); ln[n++]=b[nb++];
        ln[n++]="All of it goes with the lot, floors and furniture.";
        e=slNum(b[nb],fam); e=slCat(e,fam==1?" lot has a household. They leave town.":" lots have households. They all leave town."); ln[n++]=b[nb++];
        ln[n++]="Growing the town again brings none of it back.";
        ln[n++]=">Kept safe";
        ln[n++]="Your home, the lot you are on, and lots inside.";
        helpScreen("SHRINK THE TOWN",ln,n);
        e=slCat(b[nb],"LOSE "); e=slNum(e,cut); slCat(e,cut==1?" LOT":" LOTS");
        const char*yn[2]={"NO  KEEP THE TOWN","YES  SHRINK IT"}; if(menu(b[nb],yn,2)!=1){ toast("NOTHING CHANGED"); return 0; } }
    for(int i=0;i<NB_LOTS;i++){ NbLot*L=&nbT.lot[i]; if(!nbCutOff(L,nw,nh)) continue;
        if(L->slot>=0) slDelete(L->slot);
        L->slot=-1; L->on=0; for(int q=0;q<5;q++) nbT.roof[i][q]=0;
        int b=bkFind(nbKey(&nbT),i); if(b>=0) bkDel(b); }   // (a household that lived there is gone with the lot)
    nbT.w=(u8)nw; nbT.h=(u8)nh; nbBounds(); nbSave(); return 1;
}
// ---------- drawing ----------
static int nbHw, nbHh, nbOx, nbOy, nbK;   // half width / height of a cell, where cell (0,0) is, the object scale
static u16 nbLit(u16 c,int d){ int r=(c&31)+d, g=((c>>5)&31)+d, b=((c>>10)&31)+d; r=r<0?0:r>31?31:r; g=g<0?0:g>31?31:g; b=b<0?0:b>31?31:b; return RGB(r,g,b); }
static u16 nbTint(u16 c){
    int r=c&31, g=(c>>5)&31, b=(c>>10)&31;
    if(nbT.tod==1){ r=r*29/32+1; g=g*22/32; b=b*18/32; }
    else if(nbT.tod==2){ r=r*10/32; g=g*11/32; b=b*13/32+3; }
    else if(nbT.tod==3){ r=r*24/32+5; g=g*21/32+3; b=b*25/32+6; }   // dawn (the main menu only): a pink, misty light
    if(r>31)r=31;
    if(b>31)b=31;
    return RGB(r,g,b);
}
static u16 nbGround(int t,int cx,int cy){
    int alt=(cx+cy)&1; u16 c;
    switch(t){
        case NT_GRASS: { static const u16 gs[4][2]={{RGB(10,21,8),RGB(9,20,7)},{RGB(8,18,5),RGB(7,17,5)},{RGB(17,16,6),RGB(16,14,5)},{RGB(27,28,30),RGB(25,26,29)}}; c=gs[nbT.season][alt]; break; }
        case NT_DIRT: c=alt?RGB(16,11,6):RGB(15,10,6); break;
        case NT_SAND: c=alt?RGB(27,24,15):RGB(26,23,14); break;
        case NT_WATER: c=nbT.season==3?RGB(21,25,29):(alt?RGB(5,12,24):RGB(6,14,25)); break;
        case NT_PLAZA: c=alt?RGB(19,19,18):RGB(17,17,16); break;
        case NT_AVENUE: c=RGB(5,5,6); break;
        default: c=RGB(7,7,8); break;
    }
    return nbTint(c);
}
static void nbDia(int sx,int sy,u16 c){   // a ground diamond, top vertex at (sx, sy)
    int k=nbHw/nbHh; for(int r=0;r<2*nbHh;r++){ int d=r<nbHh?r:2*nbHh-1-r, w=(d+1)*k; rect(sx-w,sy+r,2*w,1,c); }   // (nbHw is a whole multiple of nbHh: no division per row)
}
static void nbPos(int cx,int cy,int*sx,int*sy){ *sx=nbOx+(cx-cy)*nbHw; *sy=nbOy+(cx+cy)*nbHh; }
static void nbOutline(int x,int y,int w,int h,u16 c){   // the iso outline of a block of cells
    int ax,ay,bx,by,cx_,cy_,dx,dy; nbPos(x,y,&ax,&ay); nbPos(x+w,y,&bx,&by); nbPos(x+w,y+h,&cx_,&cy_); nbPos(x,y+h,&dx,&dy);
    line(ax,ay,bx,by,c); line(bx,by,cx_,cy_,c); line(cx_,cy_,dx,dy,c); line(dx,dy,ax,ay,c);
}
static void nbDecor(int d,int x,int y){   // x, y = the middle of the cell
    int k=nbK; u16 trunk=nbTint(RGB(12,7,3));
    switch(d){
        case DC_TREE: { rect(x,y-3*k,k,3*k,trunk);
            if(nbT.season==3){ line(x,y-3*k,x-2*k,y-6*k,trunk); line(x,y-3*k,x+2*k,y-6*k,trunk); px(x-2*k,y-6*k,WHITE); px(x+2*k,y-6*k,WHITE); break; }
            static const u16 cn[4]={RGB(12,24,10),RGB(5,16,4),RGB(25,12,3),0}; disc(x,y-5*k,2*k+(k>1),nbTint(cn[nbT.season]));
            if(nbT.season==0){ px(x-k,y-6*k,nbTint(RGB(31,20,24))); px(x+k,y-5*k,nbTint(RGB(31,20,24))); } else if(nbT.season==2) px(x+k,y-6*k,nbTint(RGB(28,20,4))); break; }
        case DC_PINE: { u16 c=nbTint(RGB(4,13,7)); for(int i=0;i<6*k;i++) rect(x-i/3,y-7*k+i,2*(i/3)+1,1,c); rect(x,y-k,k,k,trunk); if(nbT.season==3){ px(x,y-7*k,WHITE); rect(x-k,y-4*k,2*k+1,1,WHITE); } break; }
        case DC_BUSH: disc(x,y-k,k+1,nbTint(nbT.season==3?RGB(24,26,28):nbT.season==2?RGB(20,14,4):RGB(6,18,6))); break;
        case DC_FLOWER: if(nbT.season==3) break; px(x-k,y,nbTint(RGB(31,8,10))); px(x+k,y-k/2,nbTint(RGB(31,28,6))); px(x,y+k/2,nbTint(RGB(28,12,30))); px(x+2*k,y+k/2,nbTint(RGB(31,31,31))); break;
        case DC_ROCK: rect(x-k,y-k,3*k,k+1,nbTint(RGB(15,15,16))); rect(x,y-2*k+1,k+1,k,nbTint(RGB(20,20,21))); break;
        case DC_LAMP: rect(x,y-7*k,1,7*k,nbTint(RGB(9,9,10))); if(nbT.tod){ disc(x,y-7*k,k+1,RGB(31,29,14)); } else px(x,y-7*k,RGB(24,24,20)); break;
        case DC_BENCH: rect(x-2*k,y-k,4*k,k,nbTint(RGB(16,9,4))); px(x-2*k,y,nbTint(RGB(6,6,6))); px(x+2*k-1,y,nbTint(RGB(6,6,6))); break;
        case DC_SIGNAL: { u16 pole=nbTint(RGB(8,8,9)); rect(x,y-8*k,1,8*k,pole); rect(x-k,y-9*k,2*k+1,3*k,pole); int g=(uiTicks>>7)&1; px(x,y-9*k+1,g?RGB(31,6,4):RGB(10,3,3)); px(x,y-8*k+k,g?RGB(6,8,4):RGB(6,31,8)); break; }   // the phase cars obey (nbCarsTick)
        case DC_STOP: rect(x,y-6*k,1,6*k,nbTint(RGB(14,14,14))); rect(x-k,y-8*k,2*k+1,2*k+1,nbTint(RGB(28,4,4))); px(x,y-7*k,WHITE); break;
        case DC_BUSSTOP: rect(x-2*k,y-6*k,4*k+1,k,nbTint(RGB(6,14,24))); rect(x-2*k,y-5*k,1,5*k,nbTint(RGB(10,10,12))); rect(x+2*k,y-5*k,1,5*k,nbTint(RGB(10,10,12))); rect(x-k,y-2*k,2*k+1,k,nbTint(RGB(16,9,4))); break;
        case DC_HYDRANT: rect(x-k/2,y-2*k,k+1,2*k,nbTint(RGB(28,5,4))); px(x,y-2*k-1,nbTint(RGB(24,24,24))); break;
        case DC_CONE: { u16 o=nbTint(RGB(31,14,2)); for(int i=0;i<3*k;i++) rect(x-i/3,y-3*k+i,2*(i/3)+1,1,(i==k)?WHITE:o); break; }
        case DC_OWE: case DC_OWW: case DC_OWS: case DC_OWN: { int o=d-DC_OWE, ex=(o==0||o==3)?2*k:-2*k, ey=(o==0||o==2)?k:-k; u16 w=nbTint(RGB(28,28,28));   // the arrow painted on the road, pointing the way cars go
            line(x-ex,y-ey,x+ex,y+ey,w); px(x+ex-(ex>0?1:-1),y+ey,w); px(x+ex,y+ey-(ey>0?1:-1),w); break; }
        case DC_PARKING: { int hw=nbHw, hh=nbHh; nbDia(x,y-hh,nbTint(RGB(9,9,11)));   // a car park: the whole cell paved, painted bays, cars parked in two of them
            u16 ln=nbTint(RGB(25,25,22));
            for(int q=1;q<4;q++){ int ax=x-hw+hw*q/4, ay=y-hh*q/4, bx=x+hw*q/4, by=y+hh-hh*q/4; line(ax+1,ay,bx,by-1,ln); }   // the bay lines, across the cell
            if(hw>=8){ static const u16 cc[3]={RGB(26,5,5),RGB(6,12,26),RGB(28,24,4)};
                for(int q=0;q<2;q++){ int t=q?5:3, cx=x-hw/2+hw*t/8, cy=y+hh/2-hh*t/8, w=hw/4+1, h=hh/3+1; u16 c=nbTint(cc[(x+y+q)%3]);
                    rect(cx-w,cy-h,2*w,2*h,c); rect(cx-w/2,cy-h,w,h,nbTint(RGB(20,24,28))); rect(cx-w,cy+h-1,2*w,1,nbTint(RGB(4,4,5))); } }   // body, windscreen, shadow
            break; }
        case DC_FOUNTAIN: rect(x-2*k,y-k,4*k+1,k+1,nbTint(RGB(22,22,22))); rect(x-k,y-k,2*k+1,1,nbTint(nbT.season==3?RGB(24,27,30):RGB(10,20,30))); rect(x,y-3*k,1,2*k,nbTint(RGB(26,29,31))); break;
    }
}
static void nbIsoBox(int bx,int by,int hw2,int wh,int roofH,u16 wl,u16 wr,u16 rl,u16 rr){   // a house: square footprint, walls and a pyramid roof
    for(int x=bx-hw2;x<=bx+hw2;x++){
        int dx=x<bx?bx-x:x-bx, yb=by+(hw2-dx)/2, yt=yb-wh, ya=by-wh-roofH+roofH*dx/(hw2?hw2:1);
        if(wh>0) rect(x,yt,1,wh,x<bx?wl:wr);
        if(roofH>0&&yt>ya) rect(x,ya,1,yt-ya,x<bx?rl:rr);
    }
}
// ---- ROOFS: every house roof is described by 5 bytes (Town.roof), all zero = the old automatic pyramid ----
static const u16 nbRoofAuto[6]={RGB(20,6,5),RGB(9,9,12),RGB(14,9,5),RGB(6,13,9),RGB(22,10,6),RGB(12,7,14)};   // by lot number, as before
static const u16 nbRoofPal[8]={RGB(20,6,5),RGB(9,9,12),RGB(14,9,5),RGB(6,13,9),RGB(24,12,6),RGB(12,7,14),RGB(6,10,20),RGB(24,21,8)};
static const char* const nbRoofStNm[4]={"PYRAMID","FLAT","HIP","SHED"};
static const char* const nbRoofColNm[10]={"AUTO","RED","SLATE","BROWN","GREEN","CLAY","PURPLE","BLUE","THATCH","CUSTOM"};
static u16 nbRoofBase(int i){ const u8*R=nbT.roof[i]; int c=R[0]>>4; if(c==0||c>9) return nbRoofAuto[i%6]; if(c==9) return (u16)((R[3]|(R[4]<<8))&0x7FFF); return nbRoofPal[c-1]; }
// A roof over a box: bx,by = the front corner, hw2 = half width of the walls, wh = wall height, st = style, rh = roof height, ov = overhang (all in pixels)
static void nbRoofDraw(int bx,int by,int hw2,int wh,int st,int rh,int ov,u16 rl,u16 rr){
    int hr=hw2+ov; if(hr<1) hr=1;
    for(int x=bx-hr;x<=bx+hr;x++){
        int dx=x<bx?bx-x:x-bx, yt=by+(hr-dx)/2-wh, ya; u16 c=x<bx?rl:rr;
        if(st==1){   // FLAT: a lid with a rim
            ya=by-wh-rh-(hr-dx)/2; if(yt-rh>ya) rect(x,ya,1,yt-rh-ya,nbLit(c,2)); rect(x,yt-rh,1,rh,c); continue; }
        if(st==2){ int h=rh*(hr-dx)*2/hr; if(h>rh) h=rh; ya=by-wh-h; }   // HIP: a flat ridge, sloping ends
        else if(st==3) ya=by-wh-(hr-dx)/2-rh*(bx+hr-x)/(2*hr);          // SHED: one slope, high on the left
        else ya=by-wh-rh+rh*dx/hr;                                       // PYRAMID
        if(yt>ya) rect(x,ya,1,yt-ya,c);
    }
}
static void nbDrawHouse(int i,int sx,int sy){   // a lot's house: walls, windows, door and its roof (also the ROOF editor's preview)
    const NbLot*L=&nbT.lot[i]; int k=nbK, s=(L->w<L->h?L->w:L->h);
    static const u16 wallC[6]={RGB(28,26,20),RGB(18,23,28),RGB(29,22,18),RGB(20,25,18),RGB(26,26,26),RGB(27,24,14)};
    int hw2=s*nbHw/2, wh=(3+3*L->floors)*k, c=i%6; u16 w=nbTint(wallC[c]);
    const u8*R=nbT.roof[i]; int st=R[0]&15; if(st>3) st=0;
    int rh=R[1]?R[1]*k:(st==1?2*k:hw2/2+2*k), ov=(R[2]&7)*k; u16 base=nbRoofBase(i);
    nbIsoBox(sx,sy,hw2,wh,0,nbTint(nbLit(wallC[c],-5)),w,0,0);
    nbRoofDraw(sx,sy,hw2,wh,st,rh,ov,nbTint(nbLit(base,-3)),nbTint(base));
    u16 win=nbT.tod==2?RGB(31,28,12):nbTint(RGB(12,18,24));
    for(int f=0;f<L->floors;f++){ int y=sy+hw2/4-(3+3*f)*k-k; px(sx+hw2/3,y,win); px(sx+2*hw2/3,y-k,win); px(sx-hw2/3,y,win); px(sx-2*hw2/3,y-k,win); }
    rect(sx+hw2/2,sy+hw2/4-2*k,k,2*k,nbTint(RGB(10,6,3)));   // the door
}
static void nbDrawLotModel(int i,int sx,int sy){   // HOOK: a lot's building (a small icon now; the real house can be drawn here later)
    const NbLot*L=&nbT.lot[i]; int k=nbK, s=(L->w<L->h?L->w:L->h);
    if(L->kind==LKIND_RES){
        if(L->slot<0&&nbT.cur!=i&&!nbLives(i)){   // FOR SALE (a lot where a household lives shows their house)
            rect(sx,sy-6*k,1,6*k,nbTint(RGB(14,9,4))); rect(sx-2*k,sy-7*k,4*k+1,3*k,nbTint(WHITE)); rect(sx-2*k,sy-7*k,4*k+1,1,nbTint(RGB(28,4,4))); px(sx,sy-6*k,nbTint(RGB(28,4,4)));
            return; }
        nbDrawHouse(i,sx,sy);
        return;
    }
    if(L->type>=CT_TACO){ venueDrawIcon(L->type,sx,sy,k,s*nbHw/2); return; }   // venues.h
    switch(L->type){
        case CT_PARK: { int sk=nbK; nbK=k+1; nbDecor(DC_TREE,sx-k*s/2,sy); nbDecor(DC_TREE,sx+k*s/2,sy-k); nbK=sk; nbDecor(DC_BENCH,sx,sy+k); break; }
        case CT_BOTH: { int sk=nbK; nbK=k+1; nbDecor(DC_TREE,sx+k*s/2,sy-k); nbK=sk; for(int i2=0;i2<3*k;i2++){ int h=(3*k-i2)*(3*k-i2)/(3*k); rect(sx-3*k+i2-k,sy-h,1,h+1,nbTint(RGB(20,20,22))); rect(sx+k-i2,sy-h,1,h+1,nbTint(RGB(17,17,19))); } rect(sx-4*k,sy,4*k,1,nbTint(RGB(28,10,6))); break; }
        case CT_SKATE: for(int i2=0;i2<4*k;i2++){ int h=(4*k-i2)*(4*k-i2)/(4*k); rect(sx-3*k+i2,sy-h,1,h+1,nbTint(RGB(20,20,22))); rect(sx+3*k-i2,sy-h,1,h+1,nbTint(RGB(17,17,19))); } rect(sx-3*k,sy,6*k,1,nbTint(RGB(28,10,6))); break;
        case CT_PLAZA: { int sk=nbK; nbK=k+1; nbDecor(DC_FOUNTAIN,sx,sy); nbK=sk; break; }
        case CT_ARMS: { int hw2=s*nbHw/2; nbIsoBox(sx,sy,hw2,3*k,hw2/2,nbTint(RGB(18,6,5)),nbTint(RGB(24,9,7)),nbTint(RGB(10,3,3)),nbTint(RGB(14,5,4))); rect(sx-hw2/3,sy-4*k,2*hw2/3,k,nbTint(RGB(31,26,6))); break; }   // a red shop with a gold sign
        case CT_DISP: { int hw2=s*nbHw/2; nbIsoBox(sx,sy,hw2,3*k,hw2/2,nbTint(RGB(6,16,8)),nbTint(RGB(9,22,11)),nbTint(RGB(3,9,4)),nbTint(RGB(5,13,6))); rect(sx-k,sy-6*k,2*k+1,3*k,nbTint(RGB(8,30,10))); rect(sx-2*k,sy-5*k,4*k+1,k,nbTint(RGB(8,30,10))); break; }   // a green shop with a green cross
        case CT_PRISON: { int hw2=s*nbHw/2; nbIsoBox(sx,sy,hw2,4*k,hw2/2,nbTint(RGB(13,13,14)),nbTint(RGB(18,18,19)),nbTint(RGB(8,8,9)),nbTint(RGB(11,11,12))); rect(sx-hw2/2,sy-5*k,hw2,k,nbTint(RGB(25,6,5))); rect(sx+hw2/3,sy-9*k,2*k,5*k,nbTint(RGB(10,10,11))); break; }   // a grey block with a red stripe and a watch tower
        case CT_LOUNGE: { int hw2=s*nbHw/2; nbIsoBox(sx,sy,hw2,5*k,hw2/3,nbTint(RGB(12,6,16)),nbTint(RGB(17,9,22)),nbTint(RGB(6,4,8)),nbTint(RGB(9,6,12))); rect(sx-k,sy-6*k,2*k+1,k,nbT.tod?RGB(31,8,26):nbTint(RGB(24,8,20))); break; }
        default: { int hw2=s*nbHw/3; nbIsoBox(sx,sy,hw2,7*k,k,nbTint(RGB(14,14,15)),nbTint(RGB(18,18,19)),nbTint(RGB(9,9,10)),nbTint(RGB(12,12,13)));   // old town: a factory with a chimney
            rect(sx+hw2/2,sy-12*k,2*k,6*k,nbTint(RGB(16,7,5))); px(sx+hw2/2,sy-13*k,nbTint(RGB(24,24,24))); px(sx+hw2/2+k,sy-14*k,nbTint(RGB(22,22,22))); break; }
    }
}
static void nbSky(void){   // the main menu's sky: a gradient for the time of day, stars at night
    static const u16 top[4]={RGB(14,17,28),RGB(13,8,18),RGB(1,1,5),RGB(13,11,21)}, bot[4]={RGB(24,24,30),RGB(31,19,11),RGB(4,6,13),RGB(29,20,22)};
    int t=nbT.tod&3; for(int y=0;y<SH;y++) rect(0,y,SW,1,s3Mix(top[t],bot[t],y,SH));
    if(t==2){ u32 r=0x1234567u; for(int i=0;i<60;i++){ r=r*1103515245u+12345u; px((int)((r>>8)%SW),(int)((r>>20)%SH),(r&0x100)?RGB(24,24,28):RGB(14,14,20)); } }
}
// tool: -1 = the whole town small (a backdrop), -2 = the main menu's backdrop (close up around ccx, ccy, the whole screen), 0.. = the town screen's tools
static u8 nbPart;   // 1: draw only inside the clip the caller set (a cursor step on the lots: neighborhoodScreen); cells outside it are skipped whole
static int nbFD(int a,int b){ int q=a/b; if((a%b)&&((a<0)!=(b<0))) q--; return q; }   // floor(a / b), b > 0 (C rounds toward zero)
static int nbCD(int a,int b){ return -nbFD(-a,b); }                                     // ceil(a / b)
static int nbBoxSeen(int x,int y,int w,int h,int up,int qx0,int qy0,int qx1,int qy1){   // 1 = the iso block of cells (and 'up' pixels of building over it) can touch the clip
    int ax,ay,bx,by,dx,dy,ex,ey; nbPos(x,y,&ax,&ay); nbPos(x+w,y,&bx,&by); nbPos(x,y+h,&dx,&dy); nbPos(x+w,y+h,&ex,&ey);
    return !(bx+4<qx0||dx-4>=qx1||ey+4<qy0||ay-up>=qy1);
}
// ccx, ccy: the cursor. camx, camy: the cell the zoomed map is centred on (neighborhoodScreen lets the cursor wander inside a dead zone before it recentres: a cursor step
// then only repaints round the cursor, as in the whole-town view, and the whole map is drawn again only when the camera moves).
static int nbCamHw(void){   // 0: the whole town fits the screen. Else half a cell's width while the map follows the camera: CLOSE 8, MEDIUM 4, and the whole view of a town past 48 x 48
    return nbT.zoom?(nbT.zoom==2?4:8):(nbT.w+nbT.h>96?2:0);
}
static void nbDrawTown(int ccx,int ccy,int camx,int camy,int tool,int ghostW,int ghostH,int ghostOk){
    int bd=tool==-2, hwS=nbCamHw();
    if(hwS&&tool!=-1){ nbHw=hwS; nbHh=hwS/2; nbK=hwS==8?2:1; nbOx=120-(camx-camy)*nbHw; nbOy=62-(camx+camy)*nbHh+(bd?14:0); }   // close (or, in a big town, MEDIUM): the map follows the camera
    else { int big=nbT.w>24||nbT.h>24; nbHw=big?2:4; nbHh=big?1:2; nbK=1; nbOx=120; nbOy=big?12+(110-(nbT.w+nbT.h)*nbHh)/2:20; }   // the whole town at once
    u16 sky=nbT.tod==2?RGB(1,1,4):nbT.tod==1?RGB(10,6,8):RGB(4,7,12);
    int yT=bd?-2*nbHh:4, yB=bd?SH:130, yB2=bd?SH+48:140;
    if(nbPart) rect(cX0,cY0,(int)cW,(int)cH,sky);
    else if(bd){ clipAll(); nbSky(); } else { clipAll(); fillCols(0,ROW_W,sky); clipSet(0,12,SW,122); }
    int qx0=cX0, qy0=cY0, qx1=cX0+(int)cW, qy1=cY0+(int)cH;   // (the clip: a part redraw skips what is outside it)
    signed char (*lm)[NB_WMAX]=nbScr.lm;   // which lot each cell is on, worked out once a picture; in the shared scratch (nbScr), which nothing else uses while the town is drawn
    for(int y=0;y<NB_H;y++)for(int x=0;x<NB_W;x++) lm[y][x]=-1;
    for(int i=NB_LOTS-1;i>=0;i--){ const NbLot*L=&nbT.lot[i]; if(!L->on||lnLot(L)) continue;   // (backwards: where lots overlap, the first one wins, as in nbAt)
        if(!nbBoxSeen(L->x,L->y,L->w,L->h,(40+6*L->floors)*nbK,qx0,qy0,qx1,qy1)) continue;   // (a lot wholly off the picture: none of its cells is ever looked at, and zoomed in there are many of them)
        for(int y=L->y;y<L->y+L->h&&y<NB_H;y++)for(int x=L->x;x<L->x+L->w&&x<NB_W;x++) if(x>=0&&y>=0) lm[y][x]=(signed char)i; }
    int sA=0, sB=NB_W+NB_H-2, sC=sB;   // the diagonal rows (cx+cy) to visit: all, or (a part redraw) only those that can reach the clip
    if(nbPart){ sA=(qy0-nbOy)/nbHh-3; sB=(qy1-nbOy)/nbHh+1; sC=(qy1+(48+6*FLR_N)*nbK-nbOy)/nbHh+1;   // (sC: buildings stand up to that high over their row)
        if(sA<0) sA=0; if(sB>NB_W+NB_H-2) sB=NB_W+NB_H-2; if(sC>NB_W+NB_H-2) sC=NB_W+NB_H-2; }
    int gA=nbCD(yT-nbOy,nbHh), gB=nbFD(yB-nbOy,nbHh), gXa=qx0-nbHw, gXb=qx1+nbHw;   // (zoomed in, most of a big town is off the screen: only the rows and columns that can show are visited)
    int gDl=nbCD(gXa-nbOx,nbHw), gDh=nbFD(gXb-nbOx,nbHw);
    for(int s=(sA>gA?sA:gA);s<=sB&&s<=gB;s++){ int c0=s<NB_H?0:s-NB_H+1, c1=s<NB_W-1?s:NB_W-1, a=nbCD(s+gDl,2), b=nbFD(s+gDh,2); if(a>c0) c0=a; if(b<c1) c1=b;
      for(int cx=c0;cx<=c1;cx++){   // the ground, back to front
        int cy=s-cx, sx, sy; nbPos(cx,cy,&sx,&sy); if(sx<-nbHw||sx>SW+nbHw||sy<yT||sy>yB) continue;
        if(nbPart&&(sx+nbHw<qx0||sx-nbHw>=qx1||sy+2*nbHh<qy0||sy>=qy1)) continue;
        int li=lm[cy][cx]; u8 c=nbT.cell[cy][cx];
        u16 g; if(li>=0){ const NbLot*L=&nbT.lot[li]; g=L->kind==LKIND_COMM&&L->type!=CT_PARK?nbTint(((cx+cy)&1)?RGB(20,20,19):RGB(18,18,17)):nbLit(nbGround(NT_GRASS,cx,cy),1); }   // a lot: mown lawn, or paving
        else g=nbGround(NB_GR(c),cx,cy);
        nbDia(sx,sy,g);
        if(li<0&&NB_RD(NB_GR(c))&&nbT.zoom){   // lane marks
            #define NBR(X,Y) NB_RD(NB_GR(nbT.cell[Y][X]))
            int h=(cx>0&&NBR(cx-1,cy))||(cx<NB_W-1&&NBR(cx+1,cy)), v=(cy>0&&NBR(cx,cy-1))||(cy<NB_H-1&&NBR(cx,cy+1));
            #undef NBR
            int av=NB_GR(c)==NT_AVENUE;
            u16 m=nbTint(RGB(26,24,10)); if(h&&v&&nbHw>=8){ u16 w=nbTint(RGB(28,28,28)); for(int q=-3;q<=3;q+=2){ px(sx+q,sy+2,w); px(sx+q,sy+2*nbHh-3,w); } }   // a crossing: zebra stripes
            else if(h&&!v){ line(sx-2,sy+nbHh-1,sx+2,sy+nbHh+1,m); if(av) line(sx-2,sy+nbHh-2,sx+2,sy+nbHh,m); }   // (an avenue: a double line)
            else if(v&&!h){ line(sx+2,sy+nbHh-1,sx-2,sy+nbHh+1,m); if(av) line(sx+2,sy+nbHh-2,sx-2,sy+nbHh,m); } }
        if(li<0&&NB_GR(c)==NT_WATER&&nbT.season!=3&&((cx*5+cy*3)&3)==0) rect(sx-1,sy+nbHh,3,1,nbTint(RGB(14,22,30)));
      }
    }
    for(int i=0;i<NB_LOTS;i++) if(nbT.lot[i].on&&!lnLot(&nbT.lot[i])){ const NbLot*L=&nbT.lot[i];
        if(!nbBoxSeen(L->x,L->y,L->w,L->h,0,qx0,qy0,qx1,qy1)) continue;   // (line() walks a whole outline even where it is clipped away: zoomed in, 48 lots of them were most of a redraw)
        nbOutline(L->x,L->y,L->w,L->h,nbTint(i==nbT.home?GOLD:RGB(25,25,24))); }
    int oA=nbCD(-8-nbOy,nbHh), oB=nbFD(yB2-nbOy,nbHh), oDl=nbCD(-24-nbOx,nbHw), oDh=nbFD(SW+24-nbOx,nbHw);
    for(int s=(sA>oA?sA:oA);s<=sC&&s<=oB;s++){ int c0=s<NB_H?0:s-NB_H+1, c1=s<NB_W-1?s:NB_W-1, a=nbCD(s+oDl,2), b=nbFD(s+oDh,2); if(a>c0) c0=a; if(b<c1) c1=b;
      for(int cx=c0;cx<=c1;cx++){   // what stands on it, back to front
        int cy=s-cx, sx, sy; nbPos(cx,cy,&sx,&sy); if(sx<-24||sx>SW+24||sy<-8||sy>yB2) continue;
        int li=lm[cy][cx];
        if(li<0){ int d=NB_DC(nbT.cell[cy][cx]); if(d&&!(nbPart&&(sx+14<qx0||sx-14>=qx1||sy+nbHh+6<qy0||sy-26*nbK>=qy1))) nbDecor(d,sx,sy+nbHh); continue; }
        const NbLot*L=&nbT.lot[li];
        if(cx==L->x+L->w-1&&cy==L->y+L->h-1){   // the lot's front corner: its building, drawn at the lot's middle
            if(nbPart){ int ax,ay,bx,by,dx,dy,ex,ey; nbPos(L->x,L->y,&ax,&ay); nbPos(L->x+L->w,L->y,&bx,&by); nbPos(L->x,L->y+L->h,&dx,&dy); nbPos(L->x+L->w,L->y+L->h,&ex,&ey);
                if(bx+4<qx0||dx-4>=qx1||ey+4<qy0||ay-(40+6*L->floors)*nbK>=qy1) continue; }   // (the whole lot, and the building's height over it)
            int mx,my; nbPos(L->x,L->y,&mx,&my); my+=(L->w+L->h)*nbHh/2; mx+=(L->w-L->h)*nbHw/2;
            nbDrawLotModel(li,mx,my);
            if(li==nbT.home){ rect(mx-1,my-(16+3*L->floors)*nbK,3,3,GOLD); px(mx,my-(17+3*L->floors)*nbK,WHITE); }   // home: a gold marker over it
        }
      }
    }
    if(tool<0){ clipAll(); return; }   // (the chooser's backdrop: no cursor)
    int sx,sy; nbPos(ccx,ccy,&sx,&sy);   // the cursor
    if(tool==4) nbOutline(ccx,ccy,ghostW,ghostH,ghostOk?RGB(8,30,8):RGB(31,6,6));
    else { int li=nbAt(ccx,ccy); if(tool==0&&li>=0){ const NbLot*L=&nbT.lot[li]; nbOutline(L->x,L->y,L->w,L->h,GOLD); nbOutline(L->x,L->y,L->w,L->h,(uiTicks&16)?WHITE:GOLD); } }
    line(sx,sy,sx+nbHw,sy+nbHh,WHITE); line(sx+nbHw,sy+nbHh,sx,sy+2*nbHh,WHITE); line(sx,sy+2*nbHh,sx-nbHw,sy+nbHh,WHITE); line(sx-nbHw,sy+nbHh,sx,sy,WHITE);
    clipAll();
}
static char* nbMoney(char*d,money_t v){   // §1,234
    *d++=(char)0xC2; *d++=(char)0xA7; return simCatMoney(d,v,1);
}
static const char* const nbTools[5]={"LOTS","PAINT","ROADS","DECOR","NEW LOT"};
static const u8 nbSizes[6][2]={{4,4},{5,5},{6,6},{8,8},{10,10},{8,5}};
static const char* const nbSizeNm[6]={"16 X 16","20 X 20","24 X 24","32 X 32","40 X 40","32 X 20"};
// MOVE IN (below, neighborhoodScreen): the lots a new household may buy, and what they cost
static u8 nbMoveMode, nbMovedIn, nbMoveCancel;   // nbMovedIn: this MOVE IN bought a home; nbMoveCancel: a new player gave up before buying one
static int nbOthersHome(int li);   // main.c: another player calls this lot home
static int nbMoveOk(int li){ const NbLot*L=&nbT.lot[li]; return L->on&&L->kind==LKIND_RES&&(!nbWho(li,0)&&!nbOthersHome(li)); }   // (no shortcut for the town's current home: it may be another player's)
static int nbMovePrice(int li){ return nbPrice(&nbT.lot[li]); }   // (every lot has its price: no free lot set aside)
static u32 nbLotSeed(int li){ u32 h=2166136261u; for(int i=0;i<NB_NAME&&nbT.name[i];i++) h=(h^(u8)nbT.name[i])*16777619u; return h^((u32)(li+1)*2654435761u); }   // a lot's own seed: its house is always the same one
static int nbLotStyle(int li){ return hgStyleFor((int)nbLotSeed(li),nbT.lot[li].w*nbT.lot[li].h); }   // the kind of house an empty lot comes with (housegen.h)
static int nbFree(int x,int y,int w,int h,int skip);
static void nbPanel(int ccx,int ccy,int tool,int sub,int gok){
    rect(0,0,SW,12,PANEL); text(4,3,nbT.name,GOLD,1);
    { char b[24]; char*e=slCat(b,seasNm[nbT.season]); e=slCat(e," "); slCat(e,todNm[nbT.tod]); text(SW-4-tw(b,1),3,b,DIMC,1); }
    rect(0,122,SW,38,PANEL);
    if(nbMoveMode){   // MOVE IN: your money, and what the lot under the cursor costs
        { char b[40]; char*e=slCat(b,"PICK A HOME  YOU HAVE "); nbMoney(e,simMoney); text(4,125,b,GOLD,1); }
        int li=nbAt(ccx,ccy); char b[40]; char*e;
        if(li<0){ text(4,135,"MOVE ONTO A LOT",WHITE,1); text(4,153,"B  KEEP LOOKING OR MOVE IN LATER",RGB(12,14,16),1); return; }
        const NbLot*L=&nbT.lot[li]; text(4,135,L->name,WHITE,1);
        if(L->kind!=LKIND_RES){ text(84,135,ctNm[L->type],DIMC,1); text(4,145,"A PUBLIC PLACE",DIMC,1); }
        else if(!nbMoveOk(li)){ char f[24]; f[0]=0; nbWho(li,f); e=slCat(b,f[0]?f:"ANOTHER PLAYER"); slCat(e," LIVES HERE"); text(4,145,b,DIMC,1); }
        else { e=slCat(b,L->slot>=0?"A HOUSE  ":"EMPTY LAND  "); e=slNum(e,L->w*4); e=slCat(e," X "); slNum(e,L->h*4); text(84,135,b,DIMC,1);
            int p=nbMovePrice(li); e=slCat(b,"LAND "); e=nbMoney(e,p); if(L->slot<0){ int st=nbLotStyle(li); e=slCat(e,"  "); e=slCat(e,hsNm[st]); e=slCat(e," "); nbMoney(e,p+hsCost[st]); } text(4,145,b,p>simMoney?RGB(31,10,8):GOLD,1);
            text(4,153,p>simMoney?"YOU CAN'T AFFORD IT":"A  MOVE IN HERE",RGB(12,14,16),1); }
        return;
    }
    for(int t=0,x=4;t<5;t++){ int w=tw(nbTools[t],1)+6; if(t==tool) rect(x-2,124,w,9,RGB(6,16,8)); text(x+1,125,nbTools[t],t==tool?WHITE:DIMC,1); x+=w+2; }
    // THE PANEL, the same three lines for every tool: what the tool will do (white), what is under the cursor (dim), and the one key that explains the rest.
    // (Every control is in START > CONTROLS: the panel no longer lists keys.)
    int li=nbAt(ccx,ccy); char b[48], c2[48]; char*e; u16 c2c=DIMC; b[0]=c2[0]=0;
    u8 cl=nbT.cell[ccy][ccx];
    { e=slCat(c2,li>=0?nbT.lot[li].name:ntNm[NB_GR(cl)]); if(li<0&&NB_DC(cl)){ e=slCat(e,"  "); e=slCat(e,dcNm[NB_DC(cl)]); } }   // (under the cursor)
    if(tool==0){
        if(li>=0){ const NbLot*L=&nbT.lot[li];
            e=slCat(b,L->name); e=slCat(e,"   "); e=slCat(e,L->kind==LKIND_RES?"HOME":ctNm[L->type]); e=slCat(e," "); e=slNum(e,L->w*4); e=slCat(e," X "); slNum(e,L->h*4);
            if(li==nbT.home) e=slCat(c2,"YOUR HOME  "); else if(L->kind==LKIND_COMM) e=slCat(c2,"COMMUNITY LOT  "); else if(nbWho(li,0)){ char f[24]; f[0]=0; nbWho(li,f); e=slCat(c2,f); e=slCat(e,"  "); } else e=slCat(c2,L->slot<0&&nbT.cur!=li?"FOR SALE  ":"EMPTY HOUSE  ");
            e=nbMoney(e,nbPrice(L)); if(nbT.cur==li) e=slCat(e,"   YOU ARE HERE"); c2c=GOLD; }
        else slCat(b,"A ON EMPTY LAND STARTS A NEW LOT"); }
    else if(tool==1){ e=slCat(b,"PAINT  "); e=slCat(e,ntNm[sub]); if(nbBrush) slCat(e,"   3 X 3"); }
    else if(tool==2){ static const char* const rn[4]={"ROAD","AVENUE  FASTER TRAFFIC","ONE WAY  THE WAY YOU DRAW","BULLDOZE"}; e=slCat(b,rn[sub&3]); if((sub&3)==3&&nbBrush) slCat(e,"   3 X 3"); }
    else if(tool==3){ e=slCat(b,"PLACE  "); e=slCat(e,dcNm[sub]); if(nbBrush) slCat(e,"   3 X 3"); }
    else { e=slCat(b,"EMPTY LOT  "); e=slNum(e,nbNlW*4); e=slCat(e," X "); slNum(e,nbNlH*4);
        slCat(c2,gok?"IT FITS HERE  A PLACES IT":"NO ROOM HERE  A FINDS SPACE"); c2c=gok?RGB(10,26,10):RGB(30,10,8); }
    text(4,135,b,WHITE,1);
    text(4,145,c2,c2c,1);
    text(4,153,"START  TOWN MENU AND CONTROLS",RGB(12,14,16),1);
}

// ---------- actions ----------
static int nbFree(int x,int y,int w,int h,int skip){   // can a lot go there?
    if(x<0||y<0||x+w>NB_W||y+h>NB_H) return 0;
    if(w<=0||h<=0) return 1;
    // Reject blocked terrain once, without scanning 48 lot slots per cell.
    // Resizing an existing lot retains nbAt's first-match rule on overlaps.
    for(int j=y;j<y+h;j++)for(int i=x;i<x+w;i++){
        int g=NB_GR(nbT.cell[j][i]);
        if(NB_RD(g)||g==NT_WATER) return 0;
        if(skip>=0){ int l=nbAt(i,j); if(l>=0&&l!=skip) return 0; }
    }
    if(skip>=0) return 1;
    // New lots have no skip exception: any visible intersecting lot blocks.
    // An empty rectangle and the hidden moonbase occupy no town cells.
    for(int i=0;i<NB_LOTS;i++){
        const NbLot*L=&nbT.lot[i];
        if(L->on&&L->w&&L->h&&!lnLot(L)&&x<L->x+L->w&&x+w>L->x&&y<L->y+L->h&&y+h>L->y) return 0;
    }
    return 1;
}
static int nbNearFree(int*cx,int*cy,int w,int h){   // the nearest spot (ring by ring round the cursor) where a w x h lot fits
    int maxX=NB_W-w, maxY=NB_H-h;
    if(maxX<0||maxY<0) return 0;
    int m=NB_W>NB_H?NB_W:NB_H;
    int x,y;
    for(int d=1;d<m;d++){
        int left=*cx-d, right=*cx+d, top=*cy-d, bottom=*cy+d;
        int x0=left<0?0:left, x1=right>maxX?maxX:right;
        if(x0>x1) continue;

        // Visit rows from top to bottom. Only the horizontal edges own the corners.
        if(top>=0&&top<=maxY){
            y=top;
            for(x=x0;x<=x1;x++) if(nbFree(x,y,w,h,-1)) goto found;
        }
        int leftFits=left==x0, rightFits=right==x1;
        if(leftFits||rightFits){
            int y0=top<0?0:top+1, y1=bottom>maxY?maxY:bottom-1;
            for(y=y0;y<=y1;y++){
                if(leftFits&&nbFree(left,y,w,h,-1)){ x=left; goto found; }
                if(rightFits&&nbFree(right,y,w,h,-1)){ x=right; goto found; }
            }
        }
        if(bottom>=0&&bottom<=maxY){
            y=bottom;
            for(x=x0;x<=x1;x++) if(nbFree(x,y,w,h,-1)) goto found;
        }
    }
    return 0;
found:
    *cx=x; *cy=y;
    return 1;
}
static int nbCash(money_t*have){ simsDefaults(); if(!simsLoad()){ *have=-1; return 0; } *have=simMoney; return 1; }   // the life's cash (0 = no life yet)
// ---- ROOF EDITOR (lot menu > ROOF): pick a style and colour, set the height and overhang, or mix your own colour. A saves, B cancels ----
static char* nbItoa(char*e,int v){ if(v>=10) *e++=(char)('0'+v/10); *e++=(char)('0'+v%10); *e=0; return e; }
static int nbRoofEdit(int li){   // 1 = saved
    NbLot*L=&nbT.lot[li]; u8*R=nbT.roof[li]; u8 old[5]; for(int q=0;q<5;q++) old[q]=R[q];
    int sel=0, shw=nbHw, shh=nbHh, sk=nbK, dirty=1; u16 prev=keyNow();
    static const char* const lab[7]={"STYLE","COLOR","HEIGHT","OVERHANG","RED","GREEN","BLUE"};
    for(;;){
        u16 k=keyNow(), pr=k&~prev; prev=k;
        int cc=R[0]>>4, rows=cc==9?7:4; if(sel>=rows) sel=rows-1;
        int d=(pr&K_RIGHT)?1:(pr&K_LEFT)?-1:0, big=(pr&K_R)?4:(pr&K_L)?-4:0;
        if(pr&K_UP){ sel=(sel+rows-1)%rows; dirty=1; }
        if(pr&K_DOWN){ sel=(sel+1)%rows; dirty=1; }
        if(pr&K_B||pr&K_START){ for(int q=0;q<5;q++) R[q]=old[q]; nbHw=shw; nbHh=shh; nbK=sk; return 0; }
        if(pr&K_A){ nbHw=shw; nbHh=shh; nbK=sk; nbSave(); toast("ROOF SAVED"); return 1; }
        if(d||big){
            dirty=1; int st=R[0]&15;
            if(sel==0){ st=(st+d+4)%4; R[0]=(u8)((R[0]&0xF0)|st); }
            else if(sel==1){ u16 cur=nbRoofBase(li); cc=(cc+d+10)%10; R[0]=(u8)((cc<<4)|(R[0]&15)); if(cc==9&&!(R[3]|R[4])){ R[3]=(u8)(cur&255); R[4]=(u8)(cur>>8); } }
            else if(sel==2) R[1]=(u8)((R[1]+d+16)%16);
            else if(sel==3) R[2]=(u8)((R[2]+d+8)%8);
            else { int sh=5*(sel-4); u16 c=(u16)((R[3]|(R[4]<<8))&0x7FFF); int v=(c>>sh)&31; v+=d+big; if(v<0) v=0; if(v>31) v=31; c=(u16)((c&~(31<<sh))|(v<<sh)); R[3]=(u8)(c&255); R[4]=(u8)(c>>8); }
        }
        if(!dirty){ vsync(); continue; }
        dirty=0; objHideAll();
        nbSky(); rect(0,92,SW,68,nbTint(RGB(8,18,6)));
        nbHw=8; nbHh=4; nbK=2; nbDrawHouse(li,120,74);
        rect(0,102,SW,58,RGB(3,4,7)); rect(0,102,SW,1,GOLD);
        { char t[24]; char*e=t; const char*h="ROOF  "; while(*h) *e++=*h++; for(int q=0;L->name[q]&&q<NB_NAME;q++) *e++=L->name[q]; *e=0; text(6,106,t,GOLD,1); }
        for(int r=0;r<rows;r++){
            int x=r<4?6:128, y=r<4?116+(r)*9:116+(r-4)*9; char v[16]; v[0]=0; int st=R[0]&15, c9=R[0]>>4;
            if(r==0){ const char*q=nbRoofStNm[st>3?0:st]; int z=0; for(;q[z];z++) v[z]=q[z]; v[z]=0; }
            else if(r==1){ const char*q=nbRoofColNm[c9>9?0:c9]; int z=0; for(;q[z];z++) v[z]=q[z]; v[z]=0; }
            else if(r==2){ if(R[1]) nbItoa(v,R[1]); else { const char*q="AUTO"; int z=0; for(;q[z];z++) v[z]=q[z]; v[z]=0; } }
            else if(r==3) nbItoa(v,R[2]&7);
            else { u16 c=(u16)((R[3]|(R[4]<<8))&0x7FFF); nbItoa(v,(c>>(5*(r-4)))&31); }
            if(r==sel) rect(x-2,y-1,r<4?118:104,9,RGB(6,18,10));
            text(x,y,lab[r],r==sel?GOLD:WHITE,1); text(x+(r<4?64:44),y,v,r==sel?WHITE:RGB(22,25,28),1);
        }
        if(rows==7) rect(214,116,20,20,nbRoofBase(li));
        text(6,152,"UP DOWN PICK  LEFT RIGHT SET  A SAVE  B BACK",RGB(12,14,16),1);
        present();
    }
}
static int nbLotMenu(int li){   // returns 1 when the screen should close (play started and asked for the main menu)
    NbLot*L=&nbT.lot[li]; const char*it[10]; int id[10], n=0;
    enum { A_PLAY, A_BUILD, A_MOVE, A_RENAME, A_TYPE, A_BULL, A_DEL, A_HH, A_NEWHH, A_ROOF, A_CONV };
    char who[24]; who[0]=0; int lives=L->kind==LKIND_RES&&nbWho(li,who);
    static char ph[32] EWRAM_BSS; if(lives){ char*e=slCat(ph,"PLAY "); slCat(e,who); it[n]=ph; id[n++]=A_HH; }   // (The Sims 2: play the household that lives there)
    else if(L->kind==LKIND_RES&&li!=nbT.home){ it[n]="NEW HOUSEHOLD HERE"; id[n++]=A_NEWHH; }
    it[n]=L->kind==LKIND_COMM?"VISIT":li==nbT.home?"PLAY":"PLAY HERE"; id[n++]=A_PLAY;
    it[n]="BUILD"; id[n++]=A_BUILD;
    if(L->kind==LKIND_RES){ it[n]="ROOF"; id[n++]=A_ROOF; }   // size, shape and colour your own roof
    if(L->kind==LKIND_RES&&li!=nbT.home&&!lives){ it[n]="MOVE IN"; id[n++]=A_MOVE; }
    it[n]="RENAME"; id[n++]=A_RENAME;
    if(L->kind==LKIND_COMM){ it[n]="CHANGE TYPE"; id[n++]=A_TYPE; }
    if(li!=nbT.home&&!lives){ it[n]=L->kind==LKIND_COMM?"MAKE RESIDENTIAL":"MAKE COMMUNITY"; id[n++]=A_CONV; }   // any lot can be a home or a public place (not yours, and not one a household lives on)
    if(L->slot>=0||nbT.cur==li){ it[n]="BULLDOZE"; id[n++]=A_BULL; }
    it[n]="DELETE LOT"; id[n++]=A_DEL;
    int c=menu(L->name,it,n); if(c<0) return 0;
    switch(id[c]){
        case A_HH: case A_NEWHH:   // another household: yours waits in the bank, theirs (or new Sims, made in the creator) plays this lot
            if(!(id[c]==A_HH?hhPlayAt(li):hhNewAt(li))) return 0;
            if(id[c]==A_NEWHH){ ceFreshBore(); creatureEditor(); if(gToMenu) return 1; }
            else { nbPlaying=1; lifeMode(0); nbPlaying=0; if(gToMenu) return 1; }
            break;
        case A_PLAY: case A_BUILD:
            if(!nbGo(li)){ toast(nbErr); return 0; }
            if(id[c]==A_PLAY){ nbPlaying=1; lifeMode(0); nbPlaying=0; if(gToMenu) return 1; }
            else { nbEditPass=1; vpFull(); mapEditor(); nbEditPass=0; }   // (the only way to build a community lot)
            if(id[c]==A_BUILD) nbFlagSync(li);   // (flags placed while building set what kind of place the lot is)
            break;
        case A_MOVE: {
            if(nbOthersHome(li)){ toast("ANOTHER PLAYER LIVES HERE"); return 0; }
            money_t have; int price=nbPrice(L), sale=nbT.home<NB_LOTS&&nbT.lot[nbT.home].on?nbPrice(&nbT.lot[nbT.home]):0, net=price-sale;
            if(nbCash(&have)){
                char q[40]; char*e=slCat(q,net>=0?"PAY ":"GET "); nbMoney(e,net>=0?net:-net);
                const char*yn[2]={"NO","YES"}; if(menu(q,yn,2)!=1) return 0;
                if(net>have){ toast("NOT ENOUGH SIMOLEONS"); return 0; }
                simMoneyAdd(-(money_t)net); simsSaveNow();
            }
            nbT.home=(u8)li; nbSave(); toast("WELCOME HOME"); return 0; }
        case A_CONV: {
            int toComm=L->kind==LKIND_RES;
            if(nbLives(li)){ toast("A HOUSEHOLD LIVES HERE"); return 0; }
            int t=0; if(toComm){ t=menu("WHAT KIND OF PLACE",ctNm,CT_N); if(t<0) return 0; }
            else { const char*yn[2]={"NO","YES"}; if(menu("MAKE IT A HOME LOT",yn,2)!=1) return 0; }
            L->kind=(u8)(toComm?LKIND_COMM:LKIND_RES); L->type=(u8)(toComm?t:0);
            if(L->slot<0&&nbT.cur==li) nbTemplate(li);   // (empty and live: it gets the starting layout of its new kind; a lot with a layout keeps what is built)
            nbSave(); toast(toComm?"NOW A COMMUNITY LOT":"NOW A HOME LOT"); return 0; }
        case A_ROOF: nbRoofEdit(li); return 0;
        case A_RENAME: { char nm[SLOT_NAME+1]; for(int i=0;i<=NB_NAME;i++) nm[i]=L->name[i]; if(slEditName(nm)){ for(int i=0;i<=NB_NAME;i++) L->name[i]=nm[i]; if(L->slot>=0) slRename(L->slot,nm); nbSave(); } return 0; }
        case A_TYPE: { int t=menu("WHAT KIND OF PLACE",ctNm,CT_N); if(t<0||t==L->type) return 0; L->type=(u8)t; if(L->slot<0&&nbT.cur==li) nbTemplate(li); nbSave(); return 0; }
        case A_BULL: {
            const char*yn[2]={"NO","YES"}; if(menu("TEAR IT ALL DOWN",yn,2)!=1) return 0;
            if(L->slot>=0){ slDelete(L->slot); L->slot=-1; }
            if(nbT.cur==li) nbTemplate(li); else L->value=(u16)(L->w*L->h*8);
            nbSave(); toast("BULLDOZED"); return 0; }
        case A_DEL: {
            if(li==nbT.home){ toast("YOU LIVE HERE"); return 0; }
            if(nbLives(li)){ toast("A HOUSEHOLD LIVES HERE"); return 0; }
            if(li==nbT.cur){ toast("GO TO ANOTHER LOT FIRST"); return 0; }
            const char*yn[2]={"NO","YES"}; if(menu("DELETE THIS LOT",yn,2)!=1) return 0;
            if(L->slot>=0) slDelete(L->slot);
            L->on=0; L->slot=-1; nbSave(); toast("LOT DELETED"); return 0; }
        default: return 0;
    }
    int e=nbStore(); if(!e) e=nbSave();
    if(e) toast(slErrMsg(e));
    menuMusSync();
    return 0;
}
static const char* const nbHelp[]={
    ">The Neighborhood",
    "A town is a map of lots. Each one is a place to live,",
    "visit or build. Choose a town under Play, or make a",
    "new one.",
    ">Moving In",
    "A on a lot offers Play, Build, Move In and Rename.",
    "Moving in buys the lot and sells your old home. The",
    "price follows the land and whatever stands on it.",
    ">Shaping the Land",
    "Paint ground, lay roads, plant trees, add lots. A lot",
    "can be a home, a park, a skate park, a plaza, a lounge",
    "or a piece of old town. L and R change tool, and",
    "SELECT picks a lot's kind.",
    ">Community Lots",
    "Parks and plazas are for visiting, not building in. To",
    "change one, work on it from this town view. Make",
    "Community and Make Residential switch a lot.",
    ">Places to Go",
    "Skate Shop, Taco Bore, gym, arcade, nightclub,",
    "grocery, bank, hospital, cafe, bar, salon, pet shop,",
    "library, casino, cinema and pool. Each has a counter",
    "and things to do. CALL A CAB on the phone lists the",
    "places your town is missing.",
    ">The Town Menu",
    "START opens it: zoom, season, time of day, rename,",
    "grow or shrink the town, and leave."};
static int nbNewLot(int x,int y,int w,int h){
    int i=0; while(i<NB_LOTS&&nbT.lot[i].on) i++;
    if(i>=NB_LOTS){ toast("THE TOWN IS FULL"); return 0; }
    const char* kinds[CT_N+1]; int kt[CT_N+1], nk=0; kinds[nk]="HOME LOT"; kt[nk++]=-1;
    for(int t=0;t<CT_N;t++) if(t!=CT_BOTH){ kinds[nk]=ctNm[t]; kt[nk++]=t; }   // every kind of place (PARK + SKATE comes from the flags)
    int k=menu("WHAT GOES HERE",kinds,nk); if(k<0) return 0;
    char nm[SLOT_NAME+1]; if(k==0) slNameN(nm,"LOT ",i+1); else { const char*s=kinds[k]; int j=0; for(;s[j]&&j<NB_NAME;j++) nm[j]=s[j]; nm[j]=0; }
    nbLotAdd(i,nm,x,y,w,h,k?LKIND_COMM:LKIND_RES,k?kt[k]:0);
    for(int j=y;j<y+h;j++)for(int q=x;q<x+w;q++) nbT.cell[j][q]&=7;   // (what stood there is cleared)
    nbSave(); toast("LOT PLACED"); return 1;
}
static void nbTownMenu(int*quit){
    static const char* const it[9]={"CONTROLS","ZOOM","SEASON","TIME OF DAY","RENAME TOWN","GROW THE TOWN","SHRINK THE TOWN","ALL NEIGHBORHOODS","LEAVE"};
    int c=menu("TOWN",it,9);
    if(c==0){   // every key of the town map, in one place (the panel only says what the tool will do)
        static const char* const p1[]={">ON THE MAP","D-PAD|MOVE (HOLD: FASTER)","L  R|CHANGE TOOL","START|THIS MENU","B|LOTS TOOL, THEN LEAVE",
            ">LOTS","A ON A LOT|ITS MENU","A ON EMPTY LAND|NEW LOT TOOL",">NEW LOT","SELECT + ARROWS|WIDTH AND DEPTH","SELECT|NEXT PRESET SIZE","A|PLACE IT"};
        static const char* const p2[]={">PAINT  ROADS  DECOR","HOLD A + MOVE|PAINT, DRAW, PLACE","SELECT|NEXT KIND","SELECT + UP|3 X 3 BRUSH","SELECT + DOWN|1 X 1 BRUSH","SELECT + B|UNDO LAST STROKE",
            ">ROADS","SELECT|ROAD, AVENUE, ONE WAY","|OR BULLDOZE","HOLD A|DRAWS A STRAIGHT LINE","ONE WAY|POINTS THE WAY YOU DRAW",">TRAFFIC","ZOOM IN|CARS DRIVE THE ROADS"};
        helpScreen("CONTROLS  1 OF 2",p1,(int)(sizeof p1/sizeof p1[0])); helpScreen("CONTROLS  2 OF 2",p2,(int)(sizeof p2/sizeof p2[0])); return; }
    c--;
    if(c==0) nbT.zoom=(u8)(nbT.zoom==0?((nbT.w>24||nbT.h>24)?2:1):nbT.zoom==2?1:0);   // the whole town, then (in a big town) MEDIUM, then CLOSE, each following the cursor
    else if(c==1) nbT.season=(u8)((nbT.season+1)&3);
    else if(c==2) nbT.tod=(u8)((nbT.tod+1)%3);
    else if(c==3){ char nm[SLOT_NAME+1]; for(int i=0;i<=NB_NAME;i++) nm[i]=nbT.name[i]; if(slEditName(nm)) for(int i=0;i<=NB_NAME;i++) nbT.name[i]=nm[i]; }
    else if(c==4){ if(nbExpand()){ char t[24]; char*e=slCat(t,"NOW "); e=slNum(e,nbT.w); e=slCat(e," X "); slNum(e,nbT.h); toast(t); } else toast("THE TOWN IS AS BIG AS IT GETS"); }
    else if(c==5){ if(nbShrink()){ char t[24]; char*e=slCat(t,"NOW "); e=slNum(e,nbT.w); e=slCat(e," X "); slNum(e,nbT.h); toast(t); } }
    else if(c==6||c==7) *quit=1;
}
// MOVE IN (The Sims 2): a new player's household picks its home on the town map. main.c newGame opens the town in this mode right after the creator
// (or the family bin): the tools and the town menu are off, the panel shows each lot's price against your money, A on a home lot buys it and moves
// you in, and play starts there (QUIT goes back to this town, like a lot in The Sims). The lot the game set aside for you is free; B asks whether
// to keep looking or move in later (you stay on that lot).
static void stStarterHouse(int li,int style);   // storylot.h: the lot's own furnished house on the live lot li (beds for the household)
static int nbMoveInAt(int li){   // A on lot li while moving in: 1 = bought, moved in, and the live lot is there now
    const NbLot*L=&nbT.lot[li];
    if(L->kind!=LKIND_RES){ toast("A PUBLIC PLACE  PICK A HOME LOT"); return 0; }
    if(!nbMoveOk(li)){ toast("SOMEONE LIVES THERE"); return 0; }
    int land=nbMovePrice(li), house=L->slot>=0, build=0, price=land;
    char a[40], b[40]; const char* it[3]; int n=0;
    if(house){ char*e=slCat(a,"MOVE IN  "); nbMoney(e,land); it[n++]=a; }
    else { int st=nbLotStyle(li); char*e=slCat(a,hsNm[st]); e=slCat(e,"  "); nbMoney(e,land+hsCost[st]); it[n++]=a; e=slCat(b,"JUST THE LAND  "); nbMoney(e,land); it[n++]=b; }   // (the lot's own furnished house, or build it yourself)
    it[n++]="NO";
    int c=menu(house?"MOVE IN HERE":"EMPTY LAND",it,n); if(c<0||c==n-1) return 0;
    if(!house&&c==0){ build=1; price=land+hsCost[nbLotStyle(li)]; }
    if(price>simMoney){ toast("NOT ENOUGH SIMOLEONS"); return 0; }
    simMoneyAdd(-(money_t)price); simsSaveNow();   // PAY FIRST and keep it: a power cut now costs money, it never gives the lot away
    int old=nbT.home; nbT.home=(u8)li;
    if(!nbGo(li)){ nbT.home=(u8)old; simMoneyAdd((money_t)price); simsSaveNow(); nbSave(); toast(nbErr); return 0; }
    if(!house){ nbTemplate(li); if(build) stStarterHouse(li,nbLotStyle(li)); }   // (empty land is bare when you get it: nothing left over from before)
    nbSave(); nbMovedIn=1; if(sgPid) sgSave();   // (a new player's save file is made only now, when the home is bought)
    toast("WELCOME HOME"); return 1;
}
// ---------- TRAFFIC (SimCity style): little cars drive the roads while the map is zoomed in. Hardware sprites, so the map is never drawn again for them.
// They turn at junctions, stop at STOP signs, wait at TRAFFIC LIGHTS for their side's green, and turn back at ROAD CONES.
#define NB_CARS 12
typedef struct { u8 x,y,f,wait,col; s8 dx,dy; } NbCar;
static NbCar nbCar[NB_CARS]; static int nbCarN;
#define NBCAR_TILE 1016
static int nbRdAt(int x,int y){ return x>=0&&y>=0&&x<NB_W&&y<NB_H&&NB_RD(NB_GR(nbT.cell[y][x])); }
static int nbRoadOk(int x,int y){ if(x<0||y<0||x>=NB_W||y>=NB_H) return 0; u8 c=nbT.cell[y][x];
    if(NB_RD(NB_GR(c))) return NB_DC(c)!=DC_CONE;
    return NB_GR(c)==NT_PLAZA&&NB_DC(c)==DC_LAMP&&((nbRdAt(x-1,y)&&nbRdAt(x+1,y))||(nbRdAt(x,y-1)&&nbRdAt(x,y+1)));   // a street lamp the town put in the road's line: cars drive past it
}
static int nbOwAt(int x,int y){ if(x<0||y<0||x>=NB_W||y>=NB_H) return -1; int d=NB_DC(nbT.cell[y][x]); return NB_ONEWAY(d)?d-DC_OWE:-1; }
static void nbCarTurn(NbCar*c){   // at a cell: on to a road neighbour, never straight back unless it is a dead end; one-way streets only the way their arrows point
    static const s8 CD[4][2]={{1,0},{-1,0},{0,1},{0,-1}}; int ok[4], n=0;
    { int ow=nbOwAt(c->x,c->y); if(ow>=0&&nbRoadOk(c->x+CD[ow][0],c->y+CD[ow][1])){ c->dx=CD[ow][0]; c->dy=CD[ow][1]; return; } }   // on a one-way cell: its way
    for(int i=0;i<4;i++){ if(CD[i][0]==-c->dx&&CD[i][1]==-c->dy&&(c->dx|c->dy)) continue; int tx=c->x+CD[i][0], ty=c->y+CD[i][1]; if(!nbRoadOk(tx,ty)) continue; { int ow=nbOwAt(tx,ty); if(ow>=0&&ow!=i) continue; } ok[n++]=i; }
    if(!n){ int rx=c->x-c->dx, ry=c->y-c->dy, ow=nbOwAt(c->x,c->y), owb=nbOwAt(rx,ry), back=-1; for(int q=0;q<4;q++) if(CD[q][0]==-c->dx&&CD[q][1]==-c->dy) back=q;
        if((c->dx|c->dy)&&(ow>=0||(owb>=0&&owb!=back))){   // a one-way street that ends (the map's edge, a bulldozed block): the car drives off and another comes in somewhere else, never back against the arrows
            int roads=0; for(int y=0;y<NB_H;y++)for(int x=0;x<NB_W;x++) roads+=nbRoadOk(x,y);
            if(roads){ int k=(rnd8()<<8|rnd8())%roads; for(int y=0;y<NB_H&&k>=0;y++)for(int x=0;x<NB_W&&k>=0;x++) if(nbRoadOk(x,y)&&k--==0){ c->x=(u8)x; c->y=(u8)y; }
                c->f=0; c->dx=c->dy=0; c->col=(u8)((c->col+1)&3); if(nbOwAt(c->x,c->y)<0) nbCarTurn(c); else { int o=nbOwAt(c->x,c->y); c->dx=CD[o][0]; c->dy=CD[o][1]; } return; } }
        c->dx=(s8)-c->dx; c->dy=(s8)-c->dy; if(!nbRoadOk(c->x+c->dx,c->y+c->dy)){ c->dx=c->dy=0; } return; }
    int i=ok[(rnd8()*n)>>8];
    if(n>1&&(c->dx|c->dy)&&rnd8()<150){ for(int j=0;j<n;j++) if(CD[ok[j]][0]==c->dx&&CD[ok[j]][1]==c->dy) return; }   // (mostly straight on, where straight on is allowed)
    c->dx=CD[i][0]; c->dy=CD[i][1];
}
static int nbCarBlocked(int i){   // TRAFFIC JAMS: a car does not drive into the one in front of it (same way, next cell or just ahead in this one): queues form at lights and signs
    const NbCar*c=&nbCar[i];
    for(int j=0;j<nbCarN;j++){ if(j==i) continue; const NbCar*o=&nbCar[j]; if(o->dx!=c->dx||o->dy!=c->dy) continue;
        if(o->x==c->x&&o->y==c->y&&o->f>c->f&&o->f-c->f<7) return 1;
        if(o->x==c->x+c->dx&&o->y==c->y+c->dy&&c->f>=9&&o->f+16-c->f<7) return 1; }
    return 0;
}
static void nbCarsInit(void){
    // a little car seen along the "\" diagonal: body 1, window 2, tyres 3 (4 bits a pixel, low nibble first)
    static const char* const art[8]={"........","..1111..",".122211.","11111111","11211211",".1111111","..3..3..","........"};
    volatile u16*t=(volatile u16*)(0x06014000+(NBCAR_TILE-512)*32);
    for(int y=0;y<8;y++)for(int x=0;x<8;x+=4){ u16 v=0; for(int q=0;q<4;q++){ char ch=art[y][x+q]; int c=ch=='1'?1:ch=='2'?2:ch=='3'?3:0; v|=(u16)(c<<(4*q)); } t[y*2+x/4]=v; }
    static const u16 body[4]={RGB(28,5,5),RGB(6,12,28),RGB(29,25,4),RGB(26,26,27)};
    for(int b=0;b<4;b++){ volatile u16*pl=(volatile u16*)0x05000200+(12+b)*16; pl[1]=body[b]; pl[2]=RGB(20,26,31); pl[3]=RGB(3,3,5); }
    int roads=0; for(int y=0;y<NB_H;y++)for(int x=0;x<NB_W;x++) if(nbRoadOk(x,y)) roads++;
    nbCarN=roads/8; if(nbCarN>NB_CARS) nbCarN=NB_CARS;
    for(int i=0;i<nbCarN;i++){ NbCar*c=&nbCar[i]; int k=(rnd8()<<8|rnd8())%roads;
        for(int y=0;y<NB_H&&k>=0;y++)for(int x=0;x<NB_W&&k>=0;x++) if(nbRoadOk(x,y)&&k--==0){ c->x=(u8)x; c->y=(u8)y; }
        c->f=(u8)(rnd8()&15); c->wait=0; c->col=(u8)(i&3); c->dx=c->dy=0; nbCarTurn(c); }
}
static void nbCarsOff(void){ for(int i=0;i<NB_CARS;i++) ((volatile u16*)0x07000000)[(127-i)*4]=0x200; }
static void nbCarsTick(void){   // move them a step and put them on the screen (OAM 127 down)
    int show=nbHw>=4;
    for(int i=0;i<NB_CARS;i++){ volatile u16*o=(volatile u16*)0x07000000+(127-i)*4;
        if(i>=nbCarN){ o[0]=0x200; continue; }
        NbCar*c=&nbCar[i];
        if(c->wait) c->wait--;
        else if((c->dx|c->dy)&&!nbCarBlocked(i)){ c->f=(u8)(c->f+(NB_GR(nbT.cell[c->y][c->x])==NT_AVENUE?2:1)); if(c->f>=16){ c->f=0; c->x=(u8)(c->x+c->dx); c->y=(u8)(c->y+c->dy);   // (avenues are twice as quick)
                if(!nbRoadOk(c->x,c->y)){ c->x=(u8)(c->x-c->dx); c->y=(u8)(c->y-c->dy); c->dx=(s8)-c->dx; c->dy=(s8)-c->dy; }   // (the road was bulldozed under it)
                int d=NB_DC(nbT.cell[c->y][c->x]);
                if(d==DC_STOP) c->wait=24;
                else if(d==DC_SIGNAL){ int ph=(uiTicks>>7)&1; if((c->dx!=0)==(ph!=0)) c->wait=(u8)(128-(uiTicks&127)); }   // red for this direction: wait for the change
                nbCarTurn(c); } }
        else nbCarTurn(c);
        if(!show){ o[0]=0x200; continue; }
        int ax,ay,bx,by; nbPos(c->x,c->y,&ax,&ay); nbPos(c->x+c->dx,c->y+c->dy,&bx,&by);
        int px_=ax+(bx-ax)*c->f/16, py_=ay+nbHh+(by-ay)*c->f/16-6, sx=px_-4;
        if(py_<12||py_>114||sx<-8||sx>=SW){ o[0]=0x200; continue; }
        o[0]=(u16)(py_&255); o[1]=(u16)((sx&511)|((c->dy!=0)?0x1000:0)); o[2]=(u16)(NBCAR_TILE|((12+c->col)<<12));
    }
    if(show&&nbCarN) REG_DISPCNT|=0x1000;
}
static void neighborhoodScreen(void){
    nbBounds();
    armsLotGet();   // armsshop.h: the town gets its arms shop once
    int ccx=nbT.lot[nbT.home].on?nbT.lot[nbT.home].x+nbT.lot[nbT.home].w/2:5, ccy=nbT.lot[nbT.home].on?nbT.lot[nbT.home].y+nbT.lot[nbT.home].h/2:5;
    if(nbMoveMode){ int best=-1, bp=0x7FFFFFFF;   // the cursor starts on the cheapest home lot you can buy
        for(int i=0;i<NB_LOTS;i++) if(nbMoveOk(i)){ int p=nbMovePrice(i)+(nbT.lot[i].slot<0?hsCost[nbLotStyle(i)]:0); if(p<bp){ bp=p; best=i; } }   // (with its house)
        if(best>=0){ ccx=nbT.lot[best].x+nbT.lot[best].w/2; ccy=nbT.lot[best].y+nbT.lot[best].h/2; }
        toast("PICK A HOME  A ON A LOT TO MOVE IN"); }
    int camx=ccx, camy=ccy;   // the zoomed map's centre: the cursor wanders inside a dead zone round it, the map is drawn again (whole) only when it leaves
    int lastTool=-1, selUsed=0, dragLock=0, roadsNew=0, lastDx=1, lastDy=0; nbUndoOk=0;
    int tool=0, sub[5]={0,0,0,1,2}, hold[4]={0}, dirty=1, quit=0, played=0, pcx=ccx, pcy=ccy, step=0, gok=0; u16 prev=keyNow(); KRep nrp[4]={{0,0},{0,0},{0,0},{0,0}};   // pcx, pcy: the cursor in the last picture; step: the cursor moved (a part redraw does)
    static const u16 dirK[4]={K_RIGHT,K_LEFT,K_UP,K_DOWN};
    nbCarsInit();
    while(!quit){
        u16 k=keyNow(), pr=k&~prev, rel=prev&~k; prev=k;
        int tr[4], fast=0; for(int i=0;i<4;i++){ hold[i]=(k&dirK[i])?hold[i]+1:0; tr[i]=kRepN(&nrp[i],k&dirK[i],pr&dirK[i],10,3); if(kHeld(&nrp[i],k&dirK[i],40)) fast=1; }   // (by the clock: a quick redraw no longer makes the cursor race)   // (a pass is a whole redraw: held, the cursor steps every pass, and two cells after a while)
        if((k&K_A)&&tool>=1&&tool<=3) fast=0;   // (painting: one cell a step, so a stroke has no gaps)
        int ux=tr[0]-tr[1], uy=tr[3]-tr[2]; padTrack(pr); padFour(&ux,&uy);
        if(pr&K_SEL) selUsed=0;
        if((k&K_SEL)&&(ux||uy)){ if(tool==4){ int w=nbNlW+ux, h=nbNlH-uy; if(w>=3&&w<=10) nbNlW=(u8)w; if(h>=3&&h<=10) nbNlH=(u8)h; dirty=1; }   // NEW LOT: SELECT + LEFT / RIGHT the width, UP / DOWN the depth
            else if(uy){ nbBrush=uy<0?1:0; toast(nbBrush?"BRUSH 3 X 3":"BRUSH 1 X 1"); dirty=1; } selUsed=1; ux=uy=0; }   // SELECT + UP / DOWN: a bigger or smaller brush
        if((k&K_SEL)&&(pr&K_B)){ selUsed=1; pr&=(u16)~K_B; if(nbUndoOk){ for(int y=0;y<NB_H;y++)for(int x=0;x<NB_W;x++) nbT.cell[y][x]=nbUndo[y][x]; nbUndoOk=0; nbCarsInit(); toast("UNDONE"); played=1; dirty=1; } else toast("NOTHING TO UNDO"); }   // SELECT + B: undo the last stroke
        if(!(k&K_A)) dragLock=0;
        if((rel&K_A)&&roadsNew){ roadsNew=0; nbCarsInit(); }   // (the stroke is done: the traffic finds its way on the new roads)
        if(ux||uy){ int dx=ux+uy, dy=uy-ux; dx=(dx>0)-(dx<0); dy=(dy>0)-(dy<0);
            if((k&K_A)&&tool==2){ if(!dragLock) dragLock=dx?1:2; if(dragLock==1) dy=0; else dx=0; if(!dx&&!dy) goto nbNoMove; }   // ROADS: a held A draws in a straight line (the first way you move)
            if(dx||dy){ lastDx=dx; lastDy=dy; }
            ccx+=dx<<fast; ccy+=dy<<fast;   // screen-relative, like the room builder
            if(ccx<0)ccx=0;
            if(ccy<0)ccy=0;
            if(ccx>=NB_W)ccx=NB_W-1;
            if(ccy>=NB_H)ccy=NB_H-1;
            step=1;
            { int hw=nbCamHw(); if(hw){ int ox=((ccx-ccy)-(camx-camy))*hw, oy=((ccx+ccy)-(camx+camy))*(hw/2);   // the cursor's offset from the middle of the screen, in pixels
                if(ox<-72||ox>72||oy<-28||oy>32){ camx=ccx; camy=ccy; dirty=1; } } } }   // (out of the dead zone: the map follows, centred on the cursor again)
        nbNoMove:;
        if(!nbMoveMode&&(pr&K_R)){ tool=(tool+1)%5; dirty=1; } if(!nbMoveMode&&(pr&K_L)){ tool=(tool+4)%5; dirty=1; }   // (moving in: the lots only)
        if(tool!=lastTool){ lastTool=tool; menuStemBase=tool?0xB0C0u+(u32)tool*977u:0x7A11u; musStemPick(menuStemBase); }   // THE MUSIC follows the tool: every tool has its own mix of the menu song's layers
        if((rel&K_SEL)&&!selUsed){ int n=tool==1?NT_ROAD:tool==2?4:tool==3?DC_N:tool==4?6:1; do sub[tool]=(sub[tool]+1)%n; while(tool==3&&NB_ONEWAY(sub[3])); if(tool==4){ nbNlW=nbSizes[sub[4]][0]; nbNlH=nbSizes[sub[4]][1]; } dirty=1; }   // SELECT on its own (let go without UP / DOWN / B): the next kind
        int gw=nbNlW, gh=nbNlH;
        // Only the New Lot tool consumes the cached fit. Moving, editing,
        // entering the tool or confirming invalidates/rechecks it; the town
        // menu and nearest-site jump below explicitly refresh it as well.
        // Traffic, blinking and idle redraws do not change occupancy.
        if(tool!=4) gok=0;
        else if(dirty||step||(pr&K_A)) gok=nbFree(ccx,ccy,gw,gh,-1);
        int paintR=0;
        if((k&K_A)&&(tool==1||tool==2||tool==3)&&(pr&K_A||ux||uy)){   // painting: hold A and move
            if(pr&K_A){ for(int y=0;y<NB_H;y++)for(int x=0;x<NB_W;x++) nbUndo[y][x]=nbT.cell[y][x]; nbUndoOk=1; }   // (a new stroke: what it changes can be undone)
            int bs=(tool==2&&sub[2]!=3)?0:nbBrush;   // (roads are drawn a cell wide; paint, decor and the bulldozer take the brush)
            if(!bs&&nbAt(ccx,ccy)>=0){ if(pr&K_A) toast("THAT IS A LOT"); }
            else for(int jy=-bs;jy<=bs;jy++)for(int jx=-bs;jx<=bs;jx++){ int x=ccx+jx, y=ccy+jy; if(x<0||y<0||x>=NB_W||y>=NB_H||nbAt(x,y)>=0) continue;
                u8*c=&nbT.cell[y][x];
                if(tool==1) *c=(u8)((*c&~7)|sub[1]);
                else if(tool==2){ static const u8 rk[4]={NT_ROAD,NT_AVENUE,NT_ROAD,NT_GRASS};   // ROADS: road, avenue, one way (an arrow the way you draw), bulldoze
                    if(sub[2]==2){ static const s8 od[4][2]={{1,0},{-1,0},{0,1},{0,-1}}; int o=0; for(int q=0;q<4;q++) if(od[q][0]==lastDx&&od[q][1]==lastDy) o=q;
                        *c=(u8)(NT_ROAD|((DC_OWE+o)<<3));
                        if(ux||uy){ int px_=x-lastDx, py_=y-lastDy; if(px_>=0&&py_>=0&&px_<NB_W&&py_<NB_H&&NB_RD(NB_GR(nbT.cell[py_][px_]))&&nbAt(px_,py_)<0) nbT.cell[py_][px_]=(u8)(NB_GR(nbT.cell[py_][px_])|((DC_OWE+o)<<3)); } }   // (the cell you came from points the same way)
                    else *c=rk[sub[2]]; }
                else *c=(u8)((*c&7)|(sub[3]<<3));
                { int d=NB_DC(*c); if(NB_GR(*c)==NT_WATER&&d!=DC_LAMP&&d!=DC_FOUNTAIN&&d) *c&=7; else if(NB_RD(NB_GR(*c))&&d&&!NB_ROADDC(d)) *c&=7; else if(!NB_RD(NB_GR(*c))&&NB_ONEWAY(d)) *c&=7; }   // (a road keeps its lights, signs, cones and arrows)
                played=1; }
            if(tool==2) roadsNew=1;
            paintR=bs+1;   // (only the cells round the cursor are drawn again: the whole town took a third of a second a step)
        }
        if(pr&K_B){ if(tool){ tool=0; dirty=1; }
            else if(nbMoveMode){ static const char* const it[2]={"KEEP LOOKING","GIVE UP  NOT SAVED"}; if(menu("YOU HAVE NOT MOVED IN",it,2)==1){ nbMoveCancel=1; quit=1; } prev=keyNow(); dirty=1; }
            else quit=1; }
        if(pr&K_A){
            if(tool==0&&nbMoveMode){ int li=nbAt(ccx,ccy);   // MOVE IN: buy the lot and live there
                if(li<0) toast("PICK A LOT"); else if(nbMoveInAt(li)){ nbMoveMode=0; nbPlaying=1; lifeMode(0); nbPlaying=0; if(gToMenu){ nbSave(); return; } menuMusSync(); }
                prev=keyNow(); dirty=1; }
            else if(tool==0){ int li=nbAt(ccx,ccy); if(li>=0){ if(nbLotMenu(li)){ nbSave(); return; } }
                         else { tool=4; gok=nbFree(ccx,ccy,gw,gh,-1); } prev=keyNow(); dirty=1; }
            else if(tool==4){
                if(!gok){
                    gok=nbNearFree(&ccx,&ccy,gw,gh);
                    if(gok){ camx=ccx; camy=ccy; toast("THE NEAREST SPACE"); }
                    else toast("NO ROOM LEFT  GROW THE TOWN IN THE MENU");
                }else if(nbNewLot(ccx,ccy,gw,gh)) tool=0;
                prev=keyNow(); dirty=1;
            }
        }
        if(!nbMoveMode&&(pr&K_START)){
            nbTownMenu(&quit); prev=keyNow(); dirty=1; played=1;
            if(ccx>=NB_W) ccx=NB_W-1;
            if(ccy>=NB_H) ccy=NB_H-1;
            if(tool==4) gok=nbFree(ccx,ccy,gw,gh,-1);
            camx=ccx; camy=ccy;   // (a new zoom: the map centres on the cursor)
        }
        { static u16 tn; if(tn!=toastN){ tn=toastN; dirty=1; } }   // (a toast covered part of the town: draw it all again)
        if(step&&tool==4) dirty=1;   // (the NEW LOT ghost is a block of cells: all of it. The lots tool and the paint tools only repaint round the cursor, zoomed in too)
        if(dirty){ nbDrawTown(ccx,ccy,camx,camy,tool,gw,gh,gok); nbPanel(ccx,ccy,tool,sub[tool],gok); present(); dirty=0; step=0; pcx=ccx; pcy=ccy; }
        else if(step||paintR||(uiTicks&15)==0){   // a cursor step on the lots, or the lot outline's blink: only round the old and the new spot (the whole town took a third of a second)
            int bx0=SW, by0=SH, bx1=0, by1=0;
            #define NBBOX(X0,Y0,X1,Y1) { if((X0)<bx0) bx0=(X0); if((Y0)<by0) by0=(Y0); if((X1)>bx1) bx1=(X1); if((Y1)>by1) by1=(Y1); }
            for(int q=0;q<2;q++){ int x=q?ccx:pcx, y=q?ccy:pcy, sx, sy; nbPos(x,y,&sx,&sy); NBBOX(sx-nbHw-2,sy-2,sx+nbHw+3,sy+2*nbHh+3);
                if(paintR) NBBOX(sx-(paintR+1)*nbHw-16,sy-paintR*2*nbHh-28*nbK,sx+(paintR+1)*nbHw+16,sy+(paintR+1)*2*nbHh+4);   // (the painted cells, their neighbours' lane marks, and anything standing on them)
                int li=nbAt(x,y); if(li>=0){ const NbLot*L=&nbT.lot[li]; int ax,ay,bx,by,dx,dy,ex,ey; nbPos(L->x,L->y,&ax,&ay); nbPos(L->x+L->w,L->y,&bx,&by); nbPos(L->x,L->y+L->h,&dx,&dy); nbPos(L->x+L->w,L->y+L->h,&ex,&ey);
                    NBBOX(dx-2,ay-2,bx+3,ey+3); } }   // (its outline lights up)
            #undef NBBOX
            if(by0<12) by0=12; if(by1>122) by1=122; if(bx0<0) bx0=0; if(bx1>SW) bx1=SW;
            if(bx0<bx1&&by0<by1){ clipSet(bx0,by0,bx1,by1); nbPart=1; nbDrawTown(ccx,ccy,camx,camy,tool,gw,gh,gok); nbPart=0; clipAll(); }
            int pan=step&&nbAt(ccx,ccy)!=nbAt(pcx,pcy);   // the panel tells about the lot under the cursor: drawn again only when that lot changes
            if(pan) nbPanel(ccx,ccy,tool,sub[tool],gok);
            if(zoomShow&&!zoomKeep) zoomOff();
            if(bx0<bx1&&by0<by1) edCopyRows(bx0,by0,bx1,by1);
            if(pan){ edCopyRows(0,0,SW,12); edCopyRows(0,122,SW,SH); }
            vsyncUi(); step=0; pcx=ccx; pcy=ccy; }
        else vsync();
        nbCarsTick(); uiTicks++; menuMusTick();
    }
    nbCarsOff(); REG_DISPCNT&=(u16)~0x1000; menuStemBase=0; musStemPick(0);   // (back out: the whole song again)
    if(played) nbSave();
    while((~REG_KEYINPUT)&0x3FF) vsync();
}
// ---------- CHOOSE A NEIGHBORHOOD (the screen before the town: one thumbnail per town, made new from a style) ----------
static void nbThumbOwners(const Town*t,int sum,s8 owners[2][NB_WMAX]){
    // A projected pixel row samples at most two world diagonals. Fill those
    // from back to front so the lowest visible lot index still wins overlaps.
    for(int x=0;x<NB_WMAX;x++) owners[0][x]=owners[1][x]=-1;
    for(int i=NB_LOTS-1;i>=0;i--){
        const NbLot*L=&t->lot[i];
        if(!L->on||!L->w||!L->h||lnLot(L)) continue;
        for(int d=0;d<2;d++){
            int line=sum-d, lo=line-L->y-L->h+1, hi=line-L->y;
            if(lo<L->x) lo=L->x;
            if(hi>=L->x+L->w) hi=L->x+L->w-1;
            if(hi>=NB_WMAX) hi=NB_WMAX-1;
            for(int x=lo;x<=hi;x++) owners[d][x]=(s8)i;
        }
    }
}
static u16 nbThumbCol(const Town*t,int cx,int cy,int i){
    if(i>=0){ const NbLot*L=&t->lot[i];
        int mx=cx-L->x, my=cy-L->y, mid=mx>=L->w/2-1&&mx<=L->w/2&&my>=L->h/2-1&&my<=L->h/2;
        if(L->kind==LKIND_COMM) return mid?RGB(12,12,14):RGB(19,19,18);
        if(mid&&(L->slot>=0||((t->NB_ACT&1)&&t->cur==i))) return RGB(22,6,5);   // a house: its roof
        return mid&&L->slot<0?RGB(29,29,29):t->season==3?RGB(28,29,31):RGB(11,22,8); }
    u8 c=t->cell[cy][cx]; int g=NB_GR(c), d=NB_DC(c);
    if(d==DC_TREE||d==DC_PINE||d==DC_BUSH) return t->season==2?RGB(22,12,4):t->season==3?RGB(24,25,27):RGB(4,13,4);
    switch(g){ case NT_ROAD: return RGB(7,7,8); case NT_AVENUE: return RGB(5,5,6); case NT_WATER: return t->season==3?RGB(22,26,30):RGB(6,13,25); case NT_SAND: return RGB(27,24,15);
        case NT_DIRT: return RGB(16,11,6); case NT_PLAZA: return RGB(19,19,18);
        default: { static const u16 gs[4]={RGB(10,21,8),RGB(8,18,5),RGB(17,16,6),RGB(27,28,30)}; return gs[t->season&3]; } }
}
static void nbThumb(const Town*t,int x0,int y0,int w,int h){   // the whole town, iso, w x h pixels
    rect(x0,y0,w,h,RGB(4,6,12));
    // Keep scratch local: t can itself be nbScr.t. No writes to that union.
    if(w<=0||h<=0) return;
    s8 owners[2][NB_WMAX]; int last=-1;
    // Exact quotient/remainder scan: C signed division truncates toward zero.
    // Compute the projection increments once instead of dividing at every pixel.
    int span=4*(int)t->w, xstep=span/w, xrem=span%w, ystep=span/h, yrem=span%h;
    int Y2=0, yf=0;
    for(int py=0;py<h;py++){
        int sum=Y2/2;
        if(sum!=last){ nbThumbOwners(t,sum,owners); last=sum; }
        int xf=0, xx=-2*(int)t->w;
        for(int px_=0;px_<w;px_++){
            int X2=xx+(xx<0&&xf!=0);
            xx+=xstep; xf+=xrem; if(xf>=w){ xf-=w; xx++; }
            int cx=(X2+Y2)/4, cy=(Y2-X2)/4; if(X2+Y2<0||Y2-X2<0||cx>=t->w||cy>=t->h) continue;
            // floor(a/4)+floor(b/4) differs from floor((a+b)/4)
            // by at most one for nonnegative numerators a,b.
            px(x0+px_,y0+py,nbThumbCol(t,cx,cy,owners[sum-cx-cy][cx]));
        }
        Y2+=ystep; yf+=yrem; if(yf>=h){ yf-=h; Y2++; }
    }
}
static int nbSwitch(int s){   // make the town in slot s the one you live in (your lot there becomes the live room). 1 = done
    if(nbTS==s&&(nbT.NB_ACT&1)) return 1;
    if(nbLoad()){ if(nbT.cur<NB_LOTS&&nbT.lot[nbT.cur].on){ box(60,64,120,24); text(76,72,"PACKING UP...",WHITE,1); present();
            ldShow("PACKING UP YOUR LOT",0,3);
            int e=nbStore(); if(e){ nbErr=e==SLE_NOROOM?"NO FREE SLOTS FOR YOUR LOT":slErrMsg(e); ldEnd(); return 0; } }
        nbT.NB_ACT&=(u8)~1; nbSave(); }
    if(!nbRead(s,&nbT)){ nbErr="THAT TOWN IS DAMAGED"; nbLoad(); ldEnd(); return 0; }
    nbTS=s; int want=nbT.cur<NB_LOTS&&nbT.lot[nbT.cur].on?nbT.cur:nbT.home; nbT.cur=255; nbT.NB_ACT|=1;
    if(!nbGo(want)){ nbSave(); ldEnd(); return 0; }
    return 1;
}
static int nbFirstTowns(int*l){   // the towns saved (their slots into l). The first time: three towns to start with (one on a 32 KB SRAM chip)
    int n=nbTownList(l,SLOT_MAX);
    if(!n){
        nbGenStart(NS_SUBURB,nsTown[NS_SUBURB]); nbT.cur=0; nbT.NB_ACT|=1; nbTS=-1; nbSave();   // (the room you have is YOUR PLACE in BOREVILLE: a starter town, 32 x 32 with homes to pick from)
        if(SLOT_N>=26){ int keep=nbTS; for(int st=NS_DESERT;st<=NS_LAKE;st++){ nbGenStart(st,nsTown[st]); nbTS=-1; nbSave(); } nbTS=keep; }
        n=nbTownList(l,SLOT_MAX);
    }
    return n;
}
static int nbResetLot(void){ if(!nbOk||nbT.cur>=NB_LOTS||!nbT.lot[nbT.cur].on) return 0; nbTemplate(nbT.cur); return 1; }   // the room builder's RESET on a lot
static void nbBoot(void){ nbOk=nbLoad(); nbBounds(); }
