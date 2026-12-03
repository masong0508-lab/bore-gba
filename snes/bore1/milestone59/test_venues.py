#!/usr/bin/env python3
"""Exercise actual emitted action indexes, existing actions and new GBA services."""
import argparse,json
from pathlib import Path
import build_milestone59 as m
from verify_m28 import Machine,FastSA1,call
from test_milestone4 import CASH,FOOD,REST,WASH,FUN
NEEDS=(FOOD,REST,WASH,FUN)
SHIFTS=0x1a3

def run(baseline,name,model,speed):
    rom,labels=m.build(baseline,name,speed)
    count=len(m.world_data.world.V)
    c=model(rom,labels,apu=False);c.run_to_frame()
    # Execute every legal address and all reserved slots directly through
    # the actual emitted calculation. Catch both the old 256 and 512 wraps.
    for v in range(1,count+1):
        for row in range(8):
            c.mem[m.VEN]=v;c.mem[m.SEL]=row;c.pc=labels['life_venue_normal']
            for _ in range(100):
                if c.pc==labels['m59_action_read']:break
                c.step()
            else:raise AssertionError(('index routine did not terminate',v,row))
            assert c.x==(v-1)*64+row*8 and c.m==8,(v,row,c.x,c.m)
    c=model(rom,labels,apu=False);c.run_to_frame()
    baseline_rom,base_labels=m.load(baseline,name,speed)
    records,old_counts=m.make_actions(baseline_rom,base_labels)
    assert bytes(rom[m.ACTION_POS:m.ACTION_POS+len(records)])==records
    checked=rejected=0
    def invoke(v,row,cash=80,rest=4):
        c.mem[m.FLOW]=16;c.mem[m.VEN]=v;c.mem[m.SEL]=row
        c.mem[CASH]=cash;c.mem[SHIFTS]=0;c.mem[0x1a4]=0
        for p in NEEDS:c.mem[p]=4
        c.mem[REST]=rest
        call(c,'venue_apply')
    for v in range(1,count+1):
        rows=old_counts[v]+len(m.NEW.get(v,()))
        assert rom[labels['venue_counts']-0x8000+v]==rows
        for row in range(rows):
            if v==6 and row==1:continue # original special justice action
            price,fd,rd,wd,fun,work,_,_=records[(v-1)*64+row*8:(v-1)*64+row*8+8]
            invoke(v,row)
            expected=tuple(max(0,min(8,4+d-8)) for d in (fd,rd,wd,fun))
            assert tuple(c.mem[p] for p in NEEDS)==expected,(v,row,expected,tuple(c.mem[p] for p in NEEDS))
            assert c.mem[CASH]==min(99,80-price+(8 if work else 0)),(v,row,price,work,c.mem[CASH])
            assert c.mem[SHIFTS]==int(bool(work)),(v,row,c.mem[SHIFTS])
            checked+=1
            if price:
                invoke(v,row,cash=price-1)
                assert c.mem[CASH]==price-1 and tuple(c.mem[p] for p in NEEDS)==(4,4,4,4)
                assert c.mem[SHIFTS]==0
                rejected+=1
            if work:
                invoke(v,row,rest=1)
                assert c.mem[CASH]==80 and tuple(c.mem[p] for p in NEEDS)==(4,1,4,4)
                assert c.mem[SHIFTS]==0
                rejected+=1
    return {'venue_indexes':count*8,'ordinary_actions':checked,'rejected_actions':rejected,
            'added_actions':sum(map(len,m.NEW.values())),'code_reserve':0xffc0-labels['m59_code_end']}

def main():
    p=argparse.ArgumentParser();p.add_argument('--baseline',type=Path,required=True);p.add_argument('--out-dir',type=Path,required=True)
    a=p.parse_args();a.out_dir.mkdir(parents=True,exist_ok=True)
    result={name:run(a.baseline,name,model,'standard') for name,model in (('stock',Machine),('sa1',FastSA1))}
    (a.out_dir/'venue-actions.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
