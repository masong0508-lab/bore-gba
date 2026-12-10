/* Six-game edition, linked inside the December 9 EP7 window.
   Only the original display cache, message timer and framebuffer are writable.
   Pet data is read-only. The existing PLAY handler scores completed games. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define RGB(r,g,b) ((r)|((g)<<5)|((b)<<10))
#define DARK RGB(3,4,9)
#define FRAME RGB(5,7,13)
#define AQUA RGB(8,30,25)
#define WARM RGB(31,24,7)
#define ROSE RGB(31,9,15)
#define PALE RGB(29,31,31)

#define pet ((const u8 *)0x02002038)
#define dots ((u32 *)0x02001ff8)
#define valid (*(u8 *)0x02001fb4)
#define rect ((void (*)(int,int,int,int,u16))0x03000420)
#define text ((void (*)(int,int,const char*,u16,int))0x0300072d)
#define icons ((void (*)(int))0x09a207b9)
#define lcd ((void (*)(int))0x09a20485)
#define banner ((void (*)(const char*,int,int))0x09a20a6d)
#define keys ((u16 (*)(void))0x09a21c85)
#define wait ((void (*)(void))0x09a21c39)
#define present ((void (*)(void))0x09a21cb5)
#define sfx ((void (*)(int))0x09a21cd5)

enum { A=1, BACK=2|8, RIGHT=16, LEFT=32, UP=64, DOWN=128 };

/* The case is repainted only after an overlay or a menu. */
static void bevel(int x,int y,int w,int h,u16 c){
    rect(x+2,y,w-4,h,c);
    rect(x+1,y+1,w-2,h-2,c);
    rect(x,y+2,w,h-4,c);
}
static void meters(void){
    static const u8 badges[2][8]={{12,4,54,127,127,127,62,20},
                                  {54,127,127,127,62,28,8,0}};
    for(int n=0;n<2;n++){
        int level=pet[4+n],left=n?198:14;
        u16 color=n?ROSE:AQUA;
        for(int y=0;y<8;y++)
            for(int i=0;i<7;i++)if((badges[n][y]>>i)&1)
                rect(left+7+2*i,52+2*y,2,2,color);
        for(int i=0;i<4;i++){
            int y=102-i*9;
            rect(left+5,y,18,6,i<level?color:RGB(8,10,17));
            rect(left+5,y,18,1,i<level?PALE:RGB(12,14,20));
        }
    }
    rect(62,41,116,2,FRAME);
    if(!pet[0]){
        unsigned age=pet[2];
        rect(62,41,age<20?age*116/20:116,2,WARM);
    }
}
void care_icons(int selected){
    rect(48,20,144,21,FRAME);
    rect(48,120,144,20,FRAME);
    icons(selected);
    meters();
}

void shell(void){
    valid=0;
    /* A canceled activity must not leave its round banner over the pet. */
    *(u8 *)0x0203c4d8=0;
    rect(0,0,240,160,DARK);
    /* Bevelled enamel, cooling vents, stepped shoulders and rim light. */
    for(int y=0;y<144;y++){
        int edge=y<72?y:143-y;
        int margin=edge<2?25:edge<4?19:edge<7?14:edge<10?10:edge<15?7:edge<21?5:3;
        u16 col=edge==0?DARK:(y<3?RGB(31,26,22):
                    y>139?RGB(10,4,13):RGB(30-y/14,14-y/16,18+y/35));
        rect(margin,11+y,240-margin*2,1,col);
        rect(margin,11+y,2,1,RGB(31,21,24));
        rect(238-margin,11+y,2,1,RGB(12,4,15));
    }
    for(int side=0;side<2;side++){
        int x=side?198:14;
        bevel(x,45,28,74,RGB(31,19,21));
        bevel(x,43,28,74,DARK);
        bevel(x+2,45,24,70,FRAME);
        for(int j=0;j<3;j++){
            int y=127+4*j;
            rect(x+6,y+1,16,2,RGB(31,15,20));
            rect(x+6,y,16,2,RGB(10,3,12));
        }
        bevel(x+9,27,10,10,RGB(14,5,13));
        bevel(x+10,28,8,8,RGB(24,17,22));
        rect(x+11,31,6,2,RGB(8,4,10));
    }
    bevel(45,16,150,136,RGB(31,19,21));
    bevel(45,15,150,136,DARK);
    bevel(47,17,146,132,FRAME);
    bevel(50,44,140,76,DARK);
    bevel(51,45,138,74,RGB(12,17,19));
    rect(52,46,136,72,RGB(17,26,21));
    meters();
    /* Only visible between the side meters in a game or on the stat page.
       The action icons cover this area on the regular pet screen. */
    text(76,27,"B O R E A G O T C H I",AQUA,1);
    text(82,126,"B  OR  START  EXIT",PALE,1);
}

static void clear(void){for(int i=0;i<16;i++)dots[i]=0;}
static int pause_frames(int frames){
    for(int i=0;i<frames;i++){wait();if(keys()&BACK)return 0;}
    return 1;
}
static void counter(int steps){
    char b[9];
    for(int i=0;i<9;i++)b[i]="00 STEPS"[i];
    b[0]+=(steps/10);b[1]+=(steps%10);
    rect(48,121,144,18,FRAME);
    text(54,126,b,steps<=4?ROSE:AQUA,1);
    text(112,126,"B  EXIT",PALE,1);
    text(150,126,"A  RESET",WARM,1);
}

/* Moon Hop. Each input edge starts a jump. Compute the collision on
   the same dot rows that are drawn, including the wider late hazards. */
static int hop(int round){
    static const u8 heights[]={0,2,4,6,7,8,8,7,6,4,2};
    int jump=0,prev=keys(),pace=4-round/2;
    for(int x=29;x>=0;x--){
        int h=2+round/2,wide=round>=3?3:2;
        int rise=heights[jump],base=13-rise;
        clear();
        /* Crescent, stars and a moving trail under the floor. */
        dots[0]=0x01800000;dots[1]=0x00c00000;
        dots[2]=0x00c00100;dots[3]=0x01800000;
        dots[2]|=1u<<((x+11)&31);
        dots[5]|=1u<<((x+22)&31);
        dots[14]=0xffffffffu;
        dots[15]=0x11111111u<<(x&3);
        /* The runner is five dots wide with two walking poses. */
        dots[base-4]|=14u<<3;
        dots[base-3]|=23u<<3;
        dots[base-2]|=31u<<3;
        dots[base-1]|=14u<<3;
        dots[base]|=(jump?10u:(x&1)?17u:6u)<<3;
        for(int i=0;i<h;i++)dots[13-i]|=((1u<<wide)-1)<<x;
        lcd(0);
        present();
        if(x<=7 && x+wide>3 && rise<h)return 0;
        int press=0;
        for(int i=0;i<pace;i++){
            int k=keys();
            if(k&BACK)return -1;
            if((k&~prev)&A)press=1;
            prev=k;
            wait();
        }
        if(jump){if(++jump==(int)sizeof heights)jump=0;}
        else if(press)jump=1;
    }
    return 1;
}

/* Fruit Trail. Four dots per cell. Every berry must be collected
   before running out of steps. Walls and invalid turns cost nothing. */
typedef struct { u32 walls,berries; u8 start,limit; } Trail;
static const Trail levels[5]={
    {0x44003780,0x00480008, 0,14},
    {0x6a005444,0x00080090, 9,18},
    {0x2212b200,0x01800110,19,24},
    {0x08802720,0x90000081,17,24},
    {0x10445904,0x81000091,21,24}
};
static void board(const Trail *m,int pos,u32 left,int steps){
    clear();
    for(int k=0;k<32;k++){
        int x=(k&7)*4,y=(k>>3)*4;
        /* Low nibble is the first row. Face, diamond fruit, brick. */
        u32 shape=k==pos?0x7d57u:(left>>k)&1?0x0272u:
                  (m->walls>>k)&1?0xf9ffu:0;
        for(int i=0;i<4;i++,shape>>=4)dots[y+i]|=(shape&15)<<x;
    }
    lcd(0);counter(steps);present();
}
static int trail(int r){
    const Trail *m=levels+r;
    int pos=m->start,steps=m->limit,prev=keys();
    u32 left=m->berries;
    board(m,pos,left,steps);
    for(;;){
        wait();
        int k=keys(),edge=k&~prev;
        prev=k;
        if(k&BACK)return -1;
        if(edge&A){
            pos=m->start;left=m->berries;steps=m->limit;
        }else{
            int n=pos;
            if((edge&LEFT)&&(pos&7)>0)n--;
            else if((edge&RIGHT)&&(pos&7)<7)n++;
            else if((edge&UP)&&pos>=8)n-=8;
            else if((edge&DOWN)&&pos<24)n+=8;
            if(n==pos || ((m->walls>>n)&1))continue;
            pos=n;
            if((left>>n)&1)sfx(12);
            left&=~(1u<<n);
            steps--;
        }
        board(m,pos,left,steps);
        if(!left||!steps)return !left;
    }
}

int extra_play(int pick){
    int wins=0;
    for(int r=0;r<5;r++){
        banner(pick==4?"MOON HOP  PRESS A TO JUMP":"FRUIT TRAIL  D PAD  GET ALL DIAMONDS",r,wins);
        int result=pick==4?hop(r):trail(r);
        if(result<0)return -1;
        wins+=result;
        sfx(result?12:0);
        banner(pick==4?(result?"OVER THE MOON!":"MIND THE ROCK"):(result?"ALL FRUIT COLLECTED":"OUT OF STEPS"),r,wins);
        present();
        if(!pause_frames(44))return -1;
    }
    return wins;
}
