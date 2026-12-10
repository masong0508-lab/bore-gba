#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#define HOST
#include "active_bore.h"
#include "bore_depth.h"

static int reference(int rd,int town,int rv,int x,int y){
 int r[5][4],n=0;
 if(rd&1){r[n][0]=0;r[n][1]=0;r[n][2]=17;r[n++][3]=4;}
 if(rd&2){r[n][0]=0;r[n][1]=0;r[n][2]=4;r[n++][3]=17;}
 if(rd&4){r[n][0]=0;r[n][1]=0;r[n][2]=4;r[n++][3]=4;}
 if(rv==1){r[n][0]=0;r[n][1]=7;r[n][2]=4;r[n++][3]=13;}
 if(rv==2){r[n][0]=7;r[n][1]=0;r[n][2]=13;r[n++][3]=4;}
 for(int i=0;i<n;i++)if(x>=r[i][0]&&x<=r[i][2]&&y>=r[i][1]&&y<=r[i][3])return SB_ROAD;
 return town&&((y==5&&x>=5)||(x==5&&y>=5))?SB_KERB:SB_PLOT;
}
int main(void){
 unsigned char lk[108]={0};unsigned short c[4];
 for(int i=0;i<24;i++)for(int t=0;t<9;t++){
  lk[1]=i;lk[9]=t;ab_colors(lk,c);
  assert(c[0]==ab_tone(ab_skinTones[i],t));
  if(!t)assert(c[0]==ab_skinTones[i]);
 }
 for(int k=0;k<21;k++)for(int b=0;b<3;b++){
  int r=bz_lean_radius(k,200,b);assert(r>0&&r<200);
 }
 for(int i=0;i<70;i++)for(int v=0;v<2;v++){
  int x=ns_x(i,v),y=ns_y(i,v);
  assert(x>=9&&x+15<178&&y>=23&&y+15<141);
 }
 int checks=0;
 for(int rd=0;rd<8;rd++)for(int town=0;town<2;town++)for(int rv=0;rv<3;rv++)
  for(int y=0;y<18;y++)for(int x=0;x<18;x++){
   assert(sb_tile_class(rd,town,rv,x,y)==reference(rd,town,rv,x,y));checks++;
  }
 int seen[SB_W*SB_H]={0},q[SB_W*SB_H],n=1;
 q[0]=sb_door_y(0)*SB_W+sb_door_x(0);seen[q[0]]=1;
 for(int i=0;i<n;i++){
  int x=q[i]%SB_W,y=q[i]/SB_W;
  for(int d=0;d<4;d++){
   int a=x,b=y,dx=d==0?1:d==1?-1:0,dy=d==2?1:d==3?-1:0;
   if(sb_move(&a,&b,dx,dy)&&!seen[b*SB_W+a]){
    seen[b*SB_W+a]=1;q[n++]=b*SB_W+a;
   }
  }
 }
 for(int i=0;i<6;i++){
  assert(seen[sb_door_y(i)*SB_W+sb_door_x(i)]);
  assert(sb_near_door(sb_door_x(i),sb_door_y(i))==i);
 }
 printf("%d sequel road classifications; %d reachable district cells; 6 entrances; 216 saved-look swatches; 140 puzzle projections\n",checks,n);
}
