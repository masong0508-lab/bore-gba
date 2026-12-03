#!/usr/bin/env python3
"""M59: expand real venue actions and test a faster native Jukebox transfer."""
import argparse,hashlib,json,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'milestone58'))
import build_milestone58 as m58
import build_milestone31 as world_data
from build_milestone58 import ASM,place,word,patch_unique,m29,m53,m35,FLOW,SEL,TITLES,PLAYLIST,EXTRA,STATUS_SIZE
CAPS={'safe':128,'standard':320,'turbo':448}
HASHES={
 ('standard','stock'):'07cd5d6925610ea7542daa6acccfb47bd32ea1466d25ef68f3526fda554b2f35',
 ('standard','sa1'):'beea6d04e70b2f617e4f88404155763157ac433e21a73ebda0e63443c2d77f47',
 ('safe','stock'):'9744bd8e382e52635ff5c1647e430ab1a71761ddd323e1f9d77e472679231af2',
 ('safe','sa1'):'a3d44512a53a0bdc6bbc85d34d397fdbaed7e33efd5fb1bdbcd196fa12ab4421',
}
# Eight eight-byte action records per venue instead of four. Current pages
# show at most six actions. Use the audited GBA table, not new invented jobs.
VEN=0x132
ACTION_LOW=0xec00
ACTION_POS=m29.TEXTBANK*0x8000+ACTION_LOW-0x8000
ACTION_CPU=m29.TEXTBANK*65536+ACTION_LOW
OLD_CPU=38*65536+world_data.TABLE['actions']
OLD_POS=38*0x8000+world_data.TABLE['actions']-0x8000
NEW={
  1:(('THE MUNCHIES BOX',12,80,0,0,8,0),
     ('WORK THE DRIVE-THRU',0,0,-15,-8,0,1)),
  2:(('PERSONAL TRAINER',0,0,-15,-10,0,1),),
  8:(('OPEN MIC',0,0,-5,0,12,0),),
}

def load(directory,name,speed):
    base='safe' if speed=='safe' else 'standard'
    p=Path(directory)/base/f'bore1-m58-{name}'
    rom=bytearray(p.with_suffix('.sfc').read_bytes())
    labels=json.loads(p.with_suffix('.labels.json').read_text())
    assert hashlib.sha256(rom).hexdigest()==HASHES[base,name],('incorrect M58 baseline',name,base)
    assert not any(rom[0x290000:0x2a0000]),'EXCUSES must remain retired'
    for pos,n,expected in EXTRA.values():
        assert hashlib.sha256(rom[pos:pos+n]).hexdigest()==expected
    return rom,labels

def make_actions(rom,labels):
    old=bytes(rom[OLD_POS:OLD_POS+len(world_data.ACT)])
    assert old==bytes(world_data.ACT),'unexpected historical action records'
    venues=len(world_data.world.V)
    assert len(old)==venues*32
    p=labels['venue_counts']-0x8000
    counts=list(rom[p:p+venues+1])
    expected=[0]+[len(v[4]) for v in world_data.world.V]
    expected[6]=2 # M45 retained bank justice route
    assert counts==expected,(counts,expected)
    records=bytearray()
    for venue in range(1,venues+1):
        row=bytearray(old[(venue-1)*32:venue*32])+bytearray(32)
        for i,entry in enumerate(NEW.get(venue,()),counts[venue]):
            title,price,food,rest,wash,fun,work=entry
            assert i<6 and not any(row[i*8:i*8+8])
            row[i*8:i*8+8]=bytes((price,*(world_data.gain(v)+8 for v in (food,rest,wash,fun)),work,0,0))
        records.extend(row)
    return bytes(records),counts

def install_actions(rom,labels):
    records,counts=make_actions(rom,labels)
    # Keep all old records and labels recoverable in their old locations.
    place(rom,ACTION_POS,records)
    # Replace the old 8-bit intermediate with a fully 16-bit address:
    # (venue-1)*64+selection*8. Keep the existing bank special action,
    # prices, signed need changes, wage/skill/bond rules and messages.
    p=labels['life_venue_normal']-0x8000
    old=bytes((0xad,0x32,1,0x3a,*([0x0a]*5),0x85,19,
               0xad,0x21,1,*([0x0a]*3),0x18,0x65,19,
               0xc2,0x20,0x29,0xff,1,0xaa,0xe2,0x20))
    assert len(old)==28 and rom[p:p+28]==old,('unexpected venue index',rom[p:p+28].hex())
    start=labels['m58_code_end']-0x8000
    tail=bytes((0x0a,0x0a,0x18,0x6d,0x2a,1,0xaa,0xe2,0x20,0x4c))+word(0x8000+p+28)
    assert len(tail)==12 and start+len(tail)<=0x7fc0-64,('code reserve',0x7fc0-start-len(tail))
    place(rom,start,tail)
    # $012A is the existing two-byte menu arithmetic scratch; no new RAM.
    code=bytes((0xc2,0x20,0xad,0x21,1,0x29,0xff,0,
                0x0a,0x0a,0x0a,0x8d,0x2a,1,
                0xad,0x32,1,0x29,0xff,0,0x3a,
                0x0a,0x0a,0x0a,0x0a,0x4c))+word(0x8000+start)
    assert len(code)==28
    rom[p:p+28]=code
    labels['m59_index_tail']=0x8000+start
    labels['m59_action_read']=0x8000+p+28
    labels['m59_code_end']=0x8000+start+len(tail)
    # The seven exact long-indexed reads select the relocated table.
    begin=p+28;end=labels['venue_paid']-0x8000
    for field in range(6):
        before=bytes((0xbf,))+(OLD_CPU+field).to_bytes(3,'little')
        after=bytes((0xbf,))+(ACTION_CPU+field).to_bytes(3,'little')
        window=bytes(rom[begin:end]);assert window.count(before)==(2 if field==5 else 1),(field,window.count(before))
        rom[begin:end]=window.replace(before,after)
    changes=[(ACTION_POS,ACTION_POS+len(records))]
    for venue,new in NEW.items():
        count=counts[venue]
        rom[labels['venue_counts']-0x8000+venue]=count+len(new)
        # Reuse the existing native menu tilemap, art bank and cursor row
        # spacing. New text is ordinary tile glyphs, not baked raster text.
        page=venue+8
        bank=rom[labels['newflow_banks']-0x8000+page]
        addr=struct.unpack_from('<H',rom,labels['newflow_addresses']-0x8000+page*2)[0]
        assert bank==world_data.MBANKS[page] and addr==world_data.MADDRS[page]
        map_pos=bank*0x8000+addr-0x8000
        for i,entry in enumerate(new,count):
            title,price,*_,work=entry
            line=title+' / '+('WORK' if work else str(price))
            assert len(line)<=28
            pos=map_pos+((9+2*i)*32+3)*2
            rom[pos:pos+56]=m29.words(line,28,7)
            changes.append((pos,pos+56))
    return changes

def build(directory,name,speed='standard'):
    assert speed in CAPS
    reference,labels=load(directory,name,speed);rom=bytearray(reference);labels=dict(labels)
    changes=install_actions(rom,labels)
    if speed=='turbo':
        # Two existing bounded chunks; only change their cap from 160 to 224.
        # A full hardware-frame timing gate decides whether 448 is usable.
        p=labels['m57_budget']-0x8000;q=labels['m57_playlist']-0x8000
        patch_unique(rom,p,q,bytes((0xa9,160)),bytes((0xa9,224)))
    title=bytes(rom[0x7fc0:0x7fd5]);assert title.count(b'M58')==1
    rom[0x7fc0:0x7fd5]=title.replace(b'M58',b'M59')
    m53.rechecksum(rom)
    masked=bytearray(rom)
    for lo,hi in [(0,0x8000),*changes]:masked[lo:hi]=reference[lo:hi]
    assert masked==reference,'unexpected modification outside M59 windows'
    assert len(rom)==len(reference)
    print(name,speed,'M59 bank-zero free:',0xffc0-labels['m59_code_end'],flush=True)
    return rom,labels

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--baseline',type=Path,required=True)
    p.add_argument('--out-dir',type=Path,required=True)
    p.add_argument('--speed',choices=CAPS,default='standard')
    a=p.parse_args();a.out_dir.mkdir(parents=True,exist_ok=True)
    for name in ('stock','sa1'):
        r,l=build(a.baseline,name,a.speed)
        path=a.out_dir/f'bore1-m59-{name}.sfc';path.write_bytes(r)
        (a.out_dir/f'bore1-m59-{name}.labels.json').write_text(json.dumps(l,sort_keys=True)+'\n')
        print(hashlib.sha256(r).hexdigest(),path,flush=True)
if __name__=='__main__':main()
