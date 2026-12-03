#!/usr/bin/env python3
"""M58: truthful native loading status and a separately gated 320-byte mode."""
import argparse,hashlib,json,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'milestone57'))
import build_milestone57 as m57
from build_milestone57 import ASM,place,word,patch_unique,hook,m29,m53,FLOW,SEL,TEXT_START,TABLE_LOW
m35=m53.m35
PLAYLIST=m57.PLAYLIST
TITLES=m57.TITLES
CAPS={'safe':128,'standard':240,'turbo':320}
HASHES={
    ('standard','stock'):'60e8001a833a52cf5a7210738c39528f82f1a8669f230b40e991761d70848d6d',
    ('standard','sa1'):'071c8ee831ebd51f399da8adb2960c86842b3bcf87eca1bd79a14cced06e36e7',
    ('safe','stock'):'ffed36bf4d39564bd1adecc0ee716438723a3fd7794dd26edb023a10f02b6a7a',
    ('safe','sa1'):'e61a9734fff1cc146dbd4aabc6f2cb46b79cc37261f912f6c301abe099a6d4f7',
}
# M47 ends at $01F9; this is transient, initialized by Jukebox entry.
STATUS_CACHE=0x01fa
STATUS_TEXT=('AUDIO UNAVAILABLE','LOADING','PLAYING','VOICE MODE')
STATUS_LOW=TABLE_LOW+len(TITLES)*160
STATUS_POS=TEXT_START+len(TITLES)*160
STATUS_SIZE=36
# Exact previously verified M57 audio payloads, not new conversions.
EXTRA={
    8:(0x260000,51257,'10934a85f702855b93f86650fc815b92eedef379253c2e6f757b0f666bdb108f'),
    9:(0x240000,44554,'c16e1180e0ff53e513e37923f18cbb3167ea16cc9981cdd90e646c667e60f558'),
    10:(0x250000,47624,'507df14cdba8bfc1e5f9e18c3975fe5a7301938a7e04008d5fc0efaac503d3a0'),
    11:(0x270000,52535,'b0945ff2fd5a8d8ca6c642cf902c581190a960f0f01712ec01c085a097284956'),
    12:(0x280000,45577,'c29a93ee31235c6e86284200559855931c04c61a25d8308862058a7820fb5b6b'),
    15:(0x2b0000,55377,'f0729cf4f66b966e3f901fe10eebeb1428a952b532da8a78771e9a2cf7c0524e'),
}

def load(directory,name,speed):
    base='safe' if speed=='safe' else 'standard'
    p=Path(directory)/base/f'bore1-m57-{name}'
    rom=bytearray(p.with_suffix('.sfc').read_bytes())
    labels=json.loads(p.with_suffix('.labels.json').read_text())
    assert hashlib.sha256(rom).hexdigest()==HASHES[base,name], ('incorrect M57 reference',name,base)
    assert not any(rom[0x290000:0x2a0000]),'retired EXCUSES bank must remain empty'
    for pos,n,expected in EXTRA.values():
        assert hashlib.sha256(rom[pos:pos+n]).hexdigest()==expected
    return rom,labels

def install(rom,labels,speed):
    start=labels['m57_code_end']-0x8000
    a=ASM();a.b=bytearray(start);a.labels.update(labels)
    E,W,R,L=a.emit,a.word,a.rel,a.label
    def call(n):W(0x20,n)
    def jmp(n):W(0x4c,n)
    def reg(p,v):E(0xa9,v);W(0x8d,p)

    # Derive feedback from the actual driver state, never from a timer guess.
    L('m58_status_code')
    E(0xa5,72);R(0xd0,'m58_loading')
    E(0xa5,33);R(0xf0,'m58_unavailable')
    E(0xa5,21,0xc9,5);R(0xf0,'m58_voice')
    E(0xa9,2,0x60)
    L('m58_voice');E(0xa9,3,0x60)
    L('m58_loading');E(0xa9,1,0x60)
    L('m58_unavailable');E(0xa9,0,0x60)

    # Called at menu entry / selection, or on a state change in flow_tick
    # during the next VBlank. Never draw from the long APU transfer loop.
    L('m58_status_draw')
    W(0x8d,STATUS_CACHE)
    E(0xc2,0x20);W(0x29,255)
    # 36-byte fixed rows; multiply by 36 using 4 * (8 + 1).
    E(0x0a,0x0a);W(0x8d,0x012a);E(0x0a,0x0a,0x0a,0x18);W(0x6d,0x012a)
    E(0x18);W(0x69,STATUS_LOW);W(0x8d,0x4302)
    W(0xa9,25*32+3);W(0x8d,0x2116)
    W(0xa9,STATUS_SIZE);W(0x8d,0x4305)
    E(0xe2,0x20);reg(0x4304,m29.TEXTBANK);reg(0x420b,1);W(0x9c,0x4304);E(0x60)
    L('m58_current')
    call('m58_status_code');call('m58_status_draw')
    # Replay exactly the two displaced original direct-page instructions.
    E(0xa5,21,0x85,19);jmp(labels['flow_current_song']+4)

    L('m58_tick')
    W(0xad,FLOW);E(0xc9,6);R(0xd0,'m58_tick_original')
    # XOR tests equality exactly like CMP, using an opcode supported by
    # both preserved instruction models. Recompute the code only on change.
    call('m58_status_code');W(0x4d,STATUS_CACHE);R(0xf0,'m58_tick_original')
    call('m58_status_code');call('m58_status_draw')
    L('m58_tick_original');jmp('flow_tick')

    # Same song is a no-op only when its driver is ready. After a timeout,
    # explicitly pressing A again can make a fresh bounded load attempt.
    L('m58_retry_pick');E(0xa5,19,0xc5,21);R(0xd0,'m58_retry_start')
    E(0xa5,33);R(0xd0,'m58_retry_show')
    L('m58_retry_start');E(0xa5,19);jmp(labels['flow_play_track']+12)
    L('m58_retry_show');jmp('flow_music_show')

    # The 8-bit counter is retained. In Jukebox ONLY, service two bounded
    # 160-byte chunks when already transferring, never two IPL/ready waits.
    # Outside flow 6 leave M57's original 192 cap untouched.
    if speed=='turbo':
        L('m58_step');W(0xad,FLOW);E(0xc9,6);R(0xd0,'m58_one_step')
        E(0xa5,72,0xc9,2);R(0xd0,'m58_one_step')
        call('native_step');E(0xa5,72,0xc9,2);R(0xd0,'m58_step_done')
        L('m58_one_step');jmp('native_step')
        L('m58_step_done');E(0x60)

    end=len(a.b);assert end<=0x7fc0-64,('code reserve',0x7fc0-end)
    place(rom,start,bytes(a.finish()[start:]))
    labels.update(a.labels);labels['m58_code_end']=0x8000+end
    hook(rom,labels,'flow_current_song',bytes((0xa5,21,0x85,19)),labels['m58_current'])
    # Pressing A while busy should not erase the selected song title.
    hook(rom,labels,'flow_music_busy',bytes((0xa9,5,0x4c))+word(labels['flow_message']),labels['flow_current_song'])
    # Guard the entire displaced sequence, including the original branch.
    p=labels['flow_play_track']-0x8000+6
    old=bytes(rom[p:p+6])
    assert old[:5]==bytes((0xa5,19,0xc5,21,0xf0)),old.hex()
    dest=labels['flow_play_track']+12+int.from_bytes(old[5:6],'little',signed=True)
    assert dest==labels['flow_music_show']
    assert rom[p+6:p+8]==bytes((0x85,21))
    rom[p:p+6]=bytes((0x4c,))+word(labels['m58_retry_pick'])+bytes((0xea,))*3
    p=labels['frame']-0x8000
    q=labels['flow_game_frame']-0x8000
    patch_unique(rom,p,q,bytes((0x20,))+word(labels['flow_tick']),bytes((0x20,))+word(labels['m58_tick']))
    if speed=='turbo':
        p=labels['m57_budget']-0x8000
        q=labels['m57_playlist']-0x8000
        patch_unique(rom,p,q,bytes((0xa9,240)),bytes((0xa9,160)))
        p=labels['menu_frame_done']-0x8000
        patch_unique(rom,p,p+48,bytes((0x20,))+word(labels['native_step']),bytes((0x20,))+word(labels['m58_step']))
    return 0x7fc0-end

def build(directory,name,speed):
    assert speed in CAPS
    reference,labels=load(directory,name,speed);rom=bytearray(reference)
    free=install(rom,labels,speed)
    text=b''.join(m29.words(s,STATUS_SIZE//2,6) for s in STATUS_TEXT)
    assert len(text)==len(STATUS_TEXT)*STATUS_SIZE
    place(rom,STATUS_POS,text)
    # The old row was a redundant CURRENT TRACK caption. Use the same
    # native surface for a short state label. All visible tracks stay intact.
    p=m29.MAPBANK*0x8000+5*2048+(25*32+3)*2
    rom[p:p+STATUS_SIZE]=m29.words('',STATUS_SIZE//2,6)
    title=bytes(rom[0x7fc0:0x7fd5]);assert title.count(b'M57')==1
    rom[0x7fc0:0x7fd5]=title.replace(b'M57',b'M58')
    m53.rechecksum(rom)
    masked=bytearray(rom)
    for lo,hi in ((0,0x8000),(STATUS_POS,STATUS_POS+len(text)),(p,p+STATUS_SIZE)):
        masked[lo:hi]=reference[lo:hi]
    assert masked==reference,'unexpected modification outside guarded M58 windows'
    print(name,speed,'M58 bank-zero free:',free,flush=True)
    return rom,labels

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--baseline',type=Path,required=True)
    p.add_argument('--out-dir',type=Path,required=True)
    p.add_argument('--speed',choices=CAPS,default='standard')
    a=p.parse_args();a.out_dir.mkdir(parents=True,exist_ok=True)
    for name in ('stock','sa1'):
        r,l=build(a.baseline,name,a.speed)
        path=a.out_dir/f'bore1-m58-{name}.sfc';path.write_bytes(r)
        (a.out_dir/f'bore1-m58-{name}.labels.json').write_text(json.dumps(l,sort_keys=True)+'\n')
        print(hashlib.sha256(r).hexdigest(),path,flush=True)
if __name__=='__main__':main()
