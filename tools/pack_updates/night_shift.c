/* A self-contained expansion that runs in EP4's unused tail or as a small
 * independent cartridge. No mutable globals. Only the standalone version
 * initializes video/sound. The pack version borrows BORE's framebuffer. */
typedef unsigned short U;
typedef unsigned char B;
#include "rooms.h"
#include "active_bore.h"
#include "night_projection.h"
#define C(r,g,b) ((r)|((g)<<5)|((b)<<10))
#define MATTE C(2,3,7)
#define LINE C(7,10,15)
#define PAPER C(30,30,26)
#define MINT C(8,30,24)
#define SUN C(31,23,5)
#define PINK C(31,11,14)
#define RAM(x) (*(volatile U*)(x))
#ifdef HOST
static U buffer[240*160];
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
#ifdef HOST
static unsigned long ns_pixels;
#endif
static void box(int x,int y,int w,int h,U c){
 if(x<0){w+=x;x=0;}if(y<0){h+=y;y=0;}
 if(x+w>240)w=240-x;
 if(y+h>160)h=160-y;
 if(w<=0||h<=0)return;
#ifdef HOST
 ns_pixels+=(unsigned long)w*h;
#endif
 U *p=FB+240*y+x;
 /* Align once per row, then fill two pixels at a time. The alias
    type lets the host sanitizer test the same path as ARM. */
 typedef unsigned int Fill32 __attribute__((may_alias));
 unsigned int both=c|((unsigned int)c<<16);
 for(int row=0;row<h;row++){
  U*q=p+row*240;int n=w;
  if(n>0&&((unsigned long)q&2)){*q++=c;n--;}
  Fill32*d=(Fill32*)q;
  for(;n>=2;n-=2)*d++=both;
  if(n)*(U*)d=c;
 }
}
static void ns_fill(NsRect clip,int x,int y,int w,int h,U c){
 NsRect a=ns_intersect(clip,(NsRect){x,y,x+w,y+h});
 if(ns_valid(a))box(a.x0,a.y0,a.x1-a.x0,a.y1-a.y0,c);
}
static void say(int x,int y,const char *s,U c,int scale){
 for(;*s;s++,x+=6*scale){
  int a=*s;if(a==' ')continue;
  int k=a>='A'?a-'A':a>='0'&&a<='9'?a-'0'+26:a=='/'?36:a=='-'?37:a=='<'?38:a=='>'?39:a=='!'?40:41;
  for(int i=0;i<5;i++)for(int j=0;j<7;j++)if(glyph[k][i]&(1<<j))box(x+i*scale,y+j*scale,scale,scale,c);
 }
}
static void num(int x,int y,int n,U col){
 if(n>99)n=99;
 char t[3]={'0'+n/10,'0'+n%10,0};say(x,y,t,col,1);
}
static void crate(int x,int y,int ok){
 U hi=ok?C(22,31,23):C(31,27,12),mid=ok?MINT:C(30,16,4),lo=ok?C(2,12,11):C(14,6,3);
 box(x,y+2,16,14,MATTE);box(x+1,y,14,14,lo);box(x+2,y,12,11,mid);
 box(x+1,y,14,2,hi);box(x+1,y+11,14,1,hi);
 for(int i=2;i<11;i++){box(x+1+i,y+i,2,1,lo);box(x+13-i,y+i,2,1,lo);}
 box(x+2,y+2,1,9,hi);box(x+13,y+2,1,9,hi);
 if(ok){box(x+4,y+3,8,6,MATTE);for(int k=0;k<3;k++)box(x+5+k,y+5+k,1,1,PAPER);for(int k=0;k<4;k++)box(x+7+k,y+7-k,1,1,PAPER);}
}
/* The worker inherits the active resident; no independent editor. */
typedef struct {B v[6];U colors[4];B glass,beard,brow,mouth;} Suit;
static const B limits[]={6,8,6,6,4,5};
static Suit initial(void){
 const B *l=ab_look();
 static const B hair[15]={0,1,2,3,4,5,1,6,7,2,6,6,4,0,5};
 static const B build[30]={1,2,3,3,0,2,0,2,1,0,2,3,2,2,0,2,1,2,1,0,2,2,0,2,3,0,1,3,2,1};
 Suit a={{0,hair[l[5]%15],l[15]%6,l[24]?2:l[17]?3:l[2]%2,build[l[0]%30],l[18]%5},{0},l[24],l[17],l[21],l[3]};
 ab_colors(l,a.colors);
 return a;
}
static void worker_clip(int x,int y,int dir,int scale,Suit w,NsRect clip,int stride){
 int f=dir==1?-1:dir==0?1:0,h=w.v[1],hat=w.v[2],face=w.v[3],build=w.v[4],top=w.v[5],s=build==0?4:build==2?2:3;
 U body=w.colors[0],cap=w.colors[2],hair=w.colors[1],light=ab_tone(hair,2);
 #define P(a,b,c,d,e) ns_fill(clip,x+(a)*scale,y+(b)*scale,(c)*scale,(d)*scale,e)
 P(1,14,14,2,MATTE);
 P(s+1,12,3,3-stride,w.colors[3]);P(12-s,12,3,2+stride,w.colors[3]);
 P(s,14-stride,4,1,PAPER);P(12-s,13+stride,4,1,PAPER);
 P(s,9,16-2*s,build==3?5:4,cap);P(15-s,9,1,4,ab_tone(cap,8));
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
 if(dir==3){P(3,3,10,6,h==3?body:hair);if(top==3)P(4,8,8,3,cap);}
 else {
 for(int e=5;e<11;e+=4){
  int k=e+f;
  P(k,5,2,2,face==1?MATTE:PAPER);
  P(k+(f>0),5,1,2,MATTE);
  if(w.glass){P(k-1,4,4,3,MATTE);P(k,5,2,1,w.glass==6?MINT:PAPER);}
  if(face==5){P(k,4,2,1,MATTE);P(k+(e==5),5,1,1,MATTE);}
 }
 if(w.glass)P(7+f,5,2,1,MATTE);
 if(w.beard){P(4,7,8,2,hair);if(w.beard==2)P(6,9,4,1,hair);}
 if(w.brow){P(5+f,4,2,1,hair);P(9+f,4,2,1,hair);}
 P(7+f,7,2,1,w.beard||w.mouth==1||w.mouth==3?PAPER:MATTE);
 }
 if(hat==1||hat==5){
  P(3,1,10,3,hat==5?SUN:cap);P(5,0,6,1,hat==5?SUN:cap);P(2+f,3,12,1,hat==5?C(31,15,3):PAPER);
  P(7,1,2,2,PAPER);
 }else if(hat==2){P(4,1,8,3,PINK);P(3,3,10,1,PAPER);P(7,0,2,1,PAPER);}
 else if(hat==3){P(2,3,12,1,SUN);P(1,4,2,2,PINK);}
 else if(hat==4){P(4,0,8,4,C(10,15,28));P(4,3,8,1,SUN);P(11,1,2,2,PAPER);}
 #undef P
}
static void worker(int x,int y,int dir,int scale,Suit w){
 worker_clip(x,y,dir<0?1:0,scale,w,(NsRect){0,0,240,160},0);
}
/* During load, pull each pad backwards through wall-free cells, ignoring
 * other boxes. Any square this cannot reach is unsafe even in an empty bay. */
static const int delta[4]={1,-1,10,-10};
typedef struct{B pos,wall[70],goal[70],has[70],safe[70],marks[70],hist[128];int first,n,shoved,face,left,id,depth;Suit worn;NsRect damage;} Run;
static void invalidate(Run*p,int cell){
 if((unsigned)cell<70)p->damage=ns_join(p->damage,ns_cell_bounds(cell,p->depth));
}
static void load(Run *p,int id){
 B q[70];int end=0;
 p->n=p->first=p->shoved=p->left=0;p->face=2;p->id=id;p->depth=1;p->damage=ns_empty();
 for(int i=0;i<70;i++){
  p->marks[i]=0;
  char a=rooms[id][i];p->wall[i]=a=='#';p->safe[i]=p->goal[i]=a=='.';p->has[i]=a=='B';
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
/* Match the current arrangement to any reachable step on the par route.
 * The worker can walk freely between pushes and rejoin from another route.
 * Trace the shortest path from the worker to the next pushing square. */
static int guide(const Run *p,Guide *g){
 B queue[70],boxes[70];int end=1,pos=0;
 for(int i=0;i<70;i++){
  char c=rooms[p->id][i];boxes[i]=c=='B';if(c=='@')pos=i;
  g->from[i]=0;
 }
 queue[0]=p->pos;g->from[p->pos]=p->pos;
 for(int i=0;i<end;i++)for(int j=0;j<4;j++){
  int a=queue[i]+delta[j];
  if(!g->from[a]&&!p->wall[a]&&!p->has[a]){
   queue[end++]=a;g->from[a]=queue[i];
  }
 }
 for(const char *s=paths[p->id];*s;s++){
  int d=direction(*s),a=pos+d;
  if(boxes[a]){
   if(g->from[pos]){
    int i=0;while(i<70&&boxes[i]==p->has[i])i++;
    if(i==70){g->crate=a;g->d=d;g->stand=pos;return 1;}
   }
   boxes[a]=0;boxes[a+d]=1;
  }
  pos=a;
 }
 return 0;
}
static int play(Run *p,int k){
 if(k==A){
  if(!p->n)return 0;
  int e=p->hist[(p->first+ --p->n)&127],d=delta[e&3],a=p->pos;
  invalidate(p,a);invalidate(p,a-d);
  if(e&4){invalidate(p,a+d);p->has[a+d]=0;p->has[a]=1;p->shoved--;p->left+=p->goal[a+d]-p->goal[a];}
  p->pos-=d;p->face=(e>>3)&3;return 9;
 }
 int j=k&RIGHT?0:k&LEFT?1:k&DOWN?2:3,d=delta[j],a=p->pos+d,ret=9;
 if(p->wall[a])return 0;
 if(p->has[a]){
  if(p->wall[a+d]||p->has[a+d])return 0;
  invalidate(p,a+d);p->has[a]=0;p->has[a+d]=1;p->shoved++;p->left+=p->goal[a]-p->goal[a+d];
  j|=4;ret=p->goal[a+d]?12:10;
 }
 invalidate(p,p->pos);invalidate(p,a);
 int nextFace=j&3;j|=p->face<<3;p->face=nextFace;
 if(p->n==128){p->first=(p->first+1)&127;p->n--;}
 p->hist[(p->first+p->n++)&127]=j;p->pos=a;return ret;
}
static int screen_action(const Run*p,int k){
 if(k&A)return A;
 static const int pads[]={RIGHT,LEFT,DOWN,UP};
 int dir=k&RIGHT?0:k&LEFT?1:k&DOWN?2:3;
 return pads[ns_world_dir(p->depth,dir)];
}
static const char *const zones[4]={"DOCKS","DEPOT","VAULT","TOWER"};
static const U accent[4]={MINT,C(11,24,31),C(31,16,21),C(30,23,7)};
static void shelf(int i,int z){
 int x=9+(i%10)*16,y=23+(i/10)*16;
 box(x,y,16,16,MATTE);box(x+1,y+1,15,12,C(8,12,17));box(x+1,y+1,15,2,C(14,18,22));
 box(x+2,y+4,13,6,C(5,7,12));box(x+3,y+5,11,1,LINE);box(x+3,y+8,11,1,LINE);
 box(x+2,y+13,13,2,C(4,6,10));if(i<10||i>=60){
  box(x+3,y+5,10,1,accent[z]);box(x+3+(i%4)*2,y+8,3,2,C(22,24,26));
 }else if(i%4==0)box(x+10,y+10,4,2,accent[z]);
}
static void tile(Run *p,int i){
 if(p->wall[i]){shelf(i,p->id/6);return;}
 int x=9+(i%10)*16,y=23+(i/10)*16;
 box(x,y,16,16,C(4,6,11));box(x+1,y+1,15,15,C(5,8,13));
 box(x+2,y+2,1,1,LINE);box(x+14,y+14,1,1,LINE);
 if(p->goal[i]){
  box(x+2,y+2,12,12,MINT);box(x+3,y+3,10,10,C(2,12,12));
  box(x+5,y+7,6,2,MINT);box(x+7,y+5,2,6,MINT);
 }
 if(p->has[i])crate(x,y,p->goal[i]);else if(i==p->pos)worker_clip(x,y,p->face,1,p->worn,ns_stage(),p->n&1);
}
static int move(Run*p,int action){
 int before=p->pos;
 int pushes=p->shoved;
 int ret=play(p,action);
 if(ret&&!p->depth){
  int d=p->pos-before;
  tile(p,before);tile(p,p->pos);
  if(action==A){if(pushes!=p->shoved)tile(p,before-d);}
  else if(ret!=9)tile(p,p->pos+d);
 }
 return ret;
}
#include "night_depth.h"
static void board(Run *p,int id,int full){
 /* Restore old cues and the damaged geometry before drawing new cues. */
 for(int i=0;i<70;i++)if(p->marks[i]){
  if(!full){if(p->depth)invalidate(p,i);else tile(p,i);}
  p->marks[i]=0;
 }
 if(full){
  box(0,0,240,160,MATTE);box(0,0,240,18,C(4,7,12));say(9,5,"BAY",accent[id/6],1);num(31,5,id+1,PAPER);
  say(44,5,"/",PAPER,1);num(51,5,COUNT,PAPER);
  say(78,5,titles[id],PAPER,1);say(199,5,zones[id/6],accent[id/6],1);
  box(8,22,162,114,LINE);
  if(p->depth)depth_scene(p,ns_stage());else for(int i=0;i<70;i++)tile(p,i);
  say(178,27,"CRATES",MINT,1);say(178,57,"PUSHES",PAPER,1);say(178,87,"PAR",SUN,1);
  num(178,99,pars[id],SUN);
  static const char*const views[]={"PLAN","NORTH","EAST","SOUTH","WEST"};
  say(178,112,"VIEW",PAPER,1);say(178,124,views[p->depth],MINT,1);
  box(8,141,224,1,LINE);
 }else if(p->depth)depth_scene(p,p->damage);
 p->damage=ns_empty();
 box(178,38,55,10,MATTE);num(178,39,p->left,MINT);say(193,39,"LEFT",PAPER,1);
 box(178,68,54,10,MATTE);num(178,69,p->shoved,p->shoved>pars[id]?PINK:PAPER);
}
static void modal(Run *p,int id,int help){
 box(14,40,150,80,MATTE);box(16,42,146,76,help?MINT:SUN);box(17,43,144,74,MATTE);
 if(help){
  say(23,47,"D-PAD MOVES THE WORKER",PAPER,1);say(23,58,"PUSH CRATES ONTO PADS",MINT,1);
  say(23,69,"MATCH PAR FOR GOLD",SUN,1);say(23,80,"SELECT ROTATES / PLAN",PAPER,1);say(23,91,"A  UNDO     R  RETRY",PAPER,1);
  say(23,104,"A / START  BACK",PAPER,1);
 }else{
  say(25,50,p->shoved<=pars[id]?"GOLD SHIFT!":"BAY CLEAR!",SUN,2);
  say(26,74,"PUSHES",PAPER,1);num(68,74,p->shoved,MINT);say(103,74,"PAR",PAPER,1);num(129,74,pars[id],SUN);
  say(26,91,id+1==COUNT?"A  FINISH SHIFT":"A  NEXT BAY",MINT,1);say(26,104,"R  TRY FOR GOLD",PAPER,1);
 }
}
static void title(int id,unsigned won,unsigned gold,Suit suit){
 int z=id/6;
 U light=accent[z];
 for(int i=0;i<16;i++)box(0,10*i,240,10,C(2+i/2+z*2,3+i/3,10+i));
 for(int i=0;i<53;i++)box((47*i+12)%237,(i*i*21+4)%74,1,1,C(21,19,26));
 for(int j=-10;j<=10;j++){int w=0;while((w+1)*(w+1)+j*j<=100)w++;box(153-w,26+j,2*w+1,1,C(31,27,15));}
 for(int i=0;i<16;i++){
  int y=43+(i*37+i*i+z*7)%28;box(15*i,y,14,84-y,C(5,7,14));
  for(int a=y+4;a<80;a+=7)for(int j=0;j<2;j++)box(15*i+3+j*6,a,3,3,(a+i+j)%3?LINE:SUN);
 }
 box(0,83,240,77,MATTE);box(0,81,240,2,light);
 say(10,8,"BORE / EP5",SUN,1);say(11,25,"NIGHT SHIFT",MATTE,2);say(10,23,"NIGHT SHIFT",PAPER,2);
 crate(15,65,0);crate(31,65,0);crate(23,51,0);worker(47,48,1,2,suit);
 box(168,25,64,46,light);box(169,26,62,44,MATTE);
 for(int i=0;i<70;i++){
  int x=170+i%10*6,y=27+i/10*6;
  char a=rooms[id][i];
  if(a=='#')box(x,y,5,5,C(9,13,19));
  if(a=='B'){box(x,y,5,5,SUN);box(x+1,y+1,3,3,C(25,12,3));}
  if(a=='@')box(x+1,y+1,4,4,PAPER);
  if(a=='.'){box(x+2,y,1,5,MINT);box(x,y+2,5,1,MINT);}
 }
 box(89,58,69,18,MATTE);say(95,63,zones[z],light,1);num(140,63,z+1,PAPER);
 say(10,90,"< BAY",light,1);num(48,90,id+1,PAPER);say(65,90,">",light,1);
 say(79,90,titles[id],PAPER,1);
 say(188,90,"PAR",SUN,1);num(214,90,pars[id],SUN);
 int gs=0,ws=0;
 for(int i=0;i<COUNT;i++){
  int x=10+i*9+2*(i/6);
  int g=gold>>i&1,w=won>>i&1;
  gs+=g;ws+=w;
  box(x,103,7,6,g?SUN:w?MINT:LINE);
  if(i==id)box(x,111,7,2,PAPER);
 }
 say(10,119,"CLEAR",MINT,1);num(45,119,ws,PAPER);
 say(71,119,"GOLD",SUN,1);num(101,119,gs,PAPER);
 say(139,119,"UP/DOWN ZONE",light,1);
 box(10,133,220,1,LINE);
 say(10,142,gs==COUNT?"PERFECT SHIFT!":ws==COUNT?"ALL BAYS CLEAR":"A  CLOCK IN",SUN,1);
 say(99,142,"5 VIEWS",MINT,1);say(170,142,"START HELP",PAPER,1);
#ifndef SOLO
 say(180,8,"B  BACK",PAPER,1);
#endif
}
static void cue(Run *p,int hints){
 box(8,145,224,12,MATTE);
 int jam=blocked(p);
 if(jam){
  p->marks[jam]=1;
  NsCell c=ns_cell(jam,p->depth);int x=c.x+c.w/2-7,y=c.y+c.h/2-7;
  box(x+3,y+3,10,10,MATTE);say(x+5,y+4,"!",PINK,1);
  say(10,147,"CRATE STUCK",PINK,1);say(99,147,"A UNDO",MINT,1);say(160,147,"R RETRY",PAPER,1);return;
 }
 if(!hints){
  say(9,147,"A UNDO",MINT,1);say(69,147,"L GUIDE",SUN,1);say(153,147,"SEL VIEW",PAPER,1);return;
 }
 Guide g;
 if(!guide(p,&g)){
  say(9,147,"OFF ROUTE",SUN,1);say(82,147,"A UNDO",MINT,1);say(155,147,"L HIDE",PAPER,1);return;
 }
 for(int i=g.stand;i!=p->pos;i=g.from[i]){
  p->marks[i]=1;
  NsCell c=ns_cell(i,p->depth);int x=c.x+c.w/2-7,y=c.y+c.h/2-7;
  int a=i==g.stand?4:2;
  box(x+7-a,y+7-a,2*a+2,2*a+2,MATTE);
  box(x+8-a,y+8-a,a*2,a*2,i==g.stand?SUN:PAPER);
 }
 p->marks[g.crate]=1;
 NsCell c=ns_cell(g.crate,p->depth);int x=c.x+c.w/2-7,y=c.y+c.h/2-7;
 box(x+2,y+2,12,12,MATTE);
 int world=g.d==1?0:g.d==-1?1:g.d==10?2:3;
 int dir=ns_screen_dir(p->depth,world),dx=dir==0?1:dir==1?-1:0,dy=dir==2?1:dir==3?-1:0;
 for(int j=-4;j<=4;j++){
  int a=j>0?4-j:0;
  box(x+7+j*dx-a*(dy!=0),y+7+j*dy-a*(dx!=0),2+2*a*(dy!=0),2+2*a*(dx!=0),SUN);
 }
 say(9,147,"PUSH",PAPER,1);say(42,147,dir==0?"RIGHT":dir==1?"LEFT":dir==2?"DOWN":"UP",SUN,1);
 say(91,147,"A UNDO",MINT,1);say(163,147,"L HIDE",PAPER,1);
}
#ifndef HOST
__attribute__((section(".entry"),used)) void night(void){
#ifdef SOLO
 RAM(0x4000000)=0x403;RAM(0x4000084)=128;RAM(0x4000080)=0x2277;RAM(0x4000082)=2;
#endif
 Run p;int hints=0,id=0,mode=0,old=keys(),again=0,dirty=1,full=1,camera=1;unsigned won=0,gold=0;
 p.worn=initial();
 load(&p,id);
 for(;;){
  if(dirty){
   if(!mode)title(id,won,gold,p.worn);
   else {board(&p,id,full);cue(&p,hints&&mode==1);if(mode>1)modal(&p,id,mode==2);}
   dirty=full=0;show();
  }else wait();
  int k=keys(),press=k&~old;old=k;
  if(!(k&DIR))again=0;
  if(!mode){
#ifndef SOLO
   if(press&BACK)return;
#endif
   if(press&(RIGHT|LEFT|UP|DOWN|L|R)){
    id+=press&DOWN?6:press&UP?-6:press&(RIGHT|R)?1:-1;
    if(id>=COUNT)id-=COUNT;
    if(id<0)id+=COUNT;
    dirty=1;fx(9);
   }else if(press&(A|START)){mode=(press&START)?2:1;load(&p,id);p.depth=camera;full=dirty=1;fx(10);}
   continue;
  }
  if(mode==2){if(press&(A|START|BACK)){mode=1;full=dirty=1;}continue;}
  if(press&BACK){hints=0;mode=0;dirty=1;continue;}
  if(press&R){mode=1;load(&p,id);p.depth=camera;full=dirty=1;fx(10);continue;}
  if(mode==3){
   if(press&(A|START)){
    hints=0;
    if(++id==COUNT)id=mode=0;else mode=1;
    full=dirty=1;load(&p,id);p.depth=camera;
   }
   continue;
  }
  if(press&SEL){camera=(camera+1)%5;p.depth=camera;full=dirty=1;fx(9);continue;}
  if(press&START){mode=2;full=dirty=1;continue;}
  if(press&L){hints=!hints;full=dirty=1;continue;}
  if(again>0)again--;
  if(press&A||((k&DIR)&&((press&DIR)||!again))){
   int action=screen_action(&p,press&A?A:k&DIR);
   again=press&DIR?13:6;
   int s=move(&p,action);
   if(!s){if(press&(A|DIR))fx(0);continue;}
   if(!p.left){mode=3;full=1;won|=1u<<id;if(p.shoved<=pars[id])gold|=1u<<id;}
   fx(s);dirty=1;
  }
 }
}
#endif
