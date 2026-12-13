/* City, apartment, character editor, relationships and resumable travel cards. */
#ifdef BORE_RESIDENT_TRIP
#include "resident_look.h"
#endif
typedef struct {unsigned day,phase,cash,bond,pet,flat,coat,won[3],end,face,cut;
#ifdef BORE_RESIDENT_TRIP
 unsigned native,resumeStop; /* 0 legacy/home, 1..6 waterfront stop */
 BoreResidentLook resident;
#endif
} Life;
#ifdef BORE_RESIDENT_TRIP
/* The travel code continues to encode only its original 32 bits. On a
   resident visit, the active character always overrides its appearance. */
static void importResident(Life*s,const unsigned char *look){
 if(!look)return;
 s->native=1;s->resident=boreResidentLook(look);
 static const unsigned char coatMap[]={0,1,2,3,2};
 static const unsigned char faceMap[]={0,0,1,2,1,3};
 static const unsigned char cutMap[]={0,2,3,1,1};
 s->coat=coatMap[s->resident.v[5]];
 s->face=faceMap[s->resident.v[3]];
 s->cut=cutMap[s->resident.v[5]];
}
#endif
static const char alphabet[]="23456789ABCDEFGHJKLMNPQRSTUVWXYZ";
static const char*const place[]={"APARTMENT","JO'S CAFE","NEON STAGE","PIER PARK","DISPATCH","LAST TRAM"};
static const char*const timeName[]={"DAWN","NOON","DUSK","NIGHT"};
static const char*const jobs[]={"STAGE","FETCH","ROUTE"};
static const char*const routes[]={"MOVE IN","ON TOUR","KEY RUN"};
static int cap(int a,int b){return a<b?a:b;}
/* 32 bits of progress. The first symbol stores just two bits and the eighth
 * detects transcription errors. No access to main game battery storage. */
static void ticket(const Life*s,char*t){
 unsigned v=s->day|s->phase<<5|s->cash<<7|s->bond<<13|s->pet<<15|s->flat<<16|s->coat<<18|
            s->won[0]<<21|s->won[1]<<23|s->won[2]<<25|s->end<<27|s->face<<28|s->cut<<30;
 unsigned check=9;
#ifdef BORE_RESIDENT_TRIP
 for(int j=6;j>=0;j--){
  unsigned digit=v&31;
  /* Older cards use only the low two bits of the first digit. Store
     a return stop in its three spare bits, without lengthening the code. */
  if(!j&&s->resumeStop<=6)digit|=s->resumeStop<<2;
  t[j]=alphabet[digit];check=check*13+digit;v>>=5;
 }
#else
 for(int j=6;j>=0;j--){t[j]=alphabet[v&31];check=check*13+(v&31);v>>=5;}
#endif
 t[7]=alphabet[check&31];t[8]=0;
}
static int restore(Life*s,const char*t){
 unsigned v=0,check=9;
#ifdef BORE_RESIDENT_TRIP
 unsigned stop=0;
#endif
 for(int j=6;j>=0;j--){
  unsigned i=0;while(i<32&&alphabet[i]!=t[j])i++;
#ifdef BORE_RESIDENT_TRIP
  if(i>=32)return 0;
  if(!j){stop=i>>2;if(stop>6)return 0;}
#else
  if(i>=32||(!j&&i>3))return 0;
#endif
  check=check*13+i;
 }
 if(t[7]!=alphabet[check&31])return 0;
 for(int j=0;j<7;j++){
  unsigned i=0;while(alphabet[i]!=t[j])i++;
#ifdef BORE_RESIDENT_TRIP
  v=v*32+(j?i:i&3);
#else
  v=v*32+i;
#endif
 }
 if(!(v&31))return 0;
#ifdef BORE_RESIDENT_TRIP
 s->resumeStop=stop;
#endif
 s->day=v&31;s->phase=(v>>5)&3;s->cash=(v>>7)&63;s->bond=(v>>13)&3;s->pet=(v>>15)&1;
 s->flat=(v>>16)&3;s->coat=(v>>18)&7;s->won[0]=(v>>21)&3;s->won[1]=(v>>23)&3;
 s->won[2]=(v>>25)&3;s->end=(v>>27)&1;s->face=(v>>28)&3;s->cut=v>>30;
 return 1;
}
#ifndef TRIP_TEST
static int enter(Life*s){
 int cur=0,err=0;char t[9];
 for(int i=0;i<8;i++)t[i]='2';
 t[8]=0;
 for(;;){
  title();panel(8,33,224,95);center(43,"RESUME WITH A TRAVEL CODE",GOLD);
  for(int j=0;j<8;j++){char h[2]={t[j],0};rect(24+j*24,60,22,24,j==cur?MINT:BLUE);
   letters(30+j*24,65,h,j==cur?INK:ICE,2);}
  center(94,err?"CHECK THE CODE AND TRY AGAIN":"LEFT RIGHT MOVE   UP DOWN EDIT",err?PINK:WHITE);
  center(109,"A LOAD    B CANCEL",MINT);
  int k=readkey();if(k&2)return 0;
  if(k&1){if(restore(s,t))return 1;err=1;continue;}
  err=0;
  if(k&48)cur=(cur+(k&16?1:7))&7;
  if(k&192){int i=0;while(alphabet[i]!=t[cur])i++;
 #ifdef BORE_RESIDENT_TRIP
   int n=cur?32:28;
   int digit=i+(k&64?1:n-1);
   if(digit>=n)digit-=n;
   t[cur]=alphabet[digit];
 #else
   t[cur]=alphabet[(i+(k&64?1:31))&(cur?31:3)];
 #endif
  }
 }
}
#endif
/* A route with no remaining errand is ready to board. Use exactly the
   same condition for the desk, notes, and actual departure. */
#ifdef BORE_RESIDENT_TRIP
/* Single source of truth for both map destination and story objective. */
typedef struct {int stop;const char *task;} RouteStep;
static RouteStep routeStep(const Life*s,int route){
 switch(route){
 case 0:
  if(!s->flat){
   if(s->cash<4)return (RouteStep){1,"WORK AT JO'S CAFE"};
   return (RouteStep){0,"BUY A SOFA AT HOME"};
  }
  if(!s->pet)return (RouteStep){3,"FOSTER REX AT PIER PARK"};
  if(s->bond<3)return (RouteStep){1,"VISIT JO'S CAFE TO BOND"};
  break;
 case 1:
  if(!s->won[0])return (RouteStep){2,"WIN A SET AT NEON STAGE"};
  if(!s->bond)return (RouteStep){1,"TALK TO JO AT THE CAFE"};
  break;
 case 2:
  if(!s->won[1])return (RouteStep){3,s->pet?"WIN FETCH AT PIER PARK":"FOSTER REX AT PIER PARK"};
  if(!s->won[2])return (RouteStep){4,"FINISH A DISPATCH ROUTE"};
  break;
 default:return (RouteStep){-1,"NO BOARDING ROUTE"};
 }
 return (RouteStep){5,0};
}
static const char* nextStop(const Life*s,int route){return routeStep(s,route).task;}
#else
static const char* nextStop(const Life*s,int route){
 switch(route){
 case 0:
  if(!s->flat)return "BUY A SOFA AT HOME";
  if(!s->pet)return "FOSTER REX AT PIER PARK";
  if(s->bond<3)return "VISIT JO'S CAFE TO BOND";
  break;
 case 1:
  if(!s->won[0])return "WIN A SET AT NEON STAGE";
  if(!s->bond)return "TALK TO JO AT THE CAFE";
  break;
 case 2:
  if(!s->won[1])return s->pet?"WIN FETCH AT PIER PARK":"FOSTER REX AT PIER PARK";
#ifdef BORE_RESIDENT_TRIP
  if(!s->won[2])return "FINISH A DISPATCH ROUTE";
#else
  if(!s->won[2])return "WIN COURIER AT DISPATCH";
#endif
  break;
 default:return "NO BOARDING ROUTE";
 }
 return 0;
}
#endif
static int unlocked(const Life*s,int i){return !nextStop(s,i);}
static int cafePay(const Life*s){return cap(5,63-(int)s->cash);}
/* The venue preview and actual receipt use exactly the same wage policy.
 * Keep the original caps, encore and furniture bonuses. */
static inline int challengePay(const Life*s,int gameId,int rank,int grade){
 if(gameId<0||gameId>4||rank<0||rank>2||grade<1||grade>2)return 0;
 int pay=(grade==2?9:6)+rank*3;
 if(s->end)pay+=5;
 if(gameId==2&&s->flat>=2)pay+=2;
 if(gameId==0&&s->flat==3)pay+=3;
 return cap(pay,63-(int)s->cash);
}
static void tick(Life*s,int wage){
 if(++s->phase>=4){s->phase=0;s->day=cap(s->day+1,31);}
 s->cash=cap((int)s->cash+wage,63);
}
#ifndef TRIP_TEST
static void look(const Life*s){light(s->phase,s->coat);PAL[44]=s->face+4*s->cut;
#ifdef BORE_RESIDENT_TRIP
 static const unsigned short tones[]={0x5b7f,0x3abf,0x2e19,0x1d93,0x14ec,0x572c};
 PAL[45]=s->native?1+s->resident.v[1]+8*s->resident.v[2]+64*s->resident.v[4]:0;
 PAL[46]=s->native?tones[s->resident.v[0]]:PAL[SKIN];
#endif
}
typedef struct {int x,stops,bag,signedCount,tracked;const char *message;} StreetPage;
typedef struct {StreetPage pages[2];} StreetCache;
static void resetStreet(StreetCache *cache,const Life *s){
 look(s);
 cache->pages[0].x=cache->pages[1].x=-1;
}
static void streetHud(const Life *s,int id){
 rect(0,0,240,14,INK);txt(5,4,"DAY",GRAY);num(29,4,s->day,WHITE);txt(50,4,timeName[s->phase],GOLD);
 txt(91,4,"JO",PINK);
 for(int j=0;j<3;j++){rect(108+6*j,5,4,5,(unsigned)j<s->bond?PINK:SLATE);}
 txt(136,4,s->pet?"REX":"---",s->pet?MINT:SLATE);
 txt(169,4,"CASH",GRAY);num(202,4,s->cash*10,MINT);
 rect(0,130,240,30,INK);rect(0,130,240,1,SLATE);
 txt(6,136,"A ENTER",MINT);txt(65,136,"L/R NEXT STOP",WHITE);
#ifdef BORE_DANNY
 txt(164,136,id==5&&!s->native?"START DANNY":"START NOTES",GOLD);
#else
 txt(164,136,"START NOTES",GOLD);
#endif
 for(int j=0;j<6;j++)rect(6+17*j,150,14,4,j==id?MINT:SLATE);
#ifdef BORE_RESIDENT_TRIP
 txt(119,147,"UP/DOWN TRACK",GRAY);
#else
 txt(119,147,"LEFT RIGHT WALK",GRAY);
#endif
}
static void streetScene(const Life*s,int x,int t,int walking,int sameCamera){
 int id=x/120;
 if(sameCamera){
  /* Only the birds, people, dog, and carried parcels animate in these
     rows. Restore their old pixels on this back page before drawing. */
  shoreRows(x,25,5);shoreRows(x,91,34);birds(t);
 }else panorama(x,t);
 if(x<310)person(321-x,118,1,t/4);
 if(x>427)person(753-x,118,2,t/6);
 if(!s->pet&&x>318&&x<550)dog(561-x,120,t);
 if(s->pet)dog(96,123,t);
 person(120,122,0,walking?t:0);
 int door=60+id*120-x+120;
 if(id==2&&!sameCamera)txt(door-23,67,"LIVE SET",GOLD);
 if(id==0&&s->flat){rect(door-27,91,9,6,ORANGE);rect(door-26,87,7,4,GREEN);}
 int v=door<51?51:door>189?189:door;
 /* The bird band touches only the top row of the fixed stop marker. */
 if(sameCamera){rect(v-41,29,82,1,INK);return;}
 rect(v-41,29,82,14,INK);txt(v-3*len(place[id]),32,place[id],MINT);
 for(int j=0;j<4;j++)rect(v-4+j,43+j,8-2*j,1,MINT);
}
static void street(const Life*s,int x,int t,int walking){
 look(s);streetScene(s,x,t,walking,0);streetHud(s,x/120);
}
static void streetFrame(const Life *s,int x,int t,int walking,StreetCache *cache){
 StreetPage *last=&cache->pages[backIndex()];
 if(last->x<0||last->x/120!=x/120)streetHud(s,x/120);
 streetScene(s,x,t,walking,last->x==x);
 last->x=x;
}
#ifdef BORE_RESIDENT_TRIP
/* Story tracking stays local to the visit, never consumes the travel
   code's save bits, and uses the same destination as the boarding desk. */
static int cycleRoute(int route,int press){
 int index=route+1;
 index=(index+(press&128?1:3))&3;
 return index-1;
}
static void routeHud(const Life*s,int current,int route){
 RouteStep step=routeStep(s,route);
 int right=(step.stop-current+6)%6,left=(current-step.stop+6)%6;
 rect(0,130,240,30,INK);
 txt(6,133,routes[route],GOLD);
 if(current==step.stop)txt(84,133,"A ENTER",MINT);
 else{
  txt(84,133,right==left?"L/R":right<left?"R":"L",MINT);
  num(105,133,right<left?right:left,GOLD);
  txt(123,133,place[step.stop],WHITE);
 }
 txt(6,142,step.task?step.task:"READY TO BOARD",WHITE);
 for(int i=0;i<6;i++)
  rect(6+i*14,152,11,4,i==current?MINT:i==step.stop?GOLD:SLATE);
 txt(96,151,"UP/DOWN ROUTE  START",ICE);
}
#endif
static void story(const char*who,const char*a,const char*b){
 panel(6,91,228,64);txt(14,100,who,GOLD);txt(14,114,a,WHITE);txt(14,126,b,ICE);txt(14,140,"A NEXT",MINT);
 readkey();
}
static void notice(const Life*s,int id,const char*who,const char*a,const char*b){
 street(s,id*120+60,0,0);story(who,a,b);
}
static void home(const Life*s){
 rect(0,14,240,116,BLUE);
 for(int x=0;x<240;x+=16)rect(x,14,2,100,SLATE);
 rect(0,103,240,27,BROWN);rect(0,100,240,4,GOLD);
 for(int i=0;i<3;i++)rect(0,110+i*8,240,1,INK);
 rect(26,34,63,49,INK);
 for(int j=0;j<42;j++)dma(horizon+(j+14)*480+72,page()+120*(37+j)+15,14);
 rect(55,35,3,48,GRAY);rect(27,56,61,3,GRAY);
 rect(21,30,73,4,ORANGE);rect(21,34,8,48,RED);rect(86,34,8,48,RED);
 if(s->flat){
  rect(15,83,81,26,INK);rect(17,84,77,20,PINK);rect(17,95,77,10,RED);
  rect(15,91,9,15,ORANGE);rect(87,91,9,15,ORANGE);rect(26,95,59,3,SKIN);
  rect(26,89,10,7,ICE);
 }
 if(s->flat>=2){
  rect(105,56,3,50,INK);rect(98,104,17,3,DEEP);
  for(int i=0;i<15;i++)rect(99-i/3,49+i,15+2*(i/3),1,i<13?GOLD:ORANGE);
 }
 if(s->flat==3){
  rect(13,110,114,16,PURPLE);rect(21,113,98,9,PINK);rect(24,114,92,7,BLUE);
 }
 person(85,119,0,0);if(s->pet)dog(54,121,0);
}
#ifndef BORE_RESIDENT_TRIP
static void edit(Life*s){
 Life temp=*s;int j=0;
 static const char*const names[]={"FACE","JACKET","COLOR"};
 static const char*const faces[]={"CLASSIC","GLASSES","BEARD","FRECKLES"};
 static const char*const styles[]={"SPORT","PUFFER","DENIM","VEST"};
 for(;;){
  street(&temp,60,0,0);home(&temp);panel(116,18,119,83);
  txt(124,26,"CREATE A BORE",GOLD);
  for(int i=0;i<3;i++){
   int y=43+17*i,c=j==i?INK:WHITE;
   if(i==j)rect(119,y-4,112,15,MINT);
   txt(123,y,names[i],c);
   if(i<2)txt(169,y,i?styles[temp.cut]:faces[temp.face],c);
   else{rect(170,y-1,32,9,43);num(211,y,temp.coat+1,c);}
  }
  rect(0,130,240,30,INK);center(135,"UP DOWN PICK    LEFT RIGHT EDIT",ICE);center(148,"A APPLY    B CANCEL",MINT);
  int k=readkey();if(k&2)return;if(k&1){*s=temp;return;}
  if(k&192)j=(j+(k&128?1:2))%3;
  if(k&48){unsigned*p=j==0?&temp.face:j==1?&temp.cut:&temp.coat;*p=(*p+(k&16?1:7))&(j==2?7:3);}
 }
}
#endif
static int notes(const Life*s){
 char code[9];ticket(s,code);
 rect(0,0,240,160,INK);txt(9,7,s->end?"ENCORE / TRAVEL CODE":"SAN BOREAS / TRAVEL CODE",GOLD);letters(10,20,code,MINT,2);
#ifdef BORE_RESIDENT_TRIP
 if(s->resumeStop&&s->resumeStop<=6){
  txt(10,42,"KEEP CODE / RESUME AT",WHITE);
  txt(140,42,place[s->resumeStop-1],MINT);
 }else txt(10,42,"KEEP THIS CODE TO RESUME YOUR TRIP.",WHITE);
#else
 txt(10,42,"KEEP THIS CODE TO RESUME YOUR TRIP.",WHITE);
#endif
 rect(8,55,224,1,SLATE);txt(10,60,"ROUTE",ICE);txt(72,60,"NEXT STEP",ICE);
 for(int i=0;i<3;i++){
  const char *errand=nextStop(s,i);
  txt(10,72+11*i,routes[i],GOLD);
  txt(72,72+11*i,errand?errand:"READY TO BOARD",errand?WHITE:MINT);
  txt(60+58*i,109,jobs[i],ICE);num(95+58*i,109,s->won[i],WHITE);
 }
 txt(10,109,"BEST LV",GRAY);rect(8,120,224,1,SLATE);
#ifdef BORE_RESIDENT_TRIP
 center(124,"A/B RETURN  STREET UP/DOWN TRACK",MINT);
#else
 center(124,"A OR B RETURN TO THE WATERFRONT",MINT);
#endif
#ifdef BORE_RESIDENT_TRIP
 center(141,s->native?"SELECT RETURN TO YOUR LIFE":"SELECT LEAVE TRIP",PINK);
#else
 center(141,"SELECT EXIT TO BORE TITLE",PINK);
#endif
 int k=readkey();return (k&4)!=0;
}
static void ending(Life*s,int route){
 static const char*const path[]={"THREE TICKETS","OPENING NIGHT","SPECIAL DELIVERY"};
 static const char*const first[]={"REX HAS HIS OWN WINDOW SEAT.","THE MARQUEE FLASHES YOUR NAME.","THE LAST BOX IS ADDRESSED TO YOU."};
 static const char*const second[]={"JO HAS THE KEYS. YOU HAVE A HOME.","JO BOOKED A SECOND SHOW ACROSS TOWN.","INSIDE IS A KEY AND A MAP."};
 s->end=1;
 for(int i=0;i<86;i++){
  rect(0,0,240,160,INK);panorama(460+i*2,i);
  center(4,"NEXT STOP / SAN BOREAS",MINT);
  int a=182-i*2;
  rect(a-2,56,152,62,INK);rect(a,58,148,56,ORANGE);rect(a,59,148,8,RED);
  for(int j=0;j<5;j++){rect(a+5+28*j,69,25,29,DEEP);rect(a+6+28*j,70,23,27,BLUE);}
  person(a+45,97,0,0);if(s->bond)person(a+73,97,1,0);if(s->pet)dog(a+100,97,i);
  txt(a+10,103,"B O R E   /   0 2",INK);
  center(138,path[route],GOLD);present();if(i>12&&keys()&1)break;
 }
 street(s,633,0,0);story(path[route],first[route],second[route]);
 street(s,633,0,0);story("BORE 2  /  SAN BOREAS","THE TRAM DOORS SLIDE OPEN.","YOUR NEW NEIGHBORS ARE WAITING.");
}
static void challenge(Life*s,int id,int rank){
 static const char *const scores[]={"HITS","DISCS","DROPS","SENT","MEALS"};
 static const char *const clear[]={"JO SAVED THE RECORDING.","REX DOES A VICTORY LAP.","THE BOSS ADDS YOU TO THE ROSTER.","THE CONDUCTOR SIGNS YOUR TIMECARD.","JO THANKS YOU FOR THE SHIFT."};
 static const char *const retry[]={"TAP THE SHOWN KEY AT THE STRIPE.","JUMP FOR HIGH DISCS. RUN FOR LOW.","FOLLOW GOLD. BLUE MARKS THE NEXT.","TRACE THE GOLD RAIL TO WANTED.","PICK UP THEN SERVE GOLD TABLE."};
 int j=id==1?4:id-2;
 for(;;){
  int score,total;
  int points=game(j,rank,(s->day-1)*4+s->phase,&score,&total);
  if(points<0)return;
  int pay=0;
  if(points){
   pay=challengePay(s,j,rank,points);
   if(j<3&&s->won[j]<(unsigned)rank+1)s->won[j]=rank+1;
   tick(s,pay);
  }
  street(s,id*120+60,0,0);
  panel(6,91,228,64);
  txt(14,100,points==2?"GREAT RUN!":points?"CLEARED!":"TRY AGAIN / NO TIME OR CASH LOST",points?GOLD:PINK);
  txt(14,114,scores[j],ICE);num(50,114,score,WHITE);txt(67,114,"/",GRAY);num(79,114,total,WHITE);
  txt(135,114,"PAY",ICE);num(162,114,pay*10,MINT);
  txt(14,127,points?clear[j]:retry[j],WHITE);
  txt(14,140,points?"A NEXT  B BACK":"R RETRY SAME COURSE  A/B BACK",MINT);
  int k=readkey();
  if(points||!(k&256))return;
  /* Failed attempts do not change the timetable, ranks or wallet. */
 }
}
#include "ep9_waterfront.h"
#ifdef BORE_RESIDENT_TRIP
#include "ep9_soundcheck.h"
#include "ep9_last_call.h"
#include "ep9_line.h"
#ifdef BORE_DANNY
#include "ep9_steel.h"
#include "ep9_guest.h"
#endif
#endif
static void visitStop(Life*s,int id){
 int row=0,signalLevels=0,cafeLevels=0;
 static const char*const furniture[]={"SOFA / 40","LAMP / 60","RUG / 80","FULLY FITTED"};
 static const char*const furnitureMsg[]={"COME HOME TO REST.","THE LAMP ADDS 20 TO ROUTE PAY.","THE RUG ADDS 30 TO STAGE PAY.","ALL THREE UPGRADES ARE YOURS."};
 static const char*const jo1[]={"I KEPT YOUR OLD TABLE.","MOVING DAY IS COMING UP FAST.","YOU STILL WANT A ROOMMATE.","THE KEYS ARE IN MY APRON."};
 static const char*const jo2[]={"BRING A SONG TO THE NEON STAGE.","PICK A SOFA. I'LL BRING THE MUGS.","GET REX AND I'LL PACK THE VAN!","MEET ME AT THE LAST TRAM."};
 for(;;){
  int rank=id==2||id==4||(id==3&&s->pet)||signalLevels||cafeLevels;
  int desk=id==5&&!signalLevels,count=desk||id==4||(id==1&&!cafeLevels)?4:3;
  int gameId=cafeLevels?4:id-2;
  const char*rows[4]={"EASY","NORMAL","EXPERT","SIGNAL BOX"};
  const char*hint=s->end?"ENCORE / EXTRA 50 PER WIN":"BEAT ANY LEVEL TO EARN CASH.";
  if(!id){
#ifdef BORE_RESIDENT_TRIP
#ifdef BORE_DANNY
   if(!s->native){
    rows[0]="CREATE A BORE";hint=row?furnitureMsg[s->flat]:"YOUR LOOK TRAVELS WITH YOUR TICKET.";
   }else
#endif
   {
   rows[0]="CHECK IN";
   hint=!row?(s->native?"YOUR ACTIVE BORE / LOOK LOCKED":"GUEST TRIP / LOOK LOCKED"):furnitureMsg[s->flat];
   }
#else
   rows[0]="CREATE A BORE";hint=furnitureMsg[s->flat];
#endif
   rows[1]=furniture[s->flat];rows[2]="SLEEP";
  }
  if(id==1&&!cafeLevels){
   static const char*const shifts[]={"WALLET FULL","WORK / 10","WORK / 20","WORK / 30","WORK / 40","WORK / 50"};
   rows[0]="TALK TO JO";rows[1]=shifts[cafePay(s)];rows[2]="COOK / 20";rows[3]="TABLE SERVICE";
   hint=row==3?"WALK, COLLECT AND SERVE MEALS.":row==1?"ACTUAL PAY FITS YOUR WALLET.":"A MEAL BRINGS YOU CLOSER.";
  }
  if(id==3&&!s->pet){rows[0]="ADOPT / 150";rows[1]="FOSTER FREE";rows[2]="VISIT REX";hint="BOTH HOMES UNLOCK FETCH.";}
  if(id==4){rows[3]="WATERFRONT RUN";if(row==3)hint="PICK UP AND DELIVER A LIVE MANIFEST.";}
  if(desk){
   for(int i=0;i<3;i++)rows[i]=routes[i];
   hint=row==3?"WORK THE PLATFORM SWITCHES FOR PAY.":nextStop(s,row);
   if(!hint)hint="READY TO BOARD. A TO LEAVE.";
  }
  if(signalLevels)hint=row==0?"6 TRAINS / ONE WRONG STOP ALLOWED":row==1?"8 TRAINS / LESS TIME PER TRAIN":"10 TRAINS / FASTEST DEPARTURES";
#ifndef EP9_SMOKE
  else if(rank&&row<3)hint=mg_schedule_name((s->day-1)*4+s->phase,gameId);
#endif
  street(s,id*120+60,0,0);
  if(!id)home(s);
  else{
   /* Redraw unobstructed scenery behind the venue sheet. */
   panorama(60+120*id,0);
   person(150,122,0,0);if(s->pet||id==3)dog(169,122,0);
   if(id==1||id==4)person(132,119,id==1?1:2,0);
   if(id==2)txt(131,67,"LIVE",GOLD);
  }
  int px=id?6:112;
  panel(px,19,121,count==4?91:75);txt(px+8,28,signalLevels?"SIGNAL BOX":cafeLevels?"TABLE SERVICE":place[id],GOLD);
  for(int j=0;j<count;j++){
   int y=44+j*16;if(j==row)rect(px+4,y-4,113,15,MINT);
   txt(px+8,y,rows[j],row==j?INK:WHITE);
   if((rank&&id>=2&&id<=4&&s->won[id-2]>(unsigned)j)||(desk&&j<3&&unlocked(s,j)))txt(px+103,y,"!",row==j?INK:GOLD);
  }
  if(rank&&row<3){
   rect(0,114,240,15,INK);txt(8,118,"CLEAR PAY",ICE);num(69,118,challengePay(s,gameId,row,1)*10,MINT);
   txt(121,118,"GREAT PAY",ICE);num(182,118,challengePay(s,gameId,row,2)*10,GOLD);
  }
  rect(0,130,240,30,INK);center(135,hint,WHITE);
#ifdef BORE_RESIDENT_TRIP
  if(desk){
   rect(0,114,240,16,INK);
#ifdef BORE_DANNY
   center(118,"START DANNY STEEL   L NIGHT LINE",GOLD);
#else
   center(118,"L NIGHT LINE",GOLD);
#endif
  }
  center(148,desk?"A PICK   SELECT LAST CALL   B BACK":id==2?"A PLAY  SELECT SOUNDCHECK  B BACK":"UP DOWN PICK   A GO   B BACK",MINT);
#else
  center(148,"UP DOWN PICK   A GO   B BACK",MINT);
#endif
  int k=readkey();
#ifdef BORE_RESIDENT_TRIP
#ifdef BORE_DANNY
  if(desk&&(k&8)){boardSteel(s);return;}
#endif
  if(desk&&(k&512)){nightLine(s);return;}
  if(desk&&(k&4)){lastCall(s);return;}
  if(id==2&&(k&4)){soundcheck(s);return;}
#endif
  if(k&2){if(signalLevels||cafeLevels){signalLevels=cafeLevels=0;row=3;continue;}return;}
  if(k&192)row=(row+(k&128?1:count-1))%count;
  if(!(k&1))continue;
  if(desk&&row==3){signalLevels=1;row=0;continue;}
  if(id==1&&!cafeLevels&&row==3){cafeLevels=1;row=0;continue;}
  if(id==4&&row==3){waterfrontRun(s);return;}
  if(rank){challenge(s,id,row);return;}
  if(id==0){
   if(!row){
#ifdef BORE_RESIDENT_TRIP
#ifdef BORE_DANNY
    if(!s->native){guestStudio(s);return;}
#endif
    notice(s,0,"HOME","THE APARTMENT IS YOURS FOR THE TRIP.","YOUR BORE'S LOOK STAYS THE SAME.");
#else
    edit(s);
#endif
    return;
   }
   if(row==2){s->day=cap(s->day+1,31);s->phase=0;return;}
   if(s->flat==3)continue;
   if(s->cash<4+s->flat*2){notice(s,0,"FURNITURE SHOP","YOU NEED A LITTLE MORE CASH.","TRY A SHIFT AT JO'S CAFE.");return;}
   tick(s,-4-2*(int)s->flat);s->flat++;
   street(s,60,0,0);home(s);story("HOME DELIVERY","YOU FOUND THE PERFECT SPOT.",s->flat==1?"NOW THERE IS ROOM FOR JO.":s->flat==2?"ROUTE PAY GOES UP BY 20.":"STAGE PAY GOES UP BY 30.");return;
  }
  if(id==1){
   if(row==1){
    static const char*const paid[]={"","YOU RECEIVED 10.","YOU RECEIVED 20.","YOU RECEIVED 30.","YOU RECEIVED 40.","YOU RECEIVED 50."};
    int pay=cafePay(s);
    if(!pay){notice(s,1,"JO","YOUR WALLET IS FULL.","BUY SOMETHING FOR THE APARTMENT.");return;}
    tick(s,pay);notice(s,1,"JO","YOU CLEARED THE BREAKFAST RUSH.",paid[pay]);return;
   }
   if(row==2&&s->cash<2){notice(s,1,"JO","WE NEED 20 FOR GROCERIES.","A SHIFT HERE PAYS 50.");return;}
   int was=s->bond;
   s->bond=cap(3,s->bond+(row==2?2:1));tick(s,row==2?-2:0);
   notice(s,1,"JO",jo1[was],jo2[was]);return;
  }
  if(id==3){
   if(row==2){notice(s,3,"PIER PARK","REX BRINGS OVER A FRISBEE.","FOSTER OR ADOPT HIM TO PLAY.");return;}
   if(!row&&s->cash<15){notice(s,3,"ADOPTION DESK","ADOPTION COSTS 150.","FOSTERING IS FREE. REX CAN STAY.");return;}
   s->pet=1;tick(s,row?0:-15);
   if(!row)s->bond=cap(3,s->bond+1);
   notice(s,3,row?"FOSTER FAMILY":"ADOPTION DAY","REX WILL WALK HOME WITH YOU.",row?"COME BACK TO THE PARK FOR FETCH.":"JO HELPED WITH THE PAPERWORK.");return;
  }
  if(id==5&&unlocked(s,row)){ending(s,row);return;}
 }
}
#if defined(BORE_LINKED_TRIP)
static void tripResident(const unsigned char *resident,char *savedCard){
#elif defined(BORE_RESIDENT_TRIP)
static void tripResident(const unsigned char *resident){
#else
static void trip(void){
#endif
 for(;;){
  Life s;for(unsigned j=0;j<sizeof(s);j++)((volatile B*)&s)[j]=0;
  s.cash=6;s.day=1;
#ifdef BORE_LINKED_TRIP
  int resumed=savedCard&&restore(&s,savedCard);
#endif
#ifdef BORE_RESIDENT_TRIP
  importResident(&s,resident);look(&s);
#else
  light(2,0);PAL[44]=0;
#endif
#ifdef BORE_DANNY
  if(fromSteel()&&steelTicket(&s)){
   look(&s);
   steelArrival(&s);
  }else
#endif
  {
  title();
#ifdef BORE_LINKED_TRIP
  if(resumed){rect(0,132,240,12,INK);center(134,"A CONTINUE / SELECT IMPORT CODE",MINT);}
#endif
  int k=readkey();
  if(k&2)return;
  if(k&4){
   if(!enter(&s))continue;
#ifdef BORE_RESIDENT_TRIP
   importResident(&s,resident);
#endif
  }
#ifdef BORE_DANNY
  else if((k&8)&&!s.native){
   if(!guestStudio(&s))continue;
  }
#endif
  else if(k&1){
#ifdef BORE_LINKED_TRIP
   if(!resumed)
#endif
   notice(&s,0,"A NOTE FROM JO","THE LAST TRAM IS STILL RUNNING.","FIND ME AT THE CAFE.  R NEXT STOP.");
  }else continue;
  }
  int x=60,t=0,prev=keys();
#ifdef BORE_RESIDENT_TRIP
  if(s.resumeStop)x=60+120*(s.resumeStop-1);
  int route=-1;
#endif
  StreetCache cache;resetStreet(&cache,&s);
  for(;;){
   int held=keys(),press=held&~prev;prev=held;
   x=streetMove(x,held,press);
#ifdef BORE_DANNY
   if(x/120==5&&!s.native&&(press&8)){
    boardSteel(&s);prev=keys();resetStreet(&cache,&s);
   }else
#endif
   if(press&1){visitStop(&s,x/120);prev=keys();resetStreet(&cache,&s);}
#ifdef BORE_RESIDENT_TRIP
   else if(press&14){
    s.resumeStop=(unsigned)(x/120)+1;
    if(notes(&s)){
#ifdef BORE_LINKED_TRIP
     if(savedCard)ticket(&s,savedCard);
#endif
     return;
    }prev=keys();resetStreet(&cache,&s);
   }
#else
   else if(press&14){if(notes(&s))return;prev=keys();resetStreet(&cache,&s);}
#endif
#ifdef BORE_RESIDENT_TRIP
   else if(press&192){route=cycleRoute(route,press);resetStreet(&cache,&s);}
   int previousX=cache.pages[backIndex()].x;
   streetFrame(&s,x,t++,held&48,&cache);
   if(route>=0&&(previousX<0||previousX/120!=x/120))routeHud(&s,x/120,route);
   present();
#else
   streetFrame(&s,x,t++,held&48,&cache);present();
#endif
  }
 }
}
#ifdef BORE_LINKED_TRIP
#ifdef EP9_LINK_TEST
static void trip(void){tripResident(0,0);}
#endif
#elif defined(BORE_RESIDENT_TRIP)
static void trip(void){tripResident(0);}
#endif
#endif
