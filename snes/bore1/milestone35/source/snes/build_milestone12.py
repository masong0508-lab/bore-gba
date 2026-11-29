#!/usr/bin/env python3
"""M12: native Mode 1 isometric scene rendering, four views and projected OBJ motion."""
import hashlib,json,struct,sys
from pathlib import Path
import build_milestone7 as m7,build_milestone8 as m8,build_milestone9 as m9,build_milestone10 as m10,build_milestone11 as m11
from iso_art import PAL,ACTOR_PAL,banks,BANK_BASE,WORD_BASE
ROOT=Path(__file__).resolve().parent
# Logical world controls rotate with the camera. Index = view*16 + dpad.
def move_table():
    perm=((1,2,4,8),(8,4,1,2),(2,1,8,4),(4,8,2,1))
    return bytes(sum(perm[v][i] for i in range(4) if mask&(1<<i)) for v in range(4) for mask in range(16))

def transform(s,live=False):
    def rep(old,new):
        nonlocal s
        assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
    payloads,addresses,lengths=banks(live)
    rep("b'BORE 1 NATIVE M11'","b'BORE 1 ISO M12'")
    rep('from build_milestone8 import extra_art, decorate','from build_milestone8 import extra_art, decorate\nfrom iso_art import iso_map, actor_art')
    rep('return extra_art(data)','return actor_art(extra_art(data))')
    rep("    put(1,22,'MOVE / A STRIKE / B EXIT'", "    iso_map(a,scene)\n    put(1,22,'D-PAD / A HIT / B EXIT'")
    rep("'MOVE / A USE / START SAVE'","'D-PAD / A USE / START'")
    rep("'SELECT PACK / X CAMPAIGN'","'SEL PACK / X CAMPAIGN'")
    rep("if scene<2:put(26,22,'Y&SEL')","put(26,22,'Y&SEL' if scene<2 else 'X&SEL')")
    # Existing HUD uses palette 0, geometry 1 and native OBJ palette 0 ($80).
    rep('for color_index in (0,128):','for color_index in (0,16,128):')
    rep("W(0xbd,'palette');sta(0x2122)","W(0xbd,'iso_palette' if color_index==16 else 'actor_palette' if color_index==128 else 'palette');sta(0x2122)")
    rep("    L('palette');",f"    L('iso_palette');a.b.extend(struct.pack('<16H',*{PAL!r}))\n    L('actor_palette');a.b.extend(struct.pack('<16H',*{ACTOR_PAL!r}))\n    L('palette');")
    # Dynamic camera action takes priority over group/secondary campaign buttons.
    rep("L('actions');ld(SCENE);", "L('actions');ld(JH);E(0x29,0x20);R(0xf0,'iso_normal_actions');ld(JL);E(0x29,0x40);R(0xf0,'iso_normal_actions');ld(EH);E(0x29,0x20);st(97);ld(EL);E(0x29,0x40,0x05,97);R(0xf0,'iso_chord_held');E(0xe6,98);ld(98);E(0x29,3);st(98);call('draw_scene');L('iso_chord_held');E(0x60);L('iso_normal_actions');ld(SCENE);")
    # No new CPU opcode needed: OR of edge conditions via addition instead.
    rep('E(0x29,0x40,0x05,97)','E(0x29,0x40,0x18,0x65,97)')
    rep("L('move');ld(EH);", "L('move');ld(98);E(0x0a,0x0a,0x0a,0x0a);st(97);ld(JH);E(0x29,15,0x18,0x65,97,0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'iso_move_table');st(109);ld(EH);")
    rep('ld(JH);E(0x29,3 if i<2 else 12);cmp(mask)','ld(109);E(0x29,3 if i<2 else 12);cmp(mask)')
    # Scene-specific HUD tiles are loaded first, then the selected geometric map.
    rep("reg(0x420b,1);nz(MOVED);dirty();nz(82);E(0x60)","reg(0x420b,1);call('iso_upload');nz(MOVED);dirty();nz(82);E(0x60)")
    # Projection and actual OAM order by projected feet depth (lower index wins
    # when two objects overlap). All positions derive from shared world geometry.
    begin=s.index("    L('sprite');");end=s.index("    L('move');",begin)
    code="""    L('sprite');reg(0x2102,0);reg(0x2103,0);ld(PX);st(99);ld(PY);st(100);call('iso_project');ld(103);st(105);ld(104);st(106)
    ld(SCENE);cmp(2);R(0xb0,'iso_both');call('iso_player');jmp('iso_hide')
    L('iso_both');ld(ENX);st(99);ld(ENY);st(100);call('iso_project');ld(103);st(107);ld(104);st(108);ld(106);E(0xc5,108);R(0xb0,'iso_player_near');call('iso_rival');call('iso_player');E(0x60);L('iso_player_near');call('iso_player');call('iso_rival');E(0x60)
    L('iso_player');ld(105);sta(0x2104);ld(106);sta(0x2104);ld(PX);E(0x18,0x65,PY,0x29,1,0x0a,0x18,0x69,96);sta(0x2104);reg(0x2104,0x30);E(0x60)
    L('iso_rival');ld(107);sta(0x2104);ld(108);sta(0x2104);reg(0x2104,100);reg(0x2104,0x30);E(0x60)
    L('iso_hide');reg(0x2104,0);reg(0x2104,240);reg(0x2104,0);reg(0x2104,0);E(0x60)
    L('iso_project');ld(99);E(0x38,0xe5,100);st(101);ld(99);E(0x18,0x65,100);st(102);ld(98);R(0xf0,'iso_view0');cmp(1);R(0xf0,'iso_view1');cmp(2);R(0xf0,'iso_view2');jmp('iso_view3')
"""
    for view,(xp,xsign,xc,yp,ysign,yc) in enumerate(((101,1,102,102,1,18),(102,-1,32,101,1,102),(101,-1,120,102,-1,195),(102,1,190,101,-1,111))):
        code+=f"    L('iso_view{view}');ld({xp});E(0x0a,0x18,0x65,{xp},0x0a);"
        if xsign<0:code+='E(0x49,255,0x1a);'
        code+=f'E(0x18,0x69,{xc});st(103);ld({yp});E(0x0a,0x18,0x65,{yp});'
        if ysign<0:code+='E(0x49,255,0x1a);'
        code+=f'E(0x18,0x69,{yc});st(104);E(0x60)\n'
    s=s[:begin]+code+s[end:]
    rep('for p in range(97):E(0x64,p)','for p in range(110):E(0x64,p)')
    # Geometry map + only referenced unique tiles. A full scene swap is forced
    # blank, with channel 0 source bank restored before normal HUD transfers.
    rep("    L('irq');E(0x40)",f"""    L('iso_upload');ld(SCENE);E(0x18,0x69,{BANK_BASE});sta(0x4304);ld(SCENE);E(0x0a,0x0a,0x18,0x65,98,0xc2,0x20);W(0x29,255);E(0x0a,0xaa,0xe2,0x20)
    addr(7*32);E(0xc2,0x20);W(0xbd,'iso_addresses');sta(0x4302);W(0xa9,960);sta(0x4305);E(0xe2,0x20);reg(0x420b,1)
    addr({WORD_BASE});E(0xc2,0x20);W(0xbd,'iso_addresses');E(0x18);W(0x69,960);sta(0x4302);W(0xbd,'iso_lengths');sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);E(0x60)
    L('irq');E(0x40)
    L('iso_addresses');a.b.extend(struct.pack('<24H',*{addresses!r}));L('iso_lengths');a.b.extend(struct.pack('<24H',*{lengths!r}));L('iso_move_table');a.b.extend({move_table()!r})""")
    # M11's bank zero was nearly full. Remove redundant blank arena geometry
    # from the six old maps by keeping the top/bottom HUD data compact instead.
    # Here the original map data is retained, but the instruction/data size
    # is below the LoROM header after shortening the mission title stride.
    return s

def build():
    rom,labels=m7.build(extra_transform=lambda s:transform(m11.transform(m10.transform(m9.transform(m8.transform(s))))))
    for scene,data in enumerate(banks()[0]):
        offset=(BANK_BASE+scene)*0x8000;assert not any(rom[offset:offset+len(data)]),'art overlaps previous data';rom[offset:offset+len(data)]=data
    struct.pack_into('<HH',rom,0x7fdc,0xffff,0);cs=sum(rom)&65535;struct.pack_into('<HH',rom,0x7fdc,cs^65535,cs);assert sum(rom)&65535==cs
    return rom,labels
if __name__=='__main__':
    rom,labels=build();out=Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'bore1-m12.sfc');out.write_bytes(rom)
    print(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),scene_banks=[len(x) for x in banks()[0]],view_count=24,tile_upload_bytes=list(banks()[2])),indent=2))
