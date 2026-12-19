/* A self-contained expansion that runs in EP4's unused tail or as a small
 * independent cartridge. No mutable globals. Only the standalone version
 * initializes video/sound. The pack version borrows BORE's framebuffer. */
typedef unsigned short U;
typedef unsigned char B;
#include "rooms.h"
#include "resident_look.h"
#define C(r,g,b) ((r)|((g)<<5)|((b)<<10))
#define MATTE C(2,3,7)
#define LINE C(7,10,15)
#define PAPER C(30,30,26)
#define MINT C(8,30,24)
#define SUN C(31,23,5)
#define PINK C(31,11,14)
#define RAM(x) (*(volatile U*)(x))
#ifdef HOST
#include <assert.h>
static U buffer[240*160] __attribute__((aligned(4)));
#define FB buffer
#elif defined(SOLO)
#define FB ((U*)0x02000000)
static int keys(void){return (~RAM(0x4000130))&1023;}
static void wait(void){while(RAM(0x4000006)>=160){}while(RAM(0x4000006)<160){}}
static void show(void){
 wait();
 *(volatile unsigned*)0x40000d4=(unsigned)FB;
 *(volatile unsigned*)0x40000d8=0x6000000;
 *(volatile unsigned*)0x40000dc=0x84004b00;
}
static void fx(int i){
 RAM(0x4000068)=0x8100|48;
 RAM(0x400006c)=0xc000|(i==12?1870:i==10?1730:i==9?1510:930);
}
#elif defined(BORE_LINKED_NIGHT)
#include "../../source/night_record.h"
_Static_assert(COUNT==NIGHT_BAYS,"warehouse count");
extern U *nightNativeFrame(void);
extern const B *nightNativeLook(void);
extern void nightNativeShow(void);
extern void nightNativeSound(int);
extern void ep9NativeWait(void);
extern U ep9NativeKeys(void);
#define FB (nightNativeFrame())
static int keys(void){return ep9NativeKeys();}
static void show(void){nightNativeShow();}
static void wait(void){ep9NativeWait();}
static void fx(int i){nightNativeSound(i);}
#else
#define FB ((U*)0x02027270)
static int keys(void){return ((U(*)(void))0x080279c5u)();}
static void show(void){((void(*)(void))0x0802803du)();}
static void wait(void){((void(*)(void))0x08027e09u)();}
static void fx(int i){((void(*)(int))0x0802f1f9u)(i);}
#endif
#define A 1
#define BACK 2
#define SEL 4
#define START 8
#define RIGHT 16
#define LEFT 32
#define UP 64
#define DOWN 128
#define R 256
#define L 512
#define DIR 240
static const B glyph[][5]={
{126,9,9,9,126},{127,73,73,73,54},{62,65,65,65,34},{127,65,65,34,28},
{127,73,73,73,65},{127,9,9,9,1},{62,65,73,73,122},{127,8,8,8,127},
{65,65,127,65,65},{32,64,65,63,1},{127,8,20,34,65},{127,64,64,64,64},
{127,2,12,2,127},{127,2,4,8,127},{62,65,65,65,62},{127,9,9,9,6},
{62,65,81,33,94},{127,9,25,41,70},{38,73,73,73,50},{1,1,127,1,1},
{63,64,64,64,63},{31,32,64,32,31},{127,32,24,32,127},{99,20,8,20,99},
{3,4,120,4,3},{97,81,73,69,67},
{62,81,73,69,62},{0,66,127,64,0},{98,81,73,73,70},{34,65,73,73,54},
{24,20,18,127,16},{39,69,69,69,49},{62,73,73,73,50},{1,113,9,5,3},
{54,73,73,73,54},{38,73,73,73,62},{32,16,8,4,2},{8,8,8,8,8},
{8,28,62,8,8},{8,8,62,28,8},{0,0,95,0,0},{0,54,54,0,0}};
typedef unsigned int PixelPair __attribute__((may_alias));
_Static_assert(sizeof(PixelPair)==4&&sizeof(U)==2,"GBA pixel pair");
static void box(int x,int y,int w,int h,U c){
#ifdef HOST
 assert(x>=0 && y>=0 && w>=0 && h>=0 && x+w<=240 && y+h<=160);
#endif
 U *p=FB+240*y+x;
 if(w<8){
  for(;h;--h,p+=240)for(int i=0;i<w;i++)p[i]=c;
  return;
 }
 /* The framebuffer and its 480-byte row stride are word-aligned.
    Peel an odd left edge, write identical adjacent pixels in pairs,
    and preserve the unmatched right edge. Small glyphs keep the short loop. */
 const int lead=x&1,pairs=(w-lead)/2,tail=(w-lead)&1;
 const PixelPair both=(PixelPair)c|((PixelPair)c<<16);
 for(;h;--h,p+=240){
  if(lead)p[0]=c;
  PixelPair *dst=(PixelPair*)(p+lead);
  for(int i=0;i<pairs;i++)dst[i]=both;
  if(tail)p[w-1]=c;
 }
}
static void say(int x,int y,const char *s,U c,int scale){
 for(;*s;s++,x+=6*scale){
  int a=*s;if(a==' ')continue;
  int k=a>='A'?a-'A':a>='0'&&a<='9'?a-'0'+26:a=='/'?36:a=='-'?37:a=='<'?38:a=='>'?39:a=='!'?40:41;
  for(int i=0;i<5;i++)for(int j=0;j<7;j++)if(glyph[k][i]&(1<<j))box(x+i*scale,y+j*scale,scale,scale,c);
 }
}
static void num(int x,int y,int n,U col){
 if(n>999){say(x,y,">999",col,1);return;}
 if(n>=100){
  char hundreds[2]={'0'+n/100,0};
  say(x,y,hundreds,col,1);x+=6;n%=100;
 }
 char t[3]={'0'+n/10,'0'+n%10,0};say(x,y,t,col,1);
}
/* Oblique crate: the footprint is still exactly one puzzle tile.
   Distinct top, front and right faces add depth without overlapping
   a neighboring tile or changing the puzzle state. */
static void crate(int x,int y,int ok){
 U hi=ok?C(22,31,23):C(31,27,12),mid=ok?MINT:C(30,16,4),lo=ok?C(2,12,11):C(14,6,3);
 U side=ok?C(4,19,15):C(20,10,3);
 box(x+2,y+14,14,2,MATTE);
 for(int row=0;row<4;row++)box(x+4-row,y+row,11+row,1,hi);
 box(x+1,y+4,11,10,lo);box(x+2,y+5,9,8,mid);
 for(int col=0;col<3;col++)box(x+12+col,y+4-col,1,10-col,side);
 box(x+12,y+4,1,9,lo);box(x+14,y+2,1,8,lo);
 box(x+2,y+5,9,1,hi);box(x+2,y+12,9,1,lo);
 for(int k=0;k<6;k++){box(x+3+k,y+6+k,1,1,lo);box(x+8-k,y+6+k,1,1,lo);}
 if(ok){box(x+3,y+5,7,7,MATTE);for(int k=0;k<2;k++)box(x+4+k,y+8+k,1,1,PAPER);for(int k=0;k<4;k++)box(x+5+k,y+9-k,1,1,PAPER);}
}
/* Embedded shifts keep the resident's appearance for the whole visit.
 * Only the independent cartridge has an optional wardrobe. */
typedef BoreResidentLook Suit;
#if defined(HOST)||defined(SOLO)
static const B limits[]={6,8,6,6,4,5};
#endif
#if !defined(BORE_LINKED_NIGHT)
static Suit guest_look(void){
 Suit guest={{1,0,5,0,1,4}};return guest;
}
#endif
#if defined(HOST)||defined(SOLO)
static Suit initial(void){return guest_look();}
#elif defined(BORE_LINKED_NIGHT)
static Suit initial(void){return boreResidentLook(nightNativeLook());}
#else
static Suit initial(int fromLife){
 if(!fromLife)return guest_look();
 return boreResidentLook((const B*)0x020235f0);
}
#endif
static void worker(int x,int y,int dir,int scale,Suit w){
 static const U skin[]={C(31,27,22),C(31,21,14),C(25,16,11),C(19,12,7),C(12,7,5),C(12,25,21)};
 static const U coat[]={MINT,C(10,18,31),SUN,C(29,9,17),C(31,15,3)};
 int f=dir<0?-1:1,h=w.v[1],hat=w.v[2],face=w.v[3],build=w.v[4],top=w.v[5],s=build==0?4:build==2?2:3;
 U body=skin[w.v[0]],cap=coat[top],hair=C(8,4,7),light=C(18,10,10);
 #define P(a,b,c,d,e) box(x+(a)*scale,y+(b)*scale,(c)*scale,(d)*scale,e)
 P(1,14,14,2,MATTE);
 P(s+1,12,3,3,LINE);P(12-s,12,3,3,LINE);
 P(s,14,4,1,PAPER);P(12-s,14,4,1,PAPER);
 P(s,9,16-2*s,build==3?5:4,cap);
 P(s-1,10,2,3,top==2?body:cap);P(15-s,10,2,3,top==2?body:cap);
 P(s-1,12,2,1,body);P(15-s,12,2,1,body);
 if(top==4){P(s+1,9,1,4,PAPER);P(14-s,9,1,4,PAPER);P(s,11,16-2*s,1,SUN);}
 if(top==1)P(s,11,16-2*s,1,PAPER);
 if(top==3){P(7,9,2,2,PAPER);P(6,12,4,1,MATTE);P(s,7,16-2*s,3,cap);}
 if(top==2)P(6,9,4,1,body);
 if(h==2||h==5||h==6)P(2,3,12,h==5?4:8,hair);
 if(h==6||h==7){P(1,2,4,3,hair);P(11,2,4,3,hair);}
 P(3,3,10,5,body);P(4,2,8,7,body);P(5,8,6,1,body);
 if(h!=3){
  P(3,2,10,2,hair);P(4,1,8,2,hair);P(3,3,2,3,hair);P(11,3,2,3,hair);
  P(5,1,5,1,light);
  if(h==1)P(3,3,10,2,hair);
  if(h==4)for(int i=3;i<13;i+=3)P(i,0,2,3,hair);
  if(h==5){P(2,1,12,3,hair);P(4,0,8,1,light);P(1,2,14,2,hair);}
  if(h==7){P(6,0,4,2,hair);P(7,0,2,1,PINK);}
  if(h==0)P(5,4,2,1,hair);
 }
 for(int e=5;e<11;e+=4){
  int k=e+f;
  P(k,5,2,2,face==1?MATTE:PAPER);
  P(k+(f>0),5,1,2,MATTE);
  if(face==2||face==4){P(k-1,4,4,3,MATTE);P(k,5,2,1,face==4?MINT:PAPER);}
  if(face==5){P(k,4,2,1,MATTE);P(k+(e==5),5,1,1,MATTE);}
 }
 if(face==2||face==4)P(7+f,5,2,1,MATTE);
 if(face==3){P(4,7,8,2,hair);P(6,9,4,1,hair);}
 P(7+f,7,2,1,face==3?PAPER:MATTE);
 if(hat==1||hat==5){
  P(3,1,10,3,hat==5?SUN:cap);P(5,0,6,1,hat==5?SUN:cap);P(2+f,3,12,1,hat==5?C(31,15,3):PAPER);
  P(7,1,2,2,PAPER);
 }else if(hat==2){P(4,1,8,3,PINK);P(3,3,10,1,PAPER);P(7,0,2,1,PAPER);}
 else if(hat==3){P(2,3,12,1,SUN);P(1,4,2,2,PINK);}
 else if(hat==4){P(4,0,8,4,C(10,15,28));P(4,3,8,1,SUN);P(11,1,2,2,PAPER);}
 #undef P
}
#if defined(HOST)||defined(SOLO)
static void locker(const Suit *w,int row){
 static const char *const names[]={"SKIN","HAIR","HAT","FACE","BUILD","GEAR"};
 static const char *const item[6][8]={
  {"PEACH","HONEY","TAN","BRONZE","UMBER","MINT"},
  {"CROP","BOWL","LONG","BALD","SPIKES","AFRO","PIGTAILS","BUNS"},
  {"NONE","CAP","BEANIE","BAND","FEZ","HARD HAT"},
  {"BRIGHT","DOTS","SPECS","BEARD","VISOR","BROWS"},
  {"LEAN","REGULAR","BROAD","SHORT"},
  {"TEE","STRIPE","TANK","HOODIE","SAFETY"}};
 box(0,0,240,160,MATTE);
 say(10,10,"SHIFT LOCKER",PAPER,2);
 box(9,37,82,85,LINE);box(11,39,78,81,C(4,6,13));
 for(int i=0;i<6;i++){
  int y=38+14*i;
  if(row==i)box(97,y-3,135,13,C(5,11,17));
  say(101,y,names[i],row==i?MINT:PAPER,1);
  say(151,y,item[i][w->v[i]],row==i?SUN:PAPER,1);
  if(row==i){say(141,y,"<",SUN,1);say(221,y,">",SUN,1);}
 }
 worker(18,48,1,4,*w);
 say(10,132,"A WEAR    B CANCEL    SELECT RESET",MINT,1);
 say(10,145,"THIS SHIFT ONLY",SUN,1);
}
#endif
/* During load, pull each pad backwards through wall-free cells, ignoring
 * other boxes. Any square this cannot reach is unsafe even in an empty bay. */
static const int delta[4]={1,-1,10,-10};
enum Notice { QUIET, EMPTY_HISTORY, NO_PUSH, SHELF_AHEAD, NO_PUSH_SPACE };
enum Hint { UNCHECKED, ON_ROUTE, REJOIN, OFF_ROUTE, REJOIN_TWO };
typedef struct{B pos,assisted,notice,hint,stand,crate,mirror,wall[70],goal[70],has[70],safe[70],marks[70],hist[128];int first,n,shoved,face,left,id;Suit worn;} Run;
/* Reflect room and authored path without duplicating ROM data. */
static int reflected_cell(int i){return i/10*10+9-i%10;}
static char room_cell(int id,int i,int mirror){return rooms[id][mirror?reflected_cell(i):i];}
static void load_variant(Run *p,int id,int mirror){
 B q[70];int end=0;p->mirror=(B)!!mirror;
 p->hint=UNCHECKED;p->assisted=p->notice=0;p->n=p->first=p->shoved=p->left=0;p->face=1;p->id=id;
 for(int i=0;i<70;i++){
  p->marks[i]=0;
  char a=room_cell(id,i,p->mirror);p->wall[i]=a=='#';p->safe[i]=p->goal[i]=a=='.';p->has[i]=a=='B';
  p->left+=p->has[i];if(a=='@')p->pos=i;
  if(p->goal[i])q[end++]=i;
 }
 for(int i=0;i<end;i++)for(int j=0;j<4;j++){
  int d=delta[j],a=q[i]+d;
  if(!p->wall[a]&&!p->safe[a]&&!p->wall[a+d]){
   p->safe[a]=1;q[end++]=a;
  }
 }
}
#ifdef HOST
static void load(Run *p,int id){load_variant(p,id,0);}
#endif
/* Never call a merely unusual solution blocked. These tests prove an
 * immovable crate, including a solid 2x2 of shelves and crates. */
static int blocked(const Run *p){
 for(int k=11;k<59;k++)if(p->has[k]&&!p->goal[k]){
  if(!p->safe[k])return k;
  for(int i=-1;i<=1;i+=2)for(int j=-10;j<=10;j+=20){
   int a=k+i,b=k+j,c=b+i;
   if((p->wall[a]||p->has[a])&&(p->wall[b]||p->has[b])&&(p->wall[c]||p->has[c]))return k;
  }
 }
 return 0;
}
typedef struct{B from[70];int crate,d,stand;} Guide;
static int direction(char k){return k=='r'?1:k=='l'?-1:k=='u'?-10:10;}
static int variant_direction(char k,int mirror){
 int d=direction(k);return mirror&&(d==1||d==-1)?-d:d;
}
/* A nonzero parent marks a reachable floor tile; the starting tile is
 * its own parent. Target zero requests the entire connected component. */
static int walk_map(const B *wall,const B *boxes,int start,int target,B *from){
 B queue[70];int end=1;
 for(int i=0;i<70;i++)from[i]=0;
 queue[0]=start;from[start]=start;
 for(int i=0;i<end && !from[target];i++)for(int j=0;j<4;j++){
  int a=queue[i]+delta[j];
  if(!from[a] && !wall[a] && !boxes[a]){
   queue[end++]=a;from[a]=queue[i];
  }
 }
 return from[target];
}
/* Bounded two-push recovery of one displaced crate. Check both actual
 * pushes and the worker's reachable side between them, then the next
 * authored stand in the final layout. No speculative route is displayed.
 * Called only on a changed board while Guide is enabled. */
static int rejoin_two(const Run *p,const B *reachable,const B *target,int extra,int missing,int next){
 B middle[70],from[70];
 for(int i=0;i<4;i++){
  int d=delta[i],m=extra+d,stand=extra-d,e=missing-m;
  if(stand<0||stand>=70||m<0||m>=70||!reachable[stand]||p->wall[m]||p->has[m])continue;
  if(e!=1&&e!=-1&&e!=10&&e!=-10)continue;
  int second=m-e;
  if(second<0||second>=70||p->wall[second])continue;
  for(int j=0;j<70;j++)middle[j]=p->has[j];
  middle[extra]=0;middle[m]=1;
  if(!walk_map(p->wall,middle,extra,second,from))continue;
  if(next&&!walk_map(p->wall,target,m,next,from))continue;
  return stand;
 }
 return 0;
}
/* Scan the authored route only when the crates change. With exactly one
 * extra crate, the two sums are the actual extra and missing tile indices.
 * One legal push can restore the layout only if these tiles are neighbors.
 * After that push the worker must also be able to reach the next stand.
 * Later valid rejoins leave fewer pushes. An exact route match wins. */
static void pick_hint(Run *p,const B *reachable){
 B boxes[70],after[70];int pos=0,extras=0,extra=0,missing=0;
 for(int i=0;i<70;i++){
  char c=room_cell(p->id,i,p->mirror);boxes[i]=c=='B';if(c=='@')pos=i;
  if(p->has[i] && !boxes[i]){extras++;extra+=i;}
  if(!p->has[i] && boxes[i])missing+=i;
 }
 p->hint=OFF_ROUTE;
 int two_stand=0,two_crate=0;
 for(const char *s=paths[p->id];;s++){
  int d=*s?variant_direction(*s,p->mirror):0,a=pos+d;
  if(*s && !boxes[a]){pos=a;continue;}
  if(*s && !extras && reachable[pos]){
   p->hint=ON_ROUTE;p->stand=pos;p->crate=a;return;
  }
  if(extras==1){
   int step=missing-extra;
   if(step==1 || step==-1 || step==10 || step==-10){
    int stand=extra-step;
    if(reachable[stand] && (!*s || walk_map(p->wall,boxes,extra,pos,after))){
     p->hint=REJOIN;p->stand=stand;p->crate=extra;
    }
   }
   if(p->hint!=REJOIN){
    int stand=rejoin_two(p,reachable,boxes,extra,missing,*s?pos:0);
    if(stand){two_stand=stand;two_crate=extra;}
   }
  }
  if(!*s)break;
  int dest=a+d;
  boxes[a]=0;boxes[dest]=1;
  if(p->has[a]){extras++;extra+=a;}else missing-=a;
  if(p->has[dest]){extras--;extra-=dest;}else missing+=dest;
  pos=a;
 }
 if(p->hint==OFF_ROUTE&&two_stand){
  p->hint=REJOIN_TWO;p->stand=two_stand;p->crate=two_crate;
 }
}
static int guide(Run *p,Guide *g){
 if(p->hint==OFF_ROUTE)return 0;
 walk_map(p->wall,p->has,p->pos,p->hint==UNCHECKED?0:p->stand,g->from);
 if(p->hint==UNCHECKED)pick_hint(p,g->from);
 if(p->hint==OFF_ROUTE)return 0;
 g->stand=p->stand;g->crate=p->crate;g->d=g->crate-g->stand;
 return p->hint;
}
static int last_push(const Run *p){
 int i=p->n-1;
 while(i>=0 && !(p->hist[(p->first+i)&127]&4))i--;
 return i;
}
static int play(Run *p,int k){
 p->notice=QUIET;
 if(k==A||k==SEL){
  int keep=k==SEL?last_push(p):p->n-1;
  if(keep<0){p->notice=k==A?EMPTY_HISTORY:NO_PUSH;return 0;}
  while(p->n>keep){
   int e=p->hist[(p->first+ --p->n)&127],d=delta[e&3],a=p->pos;
   if(e&4){p->hint=UNCHECKED;p->has[a+d]=0;p->has[a]=1;p->shoved--;p->left+=p->goal[a+d]-p->goal[a];}
   p->pos-=d;p->face=(e&8)?-1:1;
  }
  p->assisted=1;
  return 9;
 }
 int j=k&RIGHT?0:k&LEFT?1:k&DOWN?2:3,d=delta[j],a=p->pos+d,ret=9;
 if(p->wall[a]){p->notice=SHELF_AHEAD;return 0;}
 if(p->has[a]){
  if(p->wall[a+d]||p->has[a+d]){p->notice=NO_PUSH_SPACE;return 0;}
  p->hint=UNCHECKED;p->has[a]=0;p->has[a+d]=1;p->shoved++;p->left+=p->goal[a]-p->goal[a+d];
  j|=4;ret=p->goal[a+d]?12:10;
 }
 if(p->face<0)j|=8;
 if(d==1||d==-1)p->face=d;
 if(p->n==128){p->first=(p->first+1)&127;p->n--;}
 p->hist[(p->first+p->n++)&127]=j;p->pos=a;return ret;
}
/* A positive score is also the bay's clear marker. All bays start with
 * an unparked crate, so zero is available for an unplayed bay. */
/* The high bits belong to the Stockroom. Only the original 30 scores and
 * medal bits cross the native save boundary. */
typedef struct {int best[LAYOUTS];unsigned long long gold,clean;} Shift;
static int deck_start(int id){return id<COUNT?0:COUNT;}
static int deck_size(int id){return id<COUNT?COUNT:STOCKROOM_BAYS;}
static int cycle_bay(int id,int offset){
 int first=deck_start(id),size=deck_size(id);
 return first+(id-first+offset+size)%size;
}
/* Prefer remaining clears, then Gold, then Clean. Start after the current
   bay so Select advances around the current goal tier without trapping it. */
static inline int next_goal(const Shift*s,int current){
 for(int tier=0;tier<3;tier++)for(int step=1;step<=deck_size(current);step++){
  int i=cycle_bay(current,step);unsigned long long bit=1ULL<<i;
  if(tier==0?!s->best[i]:tier==1?!(s->gold&bit):!(s->clean&bit))return i;
 }
 return current;
}
static int finish_bay(Shift *shift,const Run *p){
 int previous=shift->best[p->id];
 if(!previous || p->shoved<previous)shift->best[p->id]=p->shoved;
 if(p->shoved<=pars[p->id]){
  unsigned long long bit=1ULL<<p->id;
  shift->gold|=bit;
  if(!p->assisted)shift->clean|=bit;
 }
 return previous;
}
static void best_number(int x,int y,int best,U ink){
 if(best)num(x,y,best,ink);else say(x,y,"--",ink,1);
}
static const char *const zones[]={"DOCKS","DEPOT","VAULT","TOWER","ANNEX","STOCK"};
static const U accent[]={MINT,C(11,24,31),C(31,16,21),C(30,23,7),C(22,18,31),C(31,16,7)};
static void shelf(int i,int z){
 int x=9+(i%10)*16,y=23+(i/10)*16;
 box(x,y,16,16,MATTE);
 for(int row=0;row<3;row++)box(x+3-row,y+row,12+row,1,C(16-row*2,21-row*2,25-row*2));
 box(x+1,y+3,12,10,C(8,12,17));box(x+13,y+3,2,10,C(4,7,12));
 box(x+2,y+4,10,3,C(5,7,12));box(x+2,y+8,10,3,C(5,7,12));
 box(x+1,y+7,12,1,C(13,18,22));box(x+1,y+11,12,2,LINE);
 box(x+2,y+13,2,2,C(12,16,20));box(x+10,y+13,2,2,C(12,16,20));
 if(i<10||i>=60){
  box(x+3,y+5,8,1,accent[z]);box(x+3+(i%4)*2,y+9,2,2,C(22,24,26));
 }else if(i%4==0)box(x+8,y+9,3,2,accent[z]);
}
static void tile(Run *p,int i){
 if(p->wall[i]){shelf(i,p->id/6);return;}
 int x=9+(i%10)*16,y=23+(i/10)*16;
 box(x,y,16,16,C(4,6,11));box(x+1,y+1,15,15,C(5,8,13));
 box(x+2,y+2,1,1,LINE);box(x+14,y+14,1,1,LINE);
 box(x+1,y+15,15,1,C(3,5,9));box(x+15,y+1,1,14,C(4,6,10));
 if(p->goal[i]){
  box(x+2,y+2,12,12,MINT);box(x+3,y+3,10,10,C(2,12,12));
  box(x+5,y+7,6,2,MINT);box(x+7,y+5,2,6,MINT);
 }
 if(p->has[i])crate(x,y,p->goal[i]);else if(i==p->pos)worker(x,y,p->face,1,p->worn);
}
/* One-based bay numbers match the briefing. Negative numbers reflect
 * the board. Each short route has its own visit-only record. */
typedef struct {const char *name;B stages,limit;signed char bays[5];} Contract;
static const Contract contracts[]={
 {"ANNEX TRIO",3,83,{28,29,30}},
 {"EARLY BIRD",3,22,{3,5,8}},
 {"CROSSTOWN",3,40,{10,17,23}},
 {"MIRROR RUN",3,63,{-25,-26,-27}},
 {"GRAND TOUR",5,80,{6,-12,18,-24,30}},
 {"NIGHT OWL",4,44,{4,-11,16,-22}}
};
enum { CARDS=sizeof contracts/sizeof *contracts };
enum PrecisionScreen { BRIEF, FLOOR, CHECKPOINT, OVER_BUDGET, JAMMED, COMPLETE };
typedef struct {int card,stage,spent;enum PrecisionScreen screen;B *best;} Precision;

static int contract_id(const Contract *c,int stage){
 int bay=c->bays[stage];
 return (bay<0?-bay:bay)-1;
}
static int contract_par(const Contract *c,int from){
 int n=0;
 for(int i=from;i<c->stages;i++)n+=pars[contract_id(c,i)];
 return n;
}
/* Reserve the independently verified minimum for every later bay. */
static int bay_budget(const Precision *run){
 const Contract *c=&contracts[run->card];
 return c->limit-run->spent-contract_par(c,run->stage+1);
}
static void precision_load(Precision *run,Run *p,int stage){
 const Contract *c=&contracts[run->card];
 if(!stage)run->spent=0;
 run->stage=stage;run->screen=FLOOR;
 load_variant(p,contract_id(c,stage),c->bays[stage]<0);
}
static int precision_move(Precision *run,Run *p,int key){
 if(run->screen!=FLOOR || !(key&DIR))return 0;
 int action=play(p,key&DIR);
 if(action<10)return action;
 run->spent++;
 /* Every unparked crate still needs at least one push. */
 if(p->left>bay_budget(run))run->screen=OVER_BUDGET;
 else if(!p->left){
  if(run->stage+1<contracts[run->card].stages)run->screen=CHECKPOINT;
  else {
   run->screen=COMPLETE;
   B *best=&run->best[run->card];
   if(!*best || run->spent<*best)*best=run->spent;
  }
 }else if(blocked(p))run->screen=JAMMED;
 return action;
}
static void precision_card(const Precision *run,const Run *p){
 const Contract *c=&contracts[run->card];
 int par=contract_par(c,0),best=run->best[run->card];
 box(0,0,240,160,MATTE);box(8,6,224,1,LINE);
 say(12,15,"PRECISION SHIFT",SUN,2);
 for(int i=0;i<CARDS;i++){
  int x=196+7*i;
  box(x,18,5,6,run->best[i]?MINT:LINE);
  if(i==run->card)box(x,26,5,2,SUN);
 }
 if(run->screen==BRIEF){
  box(8,36,224,18,C(4,7,12));
  say(12,42,"<",MINT,1);say(28,42,c->name,PAPER,1);say(222,42,">",MINT,1);
  say(139,42,"CARD",MINT,1);num(171,42,run->card+1,PAPER);
  say(186,42,"/",MINT,1);num(195,42,CARDS,PAPER);
  int mirrored=0;
  say(12,62,"BAYS",PAPER,1);
  for(int i=0;i<c->stages;i++){
   int id=contract_id(c,i),x=53+36*i;
   if(c->bays[i]<0){mirrored=1;say(x-7,62,"M",SUN,1);}
   num(x,62,id+1,accent[id/6]);
   if(i+1<c->stages)say(x+17,62,">",PAPER,1);
  }
  say(12,79,"PUSHES",SUN,1);num(60,79,c->limit,SUN);
  say(88,79,"PAR",PAPER,1);num(114,79,par,PAPER);
  say(154,79,"SPARE",MINT,1);num(193,79,c->limit-par,MINT);
  box(8,91,224,1,LINE);
  say(12,98,"SESSION BEST",MINT,1);best_number(92,98,best,PAPER);
  if(best==par)say(145,98,"PERFECT!",SUN,1);
  else if(mirrored)say(145,98,"M MIRRORED",SUN,1);
  say(12,111,"NO GUIDE OR UNDO / WALK FOR FREE",PAPER,1);
  say(12,121,"PRACTICE / NO WAGES OR BAY MEDALS",PAPER,1);
  say(12,140,"A  START SHIFT       B  BAY SELECT",MINT,1);
 }else{
  const char *label=run->screen==CHECKPOINT?"BAY CLEAR":run->screen==COMPLETE?"CONTRACT FILLED":
                    run->screen==JAMMED?"CRATE STUCK":"BUDGET EXCEEDED";
  say(12,43,label,run->screen==JAMMED||run->screen==OVER_BUDGET?PINK:MINT,1);
  say(146,43,c->name,PAPER,1);
  say(12,59,titles[p->id],PAPER,1);
  say(12,76,"PUSHES USED",PAPER,1);num(91,76,run->spent,SUN);say(110,76,"/",PAPER,1);num(120,76,c->limit,PAPER);
  if(run->screen==OVER_BUDGET)say(12,91,"TOO FEW PUSHES LEFT TO FINISH",PINK,1);
  else {say(12,91,"SESSION BEST",MINT,1);best_number(92,91,best,PAPER);}
  if(run->screen==CHECKPOINT){
   int next=run->stage+1;
   say(12,113,c->bays[next]<0?"A  NEXT MIR":"A  NEXT BAY",SUN,1);
   say(92,113,titles[contract_id(c,next)],PAPER,1);
   say(146,76,"SPARE",MINT,1);num(186,76,bay_budget(run),MINT);
  }else if(run->screen==COMPLETE){
   say(12,113,"A  SHIFT BRIEF",MINT,1);
   if(run->spent==par)say(146,91,"PERFECT!",SUN,1);
  }
  say(12,140,"R  RESTART SHIFT    B  SHIFT BRIEF",PAPER,1);
 }
 box(8,131,224,1,LINE);
}
static void precision_floor(const Precision *run,Run *p,int full){
 const Contract *c=&contracts[run->card];
 if(full){
  box(0,0,240,160,MATTE);say(9,6,p->mirror?"MIR":"BAY",accent[p->id/6],1);num(31,6,p->id+1,PAPER);
  num(57,6,run->stage+1,SUN);say(71,6,"/",SUN,1);num(79,6,c->stages,SUN);
  say(110,6,titles[p->id],PAPER,1);
  box(8,22,162,114,LINE);for(int i=0;i<70;i++)tile(p,i);
  say(177,27,"PUSH LEFT",SUN,1);say(177,54,"BAY LEFT",PAPER,1);
  say(177,81,"UNPARKED",MINT,1);say(177,108,"PUSH/PAR",PAPER,1);
  say(193,120,"/",PAPER,1);num(202,120,pars[p->id],PAPER);
  box(8,141,224,1,LINE);say(9,147,"R RESTART SHIFT    B LEAVE RUN",PAPER,1);
 }
 box(177,38,14,9,MATTE);num(177,39,c->limit-run->spent,SUN);
 box(177,64,14,9,MATTE);num(177,65,bay_budget(run),PAPER);
 box(177,92,14,9,MATTE);num(177,93,p->left,MINT);
 box(177,119,14,9,MATTE);num(177,120,p->shoved,p->shoved>pars[p->id]?SUN:PAPER);
}
#ifndef HOST
static void precision_visit(Run *p,B *session_best){
 Precision run;run.card=0;run.screen=BRIEF;run.best=session_best;
 int old=keys(),repeat=0,dirty=1,full=1;
 for(;;){
  if(dirty){
   if(run.screen==FLOOR)precision_floor(&run,p,full);
   else precision_card(&run,p);
   show();dirty=full=0;
  }else wait();
  int held=keys(),press=held&~old;old=held;
  if(!(held&DIR))repeat=0;
  if(press&BACK){
   if(run.screen==BRIEF)return;
   run.screen=BRIEF;dirty=1;continue;
  }
  if(run.screen==BRIEF && (press&(LEFT|RIGHT))){
   run.card=(run.card+(press&LEFT?CARDS-1:1))%CARDS;
   dirty=1;fx(9);continue;
  }
  if((run.screen==BRIEF && (press&A)) || (run.screen!=BRIEF && (press&R)) ||
     (run.screen==CHECKPOINT && (press&A))){
   int advance=run.screen==CHECKPOINT && !(press&R);
   precision_load(&run,p,advance?run.stage+1:0);
   repeat=held&DIR?13:0;dirty=full=1;fx(10);continue;
  }
  if(run.screen==COMPLETE && (press&A)){run.screen=BRIEF;dirty=1;continue;}
  if(run.screen!=FLOOR)continue;
  if(repeat>0)repeat--;
  if(!(held&DIR) || (!(press&DIR) && repeat))continue;
  int before=p->pos;
  repeat=press&DIR?13:6;
  int action=precision_move(&run,p,held&DIR);
  if(!action){if(press&DIR)fx(0);continue;}
  if(run.screen==FLOOR){
   tile(p,before);tile(p,p->pos);
   if(action>=10)tile(p,2*p->pos-before);
  }
  fx(action);dirty=1;
 }
}
#endif

static void board(Run *p,int id,int full,int best){
 /* Restore only squares covered by the previous hint or warning. Redrawing
  * all seventy tiles on each step can drop short presses during music. */
 for(int i=0;i<70;i++)if(p->marks[i]){
  if(!full)tile(p,i);
  p->marks[i]=0;
 }
 if(full){
  box(0,0,240,160,MATTE);box(0,0,240,18,C(4,7,12));say(9,5,p->mirror?"MIR":"BAY",accent[id/6],1);num(31,5,id-deck_start(id)+1,PAPER);
  say(44,5,"/",PAPER,1);num(51,5,deck_size(id),PAPER);
  say(78,5,titles[id],PAPER,1);say(199,5,zones[id/6],accent[id/6],1);
  box(8,22,162,114,LINE);
  for(int i=0;i<70;i++)tile(p,i);
  say(178,27,"CRATES",MINT,1);say(178,51,"PUSHES",PAPER,1);say(178,75,"PAR",SUN,1);
  num(178,86,pars[id],SUN);
  say(208,75,"BEST",MINT,1);best_number(208,86,best,MINT);
  say(178,117,"R RETRY",PINK,1);say(178,128,"B EXIT",PAPER,1);
  box(8,141,224,1,LINE);
 }
 box(178,38,55,10,MATTE);num(178,39,p->left,MINT);say(193,39,"LEFT",PAPER,1);
 box(178,61,54,10,MATTE);num(178,62,p->shoved,p->shoved>pars[id]?PINK:PAPER);
 box(178,101,60,10,MATTE);
 if(p->shoved>pars[id])say(178,102,"OVER PAR",PINK,1);
 else say(178,102,p->assisted?"ASSISTED":"CLEAN RUN",p->assisted?PAPER:SUN,1);
}
static void modal(Run *p,int id,int help,int previous){
 box(0,18,240,142,MATTE);box(8,24,224,114,help?MINT:SUN);box(9,25,222,112,MATTE);
 if(help){
  say(23,31,"SHIFT MANUAL",SUN,1);
  say(23,44,"D-PAD  PUSH ALL CRATES ONTO PADS",PAPER,1);
  say(23,54,"L  GUIDE: FOLLOW DOTS THEN PUSH",MINT,1);
  say(23,64,"A  UNDO STEP    SELECT  UNDO PUSH",PAPER,1);
  say(23,74,"R  RETRY BAY    B  LEAVE BAY",PAPER,1);
  say(23,89,"GOLD   FINISH AT PAR OR BETTER",SUN,1);
  say(23,99,"CLEAN  GOLD WITHOUT GUIDE OR UNDO",PAPER,1);
#ifdef BORE_LINKED_NIGHT
  say(23,109,id>=COUNT?"STOCKROOM BEST IS THIS SESSION":p->mirror?"MIRROR BEST IS THIS SESSION":"BEST   FEWEST PUSHES IN YOUR LIFE",MINT,1);
  say(23,116,id>=COUNT||p->mirror?"NO WAGES OR SAVED MEDALS":"CLEAR 50 / GOLD 25 / CLEAN 25",SUN,1);
#else
  say(23,109,"BEST   FEWEST PUSHES THIS SESSION",MINT,1);
#endif
  if(help==2 && id<COUNT)say(16,125,"L STOCKROOM  R PRECISION  A/B CLOSE",MINT,1);
  else say(23,123,"A / B / START  CLOSE",MINT,1);
 }else{
  const char *result=p->shoved>pars[id]?"BAY CLEAR!":p->assisted?"GOLD SHIFT!":"CLEAN SHIFT!";
  say(25,50,result,SUN,2);
  say(26,74,"PUSHES",PAPER,1);num(68,74,p->shoved,MINT);say(103,74,"PAR",PAPER,1);num(129,74,pars[id],SUN);
  const char *record=!previous?"FIRST RECORD":p->shoved<previous?"NEW BEST":
                     p->shoved==previous?"TIED BEST":"BEST STANDS";
  say(26,85,record,MINT,1);
  if(previous){say(134,85,"PREV",PAPER,1);num(166,85,previous,PAPER);}
  say(26,99,id+1==COUNT||id+1==LAYOUTS?"A  FINISH SHIFT":"A  NEXT BAY",MINT,1);
  say(26,113,"R  RETRY BAY     B  BAY SELECT",PAPER,1);
  if(id>=COUNT)say(26,124,"STOCKROOM / SESSION RECORD ONLY",MINT,1);
  else if(p->mirror)say(26,124,"MIRROR / SESSION RECORD ONLY",MINT,1);
 }
}
/* Narrow lettering leaves the bay map and skyline visible at 2x scale. */
static const B borver_lower[26][5]={
 ['e'-'a']={56,84,84,24,0}, ['i'-'a']={125,0,0,0,0},
 ['m'-'a']={124,4,120,4,120}, ['n'-'a']={124,8,4,120,0},
 ['o'-'a']={56,68,68,56,0}, ['r'-'a']={124,8,4,0,0},
 ['v'-'a']={28,32,64,32,28}
};
static const B apostrophe[5]={4,3,0,0,0};
static void game_title(int x,int y,U ink){
 for(const char *s="Doin' BorverTime";*s;s++){
  int c=*s;
  if(c==' '){x+=5;continue;}
  const B *columns=c=='\''?apostrophe:c>='a'?borver_lower[c-'a']:glyph[c-'A'];
  for(int i=0;i<5 && columns[i];i++,x+=2)
   for(int row=0;row<7;row++)if(columns[i]&(1<<row))box(x,y+row*2,2,2,ink);
  x+=2;
 }
}
static void title_variant(int id,const Shift *shift,Suit suit,int mirror){
 int z=id/6,first=deck_start(id),size=deck_size(id);
 U light=accent[z];
 for(int i=0;i<16;i++)box(0,10*i,240,10,C(2+i/2+z*2,3+i/3,10+i));
 for(int i=0;i<53;i++)box((47*i+12)%237,(i*i*21+4)%74,1,1,C(21,19,26));
 for(int j=-10;j<=10;j++){int w=0;while((w+1)*(w+1)+j*j<=100)w++;box(152-w,49+j,2*w+1,1,C(31,27,15));}
 for(int i=0;i<16;i++){
  int y=43+(i*37+i*i+z*7)%28;box(15*i,y,14,84-y,C(5,7,14));
  for(int a=y+4;a<80;a+=7)for(int j=0;j<2;j++)box(15*i+3+j*6,a,3,3,(a+i+j)%3?LINE:SUN);
 }
 box(0,83,240,77,MATTE);box(0,81,240,2,light);
 say(10,8,first?(mirror?"MIR STOCK":"STOCKROOM"):(mirror?"MIR / EP5":"BORE / EP5"),SUN,1);
 game_title(11,25,MATTE);game_title(10,23,PAPER);
 crate(15,65,0);crate(31,65,0);crate(23,51,0);worker(47,48,1,2,suit);
 box(168,25,64,46,light);box(169,26,62,44,MATTE);
 for(int i=0;i<70;i++){
  int x=170+i%10*6,y=27+i/10*6;
  char a=room_cell(id,i,mirror);
  if(a=='#')box(x,y,5,5,C(9,13,19));
  if(a=='B'){box(x,y,5,5,SUN);box(x+1,y+1,3,3,C(25,12,3));}
  if(a=='@')box(x+1,y+1,4,4,PAPER);
  if(a=='.'){box(x+2,y,1,5,MINT);box(x,y+2,5,1,MINT);}
 }
 box(168,71,64,10,MATTE);say(170,73,"BEST",MINT,1);best_number(200,73,shift->best[id],PAPER);
 box(89,58,69,18,MATTE);say(95,63,zones[z],light,1);num(140,63,z+1,PAPER);
 say(10,90,"< BAY",light,1);num(48,90,id-first+1,PAPER);say(65,90,">",light,1);
 say(79,90,titles[id],PAPER,1);
 say(188,90,"PAR",SUN,1);num(214,90,pars[id],SUN);
 int gs=0,ws=0,cs=0;
 for(int i=first;i<first+size;i++){
  int x=first?10+(i-first)*37:10+i*7+2*(i/6);
  int g=shift->gold>>i&1,w=shift->best[i]!=0;
  int c=shift->clean>>i&1;
  gs+=g;ws+=w;cs+=c;
  int width=first?33:6;
  box(x,103,width,6,g?SUN:w?MINT:LINE);
  if(c)box(x+width/2-1,104,2,4,PAPER);
  if(i==id)box(x,111,width,2,PAPER);
 }
 if(cs==size)say(78,8,"ALL CLEAN!",SUN,1);
 else if(gs==size)say(78,8,"PERFECT SHIFT!",SUN,1);
 else if(ws==size)say(78,8,"ALL BAYS CLEAR",SUN,1);
 else if(first)say(78,8,"SESSION ONLY",light,1);
 say(10,119,"CLEAR",MINT,1);num(45,119,ws,PAPER);
 say(71,119,"GOLD",SUN,1);num(101,119,gs,PAPER);
 say(129,119,"CLEAN",PAPER,1);num(167,119,cs,PAPER);
 say(10,132,first?"D-PAD BAY":"D-PAD BAY/ZONE",light,1);say(178,132,"L MIRROR",mirror?SUN:light,1);
 say(99,132,first?"B MAIN":"START>L HARD",SUN,1);
 say(10,147,"A  CLOCK IN",SUN,1);
#ifdef SOLO
 say(99,147,"SELECT LOOK",MINT,1);
#else
 say(99,147,"SEL NEXT",MINT,1);
#endif
 say(170,147,"START MENU",PAPER,1);
 if(first)say(180,8,"5 CRATES",PAPER,1);
#ifndef SOLO
 else say(180,8,"B  BACK",PAPER,1);
#endif
}
#ifdef HOST
static void title(int id,const Shift*shift,Suit suit){title_variant(id,shift,suit,0);}
#endif
static void cue(Run *p,int hints){
 box(8,145,224,12,MATTE);
 int jam=blocked(p);
 if(jam){
  p->marks[jam]=1;
  int x=9+(jam%10)*16,y=23+(jam/10)*16;
  box(x+3,y+3,10,10,MATTE);say(x+5,y+4,"!",PINK,1);
  say(10,147,"CRATE STUCK",PINK,1);
  if(last_push(p)>=0)say(86,147,"SELECT UNDO PUSH",MINT,1);
  say(187,147,"R RETRY",PAPER,1);return;
 }
 if(p->notice){
  static const char *const message[]={"","NO MOVES TO UNDO","NO PUSH TO UNDO","SHELF AHEAD","NO ROOM TO PUSH"};
  say(9,147,message[p->notice],PINK,1);say(154,147,"START HELP",PAPER,1);return;
 }
 if(!hints){
  say(9,147,"A UNDO",MINT,1);say(69,147,"L GUIDE",SUN,1);say(153,147,"START HELP",PAPER,1);return;
 }
 Guide g;
 if(!guide(p,&g)){
  say(9,147,"OFF ROUTE",SUN,1);say(82,147,last_push(p)>=0?"SELECT UNDO PUSH":"R RETRY",MINT,1);
  say(191,147,"L HIDE",PAPER,1);return;
 }
 int next=g.stand;
 for(int i=g.stand;i!=p->pos;i=g.from[i]){
  next=i;p->marks[i]=1;
  int x=9+i%10*16,y=23+i/10*16;
  int a=i==g.stand?4:2;
  box(x+7-a,y+7-a,2*a+2,2*a+2,MATTE);
  box(x+8-a,y+8-a,a*2,a*2,i==g.stand?SUN:PAPER);
 }
 p->marks[g.crate]=1;
 int x=9+g.crate%10*16,y=23+g.crate/10*16;
 box(x+2,y+2,12,12,MATTE);
 int d=g.d,dx=d==1?1:d==-1?-1:0,dy=d==10?1:d==-10?-1:0;
 for(int j=-4;j<=4;j++){
  int a=j>0?4-j:0;
  box(x+7+j*dx-a*(dy!=0),y+7+j*dy-a*(dx!=0),2+2*a*(dy!=0),2+2*a*(dx!=0),SUN);
 }
 int walk=p->pos!=g.stand;
 if(walk)d=next-p->pos;
 say(9,147,walk?"WALK":"PUSH",SUN,1);say(39,147,d==1?"RIGHT":d==-1?"LEFT":d==10?"DOWN":"UP",SUN,1);
 say(91,147,p->hint==REJOIN_TWO?"2 PUSH FIX":p->hint==REJOIN?"REJOIN":"A UNDO",MINT,1);say(163,147,"L HIDE",PAPER,1);
}
#ifndef HOST
#ifdef BORE_LINKED_NIGHT
void nightNativeVisit(NightProgress *progress){
#elif !defined(SOLO)
__attribute__((section(".entry"),used)) void night(int fromLife){
#else
__attribute__((section(".entry"),used)) void night(void){
#endif
#ifdef SOLO
 RAM(0x4000000)=0x403;RAM(0x4000084)=128;RAM(0x4000080)=0x2277;RAM(0x4000082)=2;
#endif
 Run p;int hints=0,id=0,mode=0,old=keys(),again=0,dirty=1,full=1;int help_return=0,previous=0,mirror=0;
 int return_id=0,return_mirror=0;
 B precision_best[CARDS];
 for(int i=0;i<CARDS;i++)precision_best[i]=0;
 Shift records[2];Shift *shift=&records[0];
 for(int variant=0;variant<2;variant++){
  records[variant].gold=records[variant].clean=0;
  for(int i=0;i<LAYOUTS;i++)records[variant].best[i]=0;
 }
#ifdef BORE_LINKED_NIGHT
 if(progress&&nightProgressValid(progress)){
  records[0].gold=progress->gold;records[0].clean=progress->clean;
  for(int i=0;i<COUNT;i++)records[0].best[i]=progress->best[i];
 }
#endif
#if defined(SOLO)||defined(BORE_LINKED_NIGHT)
 p.worn=initial();
#else
 p.worn=initial(fromLife);
#endif
#ifdef SOLO
 Suit edit=p.worn;int row=0;
#endif
 load_variant(&p,id,mirror);
 for(;;){
  if(dirty){
   if(!mode)title_variant(id,shift,p.worn,mirror);
#ifdef SOLO
   else if(mode==4)locker(&edit,row);
#endif
   else if(mode==1){board(&p,id,full,shift->best[id]);cue(&p,hints);}
   else modal(&p,id,mode==2?(help_return?1:2):0,previous);
   dirty=full=0;show();
  }else wait();
  int k=keys(),press=k&~old;old=k;
  if(!(k&DIR))again=0;
#ifdef SOLO
  if(mode==4){
   if(press&(BACK|A)){if(press&A)p.worn=edit;mode=0;}
   else if(press&SEL)edit=initial();
   else if(press&(UP|DOWN))row=(row+(press&UP?5:1))%6;
   else if(press&(LEFT|RIGHT)){
    int n=limits[row];
    edit.v[row]=(edit.v[row]+(press&LEFT?n-1:1))%n;
   }else continue;
   dirty=1;fx(9);continue;
  }
  #endif
  if(!mode){
   if(id>=COUNT && (press&BACK)){
    id=return_id;mirror=return_mirror;shift=&records[mirror];
    load_variant(&p,id,mirror);dirty=1;fx(9);continue;
   }
#ifdef SOLO
   if(press&SEL){edit=p.worn;row=0;mode=4;dirty=1;fx(9);continue;}
#else
   if(press&SEL){id=next_goal(shift,id);dirty=1;fx(9);continue;}
#endif
#ifndef SOLO
   if(press&BACK){
#ifdef BORE_LINKED_NIGHT
    if(progress){
     for(int i=0;i<COUNT;i++)progress->best[i]=(U)(records[0].best[i]>NIGHT_BEST_MAX?NIGHT_BEST_MAX:records[0].best[i]);
     const unsigned mask=(1u<<COUNT)-1;
     progress->gold=records[0].gold&mask;progress->clean=records[0].clean&mask;
    }
#endif
    return;
   }
#endif
   if(press&L){
    mirror^=1;shift=&records[mirror];load_variant(&p,id,mirror);
    hints=0;dirty=1;fx(9);continue;
   }
   if(press&(RIGHT|LEFT|UP|DOWN|R)){
    int jump=id>=COUNT?1:6;
    id=cycle_bay(id,press&DOWN?jump:press&UP?-jump:press&(RIGHT|R)?1:-1);
    dirty=1;fx(9);
   }else if(press&(A|START)){
    if(press&START){help_return=0;mode=2;}else {mode=1;load_variant(&p,id,mirror);}
    full=dirty=1;fx(10);
   }
   continue;
  }
  if(mode==2){
   if(!help_return && id<COUNT && (press&L)){
    return_id=id;return_mirror=mirror;
    id=COUNT;mirror=0;shift=&records[0];load_variant(&p,id,mirror);
    mode=0;dirty=1;fx(10);
   }else if(!help_return && id<COUNT && (press&R)){
    precision_visit(&p,precision_best);load_variant(&p,id,mirror);
    old=keys();again=0;mode=0;full=dirty=1;
   }else if(press&(A|START|BACK)){mode=help_return;full=dirty=1;}
   continue;
  }
  if(press&BACK){hints=0;mode=0;dirty=1;continue;}
  if(press&R){mode=1;hints=0;load_variant(&p,id,mirror);full=dirty=1;fx(10);continue;}
  if(mode==3){
   if(press&(A|START)){
    hints=0;
    id=cycle_bay(id,1);mode=id!=deck_start(id);
    full=dirty=1;load_variant(&p,id,mirror);
   }
   continue;
  }
  if(press&START){help_return=1;mode=2;full=dirty=1;continue;}
  if(press&L){hints=!hints;if(hints)p.assisted=1;p.notice=QUIET;dirty=1;continue;}
  if(again>0)again--;
  if((press&(A|SEL))||((k&DIR)&&((press&DIR)||!again))){
   int before=p.pos,action=press&A?A:press&SEL?SEL:k&DIR;
   again=press&DIR?13:6;
   int s=play(&p,action);
   if(!s){if(press&(A|SEL|DIR)){fx(0);dirty=1;}continue;}
   int d=p.pos-before;
   if(action==SEL)full=1;
   else {
    tile(&p,before);tile(&p,p.pos);
    if(action==A)tile(&p,before-d);else if(s!=9)tile(&p,p.pos+d);
   }
   if(!p.left){
    previous=finish_bay(shift,&p);mode=3;full=1;
   }
   fx(s);dirty=1;
  }
 }
}
#endif
