"""Regression of actual emitted M31 65816 ROM, independent from art generators."""
import json,struct,sys,types,traceback
from pathlib import Path
import verify_m28 as v
import build_milestone31 as m
import build_milestone28 as prior
import build_milestone29 as m29
import build_milestone24 as m24
import build_milestone26_sa1 as sa
import build_milestone25 as old
import test_milestone5 as apu
from test_milestone4 import PX,PY,SCENE,CASH,FOOD,REST,WASH,FUN
from test_m26_runtime import call
from test_m30 import test,TOWN,LOT,VENUE
A,B,START,UP,DOWN,FLOW,SEL=v.A,v.B,v.START,v.UP,v.DOWN,v.FLOW,v.SEL
PAYLOADS=v.PAYLOADS[:7]

def audio(cls,module):
 apu.PAYLOADS=PAYLOADS
 r,l=module.build();c=cls(r,l);c.run_to_frame();c.taps(START);c.taps(DOWN,2);c.taps(A);assert c.mem[FLOW]==6
 c.ready(1)
 for t in (2,3,6,7,4,5):
  c.taps(DOWN);c.taps(A);c.ready(t);assert bytes(c.apu_upload)==PAYLOADS[t-1],t
 for i in range(30):c.taps(0x40);assert c.apu_ports[2]==i+1,(i,c.apu_ports[2])
 c.taps(0x40);assert c.apu_ports[2]==1
 c.taps(UP);c.taps(A);c.ready(4);assert bytes(c.apu_upload)==m24.AUDIO[3]
 c.taps(B);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN);c.taps(A);assert c.mem[FLOW]==13
 c.taps(A);c.taps(A);assert c.mem[FLOW]==0
 c.taps(START);c.taps(DOWN,5);c.taps(A);c.taps(UP);c.taps(A);c.ready(5);c.taps(B);c.taps(B)
 c.use_at(7,10);assert c.apu_ports[2]==old.KEEP.index(3)+1
 c.taps(START);c.taps(DOWN,5);c.taps(A);c.taps(A);c.ready(1);c.taps(B);c.taps(B)
 assert c.mem[FLOW]==0 and bytes(c.apu_upload)==PAYLOADS[0];assert max(c.upload_frame_sizes)<=128
 for k,d in prior.NEW.items():
  p=prior.NEW_POS[k];assert r[p:p+len(d)]==(bytes(len(d)) if k==8 else d)
 for i in (0,1,3):
  p=sa.TRACK_POS[i] if cls!=v.Machine else m24.AUDIO_OFFSETS[i];assert r[p:p+len(m24.AUDIO[i])]==m24.AUDIO[i]
 return dict(frames=c.frames,instructions=c.instructions,upload_order=c.completed,max_upload_bytes=max(c.upload_frame_sizes),voice_previews=30,gameplay_voice=True,retained_tracks_byte_identical=3,removed_slow=True)

def geometry(cls,module):
 r,l=module.build();c=cls(r,l,apu=False);c.run_to_frame();v.unlock(c)
 n=0
 for venue in range(1,len(m.world.V)+1):
  c.mem[SCENE]=1;c.mem[VENUE]=venue
  for angle in range(4):
   c.mem[98]=angle;call(c,'draw_scene');call(c,'sprite');j=(venue-1)*4+angle;p=(39+venue)*32768+m.RADDRS[j]-0x8000
   assert list(struct.unpack('<480H',r[p:p+960]))==c.vram[224:704],(venue,angle,'map')
   size=m.RLENS[j];dest=m.RDEST[j];assert r[p+960:p+960+size]==struct.pack('<%dH'%(size//2),*c.vram[dest:dest+size//2]),(venue,angle,'art');n+=1
  # rotate back to cached view, verify matching art.
  c.mem[98]=0;call(c,'draw_scene');j=(venue-1)*4;p=(39+venue)*32768+m.RADDRS[j]-0x8000
  assert list(struct.unpack('<480H',r[p:p+960]))==c.vram[224:704]
 # Exhaustively compare the native collision routine with the actual encoded table.
 collisions=0
 for venue in range(1,len(m.world.V)+1):
  c.mem[VENUE]=venue
  for y in range(9,20):
   for x in range(4,28):
    c.mem[PX]=x;c.mem[PY]=y;call(c,'venue_block');assert bool(c.c)==m.world.blocked(venue-1,x,y),(venue,x,y,c.c);collisions+=1
 return dict(venue_views=n,collision_cells=collisions,frames=c.frames,instructions=c.instructions)

def main():
 mode=sys.argv[1]; out={};fail={}
 v.m=m;v.stock=types.SimpleNamespace(**{**vars(old),'build':m.Stock.build});v.enhanced=types.SimpleNamespace(**{**vars(sa),'build':m.Enhanced.build})
 from test_m31 import test as communities
 from test_m31_hud import test as clean_hud
 tests={'audio':audio,'geometry':geometry,'community':communities,'hud':clean_hud}
 if mode in tests:cases=[(n,lambda c=c,b=b:tests[mode](c,b)) for n,c,b in [('stock',v.Machine,m.Stock),('sa1',v.FastSA1,m.Enhanced)]]
 elif mode=='legacy':cases=[('legacy',v.old_suites)]
 elif mode=='sa1':cases=[('worker',v.sa1)]
 elif mode=='flow':cases=[(n,lambda c=c,b=b:test(c,b,n=='stock')) for n,c,b in [('stock',v.Machine,m.Stock),('sa1',v.FastSA1,m.Enhanced)]]
 else:raise ValueError(mode)
 for n,f in cases:
  try:out[n]=f();print(n,'PASS',str(out[n])[:500],flush=True)
  except Exception as e:traceback.print_exc();fail[n]=repr(e);print(n,'FAIL',flush=True)
  Path('m31_'+mode+'_report.json').write_text(json.dumps(dict(passed=out,failed=fail),indent=2,default=str))
 if fail:sys.exit(1)
if __name__=='__main__':main()
