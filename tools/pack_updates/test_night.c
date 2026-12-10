#include <stdio.h>
#include <assert.h>
#include <string.h>
#define HOST
#include "night_shift.c"
int main(void){
 int steps=0;
 for(int i=0;i<COUNT;i++){
  Run p;load(&p,i);
  int start=p.pos,remain=p.left;
  B old[70];memcpy(old,p.has,sizeof(old));
  assert(strlen(rooms[i])==70 && p.left);
  const char *s=paths[i];
  for(;*s;s++){
   assert(p.left);
   int k=*s=='r'?RIGHT:*s=='d'?DOWN:*s=='u'?UP:LEFT;
   assert(play(&p,k));steps++;
  }
  assert(!p.left && p.shoved==pars[i]);
  while(p.n)assert(play(&p,A));
  assert(p.pos==start && p.left==remain && p.shoved==0 && !memcmp(old,p.has,sizeof(old)));
  assert(play(&p,A)==0);
  unsigned seed=1733;
  for(int t=0;t<8000;t++){
   seed=seed*1664525+1013904223;
   play(&p,(seed>>29)==0?A:RIGHT<<((seed>>25)&3));
   int left=0,c=0;
   for(int k=0;k<70;k++)if(p.has[k]){c++;assert(!p.wall[k] && p.pos!=k);left+=!p.goal[k];}
   assert(!p.wall[p.pos] && c==remain && left==p.left && p.n>=0 && p.n<=128);
  }
 }
 printf("%d solutions, %d moves and undos, 96000 mixed actions passed\n",COUNT,steps);
}
