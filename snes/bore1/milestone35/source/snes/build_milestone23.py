#!/usr/bin/env python3
"""M23: native, paused, edge-triggered options menu and dark high-contrast HUD.
Uses spare BG tiles and an unused tail of bank 15; no new save schema or ROM size.
"""
import functools,hashlib,json,struct,sys
from pathlib import Path
import build_milestone22 as m22
import build_milestone19 as m19
from build_prototype import chars,fonts,planar,tile
ROOT=Path(__file__).resolve().parent
MAP=0xe600
ITEMS=('RESUME','SAVE GAME','DAY LENGTH','CAMERA','APPEARANCE','MUSIC','FURNITURE','CAMPAIGN')
NOTICES=('CHOOSE AN OPTION','GAME SAVED','AVAILABLE AT HOME ONLY','UNAVAILABLE DURING COMBAT','MUSIC IS LOADING','SETTING UPDATED')

def rgb(r,g,b):return r|(g<<5)|(b<<10)
DARK=rgb(2,4,9)
PAL=m19.HUD_COLORS+(DARK,rgb(8,15,23),rgb(17,26,31),rgb(31,26,7),rgb(6,10,16),rgb(11,19,24),rgb(22,27,31),rgb(31,31,31))

def new_hud_art(data):
    data=bytearray(m19.hud_art(data))
    def put(i,rows):data[i*32:(i+1)*32]=planar(rows)
    for i,c in enumerate(chars):
        rows=[[8]*8 for _ in range(8)]
        for y,b in enumerate(fonts.get(c,b''),1):
            for x in range(5):
                if b&(16>>x):rows[y][x+1]=1
        put(i,rows)
    # Reuse the old HUD edge slots. Add a yellow selector and a blue divider.
    for i,side in ((41,0),(42,7)):
        rows=[[8]*8 for _ in range(8)]
        for row in rows:row[side]=9
        put(i,rows)
    rows=[[8]*8 for _ in range(8)]
    for y in range(1,7):
        for x in range(1,min(6,2+min(y,7-y))):rows[y][x]=11
    put(43,rows)
    put(44,[[8]*8 for _ in range(3)]+[[9]*8,[10]*8]+[[8]*8 for _ in range(3)])
    return bytes(data)

def menu_payload():
    a=[0]*(28*32)
    def put(x,y,t):
        assert x+len(t)<=31,(x,y,t)
        a[y*32+x:y*32+x+len(t)]=[tile(c) for c in t]
    for y in range(28):a[y*32]=41;a[y*32+31]=42
    for y in (0,2,20,23,27):a[y*32+1:y*32+31]=[44]*30
    put(2,1,'BORE 1 / PAUSE MENU')
    put(4,3,'ACTION');put(17,3,'CURRENT VALUE')
    for i,name in enumerate(ITEMS,1):put(4,2*i+2,name)
    put(17,4,'RETURN TO LIFE');put(17,6,'A TO CONFIRM')
    put(2,21,NOTICES[0]);put(2,22,'LIFE CLOCK AND NEEDS PAUSED')
    put(2,24,'UP/DOWN SELECT / A CONFIRM');put(2,25,'B OR START TO RESUME')
    put(2,26,'L/R MUSIC / X&SEL CAMERA')
    data=bytearray(struct.pack('<896H',*a));addresses={}
    tables={'pace':('12 MIN','24 MIN','48 MIN','PAUSED'),'camera':('VIEW 1','VIEW 2','VIEW 3','VIEW 4'),'look':tuple(x[0] for x in m22.LOOKS),'music':('NONE','DIPPER MAN','TICKING BOMB','SUNMAN SUNRISE','TREE-AGE ORIG'),'edit':('AVAILABLE','HOME ONLY','HOME ONLY','HOME ONLY','HOME ONLY','HOME ONLY'),'campaign':('BASE GAME','BOREAGOTCHI','PREHISTORY','BOREZIES','WORLD WAR BORE','BORTUA FIGHTER','BOREPILOGUE','BORE OUT MAN')}
    for label,strings in tables.items():
        addresses[label]=MAP+len(data)
        for text in strings:
            assert len(text)<=16
            data.extend(struct.pack('<16H',*(tile(c) for c in text.ljust(16))))
    addresses['notice']=MAP+len(data)
    for text in NOTICES:data.extend(struct.pack('<32H',*(tile(c) for c in text.ljust(32))))
    assert MAP+len(data)<=0x10000
    return bytes(data),addresses

DATA,SRC=menu_payload()

def transform(s):
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
    rep("b'BORE 1 ISO M22'","b'BORE 1 ISO M23'")
    rep('from build_milestone19 import hud_art','from build_milestone23 import new_hud_art as hud_art')
    rep(f"    L('palette');a.b.extend(struct.pack('<16H',*{m19.HUD_COLORS+(0,)*8!r}))",f"    L('palette');a.b.extend(struct.pack('<16H',*{PAL!r}))")
    # Make meter surrounds match the darker HUD, retaining the exact fill tile geometry.
    for i,p in enumerate(m19.METER_COLORS):
        label='meter_palette'+str(32+i*16);q=list(p);q[4]=DARK
        rep(f"    L('{label}');a.b.extend(struct.pack('<16H',*{p!r}))",f"    L('{label}');a.b.extend(struct.pack('<16H',*{tuple(q)!r}))")
    rep("put(21 if scene==0 else 25,0,'B&SEL EDIT' if scene==0 else 'AUDIO')","put(22,0,'START&SEL')")
    rep("    put(1,24,'L R MUSIC / PACK:')","    put(1,24,'L R MUSIC / PACK:')\n    if scene<2:put(20,24,'PAUSE MENU')")
    rep('for p in range(255):E(0x64,p)','for p in range(256):E(0x64,p)')
    # A menu chord intercepts before movement or normal actions. The main
    # simulation, animations and map HUD stop; native audio still progresses.
    rep("E(0x64,MOVED);call('motion_tick');ld(110)","E(0x64,MOVED);ld(255);R(0xf0,'menu_check');call('menu_tick');ld(255);R(0xf0,'menu_exit_frame');jmp('menu_frame_done');L('menu_exit_frame');jmp('frame_draw');L('menu_check');ld(110);R(0xd0,'menu_not_open');ld(JH);E(0x29,0x30);cmp(0x30);R(0xd0,'menu_not_open');ld(EH);E(0x29,0x30);R(0xf0,'menu_skip_frame');call('menu_open');L('menu_skip_frame');jmp('menu_frame_done');L('menu_not_open');call('motion_tick');ld(110)")
    rep("L('scene_visible');call('native_step');jmp('frame')","L('scene_visible');L('menu_frame_done');call('native_step');jmp('frame')")
    code=f"""    L('menu_open');setdp(255,1);reg(0x2100,128);reg(0x212c,1);reg(0x4304,15);addr(0);E(0xc2,0x20);W(0xa9,{MAP});sta(0x4302);W(0xa9,1792);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);call('menu_cursor_show');call('menu_values');jmp('unblank')
    L('menu_close');E(0x64,255);setdp(254,255);reg(0x2100,128);reg(0x212c,17);jmp('draw_scene')
    L('menu_cursor_addr');ld(255);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,66);sta(0x2116);E(0xe2,0x20,0x60)
    L('menu_cursor_clear');call('menu_cursor_addr');reg(0x2118,0);W(0x9c,0x2119);E(0x60)
    L('menu_cursor_show');call('menu_cursor_addr');reg(0x2118,43);W(0x9c,0x2119);E(0x60)
    L('menu_tick');ld(EH);E(0x29,0x90);R(0xf0,'menu_nav');jmp('menu_close');L('menu_nav');ld(EH);E(0x29,12);cmp(8);R(0xf0,'menu_up');cmp(4);R(0xf0,'menu_down');ld(EL);E(0x29,128);R(0xd0,'menu_choose');E(0x60)
    L('menu_up');call('menu_cursor_clear');ld(255);cmp(1);R(0xd0,'menu_dec');setdp(255,8);jmp('menu_cursor_show');L('menu_dec');E(0xc6,255);jmp('menu_cursor_show')
    L('menu_down');call('menu_cursor_clear');ld(255);cmp(8);R(0xd0,'menu_inc');setdp(255,1);jmp('menu_cursor_show');L('menu_inc');E(0xe6,255);jmp('menu_cursor_show')
    L('menu_choose');ld(255);cmp(1);R(0xd0,'menu_not_resume');jmp('menu_close');L('menu_not_resume');cmp(2);R(0xd0,'menu_not_save');ld(SCENE);cmp(2);R(0x90,'menu_do_save');jmp('menu_combat_locked');L('menu_do_save');call('save_game');status(16);imm(1);jmp('menu_notice')
    L('menu_not_save');cmp(3);R(0xd0,'menu_not_pace');ld(SCENE);cmp(2);R(0x90,'menu_do_pace');jmp('menu_combat_locked');L('menu_do_pace');E(0xe6,92);ld(92);E(0x29,3);st(92);nz(94);call('menu_pace');jmp('menu_updated')
    L('menu_not_pace');cmp(4);R(0xd0,'menu_not_camera');E(0xe6,98);ld(98);E(0x29,3);st(98);call('menu_camera');jmp('menu_updated')
    L('menu_not_camera');cmp(5);R(0xd0,'menu_not_look');ld(SCENE);cmp(2);R(0x90,'menu_do_look');jmp('menu_combat_locked');L('menu_do_look');call('change_look');call('menu_look');jmp('menu_updated')
    L('menu_not_look');cmp(6);R(0xd0,'menu_not_music');ld(72);R(0xf0,'menu_do_music');imm(4);jmp('menu_notice');L('menu_do_music');ld(TRACK);cmp(3);R(0x90,'menu_song_inc');imm(1);R(0x80,'menu_song_set');L('menu_song_inc');E(0x1a);L('menu_song_set');st(TRACK);call('native_request');ld(MSU);R(0xf0,'menu_song_done');call('music');L('menu_song_done');call('menu_music');jmp('menu_updated')
    L('menu_not_music');cmp(7);R(0xd0,'menu_campaign_action');ld(SCENE);R(0xf0,'menu_do_edit');imm(2);jmp('menu_notice');L('menu_do_edit');call('menu_close');jmp('editor_begin')
    L('menu_campaign_action');ld(SCENE);cmp(2);R(0x90,'menu_do_campaign');L('menu_combat_locked');imm(3);jmp('menu_notice');L('menu_do_campaign');E(0xe6,PACK);ld(PACK);E(0x29,7);st(PACK);dirty();call('menu_campaign');L('menu_updated');imm(5);jmp('menu_notice')
    L('menu_values');call('menu_pace');call('menu_camera');call('menu_look');call('menu_music');call('menu_edit');jmp('menu_campaign')
"""
    for name,p,row in [('pace',92,8),('camera',98,10),('look',253,12),('music','TRACK',14),('edit','SCENE',16),('campaign','PACK',18)]:
        code+=f"    L('menu_{name}');addr({row*32+17});reg(0x4304,15);ld({p});E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,{SRC[name]});sta(0x4302);W(0xa9,28);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);E(0x60)\n"
    code+=f"    L('menu_notice');st(TMP);addr(21*32+2);reg(0x4304,15);ld(TMP);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,{SRC['notice']});sta(0x4302);W(0xa9,56);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);E(0x60)\n"
    rep("    L('irq');E(0x40)",code+"    L('irq');E(0x40)")
    # Move the complete 47-row status-message table beyond the four appearance
    # phases in bank 14. The existing relocation regression requires headroom.
    rep("        L(label);a.b.extend(b''.join(struct.pack('<H',tile(c)) for text in strings for c in text.ljust(32)))", "        payload=b''.join(struct.pack('<H',tile(c)) for text in strings for c in text.ljust(32))\n        if label=='messages16':a.labels[label]=0xf300;message_payload=payload\n        else:L(label);a.b.extend(payload)")
    rep("        E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,label);sta(0x4302);W(0xa9,count*2);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);L('text_cached'+str(key))", "        if label=='messages16':reg(0x4304,14);ld(p)\n        E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,label);sta(0x4302);W(0xa9,count*2);sta(0x4305);E(0xe2,0x20);reg(0x420b,1)\n        if label=='messages16':reg(0x4304,0)\n        L('text_cached'+str(key))")
    rep("    rom[0x7fc0:0x7fd5]", "    assert len(message_payload)<=0xd00\n    pos=14*0x8000+0x7300\n    assert not any(rom[pos:pos+len(message_payload)])\n    rom[pos:pos+len(message_payload)]=message_payload\n    rom[0x7fc0:0x7fd5]")
    return s

@functools.lru_cache(maxsize=1)
def build():
    old=m22.transform;m22.transform=lambda s:transform(old(s));m22.build.cache_clear()
    try:rom,l=m22.build()
    finally:m22.transform=old;m22.build.cache_clear()
    start=15*0x8000+MAP-0x8000;assert not any(rom[start:start+len(DATA)]),'menu overlaps existing graphics'
    rom[start:start+len(DATA)]=DATA
    struct.pack_into('<HH',rom,0x7fdc,0xffff,0);cs=sum(rom)&65535;struct.pack_into('<HH',rom,0x7fdc,cs^65535,cs);assert sum(rom)&65535==cs
    return rom,l
if __name__=='__main__':
    rom,l=build();out=Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'bore1-m23.sfc');out.write_bytes(rom)
    print(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),code_end=hex(l['chapter_limits']+8),bank0_free=0x7fc0-(l['chapter_limits']+8-0x8000),menu_rom_bytes=len(DATA)),indent=2))
