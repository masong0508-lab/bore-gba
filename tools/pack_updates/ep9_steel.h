/* Guest-only interchange. Nothing belonging to the current household may
   survive a change of ARM program except its already-committed save. */
static int steelTicket(Life *s){
 char t[9];
 for(int j=0;j<9;j++)t[j]=STEEL_TRANSFER->code[j];
 return !t[8]&&restore(s,t);
}
static void steelArrival(Life *s){
 static const char *const credit[]={"WALLET FULL / NO CASH ADDED","ROUND TRIP PAY / 10 CASH","ROUND TRIP PAY / 20 CASH","ROUND TRIP PAY / 30 CASH"};
 unsigned flags=STEEL_TRANSFER->options;
 if(flags&STEEL_ERROR)
  notice(s,5,"DANNY SAVE ERROR","THE LAST WRITE DID NOT COMPLETE.","CHECK CONTINUE ON YOUR NEXT RIDE.");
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
 unsigned capacity=steelCapacity(),options=capacity?0:STEEL_GUEST;
 for(;;){
  rect(0,0,240,160,INK);
  panel(5,6,230,148);
  rect(9,10,222,21,TEAL);rect(9,28,222,3,MINT);
  txt(15,16,"LAST TRAM",WHITE);txt(170,16,"ROUND TRIP",WHITE);
  for(int x=78;x<160;x+=4)rect(x,19,2,1,GOLD);
  rect(109,13,16,11,INK);rect(111,15,5,4,ICE);rect(118,15,5,4,ICE);
  rect(111,21,2,2,GOLD);rect(121,21,2,2,GOLD);
  center(34,"THE LAST DAYS OF DANNY STEEL",GOLD);
  center(46,"LETTER OR POTHEADS SHIFT / UP TO 30",WHITE);
  txt(16,58,"RETURN TICKET",ICE);txt(157,58,code,MINT);
  for(int x=15;x<228;x+=6)rect(x,69,3,1,SLATE);
  txt(16,74,"L / R",MINT);txt(73,74,(options&STEEL_FULL)?"FULL OPENING":"SKIP TO TITLE",WHITE);
  txt(16,86,"SELECT",MINT);txt(73,86,(options&STEEL_GUEST)?"SESSION ONLY":"SAVE IF ROOM",WHITE);
  center(99,(options&STEEL_GUEST)?"NO LOAD OR SAVE ON THIS RIDE.":capacity==32768?
   "USES 2 EMPTY SLOTS FOR DANNY.":"USES 4 EMPTY SLOTS FOR DANNY.",ICE);
  center(111,"SELECT AT DANNY'S MENU TO RETURN.",GOLD);
  rect(12,126,216,21,BLUE);center(133,"A BOARD     B STAY HERE",WHITE);
  int k=readkey();
  if(k&2)return;
  if(k&768)options^=STEEL_FULL;
  if((k&4)&&capacity)options^=STEEL_GUEST;
  if(k&1){
   ((void (*)(unsigned,unsigned,const char*))0x09113009u)(capacity,options,code);
   __builtin_unreachable();
  }
 }
}
