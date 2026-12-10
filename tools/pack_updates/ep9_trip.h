/* City, apartment, active resident, relationships and resumable travel cards. */
typedef struct {unsigned day,phase,cash,bond,pet,flat,coat,won[3],end,face,cut;} Life;
static const char alphabet[]="23456789ABCDEFGHJKLMNPQRSTUVWXYZ";
static const char*const place[]={"APARTMENT","JO'S CAFE","NEON STAGE","PIER PARK","DISPATCH","LAST TRAM"};
static const char*const timeName[]={"DAWN","NOON","DUSK","NIGHT"};
static const char*const jobs[]={"STAGE","FETCH","ROUTE"};
static int cap(int a,int b){return a<b?a:b;}
/* 32 bits of progress. The first symbol stores just two bits and the eighth
 * detects transcription errors. No access to main game battery storage. */
static void ticket(const Life*s,char*t){
 unsigned v=s->day|s->phase<<5|s->cash<<7|s->bond<<13|s->pet<<15|s->flat<<16|s->coat<<18|
            s->won[0]<<21|s->won[1]<<23|s->won[2]<<25|s->end<<27|s->face<<28|s->cut<<30;
 unsigned check=9;
 for(int j=6;j>=0;j--){t[j]=alphabet[v&31];check=check*13+(v&31);v>>=5;}
 t[7]=alphabet[check&31];t[8]=0;
}
static int restore(Life*s,const char*t){
 unsigned v=0,check=9;
 for(int j=6;j>=0;j--){
  unsigned i=0;while(i<32&&alphabet[i]!=t[j])i++;
  if(i>=32||(!j&&i>3))return 0;
  check=check*13+i;
 }
 if(t[7]!=alphabet[check&31])return 0;
 for(int j=0;j<7;j++){
  unsigned i=0;while(alphabet[i]!=t[j])i++;
  v=v*32+i;
 }
 if(!(v&31))return 0;
 s->day=v&31;s->phase=(v>>5)&3;s->cash=(v>>7)&63;s->bond=(v>>13)&3;s->pet=(v>>15)&1;
 s->flat=(v>>16)&3;s->coat=(v>>18)&7;s->won[0]=(v>>21)&3;s->won[1]=(v>>23)&3;
 s->won[2]=(v>>25)&3;s->end=(v>>27)&1;s->face=(v>>28)&3;s->cut=v>>30;
 return 1;
}
#ifndef TRIP_TEST
static int enter(Life*s){
 int cur=0,err=0;char t[9];
 for(int i=0;i<8;i++)t[i]='2';t[8]=0;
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
   t[cur]=alphabet[(i+(k&64?1:31))&(cur?31:3)];}
 }
}
#endif
static int unlocked(const Life*s,int i){
 return !i?(s->flat&&s->bond==3&&s->pet):i==1?(s->won[0]&&s->bond>=1):(s->won[1]&&s->won[2]);
}
static void tick(Life*s){
 if(++s->phase>=4){s->phase=0;s->day=cap(s->day+1,31);}
}
/* Old ticket bits remain decodable but cannot restore a balance or
   override the resident. Only new actions call the live-wallet adapter. */
static void retire_legacy_look(Life*s){s->cash=s->coat=s->face=s->cut=0;}
#ifndef TRIP_TEST
/* Legacy travel-code cosmetic bits are preserved for compatibility but never override the active resident. */
static void look(const Life*s){light(s->phase,ab_look()[7]);}
#include "ep9_district.h"
static void street(const Life*s,int x,int t,int walking){
 int id=x/120;
 look(s);panorama(x,t);
 rect(0,0,240,14,INK);txt(5,4,"DAY",GRAY);num(29,4,s->day,WHITE);txt(50,4,timeName[s->phase],GOLD);
 txt(91,4,"JO",PINK);
 for(int j=0;j<3;j++){rect(108+6*j,5,4,5,(unsigned)j<s->bond?PINK:SLATE);}
 txt(136,4,s->pet?"REX":"---",s->pet?MINT:SLATE);
 wallet_label(235,4,1);
 if(x<310)person(321-x,118,1,t/4);
 if(x>427)person(753-x,118,2,t/6);
 if(!s->pet&&x>318&&x<550)dog(561-x,120,t);
 if(s->pet)dog(96,123,t);
 person(120,122,0,walking?t:0);
 int door=60+id*120-x+120;
 if(id==2)txt(door-23,67,"LIVE SET",GOLD);
 if(id==0&&s->flat){rect(door-27,91,9,6,ORANGE);rect(door-26,87,7,4,GREEN);}
 int v=door<51?51:door>189?189:door;
 rect(v-41,29,82,14,INK);txt(v-3*len(place[id]),32,place[id],MINT);
 for(int j=0;j<4;j++)rect(v-4+j,43+j,8-2*j,1,MINT);
 rect(0,130,240,30,INK);rect(0,130,240,1,SLATE);
 txt(6,136,"A ENTER",MINT);txt(65,136,"L/R NEXT STOP",WHITE);txt(164,136,"START NOTES",GOLD);
 for(int j=0;j<6;j++)rect(6+17*j,150,14,4,j==id?MINT:SLATE);
 txt(119,147,"LEFT RIGHT WALK",GRAY);
}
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
static int notes(const Life*s,const EpDelivery*job){
 char code[9];ticket(s,code);
 rect(0,0,240,160,INK);txt(9,7,s->end?"ENCORE / TRAVEL CODE":"SAN BOREAS / TRAVEL CODE",GOLD);letters(10,20,code,MINT,2);
 txt(10,42,"CODE SAVES TRIP GOALS, NOT MONEY.",WHITE);
 rect(8,55,224,1,SLATE);txt(10,62,"TRAM ROUTES",ICE);txt(178,62,"BEST LV",ICE);
 static const char*const goals[]={"SOFA / REX / JO AT 3","BEAT STAGE / MEET JO","BEAT FETCH / COURIER"};
 for(int i=0;i<3;i++){
  txt(10,76+12*i,unlocked(s,i)?"OPEN":"----",unlocked(s,i)?MINT:SLATE);
  txt(49,76+12*i,goals[i],WHITE);
  txt(178,76+12*i,jobs[i],GOLD);num(221,76+12*i,s->won[i],WHITE);
 }
 rect(8,116,224,1,SLATE);
 center(124,job->active?"ACTIVE ROUTE ENDS IF YOU LEAVE":"A/B BACK - SAVE GAME IN BORE",MINT);
 center(141,"SELECT RETURN TO YOUR LIFE",PINK);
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
 int j=id-2,points=game(j,rank);
 if(points<0)return;
 if(!points){
  notice(s,id,"TRY AGAIN","NO TIME OR CASH LOST.","PICK A LEVEL TO TAKE ANOTHER RUN.");return;
 }
 int pay=(points==2?9:6)+rank*3;
 if(s->end)pay+=5;
 if(j==2&&s->flat>=2)pay+=2;
 if(j==0&&s->flat==3)pay+=3;
 if(s->won[j]<(unsigned)rank+1)s->won[j]=rank+1;
 int credited=0;
 if(!wallet(pay*10,&credited)){
  notice(s,id,"WALLET UNAVAILABLE","RETURN TO YOUR SAVED LIFE.","NO REWARD WAS WRITTEN.");return;
 }
 tick(s);
 street(s,id*120+60,0,0);
 panel(6,91,228,64);
 txt(14,100,points==2?"GREAT RUN!":"CLEARED!",GOLD);
 txt(14,114,"PAY",ICE);num(42,114,credited,MINT);
 txt(14,127,j==0?"JO SAVED THE RECORDING.":j==1?"REX DOES A VICTORY LAP.":"THE BOSS ADDS YOU TO THE ROSTER.",WHITE);
 txt(14,140,"A NEXT",MINT);readkey();
}
static void visitStop(Life*s,int id){
 int row=0;
 static const char*const furniture[]={"SOFA / 40","LAMP / 60","RUG / 80","FULLY FITTED"};
 static const char*const furnitureMsg[]={"COME HOME TO REST.","THE LAMP ADDS 20 TO ROUTE PAY.","THE RUG ADDS 30 TO STAGE PAY.","ALL THREE UPGRADES ARE YOURS."};
 static const char*const jo1[]={"I KEPT YOUR OLD TABLE.","MOVING DAY IS COMING UP FAST.","YOU STILL WANT A ROOMMATE.","THE KEYS ARE IN MY APRON."};
 static const char*const jo2[]={"BRING A SONG TO THE NEON STAGE.","PICK A SOFA. I'LL BRING THE MUGS.","GET REX AND I'LL PACK THE VAN!","MEET ME AT THE LAST TRAM."};
 static const char*const needs[]={"SOFA / REX / JO AT 3","CLEAR STAGE AND MEET JO","CLEAR BOTH FETCH AND COURIER"};
 for(;;){
  int rank=id==2||id==4||(id==3&&s->pet);
  const char*rows[3]={"EASY","NORMAL","EXPERT"};
  const char*hint=s->end?"ENCORE / EXTRA 50 PER WIN":"BEAT ANY LEVEL TO EARN CASH.";
  if(!id){rows[0]="HOME CHECK";rows[1]=furniture[s->flat];rows[2]="SLEEP";hint=furnitureMsg[s->flat];}
  if(id==1){rows[0]="TALK TO JO";rows[1]="WORK / 50";rows[2]="COOK / 20";hint="A MEAL BRINGS YOU CLOSER.";}
  if(id==3&&!s->pet){rows[0]="ADOPT / 150";rows[1]="FOSTER FREE";rows[2]="VISIT REX";hint="BOTH HOMES UNLOCK FETCH.";}
  if(id==5){rows[0]="MOVE IN";rows[1]="ON TOUR";rows[2]="KEY RUN";hint=unlocked(s,row)?"READY TO BOARD. A TO LEAVE.":needs[row];}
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
  panel(px,19,121,75);txt(px+8,28,place[id],GOLD);
  for(int j=0;j<3;j++){
   int y=44+j*16;if(j==row)rect(px+4,y-4,113,15,MINT);
   txt(px+8,y,rows[j],row==j?INK:WHITE);
   if((rank&&s->won[id-2]>(unsigned)j)||(id==5&&unlocked(s,j)))txt(px+103,y,"!",row==j?INK:GOLD);
  }
  rect(0,130,240,30,INK);center(135,hint,WHITE);center(148,"UP DOWN PICK   A GO   B BACK",MINT);
  int k=readkey();if(k&2)return;
  if(k&192)row=(row+(k&128?1:2))%3;
  if(!(k&1))continue;
  if(rank){challenge(s,id,row);return;}
  if(id==0){
   if(!row){
    notice(s,0,"YOUR BORE / HOME","YOUR CURRENT LOOK COMES WITH YOU.","PLAN A TRIP OR WALK THE DISTRICT.");return;
   }
   if(row==2){s->day=cap(s->day+1,31);s->phase=0;return;}
   if(s->flat==3)continue;
   int paid;
   if(!wallet(-40-20*(int)s->flat,&paid)){notice(s,0,"FURNITURE SHOP","NOT ENOUGH HOUSEHOLD FUNDS.","TRY A SHIFT AT JO'S CAFE.");return;}
   tick(s);s->flat++;
   street(s,60,0,0);home(s);story("HOME DELIVERY","YOU FOUND THE PERFECT SPOT.",s->flat==1?"NOW THERE IS ROOM FOR JO.":s->flat==2?"ROUTE PAY GOES UP BY 20.":"STAGE PAY GOES UP BY 30.");return;
  }
  if(id==1){
   if(row==1){
    int paid;
    if(!wallet(50,&paid)){notice(s,1,"JO","WALLET UNAVAILABLE.","RETURN TO YOUR SAVED LIFE.");return;}
    tick(s);street(s,180,0,0);panel(6,91,228,64);
    txt(14,100,"BREAKFAST RUSH CLEARED",GOLD);
    txt(14,114,"PAID TO HOUSEHOLD",ICE);num(145,114,paid,MINT);
    txt(14,140,"A NEXT",MINT);readkey();return;
   }
   int paid;
   if(row==2&&!wallet(-20,&paid)){notice(s,1,"JO","WE NEED 20 FOR GROCERIES.","A SHIFT HERE PAYS 50.");return;}
   int was=s->bond;
   s->bond=cap(3,s->bond+(row==2?2:1));tick(s);
   notice(s,1,"JO",jo1[was],jo2[was]);return;
  }
  if(id==3){
   if(row==2){notice(s,3,"PIER PARK","REX BRINGS OVER A FRISBEE.","FOSTER OR ADOPT HIM TO PLAY.");return;}
   int paid;
   if(!row&&!wallet(-150,&paid)){notice(s,3,"ADOPTION DESK","ADOPTION COSTS 150.","FOSTERING IS FREE. REX CAN STAY.");return;}
   s->pet=1;tick(s);
   if(!row)s->bond=cap(3,s->bond+1);
   notice(s,3,row?"FOSTER FAMILY":"ADOPTION DAY","REX WILL WALK HOME WITH YOU.",row?"COME BACK TO THE PARK FOR FETCH.":"JO HELPED WITH THE PAPERWORK.");return;
  }
  if(id==5&&unlocked(s,row)){ending(s,row);return;}
 }
}
/* Local jobs remain active only during this district visit; no separate
   player or saved purse. Completing a route gives a single real wage. */
static int dispatch_offer(const Life*s,EpDelivery*job){
 int row=0;
 EpDelivery offer={0};
 ep9_delivery_start(&offer,s->won[2],4*s->day+s->phase);
 for(;;){
  street(s,540,0,0);panel(8,20,224,103);
  center(29,"DISPATCH / CHOOSE A SHIFT",GOLD);
  static const char*const rows[]={"COURIER ARCADE","WALK DISTRICT DELIVERIES","RETURN"};
  for(int j=0;j<3;j++){
   if(j==row)rect(15,42+j*17,210,15,MINT);
   txt(22,46+j*17,rows[j],j==row?INK:WHITE);
  }
  txt(18,103,"STOPS",ICE);num(54,103,offer.length,WHITE);
  txt(94,103,"PAY",ICE);num(119,103,ep9_delivery_pay(&offer),MINT);
  rect(0,130,240,30,INK);center(136,"UP/DOWN   A ACCEPT   B BACK",WHITE);
  center(148,"DELIVERIES USE THE REAL DISTRICT",GOLD);
  int k=readkey();if(k&2)return 0;
  if(k&192)row=(row+(k&128?1:2))%3;
  if(k&1){if(row==1){*job=offer;return 1;}return row==0?2:0;}
 }
}
static void delivery_drop(Life*s,EpDelivery*job,int stop,int px,int py){
 int result=ep9_delivery_mark(job,stop);
 if(result==1){
  district(s,px,py,0,0,job);
  story("PARCEL DELIVERED","FOLLOW THE NEXT GOLD MARKER.","A TO RETURN TO THE DISTRICT.");
 }else if(result==2){
  int paid;
  if(wallet(ep9_delivery_pay(job),&paid)){
   unsigned rank=job->tier+1;
   if(s->won[2]<rank)s->won[2]=rank;
   tick(s);
   district(s,px,py,0,0,job);panel(6,91,228,64);
   txt(14,100,"DISTRICT ROUTE COMPLETE",GOLD);
   txt(14,114,"HOUSEHOLD PAY",ICE);num(106,114,paid,MINT);
   txt(14,127,"SAVE IN YOUR LIFE TO KEEP PAY.",WHITE);
   txt(14,140,"A NEXT",MINT);readkey();
  }else notice(s,4,"WALLET UNAVAILABLE","NO REWARD WAS WRITTEN.","RETURN TO YOUR SAVED LIFE.");
 }else{
  district(s,px,py,0,0,job);
  story("CHECK DELIVERY","THIS IS NOT THE NEXT ADDRESS.","SELECT OPENS THE DISTRICT MAP.");
 }
}
static void trip(void){
 for(;;){
  Life s;for(unsigned j=0;j<sizeof(s);j++)((volatile B*)&s)[j]=0;
  s.day=1;
  light(2,ab_look()[7]);title();int k=readkey();
  if(k&2)return;
  if(k&4){if(!enter(&s))continue;retire_legacy_look(&s);}
  else if(k&1)notice(&s,0,"A NOTE FROM JO","THE LAST TRAM IS STILL RUNNING.","FIND ME AT THE CAFE.  R NEXT STOP.");
  else continue;
  EpDelivery job={0};
  int x=sb_door_x(0),y=sb_door_y(0),t=0,prev=keys(),dirty=1,repeat=0;
  for(;;){
   int held=keys(),press=held&~prev;prev=held;
   int walking=0;
   if((press&768)&&!job.active){
    int stop=(sb_stop(x,y)+(press&256?1:5))%6;
    x=sb_door_x(stop);y=sb_door_y(stop);dirty=1;
   }else if(held&240){
    if((press&240)||repeat<=0){
     int dx=held&16?1:held&32?-1:0;
     int dy=dx?0:held&128?1:-1;
     walking=sb_move(&x,&y,dx,dy);
     dirty|=walking;repeat=6;
    }else repeat--;
   }else repeat=0;
   if(press&1){
    int stop=sb_near_door(x,y);
    if(stop>=0){
     if(job.active)delivery_drop(&s,&job,stop,x,y);
     else if(stop==4){int d=dispatch_offer(&s,&job);if(d==2)visitStop(&s,stop);}
     else visitStop(&s,stop);
     prev=keys();dirty=1;
    }
   }else if(press&4){
    district_map(&s,&job,x,y);prev=keys();dirty=1;
   }else if((press&2)&&job.active){
    district(&s,x,y,t,0,&job);panel(8,38,224,72);
    center(47,"CANCEL CURRENT DELIVERY?",GOLD);
    center(70,"NO PAY FOR AN INCOMPLETE ROUTE.",WHITE);
    center(94,"A CANCEL   B KEEP WALKING",MINT);
    if(readkey()&1)job.active=0;
    prev=keys();dirty=1;
   }else if(press&10){
    if(notes(&s,&job))return;
    prev=keys();dirty=1;
   }
   if(dirty){district(&s,x,y,t++,walking,&job);present();dirty=0;}
   else wait();
  }
 }
}
#endif
