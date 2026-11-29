#!/usr/bin/env python3
"""M18: GBA starter voxel geometry, directional OBJ art cached per camera."""
import hashlib,json,struct,sys,functools
from pathlib import Path
import build_milestone7 as m7,build_milestone8 as m8,build_milestone9 as m9,build_milestone10 as m10,build_milestone11 as m11,build_milestone12 as m12,build_milestone13 as m13,build_milestone14 as m14,build_milestone15 as m15,build_milestone16 as m16,build_milestone17 as m17
from gba_materials import banks
from gba_voxel_art import actor_page,patch_actor_page,ACTOR_PAL,PHASE_PALETTES
from iso_art import BANK_BASE
from fixture_art import object_tiles as old_object_tiles
from town_art import town_tiles as old_town_tiles
ROOT=Path(__file__).resolve().parent

def object_tiles():return patch_actor_page(old_object_tiles(),0)
def town_tiles(v):return patch_actor_page(old_town_tiles(v),v)

def transform(s):
    def rep(old,new):
        nonlocal s
        assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
    rep("b'BORE 1 ISO M17'","b'BORE 1 ISO M18'")
    rep('for p in range(233):E(0x64,p)','for p in range(234):E(0x64,p)')
    rep("call('obj_scene_upload');nz(MOVED)","call('obj_scene_upload');call('actor_view_upload');nz(MOVED)")
    # When returning from the town, the full home page restores view zero.
    rep("L('obj_restore');E(0x64,227);jmp('upload_obj_art')","L('obj_restore');E(0x64,227,0x64,233);jmp('upload_obj_art')")
    code="""    L('actor_view_upload');ld(SCENE);cmp(1);R(0xf0,'actor_view_done');ld(98);E(0xc5,233);R(0xf0,'actor_view_done');st(233);E(0xc2,0x20);W(0x29,255);E(0x0a,0xaa,0xe2,0x20);reg(0x4304,15)
    addr(0x6600);E(0xc2,0x20);W(0xbd,'actor_view_sources');sta(0x4302);W(0xa9,192);sta(0x4305);E(0xe2,0x20);reg(0x420b,1)
    addr(0x6700);E(0xc2,0x20);W(0xbd,'actor_view_sources');E(0x18);W(0x69,192);sta(0x4302);W(0xa9,192);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);L('actor_view_done');E(0x60)
"""
    rep("    L('irq');E(0x40)",code+"    L('irq');E(0x40)\n    L('actor_view_sources');a.b.extend(struct.pack('<4H',0xe000,0xe180,0xe300,0xe480))")
    return s

@functools.lru_cache(maxsize=1)
def build():
    old=(m12.banks,m12.ACTOR_PAL,m15.PHASE_PALETTES);m12.banks=banks;m12.ACTOR_PAL=ACTOR_PAL;m15.PHASE_PALETTES=PHASE_PALETTES
    try:rom,l=m7.build(extra_transform=lambda s:transform(m17.transform(m16.transform(m15.transform(m14.transform(m13.transform(m12.transform(m11.transform(m10.transform(m9.transform(m8.transform(s)))),live=3))))))))
    finally:m12.banks,m12.ACTOR_PAL,m15.PHASE_PALETTES=old
    for scene,data in enumerate(banks(3)[0]):
        off=(BANK_BASE+scene)*0x8000;assert not any(rom[off:off+len(data)]);rom[off:off+len(data)]=data
    data=object_tiles()+b''.join(town_tiles(v) for v in range(4))+b''.join(actor_page(v) for v in range(4));off=15*0x8000;assert len(data)<=0x8000 and not any(rom[off:off+len(data)]);rom[off:off+len(data)]=data
    struct.pack_into('<HH',rom,0x7fdc,0xffff,0);cs=sum(rom)&65535;struct.pack_into('<HH',rom,0x7fdc,cs^65535,cs);assert sum(rom)&65535==cs
    return rom,l
if __name__=='__main__':
    rom,l=build();Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'bore1-m18.sfc').write_bytes(rom);print(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),code_end=hex(l['chapter_limits']+8),scene_banks=[len(x) for x in banks(3)[0]]),indent=2))
