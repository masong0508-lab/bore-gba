#!/usr/bin/env python3
"""Validate real emitted CPU instructions and all native upload paths."""
import sys,json,hashlib,struct
from pathlib import Path
import test_milestone6 as m6test
import test_milestone5 as old
import build_milestone6 as baseline
from test_milestone4 import PX,PY,REST,FAMILY,PACK,CASH,SCENE,PROG,CHAP,TASK,HP,ENX,ENY,ENHP,DEFEATS,COOLDOWN
ROOT=Path(__file__).resolve().parent
IDS=(0,31,8,24)
PAYLOADS=[(ROOT/f'track_{i}.bin').read_bytes() for i in IDS]
class Machine(m6test.Machine):
    def track_name(self):return self.text(1,4,30).strip()

def test(module):
    old.PAYLOADS=PAYLOADS
    rom,labels=module.build();c=Machine(rom,labels);c.run_to_frame()
    assert c.track_name()=='THE DIPPER MAN','visible music title missing'
    c.ready(1);assert c.completed==[1]
    c.taps(0x10);assert c.mem[21]==2 and c.track_name()=='THE TICKING BOMB'
    c.ready(2);c.taps(0x10);assert c.mem[21]==3 and c.track_name()=='SUNMAN SUNRISE'
    # Continue interacting while transferring the next complete song.
    c.use_at(7,10);assert c.mem[TASK]==1
    c.ready(3);assert c.apu_upload==PAYLOADS[2]
    c.taps(0x10);c.ready(1);assert c.mem[21]==1
    c.taps(0x20);c.ready(3);assert c.mem[21]==3
    c.taps(0x30);assert c.mem[21]==4 and c.track_name()=='TREE-AGE FAST / ORIGINAL'
    c.ready(4);assert c.apu_upload==PAYLOADS[3]
    c.taps(0x20);c.ready(3);assert c.completed==[1,2,3,1,3,4,3]
    # Fight in all four maps and win one full three-rival challenge.
    c.use_at(15,19);assert c.mem[SCENE]==1
    c.taps(0x2000,2);assert c.mem[PACK]==3
    c.mem[REST]=8;c.use_at(23,19);assert c.mem[SCENE]==2 and c.mem[HP]==6
    for _ in range(1200):
        if c.mem[SCENE]<2:break
        dx=c.mem[ENX]-c.mem[PX];dy=c.mem[ENY]-c.mem[PY]
        if abs(dx)+abs(dy)<=2:
            if c.mem[COOLDOWN]==0:c.taps(0x80)
            else:c.frame()
        else:c.frame(0x100 if dx>0 else 0x200 if dx<0 else 0x400 if dy>0 else 0x800)
    assert c.mem[SCENE]==1 and c.mem[TASK+3]==1 and c.mem[DEFEATS]==3,(c.mem[SCENE],c.mem[HP],c.mem[DEFEATS])
    c.taps(0x80);assert c.mem[CHAP+3]==1
    for chapter in range(4):
        c.mem[CHAP+3]=chapter;c.mem[PROG+3]=0;c.mem[REST]=8;c.taps(0x80);assert c.mem[SCENE]==2+chapter
        c.taps(0x8000);assert c.mem[SCENE]==1 and c.mem[FAMILY]==1
    # Reverify optional MSU and missing-APU fail-safe on the latest ROM.
    m=Machine(rom,labels,msu=True);m.run_to_frame();m.ready(1);assert m.io[0x2007]==3 and m.apu_ports[1]==1
    f=Machine(rom,labels,msu=True,media_error=True);f.run_to_frame();f.ready(1);assert f.apu_ports[1]==0
    no=Machine(rom,labels,apu=False);no.run_to_frame();[no.frame() for _ in range(245)];assert no.mem[72]==0 and no.mem[33]==0
    assert sum(rom)&65535==struct.unpack_from('<H',rom,0x7fde)[0]
    assert len(rom)==0x80000 and max(c.upload_frame_sizes)<=128
    for idx,p in enumerate(PAYLOADS):assert rom[(2*idx+1)*0x8000:(2*idx+1)*0x8000+len(p)]==p
    return dict(rom_sha256=hashlib.sha256(rom).hexdigest(),rom_bytes=len(rom),track_ids=IDS,track_payload_bytes=list(map(len,PAYLOADS)),upload_sequence=c.completed,max_upload_bytes_per_frame=max(c.upload_frame_sizes),modeled_frames=sum(x.frames for x in [c,m,f,no]),cpu_instructions=sum(x.instructions for x in [c,m,f,no]),passed=['named native track HUD','forward track wrap','backward track wrap','hidden original chord','all 4 full native byte transfers','activity during transfer','three-rival combat','four arena maps','MSU fallback','APU timeout','ROM checksums and data ranges'])
if __name__=='__main__':
    if '--baseline' in sys.argv:test(baseline)
    else:
        import build_milestone7 as m7
        result=test(m7);(ROOT/'m7_test.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
