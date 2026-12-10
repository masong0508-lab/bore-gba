#include <stdio.h>
#include <assert.h>
#include <string.h>
#include <stdlib.h>
#define HOST
#include "night_shift.c"
static const int padkeys[4]={RIGHT,LEFT,DOWN,UP};
static int world_index(int d){for(int i=0;i<4;i++)if(delta[i]==d)return i;assert(0);return 0;}
static int pad(int d){return padkeys[world_index(d)];}
static int screen_pad(Run*p,int d){return padkeys[ns_screen_dir(p->depth,world_index(d))];}
static unsigned long long partial_pixels,full_pixels;
static unsigned frames,plain_moves,hinted_moves;
static void equivalent(Run*p,int hints,int plain){
 unsigned long start=ns_pixels;board(p,p->id,0);cue(p,hints);
 unsigned long partial=ns_pixels-start;
 static U expected[240*160];memcpy(expected,FB,sizeof expected);
 start=ns_pixels;board(p,p->id,1);cue(p,hints);
 unsigned long full=ns_pixels-start;
 if(memcmp(expected,FB,sizeof expected)){
  for(int i=0;i<240*160;i++)if(expected[i]!=FB[i]){fprintf(stderr,"Mismatch bay %d view %d pos %d at %d,%d: %04x vs %04x\n",p->id+1,p->depth,p->pos,i%240,i/240,expected[i],FB[i]);break;}
  abort();
 }
 if(p->depth&&plain){partial_pixels+=partial;full_pixels+=full;plain_moves++;}
 if(hints)hinted_moves++;
 frames++;
}
static int follow(int id,int view){
 Run p;p.worn=initial();load(&p,id);p.depth=view;int walk=0;
 board(&p,id,1);cue(&p,1);
 while(p.left){
  Guide g;assert(!blocked(&p)&&guide(&p,&g));assert(p.has[g.crate]&&g.stand+g.d==g.crate);
  int path[70],n=0;
  for(int i=g.stand;i!=p.pos;i=g.from[i]){assert(i>0&&i<70&&!p.has[i]&&!p.wall[i]&&n<70);path[n++]=i;}
  walk+=n;
  while(n){assert(move(&p,screen_action(&p,screen_pad(&p,path[--n]-p.pos)))==9);equivalent(&p,1,0);}
  assert(p.pos==g.stand);assert(move(&p,screen_action(&p,screen_pad(&p,g.d)))>=10);equivalent(&p,1,0);
  assert(p.shoved<=pars[id]);
 }
 assert(p.shoved==pars[id]);return walk+p.shoved;
}
int main(int argc,char**argv){
 Suit test=initial();
 for(int r=0;r<6;r++){
  assert(test.v[r]<limits[r]);
  for(int i=0;i<limits[r];i++){
   test.v[r]=i;for(int d=0;d<4;d++)for(int stride=0;stride<2;stride++){
    worker_clip(224,144,d,2,test,(NsRect){0,0,240,160},stride);
    worker_clip(-7,-8,d,2,test,(NsRect){0,0,240,160},stride);
   }
  }
 }
 for(int v=0;v<5;v++)for(int i=0;i<70;i++){
  NsCell c=ns_cell(i,v);assert(ns_index(c.u,c.v,v)==i);
  for(int k=0;k<4;k++){
   int d=ns_world_dir(v,k);assert(ns_screen_dir(v,d)==k);
   int x=i%10+(d==0)-(d==1),y=i/10+(d==2)-(d==3);
   if((unsigned)x<10&&(unsigned)y<7){NsCell n=ns_cell(y*10+x,v);assert(n.u==c.u+(k==0)-(k==1)&&n.v==c.v+(k==2)-(k==3));}
  }
 }
 int steps=0,hinted=0,warnings=0;
 assert(COUNT==24&&COUNT<32);
 for(int id=0;id<COUNT;id++){
  assert(strlen(rooms[id])==70&&strlen(paths[id])<=128&&strlen(titles[id])<=18);
  for(int j=0;j<70;j++)if(j/10==0||j/10==6||j%10==0||j%10==9)assert(rooms[id][j]=='#');
  for(int v=0;v<5;v++){
   Run p;p.worn=initial();load(&p,id);p.depth=v;int start=p.pos,remain=p.left;
   B old[70];memcpy(old,p.has,sizeof old);
   title(id,0,0,p.worn);title(id,(1u<<COUNT)-1,(1u<<COUNT)-1,p.worn);
   board(&p,id,1);cue(&p,0);
   for(const char*s=paths[id];*s;s++){
    assert(p.left&&!blocked(&p));int d=direction(*s);
    assert(move(&p,screen_action(&p,screen_pad(&p,d))));steps++;equivalent(&p,0,1);
   }
   assert(!p.left&&p.shoved==pars[id]);
   board(&p,id,1);modal(&p,id,0);
   board(&p,id,1);cue(&p,0);
   while(p.n){assert(move(&p,A));equivalent(&p,0,1);}
   assert(p.pos==start&&p.left==remain&&p.shoved==0&&!memcmp(old,p.has,sizeof old)&&p.face==2);
   assert(!play(&p,A));
   hinted+=follow(id,v);
  }
  Run p;p.worn=initial();load(&p,id);board(&p,id,1);cue(&p,0);
  int remain=p.left;
  unsigned seed=1733;
  for(int t=0;t<8000;t++){
   seed=seed*1664525u+1013904223u;
   if(t%97==0){p.depth=(p.depth+1)%5;board(&p,id,1);cue(&p,1);}
   int action=(seed>>29)==0?A:padkeys[(seed>>25)&3];
   int result=move(&p,screen_action(&p,action));
   int left=0,c=0;
   for(int k=0;k<70;k++)if(p.has[k]){c++;assert(!p.wall[k]&&p.pos!=k);left+=!p.goal[k];}
   assert(!p.wall[p.pos]&&c==remain&&left==p.left&&p.n>=0&&p.n<=128&&(unsigned)p.face<4);
   if(t%23==0){Guide g;if(blocked(&p)){assert(!guide(&p,&g));warnings++;}equivalent(&p,1,0);}
   else if(result){board(&p,id,0);cue(&p,0);}
  }
 }
 assert(warnings>0&&partial_pixels<full_pixels);
 printf("%d camera-specific solutions, %d route steps, %d guided steps, %u pixel-equivalent frames, %u hinted comparisons, %d mixed actions, %d blocked checks\n",COUNT*5,steps,hinted,frames,hinted_moves,8000*COUNT,warnings);
 printf("%u depth move/undo comparisons: %llu partial vs %llu full pixel writes (%.2f%% reduction)\n",plain_moves,partial_pixels,full_pixels,100.0*(1.0-(double)partial_pixels/full_pixels));
 if(argc>1){
  for(int v=0;v<5;v++){
   Run p;p.worn=initial();load(&p,8);p.depth=v;board(&p,8,1);cue(&p,0);
   char name[256];snprintf(name,sizeof name,"%s/view-%d.raw",argv[1],v);
   FILE*f=fopen(name,"wb");assert(f);assert(fwrite(FB,sizeof(U),240*160,f)==240*160);fclose(f);
  }
 }
}
