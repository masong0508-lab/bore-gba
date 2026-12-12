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
 printf("All 26 Gold Watch boards: %d reachable states, exact shortest distances, hints and original par verified\n",cases);
}
