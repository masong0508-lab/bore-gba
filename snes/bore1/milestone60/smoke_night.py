#!/usr/bin/env python3
"""Controller-only native night-service checks on the authentic prior save."""
import argparse,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('m59_services',HERE.parent/'milestone59/smoke_services.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
m41=prior.m41
CASH,FOOD,REST,WASH,FUN=prior.CASH,prior.FOOD,prior.REST,prior.WASH,prior.FUN
def main():
    p=argparse.ArgumentParser()
    for n in ('core','rom','output','battery'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--region',choices=('ntsc','pal'),required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True);battery=a.battery.read_bytes()
    report={'passed':False,'region':a.region,'screens':{},'services':[]}
    try:
        for v,row,name,price,work in ((1,6,'FOURTH MEAL',8,0),(4,1,'DJ A SET',0,1)):
            c=m41.old.legacy.Snes9x(a)
            try:
                prior.enter_counter(c,battery,v);prior.select(c,row)
                assert name in m41.text(c,9+row*2)
                assert 'NIGHT: 6 PM - 4 AM' in m41.text(c,22)
                assert 'A USE   B BACK' in m41.text(c,26)
                tick=c.byte(88);assert tick<180
                before=[c.byte(p) for p in (CASH,FOOD,REST,WASH,FUN,0x1a3)]
                assert before[0]>=price and before[2]>=2
                c.tap('A');after=[c.byte(p) for p in (CASH,FOOD,REST,WASH,FUN,0x1a3)]
                if 30<=tick<135:assert after==before and 'COME BACK AFTER 6 PM' in m41.text(c,24)
                else:
                    assert after[0]==before[0]-price+8*work and after[5]==before[5]+work
                assert c.save_ram()==battery
                c.checkpoint(name.lower().replace(' ','-'),16,report,a.output)
                report['services'].append({'name':name,'clock_tick':tick,'allowed':tick<30 or tick>=135})
                c.tap('B');assert c.byte(0x120)==0
            finally:c.close()
        assert len(report['services'])==2;report['passed']=True
    finally:(a.output/'night-services.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
