/* Play the actual stop menus and rounds with a scripted keypad. The host
 * supplies the GBA drawing primitives and records the visible text. */
#include <stdio.h>
#include <assert.h>
#include <string.h>
typedef unsigned char B;
enum { INK,DEEP,BLUE,SKY,ICE,WHITE,GOLD,ORANGE,RED,PINK,PURPLE,TEAL,
       MINT,GREEN,SKIN,BROWN,GRAY,SLATE };
static unsigned short PAL[256],back[240*160/2];
static const B horizon[480*160];
static char lines[160][42],cards[96][42];
static unsigned short* page(void){return back;}
static void rect(int x,int y,int w,int h,int c){
 (void)c;
 int left=x<0?0:x/6,right=(x+w)/6;
 if(right>40)right=40;
 if(right>left)for(int i=y<0?0:y;i<y+h&&i<160;i++)memset(lines[i]+left,' ',right-left);
}
static void light(int phase,int coat){(void)phase;(void)coat;}
static void panorama(int x,int y){(void)x;(void)y;}
static void shoreRows(int x,int y,int n){(void)x;(void)y;(void)n;}
static void birds(int tick){(void)tick;}
static void title(void){}
static void person(int x,int y,int look,int step){(void)x;(void)y;(void)look;(void)step;}
static void dog(int x,int y,int step){(void)x;(void)y;(void)step;}
static void dma(const void*src,void*dst,int words){memcpy(dst,src,words*4);}
static void panel(int x,int y,int w,int h){rect(x,y,w,h,INK);}
static int len(const char*s){return (int)strlen(s);}
static void txt(int x,int y,const char*s,int color){
 (void)color;
 if(x<0||y<0||y>=160)return;
 for(int column=x/6;column<40&&*s;column++)lines[y][column]=*s++;
}
static void num(int x,int y,int n,int color){char s[16];snprintf(s,sizeof s,"%d",n);txt(x,y,s,color);}
static void center(int y,const char*s,int c){txt(120-3*len(s),y,s,c);}
static void letters(int x,int y,const char*s,int c,int z){(void)z;txt(x,y,s,c);}
static int buttons[2400],frame,menu[96],used,count;
static const char *replayLabel="travel";
static const char *wantedSite,*wantedShoulder;
static int wantedDistance,sawDirection,retryShift,retryFrame;
static int backIndex(void){return frame&1;}
static int keys(void){return buttons[frame];}
static void present(void){
 if(wantedSite&&strstr(lines[134],wantedSite)){
  char side[4];int stops;
  if(sscanf(lines[134],"%3s %d",side,&stops)==2&&
     !strcmp(side,wantedShoulder)&&stops==wantedDistance)sawDirection=1;
 }
 if(++frame>=2400){fprintf(stderr,"Replay timed out: %s, menu %d/%d, HUD %.40s / %.40s\n",replayLabel,used,count,lines[134],lines[148]);assert(frame<2400);}
}
static void (*playNext)(int);
static int readkey(void){
 assert(used<count && "the stop must return after the scripted actions");
 memcpy(cards[used],lines[100],sizeof cards[used]);
 int key=menu[used++];
 if(playNext)playNext(key);
 if(retryShift&&(key&256)&&strstr(lines[100],"TRY AGAIN")){
  retryFrame=frame;
  int start=frame,side=0,points[2]={0};
  static const int timetable[]={3,1,4,2,3,4};
  memset(buttons,0,sizeof buttons);
  if(retryShift==2){buttons[start+1]=2;return key;}
  buttons[start+2]=1;
  for(int i=0;i<6;i++){
   int target=timetable[i]-1,t=start+5+24*i;
   assert(t+4<2400);
   if(side!=target/2)buttons[t]=64;
   side=target/2;
   if(points[side]!=target%2)buttons[t+2]=side?16:32;
   points[side]=target%2;buttons[t+4]=1;
  }
 }
 return key;
}
#include "ep9_games.h"
#ifdef BORE_LINKED_TRIP
#define EP9_LINK_TEST 1
#endif
#include "ep9_trip.h"

static void inputs(const int *actions,int n){
 assert(n>=0&&n<=(int)(sizeof menu/sizeof menu[0]));
 memcpy(menu,actions,n*sizeof *actions);count=n;used=frame=0;
 memset(buttons,0,sizeof buttons);buttons[2]=1;
 for(int y=0;y<160;y++){memset(lines[y],' ',40);lines[y][40]=0;}
}
static int screen_has(const char *text){
 for(int y=0;y<160;y++)if(strstr(lines[y],text))return 1;
 return 0;
}
static void signal_receipt(int score,int total,int pay){
 int credited,correct,trains;
 assert(sscanf(lines[114]," SENT %d / %d PAY %d",&correct,&trains,&credited)==3);
 assert(credited==pay&&correct==score&&trains==total);
}
static void send_trains(const int *platform,int n){
 int side=0,points[2]={0};
 for(int i=0;i<n;i++){
  int target=platform[i]-1,t=5+24*i;
  if(side!=target/2)buttons[t]=64;
  side=target/2;
  if(points[side]!=target%2)buttons[t+2]=side?16:32;
  points[side]=target%2;buttons[t+4]=1;
 }
}
static void tram_shift(void){
 Life s={.day=1,.cash=6};
 int play_easy[]={64,1,1,1};
 inputs(play_easy,4);
 send_trains((int[]){3,1,4,2,3,4},6);
 visitStop(&s,5);
 assert(s.cash==15&&s.phase==1&&used==count);
 assert(screen_has("GREAT"));signal_receipt(6,6,90);
 for(int i=0;i<3;i++)assert(!s.won[i]&&!unlocked(&s,i));

 /* The next shift uses the following timetable. A single wrong train
    pays an ordinary wage, and the capped wallet credits only available space. */
 s.cash=61;
 inputs(play_easy,4);
 send_trains((int[]){2,4,2,3,4,1},6);
 visitStop(&s,5);
 assert(s.cash==63&&s.phase==2&&!s.end);
 assert(screen_has("CLEARED"));signal_receipt(5,6,20);
 Life before=s;
 inputs(play_easy,4);visitStop(&s,5); /* clock sends two trains to the wrong stop */
 assert(!memcmp(&s,&before,sizeof s)&&used==4);
 inputs(play_easy,3);buttons[10]=2;visitStop(&s,5);
 assert(!memcmp(&s,&before,sizeof s)&&used==3);
 inputs((int[]){64,1,2,2},4);visitStop(&s,5); /* leave level picker, then the stop */
 assert(!memcmp(&s,&before,sizeof s)&&used==4);

 /* Encore at the day cap, with a furnished flat and old ranks already set. */
 s=(Life){.day=31,.phase=3,.end=1,.flat=3,.won={2,1,3}};
 inputs((int[]){64,1,64,1,1},5);
 send_trains((int[]){3,2,1,3,1,4,2,3,4,1},10);
 visitStop(&s,5);
 assert(s.day==31&&s.phase==0&&s.cash==20&&s.end==1&&used==5);
 assert(s.won[0]==2&&s.won[1]==1&&s.won[2]==3);
 signal_receipt(10,10,200);
}
static void replay_failed_shift(void){
 Life start={.day=1,.cash=6},s=start;
 inputs((int[]){64,1,1,256,1},5);
 retryShift=1;retryFrame=0;visitStop(&s,5);retryShift=0;
 assert(retryFrame>0&&used==count&&strstr(cards[3],"TRY AGAIN"));
 assert(s.day==1&&s.phase==1&&s.cash==15);signal_receipt(6,6,90);
 s=start;inputs((int[]){64,1,1,256},4);
 retryShift=2;retryFrame=0;visitStop(&s,5);retryShift=0;
 assert(retryFrame>0&&used==count&&!memcmp(&s,&start,sizeof s));
 puts("Last Tram failed shift retry: same timetable, one successful payout and cancelled retry preserve state");
}
static void cafe_wages(void){
 for(int cash=0;cash<=63;cash++){
  Life s={.day=1,.phase=3,.cash=(unsigned)cash};
  int expected=63-cash<5?63-cash:5;
  assert(cafePay(&s)==expected);
  inputs((int[]){128,1,1},3);visitStop(&s,1);
  assert(used==count&&s.cash==(unsigned)(cash+expected));
  if(expected){assert(s.phase==0&&s.day==2);char receipt[32];snprintf(receipt,sizeof receipt,"YOU RECEIVED %d.",expected*10);assert(screen_has(receipt));}
  else assert(s.phase==3&&s.day==1&&screen_has("YOUR WALLET IS FULL."));
 }
}
static void cafe_service(void){
 static const int stops[]={4,7,10};
 static const int tickets[]={0,2,1,0,1,2};
 int keys[]={64,1,1,1}; /* Cafe fourth entry, Easy, receipt. */
 Life s={.day=1,.cash=6};
 inputs(keys,4);
 int at=1,t=4; /* Release the start press before the first pickup. */
 for(int i=0;i<6;i++){
  int destinations[]={1,stops[tickets[i]]};
  for(int j=0;j<2;j++){
   int dest=destinations[j];
   while(at!=dest){
    int key=at/4<dest/4?128:at/4>dest/4?64:at%4<dest%4?16:32;
    for(int f=0;f<6;f++)buttons[t++]=key;
    at+=key==128?4:key==64?-4:key==16?1:-1;
   }
   buttons[t++]=1;t++;
  }
 }
 visitStop(&s,1);
 assert(used==count&&s.phase==1&&s.cash==15&&!s.won[0]&&!s.won[1]&&!s.won[2]&&!s.bond);
 assert(screen_has("GREAT RUN!")&&screen_has("MEALS")&&screen_has("JO THANKS YOU"));
 Life before=s;
 inputs((int[]){64,1,2,2},4);visitStop(&s,1);
 assert(used==count&&!memcmp(&s,&before,sizeof s));
 inputs((int[]){64,1,1},3);buttons[20]=2;visitStop(&s,1);
 assert(used==count&&!memcmp(&s,&before,sizeof s));
 inputs((int[]){64,1,1,1},4);visitStop(&s,1);
 assert(used==count&&!memcmp(&s,&before,sizeof s)&&screen_has("NO TIME OR CASH LOST"));
 puts("Cafe venue: played shift, ordinary capped pay, no story rank, cancelled menu/round and failure isolation passed");
}
static void challenge_quotes(void){
 int checks=0;
 for(int id=0;id<5;id++)for(int rank=0;rank<3;rank++)
 for(int grade=0;grade<=2;grade++)for(int cash=0;cash<64;cash++)
 for(int flat=0;flat<4;flat++)for(int end=0;end<2;end++){
  Life s={.day=9,.cash=(unsigned)cash,.flat=(unsigned)flat,.end=(unsigned)end};
  Life before=s;
  int want=grade?6+3*(grade-1)+3*rank+5*end+(id==2&&flat>=2?2:0)+(id==0&&flat==3?3:0):0;
  if(want>63-cash)want=63-cash;
  assert(challengePay(&s,id,rank,grade)==want&&!memcmp(&s,&before,sizeof s));
  checks++;
 }
 /* Real difficulty menus at all three timetable positions. Cancel the
    menu after reading the advertised payouts; don't start a game. */
 for(int id=2;id<=4;id++)for(int rank=0;rank<3;rank++)for(int set=0;set<3;set++){
  Life s={.day=1,.phase=(unsigned)set,.cash=60,.flat=3,.end=1,.pet=1};
  Life before=s;int script[]={128,128,2};
  inputs(script+2-rank,rank+1);visitStop(&s,id);
  int clear,great;
  assert(sscanf(lines[118]," CLEAR PAY %d GREAT PAY %d",&clear,&great)==2);
  assert(clear==30&&great==30&&used==count&&!memcmp(&before,&s,sizeof s));
  assert(screen_has(mg_schedule_name((unsigned)set,id-2)));
 }
 printf("EP9 venue quotes: %d pure grade/bonus/wallet cases and 27 real schedule/menu previews passed\n",checks);
}
static void board_routes(void){
 Life s={.day=1,.cash=6};
 inputs((int[]){1},1);assert(!notes(&s));
 assert(screen_has("MOVE IN")&&screen_has("ON TOUR")&&screen_has("KEY RUN")&&screen_has("FOSTER"));
 for(int route=0;route<3;route++){
  int cmd[4]={128,128,1,2};
  inputs(cmd+2-route,route+2);visitStop(&s,5);
  assert(!s.end&&used==count);
 }
 s.pet=s.flat=s.won[0]=s.won[1]=1;
 inputs((int[]){1},1);assert(!notes(&s));
 assert(screen_has("CAFE")&&screen_has("DISPATCH")&&!screen_has("FOSTER"));
 s.flat=s.pet=1;s.bond=3;s.won[0]=s.won[1]=s.won[2]=2;
 assert(!unlocked(&s,-1)&&!unlocked(&s,3));
 for(int route=0;route<3;route++){
  s.end=0;
  int cmd[5]={128,128,1,1,1};
  inputs(cmd+2-route,route+3);visitStop(&s,5);
  assert(s.end&&used==count);
  const char* endingName[]={"THREE TICKETS","OPENING NIGHT","SPECIAL DELIVERY"};
  assert(strstr(cards[count-2],endingName[route]));
 }
}
/* Real Dispatch desk, contract selection, street controls, and receipts.
   A copies a parcel only at its sender and delivers it only at its addressee. */
static void drive_waterfront(const char *route){
 int t=4;
 memset(buttons,0,sizeof buttons);
 for(;*route;route++,t+=2){
  if(*route=='<'){ /* walk over the boundary from the middle of Dispatch */
   for(int step=0;step<16;step++)buttons[t++]=32;
  }
  if(*route=='R')buttons[t]=256;
  if(*route=='L')buttons[t]=512;
  if(*route=='A')buttons[t]=1;
  if(*route=='B')buttons[t]=2;
  if(*route=='M')buttons[t]=8;
 }
}
static void waterfront_contracts(void){
 static const char *const express[]={"RRALARRARRARA","RRARRRALARRRALA","LALALALALALA","RRRARALALALALA","ALALARARRALA","RARALLALLARRAA"};
 assert(sizeof express/sizeof *express==CO_MANIFEST_N);
 for(int contract=0;contract<CO_MANIFEST_N;contract++){
  Life s={.day=1,.cash=6};
  int keys[12]={64,1};for(int j=0;j<contract;j++)keys[2+j]=128;
  keys[2+contract]=keys[3+contract]=1;
  replayLabel=manifests[contract].name;
  inputs(keys,4+contract);drive_waterfront(express[contract]);visitStop(&s,4);
  assert(s.phase==1&&s.cash==18&&used==count);
#ifdef BORE_RESIDENT_TRIP
  assert(screen_has("EXPRESS")&&s.won[2]==2&&!unlocked(&s,2));
  assert(screen_has("COURIER QUALIFIED"));
  s.won[1]=1;assert(unlocked(&s,2));
  char code[9];Life restored={0};ticket(&s,code);
  assert(restore(&restored,code)&&unlocked(&restored,2));
#else
  assert(screen_has("EXPRESS")&&!s.won[2]&&!unlocked(&s,2));
#endif
 }
 /* The final delivery itself costs no crossings. Use the entire
    standard budget, arrive at Dispatch carrying the final parcel,
    exchange, then sign off. No duplicate payment. */
 {
  Life late={.day=1,.cash=6};
  int keys[]={64,1,64,1,1}; /* Up from first wraps to Homeward Run. */
  replayLabel="Homeward Run full budget";
  inputs(keys,5);drive_waterfront("LRLRRARALLALLARRAA");visitStop(&late,4);
  assert(late.day==1&&late.phase==1&&late.cash==15&&used==count);
  assert(screen_has("ROUTE DELIVERED")&&!screen_has("EXPRESS"));
 }
 Life s={.day=31,.phase=3,.cash=31,.flat=2,.end=1,.won={2,0,1}};
 int desk[]={64,1,1,1};
 inputs(desk,4);drive_waterfront("LRLRRRALARRARRARA");visitStop(&s,4);
 assert(s.phase==0&&s.day==31&&s.cash==47&&s.won[2]==1);
 assert(!screen_has("EXPRESS")&&screen_has("DELIVERED"));
 Life before=s;
 inputs(desk,4);drive_waterfront("AAAAALRLRLRLRLRLR");visitStop(&s,4);
 assert(!memcmp(&s,&before,sizeof s)&&screen_has("SHIFT CLOSED"));
 inputs((int[]){64,1,1,2,1},5);drive_waterfront("MB");visitStop(&s,4);
 assert(!memcmp(&s,&before,sizeof s)&&used==count);
 inputs((int[]){64,1,2},3);visitStop(&s,4);
 assert(!memcmp(&s,&before,sizeof s)&&used==count);

 /* Normal walking counts the same stop crossing as a shoulder hop. Open
    and close the manifest twice, and keep the shift after the quit prompt. */
 s.cash=62;
 /* Explicitly select Night Mail (third contract); Up now wraps to the
    sixth contract, not the third. Keep the original walking replay. */
 replayLabel="Night Mail walking and manifest replay";
 inputs((int[]){64,1,128,128,1,2,1,2,1},9);
 drive_waterfront("<AMMBLALALALALA");visitStop(&s,4);
#ifdef BORE_RESIDENT_TRIP
 assert(s.phase==1&&s.day==31&&s.cash==63&&s.won[2]==2);
#else
 assert(s.phase==1&&s.day==31&&s.cash==63&&s.won[2]==1);
#endif
 assert(screen_has("EXPRESS")&&screen_has("PAY  10")&&used==count);
 replayLabel="travel";
}
#ifdef BORE_RESIDENT_TRIP
static void waterfront_progression(void){
 Courier r={.manifest=&manifests[0],.stops=9,.signedCount=3};
 Life s={.day=1,.cash=6,.won={0,1,0}};
 inputs((int[]){1},1);contractReceipt(&s,&r,540,1);
 assert(s.won[2]==1&&unlocked(&s,2)&&s.cash==15);
 assert(screen_has("COURIER QUALIFIED"));
 s.won[2]=3;r.stops=8;
 inputs((int[]){1},1);contractReceipt(&s,&r,540,1);
 assert(s.won[2]==3);
 Life before=s;r.signedCount=2;
 inputs((int[]){1},1);contractReceipt(&s,&r,540,0);
 assert(!memcmp(&before,&s,sizeof s));
 r.stops=3;manifestCard(&r,0,0);
 assert(strstr(lines[34],"EXPRESS LEFT")&&strstr(lines[34],"5"));
 r.stops=9;manifestCard(&r,0,0);
 assert(strstr(lines[34],"--"));
}
#endif
static void waterfront_bag(void){
 Courier r={.manifest=&manifests[0]};
 exchange(&r,2); /* No pickup and no parcel addressed here. */
 assert(!r.bag&&!r.signedCount);
 exchange(&r,1);exchange(&r,1);exchange(&r,5);exchange(&r,0);
 assert(r.bag==2&&!r.signedCount&&r.status[1]==AWAITING_PICKUP);
 assert(strstr(r.feedback,"BAG FULL"));
 exchange(&r,3);exchange(&r,3);exchange(&r,0);
 assert(r.bag==2&&r.signedCount==1&&r.status[1]==IN_BAG);
 exchange(&r,5);exchange(&r,1);exchange(&r,1);
 assert(!r.bag&&r.signedCount==3);

 r=(Courier){.manifest=&manifests[1]};
 exchange(&r,0);exchange(&r,3); /* A full bag with both parcels for Neon Stage. */
 exchange(&r,2);
 assert(r.bag==1&&r.signedCount==2&&r.status[0]==IN_BAG);
 assert(strstr(r.feedback,"SIGNED AND LOADED"));
}
static void waybill_directions(void){
 /* Select Lunch Tin at Dispatch. Its sender is two R hops away via the tram. */
 Life s={.day=1,.cash=6},before=s;
 inputs((int[]){64,1,1,128,128,1,1},7);
 drive_waterfront("MB");
 wantedSite="APARTMENT";wantedShoulder="R";wantedDistance=2;sawDirection=0;
 visitStop(&s,4);
 assert(sawDirection&&used==count&&!memcmp(&before,&s,sizeof s));
 wantedSite=0;

 /* Pinning a parcel leaves both other errands available. At capacity,
    the tracked pickup explains which action will free a slot. */
 Courier r={.manifest=&manifests[0],.tracked=2};
 exchange(&r,1);exchange(&r,5);
 StreetCache cache;resetStreet(&cache,&s);
 deliveryStreet(&s,&r,60,0,0,&cache);
 assert(r.bag==2&&r.tracked==2&&screen_has("BAG FULL"));
 assert(strstr(lines[134],"JO'S CAFE")&&strstr(lines[134],"DROP AT"));
 char shoulder[4];int hops;
 assert(sscanf(lines[134],"%3s %d",shoulder,&hops)==2&&!strcmp(shoulder,"R")&&hops==1);
 deliveryStreet(&s,&r,300,0,0,&cache); /* equidistant recipients: earlier waybill wins */
 assert(strstr(lines[134],"PIER PARK")&&strstr(lines[134],"DROP AT"));
 deliveryStreet(&s,&r,420,0,0,&cache);
 assert(strstr(lines[134],"A DELIVER")&&strstr(lines[134],"BREAKFAST BOX"));
 exchange(&r,3);
 deliveryStreet(&s,&r,420,0,0,&cache);
 assert(r.tracked==2&&r.bag==1&&strstr(lines[134],"PICK UP")&&strstr(lines[134],"APARTMENT"));
 assert(!strstr(lines[148],"BAG FULL"));
 exchange(&r,0);
 assert(r.status[1]==IN_BAG&&r.tracked==2);
 exchange(&r,5);assert(r.status[1]==SIGNED&&!r.tracked);

 /* Skip the two signed waybills. B discards the highlighted change, A
    selects auto guidance. START also closes without applying a change. */
 inputs((int[]){128,1},2);liveManifest(&r);assert(r.tracked==3);
 inputs((int[]){128,2},2);liveManifest(&r);assert(r.tracked==3);
 inputs((int[]){128,8},2);liveManifest(&r);assert(r.tracked==3);
 inputs((int[]){128,1},2);liveManifest(&r);assert(!r.tracked);
 exchange(&r,1);assert(r.signedCount==3);
 inputs((int[]){128,64,1},3);liveManifest(&r);assert(!r.tracked);
}
/* Exhaustively exercise the real courier state machine, including all
   combinations of pickups/deliveries, every stop, and every legal pin.
   A full bag must never guide the player to an unavailable pickup. */
static int courierState(const Courier*r){return r->status[0]+3*r->status[1]+9*r->status[2];}
static Courier courierFrom(const Manifest*m,int state){
 Courier r={.manifest=m};
 for(int i=0;i<3;i++){r.status[i]=state%3;state/=3;r.bag+=r.status[i]==IN_BAG;r.signedCount+=r.status[i]==SIGNED;}
 return r;
}
/* Independent forward shortest-path search using production exchange. */
static int courierReference(const Courier*r,int stop){
 int dist[162],done[162]={0};
 for(int i=0;i<162;i++)dist[i]=1000;
 dist[6*courierState(r)+stop]=0;
 for(int step=0;step<162;step++){
  int at=-1,best=1000;
  for(int i=0;i<162;i++)if(!done[i]&&dist[i]<best){at=i;best=dist[i];}
  if(at<0)return -1;
  if(at==26*6+4)return best;
  done[at]=1;
  int state=at/6,p=at%6;
  Courier current=courierFrom(r->manifest,state);
  exchange(&current,p);
  int edges[]={6*courierState(&current)+p,6*state+(p+1)%6,6*state+(p+5)%6};
  for(int i=0;i<3;i++){int cost=best+(i!=0);if(cost<dist[edges[i]])dist[edges[i]]=cost;}
 }
 return -1;
}
static void courier_planner(void){
 int checked=0;
 for(int m=0;m<CO_MANIFEST_N;m++)for(int state=0;state<27;state++)for(int stop=0;stop<6;stop++){
  Courier r=courierFrom(&manifests[m],state),before=r;
  int plan=courierPlan(&r,stop);
  if(r.bag>2){assert(plan==255);continue;}
  int need=courierReference(&r,stop);
  assert(need>=0&&need==(plan&31)&&!memcmp(&r,&before,sizeof r));
  int pos=stop,hops=0,actions=0;
  for(;;){
   assert(++actions<40);
   int next=courierPlan(&r,pos),action=next>>5;
   assert((next&31)==need-hops);
   if(action==CO_SIGNOFF){assert(pos==4&&r.signedCount==3&&hops==need);break;}
   if(action==CO_EXCHANGE){int previous=courierState(&r);exchange(&r,pos);assert(courierState(&r)>previous);}
   else{assert(action==CO_RIGHT||action==CO_LEFT);pos=(pos+(action==CO_RIGHT?1:5))%6;hops++;}
  }
  checked++;
 }
 assert(checked==156*CO_MANIFEST_N);
 for(int m=0;m<CO_MANIFEST_N;m++){
  Courier r={.manifest=&manifests[m]};int plan=courierPlan(&r,4);
  assert((plan&31)==r.manifest->express);
  manifestCard(&r,1,0);assert(screen_has("RETURN TO DISPATCH / MIN"));
  routeBudget(&r,4);assert(screen_has("EXPRESS OK"));
  r.stops=1;routeBudget(&r,4);assert(screen_has("STANDARD ONLY"));
  r.stops=5;routeBudget(&r,4);assert(screen_has("OUT OF ROUTE"));
 }
 printf("Waterfront planner: %d legal states, optimal stop counts, bag capacity and full return paths verified\n",checked);
}
static void waterfront_state_matrix(void){
 int cases=0;
 for(unsigned m=0;m<sizeof manifests/sizeof manifests[0];m++){
  for(int state=0;state<27;state++){
   Courier start={.manifest=&manifests[m]};
   int digits=state;
   for(int i=0;i<3;i++){
    start.status[i]=digits%3;digits/=3;
    start.bag+=start.status[i]==IN_BAG;
    start.signedCount+=start.status[i]==SIGNED;
   }
   if(start.bag>2)continue;
   for(int pin=0;pin<=3;pin++){
    if(pin&&start.status[pin-1]==SIGNED)continue;
    start.tracked=pin;
    for(int stop=0;stop<6;stop++){
     int expected=pin-1;
     if(pin&&start.bag==2&&start.status[pin-1]==AWAITING_PICKUP){
      int best=7;
      for(int i=0;i<3;i++)if(start.status[i]==IN_BAG){
       int dest=start.manifest->parcel[i].to;
       int clockwise=(dest-stop+6)%6;
       int counter=(stop-dest+6)%6;
       int hops=clockwise<counter?clockwise:counter;
       if(hops<best){best=hops;expected=i;}
      }
      assert(expected>=0&&start.status[expected]==IN_BAG);
     }
     assert(pinTarget(&start,stop)==expected);
     Courier r=start;
     exchange(&r,stop);
     int bag=0,signedCount=0;
     for(int i=0;i<3;i++){
      assert(r.status[i]>=start.status[i]&&r.status[i]<=SIGNED);
      if(start.status[i]==SIGNED)assert(r.status[i]==SIGNED);
      if(start.status[i]==IN_BAG)
       assert(r.status[i]==(start.manifest->parcel[i].to==stop?SIGNED:IN_BAG));
      if(start.status[i]==AWAITING_PICKUP&&r.status[i]!=AWAITING_PICKUP)
       assert(r.status[i]==IN_BAG&&start.manifest->parcel[i].from==stop);
      bag+=r.status[i]==IN_BAG;signedCount+=r.status[i]==SIGNED;
     }
     assert(r.bag==bag&&bag<=2&&r.signedCount==signedCount);
     assert(r.tracked==(pin&&r.status[pin-1]!=SIGNED?pin:0));
     if(pin&&r.tracked&&r.bag<2)assert(pinTarget(&r,stop)==pin-1);
     /* Revisiting the same address cannot sign or load a parcel twice. */
     Courier again=r;exchange(&again,stop);
     assert(again.bag==r.bag&&again.signedCount==r.signedCount&&again.tracked==r.tracked);
     assert(!memcmp(again.status,r.status,sizeof r.status));
     cases++;
    }
   }
  }
 }
 assert(cases==462*CO_MANIFEST_N);
}
#ifdef BORE_RESIDENT_TRIP
static void return_locations(void){
 unsigned seed=0x524f5554;
 for(int j=0;j<1024;j++){
  seed=seed*1664525u+1013904223u;
  Life a={.day=1+seed%31,.phase=(seed>>5)&3,.cash=(seed>>7)&63,
          .bond=(seed>>13)&3,.pet=(seed>>15)&1,.flat=(seed>>16)&3,
          .coat=(seed>>18)&7,.won={(seed>>21)&3,(seed>>23)&3,(seed>>25)&3},
          .end=(seed>>27)&1,.face=(seed>>28)&3,.cut=seed>>30};
  for(unsigned stop=1;stop<=6;stop++){
   char code[9];a.resumeStop=stop;
   ticket(&a,code);
   Life b={0};assert(restore(&b,code));
   assert(!memcmp(&a,&b,sizeof a));
   assert(((unsigned)(strchr(alphabet,code[0])-alphabet)>>2)==stop);
   for(int k=0;k<8;k++){
    char old=code[k];
    code[k]=alphabet[(strchr(alphabet,old)-alphabet+1)&31];
    assert(!restore(&b,code)&&!memcmp(&a,&b,sizeof a));
    code[k]=old;
   }
   if(!j){
    inputs((int[]){4},1);assert(notes(&a));
    assert(screen_has(place[stop-1]));
   }
  }
 }
 Life legacy={.resumeStop=6};
 assert(restore(&legacy,"22222S3Y")&&legacy.resumeStop==0&&legacy.day==1);
 puts("6144 return-location round trips and 49152 single-symbol typo checks passed");
}
static void story_route_guide(void){
 Life s={.day=1};
 assert(routeStep(&s,0).stop==1&&!unlocked(&s,0));
 s.cash=4;assert(routeStep(&s,0).stop==0);
 s.flat=1;assert(routeStep(&s,0).stop==3);
 s.pet=1;assert(routeStep(&s,0).stop==1);
 s.bond=3;assert(routeStep(&s,0).stop==5&&unlocked(&s,0));
 assert(routeStep(&s,1).stop==2);
 s.won[0]=1;s.bond=0;assert(routeStep(&s,1).stop==1);
 s.bond=1;assert(routeStep(&s,1).stop==5&&unlocked(&s,1));
 assert(routeStep(&s,2).stop==3);
 s.won[1]=1;assert(routeStep(&s,2).stop==4);
 s.won[2]=1;assert(routeStep(&s,2).stop==5&&unlocked(&s,2));
 assert(routeStep(&s,-1).stop==-1&&routeStep(&s,3).stop==-1);
 int route=-1;
 for(int j=0;j<4;j++){route=cycleRoute(route,128);assert(route==(j+1)%4-1);}
 for(int j=0;j<4;j++){route=cycleRoute(route,64);assert(route==((3-j)&3)-1);}
 Life before=s;
 for(int r=0;r<3;r++)for(int at=0;at<6;at++){
  routeHud(&s,at,r);
  assert(strstr(lines[142],r?"READY TO BOARD":"VISIT JO'S CAFE TO BOND"));
 }
 s.bond=3;routeHud(&s,5,0);assert(strstr(lines[133],"A ENTER"));
 s=before;assert(!memcmp(&before,&s,sizeof s));
}
static void resident_continuity(void){
 unsigned seed=5;
 for(int j=0;j<1024;j++){
  unsigned char native[25],original[25];
  for(int i=0;i<25;i++){seed=seed*1664525u+1013904223u;native[i]=(B)(seed>>24);}
  memcpy(original,native,sizeof native);
  Life a={.day=17,.phase=3,.cash=45,.bond=2,.pet=1,.flat=3,.won={1,2,3},.end=1},b={0};
  importResident(&a,native);
  assert(a.native&&a.coat<8&&a.face<4&&a.cut<4);
  BoreResidentLook projected=boreResidentLook(native);
  assert(!memcmp(&a.resident,&projected,sizeof projected));
  assert(!memcmp(native,original,sizeof native));
  char code[9];ticket(&a,code);
  assert(restore(&b,code)&&!b.native);
  importResident(&b,native);
  assert(b.day==a.day&&b.phase==a.phase&&b.cash==a.cash&&b.bond==a.bond&&b.pet==a.pet&&b.flat==a.flat);
  assert(!memcmp(b.won,a.won,sizeof a.won)&&b.end==a.end);
  assert(b.coat==a.coat&&b.face==a.face&&b.cut==a.cut&&b.native);
  assert(!memcmp(&a.resident,&b.resident,sizeof a.resident));
  if(!j){
   Life before=a;
   inputs((int[]){1,1},2);visitStop(&a,0);
   assert(used==count&&screen_has("LOOK STAYS THE SAME"));
   assert(!memcmp(&before,&a,sizeof a));
  }
 }
 inputs((int[]){1,1,4},3);memset(buttons,0,sizeof buttons);
 buttons[1]=256;buttons[3]=8;trip();
 assert(used==count&&strstr(cards[1],"A NOTE FROM JO")&&screen_has("JO'S CAFE"));
}
#include "test_ep9_path.h"
/* The host plays the actual timed rounds from the venue sheet. No
   substitution of results. Fresh input per job keeps frame counts bounded. */
static int shiftIndex,shiftLevel,shiftClock,shiftCard,shiftFail,shiftQuit,failAt,missTrain;
static void playShift(int key){
 static const int jobs[3][3]={{4,0,3},{4,2,3},{2,0,3}};
 if(key!=1&&key!=256)return;
 if(screen_has("SHIFT COMPLETE")||screen_has("RUN ENDED"))return;
 int job=jobs[shiftCard][shiftIndex],at=job==4,t=4;
 MgRound g={.level=shiftLevel,.timetable=shiftClock};
 frame=0;memset(buttons,0,sizeof buttons);buttons[2]=1;
 if(shiftQuit==shiftIndex){buttons[8]=2;return;}
 if(shiftFail&&shiftIndex==failAt){shiftFail--;return;}
 shiftIndex++;
 if(job==4){
  for(int i=0;i<6+shiftLevel*2;i++)for(int drop=0;drop<2;drop++){
   int dest=drop?mgCafeTables[mg_cafe_table(&g,i)]:1;
   while(at!=dest){
    int k=at/4<dest/4?128:at/4>dest/4?64:at%4<dest%4?16:32;
    for(int j=0;j<6;j++)buttons[t++]=k;
    at+=k==128?4:k==64?-4:k==16?1:-1;
   }
   buttons[t++]=1;t++;
  }
 }else if(job==0){
  for(int i=0;i<12+shiftLevel*4;i++)buttons[3+mg_beat(&g,i)]=(int[]){32,64,16,1}[mg_stage_lane(&g,i)];
 }else if(job==2){
  t=3;
  for(int i=0;i<4+shiftLevel*2;i++){
   int dest=mg_stop(&g,i);
   while(at!=dest){
    int k=step(at,dest);
    for(int j=0;j<8;j++)buttons[t++]=k;
    at+=k==128?7:k==64?-7:k==16?1:-1;
   }
  }
 }else{
  int destinations[10];
  for(int i=0;i<6+shiftLevel*2;i++)destinations[i]=1+mg_platform(&g,i);
  if(missTrain)destinations[0]=destinations[0]%4+1;
  send_trains(destinations,6+shiftLevel*2);
 }
}
#include "test_ep9_line.h"
#include "danny/link.h"
static void round_trip(void){
 for(int cash=0;cash<=63;cash++){
  Life before={.day=9,.cash=cash,.phase=1,.pet=1,.flat=2,.bond=2,.resumeStop=6},after={0};
  char code[9];ticket(&before,code);
  assert(restore(&after,code)&&after.cash==cash&&after.resumeStop==6);
  assert(!steelReward(cash,STEEL_FULL|STEEL_GUEST));
  int reward=steelReward(cash,STEEL_STAMP);
  assert(reward==cap(3,63-cash));
  after.cash+=reward;
  ticket(&after,code);
  assert(restore(&before,code)&&before.cash==cash+reward&&before.pet&&before.day==9&&before.phase==1);
 }
}
static void last_call_replays(void){
 Life s={.day=1,.cash=6},before=s;
 inputs((int[]){4,2},2);visitStop(&s,5);
 assert(used==2&&screen_has("LAST CALL")&&screen_has("ONE RETRY")&&!memcmp(&before,&s,sizeof s));
 playNext=playShift;
 shiftQuit=-1;
 for(int card=0;card<3;card++)for(int level=0;level<3;level++)for(int clock=0;clock<12;clock++){
  s=(Life){.day=1+clock/4,.phase=clock%4,.cash=6,.won={2,0,1},.resumeStop=3};
  shiftIndex=0;shiftClock=clock;shiftLevel=level;shiftCard=card;
  int keys[12]={4},n=1;
  if(card)keys[n++]=card==1?16:32;
  if(level)keys[n++]=level==1?128:64;
  for(int i=0;i<4;i++)keys[n++]=1;
  inputs(keys,n);visitStop(&s,5);
  assert(used==n&&shiftIndex==3&&screen_has("SHIFT COMPLETE"));
  assert(s.cash==6+24+6*level+9&&s.day==1+(clock+1)/4&&s.phase==(clock+1)%4);
  assert(s.won[0]==2&&!s.won[1]&&s.won[2]==1&&s.resumeStop==3);
 }
 shiftClock=shiftLevel=shiftCard=shiftIndex=0;shiftFail=1;
 s=(Life){.day=1,.cash=60,.end=1};
 inputs((int[]){4,1,256,1,1,1},6);visitStop(&s,5);
 assert(used==6&&screen_has("SHIFT COMPLETE")&&s.phase==1&&s.cash==63);
 s=before;shiftIndex=0;shiftFail=2;
 inputs((int[]){4,1,256,1},4);visitStop(&s,5);
 assert(used==4&&screen_has("RUN ENDED")&&!memcmp(&before,&s,sizeof s));
 /* A late retry keeps both earlier scores. One signal error earns a
    normal clear instead of the third bonus. B acknowledges the receipt. */
 for(int job=1;job<3;job++){
  s=before;shiftIndex=0;failAt=job;shiftFail=1;missTrain=1;
  int keys[]={4,1,1,1,1,2};keys[2+job]=256;
  inputs(keys,6);visitStop(&s,5);
  assert(used==6&&shiftIndex==3&&s.cash==36&&s.phase==1);
  assert(screen_has("SHIFT COMPLETE")&&screen_has("RETRY USED")&&screen_has("300"));
 }
 /* One retry for the whole shift. Losing again voids the previous grades. */
 s=before;shiftIndex=0;shiftFail=2;missTrain=0;
 inputs((int[]){4,1,1,1,256,2},6);visitStop(&s,5);
 assert(used==6&&shiftIndex==2&&screen_has("RUN ENDED")&&!memcmp(&s,&before,sizeof s));
 for(int job=0;job<3;job++){
  shiftIndex=0;shiftQuit=job;
  inputs((int[]){4,1,1,1},job+2);visitStop(&s,5);
  assert(used==count&&!memcmp(&s,&before,sizeof s));
 }
 playNext=0;
 puts("Last Call: 108 complete three-job shifts, retry, loss, three cancellations and capped pay passed");
}
/* Independent transfer charts, indexed by the first cue in the set. Upper
   case moves a unit left across that pair, lower case moves a unit right. */
static void soundcheck_replay(void){
 static const char *const chart[3][3]={
  {"Ac","aabbC","ABABABBC"},{"abb","ABABABBC","abbcc"},{"AABBC","abbcc","aabbC"}
 };
 for(int first=0;first<3;first++)for(int extra=0;extra<2;extra++){
  int keys[96]={4,1},n=2;
  Life s={.day=1,.cash=6,.phase=first};
  if(first==2&&extra)s.cash=62;
  if(first==1&&!extra){s.flat=3;s.end=1;}
  if(extra){keys[n++]=64;keys[n++]=128;} /* legal, two transfers over par */
  else{keys[n++]=64;keys[n++]=512;} /* one undo restores the transfer budget */
  for(int cue=0;cue<3;cue++){
   int pair=0;
   for(const char *p=chart[first][cue];*p;p++){
    int left=*p<'a',next=*p-(left?'A':'a');
    while(pair<next){keys[n++]=16;pair++;}
    while(pair>next){keys[n++]=32;pair--;}
    keys[n++]=left?64:128;
   }
   keys[n++]=1;
  }
  keys[n++]=1;
  inputs(keys,n);visitStop(&s,2);
  unsigned wallet=first==2&&extra?63:first==1&&!extra?26:extra?15:18;
  assert(used==count&&s.phase==(unsigned)(first+1)&&s.cash==wallet);
  assert(!s.won[0]&&!s.won[1]&&!s.won[2]&&!s.bond&&s.end==(unsigned)(first==1&&!extra));
  assert(screen_has(extra?"SET READY":"STUDIO GRADE"));
 }
 Life s={.day=9,.phase=1,.cash=15,.won={2,1,3}},before=s;
 inputs((int[]){4,2},2);visitStop(&s,2);assert(used==count&&!memcmp(&before,&s,sizeof s));
 inputs((int[]){4,1,64,2},4);visitStop(&s,2);assert(used==count&&!memcmp(&before,&s,sizeof s));
 /* Day 1 cue 1 has par two, four transfers available. Lock an unfinished
    mix at the limit, retry from the receipt, then leave the fresh board. */
 s.phase=0;s.day=1;before=s;
 inputs((int[]){4,1,64,128,64,128,1,256,2},9);visitStop(&s,2);
 assert(used==count&&!memcmp(&before,&s,sizeof s));
 puts("Neon Stage Soundcheck: six scored sets, all cue rotations, one-move undo, capped and encore wages, cancellation and retry passed");
}
#endif
#ifdef BORE_LINKED_TRIP
static void native_saved_visit(void){
 unsigned char lookData[25]={0};
 Life start={.day=9,.phase=2,.cash=34,.bond=3,.pet=1,.flat=2,.won={2,1,3},.end=1,.resumeStop=5};
 char card[9],old[9];ticket(&start,card);memcpy(old,card,9);
 inputs((int[]){2},1);tripResident(lookData,card);
 assert(!memcmp(card,old,9)&&used==count);
 /* Continue at Dispatch, hop to the tram, and exit through Notes.
    Every nonappearance field and the new location must survive. */
 inputs((int[]){1,4},2);memset(buttons,0,sizeof buttons);
 buttons[1]=256;buttons[3]=8;
 tripResident(lookData,card);
 Life resumed={0};assert(restore(&resumed,card));
 assert(resumed.day==start.day&&resumed.phase==start.phase&&resumed.cash==start.cash);
 assert(resumed.bond==start.bond&&resumed.pet==start.pet&&resumed.flat==start.flat);
 assert(!memcmp(resumed.won,start.won,sizeof start.won)&&resumed.end==start.end);
 assert(resumed.resumeStop==6&&used==count&&screen_has("LAST TRAM"));
 puts("Linked episode: cancel preserves previous card; saved visit resumes and records the next stop");
}
#endif
int main(void){
#ifdef BORE_LINKED_TRIP
 native_saved_visit();
#endif
#ifdef BORE_RESIDENT_TRIP
 round_trip();night_line_tests();last_call_replays();soundcheck_replay();resident_continuity();waterfront_progression();story_route_guide();return_locations();
#endif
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
 tick(&a,5);assert(a.cash==63&&a.day==2&&a.phase==0);
 a.flat=a.pet=1;a.bond=3;assert(unlocked(&a,0));
 a.won[0]=a.won[1]=1;assert(unlocked(&a,1)&&!unlocked(&a,2));
 a.won[2]=2;assert(unlocked(&a,2));
 char code[9];
 assert(restore(&a,"22222S3Y")&&a.day==1&&a.cash==6);
 assert(restore(&a,"5ZZZZZZY")&&a.day==31&&a.cash==63&&a.phase==3&&a.cut==3&&a.won[2]==3);
 ticket(&a,code);assert(strcmp(code,"5ZZZZZZY")==0);
 cafe_wages();cafe_service();challenge_quotes();tram_shift();replay_failed_shift();board_routes();waterfront_contracts();waterfront_bag();waybill_directions();waterfront_state_matrix();courier_planner();
 inputs((int[]){2},1);trip();assert(used==1);
 puts("8192 round trips, 65536 single-symbol typos, legacy codes, signal shifts, three boarding routes and six waterfront manifests and 2772 bag/pin/stop cases passed");
}
