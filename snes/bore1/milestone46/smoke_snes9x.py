#!/usr/bin/env python3
"""Controller-only household and life route using the M44 reset battery."""
import argparse, importlib.util, json, subprocess, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('m44_system',HERE.parent/'milestone44/smoke_snes9x.py')
m44=importlib.util.module_from_spec(spec);spec.loader.exec_module(m44)
m43=m44.m43;m41=m44.m41;require,sha=m41.require,m41.sha
FIELDS=tuple(range(0x1a3,0x1a9));SHIFTS,SKILL,BOND,ARRESTS,SERVED,RNG=FIELDS
FLOW,SEL,FAMILY,REST,DAY,CASH,SCENE,VEN,HOME,LOT=0x120,0x121,8,5,9,23,22,306,305,313

ROSTER=0x1ad; SIZE=35; TURN=0x1d0; SELECTED=0x1d2
def members(c):return [c.byte(ROSTER+i) for i in range(SIZE)]
def stats(c):return [c.byte(p) for p in FIELDS]+[c.byte(FAMILY)]+members(c)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('core','rom','output','battery'):p.add_argument('--'+arg,type=Path,required=True)
    p.add_argument('--region',choices=('ntsc','pal'),required=True);p.add_argument('--resume',action='store_true');a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    report={'milestone':46,'region':a.region,'rom_sha256':sha(a.rom.read_bytes()),'screens':{},'passed':False}
    c=m41.old.legacy.Snes9x(a);battery=a.battery.read_bytes()
    try:
        m41.boot(c,battery)
        if a.resume:
            require(stats(c)==json.loads((a.output/'life-stats.json').read_text()),'Saved life counters differ after Continue')
            c.checkpoint('life-continued',0,report,a.output)
        else:
            land=c.land_record();require(stats(c)[:6]==[0,0,0,0,0,117],'M44 battery extension defaults missing')
            c.tap('START');require(c.byte(FLOW)==10,'Pause missing');c.tap('Y');require(c.byte(FLOW)==18,'My Sim shortcut failed')
            c.checkpoint('my-sim',18,report,a.output);require(c.byte(REST)>=3,'Fixture lacks rest for three calls')
            family=c.byte(FAMILY)
            for _ in range(3):c.tap('A')
            require(c.byte(BOND)==3,'Calls did not build bond');c.tap('Y');require(c.byte(FAMILY)==family+1 and c.byte(BOND)==0,'Invite failed')
            c.checkpoint('housemate-joined',18,report,a.output)
            c.tap('X');require(c.byte(FLOW)==20,'Housemate screen not reached')
            initial=members(c);require(initial[:5]==[8,8,8,8,1],'New companion defaults wrong')
            c.tap('A');require(members(c)[4]==2,'Chat did not raise friendship')
            c.checkpoint('individual-needs',20,report,a.output)
            require(members(c)[5:]==initial[5:],'Chat affected another companion')
            c.tap('B');c.tap('B');c.tap('B');c.checkpoint('household',0,report,a.output)
            c.run(1200)
            c.tap('START');c.tap('Y');c.tap('X');require(c.byte(FLOW)==20,'Housemate screen could not reopen')
            require(members(c)[0]<8 and members(c)[4]==2,'Housemate autonomous turn not reflected')
            before=c.byte(CASH);c.tap('X');require(members(c)[0]==8 and c.byte(CASH)==before-1,'Share meal did not work')
            c.checkpoint('meal-shared',20,report,a.output)
            c.tap('B');c.tap('B');c.tap('B')
            require(c.byte(0x1ab)==family,'Expected new visible housemate count')
            m41.atlas(c);c.tap('X')
            for _ in range(5):c.tap('DOWN')
            c.tap('A');require(c.byte(VEN)==6 and c.byte(SCENE)==1,'Bank not reached')
            # M45 stopped at y=12, two cells from the counter at y=10.
            # Interaction is Manhattan distance <=1. Stop exactly at y=11.
            for _ in range(180):
                if c.byte(2)==11:break
                c.run(1,'UP')
            report['bank_approach']=[c.byte(0),c.byte(2)]
            require(report['bank_approach']==[15,11],f'Bank approach failed: {report["bank_approach"]}')
            c.run(12);c.tap('A');require(c.byte(FLOW)==16,'Bank counter not reached')
            c.checkpoint('bank-actions',16,report,a.output);require(c.byte(REST)>=2,'Fixture lacks rest for work')
            c.tap('A');require(c.byte(SHIFTS)==1,'Paid teller shift not recorded')
            c.tap('DOWN');location=[c.byte(i) for i in (SCENE,VEN,HOME,LOT)]
            seen=set()
            for attempt in range(32):
                c.run(1+attempt);c.tap('A');require(c.byte(FLOW)==19,'Chance result did not open');r=c.byte(0x1a9);require(r in (0,1,2),'Invalid justice outcome')
                require([c.byte(i) for i in (SCENE,VEN,HOME,LOT)]==location,'Chance outcome changed venue or residence')
                if r not in seen:c.checkpoint(f'justice-{r}',19,report,a.output)
                seen.add(r);c.tap('B');require(c.byte(FLOW)==16,'Result did not return to bank')
                if c.byte(SEL)==0:c.tap('DOWN')
                if seen=={0,1,2}:break
            require(seen=={0,1,2},'Controller chance sequence did not exercise all outcomes')
            require(c.land_record()==land and c.save_ram()==battery,'Unexpected terrain or battery write')
            c.tap('B');m43.options(c,True);m43.page(c,7);c.tap('A');require('GAME AND OPTIONS SAVED' in m41.text(c,24),'Life save confirmation missing')
            (a.output/'cartridge.srm').write_bytes(c.save_ram());(a.output/'life-stats.json').write_text(json.dumps(stats(c))+'\n')
        report['stats']=stats(c);report['passed']=True
    finally:
        c.close();(a.output/('continue.json' if a.resume else 'life-system.json')).write_text(json.dumps(report,indent=2)+'\n')
    if not a.resume:subprocess.run([sys.executable,__file__,'--core',str(a.core),'--rom',str(a.rom),'--output',str(a.output),'--region',a.region,'--battery',str(a.output/'cartridge.srm'),'--resume'],check=True)
    print('M46 Snes9x life and household route passed',a.region,flush=True)
if __name__=='__main__':main()
