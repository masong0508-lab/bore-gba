/* EP8 player-owned Gold Watch records, independent of installed pack data.
 * 'J' chunk: one version byte, then 26 best turn counts (zero = unsolved).
 * No native SRAM address or existing slot-format changes. */
#ifndef BORE_WATCH_RECORD_H
#define BORE_WATCH_RECORD_H
enum { WATCH_BOARDS=26, WATCH_MAX_TURNS=99, WATCH_RECORD_BYTES=27 };
typedef struct { unsigned char best[WATCH_BOARDS],owner; } WatchRecord;
/* Minimum moves for the authored boards. Kept in the base so old saves
 * remain readable when EP8 is not installed. Verified against ewDeck. */
static const unsigned char watchPar[WATCH_BOARDS]={
 2,3,4,4,5,6,7,4,5,5,6,6,7,7,8,8,9,9,10,11,3,5,6,7,9,11
};
static inline int watchBestValid(const unsigned char *best){
 for(int i=0;i<WATCH_BOARDS;i++)
  if(best[i]&&(best[i]<watchPar[i]||best[i]>WATCH_MAX_TURNS))return 0;
 return 1;
}
static inline void watchRecordReset(WatchRecord*r,unsigned char owner){
 for(int i=0;i<WATCH_BOARDS;i++)r->best[i]=0;
 r->owner=owner;
}
static inline int watchRecordPresent(const WatchRecord*r,unsigned char owner){
 if(!owner||r->owner!=owner||!watchBestValid(r->best))return 0;
 for(int i=0;i<WATCH_BOARDS;i++)if(r->best[i])return 1;
 return 0;
}
static inline int watchRecordStore(WatchRecord*r,unsigned char owner,const unsigned char*best){
 if(!owner||!watchBestValid(best))return 0;
 for(int i=0;i<WATCH_BOARDS;i++)r->best[i]=best[i];
 r->owner=owner;return 1;
}
/* Only better scores are added to the current player's record. The
 * caller checks that the episode's owner has not changed during play. */
static inline int watchRecordImprove(WatchRecord*r,unsigned char owner,const unsigned char*best){
 if(!owner||!watchBestValid(best))return 0;
 int present=watchRecordPresent(r,owner),changed=0;
 WatchRecord merged;
 watchRecordReset(&merged,owner);
 if(present)merged=*r;
 for(int i=0;i<WATCH_BOARDS;i++)
  if(best[i]&&(!merged.best[i]||best[i]<merged.best[i])){
   merged.best[i]=best[i];changed=1;
  }
 if(changed)*r=merged;
 return changed;
}
static inline int watchRecordChunk(WatchRecord*r,const volatile unsigned char*b,int n,int apply){
 if(n!=WATCH_RECORD_BYTES||b[0]!=1)return 0;
 unsigned char best[WATCH_BOARDS];
 for(int i=0;i<WATCH_BOARDS;i++)best[i]=b[i+1];
 if(!watchBestValid(best))return 0;
 return apply?watchRecordStore(r,r->owner,best):1;
}
static inline int watchRecordSolved(const WatchRecord*r){
 int n=0;for(int i=0;i<WATCH_BOARDS;i++)n+=r->best[i]!=0;return n;
}
static inline int watchRecordGold(const WatchRecord*r){
 int n=0;for(int i=0;i<WATCH_BOARDS;i++)n+=r->best[i]==watchPar[i];return n;
}
#endif
