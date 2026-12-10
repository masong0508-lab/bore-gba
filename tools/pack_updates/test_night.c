#include <stdio.h>
#include <assert.h>
#include <string.h>
#define HOST
#include "night_shift.c"

static int pad(int d){
 assert(d==1||d==-1||d==10||d==-10);
 return d==1?RIGHT:d==-1?LEFT:d==10?DOWN:UP;
}

static int follow(int id){
 Run p;p.worn=initial();load(&p,id);int walk=0;
 while(p.left){
  Guide g;
  assert(!blocked(&p) && guide(&p,&g));
  assert(p.has[g.crate] && g.stand+g.d==g.crate);
  int path[70],n=0;
  for(int i=g.stand;i!=p.pos;i=g.from[i]){
   assert(i>0 && i<70 && !p.has[i] && !p.wall[i] && n<70);
   path[n++]=i;
  }
  walk+=n;
  while(n)assert(play(&p,pad(path[--n]-p.pos))==9);
  assert(p.pos==g.stand);
  assert(play(&p,pad(g.d))>=10);
  assert(p.shoved<=pars[id]);
 }
 assert(p.shoved==pars[id]);
 return walk+p.shoved;
}

int main(void){
 Suit test=initial();
 for(int r=0;r<6;r++){
  assert(test.v[r]<limits[r]);
  for(int i=0;i<limits[r];i++){
   test.v[r]=i;
   worker(224,144,-1,1,test);worker(0,0,1,1,test);
  }
 }
 int steps=0,hinted=0,warnings=0;
 assert(COUNT==24 && COUNT<32);
 for(int i=0;i<COUNT;i++){
  assert(strlen(rooms[i])==70 && strlen(paths[i])<=128 && strlen(titles[i])<=18);
  int seats=0,pads=0;
  for(int j=0;j<70;j++){
   if(j/10==0 || j/10==6 || j%10==0 || j%10==9)assert(rooms[i][j]=='#');
   seats+=rooms[i][j]=='@';pads+=rooms[i][j]=='.';
  }
  Run p;p.worn=initial();load(&p,i);
  int start=p.pos,remain=p.left;
  assert(seats==1 && p.left==pads && p.left>0);
  B old[70];memcpy(old,p.has,sizeof(old));
  title(i,0,0,p.worn);title(i,(1u<<COUNT)-1,(1u<<COUNT)-1,p.worn);
  board(&p,i,1);p.depth=0;board(&p,i,1);p.depth=1;board(&p,i,1);modal(&p,i,1);
  for(const char *s=paths[i];*s;s++){
   Guide g;
   assert(p.left && !blocked(&p) && guide(&p,&g));
   board(&p,i,1);cue(&p,1);
   assert(play(&p,pad(direction(*s))));steps++;
  }
  assert(!p.left && p.shoved==pars[i]);
  board(&p,i,1);modal(&p,i,0);
  hinted+=follow(i);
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
   if(t%23==0){
    Guide g;
    if(blocked(&p)){assert(!guide(&p,&g));warnings++;}
    cue(&p,1);
   }
  }
 }
 assert(warnings>0);
 printf("%d solutions, %d moves and undos, %d guided moves, %d warning checks, %d mixed actions passed\n",
        COUNT,steps,hinted,warnings,8000*COUNT);
}
