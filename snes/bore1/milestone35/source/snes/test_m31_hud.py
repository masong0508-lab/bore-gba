"""Normal-life HUD must not display debug music indices or redundant controls."""
import sys,json
from pathlib import Path
from verify_m28 import Machine,FastSA1,A,START,DOWN,FLOW,unlock
from test_milestone4 import FOOD
from render_m14_preview import draw

def test(cls,b,preview=False):
 r,l=b.build();c=cls(r,l,apu=False);c.run_to_frame();c.taps(START);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(A);c.taps(A)
 assert c.mem[FLOW]==0
 assert not c.text(1,4,30).strip(),'normal HUD must hide soundtrack title'
 assert not c.text(1,23,30).strip(),'normal HUD must hide duplicate menu hints'
 assert not c.text(1,24,30).strip(),'normal HUD must hide developer pack/music diagnostics'
 assert not c.text(25,1,2).strip(),'normal HUD must hide audio diagnostics'
 for _ in range(20):c.frame()
 assert not c.text(1,4,30).strip() and not c.text(1,24,30).strip()
 assert c.text(1,2,4)=='FOOD' and c.text(17,3,3)=='FUN'
 assert c.text(1,1,23).strip()=='EAT AT THE FRIDGE'
 if preview:draw(c,Path('previews')/'Life_Clean_HUD.png')
 return dict(normal_hud=True,goals_and_needs_retained=True,frames=c.frames,instructions=c.instructions)
if __name__=='__main__':
 import build_milestone31 as m
 if '--red' in sys.argv:test(Machine,m.Stock)
 else:
  out={}
  for n,c,b in [('stock',Machine,m.Stock),('sa1',FastSA1,m.Enhanced)]:out[n]=test(c,b,n=='stock');print(n,out[n],flush=True)
  Path('m31_hud_report.json').write_text(json.dumps(out,indent=2))
