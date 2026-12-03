#!/usr/bin/env python3
"""M55: preserve M54, upgrade its AIM asset and add three native songs."""
import argparse,hashlib,json,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'milestone54'))
import build_milestone54 as m54
from build_milestone54 import ASM,place,word,patch_unique,hook,m29
from build_prototype import planar
m53=m54.prior
BASE_HASHES={
    (False,False):'0bdf82bb04a0b98b8330409a7d43a1cae8d4274c91a92c0e1efcca7145940bf7',
    (True,False):'cb1a2c2e9dffc4dc356e4e0bc01b5002018c3f800a6b57f17b67b753e49d788b',
    (False,True):'41ca13a62ed493983d2f73a0399f2a5a946ad267bd4c5105d034defdc3107c74',
    (True,True):'e26c50859c6741c83d00a214a8aab9108139dcb546689ced1a42c608230e0fca'}
NEW=(('meltdown_in_mars_house','MELTDOWN IN MARS','MELTDOWN',0x270000),
     ('mi_cora_zone','MI CORA ZONE','MI CORA ZONE',0x280000),
     ('excuses_house','EXCUSES','EXCUSES',0x290000))
TITLES=(*m54.TITLES,*(t[1] for t in NEW))
SHORT=(*m54.SHORT,*(t[2] for t in NEW))
PLAYLIST=(1,2,3,6,7,4,8,9,10,11,12,13,5)
FLOW,SEL=m54.FLOW,m54.SEL
TEXT_START,TABLE_LOW=m54.TEXT_START,m54.TABLE_LOW

def validated(directory,ident,title):
    d=Path(directory);data=(d/(ident+'.bin')).read_bytes()
    r=json.loads((d/(ident+'.json')).read_text())
    assert r['id']==ident and r['title']==title
    assert hashlib.sha256(data).hexdigest()==r['payload_sha256']
    assert len(data)==r['payload_bytes'] and 0<len(data)<0xfe00
    assert r['peak']>1000 and r['active_seconds']>=.8*r['duration_seconds']
    assert r['clip_fraction']<.005 and r['stereo_rms']>20
    return data,r

def load(old,new):
    original=m54.payloads(old)
    aim,r=validated(new,'aim_and_shoot','AIM AND SHOOT')
    comparison=json.loads((Path(new)/'aim-comparison.json').read_text())
    baseline=comparison['baseline'];improved=comparison['improved']
    assert baseline['payload_sha256']==m54.TRACKS[0][4]
    assert improved['payload_sha256']==r['payload_sha256']
    assert improved['emitted_starts']>baseline['emitted_starts'] and improved['lead_starts']>=baseline['lead_starts']
    assert improved['weighted_resampling_error']<baseline['weighted_resampling_error']
    assert improved['same_tick_replaced']==0
    entries=[('aim_and_shoot',TITLES[8],SHORT[8],0x260000,aim)]
    for i in (1,2):
        entries.append((*m54.TRACKS[i][:3],m54.TRACK_START+i*m54.STRIDE,original[i]))
    for ident,title,short,pos in NEW:
        data,_=validated(new,ident,title);entries.append((ident,title,short,pos,data))
    return original,entries

def install_code(rom, labels, enhanced, entries):
    # The original builder explicitly reports free bank-zero space after
    # its eight-byte chapter limits. No other executable banks are used.
    start=labels['chapter_limits']+8-0x8000
    a=ASM();a.b=bytearray(start);a.labels.update(labels)
    E,W,R,L=a.emit,a.word,a.rel,a.label
    def jmp(n):W(0x4c,n)
    def call(n):W(0x20,n)
    def long(n):E(0xbf,n&255,(n>>8)&255,(n>>16)&255)
    L('m55_cursor')
    W(0xad,FLOW);E(0xc9,6);R(0xf0,'m55_jukebox_cursor')
    W(0xad,SEL);jmp(labels['flow_cursor_addr']+3)
    L('m55_jukebox_cursor')
    W(0xad,SEL);E(0xc2,0x20);W(0x29,255)
    E(0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,290)
    W(0x8d,0x2116);E(0xe2,0x20,0x60)

    L('m55_dispatch')
    for i in range(len(entries)):
        E(0xc9,8+i);R(0xd0,f'm55_next{i}');jmp(f'm55_track{i}');L(f'm55_next{i}')
    jmp('native_track3')
    for i,(_,_,_,pos,data) in enumerate(entries):
        # Stock and SA-1 CPU banks map the explicitly reserved physical slots.
        bank=(0x80 if enhanced else 0x40)+(pos-0x200000)//0x8000
        size=len(data)
        p=f'm55_{i}_'
        L(f'm55_track{i}')
        segments=[(bank*0x10000+0x8000,min(size,0x8000))]
        if size>0x8000:
            W(0xe0,0x8000);R(0xb0,p+'second')
            segments.append(((bank+1)*0x10000,size))
        for j,(base,end) in enumerate(segments):
            if j:L(p+'second')
            loop=p+f'loop{j}';ack=p+f'ack{j}';cont=p+f'cont{j}'
            L(loop);long(base);W(0x8d,0x2141);E(0x8a,0x85,34);W(0x8d,0x2140)
            call('apu_ack');R(0xb0,ack);jmp('native_fail')
            L(ack);E(0xe8);W(0xe0,end);R(0xd0,cont)
            if j==len(segments)-1:jmp('native_done_bytes')
            else:E(0xc6,77);R(0xd0,p+'second');jmp('native_yield_chunk')
            L(cont);E(0xc6,77);R(0xd0,loop);jmp('native_yield_chunk')

    L('m55_opt_track')
    # Eight slots fit the existing Options tile tables. Index seven is an
    # explicit Jukebox-track indicator; normal changes return to legacy tracks.
    E(0xc9,8);R(0x90,'m55_opt_default');E(0xc9,8+len(entries));R(0xb0,'m55_opt_default')
    E(0xa9,7,0x60);L('m55_opt_default');E(0xa9,0,0x60)
    L('m55_playlist');a.b.extend(bytes(PLAYLIST))
    end=len(a.b)
    assert end<=0x7fc0, ('bank zero overflow',hex(end))
    place(rom,start,bytes(a.finish()[start:]))
    labels.update(a.labels)
    labels['m55_code_end']=0x8000+end
    hook(rom,labels,'flow_cursor_addr',bytes((0xad,0x21,0x01)),labels['m55_cursor'])
    hook(rom,labels,'native_old4',bytes((0x4c,))+word(labels['native_track3']),labels['m55_dispatch'])
    hook(rom,labels,'opt_track_default',bytes((0xa9,0,0x60)),labels['m55_opt_track'])
    p=labels['flow_counts']-0x8000+6
    assert rom[p]==7
    rom[p]=len(PLAYLIST)
    p=labels['flow_music_pick']-0x8000
    patch_unique(rom,p,p+40,bytes((0xbd,))+word(labels['flow_playlist']),
                 bytes((0xbd,))+word(labels['m55_playlist']))
    return 0x7fc0-end


def install_text(rom):
    tables=(
        ('playing', tuple(('NOW: '+t)[:27] if t else 'NO MUSIC' for t in TITLES),32,7),
        ('music_names', TITLES,32,0),
        ('short', SHORT,16,0),
    )
    position=TEXT_START
    for name,vals,width,palette in tables:
        data=b''.join(m29.words(t,width,palette) for t in vals)
        place(rom,position,data)
        new=TABLE_LOW+position-TEXT_START
        # These three existing indexed DMA readers already select TEXTBANK.
        # Only their exact ADC immediate operands change.
        patch_unique(rom,0,0x7fc0,bytes((0x69,))+word(m29.TABLE[name]),
                     bytes((0x69,))+word(new))
        position+=len(data)
    assert position<=m29.TEXTBANK*0x8000+0x8000


def map_words(rom,state):
    p=m29.MAPBANK*0x8000+(state-1)*2048
    return p,list(struct.unpack_from('<1024H',rom,p))

def clear_descriptions(rom):
    # The original main-menu label descriptions are baked into native tiles.
    # Remove just the small redundant text (palette index 15), preserving
    # button shading, logo and left labels. Reuse existing exact tile patterns;
    # no added VRAM, no changes to the shared art bank or other screen pixels.
    art=m29.ARTDATA
    lookup={art[i:i+32]:128+i//32 for i in range(0,len(art),32)}
    def pixels(w):
        i=(w&1023)-128;assert 0<=i<len(art)//32
        b=art[32*i:32*(i+1)]
        p=[[sum(((b[(bit//2)*16+2*y+bit%2]>>(7-x))&1)<<bit for bit in range(4))
            for x in range(8)] for y in range(8)]
        if w&0x4000:p=[r[::-1] for r in p]
        if w&0x8000:p=p[::-1]
        return p
    def existing(p,palette):
        for q,flip in ((p,0),([r[::-1] for r in p],0x4000),(p[::-1],0x8000),
                       ([r[::-1] for r in p[::-1]],0xc000)):
            k=lookup.get(planar(q))
            if k is not None:return k|palette|flip
        raise AssertionError('cleaned tile not present in shared artwork')
    removed=0
    # The creator page's colour descriptions are meaningful, so keep them.
    for state in (2,3,4):
        pos,a=map_words(rom,state)
        for row,(_,desc) in enumerate(m29.PAGES[state][1]):
            if not desc:continue
            y=9+2*row;left=231-6*len(desc)-8;right=223
            updates={};count=0
            for tx in range(left//8,(right+7)//8):
                idx=y*32+tx;w=a[idx];p=pixels(w);changed=False
                for yy in range(1,8):
                    for xx in range(8):
                        if left<=tx*8+xx<right and p[yy][xx]==15:
                            p[yy][xx]=6;changed=True;count+=1
                if changed:updates[idx]=existing(p,w&0x3c00)
            assert count>0,(state,row,desc)
            for idx,w in updates.items():a[idx]=w
            removed+=1
        rom[pos:pos+2048]=struct.pack('<1024H',*a)
    assert removed==13,removed
    # Header already says PAUSED; keep warnings and dynamic notices elsewhere.
    pos,a=map_words(rom,10)
    # The text was placed at x3 and is 19 characters; guard exact source.
    old=struct.unpack('<19H',m29.words('YOUR LIFE IS PAUSED',19,7))
    i=24*32+3
    assert tuple(a[i:i+19])==old
    a[i:i+19]=struct.unpack('<19H',m29.words('',19,7))
    rom[pos:pos+2048]=struct.pack('<1024H',*a)

def jukebox(rom):
    pos,a=map_words(rom,6)
    def put(x,y,s,n,p=7):a[y*32+x:y*32+x+n]=struct.unpack('<%dH'%n,m29.words(s,n,p))
    for y in range(9,24):put(2,y,'',29)
    for row,track in enumerate(PLAYLIST):
        # Calm white music list, gold cursor and distinct voice action.
        put(3,9+row,'GAMEPLAY VOICES' if track==5 else TITLES[track],28,7 if track==5 else 6)
    put(2,27,'A PLAY  X VOICE  B BACK'.center(28),28)
    rom[pos:pos+2048]=struct.pack('<1024H',*a)
    p=m53.base.VALUE_OFFSET+(6*8+7)*32
    rom[p:p+32]=struct.pack('<16H',*m53.old_words('JUKEBOX TRACK'.center(14),16,6))
    m53.option_row(rom,3,21,2,28,'12 SONGS IN JUKEBOX',4)
    m53.option_row(rom,3,22,2,28,'TRACK CHOICE IS SESSION ONLY',4)
    m53.option_row(rom,3,23,2,28,'',4)
    # Preserve reset discoverability without repeating it on every page.
    m53.option_row(rom,7,23,2,28,'SELECT RESETS CURRENT VALUE',4)

def build(enhanced,original,entries,fast=True):
    # Reproduce the exact M54 reference before modifying the earlier clean
    # builder output. Preserve even the retired M54 AIM payload at $230000.
    reference,_=m54.build(enhanced,original,fast)
    assert hashlib.sha256(reference).hexdigest()==BASE_HASHES[enhanced,fast]
    old,labels=m53.build(enhanced,fast);rom=bytearray(old);labels=dict(labels)
    place(rom,m54.TRACK_START,original[0])
    for _,_,_,pos,data in entries:place(rom,pos,data)
    free=install_code(rom,labels,enhanced,entries)
    install_text(rom);jukebox(rom);clear_descriptions(rom)
    title=bytes(rom[0x7fc0:0x7fd5]);assert title.count(b'M53')==1
    rom[0x7fc0:0x7fd5]=title.replace(b'M53',b'M55')
    m53.rechecksum(rom)
    # Everything other than explicitly replaced code, static map/text and new
    # payload slots is byte-identical to the verified M54 build.
    masked=bytearray(rom)
    ranges=[(0,0x8000),(TEXT_START,TEXT_START+len(TITLES)*160),
            (m53.base.VALUE_OFFSET+(6*8+7)*32,m53.base.VALUE_OFFSET+(6*8+8)*32),
            (m53.base.MAP_OFFSET+3*2048,m53.base.MAP_OFFSET+4*2048),
            (m53.base.MAP_OFFSET+7*2048,m53.base.MAP_OFFSET+8*2048)]
    ranges.extend((m29.MAPBANK*0x8000+(s-1)*2048,m29.MAPBANK*0x8000+s*2048) for s in (2,3,4,6,10))
    ranges.extend((p,p+len(d)) for _,_,_,p,d in entries if p>=0x260000)
    for a,b in ranges:masked[a:b]=reference[a:b]
    assert masked==reference
    assert rom[m54.TRACK_START:m54.TRACK_START+len(original[0])]==original[0]
    assert len(rom)==len(reference)
    print('M55 bank-zero free:',free,flush=True)
    return rom,labels

def main():
    p=argparse.ArgumentParser()
    for n in ('old-tracks','new-tracks','out-dir'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--safe',action='store_true',help='128-byte transfer variant')
    a=p.parse_args();a.out_dir.mkdir(parents=True,exist_ok=True)
    old,entries=load(a.old_tracks,a.new_tracks)
    for name,enhanced in (('stock',False),('sa1',True)):
        r,_=build(enhanced,old,entries,not a.safe)
        path=a.out_dir/f'bore1-m55-{name}.sfc';path.write_bytes(r)
        print(hashlib.sha256(r).hexdigest(),path,flush=True)
if __name__=='__main__':main()
