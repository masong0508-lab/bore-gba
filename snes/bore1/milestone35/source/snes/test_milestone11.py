#!/usr/bin/env python3
"""Execute ROM clock controls, fractional time, HUD, and save extension."""
import hashlib,json,sys
from test_milestone6 import Machine
from test_milestone4 import FOOD,REST,WASH,FUN,DAY,CLOCK,FAMILY,PACK,CASH,SCENE,PX
MODE=92; CREDIT=93; CHORD=0x6000
FIELDS=(MODE,CREDIT,CLOCK,88,87,89,90,91)
def test(module):
    rom,labels=module.build(); c=Machine(rom,labels,apu=False);c.run_to_frame()
    assert c.text(26,5,5)=='00:00', 'missing time-of-day HUD'
    assert c.text(25,23,7).strip()=='12 MIN'
    assert c.text(26,22,5)=="Y&SEL"
    family,pack=c.mem[FAMILY],c.mem[PACK]
    for mode,label in [(1,'24 MIN'),(2,'48 MIN'),(3,'PAUSED'),(0,'12 MIN')]:
        c.taps(CHORD);assert c.mem[MODE]==mode
        assert c.text(25,23,7).strip()==label
        assert (c.mem[FAMILY],c.mem[PACK])==(family,pack),'chord changes household or campaign'
    for mode,frames in [(0,240),(1,480),(2,960)]:
        c.mem[MODE]=mode;c.mem[CREDIT]=c.mem[CLOCK]=c.mem[88]=0
        for _ in range(frames-1):c.frame()
        assert c.mem[88]==0
        c.frame();assert c.mem[88]==1 and c.mem[CLOCK]==0 and c.mem[CREDIT]==0
        assert c.text(26,5,5)=='00:08'
    c.mem[MODE]=2;c.mem[CREDIT]=c.mem[CLOCK]=0
    c.frame();c.mem[MODE]=1;c.frame();assert c.mem[CREDIT]==3 and c.mem[CLOCK]==0
    c.mem[MODE]=0;c.frame();assert c.mem[CREDIT]==3 and c.mem[CLOCK]==1
    c.mem[MODE]=3;c.mem[CREDIT]=2;c.mem[CLOCK]=239
    c.mem[88]=179;c.mem[87]=29;c.mem[89]=44;c.mem[90]=59;c.mem[91]=23
    state=tuple(c.mem[p] for p in FIELDS+(DAY,FOOD,REST,WASH,FUN));x=c.mem[PX]
    for _ in range(1000):c.frame()
    c.frame(0x100);assert c.mem[PX]==x+1
    assert tuple(c.mem[p] for p in FIELDS+(DAY,FOOD,REST,WASH,FUN))==state,'pause drains needs or time'
    c.mem[MODE]=0;c.frame();assert c.mem[DAY]==2 and c.mem[88]==0 and c.text(26,5,5)=='00:00'
    c.mem[MODE]=3;c.mem[CREDIT]=2;c.mem[CLOCK]=111;c.mem[88]=112;c.mem[87]=13;c.mem[89]=27;c.mem[90]=31;c.mem[91]=10;c.mem[CASH]=44
    c.taps(0x1000);s=bytes(c.sram);d=Machine(rom,labels,s,apu=False);d.run_to_frame()
    assert tuple(d.mem[p] for p in FIELDS)==tuple(c.mem[p] for p in FIELDS),'timing save lost'
    assert d.mem[CASH]==44 and d.text(26,5,5)=='14:56' and d.text(25,23,7).strip()=='PAUSED'
    import build_milestone10 as previous
    oldrom,oldlabels=previous.build();e=Machine(oldrom,oldlabels,s,apu=False);e.run_to_frame();assert e.mem[CASH]==44
    old=Machine(oldrom,oldlabels,apu=False);old.run_to_frame();old.mem[CASH]=31;old.taps(0x1000)
    f=Machine(rom,labels,bytes(old.sram),apu=False);f.run_to_frame();assert f.mem[CASH]==31 and all(f.mem[p]==0 for p in FIELDS)
    # Invalid extension must not discard valid cash/needs/campaign state.
    bad=bytearray(s);idx=bad[0x100]&1;bad[0x110+idx*64+36]^=0x80
    g=Machine(rom,labels,bad,apu=False);g.run_to_frame();assert g.mem[CASH]==44 and all(g.mem[p]==0 for p in FIELDS)
    assert rom[0x8000:0x48000]==oldrom[0x8000:0x48000]
    return dict(rom_sha256=hashlib.sha256(rom).hexdigest(),modeled_frames=sum(z.frames for z in [c,d,e,old,f,g]),cpu_instructions=sum(z.instructions for z in [c,d,e,old,f,g]),passed=['mode chord and no family/pack side effects','normal/long/epic 240/480/960-frame quantum','fraction carried across mode switches','pause freezes passive needs and time, not movement','midnight wrap and time-of-day display','timing state saved and loaded','M10 legacy save compatibility in both directions','damaged extension keeps valid main save','audio banks byte-exact'])
if __name__=='__main__':
    if '--baseline' in sys.argv:import build_milestone10 as b
    else:import build_milestone11 as b
    print(json.dumps(test(b),indent=2))
