/* Verify all eight editable travel symbols, complete state, route gates,
 * wallet caps and the day cycle without emulating the display. */
#include <stdio.h>
#include <assert.h>
#include <string.h>
#define TRIP_TEST
#include "ep9_trip.h"
int main(void){
 Life a={0},b={0};
 unsigned v=7;
 for(int j=0;j<8192;j++){
  v=v*1664525u+1013904223u;
  a.day=1+v%31;a.phase=(v>>5)&3;a.cash=(v>>7)&63;
  a.bond=(v>>13)&3;a.pet=(v>>15)&1;a.flat=(v>>16)&3;a.coat=(v>>18)&7;
  for(int k=0;k<3;k++)a.won[k]=(v>>(21+2*k))&3;
  a.end=(v>>27)&1;a.face=(v>>28)&3;a.cut=v>>30;
  char t[9];ticket(&a,t);assert(restore(&b,t));assert(!memcmp(&a,&b,sizeof a));
  for(int k=0;k<8;k++){
   char old=t[k];t[k]=alphabet[(strchr(alphabet,old)-alphabet+1)&31];
   assert(!restore(&b,t));t[k]=old;
  }
 }
 a=(Life){.cash=60,.phase=3,.day=1};
 for(int i=0;i<3;i++)assert(!unlocked(&a,i));
 tick(&a);assert(a.cash==60&&a.day==2&&a.phase==0);
 a.coat=7;a.face=3;a.cut=3;retire_legacy_look(&a);assert(!a.cash&&!a.coat&&!a.face&&!a.cut);
 a.flat=a.pet=1;a.bond=3;assert(unlocked(&a,0));
 a.won[0]=a.won[1]=1;assert(unlocked(&a,1)&&!unlocked(&a,2));
 a.won[2]=2;assert(unlocked(&a,2));
 puts("8192 round trips, 65536 single-symbol typos, time, retired cosmetic and cash bits, and three routes passed");
}
