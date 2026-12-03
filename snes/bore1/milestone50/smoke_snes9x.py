#!/usr/bin/env python3
"""Controller-only direct housemate interaction from a genuine M44 battery."""
import argparse, importlib.util, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('m50_m47_system',HERE.parent/'milestone47/smoke_snes9x.py')
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
m41=old.m41;require,sha=old.require,old.sha
FLOW,SEL,POS,SELECTED,FRIENDSHIP,REST=0x120,0x121,0x1db,0x1d2,0x1b1,5


def move(c,address,target,negative,positive):
    for _ in range(180):
        pos=c.byte(address)
        if pos==target:break
        c.run(1,negative if pos>target else positive)
    c.run(12)
    require(c.byte(address)==target,'Could not approach housemate')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('core','rom','output','battery'):p.add_argument('--'+arg,type=Path,required=True)
    p.add_argument('--region',choices=('ntsc','pal'),required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    report={'milestone':50,'region':a.region,'rom_sha256':sha(a.rom.read_bytes()),'screens':{},'passed':False}
    c=m41.old.legacy.Snes9x(a);battery=a.battery.read_bytes()
    try:
        m41.boot(c,battery);land=c.land_record();require(c.byte(8)==1,'Expected single-resident fixture')
        c.tap('START');c.tap('Y')
        for _ in range(3):c.tap('A')
        c.tap('Y');require(c.byte(8)==2,'Invite failed');c.tap('B');c.tap('B')
        require(c.byte(FLOW)==0 and old.xy(c.byte(POS))==(13,11),'Unexpected companion spawn')
        move(c,0,14,'LEFT','RIGHT');move(c,2,11,'UP','DOWN')
        require(old.xy(c.byte(POS))==(13,11),'Companion left initial position')
        c.checkpoint('approach',0,report,a.output)
        c.tap('A');require([c.byte(p) for p in (FLOW,SEL,SELECTED)]==[20,1,0],'Direct entry failed')
        c.checkpoint('direct-housemate',20,report,a.output)
        before,rest=c.byte(FRIENDSHIP),c.byte(REST);require(rest>0,'Insufficient chat fixture rest')
        c.tap('A');require(c.byte(FRIENDSHIP)==before+1 and c.byte(REST)==rest-1,'Chat did not affect selected companion')
        c.tap('B');require(c.byte(FLOW)==0 and [c.byte(0),c.byte(2)]==[14,11],'Direct Back did not resume play')
        c.tap('START');c.tap('Y');c.tap('X');require([c.byte(FLOW),c.byte(SEL)]==[20,0],'My Sim entry changed')
        c.tap('B');require(c.byte(FLOW)==18,'My Sim Back changed');c.tap('B');c.tap('B')
        require(c.land_record()==land and c.save_ram()==battery,'Unexpected terrain or battery mutation')
        report['passed']=True
    finally:
        c.close();(a.output/'direct-social-system.json').write_text(json.dumps(report,indent=2)+'\n')
    print('M50 Snes9x direct social route passed',a.region,flush=True)
if __name__=='__main__':main()
