#!/usr/bin/env python3
"""M31: GBA-derived neighborhood selection and venue travel.
Stock and SA-1 share the exact same native S-CPU world logic.
"""
import functools,struct,hashlib,json,re
from pathlib import Path
import build_milestone29 as m29
import m31_world as world
from build_prototype import tile
TOWN=0x130;HOME=0x131;VEN=0x132;ROUTE=0x133;GROUP=0x134;PAGE=0x135;BANK=0x136;CHUNKS=0x137;INDEX=0x138
FLOW,SEL,ORIGIN,ART=m29.FLOW,m29.SEL,m29.ORIGIN,m29.ART
MAPDATA,MBANKS,MADDRS,MLENS,MPAL=world.menu_assets()
ROOMS,RADDRS,RLENS=world.room_banks()
RDEST=[]
for i in range(len(world.V)):
 p=0x2800
 for n in RLENS[4*i:4*i+4]:RDEST.append(p);p+=n//2
 assert p<=0x6000
TEXT=bytearray();TABLE={}
def rowtable(n,vals,pal=7):
 TABLE[n]=0x8000+len(TEXT)
 for v in vals:TEXT.extend(m29.words(v,32,pal))
def raw(n,data):TABLE[n]=0x8000+len(TEXT);TEXT.extend(data)
rowtable('lotnames',[f'{i+1:02d} / {lot[0]} / '+('HOME' if lot[5]==0 else 'COMMUNITY') if i<len(lots) else '' for lots in world.LOTS for i in range(16) for lot in [lots[i] if i<len(lots) else ('',0,0,0,0,0)]])
raw('lotkinds',bytes(lots[i][5] if i<len(lots) else 255 for lots in world.LOTS for i in range(16)))
rowtable('venuehead',[f'BORE 1 / {v[0]}' for v in world.V],0)
rowtable('venuehint',('A COUNTER / EXIT AT DOOR','SELECT A HOME LOT FIRST','A VISIT LOT / X ALL VENUES','MOVE IN / CHOOSE A HOME','ACTION COMPLETE','NOT ENOUGH MONEY','TOO TIRED TO WORK','CASH     JENES','SERVICES NOT YET PORTED'))
# Place text and action data in separate ROM bank. A signed delta is encoded
# with bias eight; all nonzero source deltas retain their sign in 0..8 needs.
def gain(x):return (max(1,(x*8+50)//100) if x>0 else -max(1,((-x)*8+50)//100) if x<0 else 0)
ACT=bytearray()
for name,_,_,_,acts in world.V:
 for i in range(4):
  if i>=len(acts):ACT.extend(bytes(8));continue
  a=acts[i];ACT.extend(bytes((a[1],*(gain(x)+8 for x in a[2:6]),a[6],0,0)))
raw('actions',ACT)
raw('clean_rows',struct.pack('<64H',*(([41]+[tile(' ')]*30+[42])*2)))
raw('collision',bytes(int(world.blocked(v,x,y)) for v in range(len(world.V)) for y in range(9,25) for x in range(4,36)))
assert len(TEXT)<0x7000
PALADDR=0xf000

def transform(s,enhanced=False):
 def rep(a,b):
  nonlocal s
  assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
 rep("b'BORE 1 SA1 M29'" if enhanced else "b'BORE 1 ISO M29'", "b'BORE 1 SA1 M31'" if enhanced else "b'BORE 1 ISO M31'")
 # 4 KiB of immutable base tile graphics moved outside code bank, exact bytes.
 rep("    addr(0x2000);E(0xc2,0x20);W(0xa9,'tiles');sta(0x4302);W(0xa9,len(tileset()));sta(0x4305);E(0xe2,0x20);reg(0x420b,1)","    reg(0x4304,31);addr(0x2000);E(0xc2,0x20);W(0xa9,'tiles');sta(0x4302);W(0xa9,len(tileset()));sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0)")
 rep("L('tiles');a.b.extend(tileset());L('home')","a.labels['tiles']=0x8000;L('home')")
 rep("setdp(254,255);setdp(112,12)",f"reg({TOWN},0);reg({HOME},0);reg({VEN},0);reg({ROUTE},0);reg({GROUP},0);setdp(254,255);setdp(112,12)")
 rep("call('move');call('actions');ld(110)",f"call('move');call('actions');W(0xad,{FLOW});R(0xf0,'world_action_finished');jmp('menu_frame_done');L('world_action_finished');ld(110)")
 rep(f"L('flow_show');sta({FLOW});",f"L('flow_show');cmp(13);R(0x90,'old_flow_show');jmp('newflow_show');L('old_flow_show');sta({FLOW});")
 rep(f"W(0xad,{ART});R(0xf0,'flow_art_load');",f"W(0xad,{ART});cmp(1);R(0xd0,'flow_art_load');")
 rep(f"L('flow_count');W(0xad,{FLOW});E(0xc2,0x20);",f"L('flow_count');W(0xad,{FLOW});cmp(16);R(0xd0,'old_flow_count');W(0xad,{VEN});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'venue_counts');E(0x60);L('old_flow_count');E(0xc2,0x20);")
 rep(f"L('flow_tick');W(0xad,{FLOW});cmp(1);",f"L('flow_tick');W(0xad,{FLOW});cmp(14);R(0xd0,'flow_check_directory');jmp('atlas_tick');L('flow_check_directory');cmp(15);R(0xd0,'flow_normal_tick');ld(EH);E(0x29,3);R(0xf0,'flow_normal_tick');jmp('directory_turn');L('flow_normal_tick');W(0xad,{FLOW});cmp(1);")
 rep(f"L('flow_choose');W(0xad,{FLOW});cmp(2);",f"L('flow_choose');W(0xad,{FLOW});cmp(13);R(0x90,'old_flow_choose');jmp('newflow_choose');L('old_flow_choose');cmp(2);")
 rep(f"L('flow_back');W(0xad,{FLOW});cmp(12);",f"L('flow_back');W(0xad,{FLOW});cmp(13);R(0x90,'old_flow_back');jmp('newflow_back');L('old_flow_back');cmp(12);")
 rep("L('flow_visit_go');setdp(SCENE,1);setdp(PX,15);setdp(PY,15);jmp('flow_resume')",f"L('flow_visit_go');reg({ROUTE},0);reg({VEN},0);imm(14);jmp('flow_show')")
 rep(f"L('flow_new_begin');call('flow_fresh');W(0xad,{m29.STARTPACK});st(PACK);jmp('flow_resume')",f"L('flow_new_begin');call('flow_fresh');W(0xad,{m29.STARTPACK});st(PACK);reg({ROUTE},1);imm(13);jmp('flow_show')")
 rep("L('flow_fresh');setdp(PX,15)",f"L('flow_fresh');reg({TOWN},0);reg({HOME},0);reg({VEN},0);reg({ROUTE},0);setdp(PX,15)")
 # Normal gameplay retains goals, needs, time and mission progress but hides
 # developer-only music, pack-number, clock-mode and redundant shortcut rows.
 rep("put(22,0,'START MENU')","put(21,0,'START MENU')")
 rep("reg(0x420b,1);L('scene_geometry');call('iso_upload')","reg(0x420b,1);call('clean_hud_map');L('scene_geometry');call('iso_upload')")
 rep("    ld(72);R(0xf0,'audio_not_loading');", "    call('show_debug_hud');R(0xf0,'audio_track_cached');ld(72);R(0xf0,'audio_not_loading');")
 rep("    addr(24*32+18);call('campaign_x');W(0xbd,'group_ids');E(0x18,0x69,tile('0'));sta(0x2118);W(0x9c,0x2119)","    call('show_debug_hud');R(0xf0,'group_number_hidden');addr(24*32+18);call('campaign_x');W(0xbd,'group_ids');E(0x18,0x69,tile('0'));sta(0x2118);W(0x9c,0x2119);L('group_number_hidden')")
 rep("        addr(where)\n        if p is None:","        if label=='music_names16':call('show_debug_hud');R(0xf0,'text_cached241')\n        addr(where)\n        if p is None:")
 rep("L('clock_cached');ld(92);","L('clock_cached');call('show_debug_hud');R(0xf0,'clock_mode_cached');ld(92);")
 # New menus use the same cursor/edge logic as M29. The atlas has its own lot cursor.
 rep("L('flow_actions');ld(EL);E(0x29,128);R(0xf0,'flow_no_use');call('use');", "L('flow_actions');ld(EL);E(0x29,128);R(0xf0,'flow_no_use');call('world_use');")
 rep("L('flow_no_use');ld(SCENE)",f"L('flow_no_use');W(0xad,{FLOW});R(0xf0,'world_still_active');E(0x60);L('world_still_active');ld(SCENE)")
 rep("L('iso_upload');ld(SCENE)",f"L('iso_upload');W(0xad,{VEN});R(0xf0,'old_iso_upload');jmp('venue_upload');L('old_iso_upload');ld(SCENE)")
 if not enhanced:rep("L('sprite');call('hint_refresh');",f"L('sprite');W(0xad,{VEN});R(0xd0,'venue_skip_hint');call('hint_refresh');L('venue_skip_hint');")
 rep("call('motion_player')\n    ld(SCENE);",f"call('motion_player');W(0xad,{VEN});R(0xf0,'venue_old_sprite');call('iso_player');jmp('iso_hide_two');L('venue_old_sprite')\n    ld(SCENE);")
 rep("L('town_block');",f"L('town_block');W(0xad,{VEN});R(0xf0,'old_town_block');jmp('venue_block');L('old_town_block');")
 # Existing save slot fallback remains authoritative. Additional independent
 # town state record stored at +256, never overwrites the old life record.
 rep("call('save_location');imm(0xb4)","call('save_location');call('save_neighborhood');imm(0xb4)")
 rep("call('load_location');E(0x38,0x60)",f"call('load_neighborhood');call('load_location');ld(SCENE);cmp(1);R(0xf0,'town_saved_valid');reg({VEN},0);L('town_saved_valid');E(0x38,0x60)")
 # Extend count table, keep all earlier values unchanged.
 rep(f"a.b.extend(bytes({m29.COUNTS!r}))",f"a.b.extend(bytes({m29.COUNTS+(5,0,6,0)!r}))")
 # Do not open a home editor or story combat when inside a venue.
 rep("L('flow_pause_edit');cmp(2);", "L('flow_pause_edit');cmp(2);") # same check: SCENE=1 disallows editor
 # On entering a new page, initial cursor zero; atlas keeps selected lot from save.
 q=f'''    L('newflow_show');sta({FLOW});reg({SEL},0);reg(0x2100,128);reg(0x212c,1);W(0xad,{FLOW});cmp(13);R(0xd0,'newflow_atlas');imm(0);R(0x80,'newflow_page');L('newflow_atlas');cmp(14);R(0xd0,'newflow_directory');W(0xad,{HOME});sta({SEL});W(0xad,{TOWN});E(0x1a);R(0x80,'newflow_page');L('newflow_directory');cmp(15);R(0xd0,'newflow_counter');W(0xad,{GROUP});E(0x18,0x69,6);R(0x80,'newflow_page');L('newflow_counter');W(0xad,{VEN});E(0x18,0x69,8);L('newflow_page');sta({PAGE});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'newflow_banks');sta({BANK});sta(0x4304);W(0xad,{ART});W(0xcd,{BANK});R(0xd0,'newflow_art');jmp('newflow_map');L('newflow_art');W(0xad,{BANK});sta({ART});E(0x38,0xe9,32,0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'newflow_chunks');sta({CHUNKS});reg(0x0100,255);reg(0x0101,0)
'''
 # bounded 4096-byte uploads; actual data padded to whole chunks on cartridge.
 for i in range(5):
  q+=f"    W(0xad,{CHUNKS});cmp({i+1});R(0x90,'newflow_chunk{i}');addr({0x2800+i*2048});E(0xc2,0x20);W(0xa9,{0xb000+4096*i});sta(0x4302);W(0xa9,4096);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);L('newflow_chunk{i}')\n"
 q+=f'''    reg(0x2121,64);W(0xa2,0);L('newflow_pal');a.long(0xbf,{38*65536+PALADDR});sta(0x2122);E(0xe8);W(0xe0,128);R(0xd0,'newflow_pal')
    L('show_debug_hud');W(0xad,{m29.DEBUG});R(0xd0,'debug_hud_yes');ld(SCENE);cmp(2);R(0xb0,'debug_hud_yes');imm(0);E(0x60);L('debug_hud_yes');imm(1);E(0x60)
    L('clean_hud_map');call('show_debug_hud');R(0xd0,'clean_hud_done');reg(0x4304,38);addr(23*32);E(0xc2,0x20);W(0xa9,{TABLE['clean_rows']});sta(0x4302);W(0xa9,128);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);addr(4*32);E(0xc2,0x20);W(0xa9,{TABLE['clean_rows']});sta(0x4302);W(0xa9,64);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);addr(32+25);reg(0x2118,tile(' '));reg(0x2119,0);reg(0x2118,tile(' '));reg(0x2119,0);reg(0x4304,0);L('clean_hud_done');E(0x60)
    L('newflow_map');addr(0);W(0xad,{PAGE});E(0xc2,0x20);W(0x29,255);E(0x0a,0xaa);W(0xbd,'newflow_addresses');sta(0x4302);W(0xa9,1792);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);W(0xad,{FLOW});cmp(14);R(0xd0,'newflow_not_atlas');call('atlas_label');jmp('unblank');L('newflow_not_atlas');call('flow_cursor_show');W(0xad,{FLOW});cmp(16);R(0xd0,'newflow_unblank');call('venue_cash');L('newflow_unblank');jmp('unblank')
    L('atlas_index');W(0xad,{TOWN});E(0x0a,0x0a,0x0a,0x0a);sta({INDEX});W(0xad,{SEL});E(0x18);W(0x6d,{INDEX});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20,0x60)
    L('atlas_count');W(0xad,{TOWN});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'town_counts');E(0x60)
    L('atlas_label');call('atlas_index');E(0x8a);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,{TABLE['lotnames']});sta(0x4302);addr(22*32+2);W(0xa9,56);sta(0x4305);E(0xe2,0x20);reg(0x4304,38);reg(0x420b,1);reg(0x4304,0);W(0xad,{ROUTE});cmp(1);R(0xd0,'atlas_visit_label');imm(3);R(0x80,'atlas_label_status');L('atlas_visit_label');imm(2);L('atlas_label_status');jmp('world_message')
    L('atlas_tick');ld(EH);E(0x29,0x90);R(0xf0,'atlas_no_back');jmp('newflow_back');L('atlas_no_back');ld(EL);E(0x29,64);R(0xf0,'atlas_no_dir');W(0xad,{ROUTE});cmp(1);R(0xd0,'atlas_open_directory');imm(1);jmp('world_message');L('atlas_open_directory');reg({GROUP},0);imm(15);jmp('flow_show');L('atlas_no_dir');ld(EL);E(0x29,128);R(0xf0,'atlas_nav');jmp('atlas_enter');L('atlas_nav');ld(EH);E(0x29,12);cmp(8);R(0xd0,'atlas_down');W(0xad,{SEL});R(0xd0,'atlas_decrement');call('atlas_count');L('atlas_decrement');E(0x3a);sta({SEL});jmp('atlas_label');L('atlas_down');cmp(4);R(0xd0,'atlas_idle');call('atlas_count');st(TMP);W(0xad,{SEL});E(0x1a,0xc5,TMP);R(0x90,'atlas_increment');imm(0);L('atlas_increment');sta({SEL});jmp('atlas_label');L('atlas_idle');E(0x60)
    L('atlas_enter');call('atlas_index');a.long(0xbf,{38*65536+TABLE['lotkinds']});st(TMP);W(0xad,{ROUTE});cmp(1);R(0xd0,'atlas_enter_existing');ld(TMP);R(0xf0,'atlas_move_in');imm(1);jmp('world_message');L('atlas_move_in');W(0xad,{SEL});sta({HOME});L('atlas_enter_existing');ld(TMP);R(0xf0,'atlas_residential');E(0x18,0x69,18);sta({VEN});setdp(SCENE,1);R(0x80,'atlas_go');L('atlas_residential');setdp(SCENE,0);reg({VEN},0);L('atlas_go');setdp(PX,15);setdp(PY,15);reg({ROUTE},2);jmp('flow_resume')
    L('directory_turn');cmp(2);R(0xd0,'directory_next');W(0xad,{GROUP});R(0xd0,'directory_dec');imm(3);L('directory_dec');E(0x3a);R(0x80,'directory_store');L('directory_next');W(0xad,{GROUP});E(0x1a);cmp(3);R(0x90,'directory_store');imm(0);L('directory_store');sta({GROUP});imm(15);jmp('flow_show')
    L('newflow_choose');cmp(13);R(0xd0,'newflow_choose_directory');W(0xad,{SEL});sta({TOWN});reg({HOME},0);imm(14);jmp('flow_show');L('newflow_choose_directory');cmp(15);R(0xd0,'newflow_choose_action');W(0xad,{GROUP});E(0x0a);st(TMP);E(0x0a,0x18,0x65,TMP);E(0x18);W(0x6d,{SEL});E(0x1a);sta({VEN});reg({ROUTE},2);setdp(SCENE,1);setdp(PX,15);setdp(PY,17);jmp('flow_resume');L('newflow_choose_action');jmp('venue_apply')
    L('newflow_back');W(0xad,{FLOW});cmp(13);R(0xd0,'newflow_back_atlas');imm(4);jmp('flow_show');L('newflow_back_atlas');cmp(14);R(0xd0,'newflow_back_dir');W(0xad,{ROUTE});cmp(1);R(0xd0,'atlas_back_visit');imm(13);jmp('flow_show');L('atlas_back_visit');cmp(2);R(0xd0,'atlas_back_main');jmp('flow_resume');L('atlas_back_main');imm(3);jmp('flow_show');L('newflow_back_dir');cmp(15);R(0xd0,'newflow_back_counter');imm(14);jmp('flow_show');L('newflow_back_counter');jmp('flow_resume')
    L('world_use');ld(SCENE);cmp(2);R(0x90,'world_door_check');jmp('use');L('world_door_check');setdp(84,15);setdp(85,19);call('near_action');R(0xb0,'world_check_venue');reg({VEN},0);reg({ROUTE},2);imm(14);jmp('flow_show');L('world_check_venue');W(0xad,{VEN});R(0xd0,'world_counter');jmp('use');L('world_counter');setdp(84,15);setdp(85,10);call('near_action');R(0xb0,'world_no_counter');imm(16);jmp('flow_show');L('world_no_counter');E(0x60)
    L('world_message');st(TMP);addr(24*32+2);reg(0x4304,38);ld(TMP);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,{TABLE['venuehint']});sta(0x4302);W(0xa9,56);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);E(0x60)
    L('venue_cash');addr(23*32+2);reg(0x4304,38);E(0xc2,0x20);W(0xa9,{TABLE['venuehint']+7*64});sta(0x4302);W(0xa9,56);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);addr(23*32+7);ld(CASH);jmp('number')
    L('venue_apply');W(0xad,{VEN});E(0x3a,0x0a,0x0a,0x0a,0x0a,0x0a);st(TMP);W(0xad,{SEL});E(0x0a,0x0a,0x0a,0x18,0x65,TMP,0xc2,0x20);W(0x29,0x1ff);E(0xaa,0xe2,0x20);a.long(0xbf,{38*65536+TABLE['actions']+5});R(0xf0,'venue_price');ld(REST);cmp(2);R(0xb0,'venue_price');imm(6);jmp('world_message');L('venue_price');a.long(0xbf,{38*65536+TABLE['actions']});st(TMP);ld(CASH);E(0xc5,TMP);R(0xb0,'venue_pay');imm(5);jmp('world_message');L('venue_pay');E(0x38,0xe5,TMP);st(CASH)
'''
 # Correct action-index width: 18*32 exceeds 8-bit; calculate in 16-bit mode.
 old=f"W(0xad,{VEN});E(0x3a,0x0a,0x0a,0x0a,0x0a,0x0a);st(TMP);W(0xad,{SEL});E(0x0a,0x0a,0x0a,0x18,0x65,TMP,0xc2,0x20);W(0x29,0x1ff);E(0xaa,0xe2,0x20)"
 new=f"W(0xad,{VEN});E(0xc2,0x20);W(0x29,255);E(0x3a,0x0a,0x0a,0x0a,0x0a,0x0a);sta({PAGE});W(0xad,{SEL});W(0x29,255);E(0x0a,0x0a,0x0a,0x18);W(0x6d,{PAGE});E(0xaa,0xe2,0x20)"
 assert old in q;q=q.replace(old,new)
 for i,(need,timer) in enumerate((('FOOD',87),('REST',89),('WASH',90),('FUN',91))):
  q+=f"    a.long(0xbf,{38*65536+TABLE['actions']+1+i});cmp(8);R(0xf0,'venue_no_delta{i}');st(TMP);ld({need});E(0x18,0x65,TMP,0x38,0xe9,8);R(0xb0,'venue_delta_pos{i}');imm(0);L('venue_delta_pos{i}');cmp(9);R(0x90,'venue_delta_ok{i}');imm(8);L('venue_delta_ok{i}');st({need});E(0x64,{timer});L('venue_no_delta{i}')\n"
 q+=f'''    a.long(0xbf,{38*65536+TABLE['actions']+5});R(0xf0,'venue_paid');ld(CASH);E(0x18,0x69,8);cmp(100);R(0x90,'venue_wage');imm(99);L('venue_wage');st(CASH);L('venue_paid');call('venue_cash');imm(4);jmp('world_message')
    L('venue_block');W(0xad,{VEN});E(0xc2,0x20);W(0x29,255);E(0x3a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a);sta({PAGE});ld(PY);W(0x29,255);E(0x38);W(0xe9,9);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x6d,{PAGE});sta({PAGE});ld(PX);W(0x29,255);E(0x38);W(0xe9,4);E(0x18);W(0x6d,{PAGE});E(0xaa,0xe2,0x20);a.long(0xbf,{38*65536+TABLE['collision']});R(0xf0,'venue_clear');E(0x38,0x60);L('venue_clear');E(0x18,0x60)
    L('venue_upload');E(0x18,0x69,16);st(TMP);W(0xad,0x0100);E(0xc5,TMP);R(0xf0,'venue_cache');ld(TMP);sta(0x0100);reg(0x0101,0);L('venue_cache');W(0xad,{VEN});E(0x18,0x69,39);sta(0x4304);W(0xad,{VEN});E(0x3a,0x0a,0x0a,0x18,0x65,98,0xc2,0x20);W(0x29,255);E(0x0a,0xaa);addr(7*32);W(0xbd,'venue_addresses');sta(0x4302);W(0xa9,960);sta(0x4305);E(0xe2,0x20);reg(0x420b,1)
    ld(98);E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'iso_cache_bits');st(TMP);W(0xad,0x0101);E(0x25,TMP);R(0xd0,'venue_tiles_ready');W(0xad,0x0101);E(0x18,0x65,TMP);sta(0x0101);W(0xad,{VEN});E(0x3a,0x0a,0x0a,0x18,0x65,98,0xc2,0x20);W(0x29,255);E(0x0a,0xaa);W(0xbd,'venue_dest');sta(0x2116);W(0xbd,'venue_addresses');E(0x18);W(0x69,960);sta(0x4302);W(0xbd,'venue_lengths');sta(0x4305);E(0xe2,0x20);reg(0x420b,1);L('venue_tiles_ready');reg(0x4304,38);addr(0);W(0xad,{VEN});E(0x3a,0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,{TABLE['venuehead']});sta(0x4302);W(0xa9,44);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);addr(22*32+1);E(0xc2,0x20);W(0xa9,{TABLE['venuehint']});sta(0x4302);W(0xa9,54);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);E(0x60)
    L('save_neighborhood');imm(0);a.long(0x9f,base+256);W(0xad,{TOWN});a.long(0x9f,base+257);st(TMP);W(0xad,{HOME});a.long(0x9f,base+258);E(0x45,TMP);st(TMP);W(0xad,{VEN});a.long(0x9f,base+259);E(0x45,TMP,0x49,0x79);a.long(0x9f,base+260);imm(0xea);a.long(0x9f,base+256);E(0x60)
    L('load_neighborhood');reg({TOWN},0);reg({HOME},0);reg({VEN},0);a.long(0xbf,base+256);cmp(0xea);R(0xd0,'load_town_done');a.long(0xbf,base+257);cmp(5);R(0xb0,'load_town_done');st(TMP);a.long(0xbf,base+258);cmp(13);R(0xb0,'load_town_done');E(0x45,TMP);st(TMP);a.long(0xbf,base+259);cmp({len(world.V)+1});R(0xb0,'load_town_done');E(0x45,TMP,0x49,0x79);st(TMP);a.long(0xbf,base+260);E(0xc5,TMP);R(0xd0,'load_town_done');a.long(0xbf,base+257);sta({TOWN});a.long(0xbf,base+258);sta({HOME});a.long(0xbf,base+259);sta({VEN});call('atlas_count');st(TMP);W(0xad,{HOME});E(0xc5,TMP);R(0x90,'load_town_index');reg({HOME},0);L('load_town_index');call('slot_x');L('load_town_done');E(0x60)
    L('newflow_banks');a.b.extend(bytes({MBANKS!r}));L('newflow_addresses');a.b.extend(struct.pack('<{len(MADDRS)}H',*{MADDRS!r}));L('newflow_chunks');a.b.extend(bytes({tuple((n+4095)//4096 for n in MLENS[:6])+(0,)+tuple((n+4095)//4096 for n in MLENS[6:])!r}));L('town_counts');a.b.extend(bytes({tuple(map(len,world.LOTS))!r}));L('venue_counts');a.b.extend(bytes({(0,)+tuple(len(v[4]) for v in world.V)!r}));L('venue_addresses');a.b.extend(struct.pack('<{len(RADDRS)}H',*{RADDRS!r}));L('venue_lengths');a.b.extend(struct.pack('<{len(RADDRS)}H',*{RLENS!r}));L('venue_dest');a.b.extend(struct.pack('<{len(RADDRS)}H',*{tuple(RDEST)!r}))
'''
 # The assembler's addr helper switches A width: set VRAM destination before
 # 16-bit source-address computations, not in the middle of them.
 q=q.replace(f"L('atlas_label');call('atlas_index');",f"L('atlas_label');addr(22*32+2);call('atlas_index');").replace('sta(0x4302);addr(22*32+2);W(0xa9,56)','sta(0x4302);W(0xa9,56)')
 q=q.replace("E(0x0a,0xaa);addr(7*32);W(0xbd,'venue_addresses')","E(0x0a,0xaa);W(0xbd,'venue_addresses')").replace("L('venue_cache');W(0xad", "L('venue_cache');addr(7*32);W(0xad")
 # Compare bank marker using supported DP CMP, and no unsupported absolute CMP.
 q=q.replace(f"W(0xad,{ART});W(0xcd,{BANK});",f"W(0xad,{BANK});st(TMP);W(0xad,{ART});E(0xc5,TMP);")
 # Explicitly isolate legacy return-to-home when a venue is exited: resume town
 # if the user backs out of atlas rather than entering a different destination.
 rep("    L('irq');E(0x40)",q+"    L('irq');E(0x40)")
 return s

def install(r,tiles):
 def put(bank,off,data):
  p=bank*0x8000+off;assert not any(r[p:p+len(data)]),(bank,off,len(data));r[p:p+len(data)]=data
 put(31,0,tiles)
 for i,data in enumerate(MAPDATA):put(32+i+(1 if i>=6 else 0),0,data.ljust(0x3000+((MLENS[i]+4095)//4096)*4096,b'\0'))
 put(38,0,TEXT);put(38,PALADDR-0x8000,MPAL)
 for i,d in enumerate(ROOMS):put(40+i,0,d)
 struct.pack_into('<HH',r,0x7fdc,0xffff,0);cs=sum(r)&65535;struct.pack_into('<HH',r,0x7fdc,cs^65535,cs);assert sum(r)&65535==cs
 return r

def build(enhanced):
 cls=m29.Enhanced if enhanced else m29.Stock;oldrom,oldl=cls.build();a=oldl['tiles']-0x8000;tiles=bytes(oldrom[a:a+4096]);assert len(tiles)==4096
 old=m29.transform;cls.build.cache_clear();m29.transform=lambda s,e=False:transform(old(s,e),e)
 try:r,l=cls.build()
 finally:m29.transform=old;cls.build.cache_clear()
 return install(r,tiles),l
class Stock:
 @staticmethod
 @functools.lru_cache(maxsize=1)
 def build():return build(False)
class Enhanced:
 @staticmethod
 @functools.lru_cache(maxsize=1)
 def build():return build(True)
if __name__=='__main__':
 for cls,n in ((Stock,'stock'),(Enhanced,'sa1')):
  r,l=cls.build();Path('bore1-m31-'+n+'.sfc').write_bytes(r);print(n,len(r),hashlib.sha256(r).hexdigest(),hex(0xffc0-l['chapter_limits']-8),flush=True)
