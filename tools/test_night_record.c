/* Test the actual 69-byte player-owned warehouse codec and wrapper. */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "../source/night_record.h"
static unsigned seed=0x4e494748u;
static unsigned next(void){seed=seed*1664525u+1013904223u;return seed;}
static void serialize(unsigned char *b,const NightProgress*p){
 for(int i=0;i<NIGHT_RECORD_BYTES;i++)b[i]=nightRecordByte(p,i);
}
int main(void){
 NightRecord r={0},q={0};
 unsigned accepted=0,rejected=0;
 for(int i=0;i<2048;i++){
  NightProgress p={0};
  for(int j=0;j<NIGHT_BAYS;j++){
   unsigned v=next()>>8;
   p.best[j]=(v&3)?(unsigned short)(1+v%NIGHT_BEST_MAX):0;
   if(p.best[j]&&(v&4)){p.gold|=1u<<j;if(v&8)p.clean|=1u<<j;}
  }
  nightRecordReset(&r,7);nightRecordReset(&q,8);
  assert(nightRecordStore(&r,7,&p));
  assert(nightRecordPresent(&r,7)&&!nightRecordPresent(&r,8));
  unsigned char bytes[NIGHT_RECORD_BYTES];
  serialize(bytes,&p);
  NightRecord before=q;
  assert(nightRecordChunk(&q,bytes,sizeof bytes,0));
  assert(q.owner==before.owner&&nightProgressEqual(&q.progress,&before.progress));
  assert(nightRecordChunk(&q,bytes,sizeof bytes,1));
  assert(q.owner==8&&nightProgressEqual(&q.progress,&p));accepted++;
  before=q;
  assert(!nightRecordChunk(&q,bytes,sizeof bytes-1,1));rejected++;
  bytes[0]=2;assert(!nightRecordChunk(&q,bytes,sizeof bytes,1));rejected++;
  bytes[0]=1;
  bytes[64]|=0x80;assert(!nightRecordChunk(&q,bytes,sizeof bytes,1));rejected++;
  serialize(bytes,&p);
  bytes[68]|=0x80;assert(!nightRecordChunk(&q,bytes,sizeof bytes,1));rejected++;
  assert(q.owner==before.owner&&nightProgressEqual(&q.progress,&before.progress));
 }
 /* Every bay can award each milestone once, even across saved reloads. */
 NightProgress prior={0},current={0};
 int total=0;
 for(int i=0;i<NIGHT_BAYS;i++){
  current.best[i]=10;
  assert(nightProgressWage(&prior,&current)==50);total+=50;prior=current;
  current.best[i]=4;current.gold|=1u<<i;
  assert(nightProgressWage(&prior,&current)==25);total+=25;prior=current;
  current.clean|=1u<<i;
  assert(nightProgressWage(&prior,&current)==25);total+=25;prior=current;
  assert(nightProgressWage(&prior,&current)==0);
 }
 assert(total==3000);
 current.best[0]=5;assert(nightProgressWage(&prior,&current)==-1);
 current=prior;current.clean^=1;assert(nightProgressWage(&prior,&current)==-1);
 current=prior;current.best[0]=3;assert(nightProgressWage(&prior,&current)==0);
 unsigned char saved[NIGHT_RECORD_BYTES];serialize(saved,&prior);
 nightRecordReset(&r,9);assert(nightRecordChunk(&r,saved,sizeof saved,1));
 assert(nightProgressWage(&r.progress,&prior)==0);
 puts("All 90 milestones earn exactly 3000 total; replay, downgrade and restored-record checks passed");
 NightProgress p={0};
 p.gold=1;assert(!nightProgressValid(&p));
 p.best[0]=1;p.gold=0;p.clean=1;assert(!nightProgressValid(&p));
 p.gold=1;assert(nightProgressValid(&p));
 p.best[0]=NIGHT_BEST_MAX;
 unsigned char b[NIGHT_RECORD_BYTES];serialize(b,&p);
 assert(b[1]==255&&b[2]==255&&b[61]==1&&b[65]==1);
 assert(!nightRecordStore(&r,0,&p));
 nightRecordReset(&r,7);assert(!nightRecordPresent(&r,7));
 printf("Night Shift: %u record round trips, %u malformed record checks, owner isolation and score bounds passed\n",accepted,rejected);
}
