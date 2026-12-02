#!/usr/bin/env python3
"""Controller-only life progression route, using M44's genuine saved home."""
import argparse, importlib.util, json, subprocess, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('m44_system',HERE.parent/'milestone44/smoke_snes9x.py')
m44=importlib.util.module_from_spec(spec);spec.loader.exec_module(m44)
m43=m44.m43;m41=m44.m41;require,sha=m41.require,m41.sha
FIELDS=tuple(range(0x1a3,0x1a9));SHIFTS,SKILL,BOND,ARRESTS,SERVED,RNG=FIELDS
FLOW,SEL,FAMILY,REST,DAY,CASH,SCENE,VEN,HOME,LOT=0x120,0x121,8,5,9,23,22,306,305,313

def stats(c):return [c.byte(p) for p in FIELDS]+[c.byte(FAMILY)]
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('core','rom','output','battery'):p.add_argument('--'+arg,type=Path,required=True)
    p.add_argument('--region',choices=('ntsc','pal'),required=True);p.add_argument('--resume',action='store_true');a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    report={'milestone':45,'region':a.region,'rom_sha256':sha(a.rom.read_bytes()),'screens':{},'passed':False}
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
            c.checkpoint('housemate-joined',18,report,a.output);c.tap('B');c.tap('B');c.checkpoint('household',0,report,a.output)
            require(c.byte(0x1ab)==family,'Expected new visible housemate count')
            m41.atlas(c);c.tap('X')
            for _ in range(5):c.tap('DOWN')
            c.tap('A');require(c.byte(VEN)==6 and c.byte(SCENE)==1,'Bank not reached')
            for _ in range(120):
                if c.byte(2)<=12:break
                c.run(1,'UP')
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
    print('M45 Snes9x life route passed',a.region,flush=True)
if __name__=='__main__':main()
