/* The Gold Watch. Read-only bonus accessed from the active EP8 journal.
   Drawing into mode 3 VRAM leaves the normal journal buffer intact.
   Returning to exJournal finishes and presents that same page. */
typedef unsigned short U;
typedef unsigned char B;
#include "epi_watch.h"
typedef struct {const char *title,*note;} WatchLabel;
#include "watches.h"
enum { CHAPTERS=20, WATCHES=EW_DECKS, TURN_LIMIT=EW_LIMIT };
_Static_assert(sizeof labels/sizeof labels[0]==WATCHES,"Every board needs a journal label");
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
{8,28,62,8,8},{8,8,62,28,8},{0,0,95,0,0},{0,54,54,0,0},{8,8,62,8,8}};
static void box(int x,int y,int w,int h,U c){
    volatile U*p=VR+y*240+x;
    for(int i=0;i<h;i++,p+=240)for(int j=0;j<w;j++)p[j]=c;
}
static void text(int x,int y,const char*s,U c){
    for(;*s;s++,x+=6){
        int k=*s>='A'&&*s<='Z'?*s-'A':*s>='0'&&*s<='9'?26+*s-'0':*s=='/'?36:*s=='-'?37:*s=='+'?42:-1;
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
static void bezel(int x,int linked){
    /* Half-widths of the 22px and 20px circles, from the equator to
       the pole. Paint the visible band without erasing the dial face. */
    static const signed char widths[23][2]={
        {22,20},{21,19},{21,19},{21,19},{21,19},{21,19},{21,19},{20,18},
        {20,18},{20,17},{19,17},{19,16},{18,16},{17,15},{16,14},{16,13},
        {15,12},{13,10},{12,8},{11,6},{9,0},{6,-1},{0,-1}
    };
    int y=72;
    U rim=linked?GOLD:SLATE;
    box(x-4,y-25,9,5,rim);box(x-3,y-25,5,1,LIGHT);
    for(int row=-22;row<=22;row++){
        int i=row<0?-row:row;
        int outer=widths[i][0],inner=widths[i][1],band=outer-inner;
        box(x-outer,y+row,band,1,rim);
        box(x+inner+1,y+row,band,1,rim);
    }
}
static void dial(int x,int value,int goal){
    int y=72;
    disc(x,y,17,value==goal?RGB(3,11,13):OCEAN);
    static const signed char ticks[12][2]={{0,-16},{8,-14},{14,-8},{16,0},{14,8},{8,14},{0,16},{-8,14},{-14,8},{-16,0},{-14,-8},{-8,-14}};
    for(int i=0;i<12;i++){
        int u=x+ticks[i][0],v=y+ticks[i][1];
        if(i==goal*3)box(u-2,v-2,5,5,MINT);
        else if(i%3==0)box(u-1,v-1,3,3,DUST);
        else box(u,v,1,1,DUST);
    }
    int dx=value==1?1:value==3?-1:0;
    int dy=value==0?-1:value==2?1:0;
    for(int i=-3;i<=12;i++)box(x+dx*i-1,y+dy*i-1,3,3,value==goal?MINT:LIGHT);
    disc(x,y,3,GOLD);disc(x,y,1,INK);
}
static void minimum_status(int distance,int steps,int par){
    text(8,116,"MIN LEFT",DUST);
    num(62,116,distance,MINT);
    int finish=steps+distance;
    if(finish>TURN_LIMIT)text(84,116,"99 LIMIT  UNDO OR RETRY",ORANGE);
    else if(finish==TURN_LIMIT)text(84,116,"99 IN REACH  L+R HINT",GOLD);
    else if(finish>par)text(84,116,"PAR LOST  UNDO OR RETRY",GOLD);
    else text(84,116,"ON PAR",MINT);
}
/* The pocket portrait belongs to this visit to the Watch. Start with the
   real resident's styles and colours, keep every edit on the stack. */
enum {HAIR,HAT,BEARD,GLASSES,MOOD,TOP,ROWS};
static const B count[ROWS]={15,6,3,7,5,6};
static const char *const fields[ROWS]={"HAIR","HAT","BEARD","SPECS","MOOD","TOP"};
static const char *const styles[ROWS][15]={
    {"CROP","BOWL","LONG","BALD","SPIKY","AFRO","FLAT TOP","SIDE TAIL","BUN","BOB","PONYTAIL","PIGTAILS","MOHAWK","PIXIE","CURLS"},
    {"NONE","CAP","BEANIE","BAND","FEZ","HELMET"},
    {"NONE","SHORT","LONG"},
    {"NONE","ROUND","SQUARE","SHADES","CAT EYE","GOGGLES","VISOR"},
    {"SLEEPY","ALERT","HAPPY","SHOCKED","GRUMPY"},
    {"TEE","SLEEVES","TANK","HOODIE","TUXEDO","SCARF"}
};
static void resident(B *v){
    const B *look=(const B*)0x020235f0;
    static const B index[ROWS]={5,15,17,24,2,18};
    static const B moods[]={0,1,2,3,4,2,1,1,1,2,0,4,3,2,1,3};
    for(int i=0;i<ROWS;i++){
        int t=look[index[i]];
        if(i==MOOD)t=moods[t&15];
        v[i]=t<count[i]?t:0;
    }
}
static U tint(U a,U b){return ((a&0x7bde)+(b&0x7bde))>>1;}
static void portrait(int x,int y,int s,const B *v){
    const U *p=(const U*)0x0203d33c;
    U skin=p[1],hair=p[5],coat=p[6],shade=tint(skin,INK),glint=tint(hair,DUST);
    U trim=tint(coat,LIGHT);
    int style=v[HAIR],hat=v[HAT],mood=v[MOOD],spec=v[GLASSES],top=v[TOP];
#define P(a,b,w,h,c) box(x+(a)*s,y+(b)*s,(w)*s,(h)*s,c)
    /* 18 by 17, also fits beside the watch counter. */
    if(style==5||style==14){
        P(2,2,14,8,hair);P(3,1,12,9,hair);
        for(int i=1;i<=13;i+=4){P(i,4,4,5,hair);P(i+2,1,2,1,glint);}
        if(style==5)P(5,0,8,2,hair);
        else {P(2,10,3,2,hair);P(13,10,3,2,hair);}
    }
    if(style==2||style==9){P(3,4,12,style==2?12:8,hair);P(3,6,1,5,glint);}
    if(style==7||style==10||style==11){
        for(int i=0;i<2;i++)if(i||style==11){
            int a=i?14:1;
            P(a,5,3,style==10?9:6,hair);P(a,4,2,1,glint);P(a,6,3,1,GOLD);
        }
    }
    P(3,14,12,3,coat);P(2,15,14,2,coat);P(6,13,6,2,shade);
    for(int i=0;i<2;i++){
        int a=i?13:2;
        if(top<3)P(a,15,3,2,top==2?skin:top==1?trim:coat);
        P(i?12:4,14,2,1,trim);
        if(top==3){P(i?12:3,12,3,3,trim);P(i?11:6,15,1,2,LIGHT);}
    }
    if(top==4){P(4,14,10,3,INK);P(7,14,4,3,LIGHT);P(6,14,6,2,ORANGE);P(8,14,2,2,GOLD);}
    if(top==5){P(4,13,10,2,GOLD);P(5,15,3,2,ORANGE);P(5,16,3,1,GOLD);}
    P(4,5,10,7,shade);P(3,8,12,2,skin);P(5,3,8,10,skin);P(4,5,9,6,skin);
    P(5,12,8,1,shade);P(6,13,6,1,shade);P(6,4,3,1,tint(skin,LIGHT));
    if(style!=3){
        int a=style==12?7:4,w=style==12?4:10;
        P(a,3,w,2,hair);P(a+1,2,w-2,2,hair);P(a+1,3,w-2,1,glint);
        if(style!=12){P(4,5,1,3,hair);P(13,5,1,2,hair);}
        if(style==1||style==9)P(4,5,10,1,hair);
        else if(style==4)for(int i=4;i<=12;i+=3){P(i,1,2,3,hair);P(i+1,0,1,1,glint);}
        else if(style==6){P(4,1,10,4,hair);P(4,1,10,1,glint);}
        else if(style==8){P(7,0,5,3,hair);P(8,0,3,1,glint);P(7,2,5,1,GOLD);}
        else if(style==12){P(8,0,2,6,hair);P(8,0,1,4,glint);}
        else if(style==13){P(3,4,7,2,hair);P(4,4,3,1,glint);}
        else {P(6,5,2,1,hair);P(9,5,1,1,hair);}
    }
    if(hat){
        if(hat==1){P(4,2,10,3,coat);P(6,1,6,1,trim);P(5,4,12,1,GOLD);P(10,2,2,2,LIGHT);}
        if(hat==2){P(4,2,10,2,coat);P(5,1,8,1,trim);P(8,0,2,2,GOLD);P(3,4,12,2,trim);}
        if(hat==3){P(3,4,12,2,ORANGE);P(3,4,12,1,GOLD);P(1,5,3,2,ORANGE);}
        if(hat==4){P(5,1,8,3,ORANGE);P(6,0,6,1,ORANGE);P(9,0,6,1,GOLD);P(14,1,1,3,GOLD);}
        if(hat==5){P(3,3,12,2,DUST);P(4,2,10,1,DUST);P(6,1,6,1,LIGHT);P(8,2,3,3,GOLD);P(9,3,1,1,LIGHT);}
    }
    if(v[BEARD]){P(4,10,10,2,hair);P(5,12,8,2,hair);P(6,13,6,v[BEARD]==2?3:1,hair);P(6,13,2,1,glint);}
    for(int i=0;i<2;i++){
        int a=i?10:5;
        P(a+1,7,1,2,INK);
        if(mood==0||mood==2){P(a,7,3,2,skin);P(a,8,3,1,INK);if(mood==2)P(a+1,7,1,1,INK);}
        if(mood==3){P(a,7,3,2,LIGHT);P(a+1,7,1,2,INK);}
        if(mood==4){P(a,6,3,1,INK);P(a+(i?0:2),7,1,1,INK);}
        if(spec){
            U rim=spec==5?GOLD:spec==6?MINT:INK;
            P(a-1,6,5,4,rim);P(8,7,2,1,rim);
            if(spec==1||spec==2||spec==4){P(a,7,3,2,LIGHT);P(a+1,7,1,2,INK);}
            if(spec==1){P(a-1,6,1,1,skin);P(a+3,6,1,1,skin);P(a-1,9,1,1,skin);P(a+3,9,1,1,skin);}
            if(spec==4)P(i?13:3,5,2,2,INK);
            if(spec>=5)P(a,7,3,2,OCEAN);
            if(spec==3||spec>=5)P(a,7,1,1,LIGHT);
        }
    }
    if(spec==6){P(7,6,4,4,MINT);P(6,7,6,2,OCEAN);P(9,7,2,1,LIGHT);}
    P(7,11,4,1,INK);
    if(mood==2){P(7,11,4,1,LIGHT);P(6,10,1,1,INK);P(11,10,1,1,INK);}
    if(mood==3){P(7,11,4,1,skin);P(8,10,2,3,INK);}
    if(mood==4){P(6,12,1,1,INK);P(11,12,1,1,INK);}
#undef P
}
static void fitting(B *v){
    B draft[ROWS];
    for(int i=0;i<ROWS;i++)draft[i]=v[i];
    int row=0,prev=key(),dirty=1;
    box(0,0,240,160,INK);
    box(0,0,240,18,RGB(10,5,10));box(0,17,240,1,ORANGE);
    text(8,5,"CREATE A BORE",GOLD);text(147,5,"THIS WATCH RUN",MINT);
    box(48,24,14,5,ORANGE);disc(55,78,51,ORANGE);disc(55,77,50,GOLD);
    mid(134,"UP/DOWN PICK    LEFT/RIGHT CHANGE",DUST);
    mid(147,"A WEAR     B CANCEL",MINT);
    for(;;){
        vsync();
        if(dirty){
            disc(55,77,47,OCEAN);
            portrait(19,43,4,draft);
            for(int i=0;i<ROWS;i++){
                int y=24+17*i,sel=i==row;
                box(110,y,126,16,sel?GOLD:OCEAN);
                text(115,y+5,fields[i],sel?INK:DUST);
                text(159,y+5,styles[i][draft[i]],sel?INK:LIGHT);
            }
            dirty=0;
        }
        int now=key(),pr=now&~prev;prev=now;
        if(pr&2)return;
        if(pr&1){for(int i=0;i<ROWS;i++)v[i]=draft[i];return;}
        if(pr&192)row=(row+((pr&64)?ROWS-1:1))%ROWS;
        else if(pr&48)draft[row]=(draft[row]+((pr&32)?count[row]-1:1))%count[row];
        else continue;
        dirty=1;
    }
}
typedef struct {int state,cursor,hinted,blocked;} WatchView;
static void wheels(const EpiWatch *d,int cursor,int z,int full,const WatchView *previous,int blocked){
    int fixed=z==d->goal,old_fixed=previous->state==d->goal;
    int linked=fixed||(blocked&(1<<cursor))?0:d->mask[cursor];
    int old_linked=full||old_fixed||(previous->blocked&(1<<previous->cursor))?0:d->mask[previous->cursor];
    for(int i=0;i<d->n;i++){
        int x=120+(2*i-d->n+1)*(d->n==3?34:28);
        if(full){
            disc(x,72,20,RGB(11,7,6));
            disc(x,72,19,INK);
        }
        if(full||(((linked^old_linked)|(blocked^previous->blocked))&(1<<i))){
            if(previous->blocked&(1<<i))box(x-5,45,11,6,INK);
            bezel(x,linked&(1<<i));
            if(blocked&(1<<i)){
                box(x-3,45,7,4,ORANGE);box(x-1,46,3,2,INK);
                box(x-5,48,11,4,ORANGE);box(x-1,49,3,2,INK);
            }
        }
        int shift=i*2,value=(z>>shift)&3;
        if(full||value!=((previous->state>>shift)&3))dial(x,value,(d->goal>>shift)&3);
        int active=!fixed&&i==cursor;
        if(full||active!=(!old_fixed&&i==previous->cursor)){
            for(int k=0;k<5;k++)box(x-k,96+k,2*k+1,1,active?GOLD:INK);
        }
    }
}
typedef struct {
    EpiWatch dial;
    const char *name,*note;
    const B *moves;
    B first;
} LockBoard;
#include "lockstep.h"
enum { LOCK_BOARDS=sizeof locks/sizeof locks[0] };
typedef struct {B selected,best[LOCK_BOARDS];} LockVisit;

/* One lock on three crowns, two adjacent locks on four. A lock stops
   its button only. A linked hand underneath it still turns normally. */
static int lock_mask(int phase,int n){
    int mask=1<<phase;
    if(n==4)mask|=1<<((phase+1)%n);
    return mask;
}
static void lock_header(const LockVisit *visit,int page,const B *look){
    box(0,0,240,160,INK);
    box(0,0,240,18,RGB(4,7,13));box(0,17,240,1,ORANGE);
    text(8,5,"LOCKSTEP",GOLD);portrait(214,0,1,look);
    text(125,5,"BOARD",DUST);num(170,5,page+1,LIGHT);text(182,5,"/",DUST);num(188,5,LOCK_BOARDS,LIGHT);
    int medals=0;
    /* One medal bar per board across the same 216-pixel strip. */
    enum { STEP=216/LOCK_BOARDS };
    for(int i=0;i<LOCK_BOARDS;i++){
        int best=visit->best[i];
        int gold=best==locks[i].dial.par;
        medals+=gold;
        box(13+STEP*i,20,STEP-2,2,!best?SLATE:gold?GOLD:MINT);
        if(i==page)box(13+STEP*i,22,STEP-2,1,LIGHT);
    }
    if(medals==LOCK_BOARDS)text(68,5,"ALL GOLD",MINT);
    mid(27,locks[page].name,LIGHT);
    box(0,126,240,1,SLATE);
}
static void par_best(int y,int par,int best){
    text(91,y,"PAR",DUST);num(116,y,par,MINT);
    text(166,y,"BEST",DUST);
    if(best)num(200,y,best,GOLD);else text(200,y,"--",DUST);
}
static void lock_play(LockVisit *visit,B *look){
    int page=visit->selected;
    const LockBoard *board=locks+page;
    const EpiWatch *d=&board->dial;
    B history[TURN_LIMIT],*best=visit->best+page;
    WatchView previous={-1,0,0,0};
    int steps=0,z=d->start,cursor=0,hinted=0,prev=key(),shoulders=0,dirty=1,full=1;
    for(;;){
        vsync();
        /* Phase follows the turn count, so undo needs only one hand
           snapshot per step, even on the two-lock boards. */
        int phase=(board->first+steps)%d->n;
        int blocked=lock_mask(phase,d->n),fixed=z==d->goal;
        int move=board->moves[(phase<<(2*d->n))+z];
        if(dirty){
            if(full){
                lock_header(visit,page,look);
                mid(140,"DOWN RETRY   SELECT LOOK   B BOARDS",DUST);
                mid(151,"LOCKS SLIDE RIGHT AFTER EACH TURN",MINT);
            }
            if(full||fixed!=(previous.state==d->goal)){
                box(0,37,240,8,INK);box(0,129,240,7,INK);
                if(fixed)mid(38,steps==d->par?"LOCKSTEP GOLD":"LOCKSTEP CLEAR",MINT);
                else mid(37,"MATCH EACH HAND TO ITS MINT MARK",DUST);
                mid(129,fixed?"A BOARDS   UP UNDO LAST TURN":"LEFT/RIGHT PICK   UP UNDO   L+R HINT",LIGHT);
            }
            wheels(d,cursor,z,full,&previous,fixed?0:blocked);
            box(0,103,240,20,INK);
            if(fixed){
                text(12,105,"TURNS",DUST);num(48,105,steps,LIGHT);
                par_best(105,d->par,*best);
                mid(116,board->note,LIGHT);
            }else{
                int stuck=blocked&(1<<cursor);
                text(12,105,steps==TURN_LIMIT?"OUT OF TURNS":stuck?"LOCKED  PICK AGAIN":
                     hinted?"HINT  A TURN HERE":"A TURNS GOLD DIALS",stuck?ORANGE:GOLD);
                text(135,105,"TURNS",DUST);num(170,105,steps,LIGHT);
                text(194,105,"PAR",DUST);num(217,105,d->par,MINT);
                minimum_status(move&15,steps,d->par);
            }
            previous=(WatchView){z,cursor,hinted,fixed?0:blocked};
            full=dirty=0;
        }
        int now=key(),pr=now&~prev;prev=now;
        if((pr&2)||(fixed&&(pr&1)))return;
        if(pr&4){fitting(look);prev=key();shoulders=0;full=dirty=1;continue;}
        shoulders|=pr&768;
        if(now&768)continue;
        int hint=shoulders==768;shoulders=0;
        if(hint){
            if(!fixed&&steps<TURN_LIMIT&&!hinted){
                cursor=move>>4;hinted=dirty=1;
            }
            continue;
        }
        if(pr&128){z=d->start;cursor=steps=0;}
        else if((pr&64)&&steps)z=history[--steps];
        else if(!fixed&&(pr&48))cursor=(cursor+(pr&16?1:d->n-1))%d->n;
        else if((pr&1)&&steps<TURN_LIMIT&&!(blocked&(1<<cursor))){
            history[steps++]=z;
            z=ewTurn(z,d->mask[cursor]);
            if(z==d->goal&&(!*best||steps<*best)){*best=steps;full=1;}
            sfx(z==d->goal?12:9);
        }else continue;
        hinted=0;dirty=1;
    }
}
static int lock_menu(LockVisit *visit,B *look){
    int prev=key(),dirty=1;
    for(;;){
        vsync();
        int page=visit->selected;
        const LockBoard *b=locks+page;
        const EpiWatch *d=&b->dial;
        if(dirty){
            lock_header(visit,page,look);
            mid(37,"LOCKS SLIDE RIGHT AFTER EACH TURN",DUST);
            WatchView preview={-1,0,0,0};
            wheels(d,0,d->start,1,&preview,lock_mask(b->first,d->n));
            mid(105,"ONLY LINKS CAN TURN A LOCKED HAND",LIGHT);
            int best=visit->best[page];
            text(12,116,!best?"NEW":best==d->par?"GOLD":"SOLVED",GOLD);
            par_best(116,d->par,best);
            mid(130,"LEFT/RIGHT BOARD   A PLAY   B JOURNAL",MINT);
            mid(145,"UP/DOWN RELAY    BEST THIS VISIT",DUST);
            dirty=0;
        }
        int now=key(),pr=now&~prev;prev=now;
        if(pr&2)return 1;
        if(pr&192)return 0;
        if(pr&1){lock_play(visit,look);prev=key();}
        else if(pr&48)visit->selected=(page+(pr&16?1:LOCK_BOARDS-1))%LOCK_BOARDS;
        else continue;
        dirty=1;
    }
}
/* Signed one-based watch numbers. Negative stops rewind, positive ones
   advance. A detour costs four turns because quarter-turns commute. */
enum { STOPS=3 };
typedef struct {
    const char *name,*ending;
    signed char board[STOPS];
    B spare;
} Relay;
static const Relay routes[]={
    {"FIRST LIGHT","THE DRIVER SAVED YOU THE FIRST ROLL",{21,-1,22},8},
    {"GHOST TRAIN","A COLD HAND PUNCHES YOUR TICKET",{9,-26,23},4},
    {"ENCORE","THE KETTLE TAKES A SECOND BOW",{-24,10,-25},0},
    {"LATE SHIFT","THE NIGHT GUARD WAVES YOU HOME",{17,-3,-22},4},
    {"HOMECOMING","EVERY CLOCK IN THE HOUSE AGREES",{-8,26,-23},3}
};
enum { ROUTES=sizeof routes/sizeof routes[0] };
typedef struct {B selected,best[ROUTES];LockVisit lock;} RelayVisit;
typedef struct {
    const Relay *route;
    B *best;
    int stop,par,limit,spent,reserve;
} RelayRun;
static int relay_page(int board){return (board<0?-board:board)-1;}
static void relays(RelayVisit *visit,B *look);
static void book_row(int i,int selected,int reverse,const EwProgress *p){
    int y=22+(i%5)*20,par=ewModePar(ewDeck+i,reverse),best=p->best[i];
    U paper=selected?OCEAN:INK;
    box(6,y-1,228,19,paper);
    if(selected)box(6,y-1,2,19,GOLD);
    num(12,y,i+1,GOLD);text(33,y,labels[i].title,LIGHT);
    text(33,y+9,"PAR",DUST);num(58,y+9,par,MINT);
    text(88,y+9,"BEST",DUST);
    if(best)num(119,y+9,best,LIGHT);else text(119,y+9,"--",DUST);
    text(166,y+9,!best?"NEW":best<=par?"GOLD":"SOLVED",best&&best<=par?GOLD:DUST);
}
static int notebook(const EwProgress records[2],int page,int reverse,RelayVisit *visit,B *look){
    enum { ROWS_PER_PAGE=5, PAGES=(WATCHES+ROWS_PER_PAGE-1)/ROWS_PER_PAGE };
    int at=page,prev=key(),old=-1,old_mode=-1;
    for(;;){
        vsync();
        if(old_mode<0){
            box(0,0,240,160,INK);
            box(0,17,240,1,ORANGE);box(0,124,240,1,SLATE);
            mid(128,"LEFT/RIGHT DECK   L/R PAGE   A OPEN",LIGHT);
            mid(139,"UP/DOWN PICK   SELECT NEXT GOAL",MINT);
            mid(150,"START RELAY   B BACK   THIS VISIT ONLY",GOLD);
        }
        const EwProgress *p=records+reverse;
        if(old_mode!=reverse){
            box(0,0,240,17,OCEAN);
            text(8,5,reverse?"REVERSE JOURNAL":"WATCH JOURNAL",GOLD);
            text(111,5,"FIXED",DUST);num(146,5,ewSolved(p),LIGHT);
            text(187,5,"GOLD",DUST);num(219,5,ewModeGold(p,reverse),GOLD);
        }
        int top=at/ROWS_PER_PAGE*ROWS_PER_PAGE;
        if(old_mode!=reverse||old/ROWS_PER_PAGE!=at/ROWS_PER_PAGE){
            box(6,21,228,100,INK);
            for(int i=top;i<top+ROWS_PER_PAGE&&i<WATCHES;i++)book_row(i,i==at,reverse,p);
        }else if(old!=at){
            book_row(old,0,reverse,p);book_row(at,1,reverse,p);
        }
        old=at;old_mode=reverse;
        int now=key(),pr=now&~prev;prev=now;
        if(pr&2)return -1;
        if(pr&8){relays(visit,look);prev=key();old_mode=-1;continue;}
        if(pr&1)return at+reverse*WATCHES;
        if(pr&4)at=ewModeNextGoal(p,at,reverse);
        else if(pr&192)at=(at+(pr&64?WATCHES-1:1))%WATCHES;
        else if(pr&48)reverse^=1;
        else if(pr&768){
            int group=(at/ROWS_PER_PAGE+(pr&512?PAGES-1:1))%PAGES;
            at=group*ROWS_PER_PAGE+at%ROWS_PER_PAGE;
            if(at>=WATCHES)at=WATCHES-1;
        }
    }
}

static void relay_status(const RelayRun *run,const EpiWatch *d,int state,int steps,int reverse,int hinted){
    int used=run->spent+steps,left=run->limit-used;
    int need=run->reserve+ewModeDistance(d,state,reverse,0);
    if(!need){
        text(12,105,"TURNS",DUST);num(48,105,used,LIGHT);
        par_best(105,run->par,*run->best);
        mid(116,run->route->ending,LIGHT);
        return;
    }
    const char *action=!left?"OUT OF TURNS":state==d->goal?(need>left?"STOP OVER PAR":"A NEXT STOP"):
                       hinted?"HINT  A TURN HERE":reverse?"A TURN LEFT":"A TURN RIGHT";
    text(12,105,action,GOLD);
    text(132,105,"TURNS LEFT",DUST);num(200,105,left,LIGHT);
    text(8,116,"RUN MIN",DUST);num(62,116,need,MINT);
    if(need>left)text(84,116,"TOO FEW TURNS  UP UNDO",ORANGE);
    else if(need==left)text(84,116,"NO SPARE TURNS",GOLD);
    else {text(84,116,"SPARE",DUST);num(120,116,left-need,MINT);}
}
static void draw(int page,int cursor,int z,int steps,const EwProgress *record,int reverse,int full,int hinted,const B *look,WatchView *previous,const RelayRun *run){
    const EpiWatch*d=ewDeck+page;
    int fixed=z==d->goal;
    int old_fixed=previous->state==d->goal;
    if(full){
        box(0,0,240,160,INK);
        box(0,0,240,18,RGB(10,5,10));box(0,17,240,1,ORANGE);
        portrait(214,0,1,look);
        mid(27,labels[page].title,LIGHT);
        box(0,126,240,1,SLATE);
        if(run){
            text(8,5,run->route->name,GOLD);
            text(132,5,"STOP",DUST);num(170,5,run->stop+1,LIGHT);text(182,5,"/",LIGHT);num(188,5,STOPS,LIGHT);
            for(int i=0;i<STOPS;i++)box(10+74*i,20,72,2,i<run->stop?MINT:i==run->stop?GOLD:SLATE);
            mid(140,"SELECT LOOK   DOWN RESTART RELAY",DUST);
        }else{
            text(8,5,reverse?"THE REVERSE WATCH":page<CHAPTERS?"THE GOLD WATCH":"THE APPOINTMENTS",GOLD);
            text(144,5,"L/R",DUST);num(170,5,page+1,LIGHT);text(182,5,"/",LIGHT);num(188,5,WATCHES,LIGHT);
            for(int i=0;i<WATCHES;i++)box(10+220*i/WATCHES,20,220/WATCHES-2,2,page==i?GOLD:record->best[i]?MINT:SLATE);
            mid(129,"LEFT/RIGHT PICK   UP UNDO   DOWN RETRY",LIGHT);
            mid(140,"L/R PAGE  L+R HINT  SELECT LOOK  B BACK",DUST);
            mid(151,page<CHAPTERS?"R+DOWN APPOINTMENTS   L+DOWN JOURNAL":"R+DOWN CHAPTERS   L+DOWN JOURNAL",MINT);
        }
    }
    if(full||fixed!=old_fixed){
        if(!full)box(0,38,240,7,INK);
        int finish=run&&run->stop==STOPS-1&&fixed;
        const char *message=finish?(run->spent+steps==run->par?"RELAY GOLD":"RELAY CLEAR"):
                            fixed?"RIGHT ON TIME":d->goal?"MATCH EACH HAND TO ITS MINT MARK":"POINT EVERY HAND UP";
        int blocked=run&&fixed&&run->limit-run->spent-steps<run->reserve;
        mid(38,blocked?"BEHIND SCHEDULE":message,blocked?ORANGE:fixed?MINT:DUST);
        if(run){
            box(10+74*run->stop,20,72,2,fixed?MINT:GOLD);
            if(!full){box(0,129,240,7,INK);box(0,151,240,7,INK);}
            mid(129,fixed?"UP UNDO LAST TURN":"LEFT/RIGHT PICK   UP UNDO   L+R HINT",LIGHT);
            mid(151,finish?"A OR B ROUTES":"B ROUTES",MINT);
        }
    }
    wheels(d,cursor,z,full,previous,0);
    int score_changed=full||previous->state!=z;
    int cue_changed=score_changed||previous->hinted!=hinted;
    *previous=(WatchView){z,cursor,hinted,0};
    if(!cue_changed)return;
    if(!full){
        if(score_changed)box(0,103,240,20,INK);
        else box(12,105,108,7,INK);
    }
    if(run){relay_status(run,d,z,steps,reverse,hinted);return;}
    int par=ewModePar(d,reverse);
    if(!fixed){
        text(12,105,steps==TURN_LIMIT?"OUT OF TURNS":hinted?"HINT  A TURN HERE":reverse?"A REWINDS DIALS":"A TURNS GOLD DIALS",GOLD);
        if(!score_changed)return;
        text(135,105,"TURNS",DUST);num(170,105,steps,LIGHT);
        text(194,105,"PAR",DUST);num(217,105,par,MINT);
        if(page>=CHAPTERS)minimum_status(ewModeDistance(d,z,reverse,0),steps,par);
        else mid(116,steps==TURN_LIMIT?"TURN LIMIT   UP UNDO OR DOWN RETRY":
            steps>par?"OVER PAR   DOWN TO TRY AGAIN":reverse?"EACH TURN MOVES ONE QUARTER LEFT":"EACH TURN MOVES ONE QUARTER RIGHT",DUST);
    }else{
        mid(103,labels[page].note,LIGHT);
        mid(115,steps==par?"PERFECT   A NEXT   DOWN RETRY":"FIXED   A NEXT   DOWN RETRY",GOLD);
        box(10+220*page/WATCHES,20,220/WATCHES-2,2,MINT);
    }
}
/* The notebook owns this subgame. Its stack and records are independent
   of the board suspended underneath it, including a pending winning undo. */
static void relay_play(RelayRun *run,B *look){
    B history[TURN_LIMIT];
    WatchView previous={-1,0,0,0};
    int prev=key(),shoulders=0;
    for(;;){
        int board=run->route->board[run->stop],page=relay_page(board),reverse=board<0;
        const EpiWatch *d=ewDeck+page;
        run->reserve-=ewModePar(d,reverse);
        int z=d->start,cursor=0,steps=0,hinted=0,full=1,dirty=1;
        for(;;){
            vsync();
            if(dirty){
                draw(page,cursor,z,steps,0,reverse,full,hinted,look,&previous,run);
                dirty=full=0;
            }
            int now=key(),pr=now&~prev;prev=now;
            if(pr&2)return;
            if(pr&4){fitting(look);prev=key();shoulders=0;full=dirty=1;continue;}
            shoulders|=pr&768;
            if(now&768)continue;
            int hint=shoulders==768;shoulders=0;
            int left=run->limit-run->spent-steps;
            if(hint){
                if(z!=d->goal&&left){
                    ewModeDistance(d,z,reverse,&cursor);
                    hinted=dirty=1;
                }
                continue;
            }
            if(pr&128){
                run->stop=run->spent=0;run->reserve=run->par;
                break;
            }
            if((pr&64)&&steps)z=history[--steps];
            else if(z!=d->goal&&(pr&48))cursor=(cursor+(pr&16?1:d->n-1))%d->n;
            else if((pr&1)&&z==d->goal){
                if(run->stop==STOPS-1)return;
                /* The player must be able to finish from the next stop.
                   Keep undo available until they commit a viable split. */
                if(left<run->reserve)continue;
                run->spent+=steps;run->stop++;
                break;
            }else if((pr&1)&&left){
                history[steps++]=z;
                z=ewModeTurn(z,d->mask[cursor],reverse);
                int used=run->spent+steps;
                if(z==d->goal&&run->stop==STOPS-1&&(!*run->best||used<*run->best))*run->best=used;
                sfx(z==d->goal?12:9);
            }else continue;
            hinted=0;dirty=1;
        }
    }
}
static void relays(RelayVisit *visit,B *look){
    int prev=key(),dirty=1,par=0;
    for(;;){
        int at=visit->selected;
        const Relay *route=routes+at;
        vsync();
        if(dirty){
            box(0,0,240,160,INK);
            box(0,0,240,18,OCEAN);box(0,17,240,1,ORANGE);
            text(8,5,"WATCH RELAY",GOLD);
            text(141,5,"ROUTE",DUST);num(182,5,at+1,LIGHT);text(194,5,"/",DUST);num(200,5,ROUTES,LIGHT);
            mid(24,route->name,GOLD);
            par=0;
            for(int i=0;i<STOPS;i++){
                int board=route->board[i],page=relay_page(board);
                int y=40+19*i,value=ewModePar(ewDeck+page,board<0);
                par+=value;
                box(7,y-4,226,16,OCEAN);
                text(12,y,board<0?"LEFT":"RIGHT",board<0?MINT:GOLD);
                text(50,y,labels[page].title,LIGHT);
                num(216,y,value,DUST);
            }
            text(11,100,"LIMIT",DUST);num(47,100,par+route->spare,LIGHT);
            par_best(100,par,visit->best[at]);
            mid(115,"ALL THREE STOPS SHARE THE TURN LIMIT",LIGHT);
            box(0,126,240,1,SLATE);
            mid(130,"LEFT/RIGHT ROUTE   A PLAY   B JOURNAL",MINT);
            mid(145,"UP/DOWN LOCKSTEP    BEST THIS VISIT",GOLD);
            dirty=0;
        }
        int now=key(),pr=now&~prev;prev=now;
        if(pr&2)return;
        if(pr&1){
            RelayRun run={route,&visit->best[at],0,par,par+route->spare,0,par};
            relay_play(&run,look);
            prev=key();
        }else if(pr&192){
            if(lock_menu(&visit->lock,look))return;
            prev=key();
        }else if(pr&48)visit->selected=(at+((pr&16)?1:ROUTES-1))%ROUTES;
        else continue;
        dirty=1;
    }
}
static void play(int page,int open_book){
    /* Every legal turn fits in this small, bounded session history. */
    B history[TURN_LIMIT],look[ROWS];
    resident(look);
    RelayVisit visit;
    visit.selected=visit.lock.selected=0;
    for(int i=0;i<ROUTES;i++)visit.best[i]=0;
    for(int i=0;i<LOCK_BOARDS;i++)visit.lock.best[i]=0;
    EwProgress records[2];
    for(int mode=0;mode<2;mode++)for(int i=0;i<WATCHES;i++)records[mode].best[i]=0;
    int reverse=0;
    int cursor=0,steps=0,have=0,prev=key(),full=1,dirty=1;
    int shoulders=0,hinted=0,jump=0,other_set=CHAPTERS;
    WatchView previous={-1,0,0,0};
    int z=ewDeck[page].start;
    for(;;){
        if(open_book){
            int choice=notebook(records,page,reverse,&visit,look);
            prev=key();open_book=0;
            if(choice>=0&&choice!=page+reverse*WATCHES){
                int next=choice%WATCHES;
                if((next<CHAPTERS)!=(page<CHAPTERS))other_set=page;
                page=next;reverse=choice/WATCHES;
                z=ewDeck[page].start;cursor=steps=have=hinted=0;
            }
            full=dirty=1;
        }
        vsync();
        if(dirty){draw(page,cursor,z,steps,&records[reverse],reverse,full,hinted,look,&previous,0);dirty=full=0;}
        int now=key(),pr=now&~prev;prev=now;
        if(pr&(2|8)){
            while(key()&(2|8|256|512))vsync();
            return;
        }
        if(pr&4){fitting(look);prev=key();shoulders=jump=0;full=dirty=1;continue;}
        const EpiWatch*d=ewDeck+page;
        /* Wait for both shoulders to lift. A staggered chord gives one hint,
           and the R already held on journal entry cannot skip its chapter. */
        shoulders|=pr&768;
        if((pr&128)&&((now&768)==256||(now&768)==512)){jump=1;shoulders|=now&768;}
        if(now&768)continue;
        int browse=shoulders;
        shoulders=0;
        if(browse==768){
            jump=0;
            if(z!=d->goal&&steps<TURN_LIMIT){
                ewModeDistance(d,z,reverse,&cursor);
                hinted=dirty=1;
            }
            continue;
        }
        if(jump&&browse==512){jump=0;open_book=1;continue;}
        if(!pr&&!browse)continue;
        if(browse||(pr&128)||(z==d->goal&&(pr&1))){
            int next=page;
            if(jump)next=other_set;
            else if(!(pr&128))next=(page+(browse==512?WATCHES-1:1))%WATCHES;
            if((next<CHAPTERS)!=(page<CHAPTERS))other_set=page;
            page=next;jump=0;
            z=ewDeck[page].start;cursor=steps=have=0;
            hinted=0;dirty=full=1;
        }else if((pr&64)&&have){
            z=history[--have];steps--;hinted=0;dirty=1;
        }else if(z!=d->goal&&(pr&48)){
            cursor=(cursor+((pr&16)?1:d->n-1))%d->n;hinted=0;dirty=1;
        }else if(z!=d->goal&&(pr&1)){
            if(steps==TURN_LIMIT)continue;
            history[have++]=z;
            z=ewModeTurn(z,d->mask[cursor],reverse);steps++;hinted=0;dirty=1;
            if(z==d->goal){ewRecord(&records[reverse],page,z,steps);sfx(12);}
            else sfx(9);
        }
    }
}
__attribute__((section(".entry")))
void watch(int x,int y,const char*line,U c,int scale){
    label(x,y,line,c,scale);
    label(179,110,"R WATCH",GOLD,1);
    label(179,120,"L+R BOOK",GOLD,1);
    /* Only sample the mapped shoulder if a shoulder is down. The journal
       keeps its usual latch for travel, give up, and return. */
    if((~*(volatile U*)0x04000130)&768){
        int held=key();
        unsigned chapter=((unsigned)line-0x09a65100u-53)/848;
        if(chapter<CHAPTERS&&(held&256))play(chapter,(held&512)!=0);
    }
}
