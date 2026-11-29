"""Exercise everyday player controls after the new title/Play flow, without
unlocking or injecting debug flags. Confirm palette restoration and SRAM safety."""
import json,struct
from pathlib import Path
import build_milestone28 as m
import build_milestone27 as prior
from verify_m28 import Machine,FastSA1,A,B,START,UP,DOWN,FLOW,DEBUG,SEL,SAVED,call
from test_milestone4 import SCENE,PX,PY,FOOD,CASH,FAMILY,PACK
from render_m14_preview import draw

def test(cls,b):
 r,l=b.build();c=cls(r,l,apu=False);c.run_to_frame();c.taps(START);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN);c.taps(A)
 assert c.mem[FLOW]==0 and c.mem[DEBUG]==0 and c.mem[SCENE]==0
 # Original gameplay meter palettes were temporarily borrowed for the menus.
 p=prior.Stock.build();ref=Machine(*p,apu=False);ref.run_to_frame();assert c.cgram[128:160]==ref.cgram[128:160]
 c.mem[FOOD]=1;c.use_at(7,10);assert c.mem[FOOD]==8
 c.taps(0x40);assert c.mem[98]==1
 # Build/buy through the pause menu, not a developer chord.
 c.taps(START);c.taps(DOWN,2);c.taps(A);assert c.mem[110]==1 and c.mem[FLOW]==0;c.taps(B);assert not c.mem[110]
 c.use_at(15,19);assert c.mem[SCENE]==1
 c.mem[CASH]=12;c.mem[FOOD]=1;c.use_at(11,17);assert c.mem[CASH]==10 and c.mem[FOOD]==5
 c.taps(START);c.taps(DOWN,3);c.taps(A);assert c.mem[FLOW]==8;c.taps(DOWN,2);c.taps(A);assert c.mem[FLOW]==0 and c.mem[PACK]==2
 c.taps(START);c.taps(DOWN);c.taps(A);assert c.mem[SAVED]==1
 saved=bytes(c.sram);c.taps(UP,2);c.taps(A);assert c.mem[FLOW]==11;c.taps(DOWN);c.taps(A);assert c.mem[FLOW]==2 and bytes(c.sram)==saved
 # Starting a new life leaves existing saved data intact until explicit save.
 c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN,2);c.taps(A);assert c.mem[FLOW]==0 and c.mem[CASH]==12 and bytes(c.sram)==saved
 c.taps(START);c.taps(UP);c.taps(A);c.taps(DOWN);c.taps(A);assert c.mem[FLOW]==2
 c.taps(A);c.taps(A);assert c.mem[CASH]==10 and c.mem[PACK]==2
 if cls==Machine:draw(c,Path('previews')/'Restored_Life.png')
 return dict(normal_gameplay=True,food=True,rotate=True,build_buy=True,travel=True,cafe=True,story_selection=True,save_and_discard=True,new_life_preserves_saved_life=True,gameplay_palette_restored=True,frames=c.frames,instructions=c.instructions)
if __name__=='__main__':
 a={}
 for n,cls,b in [('stock',Machine,m.Stock),('sa1',FastSA1,m.Enhanced)]:a[n]=test(cls,b);print(n,a[n],flush=True)
 Path('m28_normal_life_report.json').write_text(json.dumps(a,indent=2))
