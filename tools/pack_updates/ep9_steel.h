/* Guest-only interchange. Nothing belonging to the current household may
   survive a change of ARM program except its already-committed save. */
static int steelTicket(Life *s){
 char t[9];
 for(int j=0;j<9;j++)t[j]=STEEL_TRANSFER->code[j];
 return !t[8]&&restore(s,t);
}
static void steelPlatform(const Life*,int,int,int,int);
static void steelRide(const Life*,int);
static void steelArrival(Life *s){
 static const char *const credit[]={"WALLET FULL / NO CASH ADDED","ROUND TRIP PAY / 10 CASH","ROUND TRIP PAY / 20 CASH","ROUND TRIP PAY / 30 CASH"};
 unsigned flags=STEEL_TRANSFER->options;
 if(flags&STEEL_ERROR)
  notice(s,5,"DANNY SAVE ERROR","THE LAST WRITE DID NOT COMPLETE.","CHECK CONTINUE ON YOUR NEXT RIDE.");
 steelRide(s,1);
 if(flags&STEEL_DIRECT){
  unsigned pay=steelReward(s->cash,flags);
  int mix=STEEL_TRANSFER->tracks==3;
  if(mix&&s->bond<3)s->bond++;
  s->cash+=pay;
  steelPlatform(s,7,0,0,1);
  static const char *const epilogue[]={"","JO / HIS SONG MADE IT TO THE PIER.","JO / I SAVED HIM A WINDOW SEAT.","JO / I WILL KEEP HIS TAPE SAFE."};
  unsigned ending=STEEL_TRANSFER->ending;
  if(mix||ending){
   rect(0,14,240,19,DEEP);
   center(20,mix?"PIER MIX   3 OF 3   /   JO BOND":"THE LAST DAYS OF DANNY STEEL",MINT);
  }
  center(135,ending>=1&&ending<=3?epilogue[ending]:mix?"JO / OUR SONG IS ON THE RADIO!":(flags&STEEL_STAMP)?"JO / THANKS FOR HELPING DANNY.":"JO / WELCOME BACK TO THE PIER.",GOLD);
  center(147,(flags&STEEL_STAMP)?credit[pay]:"A   STEP OFF AT LAST TRAM",WHITE);
  readkey();
  return;
 }
 if(flags&STEEL_STAMP){
  unsigned pay=steelReward(s->cash,flags);
  s->cash+=pay;
  notice(s,5,"JO / TICKET STAMPED","THANKS FOR HELPING DANNY.",credit[pay]);
 }else notice(s,5,"BACK FROM DANNY STEEL","LAST TRAM / WATERFRONT","YOUR RETURN TICKET IS VALID.");
}
static unsigned steelCapacity(void){
 if(fromSteel())return STEEL_TRANSFER->capacity;
 /* Use the size already detected by the original, pinned BORE driver. */
 const unsigned n=*(volatile unsigned*)0x03005ff8;
 const unsigned type=*(volatile B*)0x03005ffc;
 const unsigned scratch=*(volatile unsigned*)0x0203d3c4;
 if(type==1&&n==32768)return n;
 if(type==2&&(n==65536||n==131072)&&scratch==n-4096)return n;
 return 0;
}
/* Same platform, carriage and passengers in both directions. */
static void steelPlatform(const Life *s,int car,int step,int boarding,int door){
 rect(0,0,240,160,INK);
 panorama(660,step);
 rect(0,119,240,11,SLATE);rect(0,121,240,1,INK);
 for(int i=0;i<240;i+=16)rect(i,125,10,2,GOLD);
 txt(5,4,boarding?"WATERFRONT   >   OLD QUARTER":"OLD QUARTER   >   WATERFRONT",MINT);
 /* Trolley pole, wheels and a lit roll sign. */
 rect(0,34,240,1,INK);
 for(int i=0;i<17;i++)rect(car+75+i*2,34+i,4,2,INK);
 rect(car+6,51,184,65,INK);rect(car+1,73,194,39,INK);
 for(int i=0;i<4;i++)rect(car+18+(i/2)*121+(i%2)*17,110,12,9,INK);
 rect(car+8,53,180,56,RED);rect(car+4,75,188,34,RED);
 rect(car+6,56,184,4,GOLD);rect(car+6,93,184,4,GOLD);
 rect(car+6,97,184,9,TEAL);rect(car+6,106,184,2,MINT);
 for(int i=0;i<6;i++){
  int x=car+13+29*i;
  rect(x,63,26,27,INK);rect(x+1,64,24,24,BLUE);
  rect(x+1,65,24,3,ICE);rect(x+2,69,2,13,SKY);
  rect(x+5,84,17,4,DEEP);
 }
 rect(car+80,50,64,11,INK);
 if(car>=-80&&car<97)txt(car+84,52,boarding?"QUARTER":"PIER 09",GOLD);
 rect(car+101,62,25,50,INK);
 rect(car+103,65,21,43,door?DEEP:TEAL);
 if(door){rect(car+103,108,21,3,GRAY);rect(car+102,111,23,2,GOLD);}
 else{rect(car+105,66,17,19,SKY);rect(car+113,65,1,43,INK);}
 rect(car+3,98,4,6,GOLD);rect(car+188,98,4,6,GOLD);
 if(car==7&&door){
  person(120,122-step,0,step*2);
  if(s->pet)dog(94+step,122,step);
 }
 person(62,121,1,step/3);
}
static void steelRide(const Life*s,int back){
 look(s);
 for(int frame=0;frame<36;frame++){
  int k=back?35-frame:frame,travel=k>10?k-10:0;
  steelPlatform(s,7+travel*travel/2,k<10?k:10,!back,k<10);
  center(140,back?"JO IS WAITING ON THE PLATFORM.":"NEXT STOP   POTHEADS CAFE",GOLD);
  present();
 }
}
static void boardSteel(const Life *s){
 if(s->native){
  notice(s,5,"DANNY STEEL / TITLE TRIPS ONLY","SAVE YOUR LIFE FIRST. USE THE TITLE","EXPANSION MENU AND RETURN TO EP9.");
  return;
 }
 if(*(volatile unsigned*)0x09113000!=0x31425344u){
  notice(s,5,"LINE CLOSED","DANNY STEEL IS MISSING.","CHECK YOUR EP9 PATCH.");
  return;
 }
 Life at=*s;at.resumeStop=6;
 char code[9];ticket(&at,code);
 unsigned capacity=steelCapacity(),options=STEEL_DIRECT|(capacity?0:STEEL_GUEST);
 look(s);
 for(;;){
  steelPlatform(s,7,0,1,1);
  rect(0,14,240,18,DEEP);
  txt(5,19,"DANNY STEEL",GOLD);txt(131,19,"TICKET",GRAY);txt(180,19,code,WHITE);
  txt(6,132,"L/R",MINT);
  txt(29,132,(options&STEEL_DIRECT)?"DIRECT":(options&STEEL_FULL)?"FULL FILM":"MAIN MENU",WHITE);
  txt(100,132,"SELECT",MINT);
  txt(142,132,(options&STEEL_GUEST)?"SESSION ONLY":"SAVE IF ROOM",WHITE);
  if(options&STEEL_DIRECT){
   int mix=options&STEEL_MIX;
   center(142,mix?"UP MIX ON   WALK TO 3 TAPES FOR JO":"UP PIER MIX OFF   T MARKS THE TRAM",mix?MINT:ICE);
   rect(0,32,240,12,INK);
   center(34,mix?"JO / BRING ME THE SOUNDS OF THE CITY":"JO / FIND THE LETTER OR WORK A SHIFT",GOLD);
  }else center(142,"SELECT AT DANNY'S MENU TO RETURN",ICE);
  center(152,"A BOARD    B STAY    JO PAYS UP TO 30",GOLD);
  int k=readkey();
  if(k&2)return;
  if((k&64)&&(options&STEEL_DIRECT))options^=STEEL_MIX;
  if(k&768){
   unsigned m=(options&STEEL_DIRECT)?0:(options&STEEL_FULL)?1:2;
   m=(m+(k&256?1:2))%3;
   options=(options&STEEL_GUEST)|(m==0?STEEL_DIRECT:m==1?STEEL_FULL:0);
  }
  if((k&4)&&capacity)options^=STEEL_GUEST;
  if(k&1){
   steelRide(s,0);
   ((void (*)(unsigned,unsigned,const char*))0x09113009u)(capacity,options,code);
   __builtin_unreachable();
  }
 }
}
