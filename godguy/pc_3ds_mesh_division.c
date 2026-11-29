// Exact New 3DS perspective UV regression. Standalone C11, no platform SDK.
#ifndef GG_NEW3DS_ONLY
#define GG_NEW3DS_ONLY
#endif
#include <inttypes.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include "3ds/mesh_raster3d.h"

static unsigned char rgb[400*240*3];
static unsigned checks;

static void require(int ok,const char *message){
    if(!ok){fprintf(stderr,"MESH DIVISION FAIL: %s\n",message);exit(1);}
}

static void checkPair(int u,int v,int inverse){
    int actualU,actualV;
    ggMeshTextureQuotients(u,v,inverse,&actualU,&actualV);
    if(actualU!=u/inverse||actualV!=v/inverse){
        fprintf(stderr,"MESH DIVISION FAIL: (%d,%d)/%d = (%d,%d), expected (%d,%d)\n",
                u,v,inverse,actualU,actualV,u/inverse,v/inverse);
        exit(1);
    }
    checks+=2;
}

static void checkDivisor(int inverse){
    static const int quotients[]={0,1,2,3,7,16,31,127,256,511,2730,65535};
    checkPair(INT_MIN,INT_MAX,inverse);
    checkPair(INT_MAX-1,INT_MIN+1,inverse);
    for(unsigned i=0;i<sizeof quotients/sizeof quotients[0];i++){
        for(int delta=-1;delta<=1;delta++){
            int64_t value=(int64_t)quotients[i]*inverse+delta;
            if(value>=0&&value<=INT_MAX)checkPair((int)value,-(int)value,inverse);
        }
    }
    uint32_t state=(uint32_t)inverse;
    for(int i=0;i<128;i++){
        state=state*1664525u+1013904223u;
        int value=(int)(state>>1);
        checkPair(-value,value,inverse);
        int multiple=value-value%inverse;
        checkPair(multiple,-multiple,inverse);
    }
}

// This screen-clipped right triangle has integer-valued planes at every
// pixel. Derive its coverage, signed UVs and depth directly from x and y.
static GgMeshProjected projected(int x,int y){
    return (GgMeshProjected){x,y,2660+3*x+y,-96000+5011*x-741*y,41000-393*x-6203*y};
}
static void checkProjected(int quality){
    GgMeshContext *m=&ggMeshContext;
    *m=(GgMeshContext){.rgb=rgb,.depth=ggMeshDepthStorage,.scale=1,
        .w=400,.h=240,.detailQuality=quality,.opacity=256,
        .material=GG_MAT_STONE,.materialSeed=29,.texBaseU=-16,.texBaseV=11};
    memset(rgb,37,sizeof rgb);
    memset(m->depth,0,sizeof ggMeshDepthStorage);
    GgMeshProjected a=projected(-16,-8),b=projected(48,-8),c=projected(-16,56);
    // Call directly, before any frame begin or explicit lookup setup.
    ggMeshRasterProjected(m,a,b,c,90,130,78,256);
    m->opacity=128;
    m->depthBias=1;
    ggMeshRasterProjected(m,a,c,b,203,71,59,256);
    int covered=0;
    for(int y=0;y<m->h;y++)for(int x=0;x<m->w;x++){
        int slot=y*m->w+x,depth=0;
        int r=37,g=37,bl=37;
        if(x+y<40){
            covered++;
            GgMeshProjected p=projected(x,y);
            depth=p.iz;
            int u=p.uiz/depth-16,v=p.viz/depth+11;
            int sr=203,sg=71,sb=59;
            r=90;g=130;bl=78;
            if(quality==2){
                ggMatSampleLit(GG_MAT_STONE,u,v,29,256,&r,&g,&bl);
                ggMatSampleLit(GG_MAT_STONE,u,v,29,256,&sr,&sg,&sb);
            }
            r=(r+sr)/2;g=(g+sg)/2;bl=(bl+sb)/2;
        }
        if(rgb[slot*3]!=r||rgb[slot*3+1]!=g||rgb[slot*3+2]!=bl||
           m->depth[slot]!=depth){
            fprintf(stderr,"MESH DIVISION FAIL: projected RGB/depth at (%d,%d), quality %d\n",x,y,quality);
            exit(1);
        }
    }
    require(m->fragments==covered*2&&m->blendedFragments==covered&&
            m->textureSamples==(quality==2?covered*2:0),"fragment coverage or texture count changed");
}

static uint64_t fingerprint(uint64_t hash,unsigned value){
    return (hash^value)*UINT64_C(1099511628211);
}
static void checkNearClip(int quality){
    GgMeshContext *m=&ggMeshContext;
    ggMeshBegin(m,rgb,quality,0,0,10,4096,0,36,59,89);
    m->material=GG_MAT_STONE;
    m->materialSeed=24;
    GgMeshVertex a=ggMeshV(42,-28,17),b=ggMeshV(420,-126,13),
                 c=ggMeshV(420,126,5),d=ggMeshV(42,28,9);
    ggMeshQuad(m,a,b,c,d,167,159,147);
    m->opacity=128;
    m->depthBias=1;
    ggMeshQuad(m,a,b,c,d,120,80,180);
    require(m->triangles==6&&m->blendedFragments>100&&ggMeshHidden(m,200,116,2048),
            "near-clipped quad did not cover the optical center");
    uint64_t color=UINT64_C(14695981039346656037),depth=color;
    for(size_t i=0;i<sizeof rgb;i++)color=fingerprint(color,rgb[i]);
    for(size_t i=0;i<sizeof ggMeshDepthStorage/sizeof ggMeshDepthStorage[0];i++)
        depth=fingerprint(depth,m->depth[i]);
    // Golden framebuffer and depth hashes from the original C signed divides.
    static const uint64_t colors[]={UINT64_C(0xbe38439d73b96413),UINT64_C(0x0e1aff0756b6cf4b)};
    if(color!=colors[quality-1]||depth!=UINT64_C(0xb6e92e866a1389f4)){
        fprintf(stderr,"MESH DIVISION FAIL: near clip quality %d, RGB %016" PRIx64
                " depth %016" PRIx64 "\n",quality,color,depth);
        exit(1);
    }
}
int main(void){
    checkProjected(2);
    checkProjected(1);
    checkNearClip(1);
    checkNearClip(2);
    for(int inverse=1;inverse<=2730;inverse++)checkDivisor(inverse);
    const int fallback[]={2731,2732,4095,4096,65535,65536,524287,INT_MAX-1,INT_MAX};
    for(unsigned i=0;i<sizeof fallback/sizeof fallback[0];i++)checkDivisor(fallback[i]);
    printf("3DS MESH DIVISION OK: %u signed quotients, exact RGB and depth at both native detail levels\n",checks);
    return 0;
}
