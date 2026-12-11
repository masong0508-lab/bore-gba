/* A Dispatch contract takes place on the same six-stop waterfront as a trip.
   A waybill, bag and odometer last for one shift. */
#ifdef __arm__
/* Keep these menu/contract routines within the episode's existing ROM pages. */
#pragma GCC push_options
#pragma GCC optimize ("Os")
#endif
typedef struct {const char *item; B from,to;} Parcel;
typedef struct {const char *name; Parcel parcel[3]; int express;} Manifest;
static const Manifest manifests[]={
 {"FIRST SERVICE",{{"BREAKFAST BOX",1,3},{"LUNCH TIN",0,5},{"CREW ROSTER",5,1}},8},
 {"SHOW CALL",{{"SHOW POSTERS",2,5},{"STAGE COAT",0,2},{"AMP CABLES",3,2}},10},
 {"NIGHT MAIL",{{"ROOM KEYS",3,0},{"LIVE TAPE",2,1},{"TRAM TICKETS",1,5}},6}
};
enum {AWAITING_PICKUP,IN_BAG,SIGNED};
typedef struct {
 const Manifest *manifest;
 int status[3],bag,signedCount,stops,flash;
 const char *feedback;
} Courier;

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
static void manifestCard(const Courier *r,int picking){
 const Manifest *m=r->manifest;
 static const char *const stamp[]={"TO PICK UP","ON BOARD","DELIVERED"};
 rect(0,0,240,160,DEEP);
 rect(0,0,240,16,TEAL);txt(8,4,"DISPATCH / WATERFRONT RUN",WHITE);
 txt(8,21,m->name,GOLD);
 txt(130,21,picking?"UP/DOWN CONTRACT":"LIVE WAYBILLS",ICE);
 txt(8,34,"STOPS LEFT",GRAY);num(75,34,m->express+4-r->stops,WHITE);
 txt(130,34,"EXPRESS IN",GRAY);num(198,34,m->express,WHITE);
 for(int i=0;i<3;i++){
  const Parcel *p=&m->parcel[i];
  int y=46+25*i,c=r->status[i]==SIGNED?MINT:r->status[i]==IN_BAG?GOLD:ICE;
  rect(6,y,228,23,BLUE);parcelIcon(11,y+5,c);
  txt(30,y+2,p->item,WHITE);txt(157,y+2,stamp[r->status[i]],c);
  txt(30,y+13,place[p->from],ICE);txt(104,y+13,">",GOLD);txt(119,y+13,place[p->to],ICE);
 }
 center(124,picking?"CARRY TWO. A PICKS UP AND DELIVERS.":"DELIVER ALL THREE. RETURN TO DISPATCH.",WHITE);
 center(137,picking?"RETURN TO DISPATCH WITH THREE SIGNATURES":"WALK OR USE L/R. EACH STOP COSTS ONE.",ICE);
 center(150,picking?"A ACCEPT SHIFT    B BACK":"A OR B CLOSE LIST",MINT);
}
/* Drop off first so an arriving parcel can free a slot for a collection
   at the same door. Revisiting a signed waybill never pays or loads twice. */
static void exchange(Courier *r,int stop){
 int dropped=0,picked=0,full=0;
 for(int i=0;i<3;i++)if(r->status[i]==IN_BAG&&r->manifest->parcel[i].to==stop){
  r->status[i]=SIGNED;r->signedCount++;r->bag--;dropped++;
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
static void deliveryHint(const Courier *r,int stop){
 if(r->flash){center(134,r->feedback,MINT);return;}
 if(r->signedCount==3){center(134,stop==4?"A SIGN OFF AT DISPATCH":"ALL SIGNED / RETURN TO DISPATCH",GOLD);return;}
 /* Show local handoffs first, then a carried parcel's recipient, then a
    pickup. The manifest always shows all three so the driver can reorder. */
 int best=-1,priority=-1;
 for(int i=0;i<3;i++){
  int status=r->status[i];
  if(status==SIGNED||(status==AWAITING_PICKUP&&r->bag==2))continue;
  const Parcel *p=&r->manifest->parcel[i];
  int site=status==IN_BAG?p->to:p->from;
  int weight=2*(site==stop)+(status==IN_BAG);
  if(weight>priority){best=i;priority=weight;}
 }
 const Parcel *p=&r->manifest->parcel[best];
 int carrying=r->status[best]==IN_BAG,site=carrying?p->to:p->from;
 if(site==stop){
  txt(7,134,carrying?"A DELIVER":"A PICK UP",MINT);txt(73,134,p->item,WHITE);
 }else{
  txt(7,134,p->item,GOLD);txt(90,134,carrying?"TO":"AT",GRAY);txt(111,134,place[site],WHITE);
 }
}
static void deliveryStreet(const Life *s,const Courier *r,int x,int t,int walking){
 street(s,x,t,walking);
 rect(0,0,240,15,INK);
 txt(5,4,"SIGNED",GRAY);num(45,4,r->signedCount,MINT);txt(53,4,"/3",ICE);
 txt(79,4,"BAG",GRAY);num(101,4,r->bag,GOLD);txt(109,4,"/2",ICE);
 txt(147,4,"STOPS LEFT",GRAY);num(213,4,r->manifest->express+4-r->stops,WHITE);
 for(int i=0;i<r->bag;i++)parcelIcon(126,115-8*i,ORANGE);
 rect(0,130,240,30,INK);deliveryHint(r,x/120);
 center(148,"L/R STOP   START LIST   B QUIT",ICE);
}
static void contractReceipt(Life *s,const Courier *r,int x,int success){
 int fast=success&&r->stops<=r->manifest->express,pay=0;
 if(success){
  pay=9+3*fast+2*(s->flat>=2)+5*s->end;
  pay=cap(pay,63-s->cash);tick(s,pay);
 }
 street(s,x,0,0);panel(6,85,228,69);
 txt(14,92,fast?"EXPRESS DELIVERY":success?"ROUTE DELIVERED":"SHIFT CLOSED",success?GOLD:PINK);
 txt(14,105,"SIGNED",ICE);num(58,105,r->signedCount,WHITE);txt(68,105,"/3",GRAY);
 txt(120,105,"STOPS USED",ICE);num(191,105,r->stops,WHITE);
 txt(14,118,"PAY",ICE);num(43,118,pay*10,MINT);
 if(fast)txt(90,118,"EXPRESS BONUS EARNED",GOLD);
 if(!success)txt(90,118,"NO TIME OR CASH LOST",WHITE);
 txt(14,139,"A RETURN TO DISPATCH",MINT);readkey();
}
static void waterfrontRun(Life *s){
 Courier r;
 for(unsigned i=0;i<sizeof r;i++)((volatile B*)&r)[i]=0;
 int choice=0;
 for(;;){
  r.manifest=&manifests[choice];manifestCard(&r,1);
  int k=readkey();if(k&2)return;
  if(k&1)break;
  if(k&192)choice=(choice+(k&128?1:2))%3;
 }
 int x=540,t=0,prev=keys(),limit=r.manifest->express+4;
 for(;;){
  int held=keys(),press=held&~prev;prev=held;
  if(press&2){
   panel(6,89,228,63);center(99,"LEAVE THIS SHIFT",GOLD);
   center(113,"THE UNFINISHED WAYBILLS GO BACK.",WHITE);
   center(136,"A QUIT SHIFT    B KEEP RIDING",MINT);
   int k;do{k=readkey();}while(!(k&3));
   if(k&1)return;
   prev=keys();
  }else if(press&8){
   manifestCard(&r,0);
   while(!(readkey()&11)){}
   prev=keys();
  }else{
   int next=streetMove(x,held,press);
   if(next/120!=x/120){
    if(r.stops==limit){contractReceipt(s,&r,x,0);return;}
    r.stops++;r.flash=0;
   }
   x=next;
   if(r.stops==limit&&(x/120!=4||r.signedCount!=3)){contractReceipt(s,&r,x,0);return;}
   if(press&1){
    if(x/120==4&&r.signedCount==3){contractReceipt(s,&r,x,1);return;}
    exchange(&r,x/120);
   }
  }
  deliveryStreet(s,&r,x,t,held&48);present();
  t=(t+1)&32767;
  if(r.flash)r.flash--;
 }
}
#ifdef __arm__
#pragma GCC pop_options
#endif
