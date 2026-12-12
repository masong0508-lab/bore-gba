/* EP6's eight Royal Dispatch commissions, using the native realm
 * and caravan price functions. The receipt is local to one paused visit. */
#ifndef BORE_KINGDISPATCH_H
#define BORE_KINGDISPATCH_H
enum { KA_ORDER_N=8, KA_ORDER_UNITS=10 };
typedef struct {const char*name;u8 first,second,premium;u16 target;} KaOrder;
static const KaOrder kaOrders[KA_ORDER_N]={
    {"ROAD MARKERS",0,1,1,575},
    {"STORM SAILS",2,6,6,2400},
    {"LOOSE MOORINGS",4,5,4,1650},
    {"WINTER LANTERNS",3,7,7,4200},
    {"FERRY REPAIRS",0,4,0,900},
    {"CAMP SUPPLIES",2,0,2,875},
    {"BEACON GLASS",3,1,3,1600},
    {"BRIDGE STONES",5,1,5,1375}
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
    int remaining=kaPay(S,a,10-v.first)+kaPay(S,b,10-v.second);
    if(r->paid+remaining!=o->target){v.status=KA_ORDER_PAYOUT;return v;}
    if(room<remaining){v.status=KA_ORDER_PURSE;return v;}
    v.next=v.first<10?a:b;v.amount=10-(v.first<10?v.first:v.second);
    v.status=KA_ORDER_NEXT;return v;
}
/* A quote is only offered for a viable receipt. The entire remaining
 * commission is rechecked before either good changes hands. This is a
 * regular stockpile sale, not a second mission or reward grant. */
typedef struct {u8 good[2],qty[2];int pay;} KaDispatchBatch;
static inline int kaDispatchQuote(const KSim*S,const KaReceipt*r,int index,long long room,KaDispatchBatch*out){
    if(index<0||index>=KA_ORDER_N)return 0;
    KaOrderView v=kaOrderView(S,r,index,room);
    if(v.status!=KA_ORDER_NEXT)return 0;
    const KaOrder*o=&kaOrders[index];
    KaDispatchBatch q={{o->first,o->second},{(u8)(10-v.first),(u8)(10-v.second)},0};
    for(int i=0;i<2;i++){
        int g=q.good[i],n=q.qty[i];
        if(n>S->R->goods[g]||n>S->made[g])return 0;
        q.pay+=kaPay(S,g,n);
    }
    if(q.pay<=0||q.pay>room||q.pay+r->paid!=o->target)return 0;
    *out=q;return 1;
}
static inline int kaDispatchSell(KSim*S,KaReceipt*r,int index,long long room,const KaDispatchBatch*expected){
    KaDispatchBatch q;
    if(!expected||!kaDispatchQuote(S,r,index,room,&q))return 0;
    if(q.pay!=expected->pay||q.good[0]!=expected->good[0]||q.good[1]!=expected->good[1]||
       q.qty[0]!=expected->qty[0]||q.qty[1]!=expected->qty[1])return 0;
    for(int i=0;i<2;i++){
        int g=q.good[i],n=q.qty[i];
        S->R->goods[g]=(u16)(S->R->goods[g]-n);S->made[g]-=n;r->units+=n;
    }
    r->paid+=q.pay;
    return q.pay;
}
#endif
