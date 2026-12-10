/* Bortua Fighter, GBA EP4. Pitched, target-relative cameras.
   All lengths are mm. Yaw and tilt use 256 angles per turn.
   No writable globals or additional permanent RAM. */
#include "view_core.h"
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
static HOT void material(u16 *p,u16 c,u16 light){
    p[0]=mix(RGB(1,1,4),c,6);p[1]=mix(RGB(2,2,6),c,13);
    p[2]=mix(RGB(4,3,9),c,20);p[3]=mix(RGB(6,6,11),c,25);
    p[4]=c;p[5]=mix(c,RGB(31,31,31),6);
    p[6]=mix(c,light,20);p[7]=mix(c,RGB(31,31,31),21);
}
static void face(const Lens*l,const Bz*f,int x,int y,int r){
    int a=f->yaw+f->spin-l->yaw;
    int dx=fsin(a),dz=fcos(a),h=MAX(1,r/4);
    if(r<4||f->st==BS_THROWN||f->st==BS_KO||f->flash>0||dz>115)return;
    for(int i=-1;i<=1;i+=2){
        if(dz*2>i*dx)continue;
        int u=x+((dx*r*5-i*dz*r*3)>>11),v=y+1+((r*l->sp)>>9);
        box(u-1,v-1,2,h+1,RGB(3,2,5),l->top);
        pixel(u,v-1,RGB(31,31,30),l->top);
    }
    if(r>6)box(x+(dx*r>>9)-1,y+h+1,3,1,RGB(10,4,6),l->top);
}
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
static HOT void put(int slot,int x,int y,int radius,int pal){
    int sz=radius==16?0:radius==17?1:radius<4?0:radius<8?1:2;
    int half=4<<sz;
    u16 *o=shadowOam[slot];
    o[0]=(y-half)&255;o[1]=((x-half)&511)|(sz<<14);
    o[2]=tiles[radius]|(pal<<12);
}
static HOT void submit(Orb*list,u8*order,int count,u16 pal[2][6][8],const Lens*l){
    int slot=0;
    for(int i=0;i<2;i++){
        for(int j=0;j<6;j++)for(int a=0;a<8;a++)colors[6*i+j][a+1]=pal[i][j][a];
        if(spark[i].t){
            Pt p=project(l,spark[i].x,spark[i].y,spark[i].z);
            if(p.scale && p.y>=34 && p.y<160 && (unsigned)p.x<240)put(slot++,p.x,p.y,17,0);
        }
    }
    static const u8 code[21]={0,3,1,1,2,1,1,0,0,0,0,5,5,2,2,2,2,2,2,4,4};
    for(int i=count-1;i>=0;i--){
        Orb*s=list+order[i];int w=s->id>>5,j=s->id&31;
        int r=MIN(15,s->r),x=s->x,y=MAX(26+r,s->y+(shake&1));
        const Bz*f=&pair[w];
        if(j==0 && r>=4 && f->st!=BS_THROWN && f->st!=BS_KO && !f->flash){
            int a=f->yaw+f->spin-l->yaw,dx=fsin(a),dz=fcos(a);
            for(int h=-1;h<=1;h+=2)if(dz*2<=h*dx){
                int sx=x+((dx*r*5-h*dz*r*3)>>11),sy=y+1+((r*l->sp)>>9);
                put(slot,sx,sy,16,w*6);
                if(dx<0)shadowOam[slot][1]|=1<<12;
                slot++;
            }
            if(r>=8 && dz<=100){
                put(slot,x+((dx*r)>>9),y+((r*l->sp)>>9)+r/2,16,w*6);
                shadowOam[slot++][2]=tiles[33]|((w*6)<<12);
            }
        }
        if(!j){
            put(slot,x,y,r,6*w+3);
            shadowOam[slot++][2]=tiles[17+r]|((6*w+3)<<12);
        }
        put(slot++,x,y,r,6*w+code[j]);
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
        o[2]=tiles[34]|(bank<<12);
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
        for(int i=0;i<6;i++){
            u16 color=i==5?(w?RGB(29,5,6):RGB(3,20,31)):cloth[w][i][1];
            if(i==1&&w&&ab((color&31)-(cloth[0][1][1]&31))<6 &&
                  ab(((color>>5)&31)-((cloth[0][1][1]>>5)&31))<6 &&
                  ab((color>>10)-(cloth[0][1][1]>>10))<6)
                color=RGB(28,6,12);
            if(f->flash>0) color=RGB(30,30,31);
            material(pal[w][i],color,k->light);
        }
        /* Keep the joint poses, fill the waist gap and shape the hair
           over the head silhouette. A separate ball hid the eyes. */
        joint[3].r=joint[2].r*4/5;
        joint[0].r=joint[0].r*9/8;
        for(int i=0;i<21;i++){
            if(i==1)continue;
            BzBall*j=joint+i;
            Pt p=project(l,j->x,j->y,j->z);
            if(!p.scale)continue;
            int r=limit((j->r*p.scale+32768)>>16,1,19);
            if(i==11||i==12)r=MIN(19,r+1);
#ifndef HOST
            if(!enabled)
#endif
            if(i==19||i==20){
                Pt foot=project(l,j->x,0,j->z);
                if(j->y<=j->r+32&&foot.scale&&!f->fall)
                    box(foot.x-r,foot.y-1,r*2+1,2,RGB(1,1,3),l->top);
            }
            if(p.x+r<0||p.x-r>=240||p.y+r<l->top||p.y-r>=160)continue;
            int at=count;
            while(at>0 && list[order[at-1]].z<p.z){order[at]=order[at-1];at--;}
            order[at]=count;
            list[count++]=(Orb){p.x,p.y,p.z,r,w*32+i};
        }
    }
#ifndef HOST
    if(enabled){submit(list,order,count,pal,l);return;}
#endif
    static const u8 codes[21]={0,3,1,1,2,1,1,0,0,0,0,5,5,2,2,2,2,2,2,4,4};
    for(int i=0;i<count;i++){
        Orb*s=list+order[i];int w=s->id>>5,j=s->id&31;
        int y=s->y+(shake&1);
        orb(s->x,y,s->r,pal[w][codes[j]],l->top,0);
        if(!j){
            orb(s->x,y,s->r,pal[w][3],l->top,1);
            face(l,pair+w,s->x,y,s->r);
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
