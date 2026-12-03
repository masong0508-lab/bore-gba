#!/usr/bin/env python3
"""M57: remove EXCUSES, hide title music, and accelerate Jukebox-only loading."""
import argparse, hashlib, json, struct, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'milestone55'))
import build_milestone55 as m55
from build_milestone55 import ASM,place,word,patch_unique,hook,m29,m53,map_words,FLOW,SEL,TEXT_START,TABLE_LOW
m35=m53.m35
BASE_HASHES={
    (False,True):'7c87dd2da587017a373e398ebc6142cb0a419c20554e9a6958d733cd475c3547',
    (True,True):'fee5d568de32120f5ff424f7dfec5d0559b44607074a0a03179febe6bbf0e83f',
    (False,False):'b6da939a1298c8121298da3d1cfb059046d295ddf571531334d984d89f114dd7',
    (True,False):'e76d75ef80dc79a9227b6f255a003a88580bd5468a09878c2e1cdf78f99097ac'}
HOT=('hotdamn_rave','HOT DAMN','HOT DAMN',0x2b0000)
# ID 13 is retired (EXCUSES); ID 14 stays reserved for the unfinished
# CYNICAL conversion. Neither ID has a dispatch or an active asset.
TITLES=(*m55.TITLES[:13],'','',HOT[1])
SHORT=(*m55.SHORT[:13],'','',HOT[2])
IDS=(8,9,10,11,12,15)
PLAYLIST=(2,3,6,7,4,8,9,10,11,12,15,5)
CAPS={'safe':128,'balanced':192,'fast':240}
assert len(PLAYLIST)==12 and len(TITLES)==16 and 1 not in PLAYLIST and 13 not in PLAYLIST

def load(old,new):
    original,prior=m55.load(old,new)
    data,_=m55.validated(new,HOT[0],HOT[1])
    return original,prior,(*prior[:5],(*HOT,data))

def install_code(rom, labels, enhanced, entries, speed):
    # The original builder explicitly reports free bank-zero space after
    # its eight-byte chapter limits. No other executable banks are used.
    start=labels['chapter_limits']+8-0x8000
    a=ASM();a.b=bytearray(start);a.labels.update(labels)
    E,W,R,L=a.emit,a.word,a.rel,a.label
    def jmp(n):W(0x4c,n)
    def call(n):W(0x20,n)
    def long(n):E(0xbf,n&255,(n>>8)&255,(n>>16)&255)
    L('m57_cursor')
    W(0xad,FLOW);E(0xc9,6);R(0xf0,'m57_jukebox_cursor')
    W(0xad,SEL);jmp(labels['flow_cursor_addr']+3)
    L('m57_jukebox_cursor')
    W(0xad,SEL);E(0xc2,0x20);W(0x29,255)
    E(0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,290)
    W(0x8d,0x2116);E(0xe2,0x20,0x60)

    # Shared byte-send and IPL acknowledgement tail call. Returns carry to
    # the per-bank loop exactly as before; X remains the upload position.
    L('m57_send');W(0x8d,0x2141);E(0x8a,0x85,34);W(0x8d,0x2140);jmp('apu_ack')
    L('m57_dispatch')
    assert len(entries)==len(IDS)
    for i,track in enumerate(IDS):
        E(0xc9,track);R(0xd0,f'm57_next{i}');jmp(f'm57_track{i}');L(f'm57_next{i}')
    E(0xc9,4);R(0xd0,'m57_invalid_track');jmp('native_track3')
    L('m57_invalid_track');jmp('native_fail')
    for i,(_,_,_,pos,data) in enumerate(entries):
        # Stock and SA-1 CPU banks map the explicitly reserved physical slots.
        bank=(0x80 if enhanced else 0x40)+(pos-0x200000)//0x8000
        size=len(data)
        p=f'm57_{i}_'
        L(f'm57_track{i}')
        segments=[(bank*0x10000+0x8000,min(size,0x8000))]
        if size>0x8000:
            W(0xe0,0x8000);R(0xb0,p+'second')
            segments.append(((bank+1)*0x10000,size))
        for j,(base,end) in enumerate(segments):
            if j:L(p+'second')
            loop=p+f'loop{j}';ack=p+f'ack{j}';cont=p+f'cont{j}'
            L(loop);long(base);call('m57_send');R(0xb0,ack);jmp('native_fail')
            L(ack);E(0xe8);W(0xe0,end);R(0xd0,cont)
            if j==len(segments)-1:jmp('native_done_bytes')
            else:E(0xc6,77);R(0xd0,p+'second');jmp('native_yield_chunk')
            L(cont);E(0xc6,77);R(0xd0,loop);jmp('native_yield_chunk')

    L('m57_opt_track')
    # Eight slots fit the existing Options tile tables. Index seven is an
    # explicit Jukebox-track indicator; normal changes return to legacy tracks.
    E(0xc9,15);R(0xf0,'m57_opt_jukebox');E(0xc9,8);R(0x90,'m57_opt_default');E(0xc9,13);R(0xb0,'m57_opt_default')
    L('m57_opt_jukebox');E(0xa9,7,0x60);L('m57_opt_default');E(0xa9,0,0x60)
    if speed=='fast':
        # Only the lightweight Jukebox gets the larger bounded transfer.
        # Gameplay, title and every other screen keep the proven 192 limit.
        L('m57_budget');E(0xa6,74);W(0xad,FLOW);E(0xc9,6);R(0xd0,'m57_normal_budget')
        E(0xa9,240);R(0x80,'m57_set_budget');L('m57_normal_budget');E(0xa9,192)
        L('m57_set_budget');E(0x85,77);jmp(labels['native_transfer']+6)
    L('m57_playlist');a.b.extend(bytes(PLAYLIST))
    end=len(a.b)
    assert end<=0x7fc0, ('bank zero overflow',hex(end))
    place(rom,start,bytes(a.finish()[start:]))
    labels.update(a.labels)
    labels['m57_code_end']=0x8000+end
    hook(rom,labels,'flow_cursor_addr',bytes((0xad,0x21,0x01)),labels['m57_cursor'])
    hook(rom,labels,'native_old4',bytes((0x4c,))+word(labels['native_track3']),labels['m57_dispatch'])
    hook(rom,labels,'opt_track_default',bytes((0xa9,0,0x60)),labels['m57_opt_track'])
    p=labels['flow_counts']-0x8000+6
    assert rom[p]==7
    rom[p]=len(PLAYLIST)
    p=labels['flow_music_pick']-0x8000
    patch_unique(rom,p,p+40,bytes((0xbd,))+word(labels['flow_playlist']),
                 bytes((0xbd,))+word(labels['m57_playlist']))
    # The status line starts at x3 and can safely display 28 cells (x3..30).
    p=labels['flow_text28']-0x8000
    patch_unique(rom,p,p+24,bytes((0xa9,54,0)),bytes((0xa9,56,0)))
    if speed=='fast':
        hook(rom,labels,'native_transfer',bytes((0xa6,74,0xa9,192,0x85,77)),labels['m57_budget'])
    return 0x7fc0-end



def install_text(rom):
    tables=(
        ('playing', tuple('TITLE MUSIC' if i==1 else t[:28] if t else 'NO MUSIC' for i,t in enumerate(TITLES)),32,7),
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



def jukebox(rom):
    pos,a=map_words(rom,6)
    def put(x,y,s,n,p=7):a[y*32+x:y*32+x+n]=struct.unpack('<%dH'%n,m29.words(s,n,p))
    for y in range(9,24):put(2,y,'',29)
    for row,track in enumerate(PLAYLIST):
        # Calm white music list, gold cursor and distinct voice action.
        put(3,9+row,'GAMEPLAY VOICES' if track==5 else TITLES[track],28,7 if track==5 else 6)
    # Full requested-title line is rendered below the list, without a
    # repeated NOW prefix or truncated long song names. Voice action stays gold.
    put(3,25,'CURRENT TRACK',28,6)
    put(2,27,'A PLAY  X VOICE  B BACK'.center(28),28)
    rom[pos:pos+2048]=struct.pack('<1024H',*a)
    p=m53.base.VALUE_OFFSET+(6*8+7)*32
    rom[p:p+32]=struct.pack('<16H',*m53.old_words('JUKEBOX TRACK'.center(14),16,6))
    m53.option_row(rom,3,21,2,28,'11 SONGS IN JUKEBOX',4)
    m53.option_row(rom,3,22,2,28,'TRACK CHOICE IS SESSION ONLY',4)
    m53.option_row(rom,3,23,2,28,'',4)
    # Preserve reset discoverability without repeating it on every page.
    m53.option_row(rom,7,23,2,28,'SELECT RESETS CURRENT VALUE',4)


def build(enhanced,original,prior,entries,speed='fast'):
    assert speed in CAPS
    fast=speed!='safe'
    reference,_=m55.build(enhanced,original,prior,fast)
    assert hashlib.sha256(reference).hexdigest()==BASE_HASHES[enhanced,fast]
    base,labels=m53.build(enhanced,fast)
    rom=bytearray(reference);labels=dict(labels)
    rom[:0x8000]=base[:0x8000]
    # Remove the EXCUSES payload from active cartridges. The M55 build and
    # source catalog stay byte-reproducible; this is not an archive deletion.
    ident,_,_,pos,data=prior[-1]
    assert ident=='excuses_house' and pos==0x290000 and rom[pos:pos+len(data)]==data
    rom[pos:pos+len(data)]=bytes(len(data))
    hot=entries[-1]
    place(rom,hot[3],hot[-1])
    old_end=TEXT_START+len(m55.TITLES)*160
    rom[TEXT_START:old_end]=bytes(old_end-TEXT_START)
    free=install_code(rom,labels,enhanced,entries,speed)
    assert free>=64,('insufficient executable reserve',free)
    install_text(rom);jukebox(rom)
    title=bytes(rom[0x7fc0:0x7fd5]);assert title.count(b'M53')==1
    rom[0x7fc0:0x7fd5]=title.replace(b'M53',b'M57')
    m53.rechecksum(rom)
    masked=bytearray(rom)
    ranges=[(0,0x8000),(TEXT_START,TEXT_START+len(TITLES)*160),
            (m53.base.MAP_OFFSET+3*2048,m53.base.MAP_OFFSET+4*2048),
            (m29.MAPBANK*0x8000+5*2048,m29.MAPBANK*0x8000+6*2048),
            (pos,pos+len(data)),(hot[3],hot[3]+len(hot[-1]))]
    for a,b in ranges:masked[a:b]=reference[a:b]
    assert masked==reference,'unexpected changes outside M57 reserved windows'
    assert not any(rom[pos:pos+len(data)])
    for _,_,_,p,payload in entries[:5]:
        assert rom[p:p+len(payload)]==reference[p:p+len(payload)]==payload
    assert len(rom)==len(reference)
    print('M57 bank-zero free:',free,flush=True)
    return rom,labels

def main():
    p=argparse.ArgumentParser()
    for n in ('old-tracks','new-tracks','out-dir'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--speed',choices=CAPS,default='fast')
    a=p.parse_args();a.out_dir.mkdir(parents=True,exist_ok=True)
    original,prior,entries=load(a.old_tracks,a.new_tracks)
    for name,enhanced in (('stock',False),('sa1',True)):
        rom,labels=build(enhanced,original,prior,entries,a.speed)
        path=a.out_dir/f'bore1-m57-{name}.sfc';path.write_bytes(rom)
        (a.out_dir/f'bore1-m57-{name}.labels.json').write_text(json.dumps(labels,sort_keys=True)+'\n')
        print(hashlib.sha256(rom).hexdigest(),path,flush=True)
if __name__=='__main__':main()
