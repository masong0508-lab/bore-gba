#!/usr/bin/env python3
"""M15: smooth actor interpolation and four time-of-day palette phases."""
import hashlib,json,struct,sys
from pathlib import Path
import build_milestone7 as m7,build_milestone8 as m8,build_milestone9 as m9,build_milestone10 as m10,build_milestone11 as m11,build_milestone12 as m12,build_milestone13 as m13,build_milestone14 as m14
from iso_art import banks,BANK_BASE
from fixture_art import object_tiles
from light_palettes import PHASE_PALETTES
ROOT=Path(__file__).resolve().parent

def transform(s):
    def rep(old,new):
        nonlocal s
        assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
    rep("b'BORE 1 ISO M14'","b'BORE 1 ISO M15'")
    rep('for p in range(217):E(0x64,p)','for p in range(227):E(0x64,p)')
    rep("call('load_game');call('native_request')","call('load_game');setdp(222,255);call('light_tick');call('native_request')")
    rep("L('advance_done');E(0x60)","L('advance_done');call('light_tick');E(0x60)")
    rep("E(0x64,MOVED);ld(110);","E(0x64,MOVED);call('motion_tick');ld(110);")
    rep("L('draw_scene');reg(0x2100,0x80)","L('draw_scene');E(0x64,217,0x64,224);reg(0x2100,0x80)")
    rep("call('iso_project');ld(103);st(105);ld(104);st(106)","call('iso_project');call('motion_player')")
    rep("call('iso_project');ld(103);st(107);ld(104);st(108)","call('iso_project');call('motion_rival')")
    rep("ld(PX);E(0x18,0x65,PY,0x29,1,0x0a,0x18,0x69,96);sta(0x2104)","call('motion_tile');sta(0x2104)")
    rep("ld(PX);E(0x18,0x65,PY,0x29,1,0x0a,0x18,0x69,96);st(147)","call('motion_tile');st(147)")
    rep("L('accept_move');nz(MOVED);E(0x60)","L('accept_move');nz(217);ld(PX);st(218);ld(PY);st(219);nz(MOVED);E(0x60)")
    rep("L('rival_moved');nz(MOVED);E(0x60)","L('rival_moved');nz(224);ld(ENX);st(225);ld(ENY);st(226);nz(MOVED);E(0x60)")
    rep("L('editor_begin');nz(110);E(0x64,111);","L('editor_begin');nz(110);E(0x64,111,0x64,217);")
    # Clear hint is more legible than the abbreviated M13 hint.
    rep("put(25,0,'B&SEL' if scene==0 else 'AUDIO')","put(21 if scene==0 else 25,0,'B&SEL EDIT' if scene==0 else 'AUDIO')")
    # Interpolation stays in screen space. Logical positions remain exact and
    # immediate. New movement can retarget mid-step without teleporting.
    code="""    L('motion_tick');ld(217);R(0xd0,'motion_dirty');ld(224);R(0xf0,'motion_tick_done');L('motion_dirty');nz(MOVED);L('motion_tick_done');E(0x60)
    L('motion_tile');ld(217);R(0xf0,'motion_still');ld(TICK);E(0x29,1,0x0a,0x18,0x69,96,0x60);L('motion_still');imm(96);E(0x60)
"""
    for name,active,gx,gy,px,py,sx,sy in [('player',217,218,219,'PX','PY',105,106),('rival',224,225,226,'ENX','ENY',107,108)]:
        code+=f"    L('motion_{name}');ld({active});R(0xf0,'{name}_snap');ld({px});E(0xc5,{gx});R(0xd0,'{name}_snap');ld({py});E(0xc5,{gy});R(0xd0,'{name}_snap')\n"
        for label,screen,target,step in [('x',sx,103,2),('y',sy,104,1)]:
            code+=f"    ld({screen});E(0xc5,{target});R(0xf0,'{name}_{label}_done');R(0xb0,'{name}_{label}_less');E(0x18,0x69,{step},0xc5,{target});R(0x90,'{name}_{label}_store');R(0x80,'{name}_{label}_target');L('{name}_{label}_less');E(0x38,0xe9,{step},0xc5,{target});R(0xb0,'{name}_{label}_store');L('{name}_{label}_target');ld({target});L('{name}_{label}_store');st({screen});L('{name}_{label}_done')\n"
        code+=f"    ld({sx});E(0xc5,103);R(0xd0,'{name}_moving');ld({sy});E(0xc5,104);R(0xd0,'{name}_moving');E(0x64,{active});L('{name}_moving');E(0x60);L('{name}_snap');E(0x64,{active});ld(103);st({sx});ld(104);st({sy});E(0x60)\n"
    # Four authored time bands; only write CGRAM on an actual phase boundary.
    code+="""    L('light_tick');ld(88);cmp(45);R(0x90,'light_night');cmp(60);R(0x90,'light_dawn');cmp(135);R(0x90,'light_day');cmp(150);R(0x90,'light_dusk');L('light_night');imm(0);R(0x80,'light_pick');L('light_dawn');imm(1);R(0x80,'light_pick');L('light_day');imm(2);R(0x80,'light_pick');L('light_dusk');imm(3);L('light_pick');E(0xc5,222);R(0xd0,'light_change');E(0x60);L('light_change');st(222);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0xaa,0xe2,0x20)
    reg(0x2121,16);W(0xa0,32);L('light_bg');W(0xbd,'light_palettes');sta(0x2122);E(0xe8,0x88);R(0xd0,'light_bg');reg(0x2121,128);W(0xa0,96);L('light_obj');W(0xbd,'light_palettes');sta(0x2122);E(0xe8,0x88);R(0xd0,'light_obj');E(0x60)
"""
    rep("    L('irq');E(0x40)",code+"    L('irq');E(0x40)\n"+f"    L('light_palettes');a.b.extend(struct.pack('<256H',*{tuple(v for phase in PHASE_PALETTES for pal in phase for v in pal)!r}))")
    return s

def build():
    rom,l=m7.build(extra_transform=lambda s:transform(m14.transform(m13.transform(m12.transform(m11.transform(m10.transform(m9.transform(m8.transform(s)))),live=2)))))
    for scene,data in enumerate(banks(2)[0]):
        off=(BANK_BASE+scene)*0x8000;assert not any(rom[off:off+len(data)]);rom[off:off+len(data)]=data
    data=object_tiles();off=15*0x8000;assert not any(rom[off:off+len(data)]);rom[off:off+len(data)]=data
    struct.pack_into('<HH',rom,0x7fdc,0xffff,0);cs=sum(rom)&65535;struct.pack_into('<HH',rom,0x7fdc,cs^65535,cs);assert sum(rom)&65535==cs
    return rom,l
if __name__=='__main__':
    rom,l=build();Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'bore1-m15.sfc').write_bytes(rom);print(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),code_end=hex(l['chapter_limits']+8)),indent=2))
