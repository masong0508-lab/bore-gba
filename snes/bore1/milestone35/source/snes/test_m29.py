"""Executable 65816 regression for M29. Run against M28 to demonstrate red."""
import sys,struct,json,hashlib
from pathlib import Path
import verify_m28 as v
import build_milestone28 as old
import build_milestone24 as m24
from test_milestone4 import SCENE,PX,PY,CASH,PACK
from render_m14_preview import draw
A,B,START,UP,DOWN=v.A,v.B,v.START,v.UP,v.DOWN
FLOW,SEL,SAVED=v.FLOW,v.SEL,v.SAVED

def fresh(c):
 c.run_to_frame();c.taps(START);c.taps(A);c.taps(DOWN);c.taps(A);c.taps(DOWN);c.taps(A);assert c.mem[FLOW]==0

def exit_to_main(c,save=False):
 c.taps(START);c.taps(UP);c.taps(A);assert c.mem[FLOW]==11
 if not save:c.taps(DOWN)
 c.taps(A);assert c.mem[FLOW]==2

def test(cls,build,prev,previews=False):
 r,l=build.build();c=cls(r,l,apu=False);fresh(c)
 c.use_at(15,19);assert c.mem[SCENE]==1
 c.mem[PX]=12;c.mem[PY]=16;c.mem[CASH]=43
 c.taps(START);c.taps(DOWN);c.taps(A);assert c.mem[SAVED]
 snap=bytes(c.sram);d=cls(r,l,snap,apu=False);d.run_to_frame();d.taps(START);d.taps(A);d.taps(A)
 assert (d.mem[SCENE],d.mem[PX],d.mem[PY],d.mem[CASH])==(1,12,16,43),'Continue must restore the saved town location'
 # New extension only: corruption must never poison valid legacy life data.
 idx=snap[0x100]&1;bad=bytearray(snap);bad[0x110+idx*64+63]^=1
 e=cls(r,l,bytes(bad),apu=False);e.run_to_frame();e.taps(START);e.taps(A);e.taps(A)
 assert (e.mem[SCENE],e.mem[PX],e.mem[PY],e.mem[CASH])==(0,15,15,43)
 # Browse expansions from the title without accidentally starting a fresh life.
 exit_to_main(d);d.taps(DOWN,4);d.taps(A);assert d.mem[FLOW]==8;d.taps(DOWN,3);d.taps(A)
 assert d.mem[FLOW]==12 and bytes(d.sram)==snap,'Expansion must open details, not start a game'
 assert d.mem[PACK]==0 and d.mem[CASH]==43
 if previews:draw(d,Path('previews')/'Campaign_Details.png')
 d.taps(B);assert d.mem[FLOW]==8 and d.mem[SEL]==3
 d.taps(A);d.taps(A);assert d.mem[FLOW]==0 and d.mem[PACK]==3 and d.mem[CASH]==12 and bytes(d.sram)==snap
 # Old M28 save record must continue normally, with safe home default.
 pr,pl=prev.build();p=cls(pr,pl,apu=False);fresh(p);p.mem[CASH]=25;p.taps(START);p.taps(DOWN);p.taps(A)
 f=cls(r,l,bytes(p.sram),apu=False);f.run_to_frame();f.taps(START);f.taps(A);f.taps(A)
 assert (f.mem[SCENE],f.mem[PX],f.mem[PY],f.mem[CASH])==(0,15,15,25)
 # Stock/SA1 native fast original byte identity, former slow payload is absent.
 pos=old.sa.TRACK_POS[3] if cls!=v.Machine else old.m24.AUDIO_OFFSETS[3]
 assert r[pos:pos+len(m24.AUDIO[3])]==m24.AUDIO[3]
 assert not any(r[old.NEW_POS[8]:old.NEW_POS[8]+len(old.NEW[8])])
 return dict(continue_town=True,corrupt_extension_fallback=True,old_save_compatible=True,browse_expansions=True,explicit_story_start=True,fast_original_bytes=True,slow_payload_removed=True,frames=sum(q.frames for q in (c,d,e,p,f)),instructions=sum(q.instructions for q in (c,d,e,p,f)))
if __name__=='__main__':
 if '--red' in sys.argv: test(v.Machine,old.Stock,old.Stock);sys.exit()
 import build_milestone29 as m
 report={}
 for n,cls,b,p in [('stock',v.Machine,m.Stock,old.Stock),('sa1',v.FastSA1,m.Enhanced,old.Enhanced)]:
  report[n]=test(cls,b,p,n=='stock');print(n,report[n],flush=True)
 Path('m29_continuity.json').write_text(json.dumps(report,indent=2))
