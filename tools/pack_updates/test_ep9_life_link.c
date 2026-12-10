#include <assert.h>
#include <limits.h>
#include <stdio.h>
#include <string.h>
#include "ep9_life_link.h"
int main(void){
    EpMoney a,b;
    unsigned cases=0, routes=0, drops=0;
    for(a=0;a<=2000;a++)for(int d=-200;d<=200;d++){
        int ok=ep9_wallet_delta(a,d,&b);
        if(d<0&&(EpMoney)(-d)>a)assert(!ok&&a==b);
        else assert(ok&&b==(EpMoney)((long long)a+d));
        cases++;
    }
    for(a=EP9_MONEY_CAP-200;a<=EP9_MONEY_CAP;a++)for(int d=0;d<=200;d++){
        assert(ep9_wallet_delta(a,d,&b));
        assert(b==(a+(unsigned)d>EP9_MONEY_CAP?EP9_MONEY_CAP:a+(unsigned)d));cases++;
    }
    assert(!ep9_wallet_delta(EP9_MONEY_CAP+1,1,&b));
    assert(!ep9_wallet_delta(0,INT_MIN,&b)&&b==0);
    assert(ep9_wallet_delta(EP9_MONEY_CAP,INT_MAX,&b)&&b==EP9_MONEY_CAP);
    struct {EpMoney guard1,balance,guard2; unsigned char flag,other;} live={77,50,88,0,93};
    int applied=99;
    assert(!ep9_wallet_commit(&live.balance,&live.flag,0,60,&applied));
    assert(live.balance==50&&!live.flag&&!applied);
    assert(!ep9_wallet_commit(&live.balance,&live.flag,1,-51,&applied));
    assert(live.balance==50&&!live.flag&&!applied);
    assert(ep9_wallet_commit(&live.balance,&live.flag,1,-50,&applied));
    assert(!live.balance&&live.flag&&applied==-50);
    live.flag=0;
    assert(ep9_wallet_commit(&live.balance,&live.flag,1,60,&applied));
    assert(live.balance==60&&live.flag&&applied==60);
    live.balance=EP9_MONEY_CAP-5;live.flag=0;
    assert(ep9_wallet_commit(&live.balance,&live.flag,1,100,&applied));
    assert(live.balance==EP9_MONEY_CAP&&live.flag&&applied==5);
    live.flag=0;
    assert(ep9_wallet_commit(&live.balance,&live.flag,1,100,&applied));
    assert(live.balance==EP9_MONEY_CAP&&!live.flag&&!applied);
    assert(live.guard1==77&&live.guard2==88&&live.other==93);
    for(unsigned tier=0;tier<3;tier++)for(unsigned seed=0;seed<365;seed++){
        EpDelivery job={0};unsigned seen=0;
        ep9_delivery_start(&job,tier,seed);
        for(unsigned j=0;j<2+tier;j++){
            int target=ep9_delivery_target(&job);
            assert(target>=0&&target<6&&target!=4&&!(seen&(1u<<target)));
            seen|=1u<<target;
            assert(!ep9_delivery_mark(&job,4));
            assert(ep9_delivery_mark(&job,target)==(j+1==job.length?2:1));drops++;
            assert(!ep9_delivery_mark(&job,target));
        }
        assert(!job.active&&ep9_delivery_target(&job)<0);
        assert(!ep9_delivery_mark(&job,5));assert(ep9_delivery_pay(&job)==60+40*(int)tier);
        routes++;
    }
    char actual[13],expected[32];
    unsigned seed=1781;
    for(unsigned i=0;i<10000;i++){
        seed=seed*1664525u+1013904223u;
        a=((EpMoney)seed*UINT_MAX)% (EP9_MONEY_CAP+1);
        snprintf(expected,sizeof expected,"%llu",a);
        assert(ep9_money_text(a,actual)==(int)strlen(expected)&&!strcmp(actual,expected));
    }
    ep9_money_text(EP9_MONEY_CAP,actual);assert(!strcmp(actual,"999999999999"));
    ep9_money_text(0,actual);assert(!strcmp(actual,"0"));
    printf("%u wallet transactions, 10002 balance displays, %u routes and %u drops passed\n",cases,routes,drops);
}
