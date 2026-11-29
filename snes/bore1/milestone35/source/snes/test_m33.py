"""Red/green native land editing and lot construction tests."""
from verify_m28 import Machine,FastSA1,A,B,START,UP,DOWN,FLOW,SEL,call
from test_milestone4 import SCENE,PX,PY,CASH
from test_m32 import layout,LOT,TOWN,HOME,VEN
from pathlib import Path
import json,sys
from render_m14_preview import draw
LAND=0x800;LOTS=0xa40;COUNT=0xac0;CX=0x140;CY=0x141;BRUSH=0x142
Y=0x4000;X=0x40;L=0x20;R=0x10;RIGHT=0x100;LEFT=0x200

def test(cls,b,preview=False):
 r,l=b.build();c=cls(r,l,apu=False);c.run_to_frame();c.taps(START);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN,4);c.taps(A)
 assert c.mem[TOWN]==4 and c.mem[FLOW]==14
 c.taps(Y);assert c.mem[FLOW]==17,'neighborhood must have a functioning land editor'
 assert c.mem[COUNT]==1 and c.mem[LAND]==0
 c.taps(R,5);assert c.mem[BRUSH]==5;c.taps(A);assert c.mem[LAND]==5
 c.taps(RIGHT);c.taps(A);assert c.mem[LAND+1]==5
 c.taps(R,2);c.taps(DOWN);c.taps(A);assert c.mem[LAND+25]==8,'tree must be a live cell decoration'
 # Place a new 3x3 residential lot on clear land; choose at x=1,y=2.
 c.taps(DOWN);c.taps(R,9);assert c.mem[BRUSH]==16;c.taps(A);assert c.mem[COUNT]==2
 assert c.mem[LOTS+8:LOTS+13]==bytes((1,2,3,3,0))
 for y in range(2,5):assert c.mem[LAND+y*24+1:LAND+y*24+4]==bytes((81,)*3)
 # An existing lot cannot be overwritten by a water brush.
 c.taps(L,13);assert c.mem[BRUSH]==3;c.taps(A);assert c.mem[LAND+49]==81
 if preview:draw(c,Path('previews/Neighborhood_Land_Editor.png'))
 c.taps(X);assert c.mem[FLOW]==0 and c.mem[HOME]==1 and c.mem[LOT]==1
 c.mem[CASH]=48;c.taps(START);c.taps(DOWN);c.taps(A)
 d=cls(r,l,bytes(c.sram),apu=False);d.run_to_frame();d.taps(START);d.taps(A);d.taps(A)
 assert d.mem[HOME]==1 and d.mem[LOT]==1 and d.mem[CASH]==48 and d.mem[COUNT]==2
 d.use_at(15,19);d.taps(Y);assert d.mem[FLOW]==17 and d.mem[LAND]==5 and d.mem[LAND+25]==8 and d.mem[LAND+49]==81
 d.taps(B);assert d.mem[FLOW]==14;d.taps(B);assert d.mem[FLOW]==0
 return dict(terrain=True,decor=True,lot_creation=True,lot_protection=True,move_in=True,save_roundtrip=True,frames=c.frames+d.frames,instructions=c.instructions+d.instructions)
if __name__=='__main__':
 if '--red' in sys.argv:
  import build_milestone32 as m;test(Machine,m.Stock)
 else:
  import build_milestone33 as m
  out={}
  for n,cls,b in [('stock',Machine,m.Stock),('sa1',FastSA1,m.Enhanced)]:out[n]=test(cls,b,n=='stock');print(n,out[n],flush=True)
  Path('m33_land_report.json').write_text(json.dumps(out,indent=2))
