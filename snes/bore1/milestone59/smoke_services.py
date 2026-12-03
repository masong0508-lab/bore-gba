#!/usr/bin/env python3
"""Controller-only native port tests for all four added GBA services."""
import argparse,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('m41_system',HERE.parent/'milestone41/smoke_snes9x.py')
m41=importlib.util.module_from_spec(spec);spec.loader.exec_module(m41)
from test_milestone4 import CASH,FOOD,REST,WASH,FUN

def enter_counter(c,battery,venue):
    # Fresh old-format battery and real navigation for each venue.
    m41.boot(c,battery);m41.atlas(c)
    c.tap('X');assert c.byte(0x120)==15
    for _ in range((venue-1)//6):c.tap('RIGHT')
    for _ in range((venue-1)%6):c.tap('DOWN')
    c.tap('A');assert c.byte(0x132)==venue and c.byte(0x120)==0
    for _ in range(180):
        if c.byte(2)==11:break
        c.run(1,'UP')
    assert c.byte(2)==11
    c.run(12);c.tap('A');assert c.byte(0x120)==16

def select(c,row):
    for _ in range(8):
        if c.byte(0x121)==row:return
        c.tap('DOWN')
    assert c.byte(0x121)==row

def work(c,report,a,tag):
    money=c.byte(CASH);shifts=c.byte(0x1a3);rest=c.byte(REST)
    assert rest>=2,(tag,rest)
    c.tap('A')
    assert c.byte(CASH)>money and c.byte(0x1a3)==shifts+1,(tag,money,shifts)
    c.checkpoint(tag,16,report,a.output)

def main():
    p=argparse.ArgumentParser()
    for n in ('core','rom','output','battery'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--region',choices=('ntsc','pal'),required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    battery=a.battery.read_bytes()
    report={'passed':False,'region':a.region,'screens':{},'rom_sha256':m41.sha(a.rom.read_bytes()),'services':[]}
    try:
        for venue in (1,2,8):
            c=m41.old.legacy.Snes9x(a)
            try:
                enter_counter(c,battery,venue)
                if venue==1:
                    assert 'THE MUNCHIES BOX / 12' in m41.text(c,17)
                    assert 'WORK THE DRIVE-THRU / WORK' in m41.text(c,19)
                    select(c,4)
                    money=c.byte(CASH);food=c.byte(FOOD);assert money>=12
                    c.tap('A');assert c.byte(CASH)==money-12 and c.byte(FOOD)>=food
                    c.checkpoint('munchies-box',16,report,a.output)
                    report['services'].append('THE MUNCHIES BOX')
                    select(c,5);work(c,report,a,'drive-thru-work')
                    report['services'].append('WORK THE DRIVE-THRU')
                elif venue==2:
                    assert 'PERSONAL TRAINER / WORK' in m41.text(c,17)
                    select(c,4);work(c,report,a,'personal-trainer')
                    report['services'].append('PERSONAL TRAINER')
                else:
                    assert 'OPEN MIC / 0' in m41.text(c,17)
                    select(c,4);before=(c.byte(CASH),c.byte(REST),c.byte(FUN))
                    c.tap('A')
                    assert c.byte(CASH)==before[0]
                    assert c.byte(REST)==max(0,before[1]-1)
                    assert c.byte(FUN)==min(8,before[2]+1)
                    c.checkpoint('open-mic',16,report,a.output)
                    report['services'].append('OPEN MIC')
                assert c.save_ram()==battery,'venue action wrote battery without Save'
                c.tap('B');assert c.byte(0x120)==0
            finally:c.close()
        assert len(report['services'])==4
        report['passed']=True
    finally:(a.output/'services-system.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
