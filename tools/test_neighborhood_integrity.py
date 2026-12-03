#!/usr/bin/env python3
"""Run production GBA neighborhood, cab, and lot editor code under host UBSan."""

import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = {
    name: (ROOT / "source" / f"{name}.{'c' if name == 'main' else 'h'}").read_text()
    for name in ("main", "neighborhood", "travel", "prison", "armsshop",
                 "lunrado", "slots", "households", "venues")
}


def section(src, start, end):
    body = SOURCE[src]
    first = body.index(start)
    return body[first:body.index(end, first)]


def functions(src, *names):
    parts = []
    body = SOURCE[src]
    for name in names:
        match = re.search(rf"^static [^()\n]*\b{name}\([^()\n]*\)\{{", body, re.MULTILINE)
        if not match:
            raise ValueError(f"Missing production function {src}.{name}")
        depth = 1
        for end in range(match.end(), len(body)):
            depth += (body[end] == "{") - (body[end] == "}")
            if not depth:
                parts.append(body[match.start():end + 1])
                break
        else:
            raise ValueError(f"Unclosed production function {src}.{name}")
    return "\n".join(parts) + "\n"


COMMON = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef uint8_t u8;
typedef int8_t s8;
typedef uint16_t u16;
typedef uint32_t u32;
typedef long long money_t;
#define EWRAM_BSS
#define RGB(r,g,b) ((r)|((g)<<5)|((b)<<10))
#define WHITE RGB(31,31,31)
#define GOLD RGB(31,26,4)
#define DIMC RGB(12,12,12)
#define PANEL RGB(2,2,4)
''' + section("neighborhood", "#define NB_WMAX", "static int nbWho") + section(
    "neighborhood", "#define NB_GR", "// ---------- lots"
) + r'''
static u8 nbOk=1;
static int saveCalls, townSaveError;
static Town savedTown;
static int nbSave(void){
    ++saveCalls;
    if(townSaveError) return townSaveError;
    savedTown=nbT;
    return 0;
}
static int nbLives(int);
static int nbFree(int,int,int,int,int);
''' + functions("lunrado", "lnLot") + functions("neighborhood", "nbAt", "nbLotAdd")

PLACEMENT = (
    functions("neighborhood", "nbRoomFor", "nbVenueFit", "nbDistricts", "nbExpand")
    + functions("prison", "prLotGet")
    + functions("armsshop", "armsLotGet")
    + functions("travel", "trvIs", "trvFind", "trvPlace1", "trvPlace")
)
WORLD_FIXTURE = r'''
#define MW 40
#define MH 40
#define MSZ (MW*MH)
#define FLR_N 3
#define NWP 14
#define FL_W0 72
#define FL_COPING 71
#define SLOT_N 8
#define SLOT_NAME 10
#define SFX_CASH 0
enum { SLE_OK=0, SLE_NOROOM=-9, SLE_BAD=-2, SLE_NOSRAM=-8 };
enum { SLK_HOUSE=2, SLK_TOWN };
static u8 nbPlaying, nbEditPass, gToMenu;
static int twKeep, arOn, copSt, copN, copT, arWant, prGo, wDirty, camSnap;
static int edX0, edY0, edX1, edY1;
static char lifeMap[MH][MW+1];
static u8 floorMap[MH][MW], wallMap[MH][MW];
static char upper[FLR_N-1][MSZ];
static u16 bfsQ[MSZ];
static money_t simMoney;
static u8 trvLot;
static char resident[NB_LOTS];
static const struct { const char *nm; u8 lk; unsigned price; } catTab[] = {
    {"BOXWOOD", 1, 100}
};
#define CAT_N (sizeof catTab / sizeof catTab[0])
static const int palPrice[]={120};
static int palIdx(char c){ return c=='Z'?0:-1; }
static int catIdOf(char c,u8 w){ return c=='p'&&w==1?1:0; }
static void flEnsure(void){}
static void flHome(void){}
static void flBlankUpper(void){ memset(upper,'.',sizeof upper); }
static u8 flPlaneAt(int f,int plane,int i){
    if(f) return plane==0?upper[f-1][i]:0;
    return plane==0?lifeMap[i/MW][i%MW]:wallMap[i/MW][i%MW];
}
static void mapSave(void){}
static void mapScan(void){}
static void hhSlotsFree(void){}
static void liveInvalidate(void){}
static void mapGen(void){ abort(); } /* Unused Old Town builder. */
static void lnrBuild(int a,int b,int c,int d){ abort(); }
static void dispBuild(int a,int b,int c,int d){ abort(); }

/* In-memory backing store for physical HOUSE slots, including all fixture map
   planes. Failure injection represents houseSave/houseLoad's validated errors. */
static int slOwner[SLOT_N];
typedef struct {
    u8 ok,kind,span,has,mw,mh;
    u16 len,sum,seq;
    char name[SLOT_NAME+1];
    u8 pid;
} SlInfo;
static SlInfo slI[SLOT_N];
static int nbTS;
static u8 slGood[SLOT_N], svErr;
static struct {
    char tiles[MH][MW+1], above[FLR_N-1][MSZ];
    u8 floor[MH][MW], wall[MH][MW];
} slots[SLOT_N];
static int loads, stores, deletes, valuationCalls, badRead=-1, failNextWrite;
static int lotTypeAtWrite, liveSpan=1, afterEditTownError, townSlotAtDelete, townDestinationAtDelete;
static int blockedHouseRetirement=-1;
static void slScan(void){
    for(int i=0;i<SLOT_N;i++) slGood[i]=slOwner[i]==i && i!=badRead;
}
static const char *slErrMsg(int e){ return e==SLE_NOROOM?"NOT ENOUGH FREE SLOTS":"BAD SAVE"; }
static void slDelete(int slot){
    assert(slot>=0 && slot<SLOT_N);
    if(slot==blockedHouseRetirement){ svErr=1; return; }
    ++deletes;
    townSlotAtDelete=savedTown.lot[0].slot;
    townDestinationAtDelete=savedTown.lot[1].slot;
    for(int i=0;i<slI[slot].span;i++) slOwner[slot+i]=-1;
    slI[slot].kind=slI[slot].span=0;
}
static int houseSave(int slot,const char *name){
    assert(slot>=0 && slot<SLOT_N);
    ++stores;
    if(failNextWrite){ failNextWrite=0; return SLE_BAD; }
    /* The real HOUSE encoder yields a span and returns SLE_NOROOM
       before writes if it hits the end of the chip or another run. */
    if(slot+liveSpan>SLOT_N) return SLE_NOROOM;
    for(int i=0;i<liveSpan;i++)
        if(slOwner[slot+i]>=0 && slOwner[slot+i]!=slot) return SLE_NOROOM;
    assert(nbT.cur<NB_LOTS && nbT.lot[nbT.cur].on);
    lotTypeAtWrite=nbT.lot[nbT.cur].type;
    for(int i=liveSpan;i<slI[slot].span;i++) slOwner[slot+i]=-1;
    for(int i=0;i<liveSpan;i++) slOwner[slot+i]=slot;
    slI[slot].kind=SLK_HOUSE;
    slI[slot].span=liveSpan;
    slI[slot].sum=(unsigned char)lifeMap[10][10];
    ++slI[slot].seq;
    snprintf(slI[slot].name,sizeof slI[slot].name,"%s",name);
    memcpy(slots[slot].tiles,lifeMap,sizeof lifeMap);
    memcpy(slots[slot].floor,floorMap,sizeof floorMap);
    memcpy(slots[slot].wall,wallMap,sizeof wallMap);
    memcpy(slots[slot].above,upper,sizeof upper);
    return SLE_OK;
}
static int houseLoad(int slot){
    assert(slot>=0 && slot<SLOT_N);
    ++loads;
    if(slot==badRead) return SLE_BAD;
    memcpy(lifeMap,slots[slot].tiles,sizeof lifeMap);
    memcpy(floorMap,slots[slot].floor,sizeof floorMap);
    memcpy(wallMap,slots[slot].wall,sizeof wallMap);
    memcpy(upper,slots[slot].above,sizeof upper);
    return SLE_OK;
}

static void box(int x,int y,int w,int h){}
static void text(int x,int y,const char *s,int c,int scale){}
static void present(void){}
static void ldShow(const char *s,int p,int n){}
static void ldEnd(void){}
static const char *lastToast;
static char toastText[80];
static void toast(const char *s){ snprintf(toastText,sizeof toastText,"%s",s); lastToast=toastText; }
static void sfxPlay(int s){}
static void arRestore(void){ abort(); }
static void arLoad(int a){ abort(); }
static void prCancel(void){ abort(); }
static int prIn(void){ return 0; }
static int prShown(void){ return 0; }
static int nbOthersHome(int li){ return 0; }
static int nbCash(money_t *v){ abort(); }
static char *nbMoney(char *d,money_t n){ abort(); }
static void simMoneyAdd(money_t n){ abort(); }
static void simsSaveNow(void){ abort(); }
static int nbRoofEdit(int li){ abort(); }
static int slEditName(char *s){ abort(); }
static void slRename(int i,const char *s){ abort(); }
static void ceFreshBore(void){ abort(); }
static void creatureEditor(void){ abort(); }
static void menuMusSync(void){}
static void vpFull(void){}
static int nbWho(int li,char *nm){
    if(resident[li]&&nm) strcpy(nm,"THE BORE FAMILY");
    return resident[li];
}
static int nbLives(int li){ return nbWho(li,NULL); }
static int hhLeaveHome(void){ return 1; }
static u16 nbKey(const Town *town){ return 1; }
static int bkFind(u16 key,int li){ assert(li==0); return 0; }
static int bkTake(int slot){ assert(slot==0); return 1; }
static int nbFamOf(const Town *town,int li){ abort(); }
static int hhFams[1];
static int famWho(const int *family){ abort(); }
static void hhFresh(int f,int me){ abort(); }
static int hhNewAt(int li){ abort(); }

static const char *lotAction;
static int menu(const char *title,const char *const *choices,int count){
    const char *want=lotAction;
    if(!strcmp(title,"PLAY THE BORE FAMILY")||!strcmp(title,"TEAR IT ALL DOWN"))
        want="YES";
    if(!strcmp(title,"CALL A CAB  WHERE TO")) want="DEST  SKATE PARK";
    for(int i=0;i<count;i++) if(!strcmp(choices[i],want)) return i;
    fprintf(stderr,"'%s' missing in '%s'\n",want,title);
    abort();
}
static void lifeMode(int ed);
static void mapEditor(void){
    assert(nbEditPass && nbT.cur==0);
    lifeMap[15][15]='a';
    lifeMap[16][16]='k';
    townSaveError=afterEditTownError;
}
'''

WORLD_CASES = r'''
static void resetTown(int width,int height,u8 terrain){
    memset(&nbT,0,sizeof nbT);
    memset(nbT.cell,terrain,sizeof nbT.cell);
    nbT.w=width;
    nbT.h=height;
    nbT.cur=nbT.home=255;
    saveCalls=townSaveError=afterEditTownError=0;
    liveSpan=1;
    blockedHouseRetirement=-1;
    nbTS=3;
    memset(resident,0,sizeof resident);
    for(int i=0;i<SLOT_N;i++) slOwner[i]=-1;
    memset(slI,0,sizeof slI);
    memset(slots,0,sizeof slots);
    memset(lifeMap,'.',sizeof lifeMap);
    memset(floorMap,0,sizeof floorMap);
    memset(wallMap,0,sizeof wallMap);
    flBlankUpper();
    loads=stores=deletes=valuationCalls=0;
    failNextWrite=0;
    badRead=-1;
    trvLot=255;
    prGo=0;
    gToMenu=0;
    lastToast=NULL;
}
static void grass(int x,int y,int width,int height){
    for(int row=y;row<y+height;row++)
        for(int col=x;col<x+width;col++)
            nbT.cell[row][col]=NT_GRASS;
}
static int taco(void){ return trvPlace(CT_TACO); }
typedef struct {
    const char *name;
    int (*place)(void);
    int kind, biggest, smallest;
} Placement;
static const Placement placements[]={
    {"cab-built Taco Bore",taco,CT_TACO,6,4},
    {"automatic prison",prLotGet,CT_PRISON,6,4},
    {"first town-screen arms shop",armsLotGet,CT_ARMS,4,3},
};
static void expectLot(int i,int x,int y,int w,int h,int type){
    assert(i>=0 && i<NB_LOTS);
    const NbLot *lot=&nbT.lot[i];
    assert(lot->on && lot->kind==LKIND_COMM && lot->type==type);
    assert(lot->x==x && lot->y==y && lot->w==w && lot->h==h);
}
static void roads(const Placement *p){
    resetTown(16,16,NT_GRASS);
    for(int y=0;y<6;y++){
        nbT.cell[y][1]=77; /* Road with a traffic light. */
        nbT.cell[y][2]=86; /* Avenue with a stop sign. */
    }
    nbT.cell[0][3]=NT_GRASS|(DC_TREE<<3);
    assert(!nbFree(0,0,p->biggest,p->biggest,-1));
    assert(nbFree(3,0,p->biggest,p->biggest,-1));
    int i=p->place();
    assert(i==0 && saveCalls==1);
    printf("%s chose (%d,%d); decorated road/avenue bytes %u/%u\n",
           p->name,nbT.lot[i].x,nbT.lot[i].y,nbT.cell[0][1],nbT.cell[0][2]);
    expectLot(i,3,0,p->biggest,p->biggest,p->kind);
    for(int y=0;y<6;y++){
        assert(nbT.cell[y][1]==77 && nbT.cell[y][2]==86);
    }
    assert(nbT.cell[0][3]==NT_PLAZA); /* A tree on grass does not prevent building. */
}
static void placement_policy(void){
    for(unsigned j=0;j<sizeof placements/sizeof placements[0];j++){
        const Placement *p=&placements[j];
        resetTown(16,16,NT_WATER);
        nbT.pad[0]=2; /* Blank towns never auto-grow. */
        grass(0,0,p->smallest,p->smallest);
        grass(8,0,p->biggest,p->biggest);
        grass(0,8,p->biggest,p->biggest);
        grass(10,10,p->biggest,p->biggest);
        nbLotAdd(0,"OCCUPIED",8,0,1,1,LKIND_RES,0);
        nbT.home=0;
        nbLotAdd(1,"LUNRADO",0,8,4,4,LKIND_COMM,CT_SPACE);
        assert(p->place()==2);
        expectLot(2,0,8,p->biggest,p->biggest,p->kind);
        assert(nbT.cell[0][0]==NT_GRASS && nbT.cell[0][8]==NT_GRASS);
        assert(nbT.cell[7][0]==NT_WATER && nbT.cell[8][p->biggest]==NT_WATER);
        assert(p->place()==(p->kind==CT_ARMS?-1:2) && saveCalls==1);

        resetTown(16,16,NT_WATER);
        nbT.pad[0]=2;
        grass(16-p->smallest,16-p->smallest,p->smallest,p->smallest);
        assert(p->place()==0);
        expectLot(0,16-p->smallest,16-p->smallest,p->smallest,p->smallest,p->kind);
        assert(nbT.cell[15][15]==NT_PLAZA && nbT.cell[15][16]==NT_WATER);

        resetTown(16,16,NT_WATER);
        nbT.pad[0]=2;
        assert(p->place()==-1);
        assert(nbT.cell[0][0]==NT_WATER && nbAt(0,0)==-1);
        assert(saveCalls==(p->kind==CT_ARMS));
        if(p->kind==CT_ARMS){
            grass(0,0,4,4);
            assert(p->place()==-1 && saveCalls==1);
        }

        resetTown(16,16,NT_WATER);
        nbT.pad[0]=2;
        for(int i=0;i<NB_LOTS;i++) nbLotAdd(i,"HOUSE",i%16,i/16,1,1,LKIND_RES,0);
        nbT.home=0;
        nbT.cur=1;
        nbT.lot[2].slot=0;
        resident[3]=1;
        assert(p->place()==4 && saveCalls==1);
        expectLot(4,4,0,1,1,p->kind);
        for(int i=0;i<4;i++) assert(nbT.lot[i].kind==LKIND_RES);
        assert(nbT.cell[0][4]==NT_WATER);
    }
    resetTown(16,16,NT_WATER);
    assert(taco()>=0 && nbT.w==24 && nbT.h==24);
    assert(nbT.cell[15][15]==NT_WATER);
    puts("Placement size preference, row order, limits, hidden lots, fallback and growth passed");
}

enum { CAB, STAY, FAIL_CAB, INVALID_INDEX, INACTIVE_LOT, BAD_ACTIVE_SLOT, DANGLING_DEST };
static int scenario;
static void lifeMode(int ed){
    assert(nbPlaying && !ed && nbT.cur==0 && lifeMap[10][10]=='A');
    if(scenario==CAB||scenario==FAIL_CAB||scenario==DANGLING_DEST){
        trvMenu();
        assert(prGo==3 && trvLot==1);
        int transfer=prGo; prGo=0;
        if(scenario==CAB){
            assert(prTransfer(transfer));
            assert(nbT.cur==1 && lifeMap[10][10]=='B' && slots[0].tiles[10][10]=='A');
        }else if(scenario==DANGLING_DEST){
            assert(prTransfer(transfer));
            printf("Dangling destination transfer loaded %d HOUSE records, origin slot %d, destination slot %d, tile %c\n",
                   loads,nbT.lot[0].slot,nbT.lot[1].slot,lifeMap[10][10]);
            assert(nbT.cur==1 && loads==0 && nbT.lot[0].slot==0 && nbT.lot[1].slot==-1);
            assert(lifeMap[30][19]=='P' && slots[0].tiles[10][10]=='A');
        }else{
            failNextWrite=1;
            assert(!prTransfer(transfer));
            assert(nbT.cur==0 && lifeMap[10][10]=='A' && !loads);
        }
    }else if(scenario==INVALID_INDEX) nbT.cur=255;
    else if(scenario==INACTIVE_LOT) nbT.cur=2;
    lifeMap[10][10]='C';
    upper[0][90]='Z';
    townSaveError=afterEditTownError;
    /* Pause -> Town leaves gToMenu clear and returns to nbLotMenu. */
}
static void attachHouse(int lot,int slot){
    nbT.lot[lot].slot=slot;
    slOwner[slot]=slot;
    slI[slot].kind=SLK_HOUSE;
    slI[slot].span=1;
    memset(slots[slot].tiles,'.',sizeof slots[slot].tiles);
    memset(slots[slot].above,'.',sizeof slots[slot].above);
}
static void visits(int household,int travelCase){
    resetTown(24,24,NT_GRASS);
    nbT.home=2; nbT.cur=0;
    nbLotAdd(0,"ORIGIN",0,0,6,6,household?LKIND_RES:LKIND_COMM,CT_SKATE);
    nbLotAdd(1,"DEST",8,0,6,6,LKIND_COMM,CT_SKATE);
    resident[0]=household;
    attachHouse(0,0);
    attachHouse(1,1);
    slots[0].tiles[10][10]='a';
    slots[1].tiles[10][10]='B';
    lifeMap[10][10]='A';
    lotAction=household?"PLAY THE BORE FAMILY":"VISIT";
    scenario=travelCase;
    if(scenario==BAD_ACTIVE_SLOT) nbT.lot[0].slot=127;
    assert(nbLotMenu(0)==0);
    printf("%s, scenario %d, active %u, saved origin/destination %c/%c, valuations %d\n",
           lotAction,scenario,nbT.cur,slots[0].tiles[10][10],slots[1].tiles[10][10],valuationCalls);
    if(scenario==CAB){
        assert(slots[0].tiles[10][10]=='A' && slots[1].tiles[10][10]=='C');
        assert(nbT.cur==1 && loads==1 && stores==2 && valuationCalls==2);
        assert(savedTown.cur==1 && savedTown.lot[0].slot==0 && savedTown.lot[1].slot==1);
        assert(slots[0].above[0][90]=='.' && slots[1].above[0][90]=='Z');
        assert(nbT.lot[0].floors==1 && nbT.lot[1].floors==2);
    }else if(scenario==STAY||scenario==FAIL_CAB){
        assert(nbT.cur==0 && !loads);
        assert(stores==(scenario==STAY?1:2) && valuationCalls==stores);
        assert(slots[0].tiles[10][10]=='C' && slots[1].tiles[10][10]=='B');
    }else if(scenario==BAD_ACTIVE_SLOT){
        assert(nbT.cur==0 && stores==1 && !loads && valuationCalls==1);
        assert(slots[0].tiles[10][10]=='a' && slots[1].tiles[10][10]=='B');
        assert(nbT.lot[0].slot==2 && slots[2].tiles[10][10]=='C');
    }else{
        assert(!stores && !loads && !valuationCalls);
        assert(slots[0].tiles[10][10]=='a' && slots[1].tiles[10][10]=='B');
    }
    assert(!deletes && nbT.lot[1].slot==1);
    if(scenario!=BAD_ACTIVE_SLOT) assert(nbT.lot[0].slot==0);
}
static void build(void){
    resetTown(24,24,NT_GRASS);
    nbT.cur=0;
    nbLotAdd(0,"PARK",0,0,6,6,LKIND_COMM,CT_PARK);
    attachHouse(0,0);
    lotAction="BUILD";
    assert(nbLotMenu(0)==0);
    assert(!nbEditPass && nbT.lot[0].type==CT_BOTH);
    assert(stores==1 && valuationCalls==1 && lotTypeAtWrite==CT_BOTH);
    assert(slots[0].tiles[15][15]=='a' && slots[0].tiles[16][16]=='k');
    puts("Build kept flag synchronization and stored the live room once");
}

enum { VALID_FULL, VALID_SMALL, CORRUPT, ABSENT, BAD_SLOT, WRONG_KIND, RESET };
static void venue(int kind){
    resetTown(24,24,NT_GRASS);
    int w=kind==VALID_FULL||kind==RESET?8:4, h=w==8?5:4;
    nbLotAdd(0,"TACO BORE",0,0,w,h,LKIND_COMM,CT_TACO);
    if(kind!=ABSENT){
        attachHouse(0,1);
        slots[1].tiles[9][12]='Z'; /* Handmade planter away from the back-left bush. */
        slots[1].floor[9][12]=6;
        slots[1].wall[9][12]=13;
        slots[1].above[1][50]='Y';
    }
    if(kind==CORRUPT) badRead=1;
    if(kind==BAD_SLOT) nbT.lot[0].slot=127;
    if(kind==WRONG_KIND) slI[1].kind=SLK_TOWN;
    assert(nbGo(0));
    printf("venue case %d, loads %d, deletes %d, lot %dx%d, slot %d, tile '%c'\n",
           kind,loads,deletes,nbT.lot[0].w,nbT.lot[0].h,nbT.lot[0].slot,lifeMap[9][12]);
    if(kind==VALID_FULL||kind==VALID_SMALL||kind==RESET){
        assert(loads==1 && !deletes && !stores && !valuationCalls);
        expectLot(0,0,0,w,h,CT_TACO);
        assert(nbT.cur==0 && nbT.lot[0].slot==1);
        assert(lifeMap[(40-h*4)/2][(40-w*4)/2]!='p');
        assert(lifeMap[9][12]=='Z' && floorMap[9][12]==6 && wallMap[9][12]==13);
        assert(upper[1][50]=='Y');
        assert(edX1-edX0+1==w*4 && edY1-edY0+1==h*4);
    }else{
        assert(loads==(kind==CORRUPT) && !deletes);
        assert(nbT.lot[0].slot==-1 && nbT.cur==0);
        expectLot(0,0,0,8,5,CT_TACO);
        assert(lifeMap[28][19]=='P' && lifeMap[10][4]=='p' && upper[1][50]=='.');
    }
    if(kind==RESET){
        assert(nbResetLot());
        assert(nbT.lot[0].slot==1 && !deletes && lifeMap[10][4]=='p' && upper[1][50]=='.');
        lotAction="BULLDOZE";
        assert(nbLotMenu(0)==0);
        assert(deletes==1 && nbT.lot[0].slot==-1 && lifeMap[28][19]=='P');
        expectLot(0,0,0,8,5,CT_TACO);
    }
}

static void dangling_destination(void){
    resetTown(24,24,NT_GRASS);
    nbT.cur=0;
    nbLotAdd(0,"ORIGIN",0,0,6,6,LKIND_COMM,CT_SKATE);
    nbLotAdd(1,"DEST",8,0,6,6,LKIND_COMM,CT_SKATE);
    nbT.lot[1].slot=0; /* Its blueprint HOUSE was deleted; run 0 is free. */
    lifeMap[10][10]='A';
    lotAction="VISIT";
    scenario=DANGLING_DEST;
    assert(nbLotMenu(0)==0);
    assert(nbT.lot[0].slot==0 && nbT.lot[1].slot==1);
    assert(slots[0].tiles[10][10]=='A' && slots[1].tiles[10][10]=='C');
    assert(savedTown.lot[0].slot==0 && savedTown.lot[1].slot==1);
    puts("Destination generated when departure reused its dangling slot, then saved separately");
}
static void expansion_hole(void){
    resetTown(16,16,NT_WATER);
    nbLotAdd(1,"SAVED PARK",1,1,4,4,LKIND_COMM,CT_PARK);
    nbLotAdd(2,"LIVE SKATE",8,8,4,4,LKIND_COMM,CT_SKATE);
    nbT.home=1;
    nbT.cur=2;
    attachHouse(1,1);
    attachHouse(2,2);
    slots[2].tiles[10][10]='A';
    nbT.lot[2].floors=2;
    nbT.lot[2].value=1037;
    nbT.roof[2][0]=0x21;
    nbT.roof[2][1]=9;
    u8 lotsBefore[2*sizeof(NbLot)], roofsBefore[10];
    memcpy(lotsBefore,&nbT.lot[1],sizeof lotsBefore);
    memcpy(roofsBefore,&nbT.roof[1],sizeof roofsBefore);
    assert(taco()>=0 && nbT.w==24 && nbT.h==24);
    printf("Expansion hole filled=%d, current %d named '%s', HOUSE slot %d\n",
           nbT.lot[0].on,nbT.cur,nbT.lot[2].name,nbT.lot[2].slot);
    assert(!memcmp(lotsBefore,&nbT.lot[1],sizeof lotsBefore));
    assert(!memcmp(roofsBefore,&nbT.roof[1],sizeof roofsBefore));
    assert(nbT.lot[0].on && nbT.home==1 && nbT.cur==2);
    assert(savedTown.lot[2].slot==2 && slots[2].tiles[10][10]=='A');
}
static void occupy(int start,int span,int kind){
    for(int i=start;i<start+span;i++) slOwner[i]=start;
    slI[start].kind=kind;
    slI[start].span=span;
}
static void save_capacity(int mode){
    resetTown(24,24,NT_GRASS);
    nbT.cur=0;
    nbLotAdd(0,"ORIGIN",0,0,6,6,LKIND_COMM,CT_SKATE);
    nbLotAdd(1,"DEST",8,0,6,6,LKIND_COMM,CT_SKATE);
    attachHouse(0,0);
    occupy(0,3,SLK_HOUSE);
    occupy(3,1,SLK_TOWN);
    slots[0].tiles[10][10]='a';
    lifeMap[10][10]='A';
    liveSpan=4;
    assert(nbSave()==SLE_OK);
    if(mode==0){
        occupy(5,1,SLK_TOWN);
        occupy(7,1,SLK_TOWN);
    }
    if(mode==1) occupy(4,4,SLK_HOUSE);
    if(mode==3) townSaveError=SLE_NOROOM;
    if(mode==4||mode>=6) townSaveError=SLE_NOSRAM;
    if(mode==5) nbT.lot[1].slot=4; /* A deleted HOUSE points at the only relocation run. */
    assert(trvGo(1));
    int code=prGo; prGo=0;
    int moved=prTransfer(code);
    printf("Capacity case %d, moved %d, active %u, origin slot %d, old owner %d, deletes %d\n",
           mode,moved,nbT.cur,nbT.lot[0].slot,slOwner[0],deletes);
    if(mode==2||mode==5){
        assert(moved && nbT.cur==1 && nbT.lot[0].slot==4);
        assert(savedTown.lot[0].slot==4 && slots[4].tiles[10][10]=='A');
        assert(slOwner[0]<0 && slOwner[4]==4 && slOwner[7]==4 && deletes==1);
        assert(townSlotAtDelete==4); /* The durable reference moved before retirement. */
        if(mode==5){
            printf("Destination field at old HOUSE retirement was %d\n",townDestinationAtDelete);
            assert(townDestinationAtDelete==-1 && nbT.lot[1].slot==-1 && !loads);
        }
    }else{
        assert(!moved && nbT.cur==0 && lifeMap[10][10]=='A');
        assert(nbT.lot[0].slot==0 && savedTown.lot[0].slot==0);
        assert(slOwner[0]==0 && slOwner[2]==0 && slots[0].tiles[10][10]=='a');
        if(mode<4) assert(deletes==(mode==3) && (mode!=3 || slOwner[4]<0));
        if(mode==4||mode>=6){
            townSaveError=0;
            lifeMap[10][10]='R';
            if(mode==6){
                slDelete(4); /* Simulate replacing a staged HOUSE via Blueprint. */
                occupy(4,4,SLK_HOUSE);
                slI[4].sum=12345;
                slots[4].tiles[10][10]='X';
            }
            if(mode==7){
                nbLotAdd(2,"UNRELATED",0,8,6,6,LKIND_COMM,CT_SKATE);
                nbT.cur=2;
                nbT.lot[2].slot=0; /* A different lot with a stale ref. */
            }
            if(mode==8) nbTS=7; /* A different selected town in the host boundary. */
            if(mode==9){
                slDelete(0);
                occupy(0,3,SLK_HOUSE);
                slI[0].sum=6789;
                slots[0].tiles[10][10]='X';
            }
            assert(trvGo(1));
            code=prGo; prGo=0;
            int retried=prTransfer(code);
            printf("Retry after town error used the same capacity, moved=%d, replacement tile %c\n",
                   retried,slots[4].tiles[10][10]);
            if(mode==4){
                assert(retried && nbT.cur==1 && nbT.lot[0].slot==4);
                assert(savedTown.lot[0].slot==4 && slots[4].tiles[10][10]=='R' && slOwner[0]<0);
            }else{
                assert(!retried && nbT.cur==(mode==7?2:0));
                assert(slOwner[4]==4 && slots[4].tiles[10][10]==(mode==6?'X':'A'));
                assert(slOwner[0]==0 && slots[0].tiles[10][10]==(mode==9?'X':'a'));
            }
        }
    }
}
static void published_house_reuse(int intervening_lot){
    resetTown(24,24,NT_GRASS);
    nbT.cur=0;
    nbLotAdd(0,"ORIGIN",0,0,6,6,LKIND_COMM,CT_SKATE);
    nbLotAdd(1,"DEST",8,0,6,6,LKIND_COMM,CT_SKATE);
    nbLotAdd(2,"OTHER",0,8,6,6,LKIND_COMM,CT_SKATE);
    attachHouse(0,0);
    occupy(0,3,SLK_HOUSE);
    occupy(3,1,SLK_TOWN);
    slots[0].tiles[10][10]='a';
    lifeMap[10][10]='A';
    liveSpan=4;
    assert(nbSave()==SLE_OK);

    blockedHouseRetirement=0;
    assert(trvGo(1));
    int code=prGo; prGo=0;
    assert(!prTransfer(code));
    assert(nbT.cur==0 && nbT.lot[0].slot==4 && savedTown.lot[0].slot==4);
    assert(slOwner[0]==0 && slots[0].tiles[10][10]=='a');
    assert(slOwner[4]==4 && slots[4].tiles[10][10]=='A');

    blockedHouseRetirement=-1;
    slDelete(4);
    occupy(4,4,SLK_HOUSE);
    slI[4].sum=12345;
    slots[4].tiles[10][10]='X';
    if(intervening_lot){
        nbT.cur=2;
        assert(nbStore()==SLE_NOROOM);
        nbT.cur=0;
    }
    int attempts=stores;
    lotAction="VISIT";
    scenario=STAY;
    lastToast=NULL;
    assert(nbLotMenu(0)==0);
    printf("Post-publication reuse, intervening lot %d, old '%c', replacement '%c', durable ref %d, toast '%s'\n",
           intervening_lot,slots[0].tiles[10][10],slots[4].tiles[10][10],
           savedTown.lot[0].slot,lastToast?lastToast:"none");
    assert(lastToast && !strcmp(lastToast,"BAD SAVE") && stores==attempts);
    assert(slOwner[4]==4 && slI[4].sum==12345 && slots[4].tiles[10][10]=='X');
    assert(slOwner[0]==0 && slots[0].tiles[10][10]=='a');
    assert(nbT.cur==0 && nbT.lot[0].slot==4 && savedTown.lot[0].slot==4);
    assert(lifeMap[10][10]=='C');

    assert(trvGo(1));
    code=prGo; prGo=0;
    assert(!prTransfer(code) && stores==attempts);
    assert(nbT.cur==0 && slots[4].tiles[10][10]=='X');
}
static void return_save_error(int mode){
    resetTown(24,24,NT_GRASS);
    nbT.cur=0;
    nbLotAdd(0,"ORIGIN",0,0,6,6,mode%3==1?LKIND_RES:LKIND_COMM,CT_SKATE);
    attachHouse(0,0);
    slots[0].tiles[10][10]='a';
    lifeMap[10][10]='A';
    assert(nbSave()==SLE_OK);
    lotAction=mode%3==0?"VISIT":mode%3==1?"PLAY THE BORE FAMILY":"BUILD";
    resident[0]=mode%3==1;
    scenario=STAY;
    if(mode<3){
        occupy(0,3,SLK_HOUSE);
        occupy(3,5,SLK_TOWN);
        liveSpan=4;
    }else afterEditTownError=SLE_BAD;
    assert(nbLotMenu(0)==0);
    printf("%s returned with %s save error toast '%s'\n",
           lotAction,mode<3?"house":"town",lastToast?lastToast:"none");
    assert(lastToast && !strcmp(lastToast,mode<3?"NOT ENOUGH FREE SLOTS":"BAD SAVE"));
    assert(nbT.cur==0 && nbT.lot[0].slot==0 && !deletes);
    if(mode<3) assert(slOwner[0]==0 && slOwner[2]==0 && slots[0].tiles[10][10]=='a');
}
int main(int argc,char **argv){
    assert(argc==3);
    setvbuf(stdout,NULL,_IONBF,0);
    int arg=atoi(argv[2]);
    if(!strcmp(argv[1],"roads")) roads(&placements[arg]);
    else if(!strcmp(argv[1],"placement-policy")) placement_policy();
    else if(!strcmp(argv[1],"dangling-destination")) dangling_destination();
    else if(!strcmp(argv[1],"expansion-hole")) expansion_hole();
    else if(!strcmp(argv[1],"save-capacity")) save_capacity(arg);
    else if(!strcmp(argv[1],"published-house-reuse")) published_house_reuse(arg);
    else if(!strcmp(argv[1],"return-save-error")) return_save_error(arg);
    else if(!strcmp(argv[1],"visit")) visits(0,arg);
    else if(!strcmp(argv[1],"household")) visits(1,arg);
    else if(!strcmp(argv[1],"build")) build();
    else if(!strcmp(argv[1],"venue")) venue(arg);
    else abort();
}
'''

SCREEN_FIXTURE = r'''
#define SLOT_NAME 10
#define SW 240
#define SH 160
#define REG_KEYINPUT 0x3ff
enum { K_A=1, K_B=2, K_SEL=4, K_START=8, K_RIGHT=16, K_LEFT=32,
       K_UP=64, K_DOWN=128, K_R=256, K_L=512 };
static u16 REG_DISPCNT, toastN;
static u32 uiTicks, vblN, menuStemBase;
static int nbOx, nbOy, nbHw=4, nbHh=2, nbK=1, nbPart, nbPlaying, gToMenu;
static int zoomShow, zoomKeep;
static int hsCost[1];
static const char *hsNm[]={"HOUSE"};
static money_t simMoney;
static const u16 *keys;
static size_t keyIndex, keyCount;
static int footprintCalls, cellChecks;
static int menuCalls, townMenuCalls, shrinkTown, ghostDraws, ghostOk, ghostX, ghostY;
static int panelFit;
static int movedPreview, movedGhostOk, movedPanelFit;
static const char *lastToast;
static int searchActive, searchX, searchY, outside, duplicate, excluded;
static int lastCandidateX, lastCandidateY, outOfOrder;
static u8 searchSeen[NB_HMAX][NB_WMAX];

static int distance(int x,int y,int originX,int originY){
    int dx=abs(x-originX), dy=abs(y-originY);
    return dx>dy?dx:dy;
}
static void recordCandidate(int x,int y,int w,int h){
    if(!searchActive) return;
    if(x==searchX && y==searchY) ++excluded;
    if(x<0 || y<0 || x+w>NB_W || y+h>NB_H){ ++outside; return; }
    if(searchSeen[y][x]++) ++duplicate;
    if(lastCandidateX>=0){
        int d=distance(x,y,searchX,searchY);
        int lastD=distance(lastCandidateX,lastCandidateY,searchX,searchY);
        if(d<lastD || (d==lastD && (y<lastCandidateY ||
           (y==lastCandidateY && x<lastCandidateX)))) ++outOfOrder;
    }
    lastCandidateX=x;
    lastCandidateY=y;
}

static int nbLives(int i){ return 0; }
static int nbWho(int i,char *s){ return 0; }
static int nbOthersHome(int i){ return 0; }
static int hgStyleFor(int seed,int area){ abort(); }
static int nbMoveInAt(int i){ abort(); }
static void lifeMode(int ed){ abort(); }
static int nbLotMenu(int i){ abort(); }
static void nbBounds(void){}
static void menuMusSync(void){}
static void nbCarsInit(void){}
static void nbCarsOff(void){}
static void nbCarsTick(void){}
static void musStemPick(u32 stem){}
static void menuMusTick(void){}
static void padTrack(u16 pr){}
static void padFour(int *ux,int *uy){}
static void rect(int x,int y,int w,int h,int color){}
static void text(int x,int y,const char *s,int color,int scale){
    if(y==145){
        if(strstr(s,"IT FITS HERE")) panelFit=1;
        if(strstr(s,"NO ROOM HERE")) panelFit=-1;
    }
}
static void present(void){
    if(movedPreview==1){
        movedGhostOk=ghostOk;
        movedPanelFit=panelFit;
        movedPreview=2;
    }
}
static int tw(const char *s,int scale){ return strlen(s)*scale; }
static char *simCatMoney(char *d,money_t n,int commas){ return d+sprintf(d,"%lld",n); }
static void toast(const char *s){ lastToast=s; ++toastN; }
static void nbTownMenu(int *quit){
    assert(shrinkTown && NB_W==24 && NB_H==24);
    assert(lastToast && !strcmp(lastToast,"THE NEAREST SPACE"));
    ++townMenuCalls;
    /* Selecting SHRINK THE TOWN calls nbShrink and saves a town eight cells
       smaller on each axis. The test's only lot is wholly inside that area. */
    nbT.w=nbT.h=16;
    nbSave();
    toast("NOW 16 X 16");
}
static void clipSet(int a,int b,int c,int d){}
static void clipAll(void){}
static void edCopyRows(int a,int b,int c,int d){}
static void zoomOff(void){}
static void vsync(void){ ++vblN; }
static void vsyncUi(void){ vsync(); }
static u16 keyNow(void){ assert(keyIndex<keyCount); return keys[keyIndex++]; }
static int menu(const char *title,const char *const *it,int n){
    assert(!strcmp(title,"WHAT GOES HERE") && !strcmp(it[0],"HOME LOT"));
    ++menuCalls;
    return 0;
}
static void nbDrawTown(int x,int y,int cx,int cy,int tool,int w,int h,int ok){
    if(tool!=4) return;
    assert(w==nbNlW && h==nbNlH);
    if(!movedPreview && ghostDraws && (x!=ghostX || y!=ghostY)){
        movedPreview=1;
        panelFit=0;
    }
    ++ghostDraws;
    ghostOk=ok;
    ghostX=x;
    ghostY=y;
}
'''

SCREEN_CASES = r'''
static void setup(const u16 *script,size_t length,int size,u8 terrain){
    keys=script;
    keyCount=length;
    nbT.w=nbT.h=16;
    nbT.home=47; /* Inactive lot; the cursor starts at (5,5). */
    nbT.pad[1]=1; /* Arms setup already happened; measure the input loop. */
    nbNlW=nbNlH=size;
    memset(nbT.cell,terrain,sizeof nbT.cell);
}
static void idle(void){
    static const u16 script[]={0,0,0,K_R,0,0,K_R,0,0,K_R,0,0,K_B,0,K_B};
    setup(script,sizeof script/sizeof script[0],10,NT_GRASS);
    neighborhoodScreen();
    printf("%u non-New-Lot passes, %d footprint calls, %d cell checks\n",
           (unsigned)uiTicks,footprintCalls,cellChecks);
    assert(uiTicks==14 && keyIndex==keyCount && !ghostDraws);
    assert(!footprintCalls && !cellChecks);
}
static void idleNewLot(int blocked){
    /* 180 input-loop passes with the same footprint. The panel and every
       blink redraw share the one computed vacancy result. */
    u16 script[184]={0};
    script[1]=K_L; script[181]=K_B; script[183]=K_B;
    setup(script,sizeof script/sizeof script[0],10,NT_GRASS);
    if(blocked) nbT.cell[5][5]=NT_WATER|(DC_LAMP<<3);
    neighborhoodScreen();
    printf("Stationary New Lot: %u passes, %d footprint calls, %d cell checks\n",
           (unsigned)uiTicks,footprintCalls,cellChecks);
    assert(keyIndex==keyCount && ghostDraws>1 && ghostOk==!blocked);
    assert(panelFit==(blocked?-1:1));
    assert(footprintCalls==1 && cellChecks==(blocked?1:100));
    assert(!menuCalls && !saveCalls && !nbT.lot[0].on);
}
static void resizePreview(void){
    static const u16 script[]={0,K_L,0,K_SEL|K_RIGHT,0,K_B,0,K_B};
    setup(script,sizeof script/sizeof script[0],4,NT_GRASS);
    nbT.cell[5][9]=NT_WATER;
    neighborhoodScreen();
    assert(nbNlW==5 && nbNlH==4);
    assert(ghostOk==0 && panelFit==-1 && footprintCalls==2);
    assert(!menuCalls && !saveCalls && !nbT.lot[0].on);
    puts("Resize invalidated the cached fit and shared the blocked result");
}
static void preview(int blocked,int shortcut){
    /* A enters from Lots (and re-reads the keys), or L changes directly to
       New Lot. */
    static const u16 byA[]={0,K_A,K_A,0,K_B,0,K_B};
    static const u16 byL[]={0,K_L,0,K_B,0,K_B};
    const u16 *script=shortcut?byA:byL;
    size_t length=shortcut?sizeof byA/sizeof byA[0]:sizeof byL/sizeof byL[0];
    setup(script,length,4,NT_GRASS);
    if(blocked) nbT.cell[5][5]=77;
    neighborhoodScreen();
    printf("New Lot preview via %s, blocked=%d, ghost=%d, %d calls\n",
           shortcut?"A":"L",blocked,ghostOk,footprintCalls);
    assert(ghostDraws && ghostOk==!blocked && ghostX==5 && ghostY==5);
    assert(panelFit==(blocked?-1:1));
    assert(footprintCalls==1 && !menuCalls && !saveCalls);
    assert(!nbT.lot[0].on);
}
static void confirm(int blocked){
    static const u16 script[]={0,K_L,0,K_A,K_A,0,K_B,0,K_B};
    setup(script,sizeof script/sizeof script[0],4,blocked?NT_WATER:NT_GRASS);
    if(blocked) nbT.cell[5][5]=86;
    neighborhoodScreen();
    assert(ghostDraws && footprintCalls>0);
    if(blocked){
        assert(!menuCalls && !saveCalls && !nbT.lot[0].on);
        assert(nbT.cell[5][5]==86);
        assert(!strcmp(lastToast,"NO ROOM LEFT  GROW THE TOWN IN THE MENU"));
    }else{
        assert(menuCalls==1 && saveCalls==1);
        assert(nbT.lot[0].on && nbT.lot[0].x==5 && nbT.lot[0].y==5);
        assert(nbT.lot[0].w==4 && nbT.lot[0].h==4);
    }
    printf("New Lot confirm on %s site passed\n",blocked?"blocked":"clear");
}
static void nearest(void){
    static const u16 script[]={0,K_L,0,K_A,K_A,0,K_A,K_A,0,K_B};
    setup(script,sizeof script/sizeof script[0],4,NT_GRASS);
    nbT.cell[5][5]=77;
    neighborhoodScreen();
    assert(ghostX==6 && ghostY==4 && panelFit==1);
    assert(menuCalls==1 && saveCalls==1 && nbT.cell[5][5]==77);
    assert(nbT.lot[0].on && nbT.lot[0].x==6 && nbT.lot[0].y==4);
    assert(nbT.lot[0].w==4 && nbT.lot[0].h==4);
    puts("First confirmation found the nearest legal rectangle, second placed it");
}
static void nearestPreview(void){
    static const u16 script[]={0,K_L,0,K_A,K_A,0,K_B,0,K_B};
    setup(script,sizeof script/sizeof script[0],4,NT_GRASS);
    nbT.cell[5][5]=77;
    Town before;
    memcpy(&before,&nbT,sizeof before);
    neighborhoodScreen();
    printf("First destination frame (%d,%d): ghost=%d, panel=%d, menus=%d, saves=%d\n",
           ghostX,ghostY,movedGhostOk,movedPanelFit,menuCalls,saveCalls);
    assert(movedPreview==2 && ghostX==6 && ghostY==4);
    assert(movedGhostOk==1 && movedPanelFit==1);
    assert(!menuCalls && !saveCalls && memcmp(&before,&nbT,sizeof before)==0);
}
static void nearestShrink(void){
    static const u16 script[]={0,K_DOWN,0,K_DOWN,0,K_DOWN,0,K_DOWN,0,K_DOWN,0,K_DOWN,0,
        K_L,0,K_A|K_START,K_A|K_START,K_A|K_START,K_A|K_START,0,K_B,0,K_B};
    setup(script,sizeof script/sizeof script[0],4,NT_GRASS);
    nbT.w=nbT.h=24;
    nbT.cur=nbT.home;
    nbT.lot[nbT.home]=(NbLot){.on=1,.x=12,.y=12,.w=4,.h=4,.slot=-1,.name="HOME"};
    nbT.cell[23][23]=NT_ROAD;
    shrinkTown=1;
    neighborhoodScreen();
    printf("First post-shrink frame (%d,%d): ghost=%d, panel=%d, town menus=%d, lot menus=%d\n",
           ghostX,ghostY,movedGhostOk,movedPanelFit,townMenuCalls,menuCalls);
    assert(movedPreview==2 && ghostX==15 && ghostY==15);
    assert(movedGhostOk==0 && movedPanelFit==-1);
    assert(townMenuCalls==1 && !menuCalls && !nbT.lot[0].on);
    assert(saveCalls==2 && savedTown.w==16 && savedTown.h==16);
}

/* Scan every fitting origin in row order, retaining the first minimum.
   Check terrain and rectangle overlap independently of nbFree and nbAt. */
static int oracleFits(int x,int y,int w,int h){
    for(int row=y;row<y+h;row++) for(int col=x;col<x+w;col++){
        int ground=nbT.cell[row][col]&7;
        if(ground==NT_WATER || ground==NT_ROAD || ground==NT_AVENUE) return 0;
    }
    for(int i=0;i<NB_LOTS;i++){
        const NbLot *lot=&nbT.lot[i];
        if(lot->on && lot->w && lot->h && !lnLot(lot) && x<lot->x+lot->w && x+w>lot->x &&
           y<lot->y+lot->h && y+h>lot->y) return 0;
    }
    return 1;
}
static void checkSearch(int ox,int oy,int w,int h,int expectedX,int expectedY,int report){
    int bestX=ox, bestY=oy, bestDistance=NB_WMAX+NB_HMAX;
    for(int y=0;y+h<=NB_H;y++) for(int x=0;x+w<=NB_W;x++){
        int d=distance(x,y,ox,oy);
        if(d && d<bestDistance && oracleFits(x,y,w,h)){
            bestX=x;
            bestY=y;
            bestDistance=d;
        }
    }
    int found=bestX!=ox || bestY!=oy;
    if(expectedX>=0) assert(bestX==expectedX && bestY==expectedY);
    int expectedCalls=0;
    for(int y=0;y+h<=NB_H;y++) for(int x=0;x+w<=NB_W;x++){
        int d=distance(x,y,ox,oy);
        if(d && (d<bestDistance || (d==bestDistance &&
           (y<bestY || (y==bestY && x<=bestX))))) ++expectedCalls;
    }

    footprintCalls=cellChecks=outside=duplicate=excluded=outOfOrder=0;
    lastCandidateX=-1;
    memset(searchSeen,0,sizeof searchSeen);
    searchX=ox;
    searchY=oy;
    searchActive=1;
    int x=ox, y=oy;
    int result=nbNearFree(&x,&y,w,h);
    searchActive=0;
    if(report || result!=found || x!=bestX || y!=bestY ||
       outside || duplicate || excluded || outOfOrder || footprintCalls!=expectedCalls){
        printf("%dx%d town, %dx%d plot from (%d,%d): %d at (%d,%d), oracle %d at (%d,%d)\n",
               NB_W,NB_H,w,h,ox,oy,result,x,y,found,bestX,bestY);
        printf("%d vacancy calls (%d out of bounds, %d duplicate, %d excluded, %d out of order), "
               "%d expected, %d cell checks\n",
               footprintCalls,outside,duplicate,excluded,outOfOrder,expectedCalls,cellChecks);
    }
    assert(result==found && x==bestX && y==bestY);
    assert(!outside && !duplicate && !excluded && !outOfOrder && footprintCalls==expectedCalls);
}
static void fillPlot(int x,int y,int w,int h,u8 terrain){
    for(int row=y;row<y+h;row++) memset(&nbT.cell[row][x],terrain,w);
}
static void nearestEdges(void){
    nbT.w=24;
    nbT.h=32;
    checkSearch(10,12,4,7,9,11,0); /* Row then column ties, excluding the origin. */
    checkSearch(0,0,10,3,1,0,0);
    checkSearch(23,31,4,7,17,25,0);
    checkSearch(0,31,3,10,0,22,0);
    checkSearch(23,0,10,3,14,0,0);
    puts("Nearest matches the oracle at all four edges and on row/column ties");
}
static void nearestTerrain(void){
    nbT.w=nbT.h=16;
    memset(nbT.cell,NT_WATER,sizeof nbT.cell);
    fillPlot(3,3,3,4,NT_DIRT);
    fillPlot(9,3,3,4,NT_SAND);
    fillPlot(3,8,3,4,NT_PLAZA);
    fillPlot(9,8,3,4,NT_GRASS|(DC_TREE<<3));
    nbT.cell[6][5]=NT_ROAD|(DC_OWE<<3);
    nbT.cell[11][5]=NT_AVENUE|(DC_LAMP<<3);
    nbT.lot[47]=(NbLot){.on=1,.x=11,.y=4,.w=3,.h=3};
    nbT.lot[0]=(NbLot){.on=1,.x=9,.y=8,.w=3,.h=4,.kind=LKIND_COMM,.type=CT_SPACE,.name="LUNRADO"};
    checkSearch(6,6,3,4,9,8,0);
    puts("Nearest preserves roads, water and lot 47 and accepts decorated land");
}
static void nearestWork(int late){
    nbT.w=nbT.h=64;
    memset(nbT.cell,NT_WATER,sizeof nbT.cell);
    if(late) fillPlot(54,54,10,10,NT_GRASS);
    checkSearch(0,0,10,10,late?54:0,late?54:0,1);
}
int main(int argc,char **argv){
    assert(argc==3);
    setvbuf(stdout,NULL,_IONBF,0);
    int arg=atoi(argv[2]);
    if(!strcmp(argv[1],"idle")) idle();
    else if(!strcmp(argv[1],"preview")) preview(arg&1,arg&2);
    else if(!strcmp(argv[1],"idle-new-lot")) idleNewLot(arg);
    else if(!strcmp(argv[1],"resize-preview")) resizePreview();
    else if(!strcmp(argv[1],"confirm")) confirm(arg);
    else if(!strcmp(argv[1],"nearest")) nearest();
    else if(!strcmp(argv[1],"nearest-preview")) nearestPreview();
    else if(!strcmp(argv[1],"nearest-shrink")) nearestShrink();
    else if(!strcmp(argv[1],"nearest-edges")) nearestEdges();
    else if(!strcmp(argv[1],"nearest-terrain")) nearestTerrain();
    else if(!strcmp(argv[1],"nearest-work")) nearestWork(arg);
    else abort();
}
'''


TOWN_IO_FIXTURE = r"""
#define MW 40
#define MH 40
#define SLOT_N 12
#define SLOT_MAX SLOT_N
#define SLOT_SZ 2048
#define SLOT_HDR 32
#define SLOT_NAME 10
#define SLOT_BASE 8192
#define SLOT_DIR 4992
#define SLO(n) (SLOT_BASE+(n)*SLOT_SZ)
#define SLE_OK 0
#define SLE_NOROOM -9
#define SLE_NOSRAM -8
enum { SLK_HOUSE=2, SLK_TOWN, SLK_KING=8 };
static u8 SRAM_BASE[32768];
static u8 slHPid;
static int svErr, damagedSlot=-1, writeReportedError=-1;
static unsigned blockedHeaders;
static u8 *svPtr(u32 addr){ return SRAM_BASE+addr; }
static void svWr(u32 addr,u8 value){
    assert(addr<sizeof SRAM_BASE);
    if(addr>=SLOT_BASE && (addr-SLOT_BASE)%SLOT_SZ<2 && !value &&
       (blockedHeaders & (1u<<((addr-SLOT_BASE)/SLOT_SZ)))){ svErr=1; return; }
    if(damagedSlot>=0 && addr==(u32)SLO(damagedSlot)+SLOT_HDR) value^=1;
    if(writeReportedError>=0 && addr==(u32)SLO(writeReportedError)+SLOT_HDR) svErr=1;
    SRAM_BASE[addr]=value;
}
static void svErase(u32 addr,u32 len){
    assert(addr+len<=sizeof SRAM_BASE);
    memset(SRAM_BASE+addr,255,len);
}
static void svCommit(void){}
"""

TOWN_IO_CASE = r"""
int main(int argc,char **argv){
    setvbuf(stdout,NULL,_IONBF,0);
    memset(SRAM_BASE,255,sizeof SRAM_BASE);
    nbT.w=nbT.h=16;
    nbT.NB_ACT=1;
    assert(nbSave()==SLE_OK && nbTS==0);
    slHeader(1,SLK_HOUSE,1,0,0,0,1,"NEIGHBOR");
    u8 before[2*SLOT_SZ];
    memcpy(before,svPtr(SLO(0)),sizeof before);

    /* A 40 x 40 town needs two slots, and slot 1 prevents in-place growth. */
    nbT.w=nbT.h=40;
    int mode=atoi(argv[2]);
    if(mode){
        blockedHeaders=mode==1?1u:mode==3||mode==6?4u:5u;
        if(mode==6) writeReportedError=2;
        if(mode==3){
            damagedSlot=2;
            slHeader(4,SLK_HOUSE,4,0,0,0,1,"FIXED A");
            slHeader(8,SLK_HOUSE,4,0,0,0,1,"FIXED B");
        }
        int error=nbSave();
        printf("Town header retirement error %d, active slot %d\n",error,nbTS);
        assert(error==SLE_NOSRAM && nbTS==0);
        assert(!memcmp(before,svPtr(SLO(0)),sizeof before));
        svErr=0;
        assert(slVerify(0)==SLE_OK);
        if(mode==2||mode==6){
            assert(nbSave()==SLE_NOSRAM); /* The staged header still cannot be retired. */
            assert(!slInfo(4,&slI[4]));
            assert(nbLoad() && nbTS==0 && nbT.w==16 && nbT.h==16);
        }
        blockedHeaders=0;
        damagedSlot=writeReportedError=-1;
        u8 unrelated[SLOT_SZ];
        if(mode==4||mode==5){
            slDelete(2);
            int head=mode==4?2:1;
            slHeader(head,SLK_TOWN,mode==4?1:2,0,0,0,8,"UNRELATED");
            memcpy(unrelated,svPtr(SLO(head)),SLOT_SZ);
        }else if(mode==7){
            slDelete(0);
            slHeader(0,SLK_HOUSE,1,0,0,0,19,"UNRELATED");
            memcpy(unrelated,svPtr(SLO(0)),SLOT_SZ);
            assert(nbSave()==SLE_NOSRAM && nbTS==0);
            assert(nbLoad() && nbTS==2); /* The verified staged Town is the only surviving Town. */
        }
        nbT.w=nbT.h=40;
        nbT.cell[0][0]=NT_SAND; /* Independently identify the later, successful save. */
        assert(nbSave()==SLE_OK);
        int committed=nbTS;
        memset(&nbT,0,sizeof nbT);
        nbTS=-1;
        assert(nbLoad());
        printf("After retirement retry, committed slot %d, cold active slot %d, terrain %u\n",
               committed,nbTS,nbT.cell[0][0]);
        assert(nbTS==committed && nbT.w==40 && nbT.h==40 && nbT.cell[0][0]==NT_SAND);
        int active=0;
        for(int i=0;i<SLOT_N;i++) if(slGood[i]&&slI[i].kind==SLK_TOWN&&slI[i].len>=(int)sizeof(TownHd)){
            TownHd h;
            if(nbReadHd(i,&h)&&(h.NB_ACT&1)) active++;
        }
        assert(active==1);
        if(mode==4||mode==5||mode==7)
            assert(!memcmp(unrelated,svPtr(SLO(mode==4?2:mode==5?1:0)),SLOT_SZ));
        else assert(!memcmp(before+SLOT_SZ,svPtr(SLO(1)),SLOT_SZ));
        return 0;
    }
    damagedSlot=2;
    assert(nbSave()==SLE_NOSRAM);
    printf("Corrupt relocated town payload, active slot %d, original signature %02x%02x, failed slot occupied %d\n",
           nbTS,svPtr(SLO(0))[0],svPtr(SLO(0))[1],slInfo(2,&slI[2]));
    assert(nbTS==0 && !memcmp(before,svPtr(SLO(0)),sizeof before));
    assert(!slInfo(2,&slI[2]) && !slInfo(3,&slI[3]));
    assert(slVerify(0)==SLE_OK);

    damagedSlot=-1;
    assert(nbSave()==SLE_OK && nbTS==2 && slVerify(2)==SLE_OK);
    assert(!slInfo(0,&slI[0]));
    assert(!memcmp(before+SLOT_SZ,svPtr(SLO(1)),SLOT_SZ));
    slScan();
    assert(slI[2].kind==SLK_TOWN && slI[2].span==2 && slI[2].seq==2);
    Town reloaded;
    assert(nbRead(2,&reloaded) && reloaded.w==40 && reloaded.h==40);
    puts("Verified replacement town committed on retry, old town retired");
}
"""


def build(directory, name, source):
    path = directory / f"{name}.c"
    path.write_text(source)
    binary = path.with_suffix("")
    subprocess.run(
        [os.environ.get("CC", "cc"), "-std=c11", "-O2",
         "-fsanitize=undefined", "-fno-sanitize-recover=undefined", "-Werror=implicit-function-declaration",
         str(path), "-o", str(binary)],
        check=True,
    )
    return binary


def main():
    free = functions("neighborhood", "nbFree")
    venue_sizes = section("neighborhood", "static const u8 nbVDim", "static int nbRoomFor")
    styles = section("neighborhood", "enum { NS_SUBURB", "static const char* const nsNm")
    helpers = functions("slots", "slCat", "slNum", "slNameN")
    recovery_headers = section("neighborhood", "// A failed relocation may leave", "static int nbSave(void);") if (
        "static int nbHeadMatches(" in SOURCE["neighborhood"]
    ) else ""
    house_publication = functions("neighborhood", "nbPublishHouse") if recovery_headers else ""
    town_recovery = functions("neighborhood", "nbRollbackTown", "nbFailedTownMove") if recovery_headers else ""
    # Entry probes count the production area check and the cells it visits.
    # No replacement of the placement rule or input-loop control flow.
    measured_free = free.replace("{", "{ ++footprintCalls; recordCandidate(x,y,w,h);", 1)
    if "int g=NB_GR" in measured_free:
        measured_free = measured_free.replace("int g=NB_GR", "++cellChecks; int g=NB_GR", 1)
    else:
        measured_free = measured_free.replace("int l=nbAt", "++cellChecks; int l=nbAt", 1)
    assert "++cellChecks" in measured_free

    # Include the removed helper when running against the original sources.
    old_heuristic = (
        functions("neighborhood", "nbVenueOld")
        if re.search(r"^static int nbVenueOld\(", SOURCE["neighborhood"], re.MULTILINE)
        else ""
    )
    value = functions("neighborhood", "nbValueLive").replace(
        "{", "{ ++valuationCalls;", 1
    )
    world = (
        COMMON + WORLD_FIXTURE + free + venue_sizes + styles + helpers
        + functions("main", "gBox", "gRoom", "gLine", "gPut", "gFree")
        + section("venues", "typedef struct { u8 ct, wp, fl;", "// ---- the room ----")
        + section("venues", "// ---- the room ----", "// ---- the counter, drawn")
        + functions("prison", "prBlocks", "prisonBuild")
        + functions("armsshop", "armsBuild")
        + functions("neighborhood", "nbRect", "nbBounds", "nbItemValue") + value
        + section("neighborhood", "static const char* nbErr;", "static void prisonBuild")
        + recovery_headers + house_publication
        + functions("neighborhood", "nbTemplate", "nbFlagSync", "nbStore", "nbVenueUp")
        + old_heuristic + functions("neighborhood", "nbGo", "nbResetLot")
        + section("neighborhood", "static const char* const nbStreet", "static int nbFree")
        + PLACEMENT
        + functions("prison", "prTransfer") + functions("travel", "trvGo", "trvHas", "trvMenu")
        + functions("households", "hhPlayAt") + functions("neighborhood", "nbLotMenu")
        + WORLD_CASES
    )
    screen = (
        COMMON + SCREEN_FIXTURE + measured_free + helpers + functions("armsshop", "armsLotGet")
        + section("main", "typedef struct { u32 t0, tl; } KRep;", "static int kRep(")
        + functions("main", "kHeld")
        + section("neighborhood", "static char* nbMoney(", "static int nbFree(int x,int y,int w,int h,int skip);")
        + functions("neighborhood", "nbPos", "nbCamHw", "nbPanel", "nbNearFree", "nbNewLot", "neighborhoodScreen")
        + SCREEN_CASES
    )
    town_io = (
        COMMON.split("static u8 nbOk", 1)[0] + TOWN_IO_FIXTURE
        + section("neighborhood", "static int nbTS", "#define NB_GR")
        + functions("slots", "slSumOf")
        + section("slots", "typedef struct { u8 ok,kind,span", "static int slActive")
        + functions("slots", "slHdrWrite", "slHeader", "slVerify", "slDelete")
        + recovery_headers + functions("neighborhood", "nbTownList")
        + section("neighborhood", "#define NB_PHDR", "static int nbReadHd")
        + functions("neighborhood", "nbReadHd", "nbLoad") + town_recovery
        + functions("neighborhood", "nbSave") + TOWN_IO_CASE
    )
    world_cases = (
        [(f"roads {i}", "roads", i) for i in range(3)]
        + [("placement policy", "placement-policy", 0),
           ("expansion with lot hole", "expansion-hole", 0),
           ("cab with dangling destination", "dangling-destination", 0)]
        + [(f"save capacity {i}", "save-capacity", i) for i in range(10)]
        + [(f"published HOUSE reuse {i}", "published-house-reuse", i) for i in range(2)]
        + [(f"return save error {i}", "return-save-error", i) for i in range(6)]
        + [(f"{action} {scenario}", action, i)
           for action in ("visit", "household")
           for i, scenario in enumerate(
               ("cab", "stay", "failed cab", "invalid index", "inactive lot", "bad active slot"))]
        + [("build", "build", 0)]
        + [(f"venue {scenario}", "venue", i) for i, scenario in enumerate(
            ("full", "small", "corrupt", "absent", "out of range", "wrong kind", "reset"))]
    )
    screen_cases = (
        [("idle non-New-Lot", "idle", 0)]
        + [(f"preview {i}", "preview", i) for i in range(4)]
        + [("idle clear New Lot", "idle-new-lot", 0), ("idle blocked New Lot", "idle-new-lot", 1),
           ("resize invalidates preview", "resize-preview", 0)]
        + [("confirm clear", "confirm", 0), ("confirm blocked", "confirm", 1),
           ("nearest clear", "nearest", 0), ("nearest first preview", "nearest-preview", 0),
           ("nearest then shrink", "nearest-shrink", 0),
           ("nearest edges and ties", "nearest-edges", 0), ("nearest terrain and lot", "nearest-terrain", 0),
           ("nearest all blocked work", "nearest-work", 0), ("nearest late match work", "nearest-work", 1)]
    )
    failed = []
    with tempfile.TemporaryDirectory(prefix="bore-neighborhood-") as temp:
        for name, fixture, cases in (
            ("world", world, world_cases), ("screen", screen, screen_cases),
            ("town_io", town_io, [(f"town {scenario}", "town", i)
                                  for i, scenario in enumerate((
                                      "relocation verification", "retirement retry",
                                      "blocked rollback", "early verification rollback",
                                      "reused rollback head", "reused rollback continuation",
                                      "early sticky-error rollback", "reused previous head",
                                  ))]),
        ):
            binary = build(Path(temp), name, fixture)
            for label, group, case in cases:
                print(f"[{label}]", flush=True)
                result = subprocess.run([str(binary), group, str(case)], check=False)
                if result.returncode:
                    failed.append(label)
    if failed:
        sys.exit("Failed neighborhood cases: " + ", ".join(failed))
    print("GBA neighborhood integrity passed under UBSan")


if __name__ == "__main__":
    main()
