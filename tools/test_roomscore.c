/* Test the actual native room scorer against the pre-optimization policy. */
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#ifndef MW
#define MW 40
#endif
#ifndef MH
#define MH 40
#endif
#define SIM_ROOM_R 5
#include "../source/roomscore.h"

static char map[MH][MW+1],original[MH][MW+1];
static unsigned rng=0x504f5254;
static unsigned next(void){rng=rng*1664525u+1013904223u;return rng;}
static int reference(const char cells[MH][MW+1],int tx,int ty){
 int kinds=0,items=0;
 for(int y=ty-5;y<=ty+5;y++)for(int x=tx-5;x<=tx+5;x++){
  if(x<0||y<0||x>=MW||y>=MH)continue;
  char c=cells[y][x]; int b=0;
  if(c=='F')b=1;else if(c=='T')b=2;else if(c=='S')b=4;else if(c=='H')b=8;
  else if(c=='C'||c=='U')b=16;else if(c=='V'||c=='G')b=32;
  else if(c=='Q'||c=='R'||c=='A')b=64;else if(c=='v')b=128;
  else if(c=='b')b=256;else if(c=='q')b=512;else if(c=='c'||c=='m')b=1024;
  else if(c=='r'||c=='l'||c=='p'||c=='o'||c=='u')b=2048;
  else if(c=='t'||c=='h'||c=='d'||c=='i'||c=='y')b=4096;
  if(b){kinds|=b;items++;}
 }
 int k=0;for(int b=1;b<8192;b<<=1)if(kinds&b)k++;
 int target=k*16+(items>5?5:items)*4;
 return target>100?100:target;
}
static unsigned checks;
static void compare(int x,int y){
 assert(simRoomTarget(map,x,y)==reference(map,x,y));
 assert(!memcmp(map,original,sizeof map));
 checks++;
}
int main(void){
 for(int c=0;c<256;c++){
  memset(map,c,sizeof map);memcpy(original,map,sizeof map);
  for(int y=-6;y<=MH+5;y+=7)for(int x=-6;x<=MW+5;x+=7)compare(x,y);
 }
 for(int n=0;n<240;n++){
  static const char furniture[]="FTSHCUVGQRAvbqcmrlpouthdiy";
  for(int y=0;y<MH;y++)for(int x=0;x<MW;x++){
   unsigned v=next()>>8;
   map[y][x]=(n%4==0)?(char)v:(v%8<(unsigned)(n%7)?furniture[v%(sizeof furniture-1)]:'.');
  }
  for(int y=0;y<MH;y++)map[y][MW]='H'; /* terminator is not a tile */
  memcpy(original,map,sizeof map);
  for(int i=0;i<180;i++){
   int x=(int)((next()>>8)%(MW+20))-10;
   int y=(int)((next()>>8)%(MH+20))-10;
   compare(x,y);
  }
 }
 memset(map,'.',sizeof map);
 assert(simRoomTarget(map,10,10)==0);
 map[10][10]='C';assert(simRoomTarget(map,10,10)==20);
 map[10][11]='U';assert(simRoomTarget(map,10,10)==24);
 map[10][12]='F';assert(simRoomTarget(map,10,10)==44);
 map[10][13]='T';map[10][14]='S';map[10][15]='H';
 assert(simRoomTarget(map,10,10)==100);
 map[10][15]='.';assert(simRoomTarget(map,10,10)==84);
 printf("Room scoring: %u exact map comparisons; immediate edit and saturation checks passed\n",checks);
 return 0;
}
