/* Run the actual main-game wrapper with a mocked menu/episode boundary.
 * It must not erase a saved trip merely because a new visit was cancelled.
 */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#define EWRAM_BSS
static unsigned char sgPid,look[25];
static unsigned short fb[240*160];
static int sgDirty,camSnap,flushes,invalidations,visited,toastCount;
static int picks[4],pickCount,pickAt,reviews;
static const char *resultCard;
static void vsync(void){}
static unsigned short keyNow(void){return 0;}
static void keyFlush(void){flushes++;}
static void liveInvalidate(void){invalidations++;}
static void toast(const char *message){assert(message&&*message);toastCount++;}
static char*slCat(char*d,const char*s){while((*d=*s++))d++;return d;}
static char*slNum(char*d,int v){return d+sprintf(d,"%d",v);}
static int menu(const char *title,const char *const *options,int n){
 assert(title&&*title&&options&&n>=2&&pickAt<pickCount);
 if(!strcmp(title,"SAVED TRAVEL CARD")){assert(n==9&&!strcmp(options[0],"CODE  5ZZZZZZY")&&!strcmp(options[1],"DAY 31  NIGHT")&&!strcmp(options[3],"WALLET  630")&&!strcmp(options[7],"TRAM ENDING SEEN"));reviews++;}
 return picks[pickAt++];
}
#include "../source/ep9link.h"
void ep9NativeVisit(const unsigned char *resident,char *card,const unsigned short *frame){
 assert(resident==look&&frame==fb);
 visited++;
 if(resultCard)memcpy(card,resultCard,9);
}
static void choose(int first,int second,int n,const char *result){
 picks[0]=first;picks[1]=second;pickCount=n;pickAt=0;resultCard=result;
 sgDirty=0;visited=0;
}
int main(void){
 const char *old="22222S3Y",*next="5ZZZZZZY";
 sgPid=0;choose(0,0,0,next);ep9OpenNative();
 assert(!visited&&!sgDirty&&toastCount==1);
 sgPid=7;ep9PassportReset(&ep9Passport,7);
 choose(0,0,0,old);ep9OpenNative();
 assert(visited==1&&sgDirty&&ep9PassportPresent(&ep9Passport,7)&&!strcmp(ep9Passport.code,old));
 choose(0,0,1,0);ep9OpenNative();assert(visited==1&&!sgDirty&&!strcmp(ep9Passport.code,old));
 choose(1,0,2,next);ep9OpenNative();assert(!visited&&!sgDirty&&!strcmp(ep9Passport.code,old));
 choose(1,1,2,0);ep9OpenNative();assert(visited==1&&!sgDirty&&!strcmp(ep9Passport.code,old));
 choose(0,0,1,next);ep9OpenNative();assert(visited==1&&sgDirty&&!strcmp(ep9Passport.code,next));
 choose(2,0,1,old);ep9OpenNative();assert(!visited&&!sgDirty&&!strcmp(ep9Passport.code,next));
 choose(3,-1,3,old);picks[2]=2;Ep9Passport before=ep9Passport;ep9OpenNative();
 assert(reviews==1&&pickAt==3&&!visited&&!sgDirty&&!memcmp(&before,&ep9Passport,sizeof before));
 sgPid=8;choose(0,0,0,old);ep9OpenNative();
 assert(visited==1&&sgDirty&&ep9PassportPresent(&ep9Passport,8)&&!ep9PassportPresent(&ep9Passport,7));
 assert(flushes==10&&invalidations==5&&camSnap);
 puts("Native wrapper: new, resume, cancel, restart confirmation, replacement and player isolation passed");
}
