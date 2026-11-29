"""Every starter map, every lot marker, and deterministic edited-cell fragments."""
from pathlib import Path
import json,struct,random
from verify_m28 import Machine,FastSA1,A,B,START,DOWN,UP,FLOW,SEL,call
from test_m33 import LAND,LOTS,COUNT,Y
from test_m32 import TOWN
from test_m34 import check,pixels
from render_m14_preview import draw
import build_milestone35 as m
import build_milestone34 as old
import m34_atlas_art as art
from collections import Counter

def test(cls,b,previews=False):
 r,l=b.build();n=0;dirty_count=0;cursor_updates=0
 for style,name in enumerate(m.m.m31.world.TOWNS):
  c=cls(r,l,apu=False);c.run_to_frame();c.taps(START);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN,style);c.taps(A)
  assert c.mem[TOWN]==style;check(c);assert c.mem[old.PATCHES:old.PATCHES+2]==b'\0\0'
  if previews:draw(c,Path('previews')/('Atlas_'+name.replace(' ','_')+'.png'))
  before=pixels(c);count=c.mem[COUNT]
  # Each sprite must be centered on its lot's actual saved geometry.
  for i in range(count):
   x,y,w,h,k=c.mem[LOTS+8*i:LOTS+8*i+5]
   ex=(120+4*(x-y)+2*(w-h))&255;ey=46+2*(x+y)+w+h
   assert tuple(c.oam[(i+1)*4:(i+1)*4+4])==(ex,ey,k*2,0x3f),(name,i)
   assert c.mem[SEL]==i
   assert tuple(c.oam[:4])==(ex,ey,12,0x3f)
   c.taps(DOWN);assert pixels(c)==before;cursor_updates+=1;n+=1
  assert c.mem[SEL]==0
  # The seeded tiles should be patched only where the cell owner changes.
  # Apply all possible normal brushes in model RAM at valid, vacant cells;
  # the controller-driven end-to-end test covers actual painting separately.
  rng=random.Random(334+style);cells=bytearray(c.mem[LAND:LAND+576]);vacant=[i for i,v in enumerate(cells) if v<80];rng.shuffle(vacant)
  codes=[0,1,2,3,4,5,6]+[8*k for k in range(1,9)]
  for i,k in zip(vacant,codes):c.mem[LAND+i]=k
  c.taps(Y);c.taps(B);check(c)
  expect=art.raster(c.mem[LAND:LAND+576]);ndirty=sum(before[i:i+32]!=expect[i:i+32] for i in range(0,len(before),32));assert ndirty>0
  # Some changed cell codes can have identical pixel output; patched tile count
  # may be slightly above actual changed tiles, but never above the ownership bound.
  patched=int.from_bytes(c.mem[old.PATCHES:old.PATCHES+2],'little');assert ndirty<=patched<=len(codes)*4,(name,ndirty,patched)
  dirty_count+=patched
  c.taps(A);assert c.mem[FLOW]==0 and all(c.oam[i*4+1]==240 for i in range(7,17))
 return {'starter_maps':5,'lot_markers':n,'cursor_updates_without_art_redraw':cursor_updates,'patched_tiles_in_brush_stress':dirty_count}
if __name__=='__main__':
 counts=Counter(art.cell(x,y) for x in range(art.X0*8,(art.X0+art.W)*8) for y in range(art.Y0*8,(art.Y0+art.H)*8))
 assert all(counts[x,y]==16 for y in range(24) for x in range(24))
 out={}
 for n,cls,b in [('stock',Machine,m.Stock),('sa1',FastSA1,m.Enhanced)]:out[n]=test(cls,b,n=='stock');print(n,out[n],flush=True)
 Path('m35_all_towns_report.json').write_text(json.dumps(out,indent=2))
