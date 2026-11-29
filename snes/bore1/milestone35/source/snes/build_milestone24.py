#!/usr/bin/env python3
"""M24: lossless camera residency and densely packed native audio.
Four independent camera tile regions share the existing BG VRAM allocation;
load each lazily once per scene. Store songs back-to-back, without changing
any SPC data, and choose the transfer segment once per chunk/bank crossing.
"""
import functools,hashlib,json,struct,sys
from pathlib import Path
import build_milestone23 as m23
from m21_art import banks
from iso_art import WORD_BASE
from build_milestone7 import IDS
ROOT=Path(__file__).resolve().parent
AUDIO=tuple((ROOT/f'track_{i}.bin').read_bytes() for i in IDS)
AUDIO_START=0x8000
AUDIO_OFFSETS=tuple(AUDIO_START+sum(map(len,AUDIO[:i])) for i in range(4))
CACHE_SCENE=0x100; CACHE_MASK=0x101

def segments(start,length):
    """Relative byte intervals and 24-bit LoROM indexed-read base."""
    p=0
    while p<length:
        physical=start+p; bank,off=divmod(physical,0x8000)
        end=min(length,p+0x8000-off)
        yield p,end,(bank<<16)+0x8000+off-p
        p=end

@functools.lru_cache(maxsize=1)
def layout():
    data,addresses,lengths=banks(3);dest=[]
    for scene in range(6):
        p=WORD_BASE
        for view in range(4):
            dest.append(p);p+=lengths[4*scene+view]//2
        assert p<=0x6000,(scene,hex(p))
    return addresses,lengths,tuple(dest)

def transform(s):
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
    rep("b'BORE 1 ISO M23'","b'BORE 1 ISO M24'")
    rep('for p in range(256):E(0x64,p)','for p in range(256):E(0x64,p)\n    reg(0x0100,255);reg(0x0101,0)')
    _,_,dest=layout()
    # Keep the original scene-map DMA. The destination atlas varies by view,
    # and every cold view uploads its artwork at most once until scene changes.
    a=s.index("    L('iso_upload');");z=s.index('\n',s.index("reg(0x4304,0);E(0x60)",a))
    s=s[:a]+'''    L('iso_upload');W(0xad,0x0100);E(0xc5,SCENE);R(0xf0,'iso_cache_scene');ld(SCENE);sta(0x0100);reg(0x0101,0);L('iso_cache_scene');ld(SCENE);E(0x18,0x69,9);sta(0x4304);ld(SCENE);E(0x0a,0x0a,0x18,0x65,98,0xc2,0x20);W(0x29,255);E(0x0a,0xaa,0xe2,0x20)
    addr(7*32);E(0xc2,0x20);W(0xbd,'iso_addresses');sta(0x4302);W(0xa9,960);sta(0x4305);E(0xe2,0x20);reg(0x420b,1)
    ld(98);E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'iso_cache_bits');st(TMP);W(0xad,0x0101);E(0x25,TMP);R(0xd0,'iso_cache_hit');W(0xad,0x0101);E(0x18,0x65,TMP);sta(0x0101)
    ld(SCENE);E(0x0a,0x0a,0x18,0x65,98,0xc2,0x20);W(0x29,255);E(0x0a,0xaa);W(0xbd,'iso_vram_dest');sta(0x2116);W(0xbd,'iso_addresses');E(0x18);W(0x69,960);sta(0x4302);W(0xbd,'iso_lengths');sta(0x4305);E(0xe2,0x20);reg(0x420b,1);L('iso_cache_hit');reg(0x4304,0);E(0x60)'''+s[z:]
    rep("    L('iso_addresses');",f"    L('iso_cache_bits');a.b.extend(bytes((1,2,4,8)))\n    L('iso_vram_dest');a.b.extend(struct.pack('<24H',*{dest!r}))\n    L('iso_addresses');")
    # Select track and segment once on entry. A segment loop only checks its
    # own end, the 128-byte frame budget, and each real IPL acknowledgment.
    a=s.index("    L('native_transfer');");z=s.index("    L('native_done_bytes');",a)
    code="    L('native_transfer');E(0xa6,74);setdp(77,128);ld(TRACK)\n"
    for i in range(4):
        if i<3: code+=f"    cmp({i+1});R(0xd0,'native_dispatch{i+1}');jmp('native_track{i}');L('native_dispatch{i+1}')\n"
        else:code+=f"    jmp('native_track{i}')\n"
    for i,(start,payload) in enumerate(zip(AUDIO_OFFSETS,AUDIO)):
        seg=list(segments(start,len(payload)));code+=f"    L('native_track{i}')\n"
        for j,(lo,hi,base) in enumerate(seg):
            if j<len(seg)-1:code+=f"    W(0xe0,{hi});R(0xb0,'native_segskip{i}_{j}');jmp('native_seg{i}_{j}');L('native_segskip{i}_{j}')\n"
            else:code+=f"    jmp('native_seg{i}_{j}')\n"
        for j,(lo,hi,base) in enumerate(seg):
            code+=f"    L('native_seg{i}_{j}');a.long(0xbf,{base});sta(0x2141);E(0x8a);st(34);sta(0x2140);call('apu_ack');R(0xb0,'native_ack{i}_{j}');jmp('native_fail');L('native_ack{i}_{j}');E(0xe8);W(0xe0,{hi});R(0xd0,'native_cont{i}_{j}')\n"
            if j==len(seg)-1:code+="    jmp('native_done_bytes')\n"
            else:code+=f"    E(0xc6,77);R(0xd0,'native_boundary{i}_{j}');jmp('native_yield_chunk');L('native_boundary{i}_{j}');jmp('native_seg{i}_{j+1}')\n"
            code+=f"    L('native_cont{i}_{j}');E(0xc6,77);R(0xd0,'native_seg{i}_{j}');jmp('native_yield_chunk')\n"
    code+="    L('native_yield_chunk');E(0x86,74,0x60)\n"
    s=s[:a]+code+s[z:]
    return s

@functools.lru_cache(maxsize=1)
def build():
    old=m23.transform;m23.transform=lambda s:transform(old(s));m23.build.cache_clear()
    try:rom,l=m23.build()
    finally:m23.transform=old;m23.build.cache_clear()
    # Remap each 16-bit BG tile index to its resident slot. Palette, priority,
    # horizontal/vertical flips and every pixel of the art remain unchanged.
    addresses,lengths,dest=layout()
    for i,(p,d) in enumerate(zip(addresses,dest)):
        off=(9+i//4)*0x8000+p-0x8000;shift=(d-WORD_BASE)//16
        for j in range(480):
            w=struct.unpack_from('<H',rom,off+j*2)[0];idx=(w&1023)+shift;assert idx<1024
            struct.pack_into('<H',rom,off+j*2,(w&0xfc00)|idx)
    # Preserve original payload bytes; the historical builder validates its
    # own placements before we move them. Clear the now-unused eighth bank.
    rom[0x8000:9*0x8000]=bytes(8*0x8000)
    for pos,data in zip(AUDIO_OFFSETS,AUDIO):rom[pos:pos+len(data)]=data
    assert AUDIO_OFFSETS[-1]+len(AUDIO[-1])<=8*0x8000
    struct.pack_into('<HH',rom,0x7fdc,0xffff,0);cs=sum(rom)&65535;struct.pack_into('<HH',rom,0x7fdc,cs^65535,cs);assert sum(rom)&65535==cs
    return rom,l

if __name__=='__main__':
    rom,l=build();out=Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'bore1-m24.sfc');out.write_bytes(rom)
    print(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),bank0_free=0xffc0-l['chapter_limits']-8,reclaimed_bank_bytes=32768,audio_bytes=sum(map(len,AUDIO)),audio_offsets=AUDIO_OFFSETS,scene_vram_bytes=[sum(layout()[1][4*i:4*i+4]) for i in range(6)]),indent=2))
