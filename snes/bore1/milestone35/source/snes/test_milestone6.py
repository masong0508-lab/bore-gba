#!/usr/bin/env python3
"""Exercise actual emitted CPU code, not the Python goal table in isolation."""
import sys,struct,json,hashlib
from pathlib import Path
import test_milestone5 as old
import build_milestone5 as baseline
from test_milestone4 import PX,PY,FOOD,REST,WASH,FUN,FAMILY,DAY,PACK,CASH,SCENE,STATUS,PROG,CHAP,TASK
ROOT=Path(__file__).resolve().parent
class Machine(old.Machine):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.direct_tile_writes=0;self.in_dma=False;self.blank_writes=[];self.draw_writes=[];self.dma_lengths=[]
    def walk(self,x,y):
        if "town_block" in self.labels:
            from walk_harness import walk
            return walk(self,x,y,self.mem[98])
        return super().walk(x,y)
    def wa(self,p,v):
        if p==0x420b and v&1:self.dma_lengths.append(self.io[0x4305]|self.io[0x4306]<<8)
        if p==0x420b and v&1 and not self.io[0x2100]&128:
            # Modeled frame already entered VBlank; allow small in-blank DMA.
            assert self.frames>0
            assert self.io[0x4300]==1 and self.io[0x4301]==0x18
            src=self.io[0x4302]|self.io[0x4303]<<8|self.io[0x4304]<<16
            n=self.io[0x4305]|self.io[0x4306]<<8
            assert 0<n<=64 and n%2==0
            self.in_dma=True
            for j in range(0,n,2):self.wa(0x2118,self.ra_long(src+j));self.wa(0x2119,self.ra_long(src+j+1))
            self.in_dma=False;self.dma_count+=1;return
        if p==0x420b and v&1:
            self.in_dma=True
            try:return super().wa(p,v)
            finally:self.in_dma=False
        if p in (0x2118,0x2119) and not self.in_dma:self.direct_tile_writes+=1
        if p==0x2100:self.blank_writes.append(v)
        if p in (0x2118,0x2119,0x2104):self.draw_writes.append(bool(self.io.get(0x2100,128)&128))
        return super().wa(p,v)
    def use_at(self,x,y):
        self.walk(x,y);self.taps(0x80)

def test(module):
    rom,labels=module.build();c=Machine(rom,labels,apu=False);c.run_to_frame()
    assert c.text(1,1,23).strip()=='EAT AT THE FRIDGE','chapter 1 needs explicit objective'
    assert c.mem[TASK]==0
    c.use_at(24,10);assert not c.mem[TASK],'wrong home activity must not grant credit'
    c.use_at(7,10);assert c.mem[TASK]==1 and c.text(1,1,23).strip()=='REPORT TO MISSION DESK'
    c.use_at(23,19);assert c.mem[TASK+1]==0,'inactive campaign must not gain progress'
    c.draw_writes=[];c.blank_writes=[];c.use_at(15,19)
    assert c.mem[SCENE]==1 and c.blank_writes[-2:]==[128,15]
    # Last map transition should finish all map, sprite and HUD writes while blank.
    assert c.draw_writes and all(c.draw_writes[-90:]),'screen reenabled before transition HUD/OBJ writes'
    c.use_at(23,19);assert c.mem[CHAP]==1 and not c.mem[TASK]
    assert c.text(1,1,23).strip()=='REST AT THE BED'
    c.use_at(24,10);assert not c.mem[TASK],'shopping is not sleeping'
    c.use_at(15,19);c.use_at(24,10);assert c.mem[TASK]
    c.taps(0x2000);assert c.mem[PACK]==1 and c.mem[TASK+1]==0
    assert c.text(1,1,23).strip()=='CARE FOR YOUR PET'
    c.use_at(23,19);assert c.mem[TASK+1]==1 and c.mem[TASK]==1
    c.taps(0x1000);saved=bytes(c.sram);d=Machine(rom,labels,saved,apu=False);d.run_to_frame()
    assert d.mem[TASK]==d.mem[TASK+1]==1 and d.mem[CHAP]==1 and d.mem[PACK]==1
    # New direction starts immediately, instead of an arbitrary five-frame delay.
    d.mem[10]=0;x=d.mem[PX];d.frame(0x100);assert d.mem[PX]==x+1
    d.frame(0);x=d.mem[PX];d.frame(0x300);assert d.mem[PX]==x,'opposed inputs should cancel'
    # Full HUD updates are much cheaper than direct CPU writes to each glyph.
    d.direct_tile_writes=0;d.mem[24]=1;d.frame();assert d.direct_tile_writes<=110,d.direct_tile_writes
    assert sum(rom)&65535==struct.unpack_from('<H',rom,0x7fde)[0]
    return dict(rom_sha256=hashlib.sha256(rom).hexdigest(),rom_bytes=len(rom),modeled_frames=c.frames+d.frames,cpu_instructions=c.instructions+d.instructions,max_direct_tile_writes_on_hud=d.direct_tile_writes,passed=['specific chapter objective','reject unrelated activity','no inactive campaign credit','explicit report prompt','screen transfer blanking','different chapter objective','independent campaign state','SRAM roundtrip','immediate directional input','opposed input cancellation','DMA text budget','checksum'])

if __name__=='__main__':
    if '--baseline' in sys.argv: test(baseline)
    else:
        import build_milestone6 as m6
        result=test(m6);(ROOT/'m6_test.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
