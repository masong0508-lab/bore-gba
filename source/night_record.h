/* Native Night Shift player-owned progress.
 * Save payload is explicit little-endian bytes, independent of struct padding.
 * Existing battery ranges, player slot headers and EP4 mission IDs do not change.
 */
#ifndef BORE_NIGHT_RECORD_H
#define BORE_NIGHT_RECORD_H
enum { NIGHT_BAYS=30, NIGHT_RECORD_BYTES=69, NIGHT_BEST_MAX=65535 };
typedef struct { unsigned short best[NIGHT_BAYS]; unsigned gold,clean; } NightProgress;
typedef struct { NightProgress progress; unsigned char owner; } NightRecord;
_Static_assert(sizeof(NightProgress)==68,"native night progress ABI");
static inline void nightRecordReset(NightRecord *r,unsigned char owner){
 for(int i=0;i<NIGHT_BAYS;i++)r->progress.best[i]=0;
 r->progress.gold=r->progress.clean=0;r->owner=owner;
}
static inline int nightProgressValid(const NightProgress *p){
 if((p->gold|p->clean)&0xc0000000u || (p->clean&~p->gold))return 0;
 for(int i=0;i<NIGHT_BAYS;i++)if((p->gold&(1u<<i))&&!p->best[i])return 0;
 return 1;
}
static inline int nightProgressEqual(const NightProgress *a,const NightProgress *b){
 if(a->gold!=b->gold||a->clean!=b->clean)return 0;
 for(int i=0;i<NIGHT_BAYS;i++)if(a->best[i]!=b->best[i])return 0;
 return 1;
}
/* One-time payments: 50 per new clear and 25 for each medal.
 * Reject a regressing or malformed return instead of paying from it. */
static inline int nightProgressWage(const NightProgress *old,const NightProgress *now){
 if(!nightProgressValid(old)||!nightProgressValid(now))return -1;
 if((old->gold&~now->gold)||(old->clean&~now->clean))return -1;
 int pay=0;
 for(int i=0;i<NIGHT_BAYS;i++){
  unsigned bit=1u<<i;
  if(old->best[i]&&(!now->best[i]||now->best[i]>old->best[i]))return -1;
  if(!old->best[i]&&now->best[i])pay+=50;
  if(!(old->gold&bit)&&(now->gold&bit))pay+=25;
  if(!(old->clean&bit)&&(now->clean&bit))pay+=25;
 }
 return pay;
}
static inline int nightRecordPresent(const NightRecord *r,unsigned char owner){
 if(!owner||r->owner!=owner||!nightProgressValid(&r->progress))return 0;
 for(int i=0;i<NIGHT_BAYS;i++)if(r->progress.best[i])return 1;
 return 0;
}
static inline int nightRecordStore(NightRecord *r,unsigned char owner,const NightProgress *p){
 if(!owner||!nightProgressValid(p))return 0;
 r->progress=*p;r->owner=owner;return 1;
}
static inline unsigned char nightRecordByte(const NightProgress *p,int i){
 if(!i)return 1;
 if(i<=60)return (unsigned char)(p->best[(i-1)/2]>>(8*((i-1)&1)));
 if(i<=64)return (unsigned char)(p->gold>>(8*(i-61)));
 return (unsigned char)(p->clean>>(8*(i-65)));
}
static inline int nightRecordChunk(NightRecord *r,const volatile unsigned char *b,int n,int apply){
 if(n!=NIGHT_RECORD_BYTES||b[0]!=1)return 0;
 NightProgress p;
 for(int i=0;i<NIGHT_BAYS;i++)p.best[i]=(unsigned short)(b[1+2*i]|(unsigned)b[2+2*i]<<8);
 p.gold=p.clean=0;
 for(int i=0;i<4;i++){p.gold|=(unsigned)b[61+i]<<(8*i);p.clean|=(unsigned)b[65+i]<<(8*i);}
 if(!nightProgressValid(&p))return 0;
 if(apply)return nightRecordStore(r,r->owner,&p);
 return 1;
}
#endif
