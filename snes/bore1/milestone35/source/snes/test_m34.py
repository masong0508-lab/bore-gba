import sys,struct,json
from pathlib import Path
from verify_m28 import Machine,FastSA1,A,B,START,DOWN,UP,FLOW,SEL
from test_m33 import LAND,COUNT,Y,R,RIGHT,L
from test_m32 import TOWN,HOME,LOT
from render_m14_preview import draw
import m34_atlas_art as art
def pixels(c):return struct.pack('<%dH'%(art.N*16),*c.vram[0x2800:0x2800+art.N*16])
def check(c):
 assert c.mem[FLOW]==14
 for y in range(art.H):
  for x in range(art.W):assert c.vram[(art.Y0+y)*32+art.X0+x]==(0x1000|art.TILE+y*art.W+x),'atlas must use live geometry'
 assert pixels(c)==art.raster(c.mem[LAND:LAND+576]),'live isometric atlas differs from current terrain'
def test(cls,mod,preview=False):
 r,l=mod.build();c=cls(r,l,apu=False);c.run_to_frame();c.taps(START);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN,4);c.taps(A)
 check(c);before=pixels(c);assert c.mem[TOWN]==4
 c.taps(Y);c.taps(R,5);c.taps(A);c.taps(RIGHT);c.taps(A);c.taps(R,2);c.taps(DOWN);c.taps(A);c.taps(DOWN);c.taps(R,9);c.taps(A);assert c.mem[COUNT]==2
 c.taps(B);check(c);after=pixels(c);assert before!=after
 changes=sum(before[i:i+32]!=after[i:i+32] for i in range(0,len(after),32));assert 0<changes<32,changes
 c.taps(DOWN);assert c.mem[SEL]==1 and c.oam[0:2]!=bytes((0,240));assert pixels(c)==after
 if preview:draw(c,Path('previews/Neighborhood_Live_Atlas.png'))
 c.taps(A);assert c.mem[HOME]==1 and c.mem[LOT]==1 and c.mem[FLOW]==0
 assert all(c.oam[i*4+1]==240 for i in range(7,17)),'atlas icons leaked into gameplay'
 c.taps(START);c.taps(DOWN);c.taps(A);d=cls(r,l,bytes(c.sram),apu=False);d.run_to_frame();d.taps(START);d.taps(A);d.taps(A);d.use_at(15,19);check(d);assert pixels(d)==after
 return dict(edited_tiles=changes,terrain_and_new_lot=True,selection=True,save_roundtrip=True,frames=c.frames+d.frames,instructions=c.instructions+d.instructions)
if __name__=='__main__':
 if '--red' in sys.argv:
  import build_milestone33 as m;test(Machine,m.Stock)
 else:
  import build_milestone34 as m
  out={}
  for n,c,b in [('stock',Machine,m.Stock),('sa1',FastSA1,m.Enhanced)]:out[n]=test(c,b,n=='stock');print(n,out[n],flush=True)
  Path('m34_atlas_report.json').write_text(json.dumps(out,indent=2))
