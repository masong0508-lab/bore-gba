/* Native EP8 Gold Watch. The starts, goals, links and par values are the
 * exact deterministic deck produced by tools/pack_updates/watch.py.
 * No pinned ROM address, EWRAM table or new save allocation. */
#ifndef BORE_EPI_WATCH_H
#define BORE_EPI_WATCH_H
#include <stdint.h>
enum { EW_DECKS=26, EW_LIMIT=99 };
typedef struct { uint8_t start,goal,n,par,mask[4]; } EpiWatch;
static const EpiWatch ewDeck[EW_DECKS]={
{44,0,3,2,{3,6,4}},
{43,0,3,3,{3,6,4}},
{38,0,3,4,{3,6,4}},
{9,0,3,4,{5,6,7}},
{13,0,3,5,{5,3,4}},
{36,0,3,6,{7,6,5}},
{6,0,3,7,{7,2,6}},
{166,0,4,4,{3,10,7,12}},
{56,0,4,5,{9,10,5,11}},
{49,0,4,5,{9,10,7,11}},
{167,0,4,6,{5,7,12,13}},
{41,0,4,6,{7,3,13,8}},
{135,0,4,7,{13,3,12,11}},
{176,0,4,7,{1,11,14,13}},
{156,0,4,8,{13,7,14,8}},
{122,0,4,8,{13,14,7,11}},
{253,0,4,9,{13,10,14,8}},
{201,0,4,9,{7,11,6,8}},
{205,0,4,10,{7,3,12,13}},
{57,0,4,11,{7,10,12,8}},
{11,36,3,3,{7,2,6}},
{18,19,3,5,{5,2,6}},
{214,45,4,6,{3,6,7,14}},
{19,54,4,7,{1,11,13,9}},
{94,216,4,9,{3,7,13,12}},
{39,75,4,11,{7,11,4,9}},
};
static inline unsigned ewTurn(unsigned state,unsigned mask){
 for(unsigned i=0;i<4;i++)if(mask&(1u<<i)){
  unsigned k=i*2;state=(state&~(3u<<k))|((((state>>k)+1u)&3u)<<k);
 }
 return state;
}
/* Linked turns commute and four repeats cancel. Each count vector in
 * [0,3]^n represents every possible sequence. At most 256 vectors.
 * Recompute only when a puzzle changes, not in the idle frame loop. */
#include "epi_watch_tables.h"
static inline int ewDistance(const EpiWatch*d,unsigned state,int*hint){
 /* The authored decks are completely covered by the checked ROM table.
    Keep the original bounded solver for any future non-authored deck. */
 for(int i=0;i<EW_DECKS;i++)if(d==&ewDeck[i]&&state<(1u<<(2*d->n))){
  unsigned v=ewPacked[ewOffset[i]+state];int distance=v&15;
  if(hint)*hint=distance?(int)((v>>4)&3):-1;
  return distance;
 }
 int best=100,first=-1;
 for(unsigned v=0;v<(1u<<(2*d->n));v++){
  int cost=0;unsigned s=state;int next=-1;
  for(int i=0;i<d->n;i++){
   unsigned k=(v>>(2*i))&3u;
   if(k&&next<0)next=i;
   cost+=(int)k;if(cost>=best)break;
   for(unsigned j=0;j<k;j++)s=ewTurn(s,d->mask[i]);
  }
  if(cost<best&&s==d->goal){best=cost;first=next;}
 }
 if(hint)*hint=first;
 return best;
}
/* Visit-local medal record; a zero best score means no solved board. */
typedef struct {uint8_t best[EW_DECKS];} EwProgress;
static inline int ewRecord(EwProgress*p,int level,unsigned state,int steps){
 if(level<0||level>=EW_DECKS||state!=ewDeck[level].goal||steps<=0||steps>EW_LIMIT)return 0;
 if(!p->best[level]||steps<p->best[level]){p->best[level]=(uint8_t)steps;return 1;}
 return 0;
}
static inline int ewSolved(const EwProgress*p){
 int n=0;for(int i=0;i<EW_DECKS;i++)n+=p->best[i]!=0;return n;
}
static inline int ewGold(const EwProgress*p){
 int n=0;for(int i=0;i<EW_DECKS;i++)n+=p->best[i]&&p->best[i]<=ewDeck[i].par;return n;
}
static inline int ewNextGoal(const EwProgress*p,int level){
 for(int pass=0;pass<2;pass++)for(int d=1;d<=EW_DECKS;d++){
  int i=(level+d)%EW_DECKS;
  if(!p->best[i]||(pass&&p->best[i]>ewDeck[i].par))return i;
 }
 return (level+1)%EW_DECKS;
}
/* Counterclockwise practice is an exact change of coordinates:
 * reflect each dial about its own target (2*goal-state mod 4).
 * A counterclockwise turn becomes a clockwise turn in the existing
 * immutable lookup. No additional tables or saved record fields. */
static inline unsigned ewModeTurn(unsigned state,unsigned mask,int reverse){
 if(!reverse)return ewTurn(state,mask);
 for(unsigned i=0;i<4;i++)if(mask&(1u<<i)){
  unsigned k=i*2;state=(state&~(3u<<k))|((((state>>k)+3u)&3u)<<k);
 }
 return state;
}
static inline int ewModeDistance(const EpiWatch*d,unsigned state,int reverse,int*hint){
 if(reverse){
  unsigned reflected=0;
  for(int i=0;i<d->n;i++){
   unsigned k=2u*(unsigned)i,g=(d->goal>>k)&3u,s=(state>>k)&3u;
   reflected|=((2u*g+4u-s)&3u)<<k;
  }
  state=reflected;
 }
 return ewDistance(d,state,hint);
}
static inline int ewModePar(const EpiWatch*d,int reverse){
 return reverse?ewModeDistance(d,d->start,1,0):d->par;
}
static inline int ewModeGold(const EwProgress*p,int reverse){
 if(!reverse)return ewGold(p);
 int n=0;for(int i=0;i<EW_DECKS;i++)n+=p->best[i]&&p->best[i]<=ewModePar(&ewDeck[i],1);
 return n;
}
static inline int ewModeNextGoal(const EwProgress*p,int level,int reverse){
 if(!reverse)return ewNextGoal(p,level);
 for(int pass=0;pass<2;pass++)for(int d=1;d<=EW_DECKS;d++){
  int i=(level+d)%EW_DECKS;
  if(!p->best[i]||(pass&&p->best[i]>ewModePar(&ewDeck[i],1)))return i;
 }
 return (level+1)%EW_DECKS;
}
#endif
