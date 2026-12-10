/* Bortua Fighter, GBA EP4. Pitched, target-relative cameras.
   All lengths are mm. Yaw and tilt use 256 angles per turn.
   No writable globals or additional permanent RAM. */
#include "view_core.h"
#include "bore_depth.h"
#ifdef HOST
#define HOT
#define LOAD()
#else
#define HOT __attribute__((section(".fast"), noinline))
/* Reuse the existing room/creator/cinema code overlay in BALLZ mode.
   Match ovlUse/ovlLoad in source/main.c. No IRQ or audio code lives in
   this overlay. The next scene requesting 0, 1 or 2 reloads its own code. */
extern const u32 fast_source[], fast_bytes[];
static void load(void){
    volatile u8 *const cur=(volatile u8*)0x03005d88;
    if(*cur==3)return;
    volatile u32 *const dma=(volatile u32*)0x040000d4;
    dma[0]=(u32)fast_source;dma[1]=0x03006008;
    dma[2]=0x84000000u|((u32)fast_bytes/4);
    *cur=3;
}
#define LOAD() load()
#endif
#define RGB(r,g,b) ((r)|((g)<<5)|((b)<<10))
#define FOC 202
#define CY 93
#define MIN(a,b) ((a)<(b)?(a):(b))
#define MAX(a,b) ((a)>(b)?(a):(b))
static int limit(int v,int lo,int hi){return v<lo?lo:v>hi?hi:v;}
static int ab(int x){return x>=0?x:-x;}
typedef struct {int x,z,y,t;} Spark;
#ifdef HOST
static u16 pixels[240*160];
static Bz pair[2];
static BzCam cam;
static u16 cloth[2][5][3];
static Spark spark[2];
static int shake,view;
#define screen pixels
#else
#define screen ((u16*)0x02027270)
#define pair ((Bz*)0x0203c340)
#define cam (*(BzCam*)0x0203c328)
#define cloth ((u16(*)[5][3])0x0203c2ec)
#define spark ((Spark*)0x0203c0f8)
#define shake (*(int*)0x0203c0ec)
#define view (*(int*)0x0203c0e8)
#endif
_Static_assert(sizeof(Bz)==144 && sizeof(BzCam)==24,"EP4 layout");
typedef struct {int x,z,aim,d,yaw,s,c,sp,cp,top;} Lens;
typedef struct {int x,y,z,scale;} Pt;
typedef struct {s16 x,y,z; u8 r,id;} Orb;
typedef struct {u16 sky,glow,light,sun,far,near,mat,edge,paint,glint;} Light;
static const Light lights[]={
 {RGB(4,3,12),RGB(29,9,14),RGB(31,18,8),RGB(31,28,17),RGB(13,5,14),RGB(5,4,11),RGB(6,9,17),RGB(31,16,4),RGB(11,17,24),RGB(31,26,11)},
 {RGB(1,3,10),RGB(4,14,24),RGB(6,25,27),RGB(21,31,31),RGB(4,8,16),RGB(1,4,10),RGB(3,11,16),RGB(4,21,24),RGB(7,16,22),RGB(17,31,30)},
 {RGB(3,2,11),RGB(17,6,22),RGB(31,11,21),RGB(31,23,28),RGB(10,5,18),RGB(3,3,10),RGB(10,6,18),RGB(26,7,17),RGB(16,11,22),RGB(31,20,26)},
 {RGB(5,2,6),RGB(26,6,7),RGB(31,14,3),RGB(31,26,9),RGB(11,4,8),RGB(4,2,5),RGB(12,6,8),RGB(28,8,3),RGB(18,11,9),RGB(31,22,6)}
};
static HOT u16 mix(u16 a,u16 b,int k){
    unsigned x=(a|(unsigned)a<<16)&0x03e07c1f, y=(b|(unsigned)b<<16)&0x03e07c1f;
    unsigned z=(((32-k)*x+k*y)>>5)&0x03e07c1f;
    return z|(z>>16);
}
static int ease(int a,int b,int n){
    int delta=b-a;
    return a+(delta<0?-(((-delta)+(1<<n)-1)>>n):((delta+(1<<n)-1)>>n));
}
/* Use the original yaw word for SCREEN movement. Remaining fields now
   store a single pivot, distance, tilt (Q8), and height. Interpolate
   the orbit around that pivot, never cut a chord through the fighters. */
void camera(int mode,int snap){
    LOAD();
    Bz *a=pair,*b=pair+1;
    int dx=b->x-a->x,dz=b->z-a->z,d=bzSqrt(dx*dx+dz*dz);
    int yaw=(dx||dz)?bzAng(dx,dz):cam.yaw+64;
    int elev=limit(MAX(a->y,b->y),0,800);
    int x=(a->x+b->x)/2,z=(a->z+b->z)/2;
    int dist=3540+d/4+elev*2, pitch=6, aim=975+elev/3;
    if(d>3200)dist+=(d-3200)*3/4;
    if(mode==BC_HIGH){
        /* A fixed pivot keeps the entire ring visible and stationary
           during jumps. Only its compass and outlying lights turn. */
        yaw-=54; pitch=30; aim=385; dist=8150;
        x=0; z=0;
    } else if(mode==BC_CHASE){
        /* Move sideways for the clinch. Preserve a clear line of sight
           over the nearer fighter, even as the opponent crosses over. */
        yaw-=limit(50-d/65,18,45);
        pitch=11; dist=3590+d/2+elev*2+limit(d-2000,0,4600)*2/5; aim=920+elev/3;
    } else yaw-=64;
    if(!dx&&!dz)yaw=cam.yaw;
    yaw&=255;
    if(snap){
        cam=(BzCam){yaw,x,z,dist,pitch*256,aim};
    }else{
        int delta=bzWrap(yaw-cam.yaw);
        int step=limit((ab(delta)+3)/4,0,5);
        cam.yaw=(cam.yaw+(delta<0?-step:step))&255;
        cam.x=ease(cam.x,x,2);cam.z=ease(cam.z,z,2);
        cam.h=ease(cam.h,dist,dist>cam.h?2:3);
        cam.yh=ease(cam.yh,pitch*256,3);
        cam.f=ease(cam.f,aim,3);
    }
}
static int sint(int t){
    int n=t>>8,k=t&255;
    return (fsin(n)*(256-k)+fsin(n+1)*k+128)>>8;
}
static Lens lens(int top,int both){
    int yaw=cam.yaw,x=cam.x,z=cam.z,aim=cam.f,d=cam.h,pitch=cam.yh;
    if(!top){
        yaw=(yaw+(fsin(pair[0].cnt/2)*22>>8))&255;
        if(!both){x=pair->x;z=pair->z;aim=pair->st==BS_KO?445:1020;}
        d=4300; pitch=7*256;
    }
    return (Lens){x,z,aim,d,yaw,fsin(yaw),fcos(yaw),sint(pitch),sint(pitch+64*256),top};
}
static HOT Pt project(const Lens*l,int x,int y,int z){
    int u=x-l->x,v=z-l->z;
    int tx=(u*l->c-v*l->s)>>8,tz=(u*l->s+v*l->c)>>8,ty=l->aim-y;
    int dep=l->d+((tz*l->cp+ty*l->sp)>>8);
    int sc=dep>300?(FOC*65536)/dep:0;
    int sy=(ty*l->cp-tz*l->sp)>>8;
    return (Pt){120+((tx*sc+32768)>>16),CY+((sy*sc+32768)>>16),dep,sc};
}
static inline void pixel(int x,int y,u16 c,int top){
    if((unsigned)x<240 && y>=top && y<160)screen[y*240+x]=c;
}
#ifdef HOST
static void block(int x,int y,int w,int h,u16 col){
    for(int i=y;i<y+h;i++)for(int j=x;j<x+w;j++)pixel(j,i,col,0);
}
#else
/* Use the existing IWRAM fast fill for wide spans. */
#define block ((void(*)(int,int,int,int,u16))0x03000420)
#endif
static HOT void box(int x,int y,int w,int h,u16 c,int top){
    if(y<top){h-=top-y;y=top;}
    if(h>0 && x<240 && x+w>0 && y<160)block(x,y,w,h,c);
}
static inline int scrollX(const Lens*l){
    return l->yaw*4+(l->x*l->c-l->z*l->s)/24576;
}
static HOT void sky(const Lens*l,const Light*k){
    int top=l->top, horizon=CY-FOC*l->sp/l->cp;
    int water=limit(horizon+23,top,111);
    int shift=l->yaw*4;
    int y=top;
    for(;y<water;y+=2){
        int t=limit(32-(water-y)*32/63,0,32);
        u16 c=t>=26?mix(k->glow,k->light,(t-26)*5):mix(k->sky,k->glow,t*5/4);
        block(0,y,240,MIN(2,water-y),c);
    }

    if(water<=top+1)return;
    for(int i=0;i<33;i++){
        int x=(i*71+(i*i*13)-shift)&255;
        int yy=water-41-((i*43)&31);
        pixel(x,yy,(i&3)?RGB(15,14,23):RGB(29,23,28),top);
    }
    int sun=((174-shift+32)&255)-32;
    static const u8 disk[15]={14,14,14,14,13,13,13,12,11,11,10,9,7,6,3};
    for(int i=-14;i<=14;i++){
        int hw=disk[ab(i)];
        if(i!=4&&i!=8&&i!=11)box(sun-hw,water-25+i,2*hw+1,1,
             i<0?k->sun:mix(k->sun,k->light,i*2),top);
    }
    /* Two offset silhouettes. Spacing and windows are anchored to the
       world instead of resampling a random skyline on each turn. */
    int scroll=scrollX(l);
    for(int i=0;i<17;i++){
        int n=(i+(scroll>>4))&63, x=i*16-(scroll&15);
        unsigned seed=(unsigned)n*2654435761u;
        int h=12+((seed>>16)&15);
        box(x,water-h,16,h,k->far,top);
        box(x+3,water-h-4,8,4,k->far,top);
    }
    for(int i=0;i<16;i++){
        int n=(i+(scroll>>4))&63,x=i*16-(scroll&15);
        unsigned seed=(unsigned)n*0x751ff3b5u;
        int h=6+((seed>>25)&15),yy=water-h;
        box(x,yy,16,h,k->near,top);
        if((n&3)==0){
            box(x+4,yy-7,2,7,k->near,top);
            pixel(x+4,yy-8,k->sun,top);
        }
        for(int j=2;j<h-1;j+=4){
            int dx=x+2+((seed>>j)&3);
            if((seed>>j)&8){pixel(dx,yy+j,k->light,top);pixel(dx+1,yy+j,k->light,top);}
            pixel(x+9,yy+j,k->glow,top);
        }

    }

}
#include "view_tables.h"
/* Perspective floor. Intersect a view ray with the ground once per row.
   The whole projected circle then becomes two symmetric limits around
   its projected axis. The high angle uses every row for the narrow rim. */
static int extent(int radius,int dz2,int sc){
    int v=radius*radius-dz2;
    return v>0?(roots[v>>12]*sc+32768)>>16:0;
}
static HOT void mat(const Lens*l,const Light*k){
    int middle=(l->z*l->s-l->x*l->c)>>8;
    int depth=-(l->x*l->s+l->z*l->c)>>8;
    int ht=l->d*l->sp+l->aim*256;
    int inv=(1<<28)/ht;
    int step=l->sp>110?1:2;
    int z0=l->d*256+l->aim*l->sp;
    int u0=l->aim*l->cp*FOC;
    int lo=limit(CY-FOC*l->sp/l->cp+23,l->top,111);
    u16 water=k->far;
    for(int y=lo;y<160;y+=step){
        int offset=y-CY,den=FOC*l->sp+l->cp*offset;
        if(!((y-lo)&7))water=mix(k->near,RGB(1,2,6),MIN((y-lo)/3,32));
        int h=MIN(160-y,step);
        if(den<=0){block(0,y,240,h,water);continue;}
        int dz=(u0-offset*z0)/den-depth;
        if(ab(dz)>=2740){block(0,y,240,h,water);continue;}
        int sc=(den*inv+2048)>>12;
        int axis=120+((middle*sc+32768)>>16),sq=dz*dz;
        int outer=extent(2740,sq,sc),inner=extent(2600,sq,sc);
        int a=axis-outer,b=axis+outer,u=axis-inner,v=axis+inner;
        if(b<=0||a>=240){block(0,y,240,h,water);continue;}
        if(a>0)block(0,y,a,h,water);
        if(b<240)block(b,y,240-b,h,water);
        if(a<240 && u>0)block(a,y,u-a,h,k->edge);
        if(b>0 && v<240)block(v,y,b-v,h,k->edge);
        if(!inner)continue;
        int lum=limit(10-(dz>>8),0,21);
        u16 shade=mix(k->mat,k->paint,lum);
        block(u,y,v-u,h,shade);
        for(int i=0;i<h;i++){
            pixel(u,y+i,k->glint,l->top);
            pixel(v,y+i,k->glint,l->top);
        }
        if(sq<1420*1420){
            int r=extent(1420,sq,sc);
            for(int i=0;i<h;i++){
                pixel(axis-r,y+i,k->paint,l->top);
                pixel(axis+r,y+i,k->paint,l->top);
            }
        }
    }
}
/* Stage engraving in world space. All marks turn with the platform. */
static HOT void stroke(Pt a,Pt b,u16 col,int top){
    if(!a.scale||!b.scale)return;
    int dx=b.x-a.x,dy=b.y-a.y,n=MAX(ab(dx),ab(dy));
    if(n==0||n>480||(a.y>=160&&b.y>=160)||(a.x<0&&b.x<0)||(a.x>=240&&b.x>=240))return;
    int x=a.x*256+128,y=a.y*256+128,ix=dx*256/n,iy=dy*256/n;
    for(int j=0;j<=n;j++,x+=ix,y+=iy)pixel(x>>8,y>>8,col,top);
}
static Pt radial(const Lens*l,int t,int r){
    return project(l,fsin(t)*r>>8,0,fcos(t)*r>>8);
}
/* Reflect the ring lamps in the dark water beyond the platform.
   In High view the light posts and crossbeams give the orbit a stable
   reference even when there is no skyline on screen. */
static HOT void lamps(const Lens*l,const Light*k){
    if(l->sp<134)return;
    Pt a=radial(l,0,3860);
    u16 rail=mix(k->near,k->paint,11);
    for(int t=16;t<=256;t+=16){
        Pt b=radial(l,t,3860);
        stroke(a,b,rail,l->top);a=b;
        if(!b.scale||b.y<l->top-7||b.y>=163||b.x<-4||b.x>243)continue;
        int x=b.x,y=b.y;
        box(x-3,y-2,7,5,k->near,l->top);
        box(x-2,y-2,5,3,k->edge,l->top);
        box(x-1,y-2,3,2,k->sun,l->top);
        box(x-2,y+4,4,1,k->glow,l->top);
        pixel(x-1,y+6,k->light,l->top);
        pixel(x+1,y+9,k->glow,l->top);
    }
}
static HOT void markings(const Lens*l,const Light*k){
    lamps(l,k);
    Pt prev=radial(l,0,810);
    for(int i=0;i<16;i++){
        int t=i*16;
        Pt b=radial(l,t+16,(i&1)?810:340);
        stroke(prev,b,(i&2)?k->paint:k->glint,l->top);
        prev=b;
        Pt p=radial(l,t,2580);
        if(p.scale&&p.y>=l->top-8&&p.y<171&&p.x>=-16&&p.x<256){
            stroke(p,radial(l,t,(i&3)?2350:1790),(i&3)?k->paint:k->glint,l->top);
        }
    }
}
static HOT void shadow(const Lens*l,const Bz*f){
    if(f->fall)return;
    Pt p=project(l,f->x,0,f->z);
    if(!p.scale)return;
    int r=limit((p.scale*(525-MIN(290,f->y/3)))>>16,3,41);
    int h=limit((r*(l->d*l->sp+l->aim*256)/p.z)>>8,2,20);
    for(int i=-h;i<=h;i++){
        int w=r*roots[1024-i*i*1024/(h*h)]>>11;
        box(p.x-w,p.y+i,2*w+1,1,RGB(2,2,6),l->top);
    }
}
static HOT void orb(int x,int y,int r,const u16*pal,int top,int hair){
    if(x+r<0||x-r>=240||y+r<top||y-r>=160)return;
    int v=MAX(top-y,-r),last=MIN(r,159-y);
    int row=starts[r]+v+r;
    for(;v<=last;v++,row++){
        if(hair && v>-(r/4))break;
        int hw=halfspan[row],lo=MAX(0,x-hw),hi=MIN(240,x+hw+1);
        if(hi<=lo)continue;
        const u8 *in=lightmap+offsets[row]+(lo-x+hw);
        u16 *out=screen+(y+v)*240+lo;
        int n=hi-lo;
        for(;n>=4;n-=4){
            out[0]=pal[in[0]>>1];out[1]=pal[in[1]>>1];
            out[2]=pal[in[2]>>1];out[3]=pal[in[3]>>1];
            out+=4;in+=4;
        }
        while(n--)*out++=pal[*in++>>1];
    }
}
/* Software intro/result counterpart of the live affine limb. */
static void limb_card(int x,int y,int r,int bin,const u16 *pal,int top){
    int mat[4];bz_limb_matrix(fsin(bin*16),fcos(bin*16),mat);
    int span=r*2;
    for(int v=MAX(-span,top-y);v<=MIN(span,159-y);v++){
        for(int u=MAX(-span,-x);u<=MIN(span,239-x);u++){
            int a=(mat[0]*u+mat[1]*v+128)>>8;
            int b=(mat[2]*u+mat[3]*v+128)>>8;
            if(ab(b)>r)continue;
            int row=starts[r]+r+b,hw=halfspan[row];
            if(ab(a)>hw)continue;
            screen[(y+v)*240+x+u]=pal[lightmap[offsets[row]+a+hw]>>1];
        }
    }
}
static HOT void material(u16 *p,u16 c,u16 light){
    p[0]=mix(RGB(1,1,4),c,6);p[1]=mix(RGB(2,2,6),c,13);
    p[2]=mix(RGB(4,3,9),c,20);p[3]=mix(RGB(6,6,11),c,25);
    p[4]=c;p[5]=mix(c,RGB(31,31,31),6);
    p[6]=mix(c,light,20);p[7]=mix(c,RGB(31,31,31),21);
}
/* Two shaded 32x32 decals per fighter. The same little local-space
   model is projected for the live OBJ path and the software cards.
   Coordinates are in tenths of a joint radius. +Z is the nose. */
enum { HERO,AKIRA,PAI,LAU,WOLF,JEFFRY,KAGE,SARAH,JACKY,BORAL };
#ifdef HOST
static u8 look[108],badges[2];
static u32 stamp[128];
#else
#define badges ((const u8*)0x02001890)
#define look ((const u8*)0x020235f0)
#define stamp ((u32*)0x020018b0)  /* after the practice byte in bzHW */
#endif
static int identity(void){
    for(int i=0;i<9;i++)if(pair[1].pw==roster[i])return i+1;
    return AKIRA;
}
typedef struct {int r,a,b,c,d,e,f;} Axes;
typedef struct {int x,y;} Dot;
#define SMALL __attribute__((optimize("Os"),noinline))
static inline __attribute__((always_inline)) Dot xyz(const Axes*m,int x,int y,int z){
    Dot p={16+((m->a*x+m->b*y+m->c*z+2048)>>12),
           16+((m->d*x+m->e*y+m->f*z+2048)>>12)};
    return p;
}
static HOT void dab(int x,int y,int r,int ink){
    if(!r){
        if((unsigned)(x|y)<32){
            u32 *q=stamp+(y>>3)*32+(x>>3)*8+(y&7);
            int sh=(x&7)*4;
            *q=(*q&~(15u<<sh))|((u32)ink<<sh);
        }
        return;
    }
    for(int v=-r;v<=r;v++){
        if((unsigned)(y+v)>=32)continue;
        int hw=halfspan[starts[r]+r+v];
        u32 *q=stamp+((y+v)>>3)*32+((y+v)&7);
        int l=MAX(0,x-hw),h=MIN(x+hw,31);
        while(l<=h){
            int k=MIN(h,l|7);
            u32 mask=(~0u<<((l&7)*4))&(~0u>>((7-(k&7))*4));
            u32 *p=q+((l>>3)*8);
            *p=(*p&~mask)|((ink*0x11111111u)&mask);
            l=k+1;
        }
    }
}
static SMALL void seam(const Axes*m,int x,int y,int z,int X,int Y,int Z,int c){
    Dot p=xyz(m,x,y,z),q=xyz(m,X,Y,Z);
    int dx=ab(q.x-p.x),dy=-ab(q.y-p.y),err=dx+dy;
    int k=m->r>=8 ? c>>4 : 0;
    for(;;){
        dab(p.x,p.y,k,c&15);
        if(p.x==q.x&&p.y==q.y)break;
        int t=2*err;
        if(t>=dy){err+=dy;p.x+=p.x<q.x?1:-1;}
        if(t<=dx){err+=dx;p.y+=p.y<q.y?1:-1;}
    }
}
static SMALL void bead(const Axes*m,int x,int y,int z,int r,int c){
    Dot p=xyz(m,x,y,z);
    int k=((m->r*r+5)*410)>>12;
    if(c<0){
        c=-c;
        dab(p.x,p.y,k,9);
        if(k>0)dab(p.x,p.y,k-1,c);
        if(k>1)dab(p.x-1,p.y-1,(k-2)>>1,7);
    }else dab(p.x,p.y,k,c);
}
/* 1..8 are shaded hair or cloth. 9 ink, 10 pearl, 11 trim,
   12 complexion, 13 hem, 14 brim, 15 eye. */
#define P(x,y,z,r,c) bead(m,x,y,z,r,c)
#define S(x,y,z,X,Y,Z,c) seam(m,x,y,z,X,Y,Z,c)
static SMALL void haircut(const Axes*m,int who,int hair,int hat,int z){
    if(hair==3 && !hat)return;
    int band=who==AKIRA||hat==3;
    int cap=hat&&hat!=3?14:5;
    int bare=hair==3;
    if(!bare){
        if(hair==2||hair==9||hair==1||who==KAGE||z>50){
            P(0,0,-4,9,3);
            for(int h=-1;h<=1;h+=2)P(h*6,hair==2?5:0,-4,5,4);
        }
        if(hair==2)P(0,8,-8,7,-5);
        if(hair==8||who==LAU){
            P(0,-11,-5,3,11);P(0,-14,-6,4,-5);
        }
        if(hair==7||hair==10||who==SARAH){
            int x=hair==7?7:0;
            P(x,-8,-8,3,11);
            S(x,-10,-10,x,8,-14,0x25);
            P(x,-7,-12,4,-5);P(x,0,-13,4,5);P(x,7,-14,3,4);
            S(x,-4,-13,x,7,-15,6);
            S(x,7,-14,x,12,-11,4);
        }
        if(hair==11||who==PAI){
            for(int h=-1;h<=1;h+=2){
                P(h*8,-6,-3,3,11);
                P(h*11,-9,-4,4,-5);
                S(h*10,-6,-3,h*11,2,-6,11);
            }
        }
        if(who==KAGE)P(0,-4,-1,10,-4);
        else if(hair==5)P(0,-6,-4,12,-5);
        else{
            P(0,-5,-1,7,3);
            P(0,-6,-3,6,5);
            P(-3,-9,-2,2,6);
            for(int h=-1;h<=1;h+=2){
                P(h*6,-4,-2,4,4);
                S(h*6,-8,1,h*7,-7,3,6);
                if(hair==13||hair==9)P(h*8,-1,1,3,4);
            }
        }
        if(!hat||hat==3){
            if(hair==14||who==JEFFRY){
                for(int i=-2;i<=2;i++)P(i*4,-10+i*i,1,4,-5);
                for(int i=-1;i<=1;i++)P(i*4,-6,5,3,-4);
            }
            if(hair==4||who==AKIRA){
                for(int i=-2;i<=2;i++){
                    int tip=-15+(i&1)*3;
                    P(i*2,-8,i*4,3,4);
                    S(i*2,-9,i*4,i*3,tip+1,i*4-1,0x15);
                    S(i*2,-9,i*4+1,i*3,tip,i*4-3,6);
                    P(i*3,tip,i*4-3,0,8);
                }
            }
            if(hair==12||who==WOLF){
                for(int i=-2;i<=1;i++)P(0,-12+i*i,i*5,4,5);
                S(0,-12,-7,0,-14,3,6);
                S(0,-11,-3,0,-14,3,7);
                S(0,-9,-6,0,-14,-13,0x15);
            }
            if(who==JACKY){
                P(0,-10,5,6,5);
                S(0,-12,8,0,-16,-7,0x15);
                S(0,-14,7,0,-16,-4,7);
            }
        }
    }
    if(hat&&hat!=3){
        P(0,-5,-1,8,cap);
        if(hat==1)S(0,-4,4,0,-4,15,0x1e);
        if(hat==2)P(0,-13,0,3,11);
        if(hat==4)S(0,-8,0,0,-15,0,0x3e);
        if(hat==5){P(-7,-2,0,5,14);P(7,-2,0,5,14);}
    }
    if(hair==6&&!hat)S(0,-10,-8,0,-10,7,0x25);
    if(band){
        S(0,-4,-10,0,-1,-16,0x1b);
        S(0,-4,-10,0,4,-13,11);
    }
}
/* Small portrait cut-ins keep thin strokes legible even at 1x. Project
   the anchor point and mirror the design on the two sides of a head. */
#define ICON(a,b,c,d,e) ((a)|((b)<<5)|((c)<<10)|((d)<<15)|((e)<<20))
static SMALL void glyph(const Axes*m,int x,int y,int z,int dx,u32 bits,int c){
    Dot p=xyz(m,x,y,z);
    int d=dx<0?-1:1;
    for(int j=-2;bits;j++){
        u32 row=bits&31;bits>>=5;
        for(int i=-2;row;i++,row>>=1)if(row&1)dab(p.x+i*d,p.y+j,0,c);
    }
}
static SMALL void eye(const Axes*m,int h,int dx,int style,int brow,int glasses){
    static const u32 eyes[]={
        ICON(0,0,31,14,0), ICON(0,14,31,31,14), ICON(0,14,17,0,0), ICON(14,31,31,31,14),
        ICON(0,3,30,14,0), ICON(15,30,30,30,12), ICON(0,17,14,4,0), ICON(0,0,4,0,0),
        ICON(5,3,30,12,0), ICON(4,31,14,31,17), ICON(0,31,14,0,14), ICON(0,0,31,0,0),
        ICON(17,10,4,10,17),ICON(14,31,31,31,31),ICON(0,14,7,6,0), ICON(0,12,14,14,12)
    };
    static const u32 brows[]={
        0,ICON(0,0,31,0,0), ICON(0,31,31,0,0), ICON(0,3,12,16,0),
        ICON(0,24,6,1,0),ICON(0,0,31,31,16),ICON(0,14,17,0,0), ICON(0,0,14,0,0), ICON(5,31,31,31,0)
    };
    static const u32 lens[]={
        0,ICON(14,31,31,31,14),ICON(31,31,31,31,31),ICON(0,31,31,14,0),
        ICON(1,31,30,28,8),ICON(14,31,31,31,14)
    };
    if(m->r<7){
        P(h*5,1,7,glasses?3:2,9);P(h*5,0,7,0,10);
        return;
    }
    if(brow>0&&brow<9)glyph(m,h*5,-3,7,dx,brows[brow],9);
    if(glasses>0&&glasses<=6){
        S(h*9,0,0,h*6,0,7,9);
        S(h*6,0,7,0,0,10,9);
        if(glasses==6){
            S(h*8,0,5,0,0,10,0x19);
            S(h*6,0,6,0,0,10,15);
            P(h*5,0,7,1,15);
            P(h*5,0,7,0,10);
            return;
        }
        if(glasses==5)P(h*5,0,7,4,11);
        glyph(m,h*5,0,7,dx,lens[glasses],9);
        if(glasses==1||glasses==2||glasses==5)
            glyph(m,h*5,0,7,dx,ICON(0,14,6,6,0),glasses==5?11:10);
        else glyph(m,h*5,0,7,dx,ICON(0,6,0,0,0),10);
        return;
    }
    glyph(m,h*5,1,7,dx,eyes[style&15],9);
    if(style==1||style==3||style==5||style==13||style==15)
        glyph(m,h*5,1,7,dx,style==3?ICON(0,14,2,2,0):ICON(0,4,0,0,0),10);
}
static SMALL void lips(const Axes*m,int dx,int style){
    static const u32 mouths[]={
        ICON(0,0,31,0,0),ICON(0,17,14,0,0),ICON(0,14,14,14,0),ICON(0,31,31,14,0),
        ICON(0,1,30,0,0),ICON(0,0,14,17,0),ICON(0,0,31,14,14),ICON(0,0,31,10,0),
        ICON(0,21,10,0,0),ICON(0,31,31,31,14),ICON(0,10,21,0,0),ICON(0,4,12,4,0),
        ICON(0,0,31,14,0),ICON(0,3,4,24,0),ICON(14,31,31,31,14)
    };
    glyph(m,0,6,8,dx,mouths[style<15?style:0],9);
    if(style==3||style==12)glyph(m,0,6,8,dx,style==3?ICON(0,0,14,0,0):ICON(0,0,0,6,0),10);
    if(style==6||style==9||style==14)glyph(m,0,6,8,dx,ICON(0,0,0,14,4),15);
}
static SMALL void detail(const Axes*m,int h,int dx,int chest){
    static const u32 marks[2][4]={
        {ICON(10,5,10,0,0),ICON(4,10,17,10,4),ICON(0,3,12,3,0),ICON(14,17,17,14,16)},
        {ICON(31,21,31,17,31),ICON(21,31,31,0,31),ICON(10,31,31,14,4),ICON(14,21,29,17,14)}
    };
    int n=badges[chest];
    if(n<1||n>4||m->r<7)return;
    int monocle=!chest&&n==4;
    int x=h*(monocle?5:8), z=monocle?7:chest?5:2, y=monocle?1:chest?-2:4;
    if(chest)P(x,y,z,3,9);
    glyph(m,x,y,z,dx,marks[chest][n-1],chest?(n==3?15:10):monocle?11:9);
}
static SMALL void features(const Axes*m,int who,int dx,int dz){
    static const u8 styles[]={0,4,11,8,12,14,0,10,0,3};
    int hair=who?styles[who]:look[5],hat=who?0:look[15];
    int beard=who?(who==LAU?2:who==JEFFRY):look[17];
    int glasses=who?(who==BORAL?6:0):look[24];
    haircut(m,who,hair,hat,dz);
    if(dz>135)return;
    if(who==KAGE){
        P(0,2,3,8,3);
        S(-7,0,5,7,0,5,0x19);
        S(0,8,-5,0,9,-15,0x1b);
        S(0,8,-5,0,5,-15,11);
        S(-5,4,6,5,4,6,4);
    }else if(who!=BORAL){
        P(0,3,5,6,12);
        P(0,2,10,2,12);
        if(beard){
            P(0,6,6,5,-5);
            if(beard==2)S(0,7,7,0,14,9,0x24);
        }
        if(!who&&m->r>=7)lips(m,dx,look[3]);
        else S(-3,6,8,3,6,8,9);
    }else{
        P(0,-3,2,8,12);
        S(0,-8,4,0,-4,9,10);
        S(-3,6,7,3,6,7,9);
    }
    for(int h=-1;h<=1;h+=2){
        if(dz*2>h*dx)continue;
        if(who==WOLF||who==JEFFRY)S(h*8,-2,3,h*7,6,4,0x14);
        if(who==AKIRA||hat==3||hat==2)
            S(h*9,-4,-4,h*9,-4,5,0x1b);
        if(who==AKIRA||hat==3)S(h*9,-4,5,0,-4,10,0x1b);
        if(who==KAGE){
            S(h*9,0,3,h*3,0,9,0x19);
            S(h*7,-1,5,h*3,0,9,10);
            S(h*6,0,5,h*3,0,9,10);
            P(h*5,0,7,0,9);
        }else{
            static const u8 eyes[]={0,4,8,11,4,1,0,8,6,0};
            static const u8 brows[]={0,3,1,8,2,3,0,6,3,0};
            eye(m,h,dx,who?eyes[who]:look[2],who?brows[who]:look[21],glasses);
            if(!who&&badges[0])detail(m,h,dx,0);
        }
    }
}
static SMALL void uniform(const Axes*m,int who,int dx,int dz){
    int top=who?0:look[18];
    if(!who&&top==3)P(0,-6,-5,5,-5);
    if(who==PAI)S(-5,-6,6,5,-6,6,0x1b);
    for(int h=-1;h<=1;h+=2){
        if(dz*2>h*dx)continue;
        if(who==WOLF||who==JEFFRY||top==2){
            P(h*7,-4,1,4,12);
            S(h*5,-8,1,h*5,-2,8,0x15);
            S(h*4,-7,1,h*4,-3,8,11);
        }else if(who==KAGE){
            S(h*8,-4,3,-h*5,6,4,0x19);
            S(h*7,-5,3,-h*5,6,5,11);
        }else if(who==JACKY||who==BORAL){
            P(h*6,-4,2,4,-5);
            S(h*7,-5,-1,h*7,-5,5,0x1b);
        }else if(who==AKIRA||who==LAU||who==SARAH||top==3){
            S(h*6,-7,2,0,1,9,0x19);
            S(h*5,-6,2,0,1,9,11);
        }else S(h*5,-7,3,0,-4,9,11);
        if(!who&&badges[1])detail(m,h,dx,1);
    }
    if(dz>55)return;
    if(who==PAI){
        for(int i=-3;i<=3;i+=3)S(-3,i,8,3,i,8,11);
    }
    if(who==SARAH||who==JACKY||top==3)S(0,0,9,0,7,6,10);
    if(who==BORAL){P(0,0,8,5,-3);P(0,0,8,2,15);}
    if(who==LAU||who==AKIRA)S(-5,6,4,5,6,4,0x1d);
}
#undef P
#undef S
/* Shaded sprites in live play. Reuse the retired bzSp draw list and
   bzHW disc table for the pending OAM and palettes, respectively.
   The initial preview, round call and result keep the CPU composition
   so the original large banners always appear on top of both fighters. */
#ifndef HOST
#define shadowOam ((u16(*)[4])0x0203c11c)
#define colors ((u16(*)[16])0x0200165c)
#define enabled (*(volatile int*)0x0203c118)
#define lcd (*(volatile u16*)0x04000000)
/* Only the first 416 bytes of the retired 45x45 disc table hold
   palettes. Keep the last clean camera and copy length just beyond. */
#define lastView (*(Lens*)0x02001800)
#define transfer (*(int*)0x02001828)
#define restoreRows 12
#define topStore 0x06016800
_Static_assert(sizeof(obj)<=topStore-0x06014000,"sprite tiles overlap cached strip");
_Static_assert(topStore+restoreRows*480<=0x06018000,"VRAM cache exceeds OBJ memory");
static inline void dma(u32 to,u32 from,u32 size){
    volatile u32 *d=(volatile u32*)0x040000d4;
    d[0]=from;d[1]=to;d[2]=0x84000000u|(size>>2);
}
#endif
/* Cache key encodes the relative view, scale and body roll. A new
   fight always invalidates it, so two styles cannot share a cache. */
#ifndef HOST
#define tags ((u32*)0x02001ab0)
#define banks ((u32*)0x02001ac0)
#define decalBase (512+sizeof(obj)/32)
_Static_assert(sizeof(obj)+8*512<=10240,"decal banks collide with strip");
#endif
static SMALL int portrait(int w,int head,const Lens*l,int x,int y,int r,u16 pal[2][6][8],u16 *tint){
    static const u16 trim[]={RGB(31,27,14),RGB(30,4,4),RGB(31,26,8),RGB(19,3,4),RGB(7,5,12),
        RGB(31,27,10),RGB(27,6,10),RGB(31,25,14),RGB(31,25,9),RGB(3,24,31)};
    int who=w?identity():HERO;
    const Bz*f=pair+w;
    u16 *p=pal[w][head?3:1];
    u16 accent=trim[who],brim=pal[w][1][4];
    if(!w){
        static const u16 hats[]={0,0,RGB(30,30,30),RGB(3,3,5),RGB(26,3,5),RGB(30,23,4)};
        if(look[16]==1)brim=pal[w][2][4];
        else if(look[16]>=2 && look[16]<6)brim=hats[look[16]];
        if(look[15])accent=brim;
    }
    for(int k=0;k<8;k++)tint[1+k]=p[k];
    tint[9]=RGB(2,2,5);tint[10]=RGB(31,31,30);tint[11]=accent;
    tint[12]=pal[w][0][4];tint[13]=pal[w][2][2];tint[14]=brim;tint[15]=RGB(31,4,3);
    int a=(f->yaw+f->spin-l->yaw+4)&248;
    /* Angle the guard toward the audience so the two profiles read
       in side view. Chase and High keep the full turn around the ring. */
    int bias=ab((a&127)-64);
    int bend=(MAX(0,48-bias)*(head?19:24)+32)>>6;
    a+=a<128?bend:-bend;
    int rot=f->st==BS_KO?MIN(f->t,14)*64/14:
        f->st==BS_THROWN&&f->stun>0?((f->stun-f->t)*256/f->stun)&255:0;
#ifndef HOST
    int ix=2*w+head;
    u32 key=1+r+(a<<5)+(rot<<13)+((u32)(l->sp>>2)<<21);
    if(enabled&&tags[ix]==key)return decalBase+(ix*2+banks[ix])*16;
#endif
    int dx=fsin(a),dz=fcos(a),u=fsin(rot),v=fcos(rot);
    int h=l->sp,c=l->cp;
    r=MIN(r,15);
    int q=r*410;
    Axes axes={r,(q*dz)>>8,0,0,0,0,0};
    axes.b=q*u*dx>>16;
    axes.c=q*v*dx>>16;
    axes.d=q*((h*dx)>>8)>>8;
    axes.e=q*((c*v>>8)-((h*dz>>8)*u>>8))>>8;
    axes.f=q*((-c*u>>8)-((h*dz>>8)*v>>8))>>8;
    for(int i=0;i<128;i++)((volatile u32*)stamp)[i]=0;
    if(head)features(&axes,who,dx,dz);else uniform(&axes,who,dx,dz);
#ifndef HOST
    if(enabled){
        tags[ix]=key;
        banks[ix]^=1;
        int tile=decalBase+(ix*2+banks[ix])*16;
        dma(0x06010000+tile*32,(u32)stamp,512);
        return tile;
    }
#endif
    for(int yy=0;yy<32;yy++){
        int sy=y+yy-16;
        if(sy<l->top||sy>=160)continue;
        for(int tx=0;tx<4;tx++){
            u32 row=stamp[(yy>>3)*32+tx*8+(yy&7)];
            for(int sx=x-16+tx*8;row;sx++,row>>=4)
                if((row&15)&&(unsigned)sx<240)screen[sy*240+sx]=tint[row&15];
        }
    }
    return 0;
}
static int materialOf(int w,int j,int who){
    static const u8 body[21]={0,3,1,1,2,1,1,0,0,0,0,5,5,2,2,2,2,2,2,4,4};
    if(j>=5&&j<=10){
        if(who==WOLF||who==JEFFRY||(!w&&look[18]==2))return 0;
        if(who==KAGE||who==JACKY||(!w&&(look[18]==1||look[18]==3)))return 1;
        if(who==LAU&&j>=9)return 3;
    }
    if(j>=15&&j<=18&&(!w&&(look[19]==1||look[19]==2)))return 0;
    if(j>=17&&j<=18&&(who==WOLF||who==SARAH||who==KAGE))return 4;
    return body[j];
}
#ifndef HOST
static HOT void put(int slot,int x,int y,int radius,int pal){
    int sz=radius==16?0:radius==17?1:radius<4?0:radius<8?1:2;
    int half=4<<sz;
    u16 *o=shadowOam[slot];
    o[0]=(y-half)&255;o[1]=((x-half)&511)|(sz<<14);
    o[2]=tiles[radius]|(pal<<12);
}
/* OAM matrices 0 and 1 remain the two shadows; 2..9 are shared
   by both fighters' eight limb axes. No additional sprites or OBJ tiles. */
static SMALL void limb_matrices(void){
    for(int i=0;i<8;i++){
        int m[4];bz_limb_matrix(fsin(i*16),fcos(i*16),m);
        for(int j=0;j<4;j++)shadowOam[4*(i+2)+j][3]=(u16)m[j];
    }
}
static SMALL void put_body(int slot,int x,int y,int r,int pal,int joint,int bin){
    put(slot,x,y,r,pal);
    if(bz_limb_end(joint)<0||r<2||y-2*r<26)return;
    int sz=r<4?0:r<8?1:2;
    int half=8<<sz;
    shadowOam[slot][0]=(u16)(((y-half)&255)|768);
    shadowOam[slot][1]=(u16)(((x-half)&511)|((bin+2)<<9)|(sz<<14));
}
static HOT void submit(Orb*list,u8*order,int count,u16 pal[2][6][8],const Lens*l){
    int slot=0;
    limb_matrices();
    for(int i=0;i<2;i++){
        for(int j=0;j<6;j++)for(int a=0;a<8;a++)colors[6*i+j][a+1]=pal[i][j][a];
        if(spark[i].t){
            Pt p=project(l,spark[i].x,spark[i].y,spark[i].z);
            if(p.scale && p.y>=34 && p.y<160 && (unsigned)p.x<240)put(slot++,p.x,p.y,17,0);
        }
    }
    int foe=identity();
    for(int i=count-1;i>=0;i--){
        Orb*s=list+order[i];int w=s->id>>5,j=s->id&31;
        int r=MIN(15,s->r&31),x=s->x,y=MAX(26+r,s->y+(shake&1));
        if((!j||j==2)&&!pair[w].flash){
            int bank=w*6+(j?1:3);
            int tile=portrait(w,!j,l,x,y,r,pal,colors[bank]);
            u16 *o=shadowOam[slot++];
            o[0]=(y-16)&255;o[1]=((x-16)&511)|(2<<14);o[2]=tile|(bank<<12);
        }
        put_body(slot++,x,y,r,6*w+materialOf(w,j,w?foe:0),j,s->r>>5);
    }
    /* Two affine shadow sprites keep the stage cache free of moving
       pixels. Entries 0..7 carry the two scale matrices in word 3. */
    for(int i=0;i<2;i++){
        const Bz*f=pair+i;
        Pt p=project(l,f->x,0,f->z);
        if(!p.scale || f->fall || p.y>183 || p.x<-32 || p.x>271)continue;
        int r=limit((p.scale*(525-MIN(290,f->y/3)))>>16,3,31);
        int h=limit((r*(l->d*l->sp+l->aim*256)/p.z)>>8,2,20);
        u16 *o=shadowOam[slot++];
        o[0]=((p.y-32)&255)|768;
        o[1]=((p.x-32)&511)|(i<<9)|(2<<14);
        /* Glove shades occupy 1..8. Keep the ID band even when the
           outer 500 mm of the mat turns the rim amber. No extra OAM,
           palette banks, or full-frame bitmap redraw needed. */
        int bank=5+6*i;
        int edge=f->x*f->x+f->z*f->z>=(BZ_R-500)*(BZ_R-500);
        colors[bank][9]=RGB(2,2,6);
        colors[bank][10]=i?RGB(18,3,7):RGB(1,11,19);
        colors[bank][11]=edge?RGB(31,24,4):i?RGB(31,9,10):RGB(5,26,31);
        o[2]=tiles[18]|(bank<<12);
        shadowOam[4*i][3]=15*256/r;shadowOam[4*i+1][3]=0;
        shadowOam[4*i+2][3]=0;shadowOam[4*i+3][3]=15*256/h;
    }
    for(;slot<52;slot++)shadowOam[slot][0]=512;
}
void display(void){
    ((void(*)(void))0x098e8401)();
    if(enabled){
        dma(0x07000000,0x0203c11c,52*8);
        dma(0x05000200,0x0200165c,13*32);
        lcd=0x1443;
    }else lcd=0x0403;
    dma(0x06000000,(u32)screen,transfer);
}
int pause_menu(const char*title,const char**items,int count){
    lcd=0x0403;
    return ((int(*)(const char*,const char**,int))0x098e8469)(title,items,count);
}
#endif
static void actors(const Lens*l,int n,const Light*k){
    Orb list[42];u8 order[42];
    u16 pal[2][6][8];
    int count=0;
    for(int w=0;w<n;w++){
        Bz*f=pair+w;
        BzBall joint[21];bzBalls(f,joint);
        int id=w?identity():HERO;
        if(!w&&look[19]==2){
            joint[4].r+=48;
            joint[13].r+=48;joint[14].r+=48;
        }
        if(id==WOLF){joint[2].r+=36;joint[4].r-=22;}
        if(id==JEFFRY){joint[2].r+=26;joint[4].r+=20;}
        if(id==PAI||id==SARAH)joint[2].r-=18;
        if(id==KAGE||(!w&&look[18]==3))joint[0].r+=12;
        if(id==JACKY||id==BORAL){joint[5].r+=30;joint[6].r+=30;}
        for(int i=0;i<6;i++){
            u16 color=i==5?(w?RGB(29,5,6):RGB(3,20,31)):cloth[w][i][1];
            if(i==3&&id==KAGE)color=RGB(7,5,15);
            if(i==3&&id==LAU)color=RGB(26,26,29);
            if(i==1&&w&&ab((color&31)-(cloth[0][1][1]&31))<6 &&
                  ab(((color>>5)&31)-((cloth[0][1][1]>>5)&31))<6 &&
                  ab((color>>10)-(cloth[0][1][1]>>10))<6)
                color=RGB(28,6,12);
            if(f->flash>0) color=RGB(30,30,31);
            material(pal[w][i],color,k->light);
        }
        /* Retain the world-space pose and hit positions, but use a
           tapered torso, smaller head/hands, and elongated limb capsules. */
        joint[3].r=joint[2].r*4/5;
        for(int j=0;j<21;j++)joint[j].r=bz_lean_radius(j,joint[j].r,f->body);
        for(int i=0;i<21;i++){
            if(i==1)continue;
            BzBall*j=joint+i;
            Pt p=project(l,j->x,j->y,j->z);
            if(!p.scale)continue;
            int r=limit((j->r*p.scale+32768)>>16,1,19);
            int bin=0,end=bz_limb_end(i);
            if(end>=0){
                Pt q=project(l,joint[end].x,joint[end].y,joint[end].z);
                if(q.scale&&(p.x!=q.x||p.y!=q.y))
                    bin=((bzAng(q.x-p.x,q.y-p.y)+8)>>4)&7;
            }
#ifndef HOST
            if(!enabled)
#endif
            if(i==19||i==20){
                Pt foot=project(l,j->x,0,j->z);
                if(j->y<=j->r+32&&foot.scale&&!f->fall)
                    box(foot.x-r,foot.y-1,r*2+1,2,RGB(1,1,3),l->top);
            }
            int extent=end>=0?r*2:r;
            if(p.x+extent<0||p.x-extent>=240||p.y+extent<l->top||p.y-extent>=160)continue;
            int at=count;
            while(at>0 && list[order[at-1]].z<p.z){order[at]=order[at-1];at--;}
            order[at]=count;
            list[count++]=(Orb){p.x,p.y,p.z,(u8)(r|(bin<<5)),w*32+i};
        }
    }
#ifndef HOST
    if(enabled){submit(list,order,count,pal,l);return;}
#endif
    int foe=identity();
    for(int i=0;i<count;i++){
        Orb*s=list+order[i];int w=s->id>>5,j=s->id&31;
        int y=s->y+(shake&1);
        int r=s->r&31;
        const u16*shades=pal[w][materialOf(w,j,w?foe:0)];
        if(bz_limb_end(j)>=0)limb_card(s->x,y,r,s->r>>5,shades,l->top);
        else orb(s->x,y,r,shades,l->top,0);
        if((!j||j==2)&&!pair[w].flash){
            u16 tint[16];
            portrait(w,!j,l,s->x,y,r,pal,tint);
        }
    }
}
static void impact(const Lens*l,const Spark*k){
    if(k->t<=0)return;
    Pt p=project(l,k->x,k->y,k->z);
    if(!p.scale)return;
    int r=3+((8-k->t)*70*p.scale>>16);
    for(int i=0;i<8;i++){
        int t=i*32+6,dx=fsin(t),dy=fcos(t),a=(i&1)?r:r*2/3;
        for(int j=a/2;j<=a;j++)pixel(p.x+(dx*j>>8),p.y+(dy*j>>8),j+2>=a?RGB(31,31,31):RGB(31,22,5),l->top);
    }
    box(p.x-2,p.y-2,5,5,RGB(31,30,20),l->top);
}
static void draw(int top,int both){
    LOAD();
    Lens l=lens(top,both);
    int level=(pair+1)->pw;
    const Light*k=&lights[level==125?3:level==90?0:level==88?1:level%3];
#ifndef HOST
    transfer=240*160*2;
    if(enabled){
        int valid=lcd&0x1000;
        int sameSky=valid && l.yaw==lastView.yaw && l.sp==lastView.sp &&
            l.cp==lastView.cp && scrollX(&l)==scrollX(&lastView);
        int sameStage=sameSky && ab(l.x-lastView.x)<25 && ab(l.z-lastView.z)<25 &&
            ab(l.d-lastView.d)<40 && ab(l.aim-lastView.aim)<8;
        /* The only live bitmap overlay outside the HUD is a small call
           at y=28. Restore it before reusing any part of the stage. */
        if(sameSky)dma((u32)(screen+26*240),topStore,restoreRows*480);
        if(!sameStage){
            if(!sameSky || CY-FOC*l.sp/l.cp+23<38)sky(&l,k);
            mat(&l,k);markings(&l,k);
            dma(topStore,(u32)(screen+26*240),restoreRows*480);
            lastView=l;
        }else transfer=(26+restoreRows)*480;
        actors(&l,2,k);
        return;
    }
#endif
    sky(&l,k);mat(&l,k);markings(&l,k);
    shadow(&l,pair);if(both)shadow(&l,pair+1);
    actors(&l,1+!!both,k);
    if(top){impact(&l,spark);impact(&l,spark+1);}
}
#ifndef HOST
void live(int phase){
    enabled=phase==1;
    if(enabled && !(lcd&0x1000)){
        dma(0x06014000,(u32)obj,sizeof obj);
        for(int i=0;i<4;i++)banks[i]=tags[i]=0;
    }
    draw(26,1);
}
/* bzMatch's phase local is at SP + 40 on this exact release. */
__attribute__((naked)) void phase_draw(void){
    __asm__ volatile("ldr r0, [sp,#40]\n b live");
}
void scene(void){enabled=0;lcd=0x0403;draw(26,1);}
void card(int both){enabled=0;lcd=0x0403;draw(0,both);}
#else
void scene(void){draw(26,1);}
void card(int both){draw(0,both);}
#endif
#ifndef HOST
void *memcpy(void*d,const void*s,unsigned n){
    u8*p=d;const u8*q=s;
    while(n--)*p++=*q++;
    return d;
}
#endif
