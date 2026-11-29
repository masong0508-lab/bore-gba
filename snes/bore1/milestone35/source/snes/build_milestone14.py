#!/usr/bin/env python3
"""M14: seven-item depth queue, native large objects, color-coded needs and room materials."""
import hashlib,json,struct,sys
from pathlib import Path
import build_milestone7 as m7,build_milestone8 as m8,build_milestone9 as m9,build_milestone10 as m10,build_milestone11 as m11,build_milestone12 as m12,build_milestone13 as m13
from iso_art import banks,BANK_BASE
from fixture_art import object_tiles,FIXTURES
ROOT=Path(__file__).resolve().parent
OBJ_BANK=15;OBJ_BASE=0x6000
HUD_COLORS=((0x1483,0x4ef2,0x2189,0x2dad),(0x1483,0x1f9d,0x2189,0x2dad),(0x1483,0x217d,0x2189,0x2dad))
# Proven 7-element sorting network; sort depths and their record offsets,
# not the full records. Stable tie order is deterministic.
NETWORK=((0,6),(2,3),(4,5),(0,2),(1,4),(3,6),(0,1),(2,5),(3,4),(1,2),(4,6),(2,3),(4,5),(1,2),(3,4),(5,6))

def transform(s):
    def rep(old,new):
        nonlocal s
        assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
    rep("b'BORE 1 ISO M13'","b'BORE 1 ISO M14'")
    rep('(0x2101,0x61)','(0x2101,0x63)')
    # Dedicated 8KiB tile page at $6000 words, loaded just once while blank.
    rep("for color_index in (0,16,128,144,160):","call('upload_obj_art')\n    for color_index in (0,16,32,48,64,128,144,160):")
    rep("W(0xbd,'iso_palette' if color_index in (16,144) else 'selected_palette' if color_index==160 else 'actor_palette' if color_index==128 else 'palette')","W(0xbd,'iso_palette' if color_index in (16,144) else 'selected_palette' if color_index==160 else 'actor_palette' if color_index==128 else 'meter_palette'+str(color_index) if color_index in (32,48,64) else 'palette')")
    palette_code=''
    for i,colors in enumerate(HUD_COLORS):palette_code+=f"    L('meter_palette{32+i*16}');a.b.extend(struct.pack('<16H',*{tuple(colors)+(0,)*12!r}))\n"
    rep("    L('selected_palette');",palette_code+"    L('selected_palette');")
    rep("L('bar');st(TMP);W(0xa2,0);","L('bar');st(TMP);cmp(3);R(0x90,'meter_red');cmp(6);R(0x90,'meter_amber');setdp(216,8);R(0x80,'meter_ready');L('meter_amber');setdp(216,12);R(0x80,'meter_ready');L('meter_red');setdp(216,16);L('meter_ready');W(0xa2,0);")
    rep("L('bar_store');sta(0x2118);W(0x9c,0x2119);","L('bar_store');sta(0x2118);ld(216);sta(0x2119);")
    # High table is set for 32px objects, and reset on leaving home.
    rep("L('iso_hide_two');call('hide_one');L('iso_hide');call('hide_one');E(0x60);L('hide_one');reg(0x2104,0);reg(0x2104,240);reg(0x2104,0);reg(0x2104,0);E(0x60)","L('iso_hide_two');W(0xa2,6);R(0x80,'hide_remaining');L('iso_hide');W(0xa2,5);L('hide_remaining');reg(0x2104,0);reg(0x2104,240);reg(0x2104,0);reg(0x2104,0);E(0xca);R(0xd0,'hide_remaining');setdp(214,0);setdp(215,0);jmp('write_obj_sizes')")
    rep('for p in range(142):E(0x64,p)','for p in range(217):E(0x64,p)')
    # Records are five bytes (x,y,tile,attr,large); offsets and depth keys
    # are separate for cheap comparisons. Y-depth includes actual sprite size.
    base=145; keys=190; order=197
    code="    L('live_home');ld(105);st(145);ld(106);st(146);st(190);ld(PX);E(0x18,0x65,PY,0x29,1,0x0a,0x18,0x69,96);st(147);setdp(148,0x30);E(0x64,149)\n"
    code+="    ld(112);st(99);ld(113);st(100);call('iso_project');ld(103);st(150);ld(104);st(151);st(191);ld(98);E(0x0a,0x18,0x69,102);st(152);setdp(153,0x32);E(0x64,154)\n"
    code+="    ld(114);st(99);ld(115);st(100);call('iso_project');ld(103);st(155);ld(104);st(156);st(192);setdp(157,110);setdp(158,0x32);E(0x64,159)\n"
    code+="    ld(110);R(0xf0,'queue_fixtures');ld(111);R(0xd0,'queue_table_selected');setdp(153,0x34);R(0x80,'queue_fixtures');L('queue_table_selected');setdp(158,0x34);L('queue_fixtures')\n"
    for j,(kind,x,y,t,size,stride) in enumerate(FIXTURES,3):
        p=base+5*j;large=size==32
        code+=f"    setdp(99,{x});setdp(100,{y});call('iso_project');ld(104);st({keys+j});ld(103);"
        if large:code+="E(0x38,0xe9,8);"
        code+=f"st({p});ld(104);"
        if large:code+="E(0x38,0xe9,16);"
        code+=f"st({p+1});ld(98);E(0x0a{',0x0a' if stride==4 else ''},0x18,0x69,{t});st({p+2});setdp({p+3},0x32);setdp({p+4},{int(large)})\n"
    for j in range(7):code+=f"    setdp({order+j},{5*j})\n"
    for j,(x,y) in enumerate(NETWORK):
        code+=f"    ld({keys+x});E(0xc5,{keys+y});R(0xb0,'queue_order{j}');ld({keys+x});st(132);ld({keys+y});st({keys+x});ld(132);st({keys+y});ld({order+x});st(132);ld({order+y});st({order+x});ld(132);st({order+y});L('queue_order{j}')\n"
    code+="    E(0x64,214,0x64,215)\n"
    for j in range(7):
        high=214+j//4;bits=2<<(2*(j%4))
        code+=f"    ld({order+j});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);call('queue_write_record');R(0xf0,'queue_small{j}');ld({high});E(0x09,{bits});st({high});L('queue_small{j}')\n"
    code+="    jmp('write_obj_sizes')\n    L('queue_write_record');E(0xb5,145);sta(0x2104);E(0xb5,146);sta(0x2104);E(0xb5,147);sta(0x2104);E(0xb5,148);sta(0x2104);E(0xb5,149,0x60)\n    L('write_obj_sizes');reg(0x2102,0);reg(0x2103,1);ld(214);sta(0x2104);ld(215);sta(0x2104);E(0x60)\n"
    code+=f"    L('upload_obj_art');reg(0x4304,{OBJ_BANK});addr({OBJ_BASE});E(0xc2,0x20);W(0xa9,0x8000);sta(0x4302);W(0xa9,4096);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);addr({OBJ_BASE+2048});E(0xc2,0x20);W(0xa9,0x9000);sta(0x4302);W(0xa9,4096);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);E(0x60)\n"
    start=s.index("    L('live_home');");end=s.index("    L('move_accept');",start);s=s[:start]+code+s[end:]
    return s

def build():
    rom,labels=m7.build(extra_transform=lambda s:transform(m13.transform(m12.transform(m11.transform(m10.transform(m9.transform(m8.transform(s)))),live=2))))
    for scene,data in enumerate(banks(2)[0]):
        off=(BANK_BASE+scene)*0x8000;assert not any(rom[off:off+len(data)]);rom[off:off+len(data)]=data
    art=object_tiles();off=OBJ_BANK*0x8000;assert not any(rom[off:off+len(art)]);rom[off:off+len(art)]=art
    struct.pack_into('<HH',rom,0x7fdc,0xffff,0);cs=sum(rom)&65535;struct.pack_into('<HH',rom,0x7fdc,cs^65535,cs);assert sum(rom)&65535==cs
    return rom,labels
if __name__=='__main__':
    rom,l=build();Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'bore1-m14.sfc').write_bytes(rom);print(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),code_end=hex(l['chapter_limits']+8),scene_banks=[len(x) for x in banks(2)[0]]),indent=2))
