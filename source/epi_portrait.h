/* Original EP8 pocket portrait art, adapted from tools/pack_updates/watch.c.
 * Draws only into the native framebuffer. The visit owns the style array. */
#ifndef BORE_EPI_PORTRAIT_H
#define BORE_EPI_PORTRAIT_H
#include <stdint.h>
enum {EPH_INK=RGB(2,3,7),EPH_DUST=RGB(18,20,24),EPH_LIGHT=RGB(31,31,28),
      EPH_OCEAN=RGB(6,13,24),EPH_ORANGE=RGB(31,16,3),EPH_GOLD=RGB(31,25,6),EPH_MINT=RGB(10,30,23)};
enum {EPH_HAIR,EPH_HAT,EPH_BEARD,EPH_GLASSES,EPH_MOOD,EPH_TOP,EPH_ROWS};
static const uint8_t ephCount[EPH_ROWS]={15,6,3,7,5,6};
static const char *const ephFields[EPH_ROWS]={"HAIR","HAT","BEARD","SPECS","MOOD","TOP"};
static const char *const ephStyles[EPH_ROWS][15]={
    {"CROP","BOWL","LONG","BALD","SPIKY","AFRO","FLAT TOP","SIDE TAIL","BUN","BOB","PONYTAIL","PIGTAILS","MOHAWK","PIXIE","CURLS"},
    {"NONE","CAP","BEANIE","BAND","FEZ","HELMET"},
    {"NONE","SHORT","LONG"},
    {"NONE","ROUND","SQUARE","SHADES","CAT EYE","GOGGLES","VISOR"},
    {"SLEEPY","ALERT","HAPPY","SHOCKED","GRUMPY"},
    {"TEE","SLEEVES","TANK","HOODIE","TUXEDO","SCARF"}
};

static void ephSeed(uint8_t*v,unsigned hair,unsigned hat,unsigned beard,unsigned specs,unsigned mood,unsigned top){
 static const uint8_t moods[16]={0,1,2,3,4,2,1,1,1,2,0,4,3,2,1,3};
 const unsigned src[EPH_ROWS]={hair,hat,beard,specs,moods[mood&15u],top};
 for(int i=0;i<EPH_ROWS;i++)v[i]=src[i]<ephCount[i]?(uint8_t)src[i]:0;
}
static inline uint16_t ephTint(uint16_t a,uint16_t b){return ((a&0x7bde)+(b&0x7bde))>>1;}
static void ephPortrait(int x,int y,int s,const uint8_t *v,uint16_t skin,uint16_t hair,uint16_t coat){
    uint16_t shade=ephTint(skin,EPH_INK),glint=ephTint(hair,EPH_DUST);
    uint16_t trim=ephTint(coat,EPH_LIGHT);
    int style=v[EPH_HAIR],hat=v[EPH_HAT],mood=v[EPH_MOOD],spec=v[EPH_GLASSES],top=v[EPH_TOP];
#define P(a,b,w,h,c) rect(x+(a)*s,y+(b)*s,(w)*s,(h)*s,c)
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
            P(a,5,3,style==10?9:6,hair);P(a,4,2,1,glint);P(a,6,3,1,EPH_GOLD);
        }
    }
    P(3,14,12,3,coat);P(2,15,14,2,coat);P(6,13,6,2,shade);
    for(int i=0;i<2;i++){
        int a=i?13:2;
        if(top<3)P(a,15,3,2,top==2?skin:top==1?trim:coat);
        P(i?12:4,14,2,1,trim);
        if(top==3){P(i?12:3,12,3,3,trim);P(i?11:6,15,1,2,EPH_LIGHT);}
    }
    if(top==4){P(4,14,10,3,EPH_INK);P(7,14,4,3,EPH_LIGHT);P(6,14,6,2,EPH_ORANGE);P(8,14,2,2,EPH_GOLD);}
    if(top==5){P(4,13,10,2,EPH_GOLD);P(5,15,3,2,EPH_ORANGE);P(5,16,3,1,EPH_GOLD);}
    P(4,5,10,7,shade);P(3,8,12,2,skin);P(5,3,8,10,skin);P(4,5,9,6,skin);
    P(5,12,8,1,shade);P(6,13,6,1,shade);P(6,4,3,1,ephTint(skin,EPH_LIGHT));
    if(style!=3){
        int a=style==12?7:4,w=style==12?4:10;
        P(a,3,w,2,hair);P(a+1,2,w-2,2,hair);P(a+1,3,w-2,1,glint);
        if(style!=12){P(4,5,1,3,hair);P(13,5,1,2,hair);}
        if(style==1||style==9)P(4,5,10,1,hair);
        else if(style==4)for(int i=4;i<=12;i+=3){P(i,1,2,3,hair);P(i+1,0,1,1,glint);}
        else if(style==6){P(4,1,10,4,hair);P(4,1,10,1,glint);}
        else if(style==8){P(7,0,5,3,hair);P(8,0,3,1,glint);P(7,2,5,1,EPH_GOLD);}
        else if(style==12){P(8,0,2,6,hair);P(8,0,1,4,glint);}
        else if(style==13){P(3,4,7,2,hair);P(4,4,3,1,glint);}
        else {P(6,5,2,1,hair);P(9,5,1,1,hair);}
    }
    if(hat){
        if(hat==1){P(4,2,10,3,coat);P(6,1,6,1,trim);P(5,4,12,1,EPH_GOLD);P(10,2,2,2,EPH_LIGHT);}
        if(hat==2){P(4,2,10,2,coat);P(5,1,8,1,trim);P(8,0,2,2,EPH_GOLD);P(3,4,12,2,trim);}
        if(hat==3){P(3,4,12,2,EPH_ORANGE);P(3,4,12,1,EPH_GOLD);P(1,5,3,2,EPH_ORANGE);}
        if(hat==4){P(5,1,8,3,EPH_ORANGE);P(6,0,6,1,EPH_ORANGE);P(9,0,6,1,EPH_GOLD);P(14,1,1,3,EPH_GOLD);}
        if(hat==5){P(3,3,12,2,EPH_DUST);P(4,2,10,1,EPH_DUST);P(6,1,6,1,EPH_LIGHT);P(8,2,3,3,EPH_GOLD);P(9,3,1,1,EPH_LIGHT);}
    }
    if(v[EPH_BEARD]){P(4,10,10,2,hair);P(5,12,8,2,hair);P(6,13,6,v[EPH_BEARD]==2?3:1,hair);P(6,13,2,1,glint);}
    for(int i=0;i<2;i++){
        int a=i?10:5;
        P(a+1,7,1,2,EPH_INK);
        if(mood==0||mood==2){P(a,7,3,2,skin);P(a,8,3,1,EPH_INK);if(mood==2)P(a+1,7,1,1,EPH_INK);}
        if(mood==3){P(a,7,3,2,EPH_LIGHT);P(a+1,7,1,2,EPH_INK);}
        if(mood==4){P(a,6,3,1,EPH_INK);P(a+(i?0:2),7,1,1,EPH_INK);}
        if(spec){
            uint16_t rim=spec==5?EPH_GOLD:spec==6?EPH_MINT:EPH_INK;
            P(a-1,6,5,4,rim);P(8,7,2,1,rim);
            if(spec==1||spec==2||spec==4){P(a,7,3,2,EPH_LIGHT);P(a+1,7,1,2,EPH_INK);}
            if(spec==1){P(a-1,6,1,1,skin);P(a+3,6,1,1,skin);P(a-1,9,1,1,skin);P(a+3,9,1,1,skin);}
            if(spec==4)P(i?13:3,5,2,2,EPH_INK);
            if(spec>=5)P(a,7,3,2,EPH_OCEAN);
            if(spec==3||spec>=5)P(a,7,1,1,EPH_LIGHT);
        }
    }
    if(spec==6){P(7,6,4,4,EPH_MINT);P(6,7,6,2,EPH_OCEAN);P(9,7,2,1,EPH_LIGHT);}
    P(7,11,4,1,EPH_INK);
    if(mood==2){P(7,11,4,1,EPH_LIGHT);P(6,10,1,1,EPH_INK);P(11,10,1,1,EPH_INK);}
    if(mood==3){P(7,11,4,1,skin);P(8,10,2,3,EPH_INK);}
    if(mood==4){P(6,12,1,1,EPH_INK);P(11,12,1,1,EPH_INK);}
#undef P
}

#endif
