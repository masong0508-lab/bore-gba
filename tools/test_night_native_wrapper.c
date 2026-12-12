/* Run the real native warehouse wrapper with a deterministic visit boundary. */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#define EWRAM_BSS
typedef long long money_t;
static money_t simMoney=20000;
static unsigned char sgPid=7,look[25];
static unsigned short fb[240*160],REG_DISPCNT=0x3443,REG_KEYINPUT=0x3ff;
static int sgDirty,camSnap,visits,credits,events,flushes,redraws;
static int review,keysAt,frames,zonesSeen,menuCalls,seenWages,seenClean;
static unsigned short keys[16];
enum { K_A=1,K_B=2,K_START=8,K_RIGHT=16,K_LEFT=32,K_R=256,K_L=512,GOLD=1,WHITE=2,DIMC=3 };
static unsigned short keyNow(void){assert(keysAt<16);return keys[keysAt++];}
static char*slCat(char*d,const char*s){while((*d=*s++))d++;return d;}
static char*slNum(char*d,int n){return d+sprintf(d,"%d",n);}
static void box(int x,int y,int w,int h){assert(x>=0&&y>=0&&x+w<=240&&y+h<=160);}
static void text(int x,int y,const char*s,int c,int scale){
 (void)c;(void)scale;assert(x>=0&&y>=0&&y<160);
 if(y==36){static const char*const zones[]={"DOCKS","DEPOT","VAULT","TOWER","ANNEX"};for(int i=0;i<5;i++)if(!strncmp(s,zones[i],strlen(zones[i])))zonesSeen|=1<<i;}
 if(!strcmp(s,"WAGES STILL AVAILABLE 2900"))seenWages++;
 if(y==62&&x==153&&!strcmp(s,"CLEAN"))seenClean++;
}
static int menu(const char*t,const char*const*items,int n){
 assert(!strcmp(t,"Doin' BorverTime")&&n==3&&!strcmp(items[1],"VIEW BAY RECORDS"));
 if(review)return menuCalls++?2:1;
 return 0;
}
enum { SE_CASH=1 };
static void simMoneyAdd(money_t n){simMoney+=n;credits++;}
static int simMoneyI(void){return (int)simMoney;}
static void simEventV(int e,int n){assert(e==SE_CASH&&n==simMoney);events++;}
static void vsync(void){}
static void keyFlush(void){flushes++;}
static void liveInvalidate(void){redraws++;}
static void uiPresent(void){if(review)frames++;}
static void sfxPlay(int n){(void)n;}
static void toast(const char *s){assert(s&&*s);}
#include "../source/nightlink.h"
static int action;
void nightNativeVisit(NightProgress *p){
 assert(REG_DISPCNT==0x0403);
 assert(nightNativeFrame()==fb&&nightNativeLook()==look);
 visits++;
 if(action==1){assert(!p->best[0]);p->best[0]=6;}
 if(action==2){assert(p->best[0]==6);p->best[0]=4;p->gold|=1;}
 if(action==3){assert(p->best[0]==4);p->clean|=1;}
 if(action==4){p->best[0]=1;sgPid++;}
 if(action==5){p->clean=0;}
}
int main(void){
 nightRecordReset(&nightRecord,7);
 action=1;nightOpenNative();assert(simMoney==20050&&sgDirty&&credits==1);
 sgDirty=0;action=0;nightOpenNative();assert(simMoney==20050&&!sgDirty);
 action=2;nightOpenNative();assert(simMoney==20075&&sgDirty&&credits==2);
 action=3;nightOpenNative();assert(simMoney==20100&&credits==3);
 NightProgress prior=nightRecord.progress;
 review=1;sgDirty=0;keysAt=frames=zonesSeen=menuCalls=seenWages=seenClean=0;
 unsigned short script[]={0,0,K_R,0,K_R,0,K_R,0,K_R,0,K_B};memcpy(keys,script,sizeof script);
 nightOpenNative();
 assert(keysAt==sizeof script/sizeof *script&&frames==5&&zonesSeen==31&&seenWages==5&&seenClean==1);
 assert(menuCalls==2&&visits==4&&simMoney==20100&&!sgDirty&&nightProgressEqual(&prior,&nightRecord.progress));
 review=0;
 sgDirty=0;action=5;nightOpenNative();assert(simMoney==20100&&!sgDirty);
 assert(nightProgressEqual(&prior,&nightRecord.progress));
 unsigned char data[NIGHT_RECORD_BYTES];
 for(int i=0;i<NIGHT_RECORD_BYTES;i++)data[i]=nightRecordByte(&prior,i);
 nightRecordReset(&nightRecord,7);
 assert(nightRecordChunk(&nightRecord,data,sizeof data,1));
 action=0;nightOpenNative();assert(simMoney==20100&&!sgDirty);
 action=4;nightOpenNative();assert(sgPid==8&&!sgDirty&&credits==3&&events==3);
 assert(nightRecord.owner==7&&nightProgressEqual(&prior,&nightRecord.progress));
 assert(REG_DISPCNT==0x3443&&visits==7&&flushes==14&&redraws==7&&camSnap);
 sgPid=0;nightOpenNative();assert(visits==7);
 sgPid=8;REG_DISPCNT=0x404;nightOpenNative();assert(visits==7);
 puts("Native warehouse wrapper: wallet, saved replay, five-zone record review, remaining wages, resident ownership and display return passed");
}
