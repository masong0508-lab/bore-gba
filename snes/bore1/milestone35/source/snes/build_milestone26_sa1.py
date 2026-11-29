#!/usr/bin/env python3
"""Experimental real SA-1 target for BORE 1. 64 Mbit ROM / 256 KiB BW-RAM.
The S-CPU continues to own PPU and SPC700 IO. SA-1 performs the exact existing
seven-entry depth network from its fast I-RAM, with a bounded software fallback.
Four music payloads and the voice payload exercise distinct high-ROM windows.
"""
import functools,struct,hashlib,json,sys
from pathlib import Path
import build_milestone25 as m25,build_milestone24 as m24
from build_milestone14 import NETWORK
from build_prototype import ASM
ROOT=Path(__file__).resolve().parent
WORKER_BASE=0x3000; READY=0x3400; CMD=0x3401; KEYS=0x3408; ORDER=0x3410
TRACK_POS=tuple((4+i)*0x100000+0x10000 for i in range(4))
TRACK_CPU=tuple(0xc10000+i*0x100000 for i in range(4))
VOICE_POS=0x7f0000;VOICE_CPU=0xff0200

class WorkerASM(ASM):
    def label(self,n):
        assert n not in self.labels; self.labels[n]=WORKER_BASE+len(self.b)
    def finish(self):
        for p,n,r in self.fix:
            a=self.labels[n]
            if r:
                d=a-(WORKER_BASE+p+1);assert -128<=d<=127,(n,d);self.b[p]=d&255
            else:struct.pack_into('<H',self.b,p,a)
        return bytes(self.b)

def worker():
    a=WorkerASM();E=a.emit;W=a.word;R=a.rel;L=a.label
    # SA-1 sees its 2KiB IRAM also at $0000. Native stack and direct-page
    # mailbox are disjoint from both executable and save storage.
    E(0x78,0x18,0xfb,0xd8,0xc2,0x30);W(0xa2,0x07ff);E(0x9a);W(0xa9,0x0400);E(0x5b,0x4b,0xab,0xe2,0x20)
    E(0xa9,0xff);W(0x8d,0x222a);E(0xa9,0,0x85,1,0xa9,0xa5,0x85,0)
    L('idle');E(0xa5,1,0xc9,1);R(0xd0,'idle')
    for j in range(7):E(0xa9,5*j,0x85,16+j)
    for j,(x,y) in enumerate(NETWORK):
        xk,yk=8+x,8+y;xo,yo=16+x,16+y
        E(0xa5,xk,0xc5,yk);R(0xb0,f'keep{j}')
        E(0xa5,xk,0x85,24,0xa5,yk,0x85,xk,0xa5,24,0x85,yk,
          0xa5,xo,0x85,24,0xa5,yo,0x85,xo,0xa5,24,0x85,yo)
        L(f'keep{j}')
    E(0xa9,0,0x85,1);W(0x4c,'idle')
    code=a.finish();assert len(code)<0x400
    return code,a.labels

def transform(s):
    def rep(old,new):
        nonlocal s
        assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
    rep("b'BORE 1 ISO M25'","b'BORE 1 SA1 M26'")
    rep('base=0x700110; select=0x700100','base=0x006110; select=0x006100')
    # Save extension transforms may use their own literals. All stock SRAM
    # addresses are mapped into the first 8KiB of SA-1 BW-RAM, same byte layout.
    import re
    s=re.sub(r'0x700([0-9a-fA-F]{3})',lambda m:hex(0x6000+int(m[1],16)),s)
    rep('reg(0x0104,0)','reg(0x0104,0);reg(0x0105,0);call(\'sa1_init\')')
    # Rebase the existing upload loops. Their boundary checks are still valid
    # (extra chunk splits are harmless), all data addresses now use the linear
    # high-bank windows of the SA-1 Super MMC.
    for i,(pos,data) in enumerate(zip(m24.AUDIO_OFFSETS,m24.AUDIO)):
        for _,_,base in m24.segments(pos,len(data)):
            rep(f'a.long(0xbf,{base});sta(0x2141)',f'a.long(0xbf,{TRACK_CPU[i]});sta(0x2141)')
    for _,_,base in m24.segments(m25.PAYLOAD_START,len(m25.voice_payload()[0])):
        old=f'a.long(0xbf,{base+0x800000});sta(0x2141)';new=f'a.long(0xbf,{VOICE_CPU});sta(0x2141)'
        if old!=new:rep(old,new)
    rep("L('queue_sort');setdp(197,0)","L('queue_sort');call('sa1_dispatch');R(0x90,'queue_software');jmp('queue_after_sort');L('queue_software');setdp(197,0)")
    # Exact fallback remains the original network, preserving its tie order.
    rep("L('queue_order15')\n    E(0x64,214,0x64,215)","L('queue_order15');L('queue_after_sort')\n    E(0x64,214,0x64,215)")
    code,wl=worker()
    q="""    L('sa1_init');reg(0x2200,0x20);reg(0x2201,0);reg(0x2202,0xff)
    reg(0x2220,4);reg(0x2221,5);reg(0x2222,6);reg(0x2223,7);reg(0x2224,0);reg(0x2226,0x80);reg(0x2228,0);reg(0x2229,0xff)
    reg(0x3400,0);reg(0x3401,0);W(0xa2,0);L('sa1_copy');W(0xbd,'sa1_worker_data');W(0x9d,0x3000);E(0xe8);W(0xe0,%d);R(0xd0,'sa1_copy')
    reg(0x2203,0);reg(0x2204,0x30);reg(0x2200,0);E(0x60)
    L('sa1_dispatch');W(0xad,0x0105);R(0xd0,'sa1_unavailable');W(0xad,0x3400);cmp(0xa5);R(0xd0,'sa1_unavailable');W(0xad,0x3401);R(0xd0,'sa1_unavailable');jmp('sa1_submit');L('sa1_unavailable');E(0x18,0x60)
    L('sa1_submit');
"""%len(code)
    for i in range(7):q+=f'    ld({190+i});sta({KEYS+i})\n'
    q+="""    reg(0x3401,1);W(0xa2,512);L('sa1_wait');W(0xad,0x3401);R(0xf0,'sa1_done');E(0xca);R(0xd0,'sa1_wait');reg(0x0105,1);E(0x18,0x60)
    L('sa1_done');
"""
    for i in range(7):q+=f'    W(0xad,{ORDER+i});st({197+i})\n'
    q+="    E(0x38,0x60)\n    L('sa1_worker_data');a.b.extend("+repr(code)+")\n"
    rep("    L('irq');E(0x40)",q+"    L('irq');E(0x40)")
    return s

@functools.lru_cache(maxsize=1)
def build():
    orig=m25.transform;m25.transform=lambda s:transform(orig(s));m25.build.cache_clear()
    try:rom,l=m25.build()
    finally:m25.transform=orig;m25.build.cache_clear()
    rom.extend(bytes(0x800000-len(rom)))
    for src,dst,data in zip(m24.AUDIO_OFFSETS,TRACK_POS,m24.AUDIO):
        assert rom[src:src+len(data)]==data
        rom[src:src+len(data)]=bytes(len(data));rom[dst:dst+len(data)]=data
    size=0x200+len(m25.voice_payload()[0]);p=m25.BANK
    rom[VOICE_POS:VOICE_POS+size]=rom[p:p+size];rom[p:p+size]=bytes(size)
    rom[0x7fd5:0x7fd9]=bytes((0x23,0x35,13,8))
    struct.pack_into('<HH',rom,0x7fdc,0xffff,0);cs=sum(rom)&65535;struct.pack_into('<HH',rom,0x7fdc,cs^65535,cs)
    assert sum(rom)&65535==cs
    return rom,l

if __name__=='__main__':
    rom,l=build();Path(sys.argv[1]).write_bytes(rom)
    print(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),worker_bytes=len(worker()[0]),music_physical=list(map(hex,TRACK_POS)),voice_physical=hex(VOICE_POS),bwram_bytes=256*1024,bank0_free=0xffc0-l['chapter_limits']-8,warning='Experimental SA-1 mapper and I-RAM worker; no hardware timing claim'),indent=2))
