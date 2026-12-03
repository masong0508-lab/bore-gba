#!/usr/bin/env python3
"""Compare production vacancy checks with the previous cell-by-cell rule."""
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def function(text, name):
    start = re.search(rf'^static [^()\n]*\b{name}\([^()\n]*\)\{{', text, re.M)
    assert start, name
    depth = 1
    for end in range(start.end(), len(text)):
        depth += (text[end] == '{') - (text[end] == '}')
        if not depth:
            return text[start.start():end+1] + '\n'
    raise AssertionError(name)


def main():
    nb = (ROOT/'source/neighborhood.h').read_text()
    ln = (ROOT/'source/lunrado.h').read_text()
    # Count only loop visits, not CPU cycles or emulator frame rates.
    at = function(nb, 'nbAt').replace('const NbLot*L=', '++lot_probes; const NbLot*L=', 1)
    free = function(nb, 'nbFree').replace('const NbLot*L=', '++lot_probes; const NbLot*L=', 1)
    assert '++lot_probes' in at and '++lot_probes' in free
    prefix = r'''
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
typedef uint8_t u8;
typedef int8_t s8;
typedef uint16_t u16;
#define NB_W (nbT.w)
#define NB_H (nbT.h)
#define NB_LOTS 48
#define NB_NAME 10
#define NB_GR(c) ((c)&7)
#define NB_RD(t) ((t)==NT_ROAD||(t)==NT_AVENUE)
enum { NT_GRASS, NT_DIRT, NT_SAND, NT_WATER, NT_PLAZA, NT_ROAD, NT_AVENUE, NT_N };
enum { LKIND_RES, LKIND_COMM };
#define CT_SPACE 24
typedef struct { u8 on,x,y,w,h,kind,type; s8 slot; char name[NB_NAME+1]; u8 floors; u16 value; } NbLot;
static struct { int w,h; u8 cell[64][64]; NbLot lot[NB_LOTS]; } nbT;
static unsigned lot_probes;
'''
    cases = r'''
static int legacy(int x,int y,int w,int h,int skip){
    if(x<0||y<0||x+w>NB_W||y+h>NB_H) return 0;
    for(int j=y;j<y+h;j++)for(int i=x;i<x+w;i++){
        int l=nbAt(i,j);
        if((l>=0&&l!=skip)||NB_RD(NB_GR(nbT.cell[j][i]))||NB_GR(nbT.cell[j][i])==NT_WATER) return 0;
    }
    return 1;
}
static uint32_t seed=0x8845ace1u;
static unsigned rnd(unsigned n){ seed=seed*1664525u+1013904223u; return (seed>>8)%n; }
static unsigned tested;
static void compare(int x,int y,int w,int h,int skip){
    int expected=legacy(x,y,w,h,skip);
    int actual=nbFree(x,y,w,h,skip);
    if(expected!=actual){ fprintf(stderr,"Mismatch %d %d %d %d skip=%d: %d/%d\n",x,y,w,h,skip,expected,actual); abort(); }
    ++tested;
}
static void clear(void){ memset(&nbT,0,sizeof nbT); nbT.w=nbT.h=64; }
int main(void){
    clear(); lot_probes=0; assert(legacy(10,10,10,10,-1)); unsigned old=lot_probes;
    lot_probes=0; assert(nbFree(10,10,10,10,-1)); unsigned now=lot_probes;
    assert(old==4800 && now==48);
    printf("Clear 10x10: %u -> %u lot-slot probes\n",old,now);
    nbT.cell[10][10]=NT_WATER|(7<<3);
    lot_probes=0; assert(!legacy(10,10,10,10,-1)); old=lot_probes;
    lot_probes=0; assert(!nbFree(10,10,10,10,-1)); now=lot_probes;
    assert(old==48 && now==0);
    printf("First cell water: %u -> %u lot-slot probes\n",old,now);
    clear();
    nbT.lot[0]=(NbLot){.on=1,.x=2,.y=2,.w=6,.h=6,.kind=LKIND_COMM,.type=CT_SPACE,.name="LUNRADO"};
    assert(nbFree(2,2,3,3,-1)); compare(2,2,3,3,-1);
    nbT.lot[1]=(NbLot){.on=1,.x=2,.y=2,.w=6,.h=6};
    nbT.lot[2]=(NbLot){.on=1,.x=3,.y=3,.w=2,.h=2};
    assert(!nbFree(3,3,2,2,-1)); assert(nbFree(3,3,2,2,1)); assert(!nbFree(3,3,2,2,2));
    compare(3,3,2,2,-1); compare(3,3,2,2,1); compare(3,3,2,2,2);
    nbT.lot[3]=(NbLot){.on=1,.x=10,.y=10,.w=0,.h=4};
    assert(nbFree(9,9,3,3,-1)); compare(9,9,3,3,-1);
    for(int k=0;k<80;k++){
        clear(); nbT.w=16+rnd(49); nbT.h=16+rnd(49);
        for(int y=0;y<64;y++)for(int x=0;x<64;x++)
            nbT.cell[y][x]=(u8)(rnd(10)<2 ? rnd(8) | (rnd(19)<<3) : NT_GRASS);
        for(int i=0;i<48;i++){
            NbLot *l=&nbT.lot[i]; l->on=rnd(2); l->x=rnd(64); l->y=rnd(64); l->w=rnd(13); l->h=rnd(13);
            if(i%9==0){l->kind=LKIND_COMM;l->type=CT_SPACE;memcpy(l->name,"LUNRADO",8);}
        }
        for(int j=0;j<800;j++){
            int x=(int)rnd(70)-3, y=(int)rnd(70)-3, w=rnd(11), h=rnd(11), skip=(j%3==0)?(int)rnd(48):-1;
            compare(x,y,w,h,skip);
        }
    }
    printf("%u exact comparisons against legacy rule passed\n",tested);
    return 0;
}
'''
    with tempfile.TemporaryDirectory(prefix='bore-rectangles-') as td:
        src=Path(td)/'test.c'; exe=Path(td)/'test'
        src.write_text(prefix+function(ln,'lnLot')+at+free+cases)
        subprocess.run([os.environ.get('CC','cc'),'-std=c11','-O2','-Wall','-Wextra','-Werror','-fsanitize=undefined','-fno-sanitize-recover=undefined',str(src),'-o',str(exe)],check=True)
        subprocess.run([str(exe)],check=True)


if __name__ == '__main__':
    main()
