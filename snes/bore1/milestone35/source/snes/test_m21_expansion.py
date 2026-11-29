"""Test actual cartridge state, new town services, and transfer budgets."""
import sys,struct
from render_m14_preview import Machine
from test_milestone4 import SCENE,FOOD,REST,WASH,FUN,CASH,PACK,TASK,PX,PY

def test(b):
    rom,l=b.build();c=Machine(rom,l,apu=False);c.run_to_frame()
    assert 'town_services' in l, 'three additional town activities must be implemented'
    assert l['chapter_limits']+8 < 0xf500, 'bank zero headroom must be reclaimed'
    assert rom[14*32768+0x6000:14*32768+0x6000+64] != bytes(64), 'relocated mission title data missing'
    c.mem[24]=1;c.direct_tile_writes=0;c.dma_lengths=[];c.frame()
    redundant=(c.direct_tile_writes,sum(c.dma_lengths));assert redundant==(0,0),redundant
    c.mem[FOOD]=2;c.mem[24]=1;c.direct_tile_writes=0;c.dma_lengths=[];c.frame();one=(c.direct_tile_writes,sum(c.dma_lengths));assert one==(16,0),one
    c.mem[CASH]=45;c.mem[24]=1;c.frame();assert c.text(23,5,2)=='45'
    c.use_at(15,19);assert c.mem[SCENE]==1
    c.mem[CASH]=12;c.mem[FOOD]=1;c.mem[REST]=1;c.mem[FUN]=1
    c.walk(11,17);assert c.text(1,22,16).strip()=='A: CAFE';c.taps(0x80)
    assert (c.mem[CASH],c.mem[FOOD],c.mem[REST],c.mem[FUN])==(10,5,3,1)
    assert c.text(1,27,30).strip()=='CAFE / FOOD AND REST'
    c.mem[CASH]=1;c.taps(0x80);assert (c.mem[CASH],c.mem[FOOD],c.mem[REST])==(1,5,3)
    assert c.text(1,27,30).strip()=='CAFE COSTS 2 JENES'
    c.walk(19,11);assert c.text(1,22,16).strip()=='A: LIBRARY';c.mem[FUN]=1;c.taps(0x80);assert c.mem[FUN]==5 and c.mem[CASH]==1
    c.walk(19,17);assert c.text(1,22,16).strip()=='A: FITNESS';c.mem[REST]=5;c.mem[WASH]=5;c.mem[FUN]=4;c.taps(0x80)
    assert (c.mem[REST],c.mem[WASH],c.mem[FUN])==(3,4,8)
    c.mem[REST]=1;c.taps(0x80);assert (c.mem[REST],c.mem[WASH],c.mem[FUN])==(1,4,8)
    assert c.text(1,27,30).strip()=='TOO TIRED TO EXERCISE'
    assert c.mem[TASK]==0, 'optional activities cannot silently advance campaign'
    # Diagonal is not in reach, no use, no economy change.
    c.walk(20,16);cash=c.mem[CASH];c.taps(0x80);assert c.mem[CASH]==cash and c.text(1,27,30).strip()=='NO ACTION IN REACH'
    # Title must survive cross-bank transfer and different camera loads.
    c.taps(0x2040);assert c.text(1,6,20).strip()=='A NEW MORNING'
    assert c.io[0x4304]==0
    c.taps(0x1000);d=Machine(rom,l,bytes(c.sram),apu=False);d.run_to_frame();assert d.mem[CASH]==cash
    return dict(frames=c.frames+d.frames,instructions=c.instructions+d.instructions,unchanged_hud_writes=redundant[0],unchanged_hud_dma=redundant[1],one_need_writes=one[0],one_need_dma=one[1],new_services=3,bank0_free=0x7fc0-(l['chapter_limits']+8-0x8000))
if __name__=='__main__':
    if '--baseline' in sys.argv:import build_milestone20 as b
    else:import build_milestone21 as b
    print(test(b))
