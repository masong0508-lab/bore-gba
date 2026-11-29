#!/usr/bin/env python3
"""Execute clinic, unreachable action, and combat feedback in the ROM."""
import hashlib,json,sys
from pathlib import Path
from test_milestone6 import Machine
from test_milestone4 import PACK,PROG,CHAP,TASK,FOOD,REST,WASH,FUN,CASH,SCENE,ENHP,STATUS

def test(module):
    rom,labels=module.build();c=Machine(rom,labels,apu=False);c.run_to_frame()
    c.use_at(15,15);assert c.text(1,27,30).strip()=='NO ACTION IN REACH'
    c.use_at(15,19);assert c.mem[SCENE]==1
    assert c.text(13,8,6)=='CLINIC'
    c.mem[CASH]=12;c.mem[REST]=1;c.mem[WASH]=2
    c.use_at(14,10)
    assert (c.mem[CASH],c.mem[REST],c.mem[WASH])==(7,8,8)
    assert c.text(1,27,30).strip()=='CLINIC / REST AND WASH REFILL'
    assert c.mem[TASK]==0,'clinic must not grant unrelated mission credit'
    c.mem[CASH]=4;c.mem[REST]=2;c.mem[WASH]=3;c.use_at(15,11)
    assert (c.mem[CASH],c.mem[REST],c.mem[WASH])==(4,2,3)
    assert c.text(1,27,30).strip()=='CLINIC COSTS 5 JENES'
    c.use_at(14,11);assert c.mem[CASH]==4 and c.text(1,27,30).strip()=='NO ACTION IN REACH'
    c.taps(0x2000,2);assert c.mem[PACK]==3
    c.mem[REST]=8;c.use_at(23,19);assert c.mem[SCENE]==2
    before=c.mem[ENHP];c.taps(0x80)
    assert c.mem[ENHP]==before and c.text(1,27,30).strip()=='MOVE CLOSER TO THE RIVAL'
    c.taps(0x8000);assert c.mem[SCENE]==1
    return dict(rom_sha256=hashlib.sha256(rom).hexdigest(),modeled_frames=c.frames,cpu_instructions=c.instructions,passed=['empty action feedback','clinic sign and adjacent access','clinic restores rest and wash for five jenes','no unrelated campaign credit','insufficient funds leave state unchanged','diagonal reach rejected','out-of-range combat feedback','safe arena exit'])
if __name__=='__main__':
    if '--baseline' in sys.argv:import build_milestone8 as b
    else:import build_milestone9 as b
    r=test(b);print(json.dumps(r,indent=2))
    if '--baseline' not in sys.argv:Path(__file__).with_name('m9_clinic_test.json').write_text(json.dumps(r,indent=2))
