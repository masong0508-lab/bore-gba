"""Additional integrity checks for M33's expanded saves and lot construction.
Uses native cartridge code and actual controller paths; no external emulator."""
import json,hashlib,struct
from pathlib import Path
import build_milestone34 as m, build_milestone31 as old
from verify_m28 import Machine,FastSA1,A,B,START,UP,DOWN,FLOW,SEL,call
from test_milestone4 import CASH,SCENE,PX,PY
from test_m32 import LOT,TOWN,HOME,VEN,layout
from test_m33 import LAND,LOTS,COUNT,CX,CY,BRUSH,L,R,X,Y,RIGHT,LEFT

def boot(cls,r,l,sram=None):
 c=cls(r,l,sram,apu=False);c.run_to_frame();return c

def new_blank(c):
 c.taps(START);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN,4);c.taps(A);assert c.mem[FLOW]==14;c.taps(Y);assert c.mem[FLOW]==17

def cont(c):
 c.taps(START);c.taps(A);c.taps(A);assert c.mem[FLOW]==0

def save(c):
 c.taps(START);c.taps(DOWN);c.taps(A)

def test(cls,b):
 r,l=b.build();c=boot(cls,r,l);new_blank(c)
 # Placement of a park: near edge refusal, protected cells, then build and visit.
 c.taps(L);assert c.mem[BRUSH]==17
 c.taps(RIGHT,15);before=bytes(c.mem[LAND:COUNT+1]);c.taps(A);assert bytes(c.mem[LAND:COUNT+1])==before
 c.taps(LEFT,11);c.taps(A);assert c.mem[COUNT]==2 and c.mem[LOTS+8:LOTS+13]==bytes((4,0,3,3,1))
 assert all(c.mem[LAND+yy*24+xx]==97 for yy in range(3) for xx in range(4,7))
 # During move-in a community lot cannot be entered; then choose home.
 c.taps(B);c.taps(DOWN);c.taps(A);assert c.mem[FLOW]==14
 c.taps(UP);c.taps(A);assert c.mem[SCENE]==0 and c.mem[HOME]==0
 c.use_at(15,19);c.taps(DOWN);c.taps(A);assert c.mem[VEN]==19 and c.mem[SCENE]==1
 c.use_at(15,19);c.taps(A);assert c.mem[SCENE]==0
 c.mem[CASH]=39;save(c);s1=bytes(c.sram)
 # Return to game and update map; second save differs. No persistent writes while editing.
 c.taps(B);c.use_at(15,19);c.taps(Y);c.taps(R,5);c.taps(A);assert c.mem[LAND]==5
 assert bytes(c.sram)==s1,'editing should not mutate persistent saves'
 c.taps(B);c.taps(B);c.mem[CASH]=63;save(c);s2=bytes(c.sram)
 idx=s2[0x100]&1;rec=0x110+1536+idx*1024;assert s2[rec]==0xda
 bad=bytearray(s2);bad[rec+1]^=1;d=boot(cls,r,l,bad);cont(d)
 assert d.mem[CASH]==63 and d.mem[COUNT]==1 and d.mem[LAND]==0,'bad map extension must fall back safely without discarding life record'
 # Torn core save must use the older snapshot, including its own lot data.
 torn=bytearray(s2);torn[0x110+idx*64]=0;e=boot(cls,r,l,torn);cont(e)
 assert e.mem[CASH]==39 and e.mem[COUNT]==2 and e.mem[LAND]==0,'older core and land snapshot must match'
 return dict(park_placement=True,edge_rejection=True,park_visit=True,corrupt_map_fallback=True,previous_snapshot=True,unsaved_edit_isolation=True)

def migration():
 r,l=old.Stock.build();c=boot(Machine,r,l);c.taps(START);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(A);c.taps(A);c.mem[CASH]=57;c.mem[112:116]=bytes((11,12,20,17));c.mem[0x106]=2;save(c)
 oldsave=bytes(c.sram)[:2048];assert len(oldsave)==2048
 out={}
 for n,cls,b in [('stock',Machine,m.Stock),('sa1',FastSA1,m.Enhanced)]:
  rr,ll=b.build();d=boot(cls,rr,ll,oldsave);cont(d);assert d.mem[CASH]==57 and layout(d)==(2,11,12,20,17) and d.mem[COUNT]==13;out[n]=True
 return out
if __name__=='__main__':
 out={}
 for n,cls,b in [('stock',Machine,m.Stock),('sa1',FastSA1,m.Enhanced)]:out[n]=test(cls,b);print(n,out[n],flush=True)
 out['migration']=migration();print('migration',out['migration'],flush=True)
 Path('m34_save_integrity.json').write_text(json.dumps(out,indent=2))
