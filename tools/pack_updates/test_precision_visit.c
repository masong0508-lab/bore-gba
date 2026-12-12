/* Script real linked-game inputs against an in-memory GBA framebuffer.
   Normal records must survive the entire challenge visit byte-for-byte. */
#include <assert.h>
#include <stdio.h>
#define BORE_LINKED_NIGHT
#include "night_shift.c"

static U frame[240*160] __attribute__((aligned(4)));
static B resident[25];
typedef struct {int key,x,y,scale;U color;const char *label;} Input;
static Input inputs[6000];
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
  int g=*s>='A'?*s-'A':*s=='-'?37:*s-'0'+26;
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
 expect(92,98,"81",PAPER,1);tap(BACK);
 expect(10,8,"MIR",SUN,1);expect(200,73,"--",PAPER,1);
 tap(L);expect(200,73,"04",PAPER,1);tap(BACK);
 nightNativeVisit(&after);
 assert(nightProgressEqual(&saved,&after) && nightProgressWage(&saved,&after)==0);
 puts("Precision Shift: linked controls, stuck and budget failures, 83/81/83 clears, mirror return and zero wages passed");
}
