/* EP6's four original Royal Dispatch commissions, using the native realm
 * and caravan price functions. The receipt is local to one paused visit. */
#ifndef BORE_KINGDISPATCH_H
#define BORE_KINGDISPATCH_H
enum { KA_ORDER_N=4, KA_ORDER_UNITS=10 };
typedef struct {const char*name;u8 first,second,premium;u16 target;} KaOrder;
static const KaOrder kaOrders[KA_ORDER_N]={
    {"ROAD MARKERS",0,1,1,575},
    {"STORM SAILS",2,6,6,2400},
    {"LOOSE MOORINGS",4,5,4,1650},
    {"WINTER LANTERNS",3,7,7,4200}
};
typedef struct {u16 opening[KG_GOODS];int units,paid;} KaReceipt;
enum { KA_ORDER_NEXT, KA_ORDER_EXTRA, KA_ORDER_MATCH, KA_ORDER_PAYOUT,
       KA_ORDER_WAIT, KA_ORDER_SHORT, KA_ORDER_PURSE };
typedef struct {int status,first,second,quote,wait,next,amount;} KaOrderView;
static inline void kaReceiptStart(KaReceipt*r,const KSim*S){
    for(int g=0;g<KG_GOODS;g++)r->opening[g]=S->R->goods[g];
    r->units=r->paid=0;
}
static inline int kaOrderPick(u32 day){
    int at=0,best=64;
    for(int i=0;i<KA_ORDER_N;i++){
        int until=kaPremiumWait(day,kaOrders[i].premium);
        if(until<best){best=until;at=i;}
    }
    return at;
}
static inline KaOrderView kaOrderView(const KSim*S,const KaReceipt*r,int index,long long room){
    const KaOrder*o=&kaOrders[index];KaOrderView v={0};
    int a=o->first,b=o->second;
    v.first=(int)r->opening[a]-S->R->goods[a];
    v.second=(int)r->opening[b]-S->R->goods[b];
    v.quote=kaPay(S,a,10)+kaPay(S,b,10);v.wait=kaPremiumWait(S->R->day,o->premium);
    if(v.first<0||v.second<0||v.first>10||v.second>10||r->units!=v.first+v.second){v.status=KA_ORDER_EXTRA;return v;}
    if(v.first==10&&v.second==10){v.status=r->paid==o->target?KA_ORDER_MATCH:KA_ORDER_PAYOUT;return v;}
    if(v.wait||v.quote!=o->target){v.status=KA_ORDER_WAIT;return v;}
    if(r->opening[a]<10||r->opening[b]<10){
        v.status=KA_ORDER_SHORT;v.next=r->opening[a]<10?a:b;v.amount=10-r->opening[v.next];return v;
    }
    if(room<kaPay(S,a,10-v.first)+kaPay(S,b,10-v.second)){v.status=KA_ORDER_PURSE;return v;}
    v.next=v.first<10?a:b;v.amount=10-(v.first<10?v.first:v.second);
    v.status=KA_ORDER_NEXT;return v;
}
#endif
