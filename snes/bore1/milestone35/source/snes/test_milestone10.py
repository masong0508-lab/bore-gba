#!/usr/bin/env python3
"""Life pacing regression: execute emitted 65816 code across two whole days."""
import hashlib,json,sys
from pathlib import Path
from test_milestone6 import Machine
from test_milestone4 import FOOD,REST,WASH,FUN,DAY,CLOCK
PERIODS={FOOD:30,REST:45,WASH:60,FUN:24}  # one 240-frame quantum = 4 seconds at 60 Hz
DAY_PERIOD=180

def test(module):
    rom,labels=module.build();c=Machine(rom,labels,apu=False);c.run_to_frame()
    for _ in range(239):c.frame()
    assert c.mem[CLOCK]==239 and c.mem[DAY]==1
    assert all(c.mem[p]==8 for p in PERIODS)
    c.frame();assert c.mem[CLOCK]==0
    for q in range(1,361):
        if q!=1:c.mem[CLOCK]=239;c.frame()
        assert c.mem[DAY]==1+q//DAY_PERIOD,('day',q,c.mem[DAY])
        for p,period in PERIODS.items():
            assert c.mem[p]==max(0,8-q//period),('need',p,q,c.mem[p])
    c.mem[DAY]=99
    for _ in range(DAY_PERIOD):c.mem[CLOCK]=239;c.frame()
    assert c.mem[DAY]==1 and all(c.mem[p]==0 for p in PERIODS)
    # Full meter after interacting near the end of the decay period has a full new grace interval.
    for _ in range(PERIODS[FOOD]-1):c.mem[CLOCK]=239;c.frame()
    c.mem[CLOCK]=0;c.use_at(7,10);assert c.mem[FOOD]==8
    for _ in range(PERIODS[FOOD]-1):c.mem[CLOCK]=239;c.frame();assert c.mem[FOOD]==8
    c.mem[CLOCK]=239;c.frame();assert c.mem[FOOD]==7
    return dict(rom_sha256=hashlib.sha256(rom).hexdigest(),modeled_frames=c.frames,cpu_instructions=c.instructions,passed=['independent need intervals','240 actual frames per quantum','two day boundaries','day 99 wrap','zero clamp','recovery resets need grace interval'])
if __name__=='__main__':
    if '--baseline' in sys.argv:import build_milestone9 as b
    else:import build_milestone10 as b
    r=test(b);print(json.dumps(r,indent=2));Path(__file__).with_name('m10_clock_test.json').write_text(json.dumps(r,indent=2))
