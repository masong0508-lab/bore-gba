/* Local EP4 costume overlay. None of these values goes into a save slot.
   Retired bzHW row 12, columns 24..43 stay above the initialized triangle. */
typedef unsigned char B;
typedef unsigned short U;
typedef unsigned int W;
#define RGB(r,g,b) ((r)|((g)<<5)|((b)<<10))
#define VR ((volatile U*)0x06000000)
#define TILES ((U*)0x06014000)
#define KEY ((U(*)(void))0x080279c5)
#define VSYNC ((void(*)(void))0x08027e09)
#define SFX ((void(*)(int))0x0802f1f9)
#define USER ((void(*)(void))0x098e1e81)
#define PLAYER ((int*)0x02001e4c)
#define LOOK ((B*)0x020235f0)
#define PREVIEW ((void(*)(U*,const B*,int,int,int))0x099d2b19)
#define INK RGB(2,3,7)
#define OCEAN RGB(4,6,13)
#define SKY RGB(6,10,18)
#define SNOW RGB(31,31,31)
#define GOLD RGB(31,24,9)
#define DIM RGB(18,22,28)
#define TEAL RGB(10,30,24)
#define CORAL RGB(31,13,14)
#include "fitting_font.h"

typedef struct {B fields[12]; W active,source;} Fit;
#define WARDROBE ((Fit*)0x02001890)
#define ACTIVE 0x42524654u
_Static_assert(sizeof(Fit)==20,"EP4 wardrobe storage");
enum {MARK,PIN,HAIR,HAT,BEARD,GLASS,EYES,MOUTH,BROW,BUILD,TOP,BOTTOM};
static const B indices[12]={0,0,5,15,17,24,2,3,21,0,18,19};
static const B order[12]={HAIR,HAT,BEARD,GLASS,EYES,MOUTH,BROW,MARK,BUILD,TOP,BOTTOM,PIN};
static const B sizes[12]={5,5,15,6,3,7,16,15,9,3,4,3};
static const char* const names[12]={"MARK","PIN","HAIR","HAT","BEARD","GLASSES","EYES","MOUTH","BROWS","BUILD","TOP","BOTTOM"};
static const char*const tabs[3]={"STYLE","FACE","GEAR"};
static const char*const options[12][16]={
 {"NONE","CHEVRONS","DIAMOND","WHISKERS","MONOCLE"},
 {"NONE","CRATE","CROWN","HEART","CLOCK"},
 {"CROP","BOWL","LONG","BALD","SPIKY","AFRO","FLAT TOP","SIDE TAIL","BUN","BOB","PONYTAIL","PIGTAILS","MOHAWK","PIXIE","CURLS"},
 {"NONE","CAP","BEANIE","BAND","FEZ","HELMET"},
 {"NONE","SHORT","LONG"},
 {"NONE","ROUND","SQUARE","SHADES","CAT EYE","GOGGLES","VISOR"},
 {"SLEEPY","ROUND","HAPPY","WIDE","ANGRY","CUTE","CAT","DOT","LASHES","STAR","TIRED","SQUINT","DIZZY","ANIME","SIDE","TOON"},
 {"FLAT","SMILE","OH","GRIN","SMIRK","FROWN","TONGUE","FANGS","KITTY","LAUGH","WAVY","POUT","BUCK","WONKY","SCREAM"},
 {"NONE","THIN","THICK","ANGRY","WORRIED","UNIBROW","ARCHED","SHORT","BUSHY"},
 {"STANDARD","HEAVY","SLIM"},
 {"TEE","SLEEVES","TANK","HOODIE"},
 {"PANTS","SHORTS","SKIRT"}
};
static const char*const packs[]={"","EP5 Doin' BorverTime","EP6  BOREFORE TIME","EP7  BOREAGOTCHI","EP8  BOREPILOGUE"};
static W identity(void){
    W h=2166136261u;
    for(int i=0;i<108;i++)h=(h^LOOK[i])*16777619u;
    return h;
}
static int current(void){
    if(WARDROBE->active!=ACTIVE || WARDROBE->source!=identity())return 0;
    for(int i=0;i<12;i++)if(WARDROBE->fields[i]>=sizes[i])return 0;
    return 1;
}
static void alter(B *lk,const B *field){
    for(int i=2;i<12;i++)if(i!=BUILD)lk[indices[i]]=field[i];
}
/* Install only the chosen style for the lifetime of the match controller,
   including practice, then restore the source even if the VS card was quit.
   Build is a rendering override. Neither gender nor weight ever changes. */
static int run(int (*mode)(void)){
    if(!current()){
        WARDROBE->active=0;
        WARDROBE->fields[MARK]=WARDROBE->fields[PIN]=0;
        return mode();
    }
    B save[12];
    for(int i=2;i<12;i++)save[i]=LOOK[indices[i]];
    alter(LOOK,WARDROBE->fields);
    int result=mode();
    alter(LOOK,save);
    return result;
}
int enter_2d(void){return run((int(*)(void))0x098e226d);}
int enter_3d(void){return run((int(*)(void))0x098e7421);}
void init_fighter(void){
    USER();
    if(WARDROBE->active==ACTIVE)PLAYER[17]=WARDROBE->fields[BUILD];
}
static void box(int x,int y,int w,int h,U c){
    volatile U*p=VR+y*240+x;
    while(h--){for(int i=0;i<w;i++)p[i]=c;p+=240;}
}
static int width(const char *s){
    int w=0;while(*s)w+=glyph[(unsigned)*s++][0];return w;
}
static void text(int x,int y,const char *s,U c){
    while(*s){
        const B *g=glyph[(unsigned)*s++];
        for(int j=0;j<7;j++)for(int i=0;i<g[0];i++)
            if(g[j+1]>>i&1)VR[(y+j)*240+x+i]=c;
        x+=g[0];
    }
}
static void center(int x,int y,const char *s,U c){text(x-width(s)/2,y,s,c);}
static void preview(const B *field,int gear){
    B lk[108];for(int i=0;i<108;i++)lk[i]=LOOK[i];
    alter(lk,field);
    PREVIEW(TILES,lk,field[BUILD],field[MARK],field[PIN]);
    const U *pal=(const U*)(PLAYER+26);
    for(int y=0;y<106;y++){
        int edge=45-y/3;
        box(5,20+y,86,1,RGB(5+y/26,7+y/30,17+y/30));
        box(5,20+y,edge,1,SKY);
        if(y%8==0)box(5,20+y,86,1,RGB(6,10,19));
    }
    if(gear){
        box(12,118,72,2,INK);
        box(24,120,48,1,TEAL);
    }
    int scale=gear?1:3;
    int x0=gear?0:20,y0=gear?24:30;
    for(int y=0;y<(gear?104:35);y++)for(int x=0;x<(gear?64:28);x++){
        int u=x0+x,v=y0+y;
        int idx=(((v>>3)*8+(u>>3))*16+(v&7)*2+((u&7)>>2));
        int col=(TILES[idx]>>((u&3)*4))&15;
        if(col)box((gear?16:6)+x*scale,20+y*scale,scale,scale,pal[col]);
    }
}
static void draw(const B *field,int page,int row,int changed){
    if(changed)preview(field,page==2);
    for(int i=0;i<3;i++){
        int x=96+47*i;
        box(x,19,45,14,i==page?GOLD:SKY);
        center(x+22,23,tabs[i],i==page?INK:DIM);
    }
    for(int j=0;j<4;j++){
        int code=order[4*page+j], y=37+j*19;
        int active=j==row;
        box(96,y,139,17,active?TEAL:OCEAN);
        text(101,y+5,names[code],active?INK:DIM);
        center(191,y+5,options[code][field[code]],active?INK:SNOW);
        if(active){text(151,y+5,"<",INK);text(224,y+5,">",INK);}
    }
    box(95,114,141,13,INK);
    int f=order[page*4+row],part=(f==PIN||f==MARK)?field[f]:0;
    center(165,118,part?packs[part]:"LEFT / RIGHT  CHANGE",part?GOLD:DIM);
}
__attribute__((section(".entry")))
void edit(void){
    USER();
    B fields[12],source[12];
    int valid=current();
    for(int i=0;i<12;i++){
        int v=i==BUILD?PLAYER[17]:i<2?0:LOOK[indices[i]];
        source[i]=v>=sizes[i]?0:v;
        fields[i]=valid?WARDROBE->fields[i]:source[i];
    }
    int last=KEY(),page=0,row=0,changed=1,dirty=1,hold=0;
    VSYNC();
    box(0,0,240,160,INK);
    box(0,0,240,15,OCEAN);
    box(5,4,3,7,TEAL);
    text(13,4,"CREATE A BORE",SNOW);
    text(240-6-width("EP4   SESSION ONLY"),4,"EP4   SESSION ONLY",GOLD);
    box(4,19,88,108,SKY);
    box(0,132,240,28,OCEAN);
    box(0,132,240,1,SKY);
    text(7,137,"L/R   TABS",DIM);
    text(89,137,"UP/DOWN   PICK",DIM);
    text(7,148,"SELECT   RESET",DIM);
    text(124,148,"A   APPLY",TEAL);
    text(186,148,"B   BACK",CORAL);
    for(;;){
        if(dirty){draw(fields,page,row,changed);changed=dirty=0;}
        VSYNC();
        int now=KEY(),pr=now&~last;
        if((now&48) && now==last){if(++hold>19 && hold%6==0)pr|=now&48;}
        else hold=0;
        last=now;
        if(pr&2)break;
        if(pr&9){
            for(int i=0;i<12;i++)WARDROBE->fields[i]=fields[i];
            WARDROBE->source=identity();WARDROBE->active=ACTIVE;
            SFX(12);
            break;
        }
        if(pr&768){page=(page+(pr&256?1:2))%3;row=0;changed=1;}
        else if(pr&192)row=(row+(pr&128?1:3))&3;
        else if(pr&48){
            int f=order[page*4+row];
            int n=sizes[f];
            fields[f]=(fields[f]+(pr&16?1:n-1))%n;
            changed=1;
        }else if(pr&4){
            for(int i=0;i<12;i++)fields[i]=source[i];
            changed=1;
        }else continue;
        SFX(9);
        dirty=1;
    }
    while(KEY()&11)VSYNC();
}
