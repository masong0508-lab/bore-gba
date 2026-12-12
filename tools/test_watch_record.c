/* Drive the real EP8 Gold Watch controller with the production record.
 * The UI drawing primitives are mocked; the solver, buttons and saved
 * scores are not. The ordinary slot fixture separately tests persistence. */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "../source/watch_record.h"
#include "../source/epi_watch.h"
typedef uint8_t u8;typedef uint16_t u16;
#define BORE_NATIVE_EP9 1
#define XPF
#define RGB(r,g,b) ((u16)((r)|((g)<<5)|((b)<<10)))
enum {GOLD=1,WHITE=2,DIMC=3,K_A=1,K_B=2,K_SEL=4,K_START=8,K_RIGHT=16,K_LEFT=32,K_UP=64,K_DOWN=128,K_R=256,K_L=512};
static WatchRecord watchRecord;
static u8 sgPid=7;
static int sgDirty,frames,toasts,switchOwner;
static struct {const char*nm;} xmEpi[20];
static u16 buttons[2048];static int at,count;
static void push(int key){assert(count+2<2048);buttons[count++]=(u16)key;buttons[count++]=0;}
static void begin(void){at=frames=toasts=sgDirty=count=0;buttons[count++]=0;buttons[count++]=0;}
static u16 keyNow(void){
 assert(at<count);
 u16 k=buttons[at++];
 if(switchOwner&&k==K_B)sgPid=8;
 return k;
}
static char*slCat(char*d,const char*s){while((*d=*s++))d++;return d;}
static char*slNum(char*d,int n){return d+sprintf(d,"%d",n);}
static int tw(const char*s,int sc){return (int)strlen(s)*sc;}
static void rect(int x,int y,int w,int h,u16 c){(void)c;assert(x>=0&&y>=0&&x+w<=240&&y+h<=160);}
static void box(int x,int y,int w,int h){rect(x,y,w,h,0);}
static void disc(int x,int y,int r,u16 c){rect(x-r,y-r,2*r+1,2*r+1,c);}
static void text(int x,int y,const char*s,u16 c,int scale){(void)c;(void)scale;assert(x>=0&&y>=0&&y<160&&s);}
static void uiPresent(void){frames++;}
static void vsync(void){}
static void toast(const char*s){assert(!strcmp(s,"WATCH RECORD READY  SAVE GAME"));toasts++;}
#include "../source/epi_watch_ui.h"
static void solve(int level){
 const EpiWatch*d=&ewDeck[level];unsigned state=d->start;int steps=0;
 while(state!=d->goal){
  int hint;int n=ewDistance(d,state,&hint);assert(n>0&&hint>=0&&hint<d->n);
  push(K_SEL);push(K_A);state=ewTurn(state,d->mask[hint]);steps++;
 }
 assert(steps==d->par&&steps==watchPar[level]);
}
static void finish(void){buttons[count++]=K_B;exEpiWatch(0);assert(at==count&&frames>0);}
int main(void){
 for(int i=0;i<20;i++)xmEpi[i].nm="CHAPTER";
 watchRecordReset(&watchRecord,sgPid);
 begin();
 for(int i=0;i<WATCH_BOARDS;i++){solve(i);if(i+1<WATCH_BOARDS)push(K_A);}
 finish();assert(sgDirty&&toasts==1&&watchRecordSolved(&watchRecord)==26&&watchRecordGold(&watchRecord)==26);
 assert(watchRecordPresent(&watchRecord,7)&&!watchRecordPresent(&watchRecord,8));
 WatchRecord full=watchRecord;
 begin();solve(0);finish();assert(!sgDirty&&!toasts&&!memcmp(&full,&watchRecord,sizeof full));
 begin();push(K_A);finish();assert(!sgDirty&&!toasts&&!memcmp(&full,&watchRecord,sizeof full));
 unsigned char bytes[WATCH_RECORD_BYTES]={1};
 memcpy(bytes+1,full.best,WATCH_BOARDS);
 WatchRecord loaded;watchRecordReset(&loaded,8);
 assert(watchRecordChunk(&loaded,bytes,sizeof bytes,1)&&loaded.owner==8);
 assert(!memcmp(loaded.best,full.best,WATCH_BOARDS));
 for(int i=0;i<WATCH_BOARDS;i++){
  WatchRecord before=loaded;unsigned char old=bytes[i+1];bytes[i+1]=watchPar[i]-1;
  assert(!watchRecordChunk(&loaded,bytes,sizeof bytes,0)&&!watchRecordChunk(&loaded,bytes,sizeof bytes,1)&&!memcmp(&before,&loaded,sizeof before));
  bytes[i+1]=100;assert(!watchRecordChunk(&loaded,bytes,sizeof bytes,1));bytes[i+1]=old;
 }
 assert(!watchRecordChunk(&loaded,bytes,sizeof bytes-1,1));
 watchRecordReset(&watchRecord,7);WatchRecord before=watchRecord;
 begin();solve(0);switchOwner=1;finish();
 assert(sgPid==8&&!sgDirty&&!toasts&&!memcmp(&before,&watchRecord,sizeof before));switchOwner=0;
 begin();solve(0);finish();assert(sgDirty&&watchRecordPresent(&watchRecord,8)&&!watchRecordPresent(&watchRecord,7));
 puts("Native Gold Watch: all 26 real controller solves, replay without duplicate writes, corrupt record rejection and owner isolation passed");
}
