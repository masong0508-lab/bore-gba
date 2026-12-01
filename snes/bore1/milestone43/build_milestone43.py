#!/usr/bin/env python3
"""M43 native tabbed Options: bounded settings, contextual help and explicit saves."""
import argparse
import functools
import hashlib
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'milestone42'))
import build_milestone42 as prior
from build_prototype import chars
from build_milestone22 import LOOKS
from m27_decor import NAMES

m40, m35, m29 = prior.m40, prior.m35, prior.m29
NEED, LIGHT, REPEAT = 0x18d, 0x18e, 0x18f
PAGE, ROWS, TIMER, KEY, DIRECTION, ITEM, VALUE, DRAWROW = 0x190, 0x191, 0x199, 0x19a, 0x19b, 0x19c, 0x19d, 0x19e
CLOCK_MODE, PLOT_SIZE = 0x19f, 0x1a0
# Unused gap in each 64-byte neighborhood snapshot (core occupies a separate region).
SAVE_OFFSET = 264
MAP_OFFSET, VALUE_OFFSET, HELP_OFFSET, NOTICE_OFFSET, CLOCK_OFFSET = 0x201000, 0x205000, 0x205b00, 0x205e00, 0x206000
PAGES = (('LIFE', (0,1,2,3)), ('TIME', (0,4)), ('VIDEO', (1,2,3,5)),
         ('AUDIO', (6,)), ('INPUT', (7,)), ('HUD', (8,)), ('ROOMS', (3,9)), ('DATA', (10,)))
# (label, values, default index, context help). Audio uses the existing track IDs.
OPTIONS = (
    ('DAY LENGTH', ('12 MIN','24 MIN','48 MIN','PAUSED'), 0, 'SET THE SPEED OF GAME TIME'),
    ('CAMERA', ('VIEW 1','VIEW 2','VIEW 3','VIEW 4'), 0, 'ROTATE THE ISOMETRIC VIEW'),
    ('APPEARANCE', tuple(x[0] for x in LOOKS), 0, 'CHANGE YOUR BORE COLORS'),
    ('ROOM STYLE', tuple(NAMES), 0, 'CHANGE THE CURRENT ROOM'),
    ('NEED DRAIN', ('NORMAL','SLOW','FAST','OFF'), 0, 'PASSIVE NEEDS / NOT ACTIONS'),
    ('LIGHTING', ('AUTO','DAYLIGHT','NIGHT'), 0, 'AUTO FOLLOWS THE GAME CLOCK'),
    ('SOUNDTRACK', tuple(m29.SHORT[1:8]), 0, 'X TESTS VOICES IN VOICE MODE'),
    ('MENU REPEAT', ('OFF','SLOW','NORMAL','FAST'), 0, 'HOLD UP OR DOWN IN OPTIONS'),
    ('CLOCK', ('24 HOUR','12 HOUR','HIDDEN'), 0, '12 HOUR USES A AM AND P PM'),
    ('DEFAULT PLOT', tuple(f'{n}X{n}' for n in range(3,11)), 0, 'START SIZE IN LAND EDITOR'),
    ('SAVE GAME', ('A SAVE',), 0, 'PAUSE ONLY / SAVES ALL LIFE'),
)
assert len(PAGES) == 8 and len(OPTIONS) == 11
assert all(len(v)<=14 and set(v)<=set(chars) for _,vs,_,_ in OPTIONS for v in vs)
assert all(len(h)<=28 and set(h)<=set(chars) for _,_,_,h in OPTIONS)
VALUES = b''.join(b''.join(m29.words(v,16,7) for v in vs+('',)*(8-len(vs))) for _,vs,_,_ in OPTIONS)
HELPS = b''.join(m29.words(h,32,7) for _,_,_,h in OPTIONS)
NOTICES = ('', 'GAME AND OPTIONS SAVED', 'START OR CONTINUE LIFE FIRST', 'NOT AVAILABLE DURING COMBAT', 'MUSIC LOADING / PLEASE WAIT')
NOTICE = b''.join(m29.words(h,32,7) for h in NOTICES)
CLOCK12 = b''.join(m29.words(f'{(i*8//60)%12 or 12:02}:{i*8%60:02}'+('A' if i<90 else 'P'),6,0) for i in range(180))+m29.words('',6,0)

def low(offset):
    return 0x8000 + offset - m40.PAGE


def install_options(rom):
    # Keep original menu logo and outer backdrop; replace only the inner panel.
    p = m29.MAPBANK*0x8000+6*2048
    original = bytes(rom[p:p+2048])
    maps = bytearray()
    for page, (title, items) in enumerate(PAGES):
        tilemap = bytearray(original)
        def put(x,y,s,n,pal=6):
            off=(y*32+x)*2
            tilemap[off:off+n*2]=m29.words(s,n,pal)
        for y in range(7,28): put(1,y,'',30)
        x=1
        for i,label in enumerate(('LIF','TIM','VID','SND','IN','HUD','LOT','DAT')):
            put(x,7,label,len(label),7 if i==page else 6);x+=len(label)+1
        # Separate current tab heading rather than hiding selected-page state.
        put(2,8,f'{page+1}/8  {title} OPTIONS',28,7)
        for row,item in enumerate(items):
            put(3,9+row*2,OPTIONS[item][0],13)
        put(2,18,'ABOUT THIS SETTING',28,7)
        if page==3:
            put(2,21,'6 SONGS / 30 VOICE CLIPS',28)
            put(2,22,'MUSIC AND VOICES ALTERNATE',28)
            put(2,23,'TRACK CHOICE IS SESSION ONLY',28)
        elif page==7:
            put(2,21,'A SAVES LIFE FROM PAUSE',28)
            put(2,22,'NO ERASE OR RESET OF SAVES',28)
            put(2,23,'TITLE SETTINGS ARE TEMPORARY',28)
        else:
            put(2,21,'CHANGES APPLY IMMEDIATELY',28)
            put(2,22,'SAVE GAME KEEPS LIFE OPTIONS',28)
            put(2,23,'SELECT RESETS SELECTED VALUE',28)
        put(2,25,'L R PAGE / UP DOWN ROW',28,7)
        put(2,26,'LEFT RIGHT A CHANGE',28,7)
        put(2,27,'SELECT RESET / B BACK',28,7)
        maps.extend(tilemap)
    for off,data in ((MAP_OFFSET,maps),(VALUE_OFFSET,VALUES),(HELP_OFFSET,HELPS),(NOTICE_OFFSET,NOTICE),(CLOCK_OFFSET,CLOCK12)):
        assert off+len(data)<=m40.PAGE_END and not any(rom[off:off+len(data)])
        rom[off:off+len(data)]=data


def transform(source, enhanced):
    def rep(old,new):
        nonlocal source
        assert source.count(old)==1,old
        source=source.replace(old,new)
    bank=m40.table_bank(enhanced)
    restore6=struct.unpack_from('<H',m29.PAL,80)[0]
    restore7=struct.unpack_from('<H',m29.PAL,112)[0]
    title='BORE 1 SA1' if enhanced else 'BORE 1 ISO'
    rep(f"b'{title} M42'", f"b'{title} M43'")
    rep("call('load_game');R(0x90,'boot_no_save')",f"reg({NEED},0);reg({LIGHT},0);reg({REPEAT},0);reg({CLOCK_MODE},0);reg({PLOT_SIZE},0);call('load_game');R(0x90,'boot_no_save')")
    # Need rates affect passive drain only. Slow uses alternate world quanta;
    # fast advances each of the four existing counters twice per quantum.
    rep("L('life_quantum');E(0x64,CLOCK);nz(94)",f"L('life_quantum');E(0x64,CLOCK);nz(94);W(0xad,{NEED});cmp(3);R(0xd0,'opt_need_slow');jmp('opt_need_done');L('opt_need_slow');cmp(1);R(0xd0,'opt_need_run');ld(88);E(0x29,1);R(0xd0,'opt_need_run');jmp('opt_need_done');L('opt_need_run')")
    for p,addr in (('FOOD',87),('REST',89),('WASH',90),('FUN',91)):
        rep(f'E(0xe6,{addr});ld({addr});', f"W(0xad,{NEED});cmp(2);R(0xd0,'opt_need_{p}');E(0xe6,{addr});L('opt_need_{p}');E(0xe6,{addr});ld({addr});")
    rep("L('life_FUN_done')", "L('life_FUN_done');L('opt_need_done')")
    rep("L('light_tick');ld(88);",f"L('light_tick');W(0xad,{LIGHT});R(0xf0,'opt_light_auto');cmp(1);R(0xd0,'opt_light_night');jmp('light_day');L('opt_light_night');jmp('light_night');L('opt_light_auto');ld(88);")
    rep("st(251);addr(5*32+26);ld(88);",f"st(251);W(0xad,{CLOCK_MODE});R(0xf0,'opt_clock_normal');jmp('opt_clock_special');L('opt_clock_normal');addr(5*32+26);ld(88);")
    rep("L('land_editor_init');reg(371,3);reg(372,3)",f"L('land_editor_init');W(0xad,{PLOT_SIZE});E(0x18,0x69,3);sta(371);sta(372)")
    rep("call('save_land');call('slot_x');imm(0xb4)","call('save_land');call('slot_x');call('opt_save');imm(0xb4)")
    rep("call('load_residences');call('slot_x');call('load_location')","call('load_residences');call('slot_x');call('opt_load');call('load_location')")
    rep("L('flow_art_ready');reg(0x4304,20);", "L('flow_art_ready');W(0xad,288);cmp(7);R(0xd0,'opt_other_page');jmp('opt_open');L('opt_other_page');reg(0x4304,20);")
    rep("L('flow_normal_tick');W(0xad,288);cmp(1);", "L('flow_normal_tick');W(0xad,288);cmp(7);R(0xd0,'opt_other_tick');jmp('opt_tick');L('opt_other_tick');cmp(1);")
    q=f"""
    L('opt_open');reg({PAGE},0);reg({KEY},0);reg({TIMER},0)
    W(0xa2,0);imm(0);L('opt_clear_rows');W(0x9d,{ROWS});E(0xe8);W(0xe0,8);R(0xd0,'opt_clear_rows');jmp('opt_draw')
    L('opt_count');W(0xad,{PAGE});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'opt_counts');E(0x60)
    L('opt_item');W(0xad,{PAGE});E(0x0a,0x0a,0x18);W(0x6d,289);E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'opt_items');sta({ITEM});E(0x60)
    L('opt_draw');reg(0x2100,128);reg(0x2121,104);reg(0x2122,4);reg(0x2122,61);reg(0x2121,120);reg(0x2122,4);reg(0x2122,61);reg(0x4304,{bank});addr(0);W(0xad,{PAGE});E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,{low(MAP_OFFSET)});sta(0x4302);W(0xa9,1792);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0)
    reg({DRAWROW},0);L('opt_draw_loop');W(0xad,{DRAWROW});sta(289);call('opt_value');W(0xad,{DRAWROW});E(0x1a);sta({DRAWROW});st(TMP);call('opt_count');E(0xc5,TMP);R(0xd0,'opt_draw_loop')
    W(0xad,{PAGE});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,{ROWS});sta(289);call('flow_cursor_show');call('opt_help');jmp('unblank')
    L('opt_help');call('opt_item');addr(19*32+2);reg(0x4304,{bank});W(0xad,{ITEM});E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,{low(HELP_OFFSET)});sta(0x4302);W(0xa9,56);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);E(0x60)
    L('opt_value');call('opt_item');call('opt_read');sta({VALUE});W(0xad,289);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,9*32+16);sta(0x2116);E(0xe2,0x20);reg(0x4304,{bank});W(0xad,{ITEM});E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a);sta(0x012a);W(0xad,{VALUE});W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x6d,0x012a);E(0x18);W(0x69,{low(VALUE_OFFSET)});sta(0x4302);W(0xa9,28);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);E(0x60)
    L('opt_tick');ld(EH);E(0x29,0x90);R(0xf0,'opt_tabs');reg(0x2121,104);reg(0x2122,{restore6&255});reg(0x2122,{restore6>>8});reg(0x2121,120);reg(0x2122,{restore7&255});reg(0x2122,{restore7>>8});jmp('flow_back');L('opt_tabs');ld(EL);E(0x29,0x30);cmp(0x20);R(0xd0,'opt_tab_next');W(0xad,{PAGE});R(0xd0,'opt_tab_dec');imm(8);L('opt_tab_dec');E(0x3a);jmp('opt_tab_set');L('opt_tab_next');cmp(0x10);R(0xd0,'opt_nav');W(0xad,{PAGE});E(0x1a);cmp(8);R(0x90,'opt_tab_set');imm(0);L('opt_tab_set');sta({PAGE});reg({KEY},0);jmp('opt_draw')
    L('opt_nav');ld(EH);E(0x29,12);cmp(8);R(0xf0,'opt_nav_go');cmp(4);R(0xf0,'opt_nav_go');call('opt_repeat');cmp(8);R(0xf0,'opt_nav_go');cmp(4);R(0xd0,'opt_changes');L('opt_nav_go');sta({KEY});st(TMP);reg({TIMER},0);call('flow_cursor_clear');ld(TMP);cmp(8);R(0xd0,'opt_down');W(0xad,289);R(0xd0,'opt_up_dec');call('opt_count');L('opt_up_dec');E(0x3a);R(0x80,'opt_row_set');L('opt_down');call('opt_count');st(TMP);W(0xad,289);E(0x1a,0xc5,TMP);R(0x90,'opt_row_set');imm(0);L('opt_row_set');sta(289);W(0xad,{PAGE});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xad,289);W(0x9d,{ROWS});call('flow_cursor_show');call('opt_help');imm(0);jmp('opt_notice')
    L('opt_changes');ld(EH);E(0x29,32);R(0xf0,'opt_lr');imm(0);jmp('opt_change');L('opt_lr');ld(EH);E(0x29,3);cmp(2);R(0xd0,'opt_right');imm(2);jmp('opt_change');L('opt_right');cmp(1);R(0xf0,'opt_next');ld(EL);E(0x29,128);R(0xd0,'opt_next');ld(EL);E(0x29,64);R(0xf0,'opt_idle');W(0xad,{PAGE});cmp(3);R(0xd0,'opt_idle');jmp('voice_preview');L('opt_idle');E(0x60);L('opt_next');imm(1);jmp('opt_change')
    L('opt_repeat');W(0xad,{REPEAT});R(0xf0,'opt_repeat_clear');ld(JH);E(0x29,12);cmp(8);R(0xf0,'opt_repeat_held');cmp(4);R(0xd0,'opt_repeat_clear');L('opt_repeat_held');st(TMP);W(0xad,{KEY});E(0xc5,TMP);R(0xf0,'opt_repeat_count');L('opt_repeat_clear');reg({KEY},0);reg({TIMER},0);imm(0);E(0x60)
    L('opt_repeat_count');W(0xad,{TIMER});E(0x1a);sta({TIMER});st(TMP);W(0xad,{REPEAT});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'opt_delays');E(0xc5,TMP);R(0xb0,'opt_repeat_none');reg({TIMER},0);W(0xad,{KEY});E(0x60);L('opt_repeat_none');imm(0);E(0x60)
    L('opt_change');sta({DIRECTION});call('opt_item');cmp(10);R(0xd0,'opt_adjust');ld(EL);E(0x29,128);R(0xd0,'opt_data_action');E(0x60);L('opt_data_action');W(0xad,290);cmp(1);R(0xd0,'opt_save_block');ld(SCENE);cmp(2);R(0xb0,'opt_save_combat');call('save_game');imm(1);jmp('opt_notice');L('opt_save_combat');imm(3);jmp('opt_notice');L('opt_save_block');imm(2);jmp('opt_notice')
    L('opt_adjust');cmp(6);R(0xd0,'opt_adjust_read');ld(72);R(0xf0,'opt_adjust_read');imm(4);jmp('opt_notice');L('opt_adjust_read');call('opt_read');sta({VALUE});W(0xad,{ITEM});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'opt_limits');st(TMP);W(0xad,{DIRECTION});R(0xd0,'opt_change_direction');imm(0);R(0x80,'opt_commit');L('opt_change_direction');cmp(2);R(0xd0,'opt_increase');W(0xad,{VALUE});R(0xd0,'opt_decrease');ld(TMP);L('opt_decrease');E(0x3a);R(0x80,'opt_commit');L('opt_increase');W(0xad,{VALUE});E(0x1a,0xc5,TMP);R(0x90,'opt_commit');imm(0);L('opt_commit');sta({VALUE});call('opt_store');call('opt_value');call('opt_help');imm(0);jmp('opt_notice')
    L('opt_notice');st(TMP);addr(24*32+2);reg(0x4304,{bank});ld(TMP);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,{low(NOTICE_OFFSET)});sta(0x4302);W(0xa9,56);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);E(0x60)
    L('opt_read');W(0xad,{ITEM})
"""
    addresses=(92,98,253,0x106,NEED,LIGHT,21,REPEAT,CLOCK_MODE,PLOT_SIZE)
    for i,p in enumerate(addresses):
        q+=f"    cmp({i});R(0xd0,'opt_read_{i}');W(0xad,{p});"+("cmp(1);R(0x90,'opt_track_default');cmp(8);R(0xb0,'opt_track_default');E(0x3a,0x60);L('opt_track_default');imm(0);" if i==6 else "")+f"E(0x60);L('opt_read_{i}')\n"
    q+="    imm(0);E(0x60)\n    L('opt_store');W(0xad,"+str(ITEM)+")\n"
    for i,p in enumerate(addresses):
        q+=f"    cmp({i});R(0xd0,'opt_store_{i}');W(0xad,{VALUE});"
        if i==6:
            q+="E(0x1a,0xc5,TRACK);R(0xf0,'opt_audio_done');st(TRACK);call('native_request');ld(MSU);R(0xf0,'opt_audio_done');call('music');L('opt_audio_done');"
        else:
            q+=f"sta({p});"
            if i==0:q+="nz(94);"
            if i==2:q+="dirty();"
            if i==8:q+="setdp(251,255);"
        q+=f"E(0x60);L('opt_store_{i}')\n"
    q+="    E(0x60)\n"
    q+=f"    L('opt_counts');a.b.extend(bytes({tuple(len(items) for _,items in PAGES)!r}));L('opt_items');a.b.extend(bytes({tuple(x for _,items in PAGES for x in items+(10,)*(4-len(items)))!r}));L('opt_limits');a.b.extend(bytes({tuple(len(v) for _,v,_,_ in OPTIONS)!r}));L('opt_delays');a.b.extend(bytes((255,18,9,4)))\n"
    q+=f"""    L('opt_clock_special');addr(5*32+25);reg(0x4304,{bank});W(0xad,{CLOCK_MODE});cmp(2);R(0xf0,'opt_clock_hide');ld(88);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a);sta(0x012a);E(0x0a,0x18);W(0x6d,0x012a);E(0x18);W(0x69,{low(CLOCK_OFFSET)});R(0x80,'opt_clock_draw');L('opt_clock_hide');E(0xc2,0x20);W(0xa9,{low(CLOCK_OFFSET)+2160});L('opt_clock_draw');sta(0x4302);W(0xa9,12);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);jmp('clock_cached')
"""
    # Five bounded values; sum/XOR seeded by matching core checksums; magic before core.
    fields=((NEED,4),(LIGHT,3),(REPEAT,4),(CLOCK_MODE,3),(PLOT_SIZE,8))
    q+=f"    L('opt_save');imm(0);a.long(0x9f,base+{SAVE_OFFSET});a.long(0xbf,base+1+len(SAVE));E(0x49,0x93);st(SUM);a.long(0xbf,base+2+len(SAVE));E(0x49,0x6d);st(XOR)\n"
    for i,(p,_) in enumerate(fields,1):
        q+=f"    W(0xad,{p});a.long(0x9f,base+{SAVE_OFFSET+i});E(0x18,0x65,SUM);st(SUM);W(0xad,{p});E(0x45,XOR);st(XOR)\n"
    q+=f"    ld(SUM);a.long(0x9f,base+{SAVE_OFFSET+6});ld(XOR);a.long(0x9f,base+{SAVE_OFFSET+7});imm(0xe3);a.long(0x9f,base+{SAVE_OFFSET});E(0x60)\n"
    q+="    L('opt_load');"+''.join(f"reg({p},0);" for p,_ in fields)
    q+=f"a.long(0xbf,base+{SAVE_OFFSET});cmp(0xe3);R(0xf0,'opt_load_check');E(0x60);L('opt_load_check');a.long(0xbf,base+1+len(SAVE));E(0x49,0x93);st(SUM);a.long(0xbf,base+2+len(SAVE));E(0x49,0x6d);st(XOR)\n"
    for i,(p,limit) in enumerate(fields,1):
        q+=f"    a.long(0xbf,base+{SAVE_OFFSET+i});cmp({limit});R(0x90,'opt_load_ok{i}');E(0x60);L('opt_load_ok{i}');E(0x18,0x65,SUM);st(SUM);a.long(0xbf,base+{SAVE_OFFSET+i});E(0x45,XOR);st(XOR)\n"
    for i,k in ((6,'SUM'),(7,'XOR')):
        q+=f"    a.long(0xbf,base+{SAVE_OFFSET+i});E(0xc5,{k});R(0xf0,'opt_checksum{i}');E(0x60);L('opt_checksum{i}')\n"
    for i,(p,_) in enumerate(fields,1):q+=f"    a.long(0xbf,base+{SAVE_OFFSET+i});sta({p})\n"
    q+="    E(0x60)\n"
    rep("    L('irq');E(0x40)",q+"    L('irq');E(0x40)")
    return source


@functools.lru_cache(maxsize=2)
def build(enhanced):
    # Compose the preserved transforms under the original non-reentrant lock.
    m38,m39=m40.m38,m40.m39
    with m38.m36._build_lock:
        old=m35.transform
        def finish(s,e=False):
            s=m38.m36.finish_world_palette(old(s,e),e)
            s=m38.m37.finish_construction(s,e)
            s=m38.finish_plots(s,e)
            s=m40.finish_m40(m39.finish_finder(s,e),e)
            s=prior.finish_menu(prior.m41.finish_move(s,e),e)
            return transform(s,e)
        m35.transform=finish
        try:rom,labels=m35.build(enhanced)
        finally:m35.transform=old
    assert not any(rom[m40.PAGE:m40.PAGE_END])
    for table in m40.TABLES:
        start=m40.PAGE+table.low-0x8000
        rom[start:start+len(table.data)]=table.data
        labels[table.name]=m40.table_bank(enhanced)<<16|table.low
    rom[prior.TEXT_OFFSET:prior.TEXT_OFFSET+len(prior.TEXT)]=prior.TEXT
    prior.patch_menus(rom)
    install_options(rom)
    assert labels['chapter_limits']+8<0xffc0
    struct.pack_into('<HH',rom,0x7fdc,0xffff,0)
    checksum=sum(rom)&0xffff
    struct.pack_into('<HH',rom,0x7fdc,checksum^0xffff,checksum)
    assert sum(rom)&0xffff==checksum
    return rom,labels

class Stock:
    @staticmethod
    def build():return build(False)
class Enhanced:
    @staticmethod
    def build():return build(True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out-dir',type=Path,required=True);args=p.parse_args();args.out_dir.mkdir(parents=True,exist_ok=True)
    for name,cls in (('stock',Stock),('sa1',Enhanced)):
        rom,l=cls.build();path=args.out_dir/f'bore1-m43-{name}.sfc';path.write_bytes(rom);print(path.name,len(rom),hashlib.sha256(rom).hexdigest(),'free bank-zero bytes',0xffc0-l['chapter_limits']-8,flush=True)
