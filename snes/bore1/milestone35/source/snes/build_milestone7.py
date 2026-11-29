#!/usr/bin/env python3
"""M7: four complete resident SPC700 tracks, named HUD, hidden original.
Retains M6 campaign and PPU improvements and M5 SRAM format.
"""
from pathlib import Path
import hashlib,sys,json
import build_milestone5 as m5
import build_milestone6 as m6
ROOT=Path(__file__).resolve().parent
IDS=(0,31,8,24)
NAMES=('','THE DIPPER MAN','THE TICKING BOMB','SUNMAN SUNRISE','TREE-AGE FAST / ORIGINAL')
def build(extra_transform=None):
    audio=[(ROOT/f'track_{i}.bin').read_bytes() for i in IDS]
    assert all(0<len(x)<0xfe00 for x in audio)
    def transform(s):
        s=m6.transform(s)
        def rep(old,new):
            nonlocal s
            assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
        rep("b'BORE 1 NATIVE M6'","b'BORE 1 NATIVE M7'")
        rep("bytes([0x20,2,8,1,1,0x33,1])","bytes([0x20,2,9,1,1,0x33,1])")
        rep("rom=bytearray(0x40000);rom[:len(program)]=program;rom[0x8000:0x8000+len(AUDIO)]=AUDIO;rom[0x18000:0x18000+len(AUDIO2)]=AUDIO2",f"rom=bytearray(0x80000);rom[:len(program)]=program;rom[0x8000:0x8000+len(AUDIO)]=AUDIO;rom[0x18000:0x18000+len(AUDIO2)]=AUDIO2\n    for index,track_id in enumerate({IDS[2:]!r},2):\n        payload=(Path(__file__).resolve().parent/f'track_{{track_id}}.bin').read_bytes();start=(2*index+1)*0x8000;rom[start:start+len(payload)]=payload")
        # R advances, L reverses the 3 public tracks, L+R accesses the archival
        # arrangement. Ignore additional requests until IPL transfer is done.
        rep("ld(EL);E(0x29,0x30);R(0xf0,'no_track');ld(72);R(0xd0,'no_track');ld(TRACK);E(0x49,3);st(TRACK);call('native_request');ld(MSU);R(0xf0,'no_track');call('music');L('no_track');E(0x60)","ld(EL);E(0x29,0x30);R(0xf0,'no_track');ld(72);R(0xd0,'no_track');ld(JL);E(0x29,0x30);cmp(0x30);R(0xd0,'track_direction');imm(4);R(0x80,'track_select');L('track_direction');cmp(0x20);R(0xf0,'track_prev');ld(TRACK);cmp(3);R(0xb0,'track_first');E(0x1a);R(0x80,'track_select');L('track_first');imm(1);R(0x80,'track_select');L('track_prev');ld(TRACK);cmp(1);R(0xd0,'track_dec');imm(3);R(0x80,'track_select');L('track_dec');E(0x38,0xe9,1);L('track_select');E(0xc5,TRACK);R(0xf0,'no_track');st(TRACK);call('native_request');ld(MSU);R(0xf0,'no_track');call('music');L('no_track');E(0x60)")
        rep("(STATUS,27*32+1,'messages16',30)]", "(STATUS,27*32+1,'messages16',30),(TRACK,4*32+1,'music_names16',30)]")
        rep("('messages16',STATUSES)]",f"('messages16',STATUSES),('music_names16',{NAMES!r})]")
        # Each song owns two LoROM banks. Test the bank boundary and track
        # length in the same bounded IPL loop; no address crosses a hole.
        a=s.index("    L('native_transfer');");z=s.index("    L('native_done_bytes');",a)
        code="    L('native_transfer');E(0xa6,74);setdp(77,128);L('native_byte');ld(TRACK)\n"
        for i,payload in enumerate(audio,1):
            if i<4:code+=f"    cmp({i});R(0xd0,'native_pick{i+1}')\n"
            code+=f"    W(0xe0,0x8000);R(0xb0,'native_hi{i}');a.long(0xbf,{(2*i-1)*0x10000+0x8000});jmp('native_send');L('native_hi{i}');a.long(0xbf,{2*i*0x10000});jmp('native_send')\n"
            if i<4:code+=f"    L('native_pick{i+1}')\n"
        code+="    L('native_send');sta(0x2141);E(0x8a);st(34);sta(0x2140);call('apu_ack');R(0xb0,'native_next');jmp('native_fail');L('native_next');E(0xe8);ld(TRACK)\n"
        for i,payload in enumerate(audio,1):
            if i<4:code+=f"    cmp({i});R(0xd0,'native_length{i+1}')\n"
            code+=f"    W(0xe0,{len(payload)});R(0x80,'native_check_end')\n"
            if i<4:code+=f"    L('native_length{i+1}')\n"
        code+="    L('native_check_end');R(0xf0,'native_done_bytes');E(0xc6,77);R(0xf0,'native_yield_chunk');jmp('native_byte');L('native_yield_chunk');E(0x86,74,0x60)\n"
        s=s[:a]+code+s[z:]
        return extra_transform(s) if extra_transform else s
    rom,labels=m5.build(transform=transform)
    for i,payload in enumerate(audio):assert rom[(2*i+1)*0x8000:(2*i+1)*0x8000+len(payload)]==payload
    return rom,labels
if __name__=='__main__':
    rom,labels=build();out=Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'bore1-m7.sfc');out.write_bytes(rom)
    print(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),track_ids=IDS,names=NAMES[1:],reset=hex(labels['reset'])),indent=2))
