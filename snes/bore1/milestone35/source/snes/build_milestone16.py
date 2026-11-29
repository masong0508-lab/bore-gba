#!/usr/bin/env python3
"""M16: live town building depth, solid footprints and context-specific action HUD."""
import hashlib,json,struct,sys
from pathlib import Path
import build_milestone7 as m7,build_milestone8 as m8,build_milestone9 as m9,build_milestone10 as m10,build_milestone11 as m11,build_milestone12 as m12,build_milestone13 as m13,build_milestone14 as m14,build_milestone15 as m15
from iso_art import banks,BANK_BASE
from fixture_art import object_tiles
from town_art import town_tiles,TOWN_OBJECTS,FOOTPRINTS
ROOT=Path(__file__).resolve().parent
HINTS=('D-PAD / A USE','A: FRIDGE','A: BED','A: BATH','A: PET CARE','A: TOWN','A: SOFA','A: TABLE','A: WORK','A: SHOP','A: PARK','A: MISSION','A: HOME','A: CLINIC','A HIT / B EXIT','X NEXT A OK B')

def transform(s):
    def rep(old,new):
        nonlocal s
        assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
    rep("b'BORE 1 ISO M15'","b'BORE 1 ISO M16'")
    rep('for p in range(227):E(0x64,p)','for p in range(233):E(0x64,p)')
    # Only visible HUD rows are stored, reclaiming another 1.5 KiB in bank 0.
    rep("return struct.pack('<544H',*(a[:7*32]+a[22*32:]))","return struct.pack('<416H',*(a[:7*32]+a[22*32:28*32]))")
    rep('W(0xa9,640);sta(0x4305)','W(0xa9,384);sta(0x4305)')
    rep("put(1,22,'D-PAD / A HIT / B EXIT' if scene>=2 else 'D-PAD / A USE / START')","put(1,22,'')")
    rep("L('draw_scene');E(0x64,217,0x64,224);","L('draw_scene');E(0x64,217,0x64,224);setdp(232,255);")
    rep("call('iso_upload');nz(MOVED)","call('iso_upload');call('obj_scene_upload');nz(MOVED)")
    rep("L('sprite');reg(0x2102,0)","L('sprite');call('hint_refresh');reg(0x2102,0)")
    rep("L('iso_nonhome');cmp(2);R(0xb0,'iso_both');call('iso_player');jmp('iso_hide_two')","L('iso_nonhome');cmp(2);R(0xb0,'iso_both');jmp('live_town')")
    rep('    setdp(197,0)\n','    L(\'queue_sort\');setdp(197,0)\n')
    rep("L('move_accept');ld(SCENE);R(0xd0,'accept_move');ld(PX)","L('move_accept');ld(SCENE);R(0xf0,'home_collision');cmp(1);R(0xd0,'accept_move');call('town_block');R(0xb0,'blocked_move');jmp('accept_move');L('home_collision');ld(PX)")
    code="    L('live_town');ld(105);st(145);ld(106);st(146);st(190);call('motion_tile');st(147);setdp(148,0x30);E(0x64,149)\n"
    for j,(kind,x,y,t,size) in enumerate(TOWN_OBJECTS,1):
        p=145+5*j;large=size==32
        code+=f"    setdp(99,{x});setdp(100,{y});call('iso_project');ld(104);st({190+j});ld(103);"
        if large:code+="E(0x38,0xe9,8);"
        code+=f"st({p});ld(104);"
        if large:code+="E(0x38,0xe9,16);"
        code+=f"st({p+1});setdp({p+2},{t});setdp({p+3},0x32);setdp({p+4},{int(large)})\n"
    code+="    jmp('queue_sort')\n"
    code+="""    L('obj_scene_upload');ld(SCENE);cmp(1);R(0xf0,'obj_town');ld(227);R(0xd0,'obj_restore');E(0x60);L('obj_restore');E(0x64,227);jmp('upload_obj_art');L('obj_town');ld(98);E(0x1a,0xc5,227);R(0xd0,'obj_town_new');E(0x60);L('obj_town_new');st(227);ld(98);E(0xc2,0x20);W(0x29,255);E(0x0a,0xaa,0xe2,0x20);reg(0x4304,15);addr(0x6000);E(0xc2,0x20);W(0xbd,'town_sources');sta(0x4302);W(0xa9,4096);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);E(0x60)
    L('town_block');
"""
    for i,(x0,x1,y0,y1) in enumerate(FOOTPRINTS):
        code+=f"    ld(PX);cmp({x0});R(0x90,'town_pass{i}');cmp({x1+1});R(0xb0,'town_pass{i}');ld(PY);cmp({y0});R(0x90,'town_pass{i}');cmp({y1+1});R(0xb0,'town_pass{i}');E(0x38,0x60);L('town_pass{i}')\n"
    code+="    E(0x18,0x60)\n"
    # Hint cache: interpolation frames do not repeat reach checks or transfers.
    code+="""    L('hint_refresh');ld(232);cmp(255);R(0xf0,'hint_calc');ld(PX);E(0xc5,228);R(0xd0,'hint_calc');ld(PY);E(0xc5,229);R(0xd0,'hint_calc');ld(SCENE);E(0xc5,230);R(0xd0,'hint_calc');ld(110);E(0xc5,231);R(0xd0,'hint_calc');E(0x60)
    L('hint_calc');ld(PX);st(228);ld(PY);st(229);ld(SCENE);st(230);ld(110);st(231);R(0xf0,'hint_not_edit');imm(15);jmp('hint_show');L('hint_not_edit');ld(SCENE);cmp(2);R(0x90,'hint_world');imm(14);jmp('hint_show');L('hint_world');ld(SCENE);R(0xf0,'hint_home');jmp('hint_town');L('hint_home')
"""
    for j,(x,y,n) in enumerate(((7,10,1),(24,10,2),(7,19,3),(23,19,4),(15,19,5))):
        code+=f"    setdp(84,{x});setdp(85,{y});call('near_action');R(0xb0,'hint_home{j}');imm({n});jmp('hint_show');L('hint_home{j}')\n"
    for j,(x,y,n) in enumerate(((112,113,6),(114,115,7))):
        code+=f"    ld({x});st(84);ld({y});st(85);call('near_action');R(0xb0,'hint_live{j}');imm({n});jmp('hint_show');L('hint_live{j}')\n"
    code+="    imm(0);jmp('hint_show');L('hint_town')\n"
    for j,(x,y,n) in enumerate(((7,10,8),(24,10,9),(7,19,10),(23,19,11),(15,19,12),(15,10,13))):
        code+=f"    setdp(84,{x});setdp(85,{y});call('near_action');R(0xb0,'hint_town{j}');imm({n});jmp('hint_show');L('hint_town{j}')\n"
    code+="""    imm(0);L('hint_show');E(0xc5,232);R(0xd0,'hint_new');E(0x60);L('hint_new');st(232);addr(22*32+1);ld(232);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,'hint_tiles');sta(0x4302);W(0xa9,32);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);E(0x60)
"""
    rep("    L('irq');E(0x40)",code+"    L('irq');E(0x40)\n"+f"    L('town_sources');a.b.extend(struct.pack('<4H',0xa000,0xb000,0xc000,0xd000));L('hint_tiles');a.b.extend(b''.join(struct.pack('<H',tile(c)) for t in {HINTS!r} for c in t.ljust(16)))")
    return s

def build():
    rom,l=m7.build(extra_transform=lambda s:transform(m15.transform(m14.transform(m13.transform(m12.transform(m11.transform(m10.transform(m9.transform(m8.transform(s)))),live=3))))))
    for scene,data in enumerate(banks(3)[0]):
        off=(BANK_BASE+scene)*0x8000;assert not any(rom[off:off+len(data)]);rom[off:off+len(data)]=data
    data=object_tiles()+b''.join(town_tiles(v) for v in range(4));off=15*0x8000;assert len(data)<=0x8000 and not any(rom[off:off+len(data)]);rom[off:off+len(data)]=data
    struct.pack_into('<HH',rom,0x7fdc,0xffff,0);cs=sum(rom)&65535;struct.pack_into('<HH',rom,0x7fdc,cs^65535,cs);assert sum(rom)&65535==cs
    return rom,l
if __name__=='__main__':
    rom,l=build();Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'bore1-m16.sfc').write_bytes(rom);print(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),code_end=hex(l['chapter_limits']+8),scene_banks=[len(x) for x in banks(3)[0]]),indent=2))
