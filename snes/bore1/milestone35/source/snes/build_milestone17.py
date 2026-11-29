#!/usr/bin/env python3
"""M17: original GBA material texels and 4bpp multi-palette scene compiler."""
import struct,sys,hashlib,functools,json
from pathlib import Path
import build_milestone7 as m7,build_milestone8 as m8,build_milestone9 as m9,build_milestone10 as m10,build_milestone11 as m11,build_milestone12 as m12,build_milestone13 as m13,build_milestone14 as m14,build_milestone15 as m15,build_milestone16 as m16
from gba_materials import banks,PHASE_MATERIALS
from iso_art import BANK_BASE
from fixture_art import object_tiles
from town_art import town_tiles
ROOT=Path(__file__).resolve().parent

def transform(s):
    def rep(old,new):
        nonlocal s
        assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
    rep("b'BORE 1 ISO M16'","b'BORE 1 ISO M17'")
    # Add the three material palettes to the existing time-of-day upload.
    # One phase = 128 bytes, padded to a power of two for cheap indexing.
    # No palette work in ordinary movement frames; preserve the HUD and OBJ.
    rep("R(0xd0,'light_obj');E(0x60)","R(0xd0,'light_obj');ld(222);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0xaa,0xe2,0x20);reg(0x2121,80);W(0xa0,96);L('light_material');W(0xbd,'material_light_palettes');sta(0x2122);E(0xe8,0x88);R(0xd0,'light_material');E(0x60)")
    rep("    L('iso_addresses');",f"    L('material_light_palettes');a.b.extend(struct.pack('<256H',*{tuple(v for phase in PHASE_MATERIALS for v in phase+(0,)*16)!r}))\n    L('iso_addresses');")
    return s

@functools.lru_cache(maxsize=1)
def build():
    # M12 supplies the ROM-side source table; override ONLY that generator
    # during the emission. Prior milestone builders remain reproducible.
    old=m12.banks;m12.banks=banks
    try:
        rom,l=m7.build(extra_transform=lambda s:transform(m16.transform(m15.transform(m14.transform(m13.transform(m12.transform(m11.transform(m10.transform(m9.transform(m8.transform(s)))),live=3)))))))
    finally:m12.banks=old
    for scene,data in enumerate(banks(3)[0]):
        off=(BANK_BASE+scene)*0x8000;assert not any(rom[off:off+len(data)]);rom[off:off+len(data)]=data
    data=object_tiles()+b''.join(town_tiles(v) for v in range(4));off=15*0x8000;assert len(data)<=0x8000 and not any(rom[off:off+len(data)]);rom[off:off+len(data)]=data
    struct.pack_into('<HH',rom,0x7fdc,0xffff,0);cs=sum(rom)&65535;struct.pack_into('<HH',rom,0x7fdc,cs^65535,cs);assert sum(rom)&65535==cs
    return rom,l
if __name__=='__main__':
    rom,l=build();Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'bore1-m17.sfc').write_bytes(rom);print(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),code_end=hex(l['chapter_limits']+8),scene_banks=[len(x) for x in banks(3)[0]]),indent=2))
