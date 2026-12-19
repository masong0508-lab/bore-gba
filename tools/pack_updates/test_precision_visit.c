/* Script real linked-game inputs against an in-memory GBA framebuffer.
   Normal records must survive the entire challenge visit byte-for-byte. */
#include <assert.h>
#include <stdio.h>
#define BORE_LINKED_NIGHT
#include "night_shift.c"

static U frame[240*160] __attribute__((aligned(4)));
static B resident[25];
typedef struct {int key,x,y,scale;U color;const char *label;} Input;
static Input inputs[15000];
static int count,cursor;
U *nightNativeFrame(void){return frame;}
const B *nightNativeLook(void){return resident;}
void nightNativeShow(void){}
void nightNativeSound(int i){(void)i;}
void ep9NativeWait(void){}

U ep9NativeKeys(void){
 assert(cursor<count);Input in=inputs[cursor++];
 for(const char *s=in.label;s&&*s;s++,in.x+=6*in.scale){
  if(*s==' ')continue;
  int g=*s>='A'?*s-'A':*s=='!'?40:*s=='-'?37:*s-'0'+26;
  for(int col=0;col<5;col++)for(int row=0;row<7;row++)
   if(glyph[g][col]&(1<<row))
    assert(frame[240*(in.y+row*in.scale)+in.x+col*in.scale]==in.color);
 }
 return (U)in.key;
}
static void send(Input in){assert(count<(int)(sizeof inputs/sizeof *inputs));inputs[count++]=in;}
static void tap(int key){send((Input){.key=key});send((Input){0});send((Input){0});}
static void expect(int x,int y,const char *label,U color,int scale){
 send((Input){0,x,y,scale,color,label});
}
static void step(char c){tap(c=='r'?RIGHT:c=='l'?LEFT:c=='u'?UP:DOWN);}
static void walk(const char *path){for(;*path;path++)step(*path);}
static void solve_contract(int detours){
 static const char loop[]="ulluuurrdduulldddrdr";
 /* Return the crate and the worker to their exact positions after two pushes. */
 for(int i=0;i<11;i++)step(paths[27][i]);
 tap(A);tap(SEL);tap(L);
 for(int n=0;n<detours;n++)walk(loop);
 walk(paths[27]+11);
 if(detours>1)return;
 expect(12,43,"BAY CLEAR",MINT,1);tap(A);walk(paths[28]);
 expect(12,43,"BAY CLEAR",MINT,1);tap(A);walk(paths[29]);
 expect(12,43,"CONTRACT FILLED",MINT,1);
}
static void card(const char *name,const char *budget,const char *par,const char *best){
 expect(28,42,name,PAPER,1);
 expect(60,79,budget,SUN,1);expect(114,79,par,PAPER,1);
 expect(92,98,best,PAPER,1);
}
static void stage(int bay,int mirror,const char *left,const char *allowance,int final){
 expect(9,6,mirror?"MIR":"BAY",accent[(bay-1)/6],1);
 expect(110,6,titles[bay-1],PAPER,1);
 expect(177,39,left,SUN,1);expect(177,65,allowance,PAPER,1);
 for(const char *s=paths[bay-1];*s;s++){
  char c=*s;
  if(mirror)c=c=='l'?'r':c=='r'?'l':c;
  step(c);
 }
 expect(12,43,final?"CONTRACT FILLED":"BAY CLEAR",MINT,1);
 if(!final)tap(A);
}
/* Enter from a non-default Mirror bay. Finish the Stockroom in both
   orientations and make sure we return to that same Mirror bay. */
static void stockroom(void){
 tap(RIGHT);tap(START);tap(L);
 expect(10,8,"STOCKROOM",SUN,1);expect(48,90,"01",PAPER,1);
 tap(LEFT);expect(48,90,"06",PAPER,1);
 tap(RIGHT);tap(A);tap(L);expect(9,147,"PUSH",SUN,1);
 tap(DOWN);tap(SEL);expect(178,62,"00",PAPER,1);
 tap(DOWN);tap(A);expect(178,62,"00",PAPER,1);tap(R);expect(178,102,"CLEAN RUN",SUN,1);
 tap(BACK);
 for(int mirror=0;mirror<2;mirror++){
  if(mirror)tap(L);
  expect(200,73,"--",PAPER,1);
  tap(A);
  for(int id=30;id<36;id++){
   expect(78,5,titles[id],PAPER,1);
   for(const char *s=paths[id];*s;s++){
    char c=*s;
    if(mirror)c=c=='l'?'r':c=='r'?'l':c;
    step(c);
   }
   expect(25,50,"CLEAN SHIFT!",SUN,2);
   expect(26,85,"FIRST RECORD",MINT,1);
   tap(A);
  }
  expect(78,8,"ALL CLEAN!",SUN,1);expect(200,73,"30",PAPER,1);
 }
 tap(BACK);expect(10,8,"MIR",SUN,1);expect(48,90,"02",PAPER,1);
 tap(START);tap(L);expect(200,73,"30",PAPER,1);tap(BACK);tap(LEFT);
}
int main(void){
 NightProgress saved={{4},1,1},after=saved;
 send((Input){0});tap(L); /* Enter from Mirror and return to its same bay. */
 tap(START);tap(R);expect(12,15,"PRECISION SHIFT",SUN,2);tap(A);
 walk("rr");expect(12,43,"CRATE STUCK",PINK,1);tap(R);
 solve_contract(2);expect(12,43,"BUDGET EXCEEDED",PINK,1);tap(R);
 solve_contract(1);expect(92,91,"83",PAPER,1);tap(A);
 expect(92,98,"83",PAPER,1);tap(A);
 solve_contract(0);expect(92,91,"81",PAPER,1);tap(R);
 solve_contract(1);expect(92,91,"81",PAPER,1);tap(BACK);
 card("ANNEX TRIO","83","81","81");
 tap(LEFT);card("NIGHT OWL","44","41","--");
 tap(LEFT);card("GRAND TOUR","80","78","--");
 tap(RIGHT);tap(RIGHT);tap(RIGHT);card("EARLY BIRD","22","18","--");tap(A);
 stage(3,0,"22","08",0);tap(BACK);card("EARLY BIRD","22","18","--");tap(A);
 stage(3,0,"22","08",0);stage(5,0,"18","10",0);stage(8,0,"12","12",1);
 expect(92,91,"18",PAPER,1);tap(A);
 tap(RIGHT);card("CROSSTOWN","40","38","--");tap(A);
 stage(10,0,"40","11",0);stage(17,0,"31","15",0);stage(23,0,"18","18",1);
 expect(92,91,"38",PAPER,1);tap(BACK);
 tap(RIGHT);card("MIRROR RUN","63","63","--");tap(A);
 stage(25,1,"63","19",0);stage(26,1,"44","21",0);stage(27,1,"23","23",1);
 expect(92,91,"63",PAPER,1);tap(A);
 tap(RIGHT);card("GRAND TOUR","80","78","--");tap(A);
 stage(6,0,"80","09",0);stage(12,1,"73","13",0);stage(18,0,"62","16",0);
 stage(24,1,"48","19",0);stage(30,0,"31","31",1);
 expect(92,91,"78",PAPER,1);tap(A);
 tap(RIGHT);card("NIGHT OWL","44","41","--");tap(A);
 stage(4,0,"44","08",0);stage(11,1,"39","13",0);stage(16,0,"29","15",0);
 stage(22,1,"17","17",1);
 expect(92,91,"41",PAPER,1);tap(BACK);tap(BACK);
 /* Re-enter from the manual. Per-card records survive a return to bay select. */
 tap(START);tap(R);card("ANNEX TRIO","83","81","81");
 tap(RIGHT);card("EARLY BIRD","22","18","18");
 tap(RIGHT);card("CROSSTOWN","40","38","38");
 tap(RIGHT);card("MIRROR RUN","63","63","63");
 tap(RIGHT);card("GRAND TOUR","80","78","78");
 tap(RIGHT);card("NIGHT OWL","44","41","41");tap(BACK);
 expect(10,8,"MIR",SUN,1);expect(200,73,"--",PAPER,1);
 stockroom();
 tap(L);expect(200,73,"04",PAPER,1);tap(BACK);
 nightNativeVisit(&after);
 assert(nightProgressEqual(&saved,&after) && nightProgressWage(&saved,&after)==0);
 puts("Precision Shift: linked controls, stuck and budget failures, 83/81/83 clears, five independent cards, Stockroom and mirrored clears, mirror return and zero wages passed");
}
