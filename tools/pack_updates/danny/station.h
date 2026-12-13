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
    if(last_tram_near(s)){
        hd_rect(p,96,142,144,18,HD_INK);
        hd_text(p,100,143,"SELECT  RIDE HOME",HD_LAMP,1,0);
        hd_text(p,100,152,stamped?"JO / TICKET STAMPED":"LETTER OR CAFE SHIFT",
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
