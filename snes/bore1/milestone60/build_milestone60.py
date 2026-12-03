#!/usr/bin/env python3
"""M60: port two GBA night services with real clock gating."""
import argparse,hashlib,json,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'milestone59'))
import build_milestone59 as m59
from build_milestone59 import (ASM,place,word,patch_unique,m29,m53,m35,FLOW,SEL,
    TITLES,PLAYLIST,EXTRA,STATUS_SIZE,world_data,VEN,ACTION_POS,ACTION_CPU)
CAPS={'safe':128,'standard':448}
HASHES={
 ('standard','stock'):'49650abff769d88f9e01e70ef504b5762c8de0de7b7ad1fbb76bde4b5e249dee',
 ('standard','sa1'):'1f77957b954ce1e781df7e233c752ddcf3c6e7d4adef17f70f859b43522eacbb',
 ('safe','stock'):'3dd7824610e16d385f64d323d1fe3d9076b6ed14133d90d3738513316ac34bf7',
 ('safe','sa1'):'cd5ee0a8d3afe782086e4cd9597b886ea8f85a34010fb543faa41679d04f5e84',
}
CLOCK=88 # 180 eight-minute ticks per day
NEW={1:(('FOURTH MEAL',8,60,0,0,5,0),),4:(('DJ A SET',0,0,-12,0,10,1),)}
NIGHT_FLAG=2
NIGHT_END,NIGHT_START=30,135
HINT_LOW=0xf200
HINT_POS=m29.TEXTBANK*0x8000+HINT_LOW-0x8000
CLOSED='COME BACK AFTER 6 PM'

def load(directory,name,speed):
    p=Path(directory)/speed/f'bore1-m59-{name}'
    rom=bytearray(p.with_suffix('.sfc').read_bytes());labels=json.loads(p.with_suffix('.labels.json').read_text())
    assert hashlib.sha256(rom).hexdigest()==HASHES[speed,name]
    assert not any(rom[0x290000:0x2a0000])
    for pos,n,h in EXTRA.values():assert hashlib.sha256(rom[pos:pos+n]).hexdigest()==h
    return rom,labels

def encode(entry,flag=0):
    _,price,food,rest,wash,fun,work=entry
    return bytes((price,*(world_data.gain(v)+8 for v in (food,rest,wash,fun)),work,flag,0))

def make_actions(rom,labels):
    count=len(world_data.world.V);p=labels['venue_counts']-0x8000
    counts=list(rom[p:p+count+1])
    expected=[0]+[len(v[4]) for v in world_data.world.V];expected[6]=2
    old=bytes(rom[m59.OLD_POS:m59.OLD_POS+len(world_data.ACT)]);assert old==bytes(world_data.ACT)
    records=bytearray(rom[ACTION_POS:ACTION_POS+count*64])
    for v in range(1,count+1):
        row=bytearray(old[(v-1)*32:v*32])+bytearray(32)
        for i,e in enumerate(m59.NEW.get(v,()),expected[v]):row[i*8:i*8+8]=encode(e)
        expected[v]+=len(m59.NEW.get(v,()))
        assert records[(v-1)*64:v*64]==row
    assert counts==expected
    for v,entries in NEW.items():
        for i,e in enumerate(entries,counts[v]):
            p=(v-1)*64+i*8
            assert i<7 and not any(records[p:p+8])
            records[p:p+8]=encode(e,NIGHT_FLAG)
    return bytes(records),counts

def gate(rom,labels):
    p=labels['m59_action_read']-0x8000
    def long(field):return bytes((0xbf,))+(ACTION_CPU+field).to_bytes(3,'little')
    assert rom[p:p+4]==long(5)
    start=labels['m59_code_end']-0x8000
    a=ASM();a.b=bytearray(start);a.labels.update(labels)
    E,W,R,L=a.emit,a.word,a.rel,a.label
    L('m60_night_gate');a.b.extend(long(6));R(0xf0,'m60_allowed')
    E(0xa5,CLOCK,0xc9,NIGHT_END);R(0x90,'m60_allowed')
    E(0xc9,NIGHT_START);R(0xb0,'m60_allowed')
    E(0xa9,9);W(0x4c,'world_message')
    L('m60_allowed');a.b.extend(long(5));W(0x4c,0x8000+p+4)
    end=len(a.b)
    # M59 SA-1 has 81 bytes; this bounded 28-byte gate leaves 53.
    # Freeze further executable expansion until we reclaim capacity.
    assert end<=0x7fc0-48
    place(rom,start,bytes(a.finish()[start:]))
    labels.update(a.labels);labels['m60_code_end']=end+0x8000
    rom[p:p+4]=bytes((0x4c,))+word(labels['m60_night_gate'])+bytes((0xea,))
    low=world_data.TABLE['venuehint'];pos=38*0x8000+low-0x8000
    old=bytes(rom[pos:pos+9*64])
    # M33 deliberately changed two atlas/editor hints; preserve them.
    expected=bytearray(world_data.TEXT[low-0x8000:low-0x8000+9*64])
    for row,txt in ((2,'A VISIT / X VENUES / Y LAND'),(3,'MOVE IN / Y BUILD LAND')):
        expected[row*64:(row+1)*64]=m29.words(txt,32,7)
    assert old==expected, 'M59 message table differs from M33-preserved source'
    data=old+m29.words(CLOSED,32,7);place(rom,HINT_POS,data)
    lo=labels['world_message']-0x8000;hi=labels['venue_cash']-0x8000
    patch_unique(rom,lo,hi,bytes((0xa9,38,0x8d,4,0x43)),bytes((0xa9,m29.TEXTBANK,0x8d,4,0x43)))
    patch_unique(rom,lo,hi,bytes((0x69,))+word(low),bytes((0x69,))+word(HINT_LOW))
    return (HINT_POS,HINT_POS+len(data))

def menus(rom,labels,counts):
    changes=[]
    for v in range(1,len(counts)):
        page=v+8
        bank=rom[labels['newflow_banks']-0x8000+page]
        low=struct.unpack_from('<H',rom,labels['newflow_addresses']-0x8000+page*2)[0]
        assert bank==world_data.MBANKS[page] and low==world_data.MADDRS[page]
        start=bank*0x8000+low-0x8000
        def put(x,y,n,s,pal=7):
            p=start+(y*32+x)*2;rom[p:p+n*2]=m29.words(s,n,pal);changes.append((p,p+n*2))
        for i,e in enumerate(NEW.get(v,()),counts[v]):
            title,price,*_,work=e
            put(3,9+2*i,28,title+' / '+('WORK' if work else str(price))+' / NIGHT')
        put(1,25,30,'')
        put(1,26,30,('A USE   B BACK' if counts[v] else 'B BACK').center(30))
        if v in NEW:put(3,22,28,'NIGHT: 6 PM - 4 AM',6)
        rom[labels['venue_counts']-0x8000+v]=counts[v]+len(NEW.get(v,()))
    return changes

def build(directory,name,speed='standard'):
    reference,labels=load(directory,name,speed);rom=bytearray(reference);labels=dict(labels)
    data,counts=make_actions(rom,labels);rom[ACTION_POS:ACTION_POS+len(data)]=data
    changes=[(ACTION_POS,ACTION_POS+len(data)),gate(rom,labels),*menus(rom,labels,counts)]
    title=bytes(rom[0x7fc0:0x7fd5]);assert title.count(b'M59')==1
    rom[0x7fc0:0x7fd5]=title.replace(b'M59',b'M60');m53.rechecksum(rom)
    masked=bytearray(rom)
    for lo,hi in [(0,0x8000),*changes]:masked[lo:hi]=reference[lo:hi]
    assert masked==reference
    print(name,speed,'M60 bank-zero free:',0xffc0-labels['m60_code_end'],flush=True)
    return rom,labels

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--baseline',type=Path,required=True);p.add_argument('--out-dir',type=Path,required=True)
    p.add_argument('--speed',choices=CAPS,default='standard')
    a=p.parse_args();a.out_dir.mkdir(parents=True,exist_ok=True)
    for name in ('stock','sa1'):
        r,l=build(a.baseline,name,a.speed)
        path=a.out_dir/f'bore1-m60-{name}.sfc';path.write_bytes(r)
        (a.out_dir/f'bore1-m60-{name}.labels.json').write_text(json.dumps(l,sort_keys=True)+'\n')
        print(hashlib.sha256(r).hexdigest(),path,flush=True)
if __name__=='__main__':main()
