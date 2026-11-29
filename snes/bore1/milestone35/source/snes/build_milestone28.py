#!/usr/bin/env python3
"""M28: player-first GBA menu hierarchy, normal Start pause, hidden legacy controls,
7 native music tracks (Sunman removed), and existing stock/SA-1 rendering.
Build on M27. All fixed art/maps and new music are in previously empty ROM banks.
"""
import functools,struct,hashlib,json,sys,re
from pathlib import Path
import build_milestone27 as m27,build_milestone24 as m24,build_milestone25 as m25,build_milestone26_sa1 as sa
from build_prototype import tile
from m28_flow_art import assets,COUNTS,PAGES
from build_milestone22 import LOOKS
from m27_decor import NAMES
ROOT=Path(__file__).resolve().parent
NEW_IDS={3:14,6:9,7:11,8:5}
NEW={k:(ROOT/f'new_track_{v}.bin').read_bytes() for k,v in NEW_IDS.items()}
NEW_POS={k:(22+2*i)*0x8000 for i,k in enumerate(NEW)}
PLAYLIST=(1,2,3,6,7,8,5)
TITLES=('', 'THE DIPPER MAN','THE TICKING BOMB','WHISTLER MAN','TREE-AGE FAST / ORIGINAL','GAMEPLAY VOICES / MUSIC OFF','GOTTCHO BARRACHO','AN ODE TO SPANISH FLEXICODE','TREE-AGE IN ACTION')
SHORT=('NONE','DIPPER MAN','TICKING BOMB','WHISTLER MAN','TREE-AGE ORIG','VOICES ONLY','GOTTCHO','SPANISH FLEXI','TREE-AGE')
FLOW=0x120;SEL=0x121;ORIGIN=0x122;SAVED=0x123;ART=0x124;CODE=0x125;DEBUG=0x126;STARTPACK=0x127;RNG=0x128
MAPBANK=20;ARTBANK=21;TEXTBANK=30
MAP,ARTDATA,PAL=assets();ARTPTR=0x8000;PALPTR=0xf000
TEXT=bytearray();TABLE={}
def words(s,n=28,pal=6):
    return struct.pack('<%dH'%n,*(tile(c)|(pal<<10) for c in s[:n].ljust(n)))
def table(name,vals,n,pal=6):
    TABLE[name]=0x8000+len(TEXT)
    for v in vals:TEXT.extend(words(v,n,pal))
table('status',('NO SAVED LIFE / NEW PLAYER','SAVED LIFE FOUND','GAME SAVED','AVAILABLE AT HOME ONLY','NOT AVAILABLE DURING COMBAT','MUSIC LOADING / PLEASE WAIT','SETTING UPDATED','SELECT A STORY TO BEGIN','SELECT A LOOK TO BEGIN','SAVING WILL REPLACE OLD LIFE','SELECT A SONG TO PLAY'),32,7)
table('day',('12 MIN','24 MIN','48 MIN','PAUSED'),16)
table('cam',('VIEW 1','VIEW 2','VIEW 3','VIEW 4'),16)
table('look',tuple(x[0] for x in LOOKS),16)
table('decor',NAMES,16)
table('playing',tuple(('NOW: '+t)[:28] if t else 'NO MUSIC' for t in TITLES),32,7)
table('music_names',TITLES,32,0)
table('short',SHORT,16,0)
# Keep the original time/clock tables out of bank zero as flow grows. Their
# exact existing bytes are supplied by the earlier builder, not regenerated.

def transform(s,enhanced=False):
    def rep(x,y):
        nonlocal s
        assert s.count(x)==1,(x,s.count(x));s=s.replace(x,y)
    rep("b'BORE 1 SA1 M27'" if enhanced else "b'BORE 1 ISO M27'", "b'BORE 1 SA1 M28'" if enhanced else "b'BORE 1 ISO M28'")
    # Source title boot, retain earlier save validation, but don't drop the
    # player into the world. WRAM flow state is initialized even on a soft reset.
    rep("call('load_game');setdp(222,255)","call('load_game');R(0x90,'boot_no_save');reg(0x0123,1);R(0x80,'boot_save_checked');L('boot_no_save');reg(0x0123,0);L('boot_save_checked');setdp(222,255)")
    rep("    call('draw_scene');call('sprite');call('hud');reg(0x4200,1);call('unblank')", "    reg(0x0120,0);reg(0x0121,0);reg(0x0122,0);reg(0x0124,0);reg(0x0125,0);reg(0x0126,0);reg(0x0127,0);reg(0x0128,0);reg(0x0129,0);reg(0x4200,1);imm(1);call('flow_show')")
    rep("    E(0x64,MOVED);ld(255);R(0xf0,'menu_check')", "    W(0xad,0x0128);E(0x1a);sta(0x0128);W(0xad,0x0120);R(0xf0,'flow_game_frame');call('flow_tick');jmp('menu_frame_done');L('flow_game_frame');W(0xad,0x0129);R(0xf0,'flow_game_active');reg(0x0129,0);jmp('menu_frame_done');L('flow_game_active');W(0xad,0x0126);R(0xd0,'flow_legacy_frame');ld(110);R(0xd0,'flow_legacy_frame');ld(EH);E(0x29,0x10);R(0xf0,'flow_legacy_frame');reg(0x0122,1);imm(10);call('flow_show');jmp('menu_frame_done');L('flow_legacy_frame');E(0x64,MOVED);ld(255);R(0xf0,'menu_check')")
    # No default family/pack/debug hotkeys in normal play. Preserve old
    # behavior after title-screen Konami code for continuity and old tests.
    rep("L('actions');ld(SCENE);", "L('actions');W(0xad,0x0126);R(0xd0,'legacy_actions');jmp('flow_actions');L('legacy_actions');ld(SCENE);")
    rep("a.long(0x8f,select);E(0x60)","a.long(0x8f,select);reg(0x0123,1);E(0x60)")
    rep("put(22,0,'START&SEL')","put(22,0,'START MENU')")
    rep("put(26,22,'Y&SEL' if scene<2 else 'X&SEL')","put(26,22,'X CAM' if scene<2 else 'B EXIT')")
    rep("put(1,23,'B&SEL EDIT')","put(1,23,'BUILD / BUY IN MENU')")
    rep("'DEFEAT 3 RIVALS' if scene>=2 else 'SEL PACK / X CAMPAIGN'","'DEFEAT 3 RIVALS' if scene>=2 else 'STORY IN MENU'")
    rep("put(1,24,'L R MUSIC / PACK:')","put(1,24,'MUSIC / STORY:')")
    # Existing HUD track labels are now a single banked table, replacing the
    # original Sunman row and extending the title table without eating code.
    rep("if label=='messages16':reg(0x4304,14);ld(p)",f"if label=='messages16':reg(0x4304,14);ld(p)\n        if label=='music_names16':reg(0x4304,{TEXTBANK});ld(p)")
    rep("if label=='messages16':reg(0x4304,0)","if label in ('messages16','music_names16'):reg(0x4304,0)")
    rep("if label=='messages16':a.labels[label]=0xf300;message_payload=payload\n        else:L(label);a.b.extend(payload)", f"if label=='messages16':a.labels[label]=0xf300;message_payload=payload\n        elif label=='music_names16':a.labels[label]={TABLE['music_names']}\n        else:L(label);a.b.extend(payload)")
    rep("('music_names16',('', 'THE DIPPER MAN', 'THE TICKING BOMB', 'SUNMAN SUNRISE', 'TREE-AGE FAST / ORIGINAL', 'GAMEPLAY VOICES / MUSIC OFF'))",f"('music_names16',{TITLES!r})")
    # Keep legacy options music label valid for all songs.
    a=s.index("    L('menu_music');");z=s.index("    L('menu_edit');",a)
    s=s[:a]+f"    L('menu_music');addr(465);reg(0x4304,{TEXTBANK});ld(TRACK);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,{TABLE['short']});sta(0x4302);W(0xa9,28);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);E(0x60)\n"+s[z:]
    # In normal menus all tracks play natively; MSU-1 numbers 1,2,4 still
    # have their old meaning, but a replaced ID 3 must not play stale PCM.
    rep("L('music');E(0x64,78);reg(0x2007,0);ld(TRACK);sta(0x2004)","L('music');E(0x64,78);reg(0x2007,0);E(0x64,PENDING);ld(TRACK);cmp(3);R(0xf0,'music_skip_msu');cmp(5);R(0xb0,'music_skip_msu');sta(0x2004)")
    rep("reg(0x2006,235);nz(PENDING);E(0x60)","reg(0x2006,235);nz(PENDING);L('music_skip_msu');E(0x60)")
    # New resident music payloads in four bank pairs. Existing IDs 1,2,4,5
    # use byte-identical prior transfer paths, all tracks retain 128-byte cap.
    rep("    jmp('native_track3')\n    L('native_track0')", "    cmp(6);R(0xd0,'native_extra7');jmp('native_extra6');L('native_extra7');cmp(7);R(0xd0,'native_extra8');jmp('native_extra7_code');L('native_extra8');cmp(8);R(0xd0,'native_old4');jmp('native_extra8_code');L('native_old4');jmp('native_track3')\n    L('native_track0')")
    a=s.index("    L('native_track2')");z=s.index("    L('native_track3')",a)
    def upload_code(k,label):
        seg=list(m24.segments(NEW_POS[k],len(NEW[k])));code=f"    L('{label}')\n";prefix=f'm28_{k}'
        for j,(lo,hi,base) in enumerate(seg):
            if j<len(seg)-1:code+=f"    W(0xe0,{hi});R(0xb0,'{prefix}_skip{j}');jmp('{prefix}_seg{j}');L('{prefix}_skip{j}')\n"
            else:code+=f"    jmp('{prefix}_seg{j}')\n"
        for j,(lo,hi,base) in enumerate(seg):
            code+=f"    L('{prefix}_seg{j}');a.long(0xbf,{base});sta(0x2141);E(0x8a);st(34);sta(0x2140);call('apu_ack');R(0xb0,'{prefix}_ack{j}');jmp('native_fail');L('{prefix}_ack{j}');E(0xe8);W(0xe0,{hi});R(0xd0,'{prefix}_cont{j}')\n"
            if j==len(seg)-1:code+="    jmp('native_done_bytes')\n"
            else:code+=f"    E(0xc6,77);R(0xd0,'{prefix}_boundary{j}');jmp('native_yield_chunk');L('{prefix}_boundary{j}');jmp('{prefix}_seg{j+1}')\n"
            code+=f"    L('{prefix}_cont{j}');E(0xc6,77);R(0xd0,'{prefix}_seg{j}');jmp('native_yield_chunk')\n"
        return code
    s=s[:a]+upload_code(3,'native_track2')+s[z:]
    rep("    L('native_yield_chunk');",upload_code(6,'native_extra6')+upload_code(7,'native_extra7_code')+upload_code(8,'native_extra8_code')+"    L('native_yield_chunk');")
    rep("L('voice_tick');ld(TRACK);","L('voice_tick');W(0xad,0x0120);R(0xd0,'voice_discard');ld(TRACK);")
    # Native flow functions. All state machines share one VBlank loop. No
    # secondary polling loop, so APU transfers remain serviced in all screens.
    q=f"""    L('flow_show');sta({FLOW});reg({SEL},0);reg(0x2100,128);reg(0x212c,1);W(0xad,{ART});R(0xf0,'flow_art_load');jmp('flow_art_ready');L('flow_art_load');reg({ART},1);reg(0x0100,255);reg(0x0101,0);reg(0x4304,{ARTBANK});{';'.join(f"addr({0x2800+i//2});E(0xc2,0x20);W(0xa9,{ARTPTR+i});sta(0x4302);W(0xa9,{min(4096,len(ARTDATA)-i)});sta(0x4305);E(0xe2,0x20);reg(0x420b,1)" for i in range(0,len(ARTDATA),4096))}
    reg(0x2121,64);W(0xa2,0);L('flow_pal');a.long(0xbf,{ARTBANK*0x10000+PALPTR});sta(0x2122);E(0xe8);W(0xe0,{len(PAL)});R(0xd0,'flow_pal')
    L('flow_art_ready');reg(0x4304,{MAPBANK});addr(0);W(0xad,{FLOW});E(0x3a,0xc2,0x20);W(0x29,255);E(0xaa);E(0xe2,0x20);W(0xad,{FLOW});E(0x3a,0xc2,0x20);W(0x29,255);E(0x0a,0xaa);W(0xbd,'flow_maps');sta(0x4302);W(0xa9,1792);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);call('flow_cursor_show');call('flow_refresh');jmp('unblank')
    L('flow_cursor_addr');W(0xad,{SEL});E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,290);sta(0x2116);E(0xe2,0x20,0x60)
    L('flow_cursor_clear');call('flow_cursor_addr');reg(0x2118,0);reg(0x2119,28);E(0x60)
    L('flow_cursor_show');call('flow_count');R(0xf0,'flow_cursor_done');call('flow_cursor_addr');reg(0x2118,43);reg(0x2119,28);L('flow_cursor_done');E(0x60)
    L('flow_count');W(0xad,{FLOW});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'flow_counts');E(0x60)
    L('flow_tick');W(0xad,{FLOW});cmp(1);R(0xd0,'flow_not_title');jmp('flow_title');L('flow_not_title');ld(EH);E(0x29,0x90);R(0xf0,'flow_nav');jmp('flow_back');L('flow_nav');call('flow_count');R(0xf0,'flow_idle');st(TMP);ld(EH);E(0x29,12);cmp(8);R(0xf0,'flow_up');cmp(4);R(0xf0,'flow_down');ld(EL);E(0x29,128);R(0xf0,'flow_check_audio');jmp('flow_choose');L('flow_check_audio');W(0xad,{FLOW});cmp(6);R(0xd0,'flow_idle');ld(JL);E(0x29,48);cmp(48);R(0xd0,'flow_try_voice');ld(EL);E(0x29,48);R(0xf0,'flow_idle');imm(4);jmp('flow_play_track');L('flow_try_voice');ld(EL);E(0x29,64);R(0xf0,'flow_idle');call('voice_preview');L('flow_idle');E(0x60)
    L('flow_up');call('flow_cursor_clear');W(0xad,{SEL});R(0xd0,'flow_dec');ld(TMP);L('flow_dec');E(0x3a);sta({SEL});jmp('flow_cursor_show')
    L('flow_down');call('flow_cursor_clear');W(0xad,{SEL});E(0x1a,0xc5,TMP);R(0x90,'flow_inc');imm(0);L('flow_inc');sta({SEL});jmp('flow_cursor_show')
    L('flow_title');ld(EH);E(0x05,EL);R(0xf0,'flow_title_done');W(0xad,{CODE});E(0xc2,0x20);W(0x29,255);E(0x0a,0xaa,0xe2,0x20);W(0xbd,'konami');E(0xc5,EH);R(0xd0,'flow_wrong_code');W(0xbd,'konami_low');E(0xc5,EL);R(0xd0,'flow_wrong_code');W(0xad,{CODE});E(0x1a);cmp(10);R(0xd0,'flow_code_step');reg({DEBUG},1);reg({CODE},0);jmp('flow_title_start');L('flow_code_step');sta({CODE});R(0x80,'flow_start_check');L('flow_wrong_code');reg({CODE},0);L('flow_start_check');ld(EH);E(0x29,16);R(0xf0,'flow_title_done');L('flow_title_start');W(0xad,{DEBUG});R(0xf0,'flow_title_normal');jmp('flow_resume');L('flow_title_normal');reg({ORIGIN},0);imm(2);jmp('flow_show');L('flow_title_done');E(0x60)
    L('flow_choose');W(0xad,{FLOW});cmp(2);R(0xd0,'flow_c3');jmp('flow_main_pick');L('flow_c3');cmp(3);R(0xd0,'flow_c4');jmp('flow_play_pick');L('flow_c4');cmp(4);R(0xd0,'flow_c5');jmp('flow_new_pick');L('flow_c5');cmp(5);R(0xd0,'flow_c6');jmp('flow_look_pick');L('flow_c6');cmp(6);R(0xd0,'flow_c7');jmp('flow_music_pick');L('flow_c7');cmp(7);R(0xd0,'flow_c8');jmp('flow_option_pick');L('flow_c8');cmp(8);R(0xd0,'flow_c10');jmp('flow_story_pick');L('flow_c10');cmp(10);R(0xd0,'flow_c11');jmp('flow_pause_pick');L('flow_c11');cmp(11);R(0xd0,'flow_choose_done');jmp('flow_exit_pick');L('flow_choose_done');E(0x60)
    L('flow_main_pick');reg({ORIGIN},0);W(0xad,{SEL});cmp(1);R(0xd0,'flow_main_route');reg({ORIGIN},3);reg({STARTPACK},0);L('flow_main_route');W(0xad,{SEL});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'flow_main_routes');jmp('flow_show')
    L('flow_play_pick');W(0xad,{SEL});R(0xd0,'flow_play_new');W(0xad,{SAVED});R(0xf0,'flow_continue_missing');call('load_game');R(0x90,'flow_continue_missing');setdp(SCENE,0);setdp(PX,15);setdp(PY,15);jmp('flow_resume');L('flow_continue_missing');imm(0);jmp('flow_message');L('flow_play_new');cmp(1);R(0xd0,'flow_visit');reg({STARTPACK},0);imm(4);jmp('flow_show');L('flow_visit');W(0xad,{SAVED});R(0xf0,'flow_visit_fresh');call('load_game');R(0xb0,'flow_visit_go');L('flow_visit_fresh');call('flow_fresh');L('flow_visit_go');setdp(SCENE,1);setdp(PX,15);setdp(PY,15);jmp('flow_resume')
    L('flow_new_pick');W(0xad,{SEL});R(0xd0,'flow_new_not_create');reg({ORIGIN},4);imm(5);jmp('flow_show');L('flow_new_not_create');cmp(1);R(0xd0,'flow_new_not_premade');setdp(253,0);jmp('flow_new_begin');L('flow_new_not_premade');cmp(2);R(0xd0,'flow_new_story');W(0xad,{RNG});L('flow_rand_reduce');cmp(6);R(0x90,'flow_rand_ok');E(0x38,0xe9,6);R(0x80,'flow_rand_reduce');L('flow_rand_ok');st(253);jmp('flow_new_begin');L('flow_new_story');reg({ORIGIN},2);imm(8);jmp('flow_show')
    L('flow_look_pick');W(0xad,{SEL});st(253);L('flow_new_begin');call('flow_fresh');W(0xad,{STARTPACK});st(PACK);jmp('flow_resume')
    L('flow_story_pick');W(0xad,{SEL});st(PACK);W(0xad,{ORIGIN});cmp(1);R(0xd0,'flow_story_new');jmp('flow_resume');L('flow_story_new');W(0xad,{SEL});sta({STARTPACK});setdp(253,0);jmp('flow_new_begin')
    L('flow_music_pick');W(0xad,{SEL});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'flow_playlist');L('flow_play_track');st(TMP);ld(72);R(0xd0,'flow_music_busy');ld(TMP);E(0xc5,TRACK);R(0xf0,'flow_music_show');st(TRACK);call('native_request');ld(MSU);R(0xf0,'flow_music_show');call('music');L('flow_music_show');jmp('flow_current_song');L('flow_music_busy');imm(5);jmp('flow_message')
    L('flow_option_pick');W(0xad,{SEL});R(0xd0,'flow_option_cam');E(0xe6,92);ld(92);E(0x29,3);st(92);nz(94);jmp('flow_option_done');L('flow_option_cam');cmp(1);R(0xd0,'flow_option_look');E(0xe6,98);ld(98);E(0x29,3);st(98);jmp('flow_option_done');L('flow_option_look');cmp(2);R(0xd0,'flow_option_decor');call('change_look');jmp('flow_option_done');L('flow_option_decor');W(0xad,0x0106);E(0x1a,0x29,3);sta(0x0106);L('flow_option_done');call('flow_values');imm(6);jmp('flow_message')
    L('flow_pause_pick');W(0xad,{SEL});R(0xd0,'flow_pause_save');jmp('flow_resume');L('flow_pause_save');cmp(1);R(0xd0,'flow_pause_edit');ld(SCENE);cmp(2);R(0xb0,'flow_combat_lock');call('save_game');imm(2);jmp('flow_message');L('flow_pause_edit');cmp(2);R(0xd0,'flow_pause_story');ld(SCENE);R(0xd0,'flow_home_lock');call('editor_begin');jmp('flow_resume');L('flow_home_lock');imm(3);jmp('flow_message');L('flow_pause_story');cmp(3);R(0xd0,'flow_pause_routes');ld(SCENE);cmp(2);R(0xb0,'flow_combat_lock');L('flow_pause_routes');W(0xad,{SEL});cmp(6);R(0xd0,'flow_pause_sub');ld(SCENE);cmp(2);R(0xb0,'flow_combat_lock');imm(11);jmp('flow_show');L('flow_pause_sub');W(0xad,{SEL});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'flow_pause_dest');jmp('flow_show');L('flow_combat_lock');imm(4);jmp('flow_message')
    L('flow_exit_pick');W(0xad,{SEL});cmp(2);R(0xf0,'flow_to_pause');cmp(1);R(0xf0,'flow_to_main');call('save_game');L('flow_to_main');reg({ORIGIN},0);imm(2);jmp('flow_show');L('flow_to_pause');imm(10);jmp('flow_show')
    L('flow_back');W(0xad,{FLOW});cmp(10);R(0xd0,'flow_back11');jmp('flow_resume');L('flow_back11');cmp(11);R(0xf0,'flow_to_pause');cmp(2);R(0xd0,'flow_back3');imm(1);jmp('flow_show');L('flow_back3');cmp(3);R(0xf0,'flow_to_main');cmp(4);R(0xd0,'flow_back5');imm(3);jmp('flow_show');L('flow_back5');cmp(5);R(0xd0,'flow_back_origin');W(0xad,{ORIGIN});cmp(3);R(0xf0,'flow_to_main');imm(4);jmp('flow_show');L('flow_back_origin');W(0xad,{ORIGIN});cmp(1);R(0xf0,'flow_to_pause');cmp(2);R(0xd0,'flow_to_main');reg({ORIGIN},0);imm(4);jmp('flow_show')
    L('flow_fresh');setdp(PX,15);setdp(PY,15);setdp(FOOD,8);setdp(REST,8);setdp(WASH,8);setdp(FUN,8);setdp(FAMILY,1);setdp(DAY,1);setdp(CASH,12);setdp(112,12);setdp(113,12);setdp(114,19);setdp(115,17);setdp(88,60)
    for p in (1,3,TICK,CLOCK,SCENE,PACK,STATUS,87,89,90,91,93,110,111,HP,ENHP,DEFEATS,COOLDOWN,ATICK,*range(PROG,PROG+8),*range(CHAP,CHAP+8),*range(TASK,TASK+8)):E(0x64,p)
    E(0x60)
    L('flow_resume');reg({FLOW},0);reg(0x0129,1);reg({ART},0);reg({ORIGIN},0);reg(0x212c,17);setdp(254,255);reg(0x0100,255);reg(0x0101,0);reg(0x2100,128);call('flow_restore_meter');setdp(222,255);call('light_tick');call('draw_scene');call('sprite');call('hud');call('life_clock_hud');jmp('unblank')
    L('flow_restore_meter');reg(0x2121,64);W(0xa2,0);L('flow_meter_loop');W(0xbd,'meter_palette64');sta(0x2122);E(0xe8);W(0xe0,32);R(0xd0,'flow_meter_loop');E(0x60)
    L('flow_actions');ld(EL);E(0x29,128);R(0xf0,'flow_no_use');call('use');L('flow_no_use');ld(SCENE);cmp(2);R(0x90,'flow_camera');ld(EH);E(0x29,128);R(0xf0,'flow_actions_done');call('exit_arena');E(0x60);L('flow_camera');ld(EL);E(0x29,64);R(0xf0,'flow_actions_done');E(0xe6,98);ld(98);E(0x29,3);st(98);call('draw_scene');L('flow_actions_done');E(0x60)
    L('flow_refresh');W(0xad,{FLOW});cmp(3);R(0xd0,'flow_refresh_music');W(0xad,{SAVED});jmp('flow_message');L('flow_refresh_music');cmp(6);R(0xd0,'flow_refresh_options');jmp('flow_current_song');L('flow_refresh_options');cmp(7);R(0xd0,'flow_refresh_done');jmp('flow_values');L('flow_refresh_done');E(0x60)
    L('flow_current_song');ld(TRACK);st(TMP);addr(24*32+3);reg(0x4304,{TEXTBANK});ld(TMP);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,{TABLE['playing']});jmp('flow_text28')
    L('flow_message');st(TMP);addr(24*32+3);reg(0x4304,{TEXTBANK});ld(TMP);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,{TABLE['status']});L('flow_text28');sta(0x4302);W(0xa9,54);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);E(0x60)
    L('flow_values');
"""
    for n,p,y in (('day',92,9),('cam',98,11),('look',253,13),('decor',None,15)):
        q+=f"    addr({y*32+18});reg(0x4304,{TEXTBANK});"+(f"ld({p});" if p is not None else "W(0xad,0x0106);")+f"E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,{TABLE[n]});sta(0x4302);W(0xa9,24);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0)\n"
    q+=f"    E(0x60)\n    L('flow_counts');a.b.extend(bytes({COUNTS!r}));L('flow_main_routes');a.b.extend(bytes((3,5,6,7,8,9)));L('flow_pause_dest');a.b.extend(bytes((0,0,0,8,7,6,11)));L('flow_playlist');a.b.extend(bytes({PLAYLIST!r}));L('flow_maps');a.b.extend(struct.pack('<11H',*{tuple(0x8000+i*0x800 for i in range(11))!r}))\n"
    # Konami title code: Up Up Down Down Left Right Left Right B A Start.
    # Arrays use an even index to keep the table very small in 65816 code.
    # B+A at the end are separate presses; Start opens the main menu.
    q+="    L('konami');a.b.extend(bytes((8,0,8,0,4,0,4,0,2,0,1,0,2,0,1,0,128,0,0,0)));L('konami_low');a.b.extend(bytes((0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,128,0)))\n"
    # Avoid unsupported ORA dp in the old CPU subset: check either edge.
    q=q.replace("ld(EH);E(0x05,EL);R(0xf0,'flow_title_done');", "ld(EH);R(0xd0,'flow_title_edge');ld(EL);R(0xf0,'flow_title_done');L('flow_title_edge');")
    # Code unlocks after B,A, then Start. Do not automatically advance after A.
    q=q.replace(f"reg({DEBUG},1);reg({CODE},0);jmp('flow_title_start')", f"reg({DEBUG},1);reg({CODE},0);E(0x60)")
    rep("    L('irq');E(0x40)",q+"    L('irq');E(0x40)")
    return s

def install(rom,enhanced):
    def place(bank,offset,data):
        p=bank*0x8000+offset;assert not any(rom[p:p+len(data)]),(bank,offset,len(data));rom[p:p+len(data)]=data
    place(MAPBANK,0,MAP);place(ARTBANK,ARTPTR-0x8000,ARTDATA);place(ARTBANK,PALPTR-0x8000,PAL);place(TEXTBANK,0,TEXT)
    # Remove the Sunman payload, not merely its visible title. The historical
    # assets are retained in source for rebuilding the older milestones only.
    p=sa.TRACK_POS[2] if enhanced else m24.AUDIO_OFFSETS[2];old=m24.AUDIO[2]
    assert rom[p:p+len(old)]==old;rom[p:p+len(old)]=bytes(len(old))
    for k,data in NEW.items():place(NEW_POS[k]//0x8000,0,data)
    # M23's inherited static text table is unreachable for new music values;
    # overwrite the obsolete Sunman label there too for archive inspection.
    p=15*0x8000+61120-0x8000+3*32;rom[p:p+32]=words('WHISTLER MAN',16,0)
    struct.pack_into('<HH',rom,0x7fdc,0xffff,0);cs=sum(rom)&65535;struct.pack_into('<HH',rom,0x7fdc,cs^65535,cs);assert sum(rom)&65535==cs
    return rom
class Stock:
    @staticmethod
    @functools.lru_cache(maxsize=1)
    def build():return build(False)
class Enhanced:
    @staticmethod
    @functools.lru_cache(maxsize=1)
    def build():return build(True)
def build(enhanced):
    old=m27.transform;cls=m27.Enhanced if enhanced else m27.Stock;cls.build.cache_clear();m27.transform=lambda s,enhanced=False:transform(old(s,enhanced),enhanced)
    try:rom,l=cls.build()
    finally:m27.transform=old;cls.build.cache_clear()
    return install(rom,enhanced),l
if __name__=='__main__':
    for cls,n in ((Stock,'stock'),(Enhanced,'sa1')):
        r,l=cls.build();Path('bore1-m28-'+n+'.sfc').write_bytes(r);print(n,len(r),hashlib.sha256(r).hexdigest(),hex(0xffc0-l['chapter_limits']-8),flush=True)
