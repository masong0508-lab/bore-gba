/* Seven-game edition, linked inside the December 9 EP7 window.
   Use the original display cache, its alignment padding and the framebuffer.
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

#ifdef BORE_LINKED_GOTCHI
extern const u8 *goNativePet(void),*goNativeOwner(void);
extern u32 *goNativeDots(void);
extern u8 *goNativeValid(void);
extern u16 *goNativeCostume(void);
extern void goNativeRect(int,int,int,int,u16),goNativeText(int,int,const char*,u16,int);
extern void goNativeIcons(int),goNativeLcd(int),goNativeBanner(const char*,int,int);
extern u16 goNativeKeys(void);
extern void goNativeWait(void),goNativePresent(void),goNativeSound(int);
extern void goNativeOriginal(int,int),goNativeResetBanner(void);
extern unsigned goNativeRandom(void);
#define pet (goNativePet())
#define owner (goNativeOwner())
#define dots (goNativeDots())
#define valid (*goNativeValid())
#define costume (*goNativeCostume())
#define original goNativeOriginal
#define rect goNativeRect
#define text goNativeText
#define icons goNativeIcons
#define lcd goNativeLcd
#define banner goNativeBanner
#define keys goNativeKeys
#define wait goNativeWait
#define present goNativePresent
#define sfx goNativeSound
#else
#define pet ((const u8 *)0x02002038)
#define owner ((const u8 *)0x020235f0)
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
#endif

enum { A=1, SELECT=4, BACK=2|8, RIGHT=16, LEFT=32, UP=64, DOWN=128, R=256 };

/* The case is repainted only after an overlay or a menu. */
static void bevel(int x,int y,int w,int h,u16 c){
    rect(x+2,y,w-4,h,c);
    rect(x+1,y+1,w-2,h-2,c);
    rect(x,y+2,w,h-4,c);
}
/* A small portrait on the case stays with the player through every game.
   The pet itself can wear different parts without changing the owner. */
static void portrait(void){
    static const u8 shades[24]={1,2,3,4,5,5,5,1,0,1,2,2,3,3,4,4,0,1,2,5,5,5,3,0};
    static const u16 skin[]={RGB(31,27,22),RGB(31,21,14),RGB(25,16,11),
                             RGB(19,12,7),RGB(12,7,5),RGB(12,25,21)};
    static const u8 styles[15]={0,1,2,3,4,5,1,6,7,2,6,6,4,0,5};
    u16 face=skin[shades[owner[1]%24]],hair=RGB(10,5,9);
    int style=styles[owner[5]%15];
    bevel(16,18,24,23,DARK);
    bevel(18,20,20,19,RGB(11,12,22));
    if(style==2||style==6)bevel(19,23,18,15,hair);
    if(style>=6){bevel(18,21,6,6,hair);bevel(32,21,6,6,hair);}
    bevel(20,23,16,14,face);
    if(style!=3){
        rect(20,24,16,2,hair);rect(22,22,12,2,hair);
        if(!style)rect(22,26,3,2,hair);
        if(style==1)rect(20,26,16,2,hair);
        if(style==4)for(int i=22;i<36;i+=4)rect(i,20,2,3,hair);
        if(style==5){rect(20,22,16,2,hair);rect(23,20,10,2,hair);}
        if(style==7)rect(26,20,4,3,hair);
    }
    if(owner[15]){
        bevel(20,20,16,6,AQUA);
        rect(20,24,18,2,PALE);
    }
    if(owner[24])rect(20,28,16,2,DARK);
    for(int i=22;i<=30;i+=8){
        if(owner[24]){
            rect(i-1,27,6,5,DARK);
            rect(i,28,3,2,AQUA);
        }else{
            rect(i,28,4,owner[2]%3==1?1:3,PALE);
            rect(i+2,28,2,owner[2]%3==1?1:3,DARK);
        }
    }
    if(owner[17]){rect(21,32,14,4,hair);rect(24,36,8,2,hair);}
    rect(26,33,4,owner[3]%3==2?2:1,owner[17]?PALE:DARK);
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
    bevel(199,18,31,22,DARK);
    text(201,21,"SELECT",WARM,1);
    text(203,31,"LOOK",PALE,1);
    meters();
}

void shell(void){
    valid=0;
    /* A canceled activity must not leave its round banner over the pet. */
#ifdef BORE_LINKED_GOTCHI
    goNativeResetBanner();
#else
    *(u8 *)0x0203c4d8=0;
#endif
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
        if(side){
            bevel(x+9,27,10,10,RGB(14,5,13));
            bevel(x+10,28,8,8,RGB(24,17,22));
            rect(x+11,31,6,2,RGB(8,4,10));
        }else portrait();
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

/* This halfword is alignment padding between goLcdValid and goDrawn
   in the pinned build. Nothing is serialized. Reset on each goRun. */
#ifndef BORE_LINKED_GOTCHI
#define costume (*(volatile u16*)0x02001fb6)
#define original ((void(*)(int,int))0x09a20011)
#endif

void open_case(void){
    costume=0;
    shell();
}

/* Bit zero of each stamp is the leftmost dot. The pose occupies columns
   6..25 so the two guessing games have room for their direction cues. */
static void dressed(int frame,int facing,u16 kit,int demo){
    static const u16 head[6][3]={
        {0x020,0x010,0x1fc}, {0x404,0x60c,0x7fc},
        {0x208,0x104,0x1fc}, {0x000,0x1fe,0x7ff},
        {0x104,0x154,0x1fc}, {0x1fc,0x3fe,0x7ff}};
    static const u16 eyes[6][2]={
        {0x088,0x088},{0x000,0x18c},{0x1dc,0x154},
        {0x088,0x154},{0x1fc,0x0d8},{0x104,0x088}};
    static const u16 mouth[6][2]={
        {0x000,0x070},{0x088,0x070},{0x070,0x070},
        {0x020,0x050},{0x050,0x020},{0x0f8,0x088}};
    static const u16 body[6][4]={
        {0x088,0x088,0x088,0x0f8},{0x18c,0x104,0x104,0x1fc},
        {0x104,0x202,0x202,0x1fc},{0x104,0x1fc,0x088,0x0f8},
        {0x1fc,0x124,0x174,0x1fc},{0x088,0x0f8,0x104,0x1fc}};
    static const u16 feet[6][2]={
        {0x050,0x0d8},{0x088,0x38e},{0x888,0x707},
        {0x0a8,0x154},{0x104,0x38e},{0x104,0x1fc}};
    int h=kit&7,e=(kit>>3)&7,m=(kit>>6)&7,b=(kit>>9)&7,f=(kit>>12)&7;
    int flip=facing?facing<0:(frame&2)!=0, bob=frame&1;
    int x=demo?10:facing?10:8+2*((unsigned)frame/2%3);
    int n=demo?4:pet[0]==1?1:pet[0]==2?2:pet[0]==3?3:4;
    int y=5-n-bob;
    u16 mask[15];
    for(int i=0;i<3;i++)mask[i]=head[h][i];
    mask[3]=0x202;
    for(int i=0;i<2;i++){
        mask[4+i]=0x401|(eyes[e][i]<<1);
        mask[6+i]=0x401|mouth[m][i];
    }
    mask[8]=0x3fe;
    for(int i=0;i<n;i++)mask[9+i]=body[b][i==n-1?3:i];
    mask[9]|=bob?0x606:0x003;
    mask[9+n]=feet[f][0];
    mask[10+n]=feet[f][1];
    for(int i=0;i<16;i++)dots[i]=0;
    for(int i=0;i<11+n;i++){
        for(int k=0;k<12;k++)if(mask[i]>>k&1)
            dots[y+i]|=1u<<(x+(flip?11-k:k));
    }
    if(demo)return;
    static const u8 signs[3][5]={{2,4,7,15,0},{14,21,31,14,10},{7,4,2,1,7}};
    for(int i=0;i<pet[8]&&i<4;i++)
        for(int j=0;j<4;j++)dots[12-5*(i>>1)+j]|=(u32)signs[0][j]<<(28-4*(i&1));
    if(pet[9]&1)for(int j=0;j<5;j++)dots[1+j]|=signs[1][j]<<1;
    if(pet[9]&2)for(int j=0;j<5;j++)dots[1+j]|=signs[2][j]<<24;
}
void pet_scene(int frame,int facing){
    u16 kit=costume;
    if(!(kit&0x8000) || pet[0]==0 || !(pet[9]&32) || (pet[9]&6)==6)
        original(frame,facing);
    else dressed(frame,facing,kit,0);
}
static void parts(u16 kit,int row){
    static const char *const labels[]={"HEAD","EYES","MOUTH","BODY","FEET"};
    static const char *const names[5][6]={
        {"CURL","CAT","FEELERS","CAP","CROWN","BOB"},
        {"BRIGHT","SLEEPY","SPECS","HAPPY","SHADES","FIERCE"},
        {"LINE","GRIN","GASP","POUT","BEAK","FANGS"},
        {"SLIM","SQUARE","ROUND","VEST","ROBOT","BELL"},
        {"TINY","BOOTS","SKATES","TENTACLES","WIDE","WHEEL"}};
    rect(0,0,240,160,DARK);
    text(10,9,"POCKET PARTS",AQUA,2);
    bevel(9,35,89,87,ROSE);
    bevel(11,37,85,83,RGB(17,26,21));
    dressed(0,1,kit,1);
    for(int y=0;y<16;y++)for(int x=8;x<24;x++)
        rect(14+(x-8)*5,39+y*5,4,4,(dots[y]>>x)&1?DARK:RGB(20,28,23));
    for(int i=0;i<5;i++){
        int y=40+17*i;
        if(row==i)bevel(103,y-4,130,15,RGB(9,11,18));
        text(108,y,labels[i],i==row?AQUA:PALE,1);
        text(152,y,names[i][kit>>(3*i)&7],i==row?WARM:PALE,1);
    }
    text(12,129,"A WEAR    B CANCEL    SELECT REMOVE",WARM,1);
    text(12,143,"AFTER HATCH    THIS VISIT ONLY",PALE,1);
}
/* Intercept SELECT only in the care loop. The game menus, stats screens,
   movement games and original action handling retain their key reader. */
int care_keys(void){
    int prev=keys();
    if(!(prev&4))return prev;
    int row=0,dirty=1;
    u16 kit=costume;
    if(!kit){
        static const u8 hair[15]={0,5,5,0,4,5,3,1,1,5,0,1,4,0,0};
        kit=(owner[15]?3:hair[owner[5]%15])|((owner[24]?2:owner[2]%6)<<3)|
            ((owner[3]%6)<<6)|((owner[0]%6)<<9)|((owner[20]%6)<<12);
    }
    for(;;){
        if(dirty){parts(kit,row);present();dirty=0;}else wait();
        int now=keys(),pr=now&~prev;
        prev=now;
        if(pr&(A|BACK|4)){
            if(pr&A)costume=kit|0x8000;
            else if(pr&4)costume=0;
            break;
        }
        if(pr&(UP|DOWN))row=(row+((pr&UP)?4:1))%5;
        else if(pr&(LEFT|RIGHT)){
            int shift=row*3;
            int part=(((kit>>shift)&7)+(pr&LEFT?5:1))%6;
            kit=(kit&~(7<<shift))|(part<<shift);
        }else continue;
        dirty=1;
        sfx(9);
    }
    while(keys())wait();
    shell();
    /* Left and Right together repaint without moving the icon cursor. */
    return LEFT|RIGHT;
}

static void clear(void){for(int i=0;i<16;i++)dots[i]=0;}
static int pause_frames(int frames){
    for(int i=0;i<frames;i++){wait();if(keys()&BACK)return 0;}
    return 1;
}
/* Preserve immediate taps. A sustained single direction starts repeating
   after 14 polls, then every five. A key held on entry needs a fresh edge. */
static int grid_direction(int k,int previous,int *delay){
    const int pad=LEFT|RIGHT|UP|DOWN;
    int held=k&pad,pressed=held&~previous;
    if(pressed){*delay=14;return pressed;}
    if(!held || (held&(held-1))){*delay=0;return 0;}
    if(*delay && --*delay==0){*delay=5;return held;}
    return 0;
}

static void counter(int steps,int firefly){
    char b[9];
    for(int i=0;i<9;i++)b[i]=(firefly?"00 FLIPS":"00 STEPS")[i];
    b[0]+=(steps/10);b[1]+=(steps%10);
    rect(48,121,144,18,FRAME);
    text(54,122,b,steps<=(firefly?2:4)?ROSE:AQUA,1);
    if(firefly){
        text(112,122,"R HINT",PALE,1);
        text(148,122,"B EXIT",WARM,1);
    }else{
        text(112,122,"SEL UNDO",PALE,1);
        text(54,132,"A RESET",WARM,1);
        text(148,132,"B EXIT",PALE,1);
    }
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
    lcd(0);counter(steps,0);present();
}
static int trail(int r){
    const Trail *m=levels+r;
    int pos=m->start,steps=m->limit,prev=keys(),delay=0;
    /* Every valid step spends one move; at most 24 can be recorded.
       Store the previous cell and the fruit flag, not whole LCD frames. */
    u8 history[24];
    int used=0;
    u32 left=m->berries;
    board(m,pos,left,steps);
    for(;;){
        int k=keys(),edge=k&~prev;
        int dir=grid_direction(k,prev,&delay);
        prev=k;
        if(k&BACK)return -1;
        if(edge&A){
            pos=m->start;left=m->berries;steps=m->limit;delay=used=0;
            sfx(9);
        }else if(edge&SELECT){
            if(!used){sfx(0);wait();continue;}
            unsigned move=history[--used];
            if(move&32)left|=1u<<pos;
            pos=move&31;
            steps++;
            delay=0;
            sfx(9);
        }else{
            int n=pos;
            if((dir&LEFT)&&(pos&7)>0)n--;
            else if((dir&RIGHT)&&(pos&7)<7)n++;
            else if((dir&UP)&&pos>=8)n-=8;
            else if((dir&DOWN)&&pos<24)n+=8;
            if(n==pos || ((m->walls>>n)&1)){
                if(edge&dir)sfx(0);
                wait();
                continue;
            }
            unsigned fruit=(left>>n)&1;
            history[used++]=(u8)(pos|(fruit<<5));
            pos=n;
            if(fruit)sfx(12);
            left&=~(1u<<n);
            steps--;
        }
        board(m,pos,left,steps);
        if(!left||!steps)return !left;
    }
}

/* Cross flips commute and cancel in pairs. Store the nine cells that
   still need an odd number of flips. Applying all their crosses to an
   all-lit board reconstructs the current lamps, even after a wrong move. */
static unsigned firefly_lights(unsigned remaining){
    unsigned left=(remaining&~0x049u)>>1;   /* skip leftmost column */
    unsigned right=(remaining&~0x124u)<<1;  /* skip rightmost column */
    return (0x1ff ^ remaining ^ left ^ right ^ (remaining>>3) ^ (remaining<<3)) & 0x1ff;
}

enum { NO_HINT=-1, RESET_HINT=-2 };
typedef struct { int cell,minimum; } FireflyHint;
static FireflyHint firefly_hint(unsigned remaining,int flips){
    /* One lookup per three-lamp row, in the same top-left order as the LCD. */
    static const u8 count[]={0,1,1,2,1,2,2,3};
    static const u8 first[]={0,0,1,0,2,0,1,0};
    unsigned top=remaining&7,middle=(remaining>>3)&7,bottom=remaining>>6;
    FireflyHint hint={NO_HINT,count[top]+count[middle]+count[bottom]};
    if(hint.minimum>flips)hint.cell=RESET_HINT;
    else if(top)hint.cell=first[top];
    else if(middle)hint.cell=3+first[middle];
    else if(bottom)hint.cell=6+first[bottom];
    return hint;
}

static void firefly_board(unsigned remaining,int cursor,int flips,const FireflyHint *hint){
    unsigned lights=firefly_lights(remaining);
    int cell=0;
    for(int y=0;y<15;y+=5){
        u32 cap=0,middle=0,bracket=0;
        for(int x=2;x<=22;x+=10,cell++,lights>>=1){
            cap|=((lights&1)?14u:4u)<<(x+1);
            middle|=((lights&1)?31u:10u)<<(x+1);
            if(cell==hint->cell){
                cap|=(1u<<(x-2))|(1u<<(x+7));
                middle|=(3u<<(x-2))|(3u<<(x+6));
            }
            if(cell==cursor)bracket=99u<<x;
        }
        dots[y]=bracket;
        dots[y+1]=cap;
        dots[y+2]=middle;
        dots[y+3]=cap;
        dots[y+4]=bracket;
    }
    dots[15]=0;
    lcd(0);
    counter(flips,1);
    if(hint->cell==NO_HINT){
        text(54,132,"SEL RESET",WARM,1);
    }else{
        char need[]={'N','E','E','D',' ',(char)('0'+hint->minimum),0};
        int retry=hint->cell==RESET_HINT;
        text(54,132,need,retry?ROSE:WARM,1);
        text(92,132,retry?"TOO FEW  SEL RESET":"A AT MARK  SEL RESET",retry?ROSE:WARM,1);
    }
    present();
}

static int firefly(int round){
    static const u16 opening_flips[]={0x010,0x101,0x10a,0x185,0x133};
    int cursor=4,flips=round+3,prev=keys(),delay=0;
    unsigned remaining=opening_flips[round];
    FireflyHint hint={NO_HINT,0};
    firefly_board(remaining,cursor,flips,&hint);
    for(;;){
        int k=keys(),edge=k&~prev,dir=grid_direction(k,prev,&delay);
        prev=k;
        if(k&BACK)return -1;
        if(edge&SELECT){
            cursor=4;
            remaining=opening_flips[round];
            hint.cell=NO_HINT;
            flips=round+3;
            delay=0;
            sfx(9);
        }else if(edge&A){
            remaining^=1u<<cursor;
            hint.cell=NO_HINT;
            --flips;
            sfx(9);
        }else if(edge&R){
            hint=firefly_hint(remaining,flips);
        }else{
            if((dir&LEFT) && cursor%3>0)--cursor;
            else if((dir&RIGHT) && cursor%3<2)++cursor;
            else if((dir&UP) && cursor>=3)cursor-=3;
            else if((dir&DOWN) && cursor<6)cursor+=3;
            else{wait();continue;}
        }
        firefly_board(remaining,cursor,flips,&hint);
        if(!remaining || !flips)return !remaining;
    }
}

#ifdef BORE_LINKED_GOTCHI
/* Same falling-star rules as the overlay's Thumb routine: five rounds,
   a 7-dot basket, six to two steering updates per row, outer lanes. */
static int star_round(int round,int center){
    static const u8 shape[5]={4,4,31,14,17};
    int basket=12;
    for(int y=0;y<10;y++){
        int updates=6-round;
        while(updates--){
            clear();
            for(int i=0;i<5;i++)dots[y+i]=(u32)shape[i]<<(center-2);
            for(int i=12;i<=14;i++)dots[i]|=0x41u<<basket;
            dots[15]=0x3eu<<basket;
            lcd(0);present();wait();wait();
            int k=keys();
            if(k&BACK)return -1;
            if(y==9&&!updates)return (unsigned)(center-basket-1)<=4;
            if((k&(LEFT|RIGHT))==LEFT&&basket>0)basket--;
            if((k&(LEFT|RIGHT))==RIGHT&&basket<25)basket++;
        }
    }
    return 0;
}
static int star_catch(void){
    int wins=0;
    for(int round=0;round<5;round++){
        unsigned lane=(goNativeRandom()>>4)&15u;
        int center=2+(int)lane+(lane>=8?12:0);
        banner("STAR CATCH  MOVE LEFT OR RIGHT",round,wins);
        int result=star_round(round,center);
        if(result<0)return -1;
        wins+=result;sfx(result?12:0);
        banner(result?"A STAR FOR BEEP!":"IT BOUNCED AWAY",round,wins);
        present();if(!pause_frames(36))return -1;
    }
    return wins;
}
#endif
int extra_play(int pick){
#ifdef BORE_LINKED_GOTCHI
    if(pick==3)return star_catch();
    if(pick<4||pick>6)return -1;
#endif
    static const char *const prompts[]={
        "MOON HOP  PRESS A TO JUMP",
        "FRUIT TRAIL  D PAD  GET ALL DIAMONDS",
        "FIREFLY FLIP  LIGHT ALL 9  A FLIPS A CROSS"
    };
    static const char *const results[][2]={
        {"MIND THE ROCK","OVER THE MOON!"},
        {"OUT OF STEPS","ALL FRUIT COLLECTED"},
        {"OUT OF FLIPS","ALL NINE AGLOW!"}
    };
    int wins=0;
    for(int r=0;r<5;r++){
        banner(prompts[pick-4],r,wins);
        int result=pick==4?hop(r):pick==5?trail(r):firefly(r);
        if(result<0)return -1;
        wins+=result;
        sfx(result?12:0);
        banner(results[pick-4][result],r,wins);
        present();
        if(!pause_frames(44))return -1;
    }
    return wins;
}
