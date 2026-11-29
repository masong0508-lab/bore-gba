"""Actual emitted ROM regression: normal menu flow, native audio, legacy game
checks through the hidden title-screen Konami path, SA1 worker and fallback.
No hardware FPS claims. The model executes the ROM instructions, not a Python
replica of the UI. Each check reports failure without suppressing it."""
import sys,json,hashlib,struct,types,inspect,traceback
from pathlib import Path
import build_milestone28 as m
import build_milestone24 as m24
import build_milestone25 as old
import build_milestone26_sa1 as sa
import verify_m25_stock as v
import verify_m23 as legacy
import test_milestone5 as apu
import test_milestone7 as mus
import test_m26_runtime as worker
from test_milestone4 import Machine as Core,PX,PY,SCENE,CASH,PACK,FOOD,REST,CHAP,TASK,FUN
from render_m14_preview import Machine,draw
from test_m28_flow import verify as flow_test
from test_m24_capacity import verify_scene
from m27_decor import assets as decor_assets,BANKS
from test_m26_runtime import SA1Machine,call
from test_m26_sa1 import header_test
FLOW,SEL,SAVED,DEBUG=m.FLOW,m.SEL,m.SAVED,m.DEBUG
A=0x80; B=0x8000; START=0x1000; UP=0x800; DOWN=0x400
PAYLOADS=[m24.AUDIO[0],m24.AUDIO[1],m.NEW[3],m24.AUDIO[3],old.voice_payload()[0],m.NEW[6],m.NEW[7],m.NEW[8]]
apu.PAYLOADS=PAYLOADS
stock=types.SimpleNamespace(**{**vars(old),'build':m.Stock.build})
enhanced=types.SimpleNamespace(**{**vars(sa),'build':m.Enhanced.build})
# In all tests that intentionally exercise the old developer controls, enter
# through the real title code, rather than writing internal flags in the model.
def unlock(c):
 for p in (UP,UP,DOWN,DOWN,0x200,0x100,0x200,0x100,B,A):c.taps(p)
 assert c.mem[DEBUG]==1 and c.mem[FLOW]==1,(c.mem[DEBUG],c.mem[FLOW])
 c.taps(START);assert c.mem[FLOW]==0
 return c
class FastSA1(SA1Machine):
 def step(self):
  w=self.worker
  if w and w.pc==IDLE and self.iram[0x401]==0:
   self.halt=True
   try:super().step()
   finally:self.halt=False
  else:super().step()
IDLE=sa.worker()[1]['idle']

def audio(cls,module):
 apu.PAYLOADS=PAYLOADS
 r,l=module.build();c=cls(r,l);c.run_to_frame();c.taps(START);c.taps(DOWN,2);c.taps(A);assert c.mem[FLOW]==6
 c.ready(1)
 for t in (2,3,6,7,8,5):
  c.taps(DOWN);c.taps(A);c.ready(t);assert bytes(c.apu_upload)==PAYLOADS[t-1],t
 # Thirty distinct native vocal clips can be selected and previewed.
 for i in range(30):c.taps(0x40);assert c.apu_ports[2]==i+1,(i,c.apu_ports[2])
 c.taps(0x40);assert c.apu_ports[2]==1
 c.taps(0x30);c.ready(4);assert bytes(c.apu_upload)==PAYLOADS[3]
 # Back to regular gameplay with the track selected in the Jukebox.
 c.taps(UP);c.taps(A);c.ready(8);c.taps(B);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN);c.taps(A);assert c.mem[FLOW]==0
 # Normal pause selection, then turn on voices; interact with fridge.
 c.taps(START);c.taps(DOWN,5);c.taps(A);c.taps(UP);c.taps(A);c.ready(5);c.taps(B);c.taps(B)
 c.use_at(7,10);assert c.apu_ports[2]==old.KEEP.index(3)+1
 c.taps(START);c.taps(DOWN,5);c.taps(A);c.taps(A);c.ready(1);c.taps(B);c.taps(B)
 assert c.mem[FLOW]==0 and bytes(c.apu_upload)==PAYLOADS[0]
 assert max(c.upload_frame_sizes)<=128
 for k,d in m.NEW.items():assert r[m.NEW_POS[k]:m.NEW_POS[k]+len(d)]==d
 for i in (0,1,3):
  p=sa.TRACK_POS[i] if cls!=Machine else m24.AUDIO_OFFSETS[i];assert r[p:p+len(m24.AUDIO[i])]==m24.AUDIO[i]
 p=sa.TRACK_POS[2] if cls!=Machine else m24.AUDIO_OFFSETS[2];assert not any(r[p:p+len(m24.AUDIO[2])])
 return dict(frames=c.frames,instructions=c.instructions,upload_order=c.completed,max_upload_bytes=max(c.upload_frame_sizes),voice_previews=30,gameplay_voice=True,retired_sunman_zeroed=True,retained_tracks_byte_identical=3)

def geometry(cls,module):
 r,l=module.build();c=cls(r,l,apu=False);c.run_to_frame();unlock(c)
 n=0
 for s in range(6):
  for view in range(4):
   c.mem[SCENE]=s;c.mem[98]=view;call(c,'draw_scene');verify_scene(c,s,view);n+=1
 data,ad,ln,dst=decor_assets()
 for theme in range(1,4):
  c.mem[0x106]=theme
  for view in range(4):
   c.mem[SCENE]=0;c.mem[98]=view;call(c,'draw_scene');call(c,'sprite');j=(theme-1)*4+view;p=BANKS[theme-1]*0x8000+ad[j]-0x8000
   assert list(struct.unpack('<480H',r[p:p+960]))==c.vram[224:704]
   assert r[p+960:p+960+ln[j]]==struct.pack('<%dH'%(ln[j]//2),*c.vram[dst[j]:dst[j]+ln[j]//2]);n+=1
 c.mem[CASH]=51;c.taps(START);d=cls(r,l,bytes(c.sram),apu=False);d.run_to_frame();unlock(d);assert d.mem[CASH]==51 and d.mem[0x106]==3
 return dict(scene_camera_and_decor_views=n,frames=c.frames+d.frames,legacy_save=True)

def sa1():
 r,l=m.Enhanced.build();header_test(r,l);c=SA1Machine(r,l,apu=False);c.run_to_frame();unlock(c)
 n=worker.test_worker(c)
 rr,ll=m.Stock.build();s=Machine(rr,ll,apu=False);s.run_to_frame();unlock(s)
 count=0
 for scene in (0,1):
  for view in range(4):
   for q in (c,s):q.mem[SCENE]=scene;q.mem[98]=view;call(q,'draw_scene')
   for x,y in ((4,9),(15,15),(24,10),(27,19),(12,14),(19,17)):
    for q in (c,s):q.mem[PX]=x;q.mem[PY]=y;call(q,'sprite')
    # Compare active map and OAM plus all palettes. Unused VRAM may contain
    # older cached menu art, not displayed by the current map.
    assert c.oam==s.oam and c.vram[:896]==s.vram[:896] and c.cgram==s.cgram,(scene,view,x,y)
    count+=1
 c.halt=True
 for q in (c,s):q.mem[PX]=19;q.mem[PY]=14;call(q,'sprite')
 assert c.mem[0x105]==1 and c.oam==s.oam and c.fallbacks
 return dict(worker_cases=n,matched_render_cases=count,timeout_fallback=True,frames=c.frames+s.frames)

def old_suites():
 # Only the first boot of a new M28 machine is redirected through the code;
 # normal player-facing paths are tested independently by flow_test and audio.
 orig=Core.run_to_frame
 def boot(self):
  first=not getattr(self,'m28_legacy_booted',False) and 'flow_show' in self.labels
  if first:self.m28_legacy_booted=True
  orig(self)
  if first:unlock(self)
 Core.run_to_frame=boot
 legacy.b=stock
 furniture=v.adapted(legacy.furniture.test,[("len(rom)==524288","len(rom)==expected_size")])
 community=v.adapted(legacy.community.test,[("l['chapter_limits']+8 < 0xf500","l['chapter_limits']+8 < 0xffc0-512")])
 clock=v.adapted(legacy.m11.test,[("c.text(26,22,5)==\"Y&SEL\"","c.text(26,22,5)==\"X CAM\""),("rom[0x8000:0x48000]==oldrom[0x8000:0x48000]","all(rom[m24.AUDIO_OFFSETS[i]:m24.AUDIO_OFFSETS[i]+len(m24.AUDIO[i])]==m24.AUDIO[i] for i in (0,1,3))")])
 suites=[('legacy_pause',lambda:legacy.interface.test(stock)),('venue_art',legacy.venue_art.test),('community',lambda:community(stock)),('appearance',lambda:legacy.appearance.test(stock)),('furniture',lambda:furniture(stock)),('hud',lambda:legacy.hud.test(stock)),('voxel',lambda:legacy.voxel.test(stock)),('bounds',lambda:legacy.bounds.test(stock)),('town',lambda:legacy.town.test(stock)),('motion',lambda:legacy.motion.test(stock)),('editor',lambda:legacy.editor.test(stock)),('camera',lambda:legacy.cam.test(stock)),('travel',lambda:legacy.iso.test(stock)),('clock',lambda:clock(stock)),('needs',lambda:legacy.m10.test(stock)),('titles',lambda:dict(frames=legacy.m9.test_titles(stock).frames)),('gameplay',lambda:legacy.m6.test(stock)),('clinic',legacy.reach_and_clinic),('save_fallback',legacy.saves)]
 report={};failed={}
 for name,f in suites:
  try:report[name]=f();print(name,'PASS',flush=True)
  except Exception as exc:traceback.print_exc();failed[name]=repr(exc);print(name,'FAIL',flush=True)
  Path('m28_legacy_verification.json').write_text(json.dumps(dict(passed=report,failed=failed),indent=2,default=str))
 Core.run_to_frame=orig
 if failed:raise AssertionError(failed)
 return report

if __name__=='__main__':
 mode=sys.argv[1];out={};fail={}
 tests={'flow':[(n,lambda cls=cls,b=b:flow_test(cls,*b.build(),Path('previews') if cls==Machine else None)) for n,cls,b in [('stock',Machine,m.Stock),('sa1',FastSA1,m.Enhanced)]], 'audio':[(n,lambda cls=cls,b=b:audio(cls,b)) for n,cls,b in [('stock',Machine,m.Stock),('sa1',FastSA1,m.Enhanced)]], 'geometry':[(n,lambda cls=cls,b=b:geometry(cls,b)) for n,cls,b in [('stock',Machine,m.Stock),('sa1',FastSA1,m.Enhanced)]], 'sa1':[('worker',sa1)], 'legacy':[('legacy',old_suites)]}[mode]
 for name,fn in tests:
  try:out[name]=fn();print(name,'PASS',str(out[name])[:500],flush=True)
  except Exception as e:traceback.print_exc();fail[name]=repr(e);print(name,'FAIL',flush=True)
  Path('m28_'+mode+'_report.json').write_text(json.dumps(dict(passed=out,failed=fail),indent=2,default=str))
 if fail:sys.exit(1)
