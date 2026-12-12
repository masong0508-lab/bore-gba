/* Verify migration preflight separately from the read-only archive. */
#include <assert.h>
#include <stdio.h>
#include "../source/legacy_household_plan.h"
static void edge(LhHouse*h,int a,int b,int forward,int reverse){
    h->edge[a][b].kin=(uint8_t)forward;h->edge[b][a].kin=(uint8_t)reverse;
}
static void card(LhHouse*h,int i,const LtRecord*r){
    uint8_t bytes[LT_MAX];int n=lt_encode(r,bytes,sizeof bytes);assert(n);
    h->card[i]=lt_get32(bytes+n-4);
}
int main(void){
    LtRecord r[4]={{0}},ordered[4];
    for(int i=0;i<4;i++){
        r[i].first[0]=(char)('A'+i);r[i].stage=i<2?3:i==2?1:2;
    }
    LhHouse h={0};h.count=4;
    for(int i=0;i<4;i++){
        card(&h,i,&r[i]);
        for(int j=0;j<4;j++)if(i!=j){
            h.edge[i][j].daily=(int8_t)(i*20-j*20);
            h.edge[i][j].lifetime=(int8_t)(j*10-i*10);
            h.edge[i][j].flags=(uint8_t)(i+j);
        }
    }
    edge(&h,0,1,3,27);
    edge(&h,0,2,5,10);edge(&h,1,2,7,10);
    edge(&h,0,3,5,10);edge(&h,1,3,7,10);edge(&h,2,3,13,13);
    const int order[]={3,1,0,2};
    for(int i=0;i<4;i++)ordered[i]=r[order[i]];
    LhPlan p={0};LhNativeLinks links={0};uint8_t uid[]={250,8,71,1};
    assert(lhp_stage(&h,ordered,4,4,&p)==LHP_OK&&p.history_only==2);
    assert(p.card_index[0]==2&&p.card_index[1]==1&&p.card_index[2]==3&&p.card_index[3]==0);
    assert(lhp_bind(&h,&p,uid,&links)==LHP_OK);
    assert(links.partner[0]==8&&links.partner[1]==250&&!links.partner[2]);
    for(int i=2;i<4;i++)assert(links.parent[i][0]==250&&links.parent[i][1]==8);
    for(int i=0;i<4;i++)for(int j=0;j<4;j++)assert(links.daily[i][j]==h.edge[i][j].daily);
    LhPlan before=p;LhNativeLinks linkBefore=links;
    assert(lhp_stage(&h,ordered,4,3,&p)==LHP_CAPACITY&&!memcmp(&before,&p,sizeof p));
    assert(lhp_stage(&h,ordered,3,4,&p)==LHP_CARD&&!memcmp(&before,&p,sizeof p));
    ordered[3]=ordered[0];assert(lhp_stage(&h,ordered,4,4,&p)==LHP_CARD);
    ordered[3]=r[2];ordered[3].age++;assert(lhp_stage(&h,ordered,4,4,&p)==LHP_CARD);
    ordered[3]=r[2];
    uid[3]=8;assert(lhp_bind(&h,&p,uid,&links)==LHP_UID&&!memcmp(&links,&linkBefore,sizeof links));
    uid[3]=0;assert(lhp_bind(&h,&p,uid,&links)==LHP_UID);uid[3]=1;
    assert(lhp_graph(&h,&p)==LHP_OK&&lhp_bind(&h,&p,uid,&links)==LHP_CARD);
    LhHouse bad=h;edge(&bad,3,2,7,10);
    assert(lhp_graph(&bad,&p)==LHP_PARENTS);
    bad=h;edge(&bad,0,3,2,2);assert(lhp_graph(&bad,&p)==LHP_PARTNERS);
    bad=h;edge(&bad,2,3,2,2);assert(lhp_graph(&bad,&p)==LHP_KIN_PARTNER);
    bad=h;edge(&bad,0,1,0,0);edge(&bad,0,2,10,7);edge(&bad,0,3,7,10);
    edge(&bad,1,2,7,10);edge(&bad,1,3,10,7);edge(&bad,2,3,13,13);
    assert(lhp_graph(&bad,&p)==LHP_CYCLE);
    bad=h;r[0].stage=2;card(&bad,0,&r[0]);ordered[2]=r[0];
    assert(lhp_stage(&bad,ordered,4,4,&p)==LHP_AGE);
    puts("Household preflight: reordered cards, capacity, duplicate/missing/changed cards, unique UID binding, parent/partner limits, ancestry cycles and age guards passed");
}
