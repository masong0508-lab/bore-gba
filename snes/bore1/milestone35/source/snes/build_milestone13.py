#!/usr/bin/env python3
"""M13: live isometric furniture, camera-relative edit mode, independent save extension."""
import hashlib,json,struct,sys
from pathlib import Path
import build_milestone7 as m7,build_milestone8 as m8,build_milestone9 as m9,build_milestone10 as m10,build_milestone11 as m11,build_milestone12 as m12
from iso_art import banks,BANK_BASE,PAL
from live_furniture_art import HIGHLIGHT_PAL
ROOT=Path(__file__).resolve().parent
# DP fields: 110 edit, 111 selected, 112..115 live position, 116..119 cancel backup,
# 120..131 OAM records, 132 swap temporary, 133..134 edit candidate, 135..139 save scratch.
FIELDS=(98,112,113,114,115)
BOUNDS=((0,4),(10,22),(11,18),(10,22),(11,18))
DEFAULTS=(0,12,12,19,17)

def transform(s):
    def rep(old,new):
        nonlocal s
        assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
    rep("b'BORE 1 ISO M12'","b'BORE 1 ISO M13'")
    rep('from iso_art import iso_map, actor_art','from iso_art import iso_map, actor_art\nfrom live_furniture_art import add_live_art')
    rep('return actor_art(extra_art(data))','return add_live_art(actor_art(extra_art(data)))')
    # Remove redundant zero geometry rows from the six HUD maps (5,760 ROM bytes).
    # Geometry already has its own independent upload.
    rep("return struct.pack('<1024H',*a)","return struct.pack('<544H',*(a[:7*32]+a[22*32:]))")
    rep("W(0xa9,2048);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);call('iso_upload')","st(140);W(0xa9,448);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);addr(22*32);E(0xc2,0x20);ld(140);E(0x18);W(0x69,448);sta(0x4302);W(0xa9,640);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);call('iso_upload')")
    rep('for color_index in (0,16,128):','for color_index in (0,16,128,144,160):')
    rep("W(0xbd,'iso_palette' if color_index==16 else 'actor_palette' if color_index==128 else 'palette')","W(0xbd,'iso_palette' if color_index in (16,144) else 'selected_palette' if color_index==160 else 'actor_palette' if color_index==128 else 'palette')")
    rep("    L('actor_palette');",f"    L('selected_palette');a.b.extend(struct.pack('<16H',*{HIGHLIGHT_PAL!r}))\n    L('actor_palette');")
    rep('for p in range(110):E(0x64,p)','for p in range(142):E(0x64,p)')
    rep("call('load_game');call('native_request')","setdp(112,12);setdp(113,12);setdp(114,19);setdp(115,17);call('load_game');call('native_request')")
    # Home is the only place with editable furnishing positions. Existing combat path untouched.
    rep("ld(SCENE);cmp(2);R(0xb0,'iso_both');call('iso_player');jmp('iso_hide')","ld(SCENE);R(0xd0,'iso_nonhome');jmp('live_home');L('iso_nonhome');cmp(2);R(0xb0,'iso_both');call('iso_player');jmp('iso_hide_two')")
    rep("call('iso_rival');call('iso_player');E(0x60);L('iso_player_near');call('iso_player');call('iso_rival');E(0x60)","call('iso_rival');call('iso_player');jmp('iso_hide');L('iso_player_near');call('iso_player');call('iso_rival');jmp('iso_hide')")
    rep("L('iso_hide');reg(0x2104,0);","L('iso_hide_two');call('hide_one');L('iso_hide');call('hide_one');E(0x60);L('hide_one');reg(0x2104,0);")
    # While editing, all normal movement, life/clock, campaign and family actions stop.
    rep("E(0x64,MOVED);call('move');call('actions');call('advance');call('arena_tick')","E(0x64,MOVED);ld(110);R(0xf0,'normal_frame');call('editor_tick');R(0x80,'frame_draw');L('normal_frame');call('move');call('actions');ld(110);R(0xd0,'frame_draw');call('advance');call('arena_tick');L('frame_draw')")
    rep("L('move');ld(98);","L('move');ld(PX);st(OLDX);ld(PY);st(OLDY);call('read_move');ld(EH);E(0x29,15);R(0xd0,'move_now');E(0xe6,TICK);ld(TICK);cmp(5);R(0x90,'move_done');L('move_now');E(0x64,TICK)\n    for i,(mask,pos,bound,op) in enumerate([(2,PX,4,0xc6),(1,PX,27,0xe6),(8,PY,9,0xc6),(4,PY,19,0xe6)]):\n        ld(109);E(0x29,3 if i<2 else 12);cmp(mask);R(0xd0,'dir'+str(i));ld(pos);cmp(bound);R(0xf0,'move_done');E(op,pos);call('move_accept');E(0x60);L('dir'+str(i))\n    L('move_done');E(0x60)\n    L('read_move');ld(98);")
    tail="st(109);ld(EH);E(0x29,15);R(0xd0,'move_now');E(0xe6,TICK);ld(TICK);cmp(5);R(0x90,'move_done');L('move_now');E(0x64,TICK)\n    for i,(mask,pos,bound,op) in enumerate([(2,PX,4,0xc6),(1,PX,27,0xe6),(8,PY,9,0xc6),(4,PY,19,0xe6)]):\n        ld(109);E(0x29,3 if i<2 else 12);cmp(mask);R(0xd0,'dir'+str(i));ld(pos);cmp(bound);R(0xf0,'move_done');E(op,pos);nz(MOVED);E(0x60);L('dir'+str(i))\n    L('move_done');E(0x60)"
    rep(tail,"st(109);E(0x60)")
    rep("L('actions');ld(JH);E(0x29,0x20);","L('actions');ld(SCENE);R(0xd0,'editor_no_chord');ld(JH);E(0x29,0xa0);cmp(0xa0);R(0xd0,'editor_no_chord');ld(EH);E(0x29,0xa0);R(0xf0,'editor_chord_held');call('editor_begin');L('editor_chord_held');E(0x60);L('editor_no_chord');ld(JH);E(0x29,0x20);")
    rep("    status(24);E(0x60)\n    L('town_use')","    call('live_use');E(0x60)\n    L('town_use')")
    # New text messages use the same compact native HUD DMA path.
    rep("'MOVE CLOSER TO THE RIVAL')","'MOVE CLOSER TO THE RIVAL','EDIT SOFA X NEXT A OK B BACK','EDIT TABLE X NEXT A OK B BACK','FURNITURE PLACED','LAYOUT CANCELLED','THAT CELL IS OCCUPIED','SOFA / FUN AND REST','TABLE / A LITTLE FOOD','TABLE NEEDS FOOD')")
    rep("put(1,22,'D-PAD / A HIT / B EXIT' if scene>=2 else 'D-PAD / A USE / START')","put(1,22,'D-PAD / A HIT / B EXIT' if scene>=2 else 'D-PAD / A USE / START')\n    if scene==0:put(1,23,'B&SEL EDIT')")
    # Row 23 is subsequently overwritten by the existing campaign line; put
    # the short editor hint in the free right of row 0, replacing AUDIO label only at home.
    rep("put(25,0,'AUDIO')","put(25,0,'B&SEL' if scene==0 else 'AUDIO')")
    # Save fields are independent of the timing extension. A bad extension is
    # ignored without discarding the core transaction or the valid clock.
    rep("call('save_life_extension');imm(0xb4)","call('save_life_extension');call('save_layout');imm(0xb4)")
    rep("call('load_life_extension');E(0x38,0x60)","call('load_life_extension');call('load_layout');E(0x38,0x60)")
    code="""    L('live_home');ld(105);st(120);ld(106);st(121);ld(PX);E(0x18,0x65,PY,0x29,1,0x0a,0x18,0x69,96);st(122);setdp(123,0x30)
    ld(112);st(99);ld(113);st(100);call('iso_project');ld(103);st(124);ld(104);st(125);ld(98);E(0x0a,0x18,0x69,102);st(126);setdp(127,0x32)
    ld(114);st(99);ld(115);st(100);call('iso_project');ld(103);st(128);ld(104);st(129);setdp(130,110);setdp(131,0x32)
    ld(110);R(0xf0,'live_sort');ld(111);R(0xd0,'live_table_selected');setdp(127,0x34);R(0x80,'live_sort');L('live_table_selected');setdp(131,0x34);L('live_sort')
"""
    # Three-element stable sorting network, closest feet (larger screen Y) first.
    for i,(a0,b0) in enumerate(((120,124),(124,128),(120,124))):
        code+=f"    ld({a0+1});E(0xc5,{b0+1});R(0xb0,'live_sorted{i}')\n"
        for j in range(4):code+=f"    ld({a0+j});st(132);ld({b0+j});st({a0+j});ld(132);st({b0+j})\n"
        code+=f"    L('live_sorted{i}')\n"
    code+="    W(0xa2,0);L('live_oam_loop');E(0xb5,120);sta(0x2104);E(0xe8);W(0xe0,12);R(0xd0,'live_oam_loop');E(0x60)\n"
    code+="""    L('move_accept');ld(SCENE);R(0xd0,'accept_move');ld(PX);E(0xc5,112);R(0xd0,'check_table_cell');ld(PY);E(0xc5,113);R(0xf0,'blocked_move');L('check_table_cell');ld(PX);E(0xc5,114);R(0xd0,'accept_move');ld(PY);E(0xc5,115);R(0xd0,'accept_move');L('blocked_move');ld(OLDX);st(PX);ld(OLDY);st(PY);E(0x60);L('accept_move');nz(MOVED);E(0x60)
    L('live_use');ld(112);st(84);ld(113);st(85);call('near_action');R(0xb0,'live_table_use');setdp(FUN,8);E(0x64,91);ld(REST);E(0x18,0x69,2);cmp(9);R(0x90,'sofa_rest');imm(8);L('sofa_rest');st(REST);E(0x64,89);status(33);E(0x60)
    L('live_table_use');ld(114);st(84);ld(115);st(85);call('near_action');R(0xb0,'live_no_use');ld(FOOD);cmp(8);R(0xb0,'live_table_full');ld(CASH);R(0xf0,'live_table_empty');E(0xc6,CASH);ld(FOOD);E(0x18,0x69,3);cmp(9);R(0x90,'table_food');imm(8);L('table_food');st(FOOD);E(0x64,87);status(34);E(0x60);L('live_table_full');status(34);E(0x60);L('live_table_empty');status(35);E(0x60);L('live_no_use');status(24);E(0x60)
    L('editor_begin');nz(110);E(0x64,111);nz(MOVED);status(28)
"""
    for i in range(4):code+=f"    ld({112+i});st({116+i})\n"
    code+="""    E(0x60)
    L('editor_tick');ld(EH);E(0x29,0x80);R(0xf0,'editor_not_cancel');jmp('editor_cancel');L('editor_not_cancel');ld(EL);E(0x29,0x80);R(0xf0,'editor_not_accept');E(0x64,110);nz(MOVED);status(30);E(0x60);L('editor_not_accept');ld(EL);E(0x29,0x40);R(0xf0,'editor_move');ld(111);E(0x49,1);st(111);R(0xf0,'editor_pick_sofa');status(29);nz(MOVED);E(0x60);L('editor_pick_sofa');status(28);nz(MOVED);E(0x60)
    L('editor_move');ld(EH);E(0x29,15);R(0xd0,'editor_has_dir');E(0x60);L('editor_has_dir');call('read_move');ld(111);E(0x0a,0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20,0xb5,112);st(133);E(0xb5,113);st(134)
"""
    for i,(mask,p,lo,hi,op) in enumerate(((2,133,10,21,0xc6),(1,133,10,21,0xe6),(8,134,11,17,0xc6),(4,134,11,17,0xe6))):
        code+=f"    ld(109);E(0x29,{3 if i<2 else 12});cmp({mask});R(0xd0,'edit_dir{i}');ld({p});cmp({lo if op==0xc6 else hi});R(0xf0,'edit_edge{i}');E({op},{p});jmp('edit_validate');L('edit_edge{i}');E(0x60);L('edit_dir{i}')\n"
    code+="""    E(0x60)
    L('edit_validate');ld(133);cmp(15);R(0xd0,'edit_not_spawn');ld(134);cmp(15);R(0xf0,'edit_blocked');L('edit_not_spawn');ld(133);E(0xc5,PX);R(0xd0,'edit_other');ld(134);E(0xc5,PY);R(0xf0,'edit_blocked');L('edit_other');ld(111);E(0x49,1,0x0a,0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20,0xb5,112,0xc5,133);R(0xd0,'edit_apply');E(0xb5,113,0xc5,134);R(0xf0,'edit_blocked');L('edit_apply');ld(111);E(0x0a,0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);ld(133);E(0x95,112);ld(134);E(0x95,113);nz(MOVED);E(0x60);L('edit_blocked');status(32);E(0x60)
    L('editor_cancel');E(0x64,110);nz(MOVED);status(31)
"""
    for i in range(4):code+=f"    ld({116+i});st({112+i})\n"
    code+="    E(0x60)\n    L('save_layout');imm(0);a.long(0x9f,base+46);setdp(SUM,0x63);setdp(XOR,0x95)\n"
    for i,p in enumerate(FIELDS):code+=f"    ld({p});a.long(0x9f,base+{47+i});E(0x18,0x65,SUM);st(SUM);ld({p});E(0x45,XOR);st(XOR)\n"
    code+="    ld(SUM);a.long(0x9f,base+52);ld(XOR);a.long(0x9f,base+53);imm(0xd3);a.long(0x9f,base+46);E(0x60)\n    L('load_layout');a.long(0xbf,base+46);cmp(0xd3);R(0xf0,'layout_valid');E(0x60);L('layout_valid');setdp(SUM,0x63);setdp(XOR,0x95)\n"
    for i,(lo,hi) in enumerate(BOUNDS):
        code+=f"    a.long(0xbf,base+{47+i});cmp({lo});R(0xb0,'layout_min{i}');E(0x60);L('layout_min{i}');cmp({hi});R(0x90,'layout_max{i}');E(0x60);L('layout_max{i}');st({135+i});E(0x18,0x65,SUM);st(SUM);ld({135+i});E(0x45,XOR);st(XOR)\n"
    for i,p in enumerate(('SUM','XOR')):code+=f"    a.long(0xbf,base+{52+i});E(0xc5,{p});R(0xf0,'layout_sum{i}');E(0x60);L('layout_sum{i}')\n"
    code+="    ld(136);E(0xc5,138);R(0xd0,'layout_unique');ld(137);E(0xc5,139);R(0xd0,'layout_unique');E(0x60);L('layout_unique')\n"
    for i in (136,138):code+=f"    ld({i});cmp(15);R(0xd0,'layout_nospawn{i}');ld({i+1});cmp(15);R(0xd0,'layout_nospawn{i}');E(0x60);L('layout_nospawn{i}')\n"
    for i,p in enumerate(FIELDS):code+=f"    ld({135+i});st({p})\n"
    code+="    E(0x60)\n"
    rep("    L('irq');E(0x40)",code+"    L('irq');E(0x40)")
    return s

def build():
    rom,labels=m7.build(extra_transform=lambda s:transform(m12.transform(m11.transform(m10.transform(m9.transform(m8.transform(s)))),live=True)))
    for scene,data in enumerate(banks(True)[0]):
        offset=(BANK_BASE+scene)*0x8000;assert not any(rom[offset:offset+len(data)]);rom[offset:offset+len(data)]=data
    struct.pack_into('<HH',rom,0x7fdc,0xffff,0);cs=sum(rom)&65535;struct.pack_into('<HH',rom,0x7fdc,cs^65535,cs);assert sum(rom)&65535==cs
    return rom,labels
if __name__=='__main__':
    rom,l=build();Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'bore1-m13.sfc').write_bytes(rom);print(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),code_end=hex(l['chapter_limits']+8)),indent=2))
