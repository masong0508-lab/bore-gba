#!/usr/bin/env python3
"""Controller-only added GBA food purchase and work shift in native SNES."""
import argparse,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('m41_system',HERE.parent/'milestone41/smoke_snes9x.py')
m41=importlib.util.module_from_spec(spec);spec.loader.exec_module(m41)
from test_milestone4 import CASH,FOOD,REST,WASH

def main():
    p=argparse.ArgumentParser()
    for n in ('core','rom','output','battery'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--region',choices=('ntsc','pal'),required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    c=m41.old.legacy.Snes9x(a);battery=a.battery.read_bytes()
    report={'passed':False,'region':a.region,'screens':{},'rom_sha256':m41.sha(a.rom.read_bytes())}
    try:
        m41.boot(c,battery);m41.atlas(c)
        c.tap('X');assert c.byte(0x120)==15
        c.tap('A');assert c.byte(0x132)==1 and c.byte(0x120)==0
        for _ in range(180):
            if c.byte(2)==11:break
            c.run(1,'UP')
        assert c.byte(2)==11
        c.run(12);c.tap('A');assert c.byte(0x120)==16
        assert 'THE MUNCHIES BOX / 12' in m41.text(c,17)
        assert 'WORK THE DRIVE-THRU / WORK' in m41.text(c,19)
        for _ in range(4):c.tap('DOWN')
        assert c.byte(0x121)==4
        money=c.byte(CASH);food=c.byte(FOOD);assert money>=12
        c.tap('A');assert c.byte(CASH)==money-12 and c.byte(FOOD)>=food
        c.checkpoint('munchies-box',16,report,a.output)
        c.tap('DOWN');assert c.byte(0x121)==5
        money=c.byte(CASH);shifts=c.byte(0x1a3);rest=c.byte(REST)
        assert rest>=2
        c.tap('A');assert c.byte(CASH)>money and c.byte(0x1a3)==shifts+1
        c.checkpoint('drive-thru-work',16,report,a.output)
        assert c.save_ram()==battery,'venue action wrote battery without Save'
        c.tap('B');assert c.byte(0x120)==0
        report['passed']=True
    finally:
        c.close();(a.output/'services-system.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
