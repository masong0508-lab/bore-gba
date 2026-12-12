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
enum {LK_HSTYLE,LK_HAT,LK_BEARD,LK_GLASS,LK_EYES,LK_TOPSTY,LK_N};
static u8 look[LK_N]={2,1,0,3,4,2};
static u16 base[7]={0,RGB(24,19,12),0,0,0,RGB(8,4,2),RGB(12,20,25)};
static WatchRecord watchRecord;
static u8 sgPid=7;
static int sgDirty,frames,toasts,switchOwner,portraitFrames,journalFrames,reverseDraw,reverseGold;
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
static void text(int x,int y,const char*s,u16 c,int scale){(void)c;(void)scale;assert(x>=0&&y>=0&&y<160&&s);if(!strcmp(s,"WATCH PORTRAIT"))portraitFrames++;if(!strcmp(s,"WATCH JOURNAL"))journalFrames++;if(y==8)reverseDraw=!strncmp(s,"REVERSE WATCH",13);if(y==130&&reverseDraw&&!strcmp(s,"GOLD  A NEXT"))reverseGold++;}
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
static void solveReverse(int level){
 const EpiWatch*d=&ewDeck[level];unsigned state=d->start;int steps=0;
 while(state!=d->goal){
  int hint;assert(ewModeDistance(d,state,1,&hint)>0&&hint>=0&&hint<d->n);
  push(K_SEL);push(K_A);state=ewModeTurn(state,d->mask[hint],1);steps++;
 }
 assert(steps==ewModePar(d,1));
}
static void finish(void){buttons[count++]=K_B;exEpiWatch(0);assert(at==count&&frames>0);}
static void portraitCheck(void){
    u8 style[EPH_ROWS],before[EPH_ROWS],savedLook[LK_N];memcpy(savedLook,look,LK_N);
    ephSeed(style,look[0],look[1],look[2],look[3],look[4],look[5]);
    memcpy(before,style,sizeof style);
    int countOptions=0;
    for(int i=0;i<EPH_ROWS;i++)for(int option=0;option<ephCount[i];option++){
        style[i]=(u8)option;ephPortrait(21,43,4,style,base[1],base[5],base[6]);
        ephPortrait(214,5,1,style,base[1],base[5],base[6]);countOptions++;
    }
    memcpy(style,before,sizeof style);
    begin();count=1;push(K_RIGHT);push(K_DOWN);push(K_LEFT);buttons[count++]=K_A;
    ephEdit(style,base[1],base[5],base[6]);assert(at==count&&style[0]==(before[0]+1)%ephCount[0]&&style[1]==(before[1]+ephCount[1]-1)%ephCount[1]);
    memcpy(before,style,sizeof style);
    begin();count=1;push(K_RIGHT);buttons[count++]=K_B;ephEdit(style,base[1],base[5],base[6]);assert(at==count&&!memcmp(before,style,sizeof style));
    assert(!memcmp(savedLook,look,LK_N));
    printf("%d original Watch portrait options rendered at both scales, apply/cancel preserved resident\n",countOptions);
}
int main(void){
 portraitCheck();
 for(int i=0;i<20;i++)xmEpi[i].nm="CHAPTER";
 watchRecordReset(&watchRecord,sgPid);
 WatchRecord empty=watchRecord;
 begin();reverseGold=0;push(K_START);push(K_RIGHT);push(K_A);
 for(int i=0;i<WATCH_BOARDS;i++){solveReverse(i);if(i+1<WATCH_BOARDS)push(K_A);}
 finish();assert(reverseGold==WATCH_BOARDS&&!sgDirty&&!toasts&&!memcmp(&empty,&watchRecord,sizeof empty));
 /* Open the journal mid-solve, browse and cancel, then finish at par. */
 begin();
 for(unsigned state=ewDeck[0].start;state!=ewDeck[0].goal;){
  int hint;assert(ewDistance(&ewDeck[0],state,&hint)>0);
  push(K_SEL);push(K_A);state=ewTurn(state,ewDeck[0].mask[hint]);
  if(state!=ewDeck[0].goal){push(K_START);push(K_RIGHT);push(K_R);push(K_B);}
 }
 finish();assert(sgDirty&&watchRecord.best[0]==watchPar[0]&&journalFrames>0);
 watchRecordReset(&watchRecord,sgPid);
 begin();push(K_START);push(K_UP);push(K_A);solve(25);finish();
 assert(sgDirty&&watchRecord.best[25]==watchPar[25]&&watchRecordSolved(&watchRecord)==1);
 begin();push(K_START);push(K_SEL);push(K_A);solve(1);finish();
 assert(sgDirty&&watchRecord.best[1]==watchPar[1]&&watchRecordSolved(&watchRecord)==2);
 watchRecordReset(&watchRecord,sgPid);
 begin();
 for(int i=0;i<WATCH_BOARDS;i++){solve(i);if(i+1<WATCH_BOARDS)push(K_A);}
 finish();assert(sgDirty&&toasts==1&&watchRecordSolved(&watchRecord)==26&&watchRecordGold(&watchRecord)==26);
 assert(watchRecordPresent(&watchRecord,7)&&!watchRecordPresent(&watchRecord,8));
 WatchRecord full=watchRecord;
 begin();solve(0);finish();assert(!sgDirty&&!toasts&&!memcmp(&full,&watchRecord,sizeof full));
 begin();push(K_START);push(K_START);push(K_RIGHT);push(K_A);push(K_B);solve(0);finish();assert(!sgDirty&&!toasts&&!memcmp(&full,&watchRecord,sizeof full)&&portraitFrames>0);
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
 puts("Native Gold Watch: all 26 real controller solves, direct journal selection, cancel-preserved turns, portrait isolation, replay without duplicate writes and owner isolation passed");
}
