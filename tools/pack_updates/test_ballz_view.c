/* Exercise the camera with the same generated view_core.h as the GBA build.
   Positions are in mm. The visible fight area is rows 26 through 159. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <limits.h>
#define HOST 1
#include "ballz_view.c"

enum { HUD_HEIGHT=26, EDGE=BZ_R-120 };
static int heading, mode, radius, offset, lateral;
static int fixed, switches, jumps, steps, crossings, widest_turn, rendered;
static unsigned char reached[BC_N][256];
static int min_depth=INT_MAX, max_depth, highest=INT_MAX, lowest;

#define REQUIRE(test) do { if(!(test)){ \
    fprintf(stderr,"View check failed at %d (%s) mode=%d yaw=%d half=%d offset=%d lateral=%d\n", \
            __LINE__,#test,mode,heading,radius,offset,lateral);exit(1); } } while(0)

/* Use an integer unit vector with extra precision. A legal standing pair
   must fit within the wall and outside the minimum separation. */
static void setup(void){
    int s=fsin(heading), c=fcos(heading);
    int mag=bzSqrt((s*s+c*c)*4096);
    for(int i=0;i<2;i++){
        int r=offset+(i?radius:-radius);
        pair[i]=(Bz){.x=(r*s+lateral*c)*64/mag,.z=(r*c-lateral*s)*64/mag,
                     .yaw=(heading+128*i)&255,.body=(u8)((heading+i)%3)};
        REQUIRE(pair[i].x*pair[i].x+pair[i].z*pair[i].z<=EDGE*EDGE);
    }
    REQUIRE(bzDistXZ(pair,pair+1)>=BZ_SEP);
}
static int same(BzCam a,BzCam b){
    return a.yaw==b.yaw && a.x==b.x && a.z==b.z && a.h==b.h &&
           a.yh==b.yh && a.f==b.f;
}
static void toward(int from,int to,int now){
    if(from<to) REQUIRE(from<now && now<=to);
    else if(from>to) REQUIRE(from>now && now>=to);
    else REQUIRE(now==from);
}
/* Update from a start state toward a stationary camera target. Each
   component must move toward its own destination or remain pinned there.
   Strict integer progress guarantees convergence, with no arbitrary timeout. */
static void advance(BzCam target){
    BzCam prev=cam;
    camera(mode,0);
    int moved=bzWrap(cam.yaw-prev.yaw), remaining=bzWrap(target.yaw-prev.yaw);
    toward(0,remaining,moved);
    if(ab(moved)>widest_turn)widest_turn=ab(moved);
    REQUIRE(ab(moved)<=5);
    toward(prev.x,target.x,cam.x);
    toward(prev.z,target.z,cam.z);
    toward(prev.h,target.h,cam.h);
    toward(prev.yh,target.yh,cam.yh);
    toward(prev.f,target.f,cam.f);
    steps++;
}
static BzCam goal(void){
    BzCam prev=cam;
    camera(mode,1);
    BzCam target=cam;
    cam=prev;
    return target;
}
static void visible(Pt p){
    REQUIRE(p.x>=0 && p.x<240 && p.y>=HUD_HEIGHT && p.y<160);
}
/* Compare using 64-bit arithmetic so an overflowing intermediate in the
   target path cannot accidentally become the reference value too. */
static Pt check_point(Lens l,int x,int y,int z){
    int64_t dx=x-l.x,dz=z-l.z,v=l.aim-y;
    int64_t right=(dx*l.c-dz*l.s)>>8, fwd=(dx*l.s+dz*l.c)>>8;
    int64_t depth=l.d+((fwd*l.cp+v*l.sp)>>8);
    int64_t down=(v*l.cp-fwd*l.sp)>>8;
    REQUIRE(depth>300 && depth<=INT16_MAX);
    int64_t q=((int64_t)FOC<<16)/depth;
    Pt p=project(&l,x,y,z);
    REQUIRE(p.z==depth && p.scale==q);
    REQUIRE(p.x==120+((right*q+32768)>>16) && p.y==CY+((down*q+32768)>>16));
    REQUIRE(p.x>=INT16_MIN && p.x<=INT16_MAX && p.y>=INT16_MIN && p.y<=INT16_MAX);
    min_depth=MIN(min_depth,p.z); max_depth=MAX(max_depth,p.z);
    return p;
}
static void frame(int all_joints){
    Lens l=lens(HUD_HEIGHT,1);
    REQUIRE(l.yaw==cam.yaw && (unsigned)l.yaw<256 && l.sp>0 && l.cp>0);
    Pt focus=project(&l,l.x,l.aim,l.z);
    REQUIRE(focus.x==120 && focus.y==CY && focus.z==l.d);
    for(int i=0;i<2;i++){
        const Bz *f=pair+i;
        Pt hip=check_point(l,f->x,f->y+950,f->z);
        visible(hip);
        if(!all_joints)continue;
        BzBall balls[BZ_NBALL];
        bzBalls(f,balls);
        for(int j=0;j<BZ_NBALL;j++){
            BzBall b=balls[j];
            Pt at=check_point(l,b.x,b.y,b.z);
            REQUIRE((((int64_t)b.r*at.scale+32768)>>16) <= UINT8_MAX);
            visible(at);
            highest=MIN(highest,at.y); lowest=MAX(lowest,at.y);
            /* Half a turn of the full scene must yield the same pixel,
               including rounding for negative fixed-point coordinates. */
            Lens m=l;
            m.x=-l.x; m.z=-l.z; m.yaw=(l.yaw+128)&255;
            m.s=fsin(m.yaw); m.c=fcos(m.yaw);
            Pt reversed=project(&m,-b.x,b.y,-b.z);
            REQUIRE(at.x==reversed.x && at.y==reversed.y &&
                    at.scale==reversed.scale && at.z==reversed.z);
        }
    }
}
static void settled(void){
    camera(mode,1);
    BzCam start=cam;
    advance(start);
    frame(1);
    reached[mode][cam.yaw]=1;
    Lens l=lens(HUD_HEIGHT,1);
    Pt left=project(&l,pair[0].x,950,pair[0].z);
    Pt right=project(&l,pair[1].x,950,pair[1].z);
    REQUIRE(left.x<right.x);
    if(mode==BC_CHASE) REQUIRE(left.z<right.z);
    /* The screen control basis must agree with the projected floor. */
    Pt center=project(&l,l.x,0,l.z);
    Pt forward=project(&l,l.x+l.s,0,l.z+l.c);
    Pt side=project(&l,l.x+l.c,0,l.z-l.s);
    REQUIRE(forward.z>center.z && forward.y<center.y && forward.x==center.x);
    REQUIRE(side.x>center.x && side.z==center.z && side.y==center.y);
    for(int dest=0;dest<BC_N;dest++)if(dest!=mode){
        int was=mode;
        mode=dest;
        BzCam target=goal();
        int first=steps;
        while(!same(cam,target)){advance(target);frame(0);}
        REQUIRE(steps-first>1);
        mode=was;
        cam=start;
        switches++;
    }
    fixed++;
}
static void jump(int i){
    camera(mode,1);
    BzCam ground=cam;
    int height=0, speed=62; /* bzStep launch and gravity */
    do{
        height+=speed;
        speed-=3;
        pair[i].y=MAX(0,height);
        pair[i].st=height>0?BS_JUMP:BS_IDLE;
        pair[i].cnt++;
        advance(goal());
        REQUIRE(cam.yaw==ground.yaw && cam.x==ground.x && cam.z==ground.z);
        frame(1);
    }while(height>0);
    while(!same(cam,ground)){advance(ground);frame(0);}
    jumps++;
}
static void cross_over(void){
    /* Both a vertical overlap and a change of sides are legal in midair.
       There is no opponent bearing while the ground positions coincide. */
    camera(mode,1);
    int yaw=cam.yaw;
    Bz original=pair[0];
    pair[0].x=pair[1].x; pair[0].z=pair[1].z;
    pair[0].st=BS_JUMP; pair[0].y=672;
    for(int t=0;t<3;t++){
        camera(mode,0);
        REQUIRE(cam.yaw==yaw);
        frame(0);
    }
    pair[0]=pair[1]; pair[1]=original;
    BzCam target=goal();
    while(!same(cam,target)){advance(target);frame(0);}
    crossings++;
}
/* Sentinel pixels catch a missing scan line or an accidental HUD write.
   Exercise actors and floor markings together, including a moving spark. */
static void raster(void){
    const u8 level[]={90,88,116,125};
    for(heading=0;heading<256;heading++){
        offset=lateral=0;
        radius=heading&1?EDGE-1:BZ_SEP/2+2;
        for(mode=0;mode<BC_N;mode++){
            setup();
            pair[1].pw=level[(heading>>1)&3];
            pair[0].cnt=heading*2;
            pair[0].st=BS_ATK;
            pair[0].mv=heading%BM_N;
            pair[0].t=bzMv[pair[0].mv].start;
            spark[0]=(Spark){.x=pair[1].x,.z=pair[1].z,.y=1200,.t=1+heading%8};
            shake=heading&1;
            camera(mode,1);
            BzCam before=cam;
            for(int type=0;type<3;type++){
                if(type && (heading&15))continue;
                for(int i=0;i<240*160;i++)pixels[i]=UINT16_MAX;
                if(!type)scene();else card(type==1);
                int start=type?0:HUD_HEIGHT*240;
                for(int i=0;i<start;i++)REQUIRE(pixels[i]==UINT16_MAX);
                for(int i=start;i<240*160;i++)REQUIRE(pixels[i]!=UINT16_MAX);
                REQUIRE(same(cam,before));
                rendered++;
            }
        }
    }
}
/* Compare the actual projected artwork before applying any colours.
   Use exactly the same body and pose across the whole ladder. */
static u32 inkhash(int who,int head){
    Axes axes={10,-1370,0,3863,554,4052,197};
    for(int i=0;i<128;i++)stamp[i]=0;
    if(head)features(&axes,who,241,-86);
    else uniform(&axes,who,241,-86);
    u32 hash=2166136261u;
    for(int i=0;i<128;i++)hash=(hash^stamp[i])*16777619u;
    return hash;
}
static void identities(void){
    u32 hashes[16];
    for(int i=0;i<9;i++){
        pair[1].pw=roster[i];
        int who=identity();
        REQUIRE(who==i+1);
        hashes[i]=inkhash(who,1);
        for(int j=0;j<i;j++)REQUIRE(hashes[i]!=hashes[j]);
    }
    const int keys[]={5,15,17,24,2,3,21};
    const int leaves[]={15,6,3,7,16,15,9};
    for(int k=0;k<7;k++){
        for(int i=0;i<leaves[k];i++){
            look[keys[k]]=i;
            hashes[i]=inkhash(HERO,1);
            for(int j=0;j<i;j++){
                if(hashes[i]==hashes[j])fprintf(stderr,"Duplicate key %d styles %d %d\n",keys[k],i,j);
                REQUIRE(hashes[i]!=hashes[j]);
            }
        }
        look[keys[k]]=0;
    }
    for(int k=0;k<2;k++){
        for(int i=0;i<5;i++){
            badges[k]=i;
            hashes[i]=inkhash(HERO,!k);
            for(int j=0;j<i;j++)REQUIRE(hashes[i]!=hashes[j]);
        }
        badges[k]=0;
    }
    puts("9 rival heads with identical palette and pose, 15 haircuts, 6 hat settings, 3 beards, 7 eyewear settings, 16 eye, 15 mouth, 9 brow, 5 mark and 5 pin settings");
}
static void visual_proportions(void){
    const int scales[BZ_NBALL]={
        244,256,236,236,224,244,244,248,248,240,240,256,256,
        232,232,244,244,236,236,256,256
    };
    int checks=0;
    for(int body=0;body<3;body++){
        Bz f={.body=body,.yaw=0,.cnt=0};
        BzBall joint[BZ_NBALL];
        bzBalls(&f,joint);
        for(int j=0;j<BZ_NBALL;j++){
            int original=joint[j].r;
            int radius=visualRadius(original,j);
            REQUIRE(radius==(original*scales[j]+128)/256);
            REQUIRE(radius<=original);
            if(original&&scales[j]<256)REQUIRE(radius<original);
            if(j==11||j==12||j==19||j==20)REQUIRE(radius==original);
            checks++;
        }
    }
    printf("%d render-only joint radius checks across three body types; fists and footwear preserved\\n",checks);
}
int main(void){
    visual_proportions();
    identities();
    /* Clinch, standard start, zoom breakpoints and opposite boundaries. */
    const int widths[]={BZ_SEP/2+2, 450, 900, 1040, 1599, 1600, 1601, EDGE-1};
    for(heading=0;heading<256;heading++){
        for(unsigned n=0;n<sizeof(widths)/sizeof(*widths);n++){
            radius=widths[n];
            for(int side=-1;side<=1;side++){
                offset=side*(EDGE-1-radius);
                if(!offset && side)continue;
                for(mode=0;mode<BC_N;mode++){
                    setup();
                    settled();
                    if(!side && (n==0 || radius==900 || radius==EDGE-1)){
                        jump(0);jump(1);
                        if(n==0)cross_over();
                    }
                }
            }
        }
    }
    /* Face across a chord right by the rim. Also hit the exact separation
       and maximum diameter along each cardinal axis without vector rounding. */
    offset=0;
    for(heading=0;heading<256;heading++){
        radius=BZ_SEP/2+2;
        for(int side=-1;side<=1;side+=2){
            lateral=side*bzSqrt((EDGE-1)*(EDGE-1)-radius*radius);
            for(mode=0;mode<BC_N;mode++){
                setup();
                settled();
            }
        }
        lateral=0;
        if(!(heading&63)){
            for(mode=0;mode<BC_N;mode++){
                radius=BZ_SEP/2;
                setup();settled();
                radius=EDGE;
                setup();settled();
            }
        }
    }
    for(mode=0;mode<BC_N;mode++)
        for(heading=0;heading<256;heading++)REQUIRE(reached[mode][heading]);
    raster();
    printf("%d settled views, %d camera switches, %d jumps, %d crossings, %d tracking steps, %d rendered frames, max turn %d, depth %d..%d, joint rows %d..%d\n",
        fixed,switches,jumps,crossings,steps,rendered,widest_turn,min_depth,max_depth,highest,lowest);
    return 0;
}
