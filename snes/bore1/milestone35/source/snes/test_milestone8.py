#!/usr/bin/env python3
"""Regression for cardinal reach, 16x16 native OBJ graphics, and scene art."""
from pathlib import Path
import hashlib,json,sys,struct
import test_milestone6 as previous
from test_milestone4 import PX,PY,FOOD,REST,PACK,CASH,SCENE,CHAP,TASK,ENX,ENY

def test(module):
    rom,labels=module.build(); c=previous.Machine(rom,labels,apu=False);c.run_to_frame()
    # The diagonal is out of reach, but all cardinal adjacent positions work.
    c.mem[FOOD]=2;c.use_at(6,9);assert c.mem[FOOD]==2 and c.mem[TASK]==0
    c.use_at(6,10);assert c.mem[FOOD]==8 and c.mem[TASK]==1,'adjacent fridge cannot be used'
    for x,y in [(8,10),(7,9),(7,11),(7,10)]:
        c.mem[FOOD]=1;c.use_at(x,y);assert c.mem[FOOD]==8
    c.use_at(14,19);assert c.mem[SCENE]==1 and c.mem[PX]==15 and c.mem[PY]==15
    c.use_at(22,19);assert c.mem[CHAP]==1 and c.mem[TASK]==0
    cash=c.mem[CASH];c.use_at(24,11);assert c.mem[CASH]==cash-3
    c.use_at(15,18);assert c.mem[SCENE]==0
    c.use_at(24,11);assert c.mem[TASK]==1
    # Native hardware small OBJ size is 16x16; the 4 constituent tiles must
    # be distinct nonzero 4bpp art and the anchor must remain centered.
    assert c.io[0x2101]==0x61
    assert tuple(c.oam[:2])==(24*8-4,11*8-8)
    assert c.oam[2] in (96,98)
    tile_start=labels['tiles']-0x8000
    for index in (96,97,112,113,98,99,114,115,100,101,116,117):
        assert any(rom[tile_start+index*32:tile_start+(index+1)*32]),index
    assert len(set(c.vram[9*32:20*32]))>=14,'home lacks environmental art variation'
    c.use_at(15,18);c.taps(0x2000,2);c.mem[REST]=8;c.use_at(22,19)
    assert c.mem[SCENE]==2 and c.oam[6]==100
    assert tuple(c.oam[4:6])==(c.mem[ENX]*8-4,c.mem[ENY]*8-8)
    c.taps(0x8000);assert c.mem[SCENE]==1 and c.oam[5]==240
    assert sum(rom)&65535==struct.unpack_from('<H',rom,0x7fde)[0]
    return dict(rom_sha256=hashlib.sha256(rom).hexdigest(),modeled_frames=c.frames,cpu_instructions=c.instructions,passed=['cardinal reach all four sides','diagonal rejected','adjacent travel','adjacent mission reporting','adjacent shopping and rest','16x16 OBJ anchors and populated tiles','rival art and hide on exit','environment tile variation','ROM checksum'])
if __name__=='__main__':
    if '--baseline' in sys.argv:import build_milestone7 as b
    else:import build_milestone8 as b
    result=test(b);print(json.dumps(result,indent=2))
    if '--baseline' not in sys.argv:Path(__file__).with_name('m8_test.json').write_text(json.dumps(result,indent=2))
