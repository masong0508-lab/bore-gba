/* A Dispatch contract takes place on the same six-stop waterfront as a trip.
   A waybill, bag and odometer last for one shift. */
#ifdef __arm__
/* Optimize these menu and contract routines for ROM size. */
#pragma GCC push_options
#pragma GCC optimize ("Os")
#endif
typedef struct {const char *item; B from,to;} Parcel;
typedef struct {const char *name; Parcel parcel[3]; int express;} Manifest;
static const Manifest manifests[]={
 {"FIRST SERVICE",{{"BREAKFAST BOX",1,3},{"LUNCH TIN",0,5},{"CREW ROSTER",5,1}},8},
 {"SHOW CALL",{{"SHOW POSTERS",2,5},{"STAGE COAT",0,2},{"AMP CABLES",3,2}},10},
 {"NIGHT MAIL",{{"ROOM KEYS",3,0},{"LIVE TAPE",2,1},{"TRAM TICKETS",1,5}},6},
 {"MORNING RUSH",{{"COFFEE FLASK",1,0},{"SET LIST",1,2},{"CREW LUNCH",1,5}},8},
 {"STUDIO RELAY",{{"SOUND KIT",4,2},{"REHEARSAL TAPE",2,3},{"FERRY PASS",3,5}},6},
 {"HOMEWARD RUN",{{"LOST LUGGAGE",0,4},{"TICKET BOOK",2,4},{"MAIL SACK",5,4}},8},
};
enum { CO_MANIFEST_N=sizeof manifests/sizeof manifests[0] };
enum {AWAITING_PICKUP,IN_BAG,SIGNED};
typedef struct {
 const Manifest *manifest;
 int status[3],bag,signedCount,stops,flash,tracked;
 const char *feedback;
} Courier;

/* Exact shortest-stop planner over all 27 waybill status combinations
 * and six positions for each authored manifest. Local exchange costs
 * zero stops and uses the same drop-first, load-second bag policy.
 * Low five bits = minimum remaining stop crossings (including return
 * to Dispatch); high bits = exchange, right, left, sign off.
 * 255 marks the impossible three-parcel bag state. ROM only. */
enum { CO_EXCHANGE, CO_RIGHT, CO_LEFT, CO_SIGNOFF };
static const B coPlan[CO_MANIFEST_N][27*6]={
 { /* FIRST SERVICE */
  6,7,72,41,40,7,
  6,71,40,7,40,7,
  6,71,40,39,38,5,
  70,7,40,39,38,5,
  70,71,40,7,38,5,
  70,71,40,39,38,5,
  70,7,40,39,38,5,
  70,71,40,7,38,5,
  70,71,40,39,38,5,
  6,5,70,71,40,39,
  38,5,38,5,70,39,
  4,3,68,69,38,37,
  38,5,70,39,38,5,
  255,255,255,255,255,255,
  36,3,68,69,38,5,
  36,3,68,69,38,37,
  36,3,68,5,38,37,
  36,3,68,69,38,37,
  6,5,70,71,40,39,
  4,69,38,5,38,37,
  2,67,68,37,36,35,
  38,5,70,39,38,5,
  68,37,36,3,36,3,
  66,67,36,35,34,1,
  36,3,68,69,38,37,
  36,35,34,1,66,67,
  66,35,34,33,96,65,
 },
 { /* SHOW CALL */
  8,41,8,9,42,41,
  6,71,40,7,40,7,
  6,71,40,7,40,39,
  40,39,6,5,70,71,
  70,39,6,39,38,5,
  38,37,4,3,68,69,
  40,39,6,5,70,71,
  70,39,38,5,38,5,
  38,37,36,3,68,69,
  6,71,8,41,40,39,
  70,71,8,39,38,5,
  4,69,6,39,38,37,
  38,37,4,69,70,39,
  255,255,255,255,255,255,
  36,35,2,67,68,37,
  38,37,4,69,70,39,
  38,37,4,69,38,5,
  36,35,2,67,68,37,
  6,71,8,41,40,39,
  6,71,40,39,38,5,
  4,69,70,39,38,37,
  38,37,4,69,70,39,
  38,37,4,69,38,5,
  36,35,2,67,68,37,
  38,37,4,69,70,39,
  66,67,36,35,34,1,
  66,35,34,33,96,65,
 },
 { /* NIGHT MAIL */
  40,39,6,5,70,71,
  6,37,4,69,70,39,
  38,5,4,69,70,39,
  40,7,38,5,70,71,
  4,3,68,69,38,37,
  36,3,68,69,38,37,
  40,7,38,5,70,71,
  4,3,68,69,38,37,
  36,3,68,69,38,37,
  72,41,8,9,40,7,
  6,71,72,41,40,7,
  38,37,4,69,70,7,
  40,7,72,41,40,7,
  255,255,255,255,255,255,
  36,3,68,69,38,5,
  40,39,38,5,70,7,
  2,67,68,37,36,3,
  66,67,36,35,34,1,
  40,39,6,5,70,71,
  6,37,4,69,70,39,
  38,37,4,69,70,39,
  40,7,38,5,70,71,
  4,3,68,69,38,37,
  36,3,68,69,38,37,
  40,39,38,5,70,71,
  2,67,68,37,36,35,
  66,35,34,33,96,65,
 },
 { /* MORNING RUSH */
  38,5,70,71,40,39,
  6,5,70,71,40,39,
  38,5,70,71,40,39,
  38,5,4,69,70,39,
  6,37,4,69,70,39,
  38,5,4,69,70,39,
  36,3,68,69,38,37,
  4,3,68,69,38,37,
  36,3,68,69,38,37,
  40,7,72,41,40,7,
  6,71,40,39,38,5,
  38,5,70,39,38,5,
  38,37,4,69,70,7,
  255,255,255,255,255,255,
  38,37,4,69,38,5,
  36,3,68,69,38,5,
  2,67,68,37,36,3,
  66,67,36,35,34,1,
  38,5,70,71,40,39,
  4,5,70,39,38,37,
  36,3,68,69,38,37,
  38,5,4,69,70,39,
  4,37,4,69,38,37,
  36,35,2,67,68,37,
  36,3,68,69,38,37,
  2,67,68,37,36,35,
  66,35,34,33,96,65,
 },
 { /* STUDIO RELAY */
  72,41,8,7,6,71,
  38,37,4,5,70,39,
  38,37,4,5,70,39,
  72,41,40,7,6,71,
  38,37,4,5,70,39,
  38,37,36,3,68,69,
  72,41,40,7,6,71,
  38,37,4,5,70,39,
  38,37,36,3,68,69,
  70,71,8,39,6,5,
  38,37,4,69,38,5,
  38,37,4,69,38,5,
  70,71,40,7,38,5,
  255,255,255,255,255,255,
  68,37,36,3,36,3,
  70,71,40,39,6,5,
  38,37,4,69,38,5,
  66,67,36,35,34,1,
  70,39,6,37,4,69,
  36,35,2,67,68,37,
  36,35,2,67,68,37,
  70,39,38,5,4,69,
  36,35,2,3,68,37,
  36,35,34,1,66,67,
  70,39,38,37,4,69,
  36,35,2,67,68,37,
  66,35,34,33,96,65,
 },
 { /* HOMEWARD RUN */
  6,39,6,71,40,7,
  38,37,4,69,6,5,
  38,37,4,69,38,5,
  4,69,38,37,4,5,
  68,37,36,35,2,67,
  66,67,36,35,2,1,
  2,67,68,37,36,3,
  66,67,36,35,2,1,
  66,67,36,35,34,1,
  6,39,6,39,6,39,
  70,39,38,37,4,69,
  36,35,2,67,4,37,
  70,39,38,37,4,69,
  255,255,255,255,255,255,
  66,35,34,33,0,65,
  2,67,68,37,4,35,
  66,35,34,33,0,65,
  66,35,34,33,0,65,
  4,37,4,69,38,37,
  36,35,2,67,4,37,
  36,35,2,67,68,37,
  2,67,68,37,4,35,
  66,35,34,33,0,65,
  66,35,34,33,0,65,
  2,67,68,37,36,35,
  66,35,34,33,0,65,
  66,35,34,33,96,65,
 },
};
static int courierPlan(const Courier*r,int stop){
 int m=0;while(m<CO_MANIFEST_N&&r->manifest!=&manifests[m])m++;
 if(m==CO_MANIFEST_N||stop<0||stop>=6||r->bag>2)return 255;
 int state=0,mul=1;
 for(int i=0;i<3;i++){
  if(r->status[i]<0||r->status[i]>SIGNED)return 255;
  state+=mul*r->status[i];mul*=3;
 }
 return coPlan[m][6*state+stop];
}
static void routeBudget(const Courier*r,int stop){
 int plan=courierPlan(r,stop);
 if(plan==255)return;
 int need=plan&31,left=r->manifest->express-r->stops;
 rect(0,146,240,14,INK);
 txt(8,148,"NEED",GRAY);num(39,148,need,GOLD);
 txt(62,148,need<=left?"EXPRESS OK":need<=left+4?"STANDARD ONLY":"OUT OF ROUTE",need<=left?MINT:need<=left+4?GOLD:PINK);
 txt(171,148,"START LIST",ICE);
}
static int streetMove(int x,int held,int press){
 if(press&768)return 60+120*((x/120+(press&256?1:5))%6);
 if(held&48){
  x+=held&16?4:-4;
  if(x<4)x=4;
  if(x>716)x=716;
 }
 return x;
}

static void parcelIcon(int x,int y,int color){
 rect(x,y,12,10,INK);rect(x+1,y+1,10,8,color);
 rect(x+5,y+1,2,5,WHITE);rect(x+2,y+7,3,1,INK);
}
static void manifestCard(const Courier *r,int picking,int focus){
 const Manifest *m=r->manifest;
 static const char *const stamp[]={"TO PICK UP","ON BOARD","DELIVERED"};
 rect(0,0,240,160,DEEP);
 rect(0,0,240,16,TEAL);txt(8,4,"DISPATCH / WATERFRONT RUN",WHITE);
 txt(8,21,m->name,GOLD);
 if(picking){
  int index=0;while(index<CO_MANIFEST_N&&m!=&manifests[index])index++;
  num(104,21,index+1,WHITE);txt(112,21,"/",ICE);num(119,21,CO_MANIFEST_N,WHITE);
  txt(135,21,"UP/DOWN CONTRACT",ICE);
 }else txt(130,21,focus?"TRACK WAYBILL":"AUTO GUIDANCE",ICE);
 txt(8,34,"STOPS LEFT",GRAY);num(75,34,m->express+4-r->stops,WHITE);
#ifdef BORE_RESIDENT_TRIP
 int left=m->express-r->stops;
 txt(130,34,"EXPRESS LEFT",GRAY);
 if(left<0)txt(211,34,"--",PINK);else num(211,34,left,WHITE);
#else
 txt(130,34,"EXPRESS IN",GRAY);num(198,34,m->express,WHITE);
#endif
 for(int i=0;i<3;i++){
  const Parcel *p=&m->parcel[i];
  int y=46+25*i,c=r->status[i]==SIGNED?MINT:r->status[i]==IN_BAG?GOLD:ICE;
  rect(6,y,228,23,BLUE);parcelIcon(11,y+5,c);
  if(!picking&&focus==i+1)rect(6,y,3,23,GOLD);
  txt(30,y+2,p->item,WHITE);txt(157,y+2,stamp[r->status[i]],c);
  txt(30,y+13,place[p->from],ICE);txt(104,y+13,">",GOLD);txt(119,y+13,place[p->to],ICE);
 }
 center(124,picking?"CARRY TWO. A PICKS UP AND DELIVERS.":"UP/DOWN CHOOSE A WAYBILL OR AUTO",WHITE);
 if(picking){
  int plan=courierPlan(r,4);
  txt(8,137,"RETURN TO DISPATCH / MIN",ICE);num(158,137,plan&31,GOLD);txt(182,137,"STOPS",ICE);
 }else center(137,"GOLD MARKS ITS NEXT STOP ON THE MAP",ICE);
 center(150,picking?"A ACCEPT SHIFT    B BACK":"A APPLY    B CLOSE    START CLOSE",MINT);
}
static void liveManifest(Courier *r){
 int focus=r->tracked;
 for(;;){
  manifestCard(r,0,focus);
  int k=readkey();
  if(k&10)return;
  if(k&1){r->tracked=focus;return;}
  if(k&192)do{focus=(focus+(k&128?1:3))&3;}while(focus&&r->status[focus-1]==SIGNED);
 }
}
/* Drop off first so an arriving parcel can free a slot for a collection
   at the same door. Revisiting a signed waybill never pays or loads twice. */
static void exchange(Courier *r,int stop){
 int dropped=0,picked=0,full=0;
 for(int i=0;i<3;i++)if(r->status[i]==IN_BAG&&r->manifest->parcel[i].to==stop){
  r->status[i]=SIGNED;r->signedCount++;r->bag--;dropped++;
  if(r->tracked==i+1)r->tracked=0;
 }
 for(int i=0;i<3;i++)if(r->status[i]==AWAITING_PICKUP&&r->manifest->parcel[i].from==stop){
  if(r->bag==2){full=1;break;}
  r->status[i]=IN_BAG;r->bag++;picked++;
 }
 r->feedback=dropped&&picked?"SIGNED AND LOADED A NEW PARCEL":
             dropped?"DELIVERY SIGNED":picked?"PARCEL LOADED":
             full?"BAG FULL / DELIVER A PARCEL FIRST":"NO EXCHANGE HERE / START FOR THE LIST";
 r->flash=35;
}
static int parcelSite(const Courier *r,int i){
 const Parcel *p=&r->manifest->parcel[i];
 return r->status[i]==IN_BAG?p->to:p->from;
}
static int pinTarget(const Courier *r,int stop){
 int pin=r->tracked-1;
 if(pin<0||r->bag<2||r->status[pin]!=AWAITING_PICKUP)return pin;
 /* The loop has six stops. Equal distances keep the earlier waybill. */
 int nearest=pin,limit=4;
 for(int i=0;i<3;i++)if(r->status[i]==IN_BAG){
  int dest=r->manifest->parcel[i].to;
  int hops=dest>stop?dest-stop:stop-dest;
  if(hops>3)hops=6-hops;
  if(hops<limit){limit=hops;nearest=i;}
 }
 return nearest;
}
static void deliveryHint(const Courier *r,int stop,int target){
 if(r->flash&&target<0){center(134,r->feedback,MINT);return;}
 if(target<0){
  int plan=courierPlan(r,stop);
  if(plan==255){center(134,"START FOR THE WAYBILLS",ICE);return;}
  int action=plan>>5;
  if(action==CO_SIGNOFF){center(134,"A SIGN OFF AT DISPATCH",GOLD);return;}
  if(action==CO_EXCHANGE){txt(7,134,"A EXCHANGE AT",MINT);txt(101,134,place[stop],WHITE);return;}
  int next=(stop+(action==CO_RIGHT?1:5))%6;
  txt(7,134,action==CO_RIGHT?"R NEXT STOP":"L NEXT STOP",MINT);txt(101,134,place[next],WHITE);
  return;
 }
 if(r->signedCount==3){center(134,stop==4?"A SIGN OFF AT DISPATCH":"ALL SIGNED / RETURN TO DISPATCH",GOLD);return;}
 int best=target;
 const Parcel *p=&r->manifest->parcel[best];
 int carrying=r->status[best]==IN_BAG,site=parcelSite(r,best);
 if(site==stop){
  txt(7,134,carrying?"A DELIVER":"A PICK UP",MINT);txt(73,134,p->item,WHITE);
 }else if(r->tracked){
  int right=(site-stop+6)%6,left=6-right;
  txt(5,134,right==left?"L/R":right<left?"R":"L",MINT);
  num(32,134,right<left?right:left,GOLD);
  txt(52,134,carrying?"DROP AT":"PICK UP",ICE);txt(107,134,place[site],WHITE);
 }else{
  txt(7,134,p->item,GOLD);txt(90,134,carrying?"TO":"AT",GRAY);txt(111,134,place[site],WHITE);
 }
}
static void stopStrip(int current,int target){
 rect(4,17,66,11,INK);rect(10,22,53,1,GRAY);
 for(int i=0;i<6;i++){
  int x=9+10*i;
  rect(x,21,4,3,SLATE);
  if(i==target){rect(x-1,19,6,7,GOLD);rect(x+1,21,2,3,INK);}
  if(i==current)rect(x,21,4,3,MINT);
 }
}
static void deliveryStreet(const Life *s,const Courier *r,int x,int t,int walking,StreetCache *cache){
 StreetPage *last=&cache->pages[backIndex()];
 const char *message=r->flash?r->feedback:0;
 int topDirty=last->x<0||last->stops!=r->stops||last->bag!=r->bag||last->signedCount!=r->signedCount;
 int samePin=last->x>=0&&last->tracked==r->tracked;
 streetScene(s,x,t,walking,last->x==x&&samePin);
 /* The first row of the harbor belongs to the courier HUD. */
 rect(0,14,240,1,INK);
 if(topDirty){
  rect(0,0,240,14,INK);
  txt(5,4,"SIGNED",GRAY);num(45,4,r->signedCount,MINT);txt(53,4,"/3",ICE);
  txt(79,4,"BAG",GRAY);num(101,4,r->bag,GOLD);txt(109,4,"/2",ICE);
  txt(147,4,"STOPS LEFT",GRAY);num(213,4,r->manifest->express+4-r->stops,WHITE);
 }
 for(int i=0;i<r->bag;i++)parcelIcon(126,115-8*i,ORANGE);
 int target=pinTarget(r,x/120);
 if(target>=0)stopStrip(x/120,parcelSite(r,target));
 if(topDirty||!samePin||last->x/120!=x/120||last->message!=message){
  rect(0,130,240,30,INK);deliveryHint(r,x/120,target);
  if(target!=r->tracked-1)center(148,"BAG FULL / DELIVER FIRST   START LIST",GOLD);
  else if(r->tracked&&message)center(148,message,MINT);
  else if(!r->tracked)routeBudget(r,x/120);
  else center(148,"L/R STOP   START LIST   B QUIT",ICE);
 }
 last->x=x;last->stops=r->stops;last->bag=r->bag;last->signedCount=r->signedCount;
 last->message=message;last->tracked=r->tracked;
}
static void contractReceipt(Life *s,const Courier *r,int x,int success){
 int fast=success&&r->stops<=r->manifest->express,pay=0;
 if(success){
  pay=9+3*fast+2*(s->flat>=2)+5*s->end;
  pay=cap(pay,63-s->cash);tick(s,pay);
#ifdef BORE_RESIDENT_TRIP
  /* Real deliveries count toward Key Run as an alternate career route.
     Preserve a higher courier rank already earned in the arcade. */
  unsigned rank=fast?2:1;
  if(s->won[2]<rank)s->won[2]=rank;
#endif
 }
 street(s,x,0,0);panel(6,85,228,69);
 txt(14,92,fast?"EXPRESS DELIVERY":success?"ROUTE DELIVERED":"SHIFT CLOSED",success?GOLD:PINK);
 txt(14,105,"SIGNED",ICE);num(58,105,r->signedCount,WHITE);txt(68,105,"/3",GRAY);
 txt(120,105,"STOPS USED",ICE);num(191,105,r->stops,WHITE);
 txt(14,118,"PAY",ICE);num(43,118,pay*10,MINT);
 if(fast)txt(90,118,"EXPRESS BONUS EARNED",GOLD);
 if(!success)txt(90,118,"NO TIME OR CASH LOST",WHITE);
#ifdef BORE_RESIDENT_TRIP
 if(success)txt(14,130,"KEY RUN / COURIER QUALIFIED",MINT);
#endif
 txt(14,139,"A RETURN TO DISPATCH",MINT);readkey();
}
static void waterfrontRun(Life *s){
 Courier r;
 for(unsigned i=0;i<sizeof r;i++)((volatile B*)&r)[i]=0;
 int choice=0;
 for(;;){
  r.manifest=&manifests[choice];manifestCard(&r,1,0);
  int k=readkey();if(k&2)return;
  if(k&1)break;
  if(k&192)choice=(choice+(k&128?1:CO_MANIFEST_N-1))%CO_MANIFEST_N;
 }
 int x=540,t=0,prev=keys(),limit=r.manifest->express+4;
 StreetCache cache;resetStreet(&cache,s);
 for(;;){
  int held=keys(),press=held&~prev;prev=held;
  if(press&2){
   panel(6,89,228,63);center(99,"LEAVE THIS SHIFT",GOLD);
   center(113,"THE UNFINISHED WAYBILLS GO BACK.",WHITE);
   center(136,"A QUIT SHIFT    B KEEP RIDING",MINT);
   int k;do{k=readkey();}while(!(k&3));
   if(k&1)return;
   prev=keys();resetStreet(&cache,s);
  }else if(press&8){
   liveManifest(&r);
   prev=keys();resetStreet(&cache,s);
  }else{
   int next=streetMove(x,held,press);
   if(next/120!=x/120){
    if(r.stops==limit){contractReceipt(s,&r,x,0);return;}
    r.stops++;r.flash=0;
   }
   x=next;
   /* A zero-distance handoff at Dispatch is legal even at the final
      crossing. Do not close the shift before the last parcel is signed. */
   if(r.stops==limit&&(x/120!=4||(courierPlan(&r,4)&31)!=0)){contractReceipt(s,&r,x,0);return;}
   if(press&1){
    if(x/120==4&&r.signedCount==3){contractReceipt(s,&r,x,1);return;}
    exchange(&r,x/120);
   }
  }
  deliveryStreet(s,&r,x,t,held&48,&cache);present();
  t=(t+1)&32767;
  if(r.flash)r.flash--;
 }
}
#ifdef __arm__
#pragma GCC pop_options
#endif
