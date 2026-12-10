/* EP9. The Last Tram. Runs in an isolated title-screen visit. No writable
 * ROM globals. All player data lives on the stack for the duration of the visit. */
typedef unsigned short U;
typedef unsigned char B;
#include "coast.h"
#include "active_bore.h"
#include "ep9_life_link.h"
#include "bore_depth.h"
#include "ep9_district_art.h"
enum {INK,DEEP,BLUE,SKY,ICE,WHITE,GOLD,ORANGE,RED,PINK,PURPLE,TEAL,MINT,GREEN,SKIN,BROWN,GRAY,SLATE};
#define IO(x) (*(volatile U*)(0x04000000+(x)))
#define PAL ((volatile U*)0x05000000)
#define RGB(r,g,b) ((r)|((g)<<5)|((b)<<10))
#define wait() ((void(*)(void))0x08027e09u)()
static int keys(void){return (~IO(0x130))&1023;}
static U* page(void){return (U*)((IO(0)&16)?0x06000000:0x0600a000);}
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
  /* Normal glyphs are vertical bit columns. Fill a column with
     halfword read/modify/write operations instead of a call per dot. */
  if(z==1&&x>=0&&y>=0&&x<=235&&y<=153){
   U*base=page()+120*y;
   for(int i=0;i<5;i++){
    U*p=base+((x+i)>>1);
    int sh=((x+i)&1)*8,mask=0xff00>>sh,paint=col<<sh;
    for(int bits=glyph[k][i];bits;bits>>=1,p+=120)
     if(bits&1)*p=(*p&mask)|paint;
   }
   continue;
  }
  if(z==2&&!(x&1)&&x>=0&&y>=0&&x<=230&&y<=146){
   U*base=page()+120*y+x/2;
   for(int i=0;i<5;i++){
    U*p=base+i;
    for(int bits=glyph[k][i];bits;bits>>=1,p+=240)
     if(bits&1)p[0]=p[120]=col|(col<<8);
   }
   continue;
  }
  for(int i=0;i<5;i++)for(int j=0;j<7;j++)if(glyph[k][i]&(1<<j))rect(x+i*z,y+j*z,z,z,col);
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
/* Verified against the pinned December 9 game's purse addition and
   spending routines, and its save-confirmation dirty-flag paths. */
#define GAME_WALLET ((volatile EpMoney*)0x0203d068u)
#define GAME_DIRTY ((volatile B*)0x02023660u)
#define GAME_RESIDENT (*(volatile B*)0x0201b44cu)
static int has_resident(void){return GAME_RESIDENT && *GAME_WALLET<=EP9_MONEY_CAP;}
static int wallet(int delta,int *applied){
 return ep9_wallet_commit(GAME_WALLET,GAME_DIRTY,GAME_RESIDENT,delta,applied);
}
static void wallet_label(int right,int y,int label){
 char balance[13];int n=ep9_money_text(*GAME_WALLET,balance);
 int x=right-6*n;
 txt(x,y,balance,MINT);
 if(label&&x>=182)txt(x-30,y,"CASH",GRAY);
}
static void person(int x,int y,int look,int step){
 const unsigned char *lk=ab_look();
 int hair=look==1?BROWN:look==2?INK:46,coat=look==2?ORANGE:look==1?PINK:47;
 int skin=look?SKIN:45,bottom=look?INK:48;
 int shape=look?0:lk[0]%30;
 int tw=(shape==1||shape==7||shape==10||shape==12||shape==13||shape==15||shape==21)?7:(shape==4||shape==9||shape==14||shape==19)?4:5;
 int f=(step>>2)&3,l=f==1,r=f==3;
 rect(x-7,y-2,14,2,DEEP);
 rect(x-5,y-8,10,4,DEEP);
 rect(x-5-l,y-5,4,4-l,bottom);rect(x+1+r,y-5,4,4-r,bottom);
 rect(x-6-l,y-2-l,5,2,WHITE);rect(x+1+r,y-2-r,5,2,WHITE);
 y-=l|r;
 rect(x-tw-2,y-16,2*tw+4,10,INK);rect(x-tw,y-15,2*tw,8,coat);
 rect(x-tw-2,y-12+l,2,5,coat);rect(x+tw,y-12+r,2,5,coat);
 rect(x-tw-2,y-8+l,2,3,skin);rect(x+tw,y-8+r,2,3,skin);
 rect(x-2,y-13,4,3,WHITE);rect(x-1,y-12,2,2,GOLD);
 rect(x-7,y-23,13,9,hair);rect(x-5,y-25,9,2,hair);
 rect(x-4,y-21,10,7,look==1?ORANGE:skin);
 rect(x-5,y-22,5,3,hair);rect(x-5,y-20,2,3,hair);
 rect(x-1,y-19,1,2,INK);rect(x+4,y-19,1,2,INK);
 rect(x+1,y-16,3,1,BROWN);rect(x-6,y-18,2,2,skin);
 if(look==1){rect(x-8,y-25,5,5,BROWN);rect(x-6,y-23,3,2,GOLD);}
 else if(look==2){rect(x-6,y-24,11,4,RED);rect(x-4,y-22,13,2,ORANGE);}
 else {
  int cut=lk[18]%5;
  int style=lk[5]%15,hat=lk[15]%6;
  if(style==3){rect(x-7,y-25,13,4,BLUE);rect(x-5,y-23,9,3,skin);}
  if(style==2||style==7||style==9||style==10||style==11){rect(x-7,y-22,3,12,hair);if(style==11)rect(x+6,y-21,3,10,hair);}
  if(style==4||style==12||style==13)for(int j=0;j<4;j++)rect(x-5+j*3,y-27+(j&1),2,4,hair);
  if(style==5||style==14){rect(x-8,y-24,15,5,hair);rect(x-5,y-27,10,4,hair);}
  if(style==8||style==11){rect(x-8,y-27,4,4,hair);if(style==11)rect(x+5,y-27,4,4,hair);}
  if(style==1||style==6)rect(x-6,y-22,12,2,hair);
  if(hat){int c=hat==5?GOLD:hat==3?RED:coat;rect(x-7,y-26,13,4,c);rect(x-8,y-22,16,2,c);}
  if(lk[2]==4){rect(x-2,y-21,2,1,INK);rect(x+3,y-21,2,1,INK);}
  if(lk[24]){rect(x-2,y-20,9,2,INK);rect(x-1,y-20,2,1,ICE);rect(x+4,y-20,2,1,ICE);}
  if(lk[17]){rect(x-4,y-17,10,lk[17]==2?4:2,hair);rect(x,y-16,4,1,skin);}
  if(lk[23]){rect(x-3,y-17,1,1,BROWN);rect(x-1,y-17,1,1,BROWN);rect(x-2,y-16,1,1,BROWN);rect(x+4,y-17,1,1,BROWN);}
  if(cut==1){rect(x-tw-2,y-13,2*tw+4,5,coat);rect(x-tw-2,y-11,2*tw+4,1,DEEP);rect(x-1,y-13,2,6,WHITE);}
  if(cut==2){rect(x-tw-2,y-12,2,4,skin);rect(x+tw,y-12,2,4,skin);rect(x-1,y-13,2,1,WHITE);}
  if(cut==3){rect(x-tw,y-15,2*tw,2,DEEP);rect(x-tw-2,y-12,2,4,coat);rect(x+tw,y-12,2,4,coat);rect(x-1,y-14,2,6,ICE);}
  if(style!=3&&!hat){rect(x-5,y-24,7,1,hair);rect(x-2,y-22,7,1,hair);}
  if(lk[3]==1||lk[3]==3)rect(x+1,y-16,3,1,WHITE);
 }
}
static void dog(int x,int y,int t){
 int f=(t>>2)&1;
 rect(x-8,y-2,16,2,DEEP);rect(x-6,y-5,3,4-f,WHITE);rect(x+2,y-5,3,3+f,WHITE);
 rect(x-7,y-8,13,5,ORANGE);rect(x-8,y-9,2,4,BROWN);rect(x-9,y-10-f,2,2,WHITE);
 rect(x,y-9,6,3,RED);rect(x,y-13,8,6,GOLD);rect(x-1,y-12,3,5,BROWN);
 rect(x+4,y-10,5,3,WHITE);rect(x+5,y-12,1,2,INK);rect(x+8,y-10,2,2,INK);
}
#ifdef EP9_SMOKE
static int game(int id,int difficulty){return 1;}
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
 U resident[4];ab_colors(ab_look(),resident);
 for(int i=0;i<4;i++)PAL[45+i]=resident[i];
}
static void dma(const void*src,void*dst,int words){
 volatile unsigned*reg=(volatile unsigned*)0x40000d4;
 reg[0]=(unsigned)src;reg[1]=(unsigned)dst;reg[2]=0x84000000|words;
}
static void panorama(int x,int tick){
 U*d=page()+14*120;
 for(int y=0;y<116;y++,d+=120)dma(shore+960*y+(x&~3),d,60);
 int b=260-((tick>>1)%300);
 for(int j=0;j<3;j++){
  int a=b+j*9,y=25+((j+tick/13)&3);
  if(a>0&&a<232){rect(a,y,2,1,INK);rect(a+2,y+1,2,1,INK);rect(a+4,y,2,1,INK);}
 }
}
static void panel(int x,int y,int w,int h){
 rect(x+2,y+3,w,h,INK);rect(x,y,w,h,ICE);rect(x+1,y+1,w-2,h-2,DEEP);
 rect(x+2,y+2,w-4,1,BLUE);
}
/* Title entry retains the two original displaced loads. The second
   entry is fixed at +32 and replaces the original Stories and Packs
   menu call, compare and conditional branch. Original return paths
   are kept for every old selection and cancel. */
__asm__(".section .entry,\"ax\"\n.thumb\n.balign 4\n"
        "bl visit\n ldr r3,[sp,#48]\n ldr r2,=0xa9f0\n"
        "ldr r0,=0x080d2bad\n bx r0\n .ltorg\n"
        ".balign 32\n.global ep9_story_entry\n.thumb_func\nep9_story_entry:\n"
        "bl tram_menu\n cmp r0,#0\n bge 1f\n"
        "ldr r3,=0x080c3785\n bx r3\n"
        "1: ldr r3,=0x080c3789\n bx r3\n .ltorg\n .text\n");
static void trip(void);
static void run_visit(void){
 wait();
 U display=IO(0),pal[84];for(int i=0;i<84;i++)pal[i]=PAL[i];
 IO(0)=0x484;
 light(2,0);
 rect(0,0,240,160,INK);wait();IO(0)=0x414;
 trip();
 while(keys())wait();
 IO(0)=0x483;
 for(int i=0;i<84;i++)PAL[i]=pal[i];
 dma((void*)0x02027270,(void*)0x06000000,19200);
 wait();IO(0)=display;
}
/* Called ONLY from the active-life Stories and Packs menu. Never read
   a title-screen look or create a replacement resident. */
int tram_menu(const char* title,const char*const*items,int count){
 int (*menu)(const char*,const char*const*,int)=(void*)0x0804870d;
 if(count<2||count>4)return menu(title,items,count);
 const char *rows[5];
 for(int i=0;i<count;i++)rows[i]=items[i];
 rows[count]=has_resident()?"EP9 / THE LAST TRAM":"EP9 / LOAD A BORE FIRST";
 for(;;){
  int n=menu(title,rows,count+1);
  if(n!=count)return n>=count?-1:n;
  if(has_resident())run_visit();
  else {const char*back[]={"RETURN"};menu("LOAD A SAVED BORE FIRST",back,1);}
 }
}
void visit(void){
 wait();
 U*v=(U*)0x06000000;
 const char*s="EP9 IN STORY";
 for(int y=0;y<13;y++)for(int x=0;x<80;x++)
  v[240*(138+y)+8+x]=y==0||y==12?RGB(13,29,24):RGB(2,3,7);
 for(int i=0;i<12;i++){
  int ch=s[i];if(ch==32)continue;
  for(int x=0;x<5;x++)for(int y=0;y<7;y++)
   if(glyph[ch>=65?ch-65:ch-48+26][x]&(1<<y))
    v[240*(141+y)+12+i*6+x]=i<3?0x7fff:RGB(31,24,4);
 }
}
static void title(void){
 rect(0,0,240,160,INK);panorama(92,0);
 panel(12,10,216,75);
 center(18,"EXPANSION 09   /   BORE 1.5",MINT);
 letters(42,33,"THE LAST TRAM",GOLD,2);
 center(57,"ONE STOP SHORT OF SAN BOREAS",WHITE);
 center(71,"A BORE 2 PRELUDE",ICE);
 person(119,123,0,0);dog(100,123,0);
 center(134,"A NEW TRIP   SELECT ENTER CODE",MINT);
 center(147,"B BACK TO YOUR LIFE",GRAY);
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
/* GCC may use this for struct assignment on ARM7. */
void *memcpy(void *out,const void *in,unsigned n){
 B*d=out;const B*s=in;
 for(unsigned j=0;j<n;j++)d[j]=s[j];return out;
}
