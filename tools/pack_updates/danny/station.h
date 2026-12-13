/* A tram stop in the actual street scene. World generation mirrors and
   rotates the district, so follow the same curb as Danny's opening. */
#include "link.h"

static int last_tram_near(const Story *s){
    int x=20,y=11;
    story_world_place(&x,&y);
    int dx=(int)s->x-x,dy=(int)s->y-y;
    return dx*dx+dy*dy<=2;
}
static int last_tram_free(const Story *s){
    return !s->view && !s->paused && !s->battle && !s->ended && !s->activity &&
        !s->dialogue && !s->choosing && !s->cinema && !s->scene &&
        s->life_stage!=STORY_LIFE_FINALE && !story_brush_mode(s) &&
        !story_debug_survey(s) && story_neighborhood_panel(s)<0;
}
/* Three street recordings with a different goal from the letter.
   The boulevard is walkable in every reflected Old Quarter. */
static int pier_target(int *x,int *y){
    static const uint8_t stops[]={19,13,6};
    unsigned n=STEEL_TRANSFER->tracks;
    if(!(STEEL_TRANSFER->options&STEEL_MIX)||n>=3)return 0;
    *x=stops[n];*y=8;
    story_world_place(x,y);
    return 1;
}

#ifdef STEEL_RIDER
static void pier_tick(Story *s){
    if(!last_tram_free(s))return;
    if(STEEL_TRANSFER->arrival)STEEL_TRANSFER->arrival--;
    if(STEEL_TRANSFER->flash)STEEL_TRANSFER->flash--;
    int x,y;
    if(!pier_target(&x,&y)||s->x!=x||s->y!=y)return;
    unsigned n=++STEEL_TRANSFER->tracks;
    STEEL_TRANSFER->flash=80;
    if(n==3){
        STEEL_TRANSFER->options|=STEEL_STAMP;
        if(s->spark<STORY_STAT_MAX){s->spark++;s->dirty=1;}
    }
}
#endif

#ifdef STEEL_ISOMETRIC
static void pier_cassette(uint8_t *p,int x,int y,unsigned tick){
    int rise=(tick>>3)&7;
    hd_ellipse(p,x,y,9,4,HD_GOLD);
    hd_ellipse(p,x,y,7,3,HD_INK);
    y-=13+(rise<4?rise:7-rise);
    hd_rect(p,x-8,y-6,17,12,HD_INK);hd_rect(p,x-7,y-5,15,10,HD_GOLD);
    hd_rect(p,x-6,y-4,13,3,HD_PAPER);hd_rect(p,x-5,y,11,3,HD_BRICK_DARK);
    hd_rect(p,x-4,y,2,2,HD_PAPER);hd_rect(p,x+3,y,2,2,HD_PAPER);
}
static void pier_guest(uint8_t *p,int x,int y,unsigned tick){
    static const uint8_t coats[]={HD_REFLECT,HD_RED,HD_GOLD,HD_ROAD_COOL,HD_GLASS_LIT,HD_BRICK_LIT,HD_PAPER,HD_LEAF};
    unsigned look=STEEL_TRANSFER->passenger;
    int face=look&3,cut=(look>>2)&3,c=coats[(look>>4)&7];
    unsigned a=STEEL_TRANSFER->arrival;
    /* The last carriage pulls out behind the platform. */
    if(a>36){
        int v=(90-a)*3,tx=x-v-62,ty=y-8-v/2;
        for(int i=0;i<66;i++){
            int px=tx+i,py=ty+i/2;
            hd_rect(p,px,py-33,1,36,HD_INK);
            hd_rect(p,px,py-32,1,29,HD_RED_SHADE);
            hd_rect(p,px,py-8,1,2,HD_GOLD);
            hd_rect(p,px,py-5,1,3,HD_GLASS);
            if(i%13>2){
                hd_rect(p,px,py-28,1,16,HD_INK);
                hd_rect(p,px,py-26,1,12,HD_LAMP);
            }
        }
    }
    hd_ellipse(p,x,y,8,3,HD_SHADOW);
    hd_rect(p,x-4,y-8,9,7,HD_INK);
    hd_rect(p,x-5,y-2,4,2,HD_CHALK);hd_rect(p,x+2,y-2,4,2,HD_CHALK);
    y-=(tick/26)&1;
    hd_rect(p,x-7,y-16,15,10,HD_INK);hd_rect(p,x-6,y-15,13,8,c);
    hd_rect(p,x-5,y-24,11,11,HD_INK);hd_rect(p,x-4,y-21,9,7,HD_SKIN_LIT);
    hd_rect(p,x-2,y-20,1,2,HD_INK);hd_rect(p,x+2,y-20,1,2,HD_INK);
    if(face==1){hd_rect(p,x-5,y-20,11,2,HD_INK);hd_pixel(p,x-2,y-20,HD_CHALK);hd_pixel(p,x+2,y-20,HD_CHALK);}
    if(face==2)hd_rect(p,x-4,y-17,9,3,HD_BARK);
    if(face==3){hd_pixel(p,x-3,y-17,HD_BRICK);hd_pixel(p,x+3,y-17,HD_BRICK);}
    if(cut==0)hd_rect(p,x-1,y-13,3,3,HD_PAPER);
    if(cut==1){hd_rect(p,x-6,y-11,13,1,HD_INK);hd_rect(p,x,y-14,1,7,HD_PAPER);}
    if(cut==2)hd_rect(p,x-2,y-13,5,6,HD_GLASS);
    if(cut==3){hd_rect(p,x-6,y-13,2,6,HD_SKIN);hd_rect(p,x+5,y-13,2,6,HD_SKIN);}
    if(look&128){
        hd_rect(p,x-19,y-6,9,5,HD_COPPER);hd_rect(p,x-13,y-9,6,6,HD_GOLD);
        hd_rect(p,x-13,y-10,2,5,HD_BARK);hd_pixel(p,x-9,y-8,HD_INK);
    }
}
#endif


#ifdef STEEL_ISOMETRIC
/* Depth-sorted stop on the platform edge. Use the existing city palette. */
static void last_tram_sign(uint8_t *p,int x,int y,unsigned t){
    hd_ellipse(p,x,y,5,2,HD_SHADOW);
    hd_rect(p,x-1,y-23,3,23,HD_INK);
    hd_rect(p,x,y-22,1,21,HD_STONE_LIT);
    hd_rect(p,x-9,y-29,19,12,HD_INK);
    hd_rect(p,x-8,y-28,17,10,HD_GOLD);
    hd_rect(p,x-7,y-27,15,8,HD_RED_SHADE);
    hd_rect(p,x-4,y-26,9,2,HD_PAPER);
    hd_rect(p,x-1,y-24,3,4,HD_PAPER);
    hd_rect(p,x-2,y-32,5,3,HD_INK);
    hd_rect(p,x-1,y-32,3,2,(t&32)?HD_LAMP:HD_RED);
}
#endif
#ifdef STEEL_STREET
static void last_tram_hud(uint8_t *p,const Story *s){
    if(!last_tram_free(s))return;
    int stamped=STEEL_TRANSFER->options&STEEL_STAMP;
    int tx,ty;
    int aiming=pier_target(&tx,&ty);
    unsigned tracks=STEEL_TRANSFER->tracks;
    if(STEEL_TRANSFER->flash||STEEL_TRANSFER->arrival>12){
        const char*msg;
        if(STEEL_TRANSFER->flash)
            msg=tracks==3?"PIER MIX READY / TICKET STAMPED":
                tracks==2?"02 / THE ROOFTOP":"01 / STUDIO LIGHTS";
        else msg=aiming?"JO / WALK OVER THREE GOLD TAPES":"PIER 09 / SEE YOU BY THE T SIGN";
        int w=hd_text_width(msg,1,0);
        hd_rect(p,116-w/2,119,w+8,15,HD_INK);
        hd_rect(p,116-w/2,119,2,15,HD_GOLD);
        hd_text(p,120-w/2,123,msg,HD_PAPER,1,0);
    }
    if(aiming){
        int dx=tx-s->x,dy=ty-s->y;
        char name[]="TAPE 1/3";
        name[5]+=(char)tracks;
        hd_rect(p,3,21,73,18,HD_INK);
        hd_rect(p,3,21,2,18,HD_GOLD);
        hd_text(p,9,26,name,HD_GOLD,1,0);
        int side=dx?dx:dy;
        char cells[4]={dx?(dx>0?'E':'W'):(dy>0?'S':'N'),' ','0',0};
        if(side<0)side=-side;
        if(side>9)cells[1]='0'+side/10;
        cells[2]+=side%10;
        hd_text(p,55,26,cells,HD_PAPER,1,0);
    }
    if(last_tram_near(s)){
        hd_rect(p,96,142,144,18,HD_INK);
        hd_text(p,100,143,"SELECT  RIDE HOME",HD_LAMP,1,0);
        hd_text(p,100,152,tracks==3?"PIER MIX / COMPLETE":stamped?"JO / TICKET STAMPED":aiming?"FIND THREE TAPES":"LETTER OR CAFE SHIFT",
                stamped?HD_LEAF_LIT:HD_PAPER,1,0);
    }else{
        int x=20,y=11;
        story_world_place(&x,&y);
        int dx=x-(int)s->x,dy=y-(int)s->y;
        int ax=dx<0?-dx:dx,ay=dy<0?-dy:dy;
        /* Screen vector for the isometric camera. The number is walking
           distance in map cells, not a straight-line screen estimate. */
        int vx=dx-dy,vy=dx+dy;
        int xx=214,yy=30;
        int span=(vx<0?-vx:vx)*2+(vy<0?-vy:vy);
        int nx=16*vx/span,ny=8*vy/span;
        int c=stamped?HD_LEAF_LIT:HD_LAMP;
        hd_rect(p,189,21,48,19,HD_INK);
        hd_rect(p,189,21,2,19,c);
        hd_text(p,194,27,"T",c,1,0);
        hd_line(p,xx-nx/2,yy-ny/2,xx+nx,yy+ny,c);
        hd_rect(p,xx+nx-1,yy+ny-1,3,3,c);
        int n=ax+ay;
        char cells[3]={(char)(n<10?' ':'0'+n/10),(char)('0'+n%10),0};
        hd_text(p,224,27,cells,HD_PAPER,1,0);
    }
}
#endif
