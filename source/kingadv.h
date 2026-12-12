// kingadv.h - EP6 THE LAND BOREFORE TIME: THE ADVISOR. PURE C (needs kingdom.h, kingsim.h, kinglog.h and kinghand.h before it; no hardware).
// A realm that stalls does not say why: carriers wait for a storehouse that was never built, a quarry has dug its rock away, the homes are full and nobody new arrives. kaAdvise looks at the running
// simulation (it only reads) and lists what is wrong or what comes next, most important first, as short sentences the GOALS screen (and now and then the text strip) can say.
// Each tip is a kind and two numbers (the building or the good): kaText turns one into at most 40 characters.
#ifndef KINGADV_H
#define KINGADV_H
enum { KAT_STORE, KAT_HOME, KAT_ROAD, KAT_EMPTY, KAT_WAIT, KAT_JOBS, KAT_FULL, KAT_CASTLE, KAT_NOCASTLE, KAT_STOCK, KAT_ASSIGN, KAT_N };
typedef struct { u8 kind; u8 a; u16 b; } KAdv;   // kind; a: a building's number or a good; b: a count
#define KA_MAX 5
// does a road cell touch this building's footprint? (the carriers need one: ksDoor in kinglog.h)
static inline int kaRoaded(const KSim*S,const KBld*b){ int adj[8], n=ksAdj(S,b,adj); for(int i=0;i<n;i++) if(ksIsRoad(S,adj[i])) return 1; return 0; }
// has a gatherer anything left in the actual ksGather footprint (14 x 14, clipped to the map, including the outermost row and column)?
static inline int kaHasResource(const KSim*S,const KBld*b,int res){
    int d=S->dim, cx=b->x+1, cy=b->y+1;
    for(int y=cy-KS_GR;y<=cy+KS_GR+1;y++) for(int x=cx-KS_GR;x<=cx+KS_GR+1;x++){ if(x<0||y<0||x>=d||y>=d) continue; if(S->cells[y*d+x]==res) return 1; }
    return 0;
}
// the tips, most important first; returns how many were written (at most max, never more than KA_MAX)
static inline int kaAdvise(const KSim*S,KAdv*out,int max){
    const KRealm*R=S->R; int n=0; if(max>KA_MAX) max=KA_MAX;
    int homes=0, cap=0, live=0, jobsOpen=0, producers=0, sites=0, castle=-1, built=0;
    for(int i=0;i<R->nB;i++){ const KBld*b=&S->B[i]; const KsType*T=ksT(b->type);
        if(!b->lvl){ sites++; if(T->kind==KK_CASTLE) castle=i; continue; }
        built++; if(T->kind==KK_CASTLE) castle=i;
        if(T->kind==KK_HOME){ homes++; live+=b->work; cap+=T->house; }
        if(T->kind==KK_GATHER||T->kind==KK_PROC){ producers++; if(!b->work) jobsOpen++; } }
    #define TIP(k,aa,bb) do{ if(n<max){ out[n].kind=(u8)(k); out[n].a=(u8)(aa); out[n].b=(u16)(bb); n++; } }while(0)
    if(!S->nStore&&(producers||sites)) TIP(KAT_STORE,0,0);                    // goods are kept in a storehouse: without one the carriers have nowhere to take them
    if(!homes&&built>=2) TIP(KAT_HOME,0,0);                                   // nobody moves in without a home
    for(int i=0;i<R->nB;i++){ const KBld*b=&S->B[i]; const KsType*T=ksT(b->type); if(T->kind==KK_HOME||T->kind==KK_COMFORT) continue; if(!kaRoaded(S,b)){ TIP(KAT_ROAD,b->type,i); break; } }   // a road must touch the door
    for(int i=0;i<R->nB;i++){ const KBld*b=&S->B[i]; const KsType*T=ksT(b->type); if(!b->lvl||T->kind!=KK_GATHER||!T->res) continue; if(!kaHasResource(S,b,T->res)){ TIP(KAT_EMPTY,b->type,i); break; } }   // it has dug or felled its reach bare: move it
    for(int i=0;i<R->nB;i++){ const KBld*b=&S->B[i]; const KsType*T=ksT(b->type); if(!b->lvl||T->kind!=KK_PROC||!b->work) continue;
        if(ksIn(b)<2&&ksHeld(S,T->inG)<2){ TIP(KAT_WAIT,b->type,T->inG); break; } }   // a processor that has nothing to make anything of
    if(jobsOpen){ int held=ksHeldWorker(S); if(held||S->emp<ksStaffLimit(S->pop)) TIP(KAT_ASSIGN,held?(S->hd.k==KHD_BLD?2:1):0,jobsOpen);
        else TIP(KAT_JOBS,0,jobsOpen); }                                    // the free hauler reserve cannot take production jobs
    if(homes&&live>=cap&&S->pop<KS_POPCAP) TIP(KAT_FULL,0,live);              // every home is full: more homes, more Nubbins
    if(castle>=0&&!S->B[castle].lvl){ int g=0, c=0; ksCostType(S,KB_CASTLE,S->B[castle].work,&g,&c); TIP(KAT_CASTLE,g,c); }   // what the castle's lot is waiting for
    else if(castle<0&&built>=8&&S->pop>=12) TIP(KAT_NOCASTLE,0,0);            // time for a castle
    for(int g=0;g<8;g++) if(S->R->goods[g]>=KG_GOODMAX-200){ TIP(KAT_STOCK,g,0); break; }   // the stockpile is at its ceiling: more of it is lost
    #undef TIP
    return n;
}
/* On-demand haul-network snapshot. Match kinglog.h's maximum supported
 * route (254 road steps). Start from every finished storehouse door, so
 * one flood finds the closest usable store for every road and building.
 * This deliberately leaves the simulation's live maps, work counters,
 * reservations and carriers alone. Stack scratch exists only in this
 * paused report; no permanent RAM or player-save fields are added. */
enum { KAN_NOT_NEEDED, KAN_STORE, KAN_NO_STORE, KAN_NO_ROAD, KAN_UNREACHABLE, KAN_CONNECTED };
typedef struct {u16 roads,served;u8 status[KS_MAXB],steps[KS_MAXB];} KaNetwork;
static inline int kaRoadIndex(const KSim*S,int cell){
    int lo=0,hi=S->nN-1;
    while(lo<=hi){int mid=(lo+hi)>>1,v=S->nodeCell[mid];
        if(v==cell)return mid;
        if(v<cell)lo=mid+1;else hi=mid-1;
    }
    return -1;
}
static inline void kaNetworkReport(const KSim*S,KaNetwork*out){
    u8 dist[KS_MAXN];u16 q[KS_MAXN];int head=0,tail=0,stores=0,d=S->dim;
    __builtin_memset(out,0,sizeof *out);__builtin_memset(dist,255,sizeof dist);
    out->roads=(u16)S->nN;
    for(int i=0;i<S->R->nB;i++){
        const KBld*b=&S->B[i];
        if(!b->lvl||ksT(b->type)->kind!=KK_STORE)continue;
        stores++;
        int adj[8],n=ksAdj(S,b,adj);
        for(int j=0;j<n;j++){
            int at=kaRoadIndex(S,adj[j]);
            if(at>=0&&dist[at]==255){dist[at]=0;q[tail++]=(u16)at;}
        }
    }
    while(head<tail){
        int at=q[head++],v=dist[at],cell=S->nodeCell[at],x=cell%d;
        if(v>=254)continue;
        int nb[4]={x+1<d?cell+1:-1,x?cell-1:-1,cell+d,cell-d};
        for(int j=0;j<4;j++){
            if(!ksIsRoad(S,nb[j]))continue;
            int next=kaRoadIndex(S,nb[j]);
            if(next>=0&&dist[next]==255){dist[next]=(u8)(v+1);q[tail++]=(u16)next;}
        }
    }
    out->served=(u16)tail;
    for(int i=0;i<S->R->nB;i++){
        const KBld*b=&S->B[i];int kind=ksT(b->type)->kind;
        if(b->lvl&&(kind==KK_HOME||kind==KK_COMFORT||(kind==KK_CASTLE&&S->R->castle>=KG_CASTLE)))continue;
        int adj[8],n=ksAdj(S,b,adj),best=255,road=0;
        for(int j=0;j<n;j++){
            int at=kaRoadIndex(S,adj[j]);
            if(at>=0){road=1;if(dist[at]<best)best=dist[at];}
        }
        out->steps[i]=(u8)best;
        out->status[i]=(u8)(!road?KAN_NO_ROAD:b->lvl&&kind==KK_STORE?KAN_STORE:
            !stores?KAN_NO_STORE:best==255?KAN_UNREACHABLE:KAN_CONNECTED);
    }
}
// one tip as words (at most 40 characters including the end)
static inline char* kaCat(char*d,const char*s){ while(*s) *d++=*s++; *d=0; return d; }
static inline void kaText(const KSim*S,const KAdv*t,char*b){
    char*e=b;
    switch(t->kind){
    case KAT_STORE:  kaCat(b,"NO STOREHOUSE YET  GOODS NEED A HOME"); break;
    case KAT_HOME:   kaCat(b,"NOBODY LIVES HERE  BUILD A HUT"); break;
    case KAT_ROAD:   e=kaCat(b,"NO ROAD REACHES THE "); e=kaCat(e,khName[KHM_HUT+t->a]); break;
    case KAT_EMPTY:  e=kaCat(b,khName[KHM_HUT+t->a]); kaCat(e," HAS RUN DRY  MOVE IT"); break;
    case KAT_WAIT:   e=kaCat(b,khName[KHM_HUT+t->a]); e=kaCat(e," IS WAITING FOR "); kaCat(e,khGood[t->b<8?t->b:0]); break;
    case KAT_JOBS:   e=khNum(b,t->b); kaCat(e," JOBS GOING BEGGING  BUILD HOMES"); break;
    case KAT_FULL:   kaCat(b,"EVERY HOME IS FULL  BUILD MORE"); break;
    case KAT_CASTLE: e=kaCat(b,"CASTLE IS WAITING FOR "); e=khNum(e,t->b); e=kaCat(e," "); kaCat(e,khGood[t->a<8?t->a:0]); break;
    case KAT_NOCASTLE: kaCat(b,"TIME FOR A CASTLE  YOU EARNED IT"); break;
    case KAT_STOCK:  e=kaCat(b,khGood[t->a<8?t->a:0]); kaCat(e," IS OVERFLOWING  USE SOME"); break;
    case KAT_ASSIGN: kaCat(b,t->a==2?"PUT DOWN YOUR WORKPLACE TO STAFF IT":t->a?"PUT YOUR WORKER AT AN EMPTY JOB":"NUBBIN MODE  A HIRES A FREE WORKER"); break;
    default: b[0]=0; }
    (void)S;
}
#endif
