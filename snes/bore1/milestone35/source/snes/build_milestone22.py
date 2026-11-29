#!/usr/bin/env python3
"""M22: six GBA-swatch appearance presets, saved independently; faster camera loads."""
import functools,struct,sys,hashlib,json
from pathlib import Path
import build_milestone21 as m21
from gba_voxel_art import COLORS,shade,pack
from light_palettes import tint
ROOT=Path(__file__).resolve().parent
# Original GBA source swatches, main.c: skinTones, hairTones, topTones, botTones.
LOOKS=(
 ('CLASSIC',(30,23,17),(5,3,2),(8,20,22),(8,9,20)),
 ('RED',(24,16,10),(14,8,4),(28,8,6),(5,5,8)),
 ('GOLD',(19,12,7),(5,3,2),(30,24,6),(18,12,6)),
 ('GREEN',(13,8,5),(27,21,6),(10,24,8),(14,15,16)),
 ('BLUE',(31,27,22),(21,21,22),(8,10,26),(24,20,12)),
 ('VIOLET',(22,13,27),(30,14,22),(22,10,26),(8,16,8)),
)
def palette(look):
    _,skin,hair,shirt,pants=look
    c=list(COLORS)
    c[3:6]=[shade(pants,9),shade(pants,12),pants]
    c[6:10]=[hair,skin,shade(skin,12),shade(skin,9)]
    c[10:13]=[shirt,shade(shirt,12),shade(shirt,9)]
    return tuple(map(pack,c))
PALETTES=tuple(tuple(tint(palette(look),p) for p in range(4)) for look in LOOKS)

def transform(s):
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
    rep("b'BORE 1 ISO M21'","b'BORE 1 ISO M22'")
    # Keep appearance data beyond the relocated mission-title payload.
    data=struct.pack('<384H',*(c for phases in PALETTES for p in phases for c in p))
    rep("    rom[0x7fc0:0x7fd5]",f"    rom[14*0x8000+0x7000:14*0x8000+0x7000+{len(data)}]={data!r}\n    rom[0x7fc0:0x7fd5]")
    rep("for key in range(234,255):setdp(key,255)","for key in range(234,253):setdp(key,255)")
    rep("setdp(112,12);setdp(113,12);setdp(114,19);setdp(115,17);call('load_game')","setdp(254,255);setdp(112,12);setdp(113,12);setdp(114,19);setdp(115,17);call('load_game')")
    # Scene transitions must restore the HUD map and invalidate caches. A camera
    # turn in the same scene leaves the HUD map intact: omit 448+384-byte DMAs.
    rep("L('draw_scene');E(0x64,217,0x64,224);setdp(232,255);", "L('draw_scene');E(0x64,217,0x64,224);reg(0x2100,0x80);ld(SCENE);E(0xc5,254);R(0xd0,'new_hud_scene');jmp('scene_geometry');L('new_hud_scene');st(254);setdp(232,255);")
    rep("    reg(0x2100,0x80);addr(0);ld(SCENE);", "    addr(0);ld(SCENE);")
    rep("reg(0x420b,1);call('iso_upload');call('obj_scene_upload')", "reg(0x420b,1);L('scene_geometry');call('iso_upload');call('obj_scene_upload')")
    # Keep all enemy art in the original palette; only the playable actor uses #7.
    rep("call('motion_tile');sta(0x2104);reg(0x2104,0x30)","call('motion_tile');sta(0x2104);reg(0x2104,0x3e)")
    assert s.count("call('motion_tile');st(147);setdp(148,0x30)")==2
    s=s.replace("call('motion_tile');st(147);setdp(148,0x30)","call('motion_tile');st(147);setdp(148,0x3e)")
    rep("R(0xd0,'light_furniture');E(0x60)","R(0xd0,'light_furniture');jmp('look_palette')")
    rep("L('actions');ld(SCENE);", "L('actions');ld(SCENE);cmp(2);R(0xb0,'look_normal_actions');ld(JH);E(0x29,0x20);R(0xf0,'look_normal_actions');ld(JL);E(0x29,0x80);R(0xf0,'look_normal_actions');ld(EH);E(0x29,0x20);R(0xd0,'look_cycle');ld(EL);E(0x29,0x80);R(0xf0,'look_held');L('look_cycle');call('change_look');L('look_held');E(0x60);L('look_normal_actions');ld(SCENE);")
    rep("'TOO TIRED TO EXERCISE')", "'TOO TIRED TO EXERCISE',"+','.join(repr('LOOK / '+look[0]) for look in LOOKS)+")")
    rep("call('save_life_extension');call('save_layout');imm(0xb4)","call('save_life_extension');call('save_layout');call('save_look');imm(0xb4)")
    rep("call('load_life_extension');call('load_layout');E(0x38,0x60)","call('load_life_extension');call('load_layout');call('load_look');E(0x38,0x60)")
    code="""    L('change_look');ld(253);E(0x1a);cmp(6);R(0x90,'look_in_range');imm(0);L('look_in_range');st(253);E(0x18,0x69,41);st(STATUS);dirty();jmp('look_palette')
    L('look_palette');ld(253);E(0x0a,0x0a,0x18,0x65,222,0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0xaa,0xe2,0x20);reg(0x2121,240);W(0xa0,32);L('look_color');a.long(0xbf,0x0ef000);sta(0x2122);E(0xe8,0x88);R(0xd0,'look_color');E(0x60)
    L('save_look');imm(0);a.long(0x9f,base+54);ld(253);a.long(0x9f,base+55);E(0x49,0xa7);a.long(0x9f,base+56);imm(0xe4);a.long(0x9f,base+54);E(0x60)
    L('load_look');a.long(0xbf,base+54);cmp(0xe4);R(0xd0,'look_load_done');a.long(0xbf,base+55);cmp(6);R(0xb0,'look_load_done');st(TMP);E(0x49,0xa7);st(SUM);a.long(0xbf,base+56);E(0xc5,SUM);R(0xd0,'look_load_done');ld(TMP);st(253);L('look_load_done');E(0x60)
"""
    rep("    L('irq');E(0x40)",code+"    L('irq');E(0x40)")
    return s

@functools.lru_cache(maxsize=1)
def build():
    old=m21.transform
    m21.transform=lambda s:transform(old(s));m21.build.cache_clear()
    try:return m21.build()
    finally:m21.transform=old;m21.build.cache_clear()

if __name__=='__main__':
    rom,l=build();out=Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'bore1-m22.sfc');out.write_bytes(rom)
    print(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),code_end=hex(l['chapter_limits']+8),bank0_free=0x7fc0-(l['chapter_limits']+8-0x8000),looks=len(LOOKS)),indent=2))
