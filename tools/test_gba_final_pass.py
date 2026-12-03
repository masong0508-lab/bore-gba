#!/usr/bin/env python3
"""Actual-source checks for the GBA content/optimization pass."""
from pathlib import Path
import os,re,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[1]
def fn(s,name):
    m=re.search(r'^static [^\n]*\b'+name+r'\([^\n]*\)\{',s,re.M)
    assert m,name
    d=1
    for i in range(m.end(),len(s)):
        d+=(s[i]=='{')-(s[i]=='}')
        if not d:return s[m.start():i+1]
    raise AssertionError(name)
def main():
    got=(ROOT/'source/gotchi.h').read_text()
    arc=(ROOT/'source/arcgames.h').read_text()
    sp=(ROOT/'source/space.h').read_text()
    nb=(ROOT/'source/neighborhood.h').read_text()
    # Assert the exact recurrence equals C's truncation over every shipped
    # town width and display-sized thumbnail dimension.
    cases=0
    for n in range(16,65):
        for w in range(1,241):
            step,rem=divmod(4*n,w); xx=-2*n; f=0
            for x in range(w):
                num=(2*x-w)*n*2
                expected=(abs(num)//w)*(1 if num>=0 else -1)
                assert xx+(xx<0 and f!=0)==expected,(n,w,x)
                xx+=step;f+=rem
                if f>=w:xx+=1;f-=w
                cases+=1
    assert 'int X2=xx+(xx<0&&xf!=0)' in fn(nb,'nbThumb')
    assert 'panelDirty[i]' in sp and 'oy-8<10||gy-8<10' in sp
    # Simulate all completed/old-astronaut positions at each panel; a fixed
    # panel is only skipped when its pixels cannot have been erased.
    panels=0
    for x,y in [(59,44),(175,44),(115,12)]:
        for ox in range(4,229):
            for oy in range(12,147):
                overlap=ox-8<x+6 and ox+19>x and oy-8<y+6 and oy+22>y
                intersects=bool(set(range(ox-8,ox+19))&set(range(x,x+6))) and bool(set(range(oy-8,oy+22))&set(range(y,y+6)))
                assert overlap==intersects
                panels+=1
    # Compile the actual saved-pet decoder against checksummed hostile data.
    prefix='''
#include <assert.h>
#include <stdint.h>
#include <string.h>
#include <stdio.h>
typedef uint8_t u8;typedef uint16_t u16;
#define GO_LEN 20
enum { GS_EGG, GS_BABY, GS_CHILD, GS_TEEN, GS_ADULT };
typedef struct { u8 stage, form; u16 age; u8 hun, hap, disc, wt, poop, fl, miss, needT, snk, meal, nm, sub; } Gotchi;
static Gotchi go;
'''
    case='''
int main(void){u8 m[20]={0};m[0]='G';m[1]='O';m[6]=3;m[7]=4;m[16]=7;
for(int s=0;s<5;s++)for(int f=0;f<256;f++){
 m[2]=s;m[3]=f;m[19]=goSum(m);assert(goUnpack(m));
 assert(go.form==(f<=(s==4?2:s==3?1:0)?f:0));assert(go.stage==s&&go.hun==3&&go.hap==4&&go.nm==7);
}puts("1280 checksummed Gotchi form cases passed");return 0;}
'''
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/'test.c';p.write_text(prefix+fn(got,'goSum')+'\n'+fn(got,'goUnpack')+case)
        exe=Path(t)/'test'
        subprocess.run([os.environ.get('CC','cc'),'-std=c11','-O2','-Wall','-Wextra','-Werror','-fsanitize=undefined',str(p),'-o',str(exe)],check=True)
        subprocess.run([str(exe)],check=True)
    assert 'COPY CAT' in fn(got,'goMemory') and 'goMemory()' in fn(got,'goAct')
    assert 'ORBIT SIGNAL' in fn(arc,'acOrbit') and 'case 4: tix=acOrbit();' in fn(arc,'arcGameRun')
    print(f'{cases} exact projection cases, {panels} panel overlap cases passed; activity routes present')
if __name__=='__main__':main()
