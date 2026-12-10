#ifndef BORE_DEPTH_H
#define BORE_DEPTH_H
/* Visual-only proportions: the combat skeleton, hitboxes, and physics
   stay untouched. The 2D generator uses torso ellipsoids and arm capsules;
   its heavy/slim widths are 1.24 / 0.86 and limb thicknesses 1.28 / 0.84. */
static inline int bz_lean_radius(int joint,int radius,int body){
    static const unsigned char factor[21]={
        224,224,200,196,180,192,192,192,192,184,184,208,208,
        194,194,188,188,184,184,216,216
    };
    if((unsigned)joint>=21)return radius;
    int scale=factor[joint];
    if(joint>=2){
        if(body==1)scale=scale*280/256;
        if(body==2)scale=scale*242/256;
    }
    return (radius*scale+128)/256;
}
static inline int bz_limb_end(int joint){
    switch(joint){
    case 5: case 6: return joint+2;     /* upper arm -> elbow */
    case 9: case 10: return joint+2;   /* forearm -> hand */
    case 13: case 14: return joint+2;  /* thigh -> knee */
    case 17: case 18: return joint+2;  /* shin -> foot */
    default:return -1;
    }
}
/* The inverse affine transform stretches along (sin, cos) by 1.6,
   without widening the cross section. The same matrix samples the
   software cards and the live OBJ sprites. */
static inline void bz_limb_matrix(int s,int c,int m[4]){
    m[0]=256-(96*s*s)/65536;
    m[1]=m[2]=-(96*s*c)/65536;
    m[3]=256-(96*c*c)/65536;
}
static inline int ns_x(int cell,int depth){
    return depth?12+14*(cell%10)+4*(6-cell/10):9+(cell%10)*16;
}
static inline int ns_y(int cell,int depth){
    return depth?26+15*(cell/10):23+(cell/10)*16;
}
/* BORE 2 city block constants, adapted from bigmap.h and the exact
   road_rects/tile_class rules in src/world.c (blob 0266b421537544afd15b3115421dd4bd2c426984).
   Rectangles are evaluated as predicates rather than allocating a list. */
enum { SB_BLOCK=18, SB_LOT0=5, SB_W=54, SB_H=36, SB_PLOT=0, SB_KERB=1, SB_ROAD=2 };
static inline int sb_tile_class(int rd,int town,int rv,int x,int y){
    if((rd&1)&&y<SB_LOT0)return SB_ROAD;
    if((rd&2)&&x<SB_LOT0)return SB_ROAD;
    if((rd&4)&&x<SB_LOT0&&y<SB_LOT0)return SB_ROAD;
    if(rv==1&&x<SB_LOT0&&y>=SB_LOT0+2&&y<=SB_LOT0+8)return SB_ROAD;
    if(rv==2&&y<SB_LOT0&&x>=SB_LOT0+2&&x<=SB_LOT0+8)return SB_ROAD;
    if(town&&((y==SB_LOT0&&x>=SB_LOT0)||(x==SB_LOT0&&y>=SB_LOT0)))return SB_KERB;
    return SB_PLOT;
}
static inline int sb_stop(int x,int y){return x/SB_BLOCK+3*(y/SB_BLOCK);}
static inline int sb_door_x(int i){return (i%3)*SB_BLOCK+10;}
static inline int sb_door_y(int i){return (i/3)*SB_BLOCK+14;}
static inline int sb_walkable(int x,int y){
    if((unsigned)x>=SB_W||(unsigned)y>=SB_H)return 0;
    int a=x%SB_BLOCK,b=y%SB_BLOCK;
    return sb_stop(x,y)==3 || a<7 || a>13 || b<8 || b>13;
}
static inline int sb_near_door(int x,int y){
    for(int i=0;i<6;i++){
        int a=x-sb_door_x(i),b=y-sb_door_y(i);
        if(a*a+b*b<=4)return i;
    }
    return -1;
}
static inline int sb_move(int *x,int *y,int dx,int dy){
    if(dx*dx+dy*dy!=1||!sb_walkable(*x+dx,*y+dy))return 0;
    *x+=dx;*y+=dy;return 1;
}
#endif
