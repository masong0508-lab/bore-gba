"""M34 music regression: all native audio transfers and reclaimed slow-track storage."""
from verify_m31 import apu,PAYLOADS,prior,m24,sa,old,v,A,B,START,UP,DOWN,FLOW
import m34_atlas_art as art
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
  p=prior.NEW_POS[k]
  if k==8:
   # M34 reuses the formerly empty slow-Tree-Age bank. Verify that the
   # removed payload is absent, and that the replacement atlas data is exact.
   assert r.find(d)==-1
   assert bytes(r[28*32768:28*32768+len(art.lookup())])==art.lookup()
  else:assert r[p:p+len(d)]==d
 for i in (0,1,3):
  p=sa.TRACK_POS[i] if cls!=v.Machine else m24.AUDIO_OFFSETS[i];assert r[p:p+len(m24.AUDIO[i])]==m24.AUDIO[i]
 return dict(frames=c.frames,instructions=c.instructions,upload_order=c.completed,max_upload_bytes=max(c.upload_frame_sizes),voice_previews=30,gameplay_voice=True,retained_tracks_byte_identical=3,removed_slow=True)

