/* A self-contained expansion that runs in EP4's unused tail or as a small
 * independent cartridge. No mutable globals. Only the standalone version
 * initializes video/sound. The pack version borrows BORE's framebuffer. */
typedef unsigned short U;
typedef unsigned char B;
#include "rooms.h"
#define C(r,g,b) ((r)|((g)<<5)|((b)<<10))
#define MATTE C(2,3,7)
#define LINE C(7,10,15)
#define PAPER C(30,30,26)
#define MINT C(8,30,24)
#define SUN C(31,23,5)
#define PINK C(31,11,14)
#define RAM(x) (*(volatile U*)(x))
#ifdef SOLO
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
static void box(int x,int y,int w,int h,U c){
 U *p=FB+240*y+x;
 for(;h;--h,p+=240)for(int i=0;i<w;i++)p[i]=c;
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
static void worker(int x,int y,int dir){
 int f=dir<0?-1:1;
 box(x+1,y+13,14,3,MATTE);
 box(x+4,y+11,3,4,LINE);box(x+9,y+11,3,4,LINE);box(x+3,y+9,10,4,C(4,12,20));
 box(x+3,y+9,10,2,MINT);box(x+2,y+10,2,3,SUN);box(x+12,y+10,2,3,SUN);
 box(x+3,y+3,10,6,C(12,5,3));box(x+4+f,y+4,8,5,C(31,21,14));
 box(x+6+2*f,y+5,1,2,MATTE);box(x+9+2*f,y+5,1,2,MATTE);
 box(x+3,y,10,4,C(31,14,1));box(x+4,y,7,2,SUN);box(x+2+f,y+3,12,1,C(31,27,7));
 box(x+7,y,2,3,PAPER);
}
typedef struct{B pos,wall[70],goal[70],has[70],hist[128];int first,n,shoved,face,left;} Run;
static void load(Run *p,int id){
 p->n=p->first=p->shoved=p->left=0;p->face=1;
 for(int i=0;i<70;i++){
  char a=rooms[id][i];p->wall[i]=a=='#';p->goal[i]=a=='.';p->has[i]=a=='B';
  p->left+=p->has[i];if(a=='@')p->pos=i;
 }
}
static const int delta[4]={1,-1,10,-10};
static int play(Run *p,int k){
 if(k==A){
  if(!p->n)return 0;
  int e=p->hist[(p->first+ --p->n)&127],d=delta[e&3],a=p->pos;
  if(e&4){p->has[a+d]=0;p->has[a]=1;p->shoved--;p->left+=p->goal[a+d]-p->goal[a];}
  p->pos-=d;return 9;
 }
 int j=k&RIGHT?0:k&LEFT?1:k&DOWN?2:3,d=delta[j],a=p->pos+d,ret=9;
 if(p->wall[a])return 0;
 if(p->has[a]){
  if(p->wall[a+d]||p->has[a+d])return 0;
  p->has[a]=0;p->has[a+d]=1;p->shoved++;p->left+=p->goal[a]-p->goal[a+d];
  j|=4;ret=p->goal[a+d]?12:10;
 }
 if(d==1||d==-1)p->face=d;
 if(p->n==128){p->first=(p->first+1)&127;p->n--;}
 p->hist[(p->first+p->n++)&127]=j;p->pos=a;return ret;
}
#ifndef HOST
static void shelf(int i){
 int x=9+(i%10)*16,y=23+(i/10)*16;
 box(x,y,16,16,MATTE);box(x+1,y+1,15,12,C(8,12,17));box(x+1,y+1,15,2,C(14,18,22));
 box(x+2,y+4,13,6,C(5,7,12));box(x+3,y+5,11,1,LINE);box(x+3,y+8,11,1,LINE);
 box(x+2,y+13,13,2,C(4,6,10));if(i%4==0)box(x+10,y+10,4,2,SUN);
}
static void tile(Run *p,int i){
 if(p->wall[i]){shelf(i);return;}
 int x=9+(i%10)*16,y=23+(i/10)*16;
 box(x,y,16,16,C(4,6,11));box(x+1,y+1,15,15,C(5,8,13));
 box(x+2,y+2,1,1,LINE);box(x+14,y+14,1,1,LINE);
 if(p->goal[i]){
  box(x+2,y+2,12,12,MINT);box(x+3,y+3,10,10,C(2,12,12));
  box(x+5,y+7,6,2,MINT);box(x+7,y+5,2,6,MINT);
 }
 if(p->has[i])crate(x,y+1,p->goal[i]);else if(i==p->pos)worker(x,y,p->face);
}
static void board(Run *p,int id,int full){
 if(full){
  box(0,0,240,160,MATTE);box(0,0,240,18,C(4,7,12));say(9,5,"BORE",SUN,1);
  say(42,5,"NIGHT SHIFT",PAPER,1);say(173,5,"BAY",MINT,1);num(197,5,id+1,PAPER);say(210,5,"/",LINE,1);num(217,5,COUNT,PAPER);
  box(8,22,162,114,LINE);
  for(int i=0;i<70;i++)tile(p,i);
  say(178,27,"CRATES",MINT,1);say(178,57,"PUSHES",PAPER,1);say(178,87,"PAR",SUN,1);
  num(178,99,pars[id],SUN);
  say(178,117,"R RETRY",PINK,1);say(178,128,"B EXIT",PAPER,1);
  box(8,141,224,1,LINE);say(9,147,"D-PAD MOVE",PAPER,1);say(99,147,"A UNDO",MINT,1);say(162,147,"START HELP",PAPER,1);
 }
 box(178,38,55,10,MATTE);num(178,39,p->left,MINT);say(193,39,"LEFT",PAPER,1);
 box(178,68,54,10,MATTE);num(178,69,p->shoved,p->shoved>pars[id]?PINK:PAPER);
}
static void modal(Run *p,int id,int help){
 box(14,40,150,80,MATTE);box(16,42,146,76,help?MINT:SUN);box(17,43,144,74,MATTE);
 if(help){
  say(23,50,"PUSH THE ORANGE CRATES",PAPER,1);say(23,62,"ONTO THE GREEN PADS",MINT,1);
  say(23,77,"ONE CRATE AT A TIME",PAPER,1);say(23,89,"MATCH PAR FOR GOLD",SUN,1);
  say(23,104,"A / START  BACK",PAPER,1);
 }else{
  say(25,50,p->shoved<=pars[id]?"GOLD SHIFT!":"BAY CLEAR!",SUN,2);
  say(26,74,"PUSHES",PAPER,1);num(68,74,p->shoved,MINT);say(103,74,"PAR",PAPER,1);num(129,74,pars[id],SUN);
  say(26,91,id+1==COUNT?"A  FINISH SHIFT":"A  NEXT BAY",MINT,1);say(26,104,"R  TRY FOR GOLD",PAPER,1);
 }
}
static void title(int id,unsigned won,unsigned gold){
 for(int i=0;i<16;i++)box(0,10*i,240,10,C(2+i/2,3+i/3,10+i));
 for(int i=0;i<53;i++)box((47*i+12)%237,(i*i*21+4)%74,1,1,C(21,19,26));
 for(int j=-13;j<=13;j++){int w=0;while((w+1)*(w+1)+j*j<=169)w++;box(203-w,27+j,2*w+1,1,C(31,27,15));}
 for(int i=0;i<16;i++){
  int y=46+(i*37+i*i)%28;box(15*i,y,14,92-y,C(5,7,14));
  for(int a=y+4;a<85;a+=7)for(int j=0;j<2;j++)box(15*i+3+j*6,a,3,3,(a+i+j)%3?LINE:SUN);
 }
 box(0,83,240,77,MATTE);box(0,81,240,2,MINT);
 for(int i=0;i<20;i++)box(i*12,85,7,2,LINE);
 say(11,10,"BORE / EP5",SUN,1);say(12,27,"NIGHT SHIFT",MATTE,2);say(11,25,"NIGHT SHIFT",PAPER,2);
 crate(15,65,0);crate(31,65,0);crate(23,51,0);worker(53,64,1);crate(196,65,1);
 say(10,96,"< BAY",MINT,1);num(48,96,id+1,PAPER);say(65,96,">",MINT,1);say(86,96,titles[id],PAPER,1);
 for(int i=0;i<COUNT;i++){
  int x=11+i*(216/COUNT);
  box(x,111,216/COUNT-2,6,(gold>>i&1)?SUN:(won>>i&1)?MINT:LINE);
  if(i==id)box(x,119,216/COUNT-2,2,PAPER);
 }
 say(10,127,"PUSH EVERY CRATE ONTO A GREEN PAD",PAPER,1);
 say(10,143,won==(1u<<COUNT)-1?"ALL BAYS CLEAR":"A  CLOCK IN",SUN,1);
 say(137,143,"START  HELP",MINT,1);
#ifndef SOLO
 say(161,8,"B  BACK",PAPER,1);
#endif
}
__attribute__((section(".entry"),used)) void night(void){
#ifdef SOLO
 RAM(0x4000000)=0x403;RAM(0x4000084)=128;RAM(0x4000080)=0x2277;RAM(0x4000082)=2;
#endif
 Run p;int id=0,mode=0,old=keys(),again=0,dirty=1,full=1;unsigned won=0,gold=0;
 load(&p,id);
 for(;;){
  if(dirty){
   if(!mode)title(id,won,gold);
   else {board(&p,id,full);if(mode>1)modal(&p,id,mode==2);}
   dirty=full=0;show();
  }else wait();
  int k=keys(),press=k&~old;old=k;
  if(!(k&DIR))again=0;
  if(!mode){
#ifndef SOLO
   if(press&BACK)return;
#endif
   if(press&(RIGHT|LEFT|L|R)){
    id+=press&(RIGHT|R)?1:-1;if(id==COUNT)id=0;if(id<0)id=COUNT-1;
    dirty=1;fx(9);
   }else if(press&(A|START)){mode=(press&START)?2:1;load(&p,id);full=dirty=1;fx(10);}
   continue;
  }
  if(mode==2){if(press&(A|START|BACK)){mode=1;full=dirty=1;}continue;}
  if(press&BACK){mode=0;dirty=1;continue;}
  if(press&R){mode=1;load(&p,id);full=dirty=1;fx(10);continue;}
  if(mode==3){
   if(press&(A|START)){
    if(++id==COUNT)id=mode=0;else mode=1;
    full=dirty=1;load(&p,id);
   }
   continue;
  }
  if(press&START){mode=2;dirty=1;continue;}
  if(again>0)again--;
  if(press&A||((k&DIR)&&((press&DIR)||!again))){
   int before=p.pos,action=press&A?A:k&DIR;
   again=press&DIR?13:6;
   int s=play(&p,action);
   if(!s){if(press&(A|DIR))fx(0);continue;}
   int d=p.pos-before;
   tile(&p,before);tile(&p,p.pos);
   if(action==A)tile(&p,before-d);else if(s!=9)tile(&p,p.pos+d);
   if(!p.left){mode=3;won|=1u<<id;if(p.shoved<=pars[id])gold|=1u<<id;}
   fx(s);dirty=1;
  }
 }
}
#endif
