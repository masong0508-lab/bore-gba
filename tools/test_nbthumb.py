#!/usr/bin/env python3
"""Pixel-exact thumbnail equivalence and bounded lookup work, using production C."""
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parents[1]


def function(text,name):
    start=re.search(rf'^static [^()\n]*\b{name}\([^()\n]*\)\{{',text,re.M)
    assert start,name
    depth=1
    for end in range(start.end(),len(text)):
        depth+=(text[end]=='{')-(text[end]=='}')
        if not depth:return text[start.start():end+1]+'\n'
    raise AssertionError(name)


def main():
    nb=(ROOT/'source/neighborhood.h').read_text()
    ln=(ROOT/'source/lunrado.h').read_text()
    owners=function(nb,'nbThumbOwners').replace('const NbLot*L=', '++probes; const NbLot*L=',1)
    assert '++probes' in owners
    prefix=r'''
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
typedef uint8_t u8;
typedef int8_t s8;
typedef uint16_t u16;
#define NB_WMAX 64
#define NB_HMAX 64
#define NB_LOTS 48
#define NB_NAME 10
#define NB_ACT pad[0]
#define NB_GR(c) ((c)&7)
#define NB_DC(c) ((c)>>3)
#define RGB(r,g,b) ((r)|((g)<<5)|((b)<<10))
enum { NT_GRASS, NT_DIRT, NT_SAND, NT_WATER, NT_PLAZA, NT_ROAD, NT_AVENUE, NT_N };
enum { DC_NONE, DC_TREE, DC_PINE, DC_BUSH };
enum { LKIND_RES, LKIND_COMM };
#define CT_SPACE 24
typedef struct { u8 on,x,y,w,h,kind,type; s8 slot; char name[NB_NAME+1]; u8 floors; u16 value; } NbLot;
typedef struct { char tag[4]; char name[NB_NAME+1]; u8 season,tod,home,cur,zoom,pad[3]; u8 w,h,ver,spare; u8 cell[NB_HMAX][NB_WMAX]; NbLot lot[NB_LOTS]; u8 roof[NB_LOTS][5]; } Town;
static union { Town t; signed char lm[NB_HMAX][NB_WMAX]; } scratch;
static unsigned probes;
static u16 image[64][80], reference[64][80];
static void px(int x,int y,u16 c){assert(x>=0&&x<80&&y>=0&&y<64);image[y][x]=c;}
static void rect(int x,int y,int w,int h,u16 c){for(int j=y;j<y+h;j++)for(int i=x;i<x+w;i++)px(i,j,c);}
'''
    cases=r'''
static u16 legacyCol(const Town*t,int cx,int cy){
    for(int i=0;i<NB_LOTS;i++){ ++probes; const NbLot*L=&t->lot[i]; if(!L->on||lnLot(L)||cx<L->x||cy<L->y||cx>=L->x+L->w||cy>=L->y+L->h) continue;
        int mx=cx-L->x, my=cy-L->y, mid=mx>=L->w/2-1&&mx<=L->w/2&&my>=L->h/2-1&&my<=L->h/2;
        if(L->kind==LKIND_COMM) return mid?RGB(12,12,14):RGB(19,19,18);
        if(mid&&(L->slot>=0||((t->NB_ACT&1)&&t->cur==i))) return RGB(22,6,5);
        return mid&&L->slot<0?RGB(29,29,29):t->season==3?RGB(28,29,31):RGB(11,22,8); }
    u8 c=t->cell[cy][cx]; int g=NB_GR(c), d=NB_DC(c);
    if(d==DC_TREE||d==DC_PINE||d==DC_BUSH) return t->season==2?RGB(22,12,4):t->season==3?RGB(24,25,27):RGB(4,13,4);
    switch(g){ case NT_ROAD: return RGB(7,7,8); case NT_AVENUE: return RGB(5,5,6); case NT_WATER: return t->season==3?RGB(22,26,30):RGB(6,13,25); case NT_SAND: return RGB(27,24,15);
        case NT_DIRT: return RGB(16,11,6); case NT_PLAZA: return RGB(19,19,18);
        default: { static const u16 gs[4]={RGB(10,21,8),RGB(8,18,5),RGB(17,16,6),RGB(27,28,30)}; return gs[t->season&3]; } }
}
static void legacyThumb(const Town*t,int x0,int y0,int w,int h){
    rect(x0,y0,w,h,RGB(4,6,12));
    for(int py=0;py<h;py++)for(int px_=0;px_<w;px_++){
        int X2=(2*px_-w)*t->w*2/w, Y2=py*t->w*4/h;
        int cx=(X2+Y2)/4, cy=(Y2-X2)/4; if(X2+Y2<0||Y2-X2<0||cx>=t->w||cy>=t->h) continue;
        px(x0+px_,y0+py,legacyCol(t,cx,cy)); }
}
static uint32_t seed=0x1e23aba7u;
static unsigned rnd(unsigned n){seed=seed*1664525u+1013904223u;return (seed>>8)%n;}
static unsigned cases;
static void check(int w,int h,int report){
    Town before=scratch.t;
    memset(image,0x77,sizeof image);probes=0;legacyThumb(&scratch.t,2,3,w,h);unsigned old=probes;
    memcpy(reference,image,sizeof image);
    memset(image,0x77,sizeof image);probes=0;nbThumb(&scratch.t,2,3,w,h);
    assert(!memcmp(image,reference,sizeof image));assert(!memcmp(&scratch.t,&before,sizeof before));
    assert(probes<=(unsigned)h*NB_LOTS);
    if(report)printf("%dx%d thumbnail: %u -> %u lot-slot inspections\n",w,h,old,probes);
    ++cases;
}
int main(void){
    memset(&scratch,0,sizeof scratch);scratch.t.w=scratch.t.h=64;
    check(72,45,1);check(40,18,1);
    for(int k=0;k<256;k++){
        Town*t=&scratch.t;memset(t,0,sizeof *t);t->w=16+rnd(49);t->h=16+rnd(49);t->season=k%4;t->cur=rnd(48);t->NB_ACT=rnd(2);
        for(int y=0;y<64;y++)for(int x=0;x<64;x++)t->cell[y][x]=(u8)(rnd(8)|(rnd(19)<<3));
        for(int i=0;i<48;i++){
            NbLot*l=&t->lot[i];l->on=rnd(2);l->x=rnd(70);l->y=rnd(70);l->w=rnd(13);l->h=rnd(13);l->kind=rnd(2);l->slot=(s8)((int)rnd(3)-1);
            if(i%9==0){l->kind=LKIND_COMM;l->type=CT_SPACE;memcpy(l->name,"LUNRADO",8);}
        }
        /* Explicit overlapping visible lots behind a hidden one. */
        t->lot[0]=(NbLot){.on=1,.x=2,.y=2,.w=8,.h=8,.kind=LKIND_COMM,.type=CT_SPACE,.name="LUNRADO"};
        t->lot[1]=(NbLot){.on=1,.x=2,.y=2,.w=5,.h=4,.slot=-1};
        t->lot[2]=(NbLot){.on=1,.x=3,.y=3,.w=6,.h=6,.kind=LKIND_COMM};
        check(72,45,0);check(40,18,0);check(1+rnd(74),1+rnd(55),0);
    }
    printf("%u pixel-identical thumbnails, source town unchanged\n",cases);
    return 0;
}
'''
    with tempfile.TemporaryDirectory(prefix='bore-thumbnail-') as td:
        src=Path(td)/'test.c'; exe=Path(td)/'test'
        src.write_text(prefix+function(ln,'lnLot')+owners+function(nb,'nbThumbCol')+function(nb,'nbThumb')+cases)
        subprocess.run([os.environ.get('CC','cc'),'-std=c11','-O2','-Wall','-Wextra','-Werror','-fsanitize=undefined','-fno-sanitize-recover=undefined',str(src),'-o',str(exe)],check=True)
        subprocess.run([str(exe)],check=True)

if __name__=='__main__':main()
