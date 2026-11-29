"""Test freely exploring empty terrain without creating a lot first."""
import sys,json
from pathlib import Path
from verify_m28 import Machine,FastSA1,A,B,START,DOWN,UP,FLOW,SEL
from test_m33 import L,R,RIGHT,LEFT,Y,COUNT
from test_m35_zoom import zoom_check,ZOOM,ZX,ZY
from test_m34 import pixels,check
from render_m14_preview import draw
SELECT=0x2000

def test(cls,b,preview=False):
 r,l=b.build();c=cls(r,l,apu=False);c.run_to_frame();c.taps(START);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN,3);c.taps(A);assert c.mem[COUNT]==1
 c.taps(R);x,y=zoom_check(c);before=pixels(c);selected=c.mem[SEL]
 c.taps(SELECT|RIGHT);assert c.mem[ZX]==x+1,'SELECT plus D-pad must move the camera independently of the lot';assert c.mem[SEL]==selected
 # The selected sprite can leave the view while exploring. Check the actual
 # tile composition using the full raster oracle, without demanding visibility.
 for mask,n in ((RIGHT,15),(DOWN,9),(LEFT,15),(UP,9)):
  c.taps(SELECT|mask,n)
  ex=(12,6) if mask==DOWN else (12,y) if mask==RIGHT else (0,6) if mask==LEFT else (0,0)
  assert (c.mem[ZX],c.mem[ZY])==ex;zoom_check(c,visible=False)
  if preview and mask==DOWN:draw(c,Path('previews/M35_Free_Pan.png'))
  assert c.mem[SEL]==selected and c.mem[FLOW]==14
 c.taps(SELECT);assert (c.mem[ZX],c.mem[ZY])==(x,y);assert pixels(c)==before;zoom_check(c)
 c.taps(L);check(c);c.taps(A);assert c.mem[FLOW]==0
 return dict(bounded_camera=True,selection_unchanged=True,recenter=True,frames=c.frames,instructions=c.instructions)
if __name__=='__main__':
 import build_milestone35 as m
 out={}
 for n,c,b in [('stock',Machine,m.Stock),('sa1',FastSA1,m.Enhanced)]:out[n]=test(c,b,n=='stock');print(n,out[n],flush=True)
 Path('m35_pan_report.json').write_text(json.dumps(out,indent=2))
