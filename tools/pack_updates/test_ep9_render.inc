/* Both temporary benchmark carts use GBA timer 2 at 1/64 CPU speed.
   Return the samples through a final RGB framebuffer, outside timed draws. */
static void render_probe(void){
 volatile unsigned *out=(volatile unsigned*)0x02001000;
 int at=1;
 out[0]=0;
#ifdef OLD_DRAW
 const int batches=6;
#else
 const int batches=8;
#endif
 for(int batch=0;batch<batches;batch++){
  int mode=batch/3,lane=mode==2?2:batch%3;
  Life life={.day=7,.cash=17,.bond=2,.pet=1,.flat=1,.coat=3};
  Courier r={.manifest=&manifests[0],.status={IN_BAG,AWAITING_PICKUP,AWAITING_PICKUP},.bag=1};
#ifndef OLD_DRAW
  StreetCache cache;
  resetStreet(&cache,&life);
#endif
  for(int t=0;t<96;t++){
   /* Both physical pages may have been replaced by a modal panel. */
   if(t==0||t==32||t==64){
    for(int p=0;p<2;p++){rect(0,0,240,160,p?ORANGE:PINK);IO(0)^=16;}
    life.phase=(t/32+mode)&3;life.pet=(t!=32);
    life.cut=t/32;life.face=mode+t/32;
#ifndef OLD_DRAW
    resetStreet(&cache,&life);
#endif
   }
   int x=lane==0?(t<48?60:540):lane==1?4+4*t:60+120*((t/8)%6);
   if(t==20){r.flash=12;r.feedback="PARCEL LOADED";}
   if(t==55){r.bag=0;r.signedCount=1;r.status[0]=SIGNED;r.stops=4;}
#ifndef OLD_DRAW
   /* The final pair checks the new map against a full repaint of each
      identical frame, including pin/repin/removal on stationary pages. */
   if(mode==2){
    r.tracked=t<3?0:t<38?2:t<55?1:t<67?0:2;
    /* A blocked pin reroutes the map and the directions together.
       Freeing a slot restores it on the same stationary page. */
    if(t==9){r.status[2]=IN_BAG;r.bag=2;}
    if(t==28){r.status[2]=SIGNED;r.bag=1;r.signedCount=1;}
    if(t==55)r.signedCount=2;
    if(batch==7)cache.pages[backIndex()].x=-1;
   }
#endif
   while(IO(6)>=160){}
   while(IO(6)<160){}
   IO(0x10a)=0;IO(0x108)=0;IO(0x10a)=0x81;
#ifdef OLD_DRAW
   if(mode)deliveryStreet(&life,&r,x,t,lane==1);
   else street(&life,x,t,lane==1);
#else
   if(mode)deliveryStreet(&life,&r,x,t,lane==1,&cache);
   else streetFrame(&life,x,t,lane==1,&cache);
#endif
   IO(0x10a)=0;
   out[at++]=IO(0x108);
   unsigned hash=2166136261u;
   const volatile unsigned *pixels=(const volatile unsigned*)page();
   for(int i=0;i<9600;i++)hash=(hash^pixels[i])*16777619u;
   for(int i=0;i<45;i++)hash=(hash^PAL[i])*16777619u;
   out[at++]=hash;
   IO(0)^=16;
   if(r.flash)r.flash--;
  }
 }
 out[0]=0x45503952;
 IO(0)=0x483;
 volatile U *screen=(volatile U*)0x06000000;
 for(int i=0;i<at*4;i++){
  unsigned byte=((volatile B*)out)[i];
  screen[i]=RGB(byte&31,byte>>5,31);
 }
 IO(0)=0x403;
 for(;;){}
}
/* Freestanding GCC may lower the synthetic state initializers to memset. */
void *memset(void *dst,int c,unsigned n){
 volatile B *p=dst;
 while(n--)*p++=(B)c;
 return dst;
}
