#!/usr/bin/env python3
"""Recheck M8 save recovery, household/pack limits and unchanged native audio."""
import build_milestone8 as b, build_milestone7 as old, test_milestone6 as t, json, hashlib
from test_milestone4 import CASH,PACK,FAMILY
from pathlib import Path

def test():
    rom,labels=b.build();c=t.Machine(rom,labels,apu=False);c.run_to_frame()
    c.taps(0x4000,12);assert c.mem[FAMILY]==8
    c.taps(0x8000,12);assert c.mem[FAMILY]==1
    seen=[]
    for _ in range(5):
        seen.append(c.mem[PACK]);c.taps(0x40);seen.append(c.mem[PACK]);c.taps(0x40);c.taps(0x2000)
    assert set(seen)==set(range(8));assert c.mem[PACK]==0
    c.mem[CASH]=34;c.taps(0x1000);c.mem[CASH]=51;c.taps(0x1000);s=bytes(c.sram)
    d=t.Machine(rom,labels,s,apu=False);d.run_to_frame();assert d.mem[CASH]==51
    bad=bytearray(s);idx=bad[0x100]&1;bad[0x110+idx*64+1]^=0x80
    e=t.Machine(rom,labels,bad,apu=False);e.run_to_frame();assert e.mem[CASH]==34
    m7,_=old.build();assert rom[0x8000:]==m7[0x8000:]
    return {'rom_sha256':hashlib.sha256(rom).hexdigest(),'modeled_frames':sum(x.frames for x in (c,d,e)),'cpu_instructions':sum(x.instructions for x in (c,d,e)),'passed':['eight campaigns accessible','household min and max','SRAM latest record','corrupt newest record fallback','all four audio banks byte-identical to M7']}
if __name__=='__main__':
    r=test();print(json.dumps(r,indent=2));Path(__file__).with_name('m8_save_and_audio_integrity.json').write_text(json.dumps(r,indent=2))
