// EP6: direct staffing, carried-worker reservations, useful advice and bounded hauling work.
#include <stdio.h>
#include <string.h>
#include <stdint.h>
typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32;
#include "../source/kingdom.h"
#include "../source/kingsim.h"
#include "../source/kinglog.h"
#include "../source/kinghand.h"
#include "../source/kingadv.h"
static KRealm R; static KSim S; static KBld B[KS_MAXB]; static u8 cells[128*128];
static int fails;
#define CHECK(c,...) do{ if(!(c)){ fails++; printf("FAIL %d: ",__LINE__); printf(__VA_ARGS__); puts(""); } }while(0)
static void fresh(int tier){
    memset(&R,0,sizeof R); memset(B,0,sizeof B); memset(cells,KT_GRASS,sizeof cells);
    R.tier=(u8)tier; R.genVer=KG_GENVER; R.seed=123; R.rng=7; R.gx=R.gy=KG_NOPOS;
    CHECK(ksInit(&S,&R,B,cells)==KSE_OK,"fresh tier %d",tier);
}
static int put(int type,int x,int y,int built){ int i=ksPlace(&S,type,x,y,built); CHECK(i>=0,"place %d at %d,%d",type,x,y); return i; }
static int active(void){ int n=0; for(int i=0;i<KS_MAXW;i++) n+=S.wk[i].st!=0; return n; }
static int advice(int kind){ KAdv tips[KA_MAX]; int n=kaAdvise(&S,tips,KA_MAX); for(int i=0;i<n;i++) if(tips[i].kind==kind) return 1; return 0; }
static void staffing(void){
    fresh(0); int a=put(KB_WOODCUT,10,10,1), b=put(KB_QUARRY,14,10,1), c=put(KB_SAWMILL,18,10,1);
    int st=put(KB_STORE,22,10,1), site=put(KB_MASON,26,10,0);
    KHand hand={KHM_NUBBIN}; u32 day=R.day;
    int result=khAct(&hand,&S,10,10);
    CHECK(result==KHR_ASSIGN && B[a].work==1 && S.emp==1 && S.hd.k==KHD_NONE,"a free Nubbin can take a job immediately (result %d, employed %d)",result,S.emp);
    result=khAct(&hand,&S,14,10);
    CHECK(result==KHR_ASSIGN && B[b].work==1 && S.emp==2 && S.nWt==2,"a second free Nubbin works while two remain to carry");
    CHECK(khAct(&hand,&S,18,10)==KHR_LASTHAND && !B[c].work,"the final free carriers stay available");
    CHECK(R.day==day && ksCheck(&S)==0,"assignment neither advances time nor changes goods");
    CHECK(khNubbin(&S,st)==KHR_NOBODY && khNubbin(&S,site)==KHR_NOTYET,"storehouses and unfinished sites do not hire");

    // Use explicit old-format worker counts to exercise a transfer across midnight.
    B[a].work=B[b].work=1; B[c].work=0; ksCensus(&S);
    CHECK(khNubbin(&S,a)==KHR_HEAD && S.emp==1 && S.hd.k==KHD_NUB,"lift the first worker");
    CHECK(S.nWt==2,"a carried worker cannot also be dispatched as a carrier (got %d)",S.nWt);
    S.t=KS_DAYT-1; ksStep(&S);
    CHECK(S.emp==1 && !B[a].work && !B[c].work,"the daily job pass reserves the carried worker's vacancy (employed %d)",S.emp);
    result=khNubbin(&S,c);
    CHECK(result==KHR_SETTLE && B[c].work==1 && !B[a].work && S.emp==2 && S.hd.k==KHD_NONE,"the intended new job remains available after midnight (result %d)",result);
    CHECK(ksCheck(&S)==0,"goods remain balanced after a transfer");

    fresh(0); a=put(KB_QUARRY,10,10,1); B[a].work=1; ksCensus(&S);
    CHECK(khNubbin(&S,a)==KHR_HEAD,"pick up before save");
    CHECK(S.nWt==KS_PARTY-1,"one person is in the hand before save");
    CHECK(!ksHoldHome(&S) && S.hd.k==KHD_NONE && S.nWt==KS_PARTY,"save prep releases the reservation and recomputes available carriers");
    // Every producer can be hired; homes, shops and comfort buildings keep their existing rules.
    for(int type=0;type<KS_NTYPES;type++){
        const KsType *t=ksT(type); if(t->kind!=KK_GATHER && t->kind!=KK_PROC) continue;
        fresh(0); a=put(type,10,10,1); result=khNubbin(&S,a);
        CHECK(result==KHR_ASSIGN && B[a].work==1 && S.emp==1 && S.pop==KS_PARTY,"hire building type %d",type);
        CHECK(ksCheck(&S)==0,"type %d ledger",type);
    }
}
static void movingWorkplace(void){
    int moved=0;
    for(int type=0;type<KS_NTYPES;type++){
        const KsType*t=ksT(type); if(t->kind!=KK_GATHER && t->kind!=KK_PROC) continue;
        fresh(0); int a=put(type,10,10,1), b=put(KB_QUARRY,14,10,1);
        put(KB_SAWMILL,18,10,1); B[a].work=B[b].work=1; ksCensus(&S);
        CHECK(khMove(&S,10,10)==KHR_LIFT && S.hd.k==KHD_BLD && S.hd.bw==1,"lift staffed producer %d",type);
        CHECK(ksHeldWorker(&S)==1 && S.emp==1 && S.nWt==2,"the lifted workplace keeps its worker out of the carrier pool immediately (type %d, carriers %d)",type,S.nWt);
        CHECK(ksHoldHome(&S)==1 && S.hd.k==KHD_BLD,"save keeps its existing put-the-building-down requirement");
        KAdv tips[KA_MAX]; int n=kaAdvise(&S,tips,KA_MAX), found=0; char text[64];
        for(int i=0;i<n;i++) if(tips[i].kind==KAT_ASSIGN){
            kaText(&S,&tips[i],text); found=1;
            CHECK(!strcmp(text,"PUT DOWN YOUR WORKPLACE TO STAFF IT") && strlen(text)<40,"workplace transfer advice: %s",text);
        }
        CHECK(found,"workplace transfer guidance exists");
        S.t=KS_DAYT-1; ksStep(&S);
        int open=khBldAt(&S,18,10);
        CHECK(S.emp==1 && S.nWt==2 && !B[open].work,"midnight does not fill the lifted workplace's reservation (type %d, employed %d)",type,S.emp);
        CHECK(khMove(&S,22,10)==KHR_SET && S.hd.k==KHD_NONE,"put the finished workplace down");
        int placed=khBldAt(&S,22,10);
        CHECK(placed>=0 && B[placed].lvl==1 && B[placed].work==1 && S.emp==2 && S.nWt==2 && !ksCheck(&S),"moving producer %d preserves its worker and hauling quota",type);
        moved++;
    }
    fresh(0); int home=put(KB_HUT,10,10,1); B[home].work=4; ksCensus(&S);
    CHECK(khMove(&S,10,10)==KHR_LIFT && S.hd.bw==4 && !ksHeldWorker(&S) && S.pop==4 && S.nWt==4,"carried home residents are not workplace reservations");
    CHECK(khMove(&S,22,10)==KHR_SET && S.pop==8 && S.nWt==8,"carried residents return with their home");
    fresh(0); int site=put(KB_QUARRY,10,10,0); B[site].work=1;
    CHECK(khMove(&S,10,10)==KHR_LIFT && !S.hd.bl && !ksHeldWorker(&S) && S.nWt==4,"unfinished site's saved work byte reserves no worker");
    CHECK(khMove(&S,22,10)==KHR_SET && !B[khBldAt(&S,22,10)].work,"unfinished site is still unstaffed");
    fresh(0); int castle=put(KB_CASTLE,10,10,0); B[castle].work=1;
    CHECK(khMove(&S,10,10)==KHR_KEEP && !ksHeldWorker(&S),"castle lot progress is not a movable worker");
    S.hd=(KHold){.k=KHD_BLD,.bt=KB_CASTLE,.bl=0,.bw=1};
    CHECK(!ksHeldWorker(&S),"even a held castle-lot byte is not counted as a worker");
    printf("Moving workplaces: %d producer types retain staffing across midnight; homes, sites and castle progress excluded\n",moved);
}
static void guidance(void){
    fresh(0); int a=put(KB_QUARRY,10,10,1), b=put(KB_SHEEP,14,10,1), c=put(KB_SAWMILL,18,10,1);
    put(KB_STORE,22,10,1); put(KB_HUT,26,10,1);
    for(int x=10;x<=27;x++) ksRoadSet(&S,x,12,1);
    cells[9*S.dim+10]=KT_ROCK; cells[9*S.dim+14]=KT_MEADOW;
    B[a].work=B[b].work=1; ksCensus(&S);
    CHECK(S.pop==4 && S.emp==2 && !B[c].work,"real staffing quota fixture");
    CHECK(advice(KAT_JOBS),"warn about open jobs at the real quota, with two reserved haulers still free");
    B[b].work=0; ksCensus(&S); CHECK(!advice(KAT_JOBS) && advice(KAT_ASSIGN),"a free recruit gets an assignment tip, not a housing warning");

    // A resource at either outermost gather row/column must agree with actual production.
    int probes=0, before=fails;
    for(int tier=0;tier<KG_TIERS;tier++) for(int edge=0;edge<3;edge++){
        fresh(tier); int d=S.dim, x=edge==0?12:edge==1?2:d-4, y=x;
        int q=put(KB_QUARRY,x,y,1); B[q].work=1; ksCensus(&S);
        for(int dy=-KS_GR-1;dy<=KS_GR+2;dy++) for(int dx=-KS_GR-1;dx<=KS_GR+2;dx++){
            int px=x+1+dx, py=y+1+dy; if(px<0||py<0||px>=d||py>=d) continue;
            int cell=py*d+px; if(cells[cell]&KC_BLD) continue;
            cells[cell]=KT_ROCK; int tip=kaHasResource(&S,&B[q],KT_ROCK);
            ksSetOut(&B[q],0); S.made[G_STONE]=0; ksGather(&S,q); int gathered=ksOut(&B[q]);
            CHECK(tip==gathered,"advisor/production mismatch at tier %d origin %d delta %d,%d (tip %d, gathered %d)",tier,x,dx,dy,tip,gathered);
            cells[cell]=KT_GRASS; probes++;
        }
    }
    printf("Resource advice: %d inner/outer/border probes, %d mismatches\n",probes,fails-before);
}
static void hauling(void){
    fresh(0); put(KB_STORE,4,8,1);
    for(int x=8;x<=40;x+=4) put(KB_HUT,x,8,0);
    for(int x=4;x<=41;x++) ksRoadSet(&S,x,10,1);
    ksGift(&S,G_WOOD,100);
    for(int t=0;t<200 && active()<S.nWt;t++) ksStep(&S);
    CHECK(active()==S.nWt && active()>0,"all permitted haulers have real delivery jobs (%d/%d)",active(),S.nWt);
    u32 match=S.opMatch, search=S.opSearch, delivered=S.delivered;
    // Unchanged af9474d7 code: this fixture spent 42000 opMatch checks and
    // 16200 opSearch probes on these 1000 calls, despite starting no jobs.
    for(int i=0;i<1000;i++) CHECK(ksMatch(&S)==0,"no new jobs without a free carrier");
    printf("Saturated matcher, 1000 calls: %u matching checks, %u route-search probes, delivered %u before recovery\n",S.opMatch-match,S.opSearch-search,delivered);
    CHECK(S.opMatch==match && S.opSearch==search,"a saturated fleet skips futile source/route searches");
    CHECK(ksCheck(&S)==0,"saturated fleet ledger");
    for(int t=0;t<KS_DAYT*8;t++) ksStep(&S);
    int sites=0; for(int i=0;i<R.nB;i++) sites+=!B[i].lvl;
    CHECK(!sites && S.delivered>=27 && S.delivered>delivered,"all nine huts receive three wood after capacity returns (sites %d, delivered %u)",sites,S.delivered);
    CHECK(ksCheck(&S)==0,"recovered fleet ledger");
    // Zero staff availability must not start or reserve work, even when no jobs are active.
    S.nWt=0; match=S.opMatch; search=S.opSearch; CHECK(!ksMatch(&S) && S.opMatch==match && S.opSearch==search,"no matcher work with no available haulers");
}
static void mapOwnership(void){
    fresh(0); int far=put(KB_STORE,4,8,1), near=put(KB_STORE,12,8,1), producer=put(KB_WOODCUT,16,8,1);
    for(int x=4;x<=17;x++) ksRoadSet(&S,x,10,1);
    ksSetOut(&B[producer],1); S.made[G_WOOD]=1;
    // Only the farther store's map is ready; the remaining slots have fresh
    // pending requests. Considering the closer store must not evict the map
    // already selected for this dispatch before its carrier claims that map.
    S.mapB[0]=(u8)far; S.mapReady[0]=0; ksBfs(&S); CHECK(S.mapReady[0],"farther store route ready");
    for(int slot=1;slot<KS_MAPS;slot++){
        int i=put(KB_HUT,4+4*((slot-1)%8),20+4*((slot-1)/8),0);
        S.mapB[slot]=(u8)i; S.mapReady[slot]=0; S.mapUse[slot]=S.t;
    }
    S.mrr=(u32)producer; int jobs=ksMatch(&S);
    CHECK(jobs==1 && active()==1,"the reachable store receives the available load");
    for(int w=0;w<KS_MAXW;w++) if(S.wk[w].st){
        CHECK(S.mapB[S.wk[w].md]==S.wk[w].dst,"carrier owns its chosen destination map (destination %d, map destination %d, closer store %d)",S.wk[w].dst,S.mapB[S.wk[w].md],near);
        printf("Cache contention: carrier destination %d, map destination %d; closer store %d cannot steal the route\n",S.wk[w].dst,S.mapB[S.wk[w].md],near);
    }
    CHECK(ksCheck(&S)==0,"no stale-map dispatch under cache pressure");
    for(int t=0;t<200;t++) ksStep(&S);
    CHECK(S.delivered>=1 && !ksCheck(&S),"the protected store route delivers its load");
}
int main(void){ staffing(); movingWorkplace(); guidance(); hauling(); mapOwnership(); printf("kingwork: %s (%d failures)\n",fails?"FAILED":"PASSED",fails); return fails?1:0; }
