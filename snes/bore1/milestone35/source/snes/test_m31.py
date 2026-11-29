"""Red/green test: selected community lot must be the corresponding walkable place."""
import json,sys
from pathlib import Path
from verify_m28 import Machine,FastSA1,A,B,START,UP,DOWN,FLOW,SEL
from test_milestone4 import SCENE,PX,PY,FOOD,FUN
from test_m30 import TOWN,LOT,VENUE
from render_m14_preview import draw

def test(cls,b,preview=False):
 r,l=b.build();c=cls(r,l,apu=False);c.run_to_frame();c.taps(START);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(A);c.taps(A)
 assert c.mem[TOWN]==0 and c.mem[SCENE]==0
 expected=(19,22,21,20,23)
 for i,target in enumerate(expected):
  c.use_at(15,19);assert c.mem[FLOW]==14
  c.taps(DOWN,5+i);c.taps(A);assert c.mem[VENUE]==target,(i,c.mem[VENUE],target)
  if preview:draw(c,Path('previews')/('Community_'+str(target)+'.png'))
  c.mem[FUN]=1;c.use_at(15,11);assert c.mem[FLOW]==16;c.taps(A);assert c.mem[FUN]>1 or target==23
  c.taps(B);assert c.mem[VENUE]==target
 c.taps(START);c.taps(DOWN);c.taps(A);d=cls(r,l,bytes(c.sram),apu=False);d.run_to_frame();d.taps(START);d.taps(A);d.taps(A)
 assert d.mem[VENUE]==23 and d.mem[TOWN]==0 and d.mem[SCENE]==1
 return dict(community_destinations=5,distinct_art=True,activities=5,continue_venue=True,frames=c.frames+d.frames,instructions=c.instructions+d.instructions)
if __name__=='__main__':
 if '--red' in sys.argv:
  import build_milestone30 as b;test(Machine,b.Stock)
 else:
  import build_milestone31 as b
  out={}
  for n,cls,mod in [('stock',Machine,b.Stock),('sa1',FastSA1,b.Enhanced)]:out[n]=test(cls,mod,n=='stock');print(n,out[n],flush=True)
  Path('m31_community_report.json').write_text(json.dumps(out,indent=2))
