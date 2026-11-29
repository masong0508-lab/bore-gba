"""Native controller tests for exact 2x atlas terrain and camera follow."""
import struct,sys,json
from pathlib import Path
from verify_m28 import Machine,FastSA1,A,B,START,DOWN,FLOW,SEL
from test_m33 import LAND,COUNT,LOTS,Y,R,L,RIGHT
from test_m34 import check,pixels
from render_m14_preview import draw,decode
import m34_atlas_art as art
ZOOM=0x15a;ZX=0x15b;ZY=0x15c

def expanded(tile):
 from build_prototype import planar
 p=decode(tile);big=[[p[y//2][x//2] for x in range(16)] for y in range(16)]
 return b''.join(planar([r[x:x+8] for r in big[y:y+8]]) for y in (0,8) for x in (0,8))

def zoom_check(c,visible=True):
 assert c.mem[FLOW]==14 and c.mem[ZOOM]==1,'R must open close-up neighborhood view'
 x,y=c.mem[ZX],c.mem[ZY];assert 0<=x<=12 and 0<=y<=6
 terrain=art.raster(c.mem[LAND:LAND+576]);want=b''.join(expanded(terrain[(yy*24+xx)*32:(yy*24+xx+1)*32]) for yy in range(y,y+6) for xx in range(x,x+12))
 got=pixels(c);assert got==want,('zoom terrain mismatch',x,y,next((i for i,(a,b) in enumerate(zip(got,want)) if a!=b),None))
 for yy in range(12):
  for xx in range(24):assert c.vram[(7+yy)*32+4+xx]==0x1000+128+(yy//2*12+xx//2)*4+(yy%2)*2+xx%2
 if visible:assert c.oam[1]<224,'selected lot must remain visible'
 # No 32px sprite at y=240 can wrap onto the top of the screen.
 for i in range(17):
  y0=c.oam[i*4+1];assert y0<=(128 if c.mem[0x167] else 120) or y0==224,(i,y0)
 assert c.oam[516]&0xfc==0 # unused slots 17-19 remain small
 # Starter layouts stay well below the PPU 34-tile scanline budget.
 size=16 if c.mem[0x167] else 32
 assert max(sum(c.oam[i*4+1]<=y0<c.oam[i*4+1]+size for i in range(17))*(size//8) for y0 in range(56,152))<=34
 return x,y

def test(cls,mod,preview=False):
 r,l=mod.build();locations=set();count=0;dirty=0
 for style in range(5):
  c=cls(r,l,apu=False);c.run_to_frame();c.taps(START);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN,style);c.taps(A)
  check(c);c.taps(R);locations.add(zoom_check(c));before=pixels(c)
  if preview and style==0:draw(c,Path('previews/M35_Boreville_Closeup.png'))
  for i in range(c.mem[COUNT]):
   assert c.mem[SEL]==i;orig=(c.mem[ZX],c.mem[ZY]);art0=pixels(c);c.taps(DOWN);loc=zoom_check(c);locations.add(loc)
   if loc==orig:assert pixels(c)==art0
   count+=1
  c.taps(L);check(c);assert c.mem[ZOOM]==0
  c.taps(Y);c.taps(R,5);c.taps(A);c.taps(RIGHT);c.taps(A);c.taps(B);check(c);c.taps(R);zoom_check(c)
  if preview and style==4:draw(c,Path('previews/M35_Edited_Closeup.png'))
  dirty+=int.from_bytes(c.mem[0x158:0x15a],'little');c.taps(L);check(c);c.taps(A);assert c.mem[FLOW]==0
 return dict(towns=5,lot_cursor_checks=count,distinct_windows=len(locations),edited_source_tiles=dirty)
if __name__=='__main__':
 if '--red' in sys.argv:import build_milestone34 as m;test(Machine,m.Stock)
 else:
  import build_milestone35 as m
  result={}
  for n,c,b in [('stock',Machine,m.Stock),('sa1',FastSA1,m.Enhanced)]:result[n]=test(c,b,n=='stock');print(n,result[n],flush=True)
  Path('m35_zoom_report.json').write_text(json.dumps(result,indent=2))
