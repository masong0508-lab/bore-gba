"""Controller-driven neighborhood and venue tests on emitted ROMs."""
from verify_m28 import Machine,FastSA1,A,B,START,UP,DOWN,FLOW,SEL,call
from test_milestone4 import SCENE,PX,PY,CASH,FOOD,REST,WASH,FUN
from pathlib import Path
from render_m14_preview import draw
import json,sys
TOWN=0x130;LOT=0x131;VENUE=0x132

def test(cls,b,preview=False):
 r,l=b.build();c=cls(r,l,apu=False);c.run_to_frame();c.taps(START);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN);c.taps(A)
 assert c.mem[FLOW]==13,'new life must choose a neighborhood before entering a house'
 c.taps(DOWN);c.taps(A);assert (c.mem[FLOW],c.mem[TOWN])==(14,1)
 if preview:draw(c,Path('previews/Neighborhood_Desert.png'))
 c.taps(A);assert (c.mem[FLOW],c.mem[SCENE])==(0,0)
 c.use_at(15,19);assert c.mem[FLOW]==14,'door opens neighborhood instead of teleporting'
 c.taps(0x40);assert c.mem[FLOW]==15
 if preview:draw(c,Path('previews/Venue_Directory.png'))
 c.taps(A);assert (c.mem[FLOW],c.mem[SCENE],c.mem[VENUE])==(0,1,1)
 if preview:draw(c,Path('previews/Taco_Bore.png'))
 c.mem[FOOD]=2;c.mem[CASH]=12;c.use_at(15,11);assert c.mem[FLOW]==16
 if preview:draw(c,Path('previews/Taco_Menu.png'))
 c.taps(A);assert c.mem[CASH]==9 and c.mem[FOOD]>2
 c.taps(B);assert c.mem[FLOW]==0 and c.mem[VENUE]==1
 c.use_at(15,19);assert c.mem[FLOW]==14 and c.mem[VENUE]==0
 c.taps(0x40);c.taps(0x100);assert c.mem[FLOW]==15;c.taps(A);assert c.mem[VENUE]==7
 c.use_at(15,19);c.taps(A);assert c.mem[SCENE]==0
 c.taps(START);c.taps(DOWN);c.taps(A);d=cls(r,l,bytes(c.sram),apu=False);d.run_to_frame();d.taps(START);d.taps(A);d.taps(A);assert d.mem[TOWN]==1
 return dict(frames=c.frames+d.frames,instructions=c.instructions+d.instructions,town=True,venue=True,action=True,save=True)
if __name__=='__main__':
 if '--red' in sys.argv:
  import build_milestone29 as m;test(Machine,m.Stock)
 else:
  import build_milestone30 as m
  a={}
  for name,cls,b in [('stock',Machine,m.Stock),('sa1',FastSA1,m.Enhanced)]:
   a[name]=test(cls,b,name=='stock');print(name,a[name],flush=True)
  Path('m30_neighborhood_report.json').write_text(json.dumps(a,indent=2))
