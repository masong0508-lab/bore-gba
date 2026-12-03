#!/usr/bin/env python3
"""Natural care route sampled each frame for adaptive M50+ walking cadence."""
import argparse, importlib.util, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('m47_m46_system',HERE.parent/'milestone46/smoke_snes9x.py')
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
m41=old.m41;require,sha=old.require,old.sha
POS,REQUEST,FOOD,LAST=0x1db,0x1e2,0x1ad,0x1d4

def xy(n):return (n%22+5,n//22+9)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('core','rom','output','battery'):p.add_argument('--'+arg,type=Path,required=True)
    p.add_argument('--region',choices=('ntsc','pal'),required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    report={'milestone':51,'region':a.region,'rom_sha256':sha(a.rom.read_bytes()),'screens':{},'passed':False,'positions':[]}
    c=m41.old.legacy.Snes9x(a);battery=a.battery.read_bytes()
    try:
        m41.boot(c,battery);land=c.land_record();require(c.byte(8)==1,'Expected single-resident fixture')
        c.tap('START');c.tap('Y')
        for _ in range(3):c.tap('A')
        c.tap('Y');require(c.byte(8)==2,'Invite failed');c.tap('B');c.tap('B')
        require(c.byte(0x120)==0 and c.byte(POS)<220,'Housemate not spawned')
        start=c.byte(POS);report['start']=xy(start);c.checkpoint('walking-start',0,report,a.output)
        requested=False;moved=False
        for _ in range(7200):
            c.run(1);n=c.byte(POS);r=c.byte(REQUEST);food=c.byte(FOOD)
            if r==1 and not requested:
                require(food<3,'Need restored before arriving');requested=True
                c.checkpoint('meal-request',0,report,a.output)
                c.tap('START');c.tap('Y');c.tap('X');require(c.byte(0x120)==20,'Housemate screen missing')
                require('GOING TO' in m41.text(c,18) and 'MEAL' in m41.text(c,18),'Pending destination not shown')
                p0=c.byte(POS);c.run(120);require(c.byte(POS)==p0 and c.byte(FOOD)==food,'Housemate moved or ate while paused')
                c.checkpoint('meal-queued',20,report,a.output);c.tap('B');c.tap('B');c.tap('B')
            if requested and n!=start and not moved and r==1:
                moved=True;require(food<3,'Care awarded before arrival');c.checkpoint('walking-to-fridge',0,report,a.output)
            if requested and n!=start and (not report['positions'] or report['positions'][-1]!=xy(n)):report['positions'].append(xy(n))
            if c.byte(LAST)==1:
                x,y=xy(c.byte(POS));require(requested and moved,'No visible approach before care')
                require(abs(x-6)+abs(y-9)==1 and c.byte(FOOD)==6 and c.byte(REQUEST)==0,'Care did not finish beside fridge')
                c.checkpoint('care-completed',0,report,a.output);break
        else:raise RuntimeError('No natural meal trip completed')
        c.run(70);require(c.byte(POS)!=n,'Resident did not leave care station')
        require(c.land_record()==land and c.save_ram()==battery,'Unexpected terrain or battery mutation')
        report['passed']=True
    finally:
        c.close();(a.output/'walking-system.json').write_text(json.dumps(report,indent=2)+'\n')
    print('M51 Snes9x natural walking route passed',a.region,flush=True)
if __name__=='__main__':main()
