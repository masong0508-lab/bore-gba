"""Dense edited lot fixture: check PPU scanline tile budget, selection and zoom."""
from pathlib import Path
import json
from verify_m28 import Machine,FastSA1,A,B,START,DOWN,FLOW,SEL
from test_m33 import LAND,COUNT,LOTS,Y,R,L
from test_m35_zoom import zoom_check,ZX,ZY
from render_m14_preview import draw
from test_m35_pan import SELECT
from test_m33 import RIGHT,LEFT,UP
import build_milestone35 as m
# Fourteen disjoint valid residential footprints, including the original home.
DENSE=[(5,5,6,6),(10,1,3,3),(0,1,3,3),(13,6,3,3),(4,12,3,3),(1,11,3,3),(13,2,3,3),(6,2,3,3),(11,12,3,3),(12,9,3,3),(8,11,3,3),(2,5,3,3),(3,1,3,3),(0,8,3,3)]
def test(cls,b,preview=False):
 r,l=b.build();c=cls(r,l,apu=False);c.run_to_frame();c.taps(START);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN,4);c.taps(A);c.taps(Y)
 c.mem[COUNT]=len(DENSE);seen=set()
 for i,(x,y,w,h) in enumerate(DENSE):
  c.mem[LOTS+8*i:LOTS+8*i+8]=bytes((x,y,w,h,0,0,0,0))
  for yy in range(y,y+h):
   for xx in range(x,x+w):
    assert (xx,yy) not in seen;seen.add((xx,yy));c.mem[LAND+24*yy+xx]=80+i
 c.taps(B);c.taps(R)
 # Focus fixture viewport at x=6, y=1; player selection stays on home.
 for var,goal,minus,plus in ((ZX,6,LEFT,RIGHT),(ZY,1,UP,DOWN)):
  while c.mem[var]!=goal:c.taps(SELECT|(minus if c.mem[var]>goal else plus))
 assert c.mem[SEL]==0 and c.mem[FLOW]==14
 assert c.mem[0x167]==1,'dense visible lots must use compact sprite mode'
 assert all(c.oam[512+i]==0 for i in range(5)),'compact sprites must be 16x16'
 # Every in-bounds lot remains selectable and on-screen tiles fit the hardware budget.
 visible=[i for i in range(len(DENSE)+1) if c.oam[i*4+1]<224];assert len(visible)==11,len(visible)
 max_tiles=max(sum(c.oam[i*4+1]<=y<c.oam[i*4+1]+16 for i in visible)*2 for y in range(224));assert max_tiles<=34
 zoom_check(c,visible=True)
 if preview:draw(c,Path('previews/M35_Dense_Neighborhood.png'))
 c.taps(L);assert all(c.oam[512+i]==0 for i in range(5));c.taps(A);assert c.mem[FLOW]==0
 return dict(lots=len(DENSE),visible=10,maximum_sprite_tiles_per_scanline=max_tiles,compact=True)
if __name__=='__main__':
 out={}
 for n,c,b in [('stock',Machine,m.Stock),('sa1',FastSA1,m.Enhanced)]:out[n]=test(c,b,n=='stock');print(n,out[n],flush=True)
 Path('m35_dense_report.json').write_text(json.dumps(out,indent=2))
