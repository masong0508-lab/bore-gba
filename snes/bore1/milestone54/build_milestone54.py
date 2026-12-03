#!/usr/bin/env python3
"""M54: additive 9-song native jukebox over M53, with guarded ROM patches.

All payloads must match the standalone M53 SPC verification hashes. The
original six tracks and voice payload are not moved or rewritten.
"""
import argparse
import hashlib
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'milestone53'))
import build_milestone53 as prior
from build_prototype import ASM
m29 = prior.base.m29
# physical addresses, all in previously unoccupied upper ROM
TRACK_START = 0x230000
STRIDE = 0x10000
TABLE_LOW = 0xe000
TEXT_START = m29.TEXTBANK*0x8000 + TABLE_LOW - 0x8000
TRACKS = (
    ('aim_and_shoot', 'AIM AND SHOOT', 'AIM AND SHOOT', 43700,
     '269634fef3171e7ac58538307b0fe2620f50574324dd26389b7a447ca122b148'),
    ('amiga_music', 'AMIGA MUSIC', 'AMIGA MUSIC', 44554,
     'c16e1180e0ff53e513e37923f18cbb3167ea16cc9981cdd90e646c667e60f558'),
    ('emergency_hitech', 'EMERGENCY ON THE DANCE FLOOR', 'EMERGENCY', 47624,
     '507df14cdba8bfc1e5f9e18c3975fe5a7301938a7e04008d5fc0efaac503d3a0'),
)
PLAYLIST = (1,2,3,6,7,4,8,9,10,5)
TITLES = (*m29.TITLES, *(t[1] for t in TRACKS))
SHORT = (*m29.SHORT, *(t[2] for t in TRACKS))
assert len(TITLES) == 11 and len(SHORT) == 11
FLOW, SEL = 0x120, 0x121

def payloads(directory):
    result=[]
    for ident, _, _, size, expected in TRACKS:
        data=(Path(directory)/(ident+'.bin')).read_bytes()
        assert len(data)==size and hashlib.sha256(data).hexdigest()==expected, ident
        result.append(data)
    return result

def place(rom, pos, data):
    assert 0 <= pos < pos+len(data) <= len(rom)
    assert not any(rom[pos:pos+len(data)]), ('asset collision', hex(pos))
    rom[pos:pos+len(data)]=data

def word(n):
    return struct.pack('<H', n)

def patch_unique(rom, start, end, before, after):
    assert len(before)==len(after)
    window=bytes(rom[start:end])
    assert window.count(before)==1, ('patch match', before.hex(), window.count(before))
    p=start+window.index(before)
    rom[p:p+len(after)]=after

def hook(rom, labels, label, expected, target):
    p=labels[label]-0x8000
    assert rom[p:p+len(expected)]==expected, (label, rom[p:p+len(expected)].hex())
    assert len(expected)>=3
    rom[p:p+len(expected)]=bytes((0x4c,))+word(target)+bytes((0xea,))*(len(expected)-3)

def install_code(rom, labels, enhanced):
    # The original builder explicitly reports free bank-zero space after
    # its eight-byte chapter limits. No other executable banks are used.
    start=labels['chapter_limits']+8-0x8000
    a=ASM();a.b=bytearray(start);a.labels.update(labels)
    E,W,R,L=a.emit,a.word,a.rel,a.label
    def jmp(n):W(0x4c,n)
    def call(n):W(0x20,n)
    def long(n):E(0xbf,n&255,(n>>8)&255,(n>>16)&255)
    L('m54_cursor')
    W(0xad,FLOW);E(0xc9,6);R(0xf0,'m54_jukebox_cursor')
    W(0xad,SEL);jmp(labels['flow_cursor_addr']+3)
    L('m54_jukebox_cursor')
    W(0xad,SEL);E(0xc2,0x20);W(0x29,255)
    E(0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,290)
    W(0x8d,0x2116);E(0xe2,0x20,0x60)

    L('m54_dispatch')
    for i in range(3):
        E(0xc9,8+i);R(0xd0,f'm54_next{i}');jmp(f'm54_track{i}');L(f'm54_next{i}')
    jmp('native_track3')
    for i,(_,_,_,size,_) in enumerate(TRACKS):
        # Stock LoROM bank $46/$47; SA-1 $86/$87, increasing by two per song.
        bank=(0x80 if enhanced else 0x40)+(TRACK_START-0x200000)//0x8000+2*i
        p=f'm54_{i}_'
        L(f'm54_track{i}');W(0xe0,0x8000);R(0xb0,p+'second')
        for j,(base,end) in enumerate(((bank*0x10000+0x8000,0x8000),((bank+1)*0x10000,size))):
            if j:L(p+'second')
            loop=p+f'loop{j}';ack=p+f'ack{j}';cont=p+f'cont{j}'
            L(loop);long(base);W(0x8d,0x2141);E(0x8a,0x85,34);W(0x8d,0x2140)
            call('apu_ack');R(0xb0,ack);jmp('native_fail')
            L(ack);E(0xe8);W(0xe0,end);R(0xd0,cont)
            if j==1:jmp('native_done_bytes')
            else:E(0xc6,77);R(0xd0,p+'second');jmp('native_yield_chunk')
            L(cont);E(0xc6,77);R(0xd0,loop);jmp('native_yield_chunk')

    L('m54_opt_track')
    # Eight slots fit the existing Options tile tables. Index seven is an
    # explicit Jukebox-track indicator; normal changes return to legacy tracks.
    E(0xc9,8);R(0x90,'m54_opt_default');E(0xc9,11);R(0xb0,'m54_opt_default')
    E(0xa9,7,0x60);L('m54_opt_default');E(0xa9,0,0x60)
    L('m54_playlist');a.b.extend(bytes(PLAYLIST))
    end=len(a.b)
    assert end<=0x7fc0, ('bank zero overflow',hex(end))
    place(rom,start,bytes(a.finish()[start:]))
    labels.update(a.labels)
    labels['m54_code_end']=0x8000+end
    hook(rom,labels,'flow_cursor_addr',bytes((0xad,0x21,0x01)),labels['m54_cursor'])
    hook(rom,labels,'native_old4',bytes((0x4c,))+word(labels['native_track3']),labels['m54_dispatch'])
    hook(rom,labels,'opt_track_default',bytes((0xa9,0,0x60)),labels['m54_opt_track'])
    p=labels['flow_counts']-0x8000+6
    assert rom[p]==7
    rom[p]=len(PLAYLIST)
    p=labels['flow_music_pick']-0x8000
    patch_unique(rom,p,p+40,bytes((0xbd,))+word(labels['flow_playlist']),
                 bytes((0xbd,))+word(labels['m54_playlist']))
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

def install_jukebox(rom):
    start=m29.MAPBANK*0x8000+5*2048
    def put(x,y,s,n,p=7):
        pos=start+(y*32+x)*2
        rom[pos:pos+n*2]=m29.words(s,n,p)
    # Keep the original logo, header and outer frame; one readable line per
    # track, without a second page or overflowing the original eight-row layout.
    for y in range(9,24):put(2,y,'',29)
    for row,track in enumerate(PLAYLIST):
        put(3,9+row,'GAMEPLAY VOICES' if track==5 else TITLES[track],28)
    put(3,21,'A PLAY   X VOICE PREVIEW',27)
    put(2,27,'B BACK'.center(28),28)
    # The fixed Options audio value table has eight slots per setting.
    pos=prior.base.VALUE_OFFSET+(6*8+7)*32
    rom[pos:pos+32]=struct.pack('<16H',*prior.old_words('JUKEBOX TRACK'.center(14),16,6))
    prior.option_row(rom,3,23,2,28,'ALL 9 SONGS IN JUKEBOX',4)

def build(enhanced, data, fast=False):
    old, labels=prior.build(enhanced,fast)
    rom=bytearray(old);labels=dict(labels)
    assert len(data)==3
    for i,blob in enumerate(data):
        assert len(blob)==TRACKS[i][3] and hashlib.sha256(blob).hexdigest()==TRACKS[i][4]
        place(rom,TRACK_START+i*STRIDE,blob)
    free=install_code(rom,labels,enhanced)
    install_text(rom);install_jukebox(rom)
    title=bytes(rom[0x7fc0:0x7fd5]);assert title.count(b'M53')==1
    rom[0x7fc0:0x7fd5]=title.replace(b'M53',b'M54')
    prior.rechecksum(rom)
    assert len(rom)==len(old)
    print('M54 bank-zero free:',free,flush=True)
    return rom,labels

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--tracks',type=Path,required=True);p.add_argument('--out-dir',type=Path,required=True)
    p.add_argument('--fast',action='store_true')
    a=p.parse_args();a.out_dir.mkdir(parents=True,exist_ok=True);data=payloads(a.tracks)
    for name,enhanced in (('stock',False),('sa1',True)):
        rom,_=build(enhanced,data,a.fast)
        path=a.out_dir/f'bore1-m54-{name}.sfc';path.write_bytes(rom)
        print(hashlib.sha256(rom).hexdigest(),path,flush=True)

if __name__=='__main__':main()
