/* The Gold Watch. Read-only bonus accessed from the active EP8 journal.
   Drawing into mode 3 VRAM leaves the normal journal buffer intact.
   Returning to exJournal finishes and presents that same page. */
typedef unsigned short U;
typedef unsigned char B;
typedef struct {B start,n,par,m[4]; const char *title,*note;} Watch;
#include "watches.h"
#define RGB(r,g,b) ((r)|((g)<<5)|((b)<<10))
#define VR ((volatile U*)0x06000000)
#define INK RGB(2,3,7)
#define OCEAN RGB(4,7,12)
#define SLATE RGB(8,14,18)
#define LIGHT RGB(31,29,24)
#define GOLD RGB(31,23,8)
#define ORANGE RGB(28,13,6)
#define MINT RGB(11,30,24)
#define DUST RGB(18,21,24)
#define key ((U(*)(void))0x080279c5)
#define vsync ((void(*)(void))0x08027e09)
#define sfx ((void(*)(int))0x0802f1f9)
#define label ((void(*)(int,int,const char*,U,int))0x0300072d)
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
    volatile U*p=VR+y*240+x;
    for(int i=0;i<h;i++,p+=240)for(int j=0;j<w;j++)p[j]=c;
}
static void text(int x,int y,const char*s,U c){
    for(;*s;s++,x+=6){
        int k=*s>='A'&&*s<='Z'?*s-'A':*s>='0'&&*s<='9'?26+*s-'0':*s=='/'?36:*s=='-'?37:-1;
        if(k<0)continue;
        for(int i=0;i<5;i++)for(int j=0;j<7;j++)
            if((glyph[k][i]>>j)&1)VR[(y+j)*240+x+i]=c;
    }
}
static void mid(int y,const char*s,U col){
    int n=0;
    while(s[n])n++;
    text(120-n*3,y,s,col);
}
static void num(int x,int y,int n,U c){
    char b[3]={'0'+n/10,'0'+n%10,0};
    text(x,y,b,c);
}
static void disc(int x,int y,int r,U c){
    int w=0;
    for(int i=r;i>=0;i--){
        while((w+1)*(w+1)+i*i<=r*r)w++;
        box(x-w,y-i,2*w+1,1,c);
        if(i)box(x-w,y+i,2*w+1,1,c);
    }
}
static void face(int x,int value,int active,int linked){
    int y=72;
    U rim=linked?GOLD:SLATE;
    box(x-4,y-25,9,5,rim);box(x-3,y-25,5,1,LIGHT);
    disc(x,y+2,22,INK);
    disc(x,y,22,rim);disc(x,y,20,RGB(11,7,6));disc(x,y,19,INK);
    disc(x,y,17,value?OCEAN:RGB(3,11,13));
    static const signed char ticks[12][2]={{0,-16},{8,-14},{14,-8},{16,0},{14,8},{8,14},{0,16},{-8,14},{-14,8},{-16,0},{-14,-8},{-8,-14}};
    for(int i=0;i<12;i++){
        int u=x+ticks[i][0],v=y+ticks[i][1];
        if(!i)box(u-2,v-1,5,3,MINT);
        else if(i%3==0)box(u-1,v-1,3,3,DUST);
        else box(u,v,1,1,DUST);
    }
    int dx=value==1?1:value==3?-1:0;
    int dy=value==0?-1:value==2?1:0;
    for(int i=-3;i<=12;i++)box(x+dx*i-1,y+dy*i-1,3,3,value?LIGHT:MINT);
    disc(x,y,3,GOLD);disc(x,y,1,INK);
    if(active) for(int i=0;i<5;i++)box(x-i,96+i,2*i+1,1,GOLD);
}
static int turn(int z,int mask){
    for(int n=0;n<4;n++)if(mask&(1<<n)){
        int k=2*n;
        z=(z&~(3<<k))|((((z>>k)+1)&3)<<k);
    }
    return z;
}
static void draw(int page,int cursor,int z,int steps,unsigned solved,int full){
    const Watch*d=decks+page;
    if(full){
        box(0,0,240,160,INK);
        box(0,0,240,18,RGB(10,5,10));box(0,17,240,1,ORANGE);
        text(8,5,"THE GOLD WATCH",GOLD);
        text(144,5,"L/R",DUST);num(173,5,page+1,LIGHT);text(185,5,"/20",LIGHT);
        for(int i=0;i<20;i++)box(11+11*i,20,9,2,page==i?GOLD:solved>>i&1?MINT:SLATE);
        mid(27,d->title,LIGHT);
        box(0,126,240,1,SLATE);
        text(10,134,"LEFT/RIGHT PICK",LIGHT);text(122,134,"UP UNDO",MINT);text(180,134,"DOWN RESET",DUST);
        mid(147,"L/R CHANGE WATCH     B JOURNAL",DUST);
    }
    box(0,37,240,88,INK);
    mid(38,z?"POINT EVERY HAND UP":"RIGHT ON TIME",z?DUST:MINT);
    for(int i=0;i<d->n;i++){
        int x=120+(2*i-d->n+1)*(d->n==3?34:28);
        face(x,(z>>(i*2))&3,z&&cursor==i,z&&(d->m[cursor]>>i&1));
    }
    if(z){
        text(12,105,"A TURNS GOLD DIALS",GOLD);
        text(135,105,"TURNS",DUST);num(170,105,steps,LIGHT);
        text(194,105,"PAR",DUST);num(217,105,d->par,MINT);
        mid(116,"EACH TURN MOVES ONE QUARTER RIGHT",DUST);
    }else{
        mid(103,d->note,LIGHT);
        mid(115,steps==d->par?"PERFECT    A NEXT WATCH":"FIXED    A NEXT WATCH",GOLD);
        box(11+11*page,20,9,2,MINT);
    }
}
static void play(int page){
    B history[64];
    unsigned solved=0;
    int cursor=0,steps=0,have=0,head=0,prev=key(),full=1,dirty=1;
    int z=decks[page].start;
    for(;;){
        vsync();
        if(dirty){draw(page,cursor,z,steps,solved,full);dirty=full=0;}
        int now=key(),pr=now&~prev;prev=now;
        if(!pr)continue;
        if(pr&(2|8)){
            while(key()&(2|8|256|512))vsync();
            return;
        }
        const Watch*d=decks+page;
        if((pr&(256|512|128))||(!z&&(pr&1))){
            if(!(pr&128))page=(page+((pr&512)?19:1))%20;
            z=decks[page].start;cursor=steps=have=head=0;
            dirty=full=1;
        }else if((pr&64)&&have){
            head=(head+63)&63;
            z=history[head];have--;steps--;dirty=1;
        }else if(z&&(pr&48)){
            cursor=(cursor+((pr&16)?1:d->n-1))%d->n;dirty=1;
        }else if(z&&(pr&1)){
            if(steps==99)continue;
            history[head]=z;head=(head+1)&63;if(have<64)have++;
            z=turn(z,d->m[cursor]);steps++;dirty=1;
            if(!z){solved|=1u<<page;sfx(12);}
            else sfx(9);
        }
    }
}
__attribute__((section(".entry")))
void watch(int x,int y,const char*line,U c,int scale){
    label(x,y,line,c,scale);
    label(181,114,"R WATCH",GOLD,1);
    /* Only sample the mapped shoulder if a shoulder is down. The journal
       keeps its usual latch for travel, give up, and return. */
    if((~*(volatile U*)0x04000130)&768 && (key()&256)){
        unsigned chapter=((unsigned)line-0x09a65100u-53)/848;
        if(chapter<20)play(chapter);
    }
}
