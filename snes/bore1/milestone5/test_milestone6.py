#!/usr/bin/env python3
"""Exercise the emitted M6 ROM, not a Python-only simulation of its rules."""
import hashlib, struct
import build_milestone5 as old
import build_milestone6 as b
import test_milestone5 as t
from test_milestone5 import Machine, FOOD, REST, WASH, FUN, FAMILY, DAY, PX, PY, SCENE, CASH
from build_milestone2 import CLOCK, DIRTY

def main():
    baseline,_=old.build()
    assert hashlib.sha256(baseline).hexdigest()=="f712f0dc7241ad9f3af4d084ca06f74091defda6d7872c8437b84d3f965eba95"
    rom,labels=b.build()
    assert len(rom)==0x80000
    assert sum(rom)&65535==struct.unpack_from("<H",rom,0x7fde)[0]
    c=Machine(rom,labels,apu=False);c.run_to_frame()
    # Hardware OBJ0 uses a 16x16 tile group. Every pose is resident in
    # VRAM and movement keeps the old logical coordinates.
    assert c.oam[512]&3==2
    assert c.oam[:4]==bytes([116,112,b.AVATAR_TILES[9],0x30])
    dma=c.dma_count
    for direction,pad,pos in ((0,0x200,(14,15)),(1,0x100,(15,15)),(2,0x800,(15,14)),(3,0x400,(15,15))):
        c.walk(*pos)
        assert c.mem[b.AVATAR_FACING]==direction
        assert c.oam[0]==pos[0]*8-4 and c.oam[1]==pos[1]*8-8
        assert c.oam[2] in b.AVATAR_TILES[direction*3:direction*3+3]
        for _ in range(8):c.frame()
        assert c.mem[b.AVATAR_POSE]==0
        assert c.oam[2]==b.AVATAR_TILES[direction*3]
        base=b.AVATAR_TILES[direction*3]
        assert any(c.vram[0x2000+16*base:0x2000+16*(base+1)])
    assert c.dma_count==dma
    needs=(FOOD,REST,WASH,FUN)
    for _ in range(240):c.frame()
    assert c.mem[DAY]==1 and [c.mem[p] for p in needs]==[8]*4
    # Exact counter boundaries; no dependence on actual wall-clock time.
    c.mem[CLOCK]=58;c.mem[b.NEED_TIMERS[0]]=b.NEED_PERIODS[0]-1
    c.frame();assert c.mem[FOOD]==8
    c.frame();assert c.mem[FOOD]==7 and c.mem[REST]==8
    for i,p in enumerate(needs):
        c.mem[p]=0;c.mem[b.NEED_TIMERS[i]]=b.NEED_PERIODS[i]-1
    c.mem[CLOCK]=59;c.frame();assert all(c.mem[p]==0 for p in needs)
    c.mem[DAY]=99;c.mem[b.DAY_SECONDS]=59;c.mem[b.DAY_MINUTES]=11;c.mem[CLOCK]=58
    c.frame();assert c.mem[DAY]==99
    c.frame();assert c.mem[DAY]==1 and c.mem[b.DAY_MINUTES]==0
    # Native graphics remain on the original interaction cells. No per-frame
    # tilemap DMA is needed while standing or walking in a scene.
    assert c.vram[10*32+7]==b.PROP_BASE+3
    assert c.vram[10*32+24]==b.PROP_BASE+7
    n=c.dma_count;c.walk(7,10);c.taps(0x80);assert c.mem[FOOD]==8 and c.dma_count==n
    c.walk(15,19);c.taps(0x80);assert c.mem[SCENE]==1 and c.dma_count==n+1
    assert c.vram[10*32+7]==b.PROP_BASE+5*4+3
    # Old save layout stays readable by M6, and vice versa.
    c.mem[CASH]=42;c.taps(0x1000);saved=bytes(c.sram)
    d=Machine(baseline,old.build()[1],saved,apu=False);d.run_to_frame();assert d.mem[CASH]==42
    e=Machine(rom,labels,saved,apu=False);e.run_to_frame();assert e.mem[CASH]==42
    # All four actual resident SPC images are uploaded byte-for-byte by the
    # emitted loader. The old two original arrangements are unmodified.
    original=t.PAYLOADS
    payloads=b.payloads()
    assert payloads[:2]==original
    t.PAYLOADS=payloads
    try:
        a=Machine(rom,labels);a.run_to_frame();a.ready(1)
        for track in (2,3,4,1):
            a.taps(0x10);a.ready(track);assert a.apu_upload==payloads[track-1]
        a.taps(0x20);a.ready(4);assert a.completed==[1,2,3,4,1,4]
        # Neither normal direction reaches the two hidden experiments.
        a.taps(0x10);a.ready(1)
        a.taps(0x30);a.ready(5);assert a.apu_upload==payloads[4]
        a.taps(0x30);a.ready(6);assert a.apu_upload==payloads[5]
        a.taps(0x10);a.ready(1)
        assert a.completed==[1,2,3,4,1,4,1,5,6,1]
        assert len(payloads)==6 and len(b.TITLES)==4 and len(b.HIDDEN_TITLES)==2
        assert max(a.upload_frame_sizes)<=old.CHUNK
    finally:t.PAYLOADS=original
    print("M6 PASS: day/needs boundaries, native graphics, M5 saves, four public/two hidden track uploads, checksum")

if __name__=="__main__":main()
