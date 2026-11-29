"""Controller-driven independent residential lots, rollback and venue exit."""
from pathlib import Path
import json,sys
from verify_m28 import Machine,FastSA1,A,B,START,UP,DOWN,FLOW,SEL,call
from test_milestone4 import SCENE,PX,PY,CASH
from render_m14_preview import draw
LOT=0x139;THEME=0x106;TOWN=0x130;HOME=0x131;VEN=0x132

def layout(c):return (c.mem[THEME],*c.mem[112:116])
def test(cls,mod,preview=False):
 r,l=mod.build();c=cls(r,l,apu=False);c.run_to_frame();c.taps(START);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(A);c.taps(A)
 assert c.mem[FLOW]==0 and c.mem[SCENE]==0
 old=layout(c);c.mem[112:116]=bytes((11,12,20,17));c.mem[THEME]=2;modified=layout(c)
 c.use_at(15,19);c.taps(DOWN);c.taps(A)
 assert c.mem[LOT]==1 and c.mem[HOME]==0 and layout(c)!=modified,'different lot must have independent layout'
 other=layout(c)
 if preview:draw(c,Path('previews/Residence_Maple2.png'))
 c.mem[112:116]=bytes((13,12,18,17));c.mem[THEME]=3;modified2=layout(c)
 c.use_at(15,19);c.taps(A);assert layout(c)==modified and c.mem[LOT]==0
 if preview:draw(c,Path('previews/Residence_YourPlace.png'))
 c.use_at(15,19);c.taps(DOWN);c.taps(A);assert layout(c)==modified2 and c.mem[LOT]==1
 c.mem[CASH]=41;c.taps(START);c.taps(DOWN);c.taps(A)
 d=cls(r,l,bytes(c.sram),apu=False);d.run_to_frame();d.taps(START);d.taps(A);d.taps(A)
 assert d.mem[LOT]==1 and d.mem[HOME]==0 and layout(d)==modified2 and d.mem[CASH]==41
 d.use_at(15,19);d.taps(A);assert layout(d)==modified
 d.use_at(15,19);d.taps(DOWN,5);d.taps(A);assert d.mem[VEN]==19
 d.use_at(15,19);d.taps(B);assert d.mem[VEN]==19 and d.mem[SCENE]==1,'back returns to exact prior venue'
 # Save from venue and restore both home layouts.
 d.taps(START);d.taps(DOWN);d.taps(A)
 e=cls(r,l,bytes(d.sram),apu=False);e.run_to_frame();e.taps(START);e.taps(A);e.taps(A);assert e.mem[VEN]==19
 e.use_at(15,19);e.taps(A);assert layout(e)==modified
 e.use_at(15,19);e.taps(DOWN);e.taps(A);assert layout(e)==modified2
 return dict(lot_roundtrips=5,venue_cancel=True,save_from_venue=True,layouts=[old,other,modified,modified2],frames=c.frames+d.frames+e.frames,instructions=c.instructions+d.instructions+e.instructions)
if __name__=='__main__':
 import build_milestone31 as old
 if '--red' in sys.argv:test(Machine,old.Stock)
 else:
  import build_milestone32 as m
  out={}
  for n,cls,b in [('stock',Machine,m.Stock),('sa1',FastSA1,m.Enhanced)]:out[n]=test(cls,b,n=='stock');print(n,out[n],flush=True)
  Path('m32_residence_report.json').write_text(json.dumps(out,indent=2))
