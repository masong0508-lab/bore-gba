#ifndef EP9_LIFE_LINK_H
#define EP9_LIFE_LINK_H
/* Portable policy for the existing household purse and district deliveries.
   Never serialize a purse balance into a travel code or write to flash here. */
#define EP9_MONEY_CAP 999999999999ULL
typedef unsigned long long EpMoney;
static inline int ep9_wallet_delta(EpMoney before,int delta,EpMoney *after){
    *after=before;
    if(before>EP9_MONEY_CAP)return 0;
    if(delta<0){
        EpMoney cost=(EpMoney)(-(long long)delta);
        if(cost>before)return 0;
        *after=before-cost;
    }else{
        EpMoney credit=(unsigned)delta;
        *after=credit>EP9_MONEY_CAP-before?EP9_MONEY_CAP:before+credit;
    }
    return 1;
}
/* The live game owns the save. Set its dirty flag only on an actual
   committed balance change; a failed purchase is a read-only operation. */
static inline int ep9_wallet_commit(volatile EpMoney *balance,volatile unsigned char *dirty,
                                    unsigned char resident,int delta,int *applied){
    *applied=0;
    if(!resident)return 0;
    EpMoney before=*balance,after;
    if(!ep9_wallet_delta(before,delta,&after))return 0;
    if(before!=after){
        *balance=after;*dirty=1;
        *applied=(int)((long long)after-(long long)before);
    }
    return 1;
}
static inline int ep9_money_text(EpMoney cash,char out[13]){
    static const EpMoney place[12]={100000000000ULL,10000000000ULL,1000000000ULL,
        100000000ULL,10000000ULL,1000000ULL,100000ULL,10000ULL,1000ULL,100ULL,10ULL,1ULL};
    int n=0;
    if(cash>EP9_MONEY_CAP)cash=0;
    for(int i=0;i<12;i++){
        unsigned d=0;
        while(cash>=place[i]){cash-=place[i];d++;}
        if(d||n||i==11)out[n++]=(char)('0'+d);
    }
    out[n]=0;return n;
}
/* Rotating routes exclude the dispatch office (4) and never duplicate a
   destination. All routes use actual district doors, not arcade targets. */
typedef struct {unsigned char active,tier,offset,next,length;} EpDelivery;
static inline void ep9_delivery_start(EpDelivery *d,unsigned tier,unsigned seed){
    d->active=1;d->tier=tier>2?2:tier;d->offset=seed%5;d->next=0;d->length=2+d->tier;
}
static inline int ep9_delivery_target(const EpDelivery *d){
    static const unsigned char stops[5]={1,3,0,2,5};
    if(!d->active||d->next>=d->length)return -1;
    return stops[(d->offset+d->next)%5];
}
static inline int ep9_delivery_mark(EpDelivery *d,int stop){
    if(stop<0||stop!=ep9_delivery_target(d))return 0;
    if(++d->next<d->length)return 1;
    d->active=0;return 2;
}
static inline int ep9_delivery_pay(const EpDelivery *d){return 60+40*d->tier;}
#endif
