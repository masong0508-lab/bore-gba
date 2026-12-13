/* EP9: Bore 1.5. The Last Tram episode. Runs in an isolated title-screen visit. No writable
 * ROM globals. All player data lives on the stack for the duration of the visit. */
typedef unsigned short U;
typedef unsigned char B;
#include "coast.h"
enum {INK,DEEP,BLUE,SKY,ICE,WHITE,GOLD,ORANGE,RED,PINK,PURPLE,TEAL,MINT,GREEN,SKIN,BROWN,GRAY,SLATE};
#define IO(x) (*(volatile U*)(0x04000000+(x)))
#define PAL ((volatile U*)0x05000000)
#define RGB(r,g,b) ((r)|((g)<<5)|((b)<<10))
#ifdef BORE_LINKED_TRIP
extern void ep9NativeWait(void);
extern unsigned short ep9NativeKeys(void);
#define wait() ep9NativeWait()
static int keys(void){return ep9NativeKeys();}
#else
#ifdef BORE_DANNY
#include "danny/link.h"
static int fromSteel(void){
 return !IO(0x208)&&STEEL_TRANSFER->signature==STEEL_RETURN;
}
static void wait(void){
 if(!fromSteel()){((void(*)(void))0x08027e09u)();return;}
 /* BORE's IRQ handler and globals are gone on the trip back. */
 while(IO(6)>=160){}
 while(IO(6)<160){}
}
#else
#define wait() ((void(*)(void))0x08027e09u)()
#endif
static int keys(void){return (~IO(0x130))&1023;}
#endif
static U* page(void){return (U*)((IO(0)&16)?0x06000000:0x0600a000);}
static int backIndex(void){return (IO(0)&16)!=0;}
static void present(void){wait();IO(0)^=16;}
static void rect(int x,int y,int w,int h,int c){
 if(x<0){w+=x;x=0;}if(y<0){h+=y;y=0;}
 if(x+w>240)w=240-x;
 if(y+h>160)h=160-y;
 if(w<=0||h<=0)return;
 U*p=page()+y*120+(x>>1);
 /* Constant-source DMA3. One transfer for a complete horizontal band,
    row transfers on large partial fills. Never write bytes to mode 4. */
 volatile unsigned*reg=(volatile unsigned*)0x40000d4;
 unsigned both=c|(c<<8);
 if(w==240){
  volatile unsigned fill=both|(both<<16);
  reg[0]=(unsigned)&fill;
  reg[1]=(unsigned)p;
  reg[2]=0x85000000u|(60*h);
  return;
 }
 int a=x&1,n=(w-a)>>1,b=(x+w)&1;
 if(n>=10){
  volatile U fill=both;
  reg[0]=(unsigned)&fill;
  for(;h>0;h--,p+=120){
   if(a)p[0]=(p[0]&255)|(c<<8);
   if(b)p[n+a]=(p[n+a]&0xff00)|c;
   reg[1]=(unsigned)(p+a);
   reg[2]=0x81000000u|n;
  }
  return;
 }
 for(;h>0;h--,p+=120){
  if(a)p[0]=(p[0]&255)|(c<<8);
  for(int i=a;i<n+a;i++)p[i]=both;
  if(b)p[n+a]=(p[n+a]&0xff00)|c;
 }
}
static void letters(int x,int y,const char*s,int col,int z){
 for(;*s;s++,x+=6*z){
  int a=*s;if(a==' ')continue;
  if(a=='.'){rect(x+z,y+5*z,z*2,z*2,col);continue;}
  if(a=='\''){rect(x+2*z,y,z,2*z,col);continue;}
  int k=a>='A'&&a<='Z'?a-'A':a>='0'&&a<='9'?a-'0'+26:a=='/'?36:a=='-'?37:a=='<'?38:a=='>'?39:a=='!'?40:41;
  static const B lower_o[5]={56,68,68,56,0}, lower_r[5]={124,8,4,0,0}, lower_e[5]={56,84,84,24,0};
  const B *columns=a=='o'?lower_o:a=='r'?lower_r:a=='e'?lower_e:glyph[k];
  /* Normal glyphs are vertical bit columns. Fill a column with
     halfword read/modify/write operations instead of a call per dot. */
  if(z==1&&x>=0&&y>=0&&x<=235&&y<=153){
   U*base=page()+120*y;
   for(int i=0;i<5;i++){
    U*p=base+((x+i)>>1);
    int sh=((x+i)&1)*8,mask=0xff00>>sh,paint=col<<sh;
    for(int bits=columns[i];bits;bits>>=1,p+=120)
     if(bits&1)*p=(*p&mask)|paint;
   }
   continue;
  }
  if(z==2&&!(x&1)&&x>=0&&y>=0&&x<=230&&y<=146){
   U*base=page()+120*y+x/2;
   for(int i=0;i<5;i++){
    U*p=base+i;
    for(int bits=columns[i];bits;bits>>=1,p+=240)
     if(bits&1)p[0]=p[120]=col|(col<<8);
   }
   continue;
  }
  for(int i=0;i<5;i++)for(int j=0;j<7;j++)if(columns[i]&(1<<j))rect(x+i*z,y+j*z,z,z,col);
 }
}
static void txt(int x,int y,const char*s,int c){letters(x,y,s,c,1);}
static void num(int x,int y,int n,int c){
 char s[12];int i=11;s[i]=0;
 do{s[--i]='0'+n%10;n/=10;}while(n);
 txt(x,y,s+i,c);
}
static int len(const char*s){int n=0;while(s[n])n++;return n;}
static void center(int y,const char*s,int c){txt(120-3*len(s),y,s,c);}
static void person(int x,int y,int look,int step){
 int hair=look==1?BROWN:INK,coat=look==2?ORANGE:look==1?PINK:43;
 int f=(step>>2)&3,l=f==1,r=f==3;
#ifdef BORE_RESIDENT_TRIP
 int model=!look&&PAL[45]?(int)PAL[45]-1:-1;
 int skin=model>=0?46:SKIN;
 int half=model>=0?((model>>6)==0?4:(model>>6)==2?6:5):5;
#else
 #define skin SKIN
#endif
 rect(x-7,y-2,14,2,DEEP);
 rect(x-5,y-8,10,4,DEEP);
 rect(x-5-l,y-5,4,4-l,INK);rect(x+1+r,y-5,4,4-r,INK);
 rect(x-6-l,y-2-l,5,2,WHITE);rect(x+1+r,y-2-r,5,2,WHITE);
 y-=l|r;
#ifdef BORE_RESIDENT_TRIP
 rect(x-half-2,y-16,2*half+4,10,INK);rect(x-half,y-15,2*half,8,coat);
 rect(x-half-2,y-12+l,2,5,coat);rect(x+half,y-12+r,2,5,coat);
 rect(x-half-2,y-8+l,2,3,skin);rect(x+half,y-8+r,2,3,skin);
#else
 rect(x-7,y-16,14,10,INK);rect(x-5,y-15,10,8,coat);
 rect(x-7,y-12+l,2,5,coat);rect(x+5,y-12+r,2,5,coat);
 rect(x-7,y-8+l,2,3,SKIN);rect(x+5,y-8+r,2,3,SKIN);
#endif
 rect(x-2,y-13,4,3,WHITE);rect(x-1,y-12,2,2,GOLD);
 rect(x-7,y-23,13,9,hair);rect(x-5,y-25,9,2,hair);
 rect(x-4,y-21,10,7,look==1?ORANGE:skin);
 rect(x-5,y-22,5,3,hair);rect(x-5,y-20,2,3,hair);
 rect(x-1,y-19,1,2,INK);rect(x+4,y-19,1,2,INK);
 rect(x+1,y-16,3,1,BROWN);rect(x-6,y-18,2,2,skin);
 if(look==1){rect(x-8,y-25,5,5,BROWN);rect(x-6,y-23,3,2,GOLD);}
 else if(look==2){rect(x-6,y-24,11,4,RED);rect(x-4,y-22,13,2,ORANGE);}
 else {
  int face=PAL[44]&3,cut=PAL[44]>>2;
  if(face==1){rect(x-2,y-20,9,2,INK);rect(x-1,y-20,2,1,ICE);rect(x+4,y-20,2,1,ICE);}
  if(face==2){rect(x-4,y-17,10,4,BROWN);rect(x,y-16,4,1,skin);}
  if(face==3){rect(x-3,y-17,1,1,BROWN);rect(x-1,y-17,1,1,BROWN);rect(x-2,y-16,1,1,BROWN);rect(x+4,y-17,1,1,BROWN);}
  if(cut==1){rect(x-8,y-13,16,5,43);rect(x-8,y-11,16,1,DEEP);rect(x-1,y-13,2,6,WHITE);}
  if(cut==2){rect(x-3,y-13,6,6,BLUE);rect(x-1,y-13,1,6,SKY);rect(x-7,y-12,2,2,WHITE);rect(x+5,y-12,2,2,WHITE);}
  if(cut==3){rect(x-7,y-12,3,6,skin);rect(x+4,y-12,3,6,skin);rect(x-3,y-12,6,2,INK);}
#ifdef BORE_RESIDENT_TRIP
  if(model>=0){
   int h=model&7,hat=(model>>3)&7;
   if(h==3){rect(x-5,y-24,10,5,skin);rect(x-5,y-20,2,3,skin);}
   if(h==2||h==5||h==6){rect(x-8,y-23,3,11,hair);rect(x+5,y-23,3,8,hair);}
   if(h==4)for(int i=-5;i<6;i+=3)rect(x+i,y-27,2,4,hair);
   if(h==5){rect(x-7,y-26,13,4,hair);rect(x-9,y-23,3,6,hair);}
   if(h==6){rect(x-9,y-26,4,5,hair);rect(x+5,y-26,4,5,hair);}
   if(h==7){rect(x-2,y-28,5,4,hair);rect(x-1,y-28,3,1,PINK);}
   if(hat==1||hat==5){rect(x-6,y-25,12,4,hat==5?GOLD:coat);rect(x-4,y-27,8,2,hat==5?ORANGE:coat);rect(x-7,y-22,15,2,hat==5?ORANGE:WHITE);}
   if(hat==2||hat==4){rect(x-5,y-27,10,5,hat==2?PINK:BLUE);rect(x-6,y-23,12,2,WHITE);}
   if(hat==3)rect(x-6,y-23,12,2,GOLD);
  }else
#endif
  {rect(x-5,y-24,7,1,SLATE);rect(x-4,y-25,3,2,INK);rect(x-2,y-22,7,1,SLATE);}}
#ifndef BORE_RESIDENT_TRIP
 #undef skin
#endif
}
static void dog(int x,int y,int t){
 int f=(t>>2)&1;
 rect(x-8,y-2,16,2,DEEP);rect(x-6,y-5,3,4-f,WHITE);rect(x+2,y-5,3,3+f,WHITE);
 rect(x-7,y-8,13,5,ORANGE);rect(x-8,y-9,2,4,BROWN);rect(x-9,y-10-f,2,2,WHITE);
 rect(x,y-9,6,3,RED);rect(x,y-13,8,6,GOLD);rect(x-1,y-12,3,5,BROWN);
 rect(x+4,y-10,5,3,WHITE);rect(x+5,y-12,1,2,INK);rect(x+8,y-10,2,2,INK);
}
#ifdef EP9_SMOKE
static int game(int id,int difficulty,unsigned timetable,int *score,int *total){
 (void)id;(void)difficulty;(void)timetable;*score=*total=1;return 1;
}
#else
#include "ep9_games.h"
#endif
static void light(int phase,int coat){
 static const U colors[]={RGB(2,2,6),RGB(5,6,13),RGB(8,12,24),RGB(12,23,31),RGB(22,30,31),RGB(31,31,29),RGB(31,25,7),RGB(31,15,5),RGB(28,6,8),RGB(31,11,20),RGB(16,11,26),RGB(4,15,18),RGB(9,30,23),RGB(4,22,14),RGB(31,22,15),RGB(16,8,8),RGB(20,22,26),RGB(9,11,17)};
 static const B ramp[4][6]={{5,13,26,27,29,29},{4,19,27,19,31,30},{9,6,19,31,16,9},{2,3,9,10,10,23}};
 static const B clothes[]={MINT,RED,GOLD,PURPLE,SKY,PINK,WHITE,GREEN};
 for(int i=0;i<18;i++)PAL[i]=colors[i];
 const B*p=ramp[phase];
 for(int i=0;i<16;i++){
  int v=0;
  for(int j=0;j<3;j++)v|=((p[j]*(15-i)+p[j+3]*i)/15)<<(5*j);
  PAL[18+i]=v;
 }
 PAL[34]=phase==3?colors[SLATE]:phase==2?RGB(31,20,15):colors[ICE];
 PAL[35]=phase==3?colors[SLATE]:RGB(31,24,12);PAL[36]=phase==3?colors[ICE]:RGB(31,30,22);
 PAL[37]=phase==3?RGB(5,6,13):phase==2?RGB(18,10,16):RGB(11,17,24);
 PAL[38]=phase==3?RGB(3,4,10):phase==2?RGB(11,7,15):RGB(6,11,19);
 PAL[39]=phase==3?colors[SLATE]:colors[BLUE];PAL[40]=phase>=2?colors[GOLD]:colors[ICE];
 PAL[41]=phase>=2?colors[BLUE]:colors[TEAL];PAL[42]=phase>=2?colors[PINK]:colors[SKY];
 PAL[43]=colors[clothes[coat&7]];
}
static void dma(const void*src,void*dst,int words){
 volatile unsigned*reg=(volatile unsigned*)0x40000d4;
 reg[0]=(unsigned)src;reg[1]=(unsigned)dst;reg[2]=0x84000000|words;
}
static void shoreRows(int x,int y,int rows){
 U*d=page()+y*120;
 const B *src=shore+960*(y-14)+(x&~3);
 for(;rows;rows--,d+=120,src+=960)dma(src,d,60);
}
static void birds(int tick){
 int b=260-((tick>>1)%300);
 for(int j=0;j<3;j++){
  int a=b+j*9,y=25+((j+tick/13)&3);
  if(a>0&&a<232){rect(a,y,2,1,INK);rect(a+2,y+1,2,1,INK);rect(a+4,y,2,1,INK);}
 }
}
static void panorama(int x,int tick){shoreRows(x,14,116);birds(tick);}
static void panel(int x,int y,int w,int h){
 rect(x+2,y+3,w,h,INK);rect(x,y,w,h,ICE);rect(x+1,y+1,w-2,h-2,DEEP);
 rect(x+2,y+2,w-4,1,BLUE);
}
#ifndef BORE_LINKED_TRIP
/* Title detour. Replay both loads displaced by the eight-byte jump. */
__asm__(".section .entry,\"ax\"\n.thumb\n.balign 4\n"
        "bl visit\n ldr r3,[sp,#48]\n ldr r2,=0xa9f0\n"
        "ldr r0,=0x080d2bad\n bx r0\n .ltorg\n"
#ifdef BORE_RESIDENT_TRIP
        ".org 32\n .word 0x32525442\n .word 0x09b60029\n"
        "ldr r3,=live_visit\n bx r3\n .ltorg\n"
        ".org 48\n .word 0x31544742\n .word 0x09b60039\n"
        "ldr r3,=guest_visit\n bx r3\n .ltorg\n"
#ifdef BORE_DANNY
        ".org 64\n .word 0x33525442\n .word 0x09b60049\n"
        "ldr r3,=steel_return\n bx r3\n .ltorg\n"
#endif
#endif
        " .text\n");
static void trip(void);
#ifdef BORE_RESIDENT_TRIP
static void tripResident(const unsigned char *resident);
/* Native Story shelf calls this only from the active life. Snapshot the
   documented resident look before changing display mode; never touch saves. */
static void shelf_visit(int from_life){
 if((IO(0)&7)!=3)return;
 unsigned char resident[25];
 const volatile unsigned char *source=(const volatile unsigned char*)0x020235f0;
 if(from_life)for(int i=0;i<25;i++)resident[i]=source[i];
 U display=IO(0),pal[47];
 for(int i=0;i<47;i++)pal[i]=PAL[i];
 wait();IO(0)=0x484;light(2,0);PAL[45]=0;
 rect(0,0,240,160,INK);wait();IO(0)=0x414;
 tripResident(from_life ? resident : 0);
 while(keys())wait();
 IO(0)=0x483;
 for(int i=0;i<47;i++)PAL[i]=pal[i];
 dma((void*)0x02027270,(void*)0x06000000,19200);
 wait();IO(0)=display;
}
void live_visit(void){shelf_visit(1);}
void guest_visit(void){shelf_visit(0);}
#endif
void visit(void){
 wait();
 U*v=(U*)0x06000000;
 if(keys()&4){
#ifdef BORE_RESIDENT_TRIP
  U display=IO(0),pal[47];for(int i=0;i<47;i++)pal[i]=PAL[i];
#else
  U display=IO(0),pal[45];for(int i=0;i<45;i++)pal[i]=PAL[i];
#endif
  IO(0)=0x484;
  light(2,0);
  rect(0,0,240,160,INK);wait();IO(0)=0x414;
  trip();
  while(keys())wait();
  IO(0)=0x483;
#ifdef BORE_RESIDENT_TRIP
  for(int i=0;i<47;i++)PAL[i]=pal[i];
#else
  for(int i=0;i<45;i++)PAL[i]=pal[i];
#endif
  dma((void*)0x02027270,v,19200);
  wait();IO(0)=display;
 }
 /* Inline prompt stays outside the animated strip in the old framebuffer. */
 const char*s="SELECT EP9";
 for(int y=0;y<13;y++)for(int x=0;x<68;x++)
  v[240*(138+y)+8+x]=y==0||y==12?RGB(13,29,24):RGB(2,3,7);
 for(int i=0;i<10;i++){
  int ch=s[i];if(ch==32)continue;
  for(int x=0;x<5;x++)for(int y=0;y<7;y++)
   if(glyph[ch>=65?ch-65:ch-48+26][x]&(1<<y))v[240*(141+y)+12+i*6+x]=i<6?0x7fff:RGB(31,24,4);
 }
}
#endif
static void title(void){
 rect(0,0,240,160,INK);panorama(92,0);
 panel(12,10,216,75);
 center(18,"EXPANSION 09",MINT);
 letters(72,33,"Bore 1.5",GOLD,2);
 center(57,"THE LAST TRAM",WHITE);
 center(71,"A BORE 2 PRELUDE",ICE);
 person(119,123,0,0);dog(100,123,0);
 center(134,"A NEW TRIP   SELECT ENTER CODE",MINT);
 center(147,"B BACK TO BORE",GRAY);
}
static int readkey(void){
 int before=keys();present();
 for(;;){
  int now=keys(),press=now&~before;
  if(press)return press;
  before=now;wait();
 }
}
#include "ep9_trip.h"
#ifdef BORE_DANNY
__attribute__((noreturn)) void steel_return(void){
 IO(0)=0x484;IO(0x20)=IO(0x26)=256;
 light(2,0);PAL[45]=0;rect(0,0,240,160,INK);wait();IO(0)=0x414;
 tripResident(0);
 while(keys())wait();
 /* Never return into stale BORE RAM. Restart from the cartridge entry. */
 STEEL_TRANSFER->signature=0;
 *(volatile B*)0x03007ffa=0;
 __asm__ volatile("movs r0,#255\nswi 1\nswi 0" ::: "r0","memory");
 __builtin_unreachable();
}
#endif
#ifdef BORE_LINKED_TRIP
/* Native candidate: no hardcoded EWRAM addresses, no ROM detours and no
   battery accesses. The game owns the card and its normal save policy. */
void ep9NativeVisit(const unsigned char *resident,char *card,const unsigned short *frame){
 if((IO(0)&7)!=3)return;
 unsigned char snapshot[25];
 for(int i=0;i<25;i++)snapshot[i]=resident[i];
 U display=IO(0),pal[47];
 for(int i=0;i<47;i++)pal[i]=PAL[i];
 wait();IO(0)=0x484;light(2,0);PAL[45]=0;
 rect(0,0,240,160,INK);wait();IO(0)=0x414;
 tripResident(snapshot,card);
 while(keys())wait();
 IO(0)=0x483;
 for(int i=0;i<47;i++)PAL[i]=pal[i];
 dma(frame,(void*)0x06000000,19200);
 wait();IO(0)=display;
}
#else
/* GCC may use this for struct assignment on ARM7. */
void *memcpy(void *out,const void *in,unsigned n){
 B*d=out;const B*s=in;
 for(unsigned j=0;j<n;j++)d[j]=s[j];return out;
}

#endif
