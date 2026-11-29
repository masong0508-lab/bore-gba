#!/usr/bin/env python3
"""Execute native ROM code for mission labels, counters, and the life clock."""
import hashlib,json,sys,struct
from pathlib import Path
from test_milestone6 import Machine
from test_milestone4 import PACK,PROG,CHAP,TASK,FOOD,REST,WASH,FUN,DAY,CLOCK,LIMITS
from build_milestone4 import CHAPTERS

def test_titles(module):
    rom,labels=module.build();c=Machine(rom,labels,apu=False);c.run_to_frame()
    assert c.text(1,6,20).strip()=='A NEW MORNING','mission title absent'
    assert c.text(9,25,5)=='01/11' and c.text(26,25,5)=='01/03','one-based progress absent'
    seen=set()
    for campaign,limit in enumerate(LIMITS):
        c.mem[PACK]=campaign;c.mem[CHAP+campaign]=0
        for mission in range(limit):
            c.mem[PROG+campaign]=mission;c.mem[24]=1;c.frame()
            name=c.text(1,6,20).strip();assert name and name not in seen,(campaign,mission,name)
            seen.add(name)
            assert c.text(9,25,5)==f'{mission+1:02}/{limit:02}'
        c.mem[CHAP+campaign]=CHAPTERS[campaign]-1;c.mem[24]=1;c.frame()
        assert c.text(26,25,5)==f'{CHAPTERS[campaign]:02}/{CHAPTERS[campaign]:02}'
        c.mem[PROG+campaign]=limit;c.mem[CHAP+campaign]=0;c.mem[24]=1;c.frame()
        assert c.text(1,6,20).strip()=='ALL MISSIONS CLEARED'
        assert c.text(9,25,5)==f'{limit:02}/{limit:02}'
    assert len(seen)==58
    c.mem[PACK]=0;c.mem[PROG]=0;c.mem[24]=1;c.frame()
    c.use_at(7,10);c.use_at(15,19);c.use_at(23,19)
    assert c.text(26,25,5)=='02/03' and c.text(1,6,20).strip()=='A NEW MORNING'
    # Check mission row survives transition and the additional DMA stays bounded.
    assert c.mem[CHAP]==1
    c.mem[24]=1;c.direct_tile_writes=0;c.frame();assert c.direct_tile_writes<=110
    return c

def test_clock(module):
    rom,labels=module.build();c=Machine(rom,labels,apu=False);c.run_to_frame()
    # Run real frame code, advancing the inner 240-frame counter to its
    # final tick to test the 3-stage needs timer and 15-stage day timer.
    for p in (FOOD,REST,WASH,FUN):c.mem[p]=8
    c.mem[DAY]=1
    for i in range(1,16):
        c.mem[CLOCK]=239;c.frame()
        assert c.mem[DAY]==1+i//15,('day advanced too early',i,c.mem[DAY])
        assert all(c.mem[p]==8-i//3 for p in (FOOD,REST,WASH,FUN)),('needs timing',i)
    c.mem[DAY]=99
    for p in (FOOD,REST,WASH,FUN):c.mem[p]=0
    for _ in range(15):c.mem[CLOCK]=239;c.frame()
    assert c.mem[DAY]==1 and all(c.mem[p]==0 for p in (FOOD,REST,WASH,FUN))
    return c

def test(module):
    c=test_titles(module);d=test_clock(module);rom,_=module.build()
    assert sum(rom)&65535==struct.unpack_from('<H',rom,0x7fde)[0]
    return dict(rom_sha256=hashlib.sha256(rom).hexdigest(),modeled_frames=c.frames+d.frames,cpu_instructions=c.instructions+d.instructions,mission_titles=58,passed=['unique title on all 58 mission slots','one-based mission and chapter counters','completion capped without reading next campaign','real chapter progression and map transition','HUD direct-write budget','12-second needs and 60-second days at 60Hz','day wrap and no need underflow','ROM checksum'])
if __name__=='__main__':
    if '--baseline' in sys.argv:import build_milestone8 as b
    else:import build_milestone9 as b
    if '--clock' in sys.argv:test_clock(b)
    else:
        r=test(b);print(json.dumps(r,indent=2))
        if '--baseline' not in sys.argv:Path(__file__).with_name('m9_test.json').write_text(json.dumps(r,indent=2))
