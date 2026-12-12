/* Compare the native low-memory solver with independent reverse BFS. */
#include <assert.h>
#include <stdio.h>
#include "../source/epi_watch.h"
int main(void){
 int cases=0;
 for(int i=0;i<EW_DECKS;i++){
  const EpiWatch*d=&ewDeck[i];int n=1<<(2*d->n);
  uint8_t q[256],dist[256];for(int s=0;s<n;s++)dist[s]=255;
  int head=0,tail=1;q[0]=d->goal;dist[d->goal]=0;
  while(head<tail){
   unsigned s=q[head++];
   for(int k=0;k<d->n;k++){
    unsigned p=ewTurn(ewTurn(ewTurn(s,d->mask[k]),d->mask[k]),d->mask[k]);
    assert(p<(unsigned)n);
    if(dist[p]==255){assert(tail<n);dist[p]=dist[s]+1;q[tail++]=(uint8_t)p;}
   }
  }
  assert(tail==n&&dist[d->start]==d->par);
  for(int s=0;s<n;s++){
   int hint=-1;int got=ewDistance(d,(unsigned)s,&hint);
   assert(got==dist[s]);
   if(got){assert(hint>=0&&hint<d->n);assert(dist[ewTurn(s,d->mask[hint])]+1==got);}
   else assert(hint==-1);
   cases++;
  }
 }
 int reverseCases=0;EwProgress rewind={0};
 for(int i=0;i<EW_DECKS;i++){
  const EpiWatch*d=&ewDeck[i];int n=1<<(2*d->n);
  uint8_t q[256],dist[256];for(int s=0;s<n;s++)dist[s]=255;
  int head=0,tail=1;q[0]=d->goal;dist[d->goal]=0;
  while(head<tail){
   unsigned s=q[head++];
   for(int k=0;k<d->n;k++){
    unsigned prior=ewTurn(s,d->mask[k]);assert(prior<(unsigned)n);
    if(dist[prior]==255){assert(tail<n);dist[prior]=dist[s]+1;q[tail++]=(uint8_t)prior;}
   }
  }
  assert(tail==n&&ewModePar(d,1)==dist[d->start]);
  for(int s=0;s<n;s++){
   int hint=-1,got=ewModeDistance(d,(unsigned)s,1,&hint);assert(got==dist[s]);
   for(int k=0;k<d->n;k++)assert(ewModeTurn(ewModeTurn((unsigned)s,d->mask[k],1),d->mask[k],0)==(unsigned)s);
   if(got){assert(hint>=0&&hint<d->n);assert(dist[ewModeTurn(s,d->mask[hint],1)]+1==got);}
   else assert(hint==-1);
   reverseCases++;
  }
  assert(ewModeNextGoal(&rewind,(i+EW_DECKS-1)%EW_DECKS,1)==i);
  assert(ewRecord(&rewind,i,d->goal,dist[d->start]));
  assert(ewModeGold(&rewind,1)==i+1);
 }
 assert(reverseCases==cases);
 printf("Reverse Watch: %d exact distance comparisons and inverse turn checks across 26 boards passed\n",reverseCases);
 EwProgress progress={0};
 assert(ewSolved(&progress)==0&&ewGold(&progress)==0);
 for(int i=0;i<EW_DECKS;i++){
  const EpiWatch*d=&ewDeck[i];
  assert(!ewRecord(&progress,i,d->start,1));
  assert(!ewRecord(&progress,i,d->goal,0)&&!ewRecord(&progress,i,d->goal,100));
  assert(ewRecord(&progress,i,d->goal,d->par+1));
  assert(!ewRecord(&progress,i,d->goal,d->par+2));
  assert(ewSolved(&progress)==i+1&&ewGold(&progress)==0);
  if(i+1<EW_DECKS)assert(ewNextGoal(&progress,i)==i+1);
 }
 for(int i=0;i<EW_DECKS;i++){
  assert(ewNextGoal(&progress,(i+EW_DECKS-1)%EW_DECKS)==i);
  assert(ewRecord(&progress,i,ewDeck[i].goal,ewDeck[i].par));
  assert(ewGold(&progress)==i+1);
 }
 assert(ewSolved(&progress)==26&&ewGold(&progress)==26&&ewNextGoal(&progress,25)==0);
 assert(!ewRecord(&progress,-1,0,1)&&!ewRecord(&progress,26,0,1));
 puts("All 26 visit-local best scores, gold upgrades, unfinished navigation and replay guards passed");
 printf("All 26 Gold Watch boards: %d reachable states, exact shortest distances, hints and original par verified\n",cases);
}
