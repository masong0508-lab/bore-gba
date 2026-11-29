#!/usr/bin/env python3
"""Native SNES free-skate practice in the town park."""
from pathlib import Path
import hashlib
import sys

import build_milestone6 as m6
import build_milestone9 as m9
from skate_park_art import BOARD_RACK, SKATE_ROLL, SKATE_OLLIE, SKATE_GRIND

# Practice state is transient. Reset it on entry and keep the M9 SRAM format.
POS, COAST, AIR, HEIGHT, RAIL, GRACE, COMBO, BANK, HUNDREDS, NOTE, PHASE, ARC_OFFSET = range(176,188)
# Heights in pixels, at 50 physics ticks/second. Catch a rail at eight pixels on descent.
ARC = (0,2,4,6,8,10,12,13,14,15,16,16,16,15,14,13,12,10,8,6,4,2,0)
RAIL_ARC = tuple(height + max(0, 8 - frame//2) for frame, height in enumerate(ARC))
CATCH = 18
NOTES = ('FREE PRACTICE','OLLIE','GRIND','LANDED','BANKED','BAIL','LAP COMPLETE')
PARK_BANK = 13  # First free LoROM bank after the six reserved soundtrack slots.


def upgrade(source):
    source = m9.upgrade(source)

    def replace(old, new):
        nonlocal source
        assert source.count(old)==1, old
        source = source.replace(old,new)

    replace("b'BORE 1 NATIVE M9'", "b'BORE 1 NATIVE M10'")
    replace('from build_milestone9 import phone_graphics',
            'from skate_park_art import skate_map, skate_tiles\nfrom build_milestone9 import phone_graphics')
    replace('return phone_graphics(space_tiles(extend_tiles(data)))',
            'return skate_tiles(phone_graphics(space_tiles(extend_tiles(data))))')
    replace('if scene==1: town_port(a)', f"""if scene==1:
        town_port(a);put(10,17,'BOARD')
        a[19*32+11]={BOARD_RACK}""")
    replace("(15,10,'launch')]", "(15,10,'launch'),(11,19,'skate_enter')]")
    # Put the park map outside bank 0. Every scene selects its own DMA bank.
    replace("addr(0);ld(SCENE);E(0xc2,0x20);W(0x29,255);E(0x0a,0xaa);W(0xbd,'maps')",
            f"""addr(0);ld(SCENE);cmp(7);R(0xd0,'local_scene_map')
    reg(0x4304,{PARK_BANK});E(0xc2,0x20);W(0xa9,0x8000);R(0x80,'map_addr')
    L('local_scene_map');reg(0x4304,0);ld(SCENE);E(0xc2,0x20);W(0x29,255);E(0x0a,0xaa);W(0xbd,'maps')""")
    replace('    rom[0x7fc0:0x7fd5]', f"""    park_map=skate_map()
    assert len(park_map)==2048 and not any(rom[{PARK_BANK}*0x8000:{PARK_BANK}*0x8000+2048])
    rom[{PARK_BANK}*0x8000:{PARK_BANK}*0x8000+2048]=park_map
    rom[0x7fc0:0x7fd5]""")
    replace("call('move');call('actions');call('advance')", """ld(SCENE);cmp(7);R(0xd0,'walk_controls')
    call('skate_tick');call('music_controls');R(0x80,'after_controls')
    L('walk_controls');call('move');call('actions');L('after_controls');call('advance')""")
    # A owns the boarding frame; the town handler would otherwise interpret B
    # as an arena exit after A had already switched to the skate scene.
    replace("call('use');L('no_use')", "call('use');ld(SCENE);cmp(7);R(0xd0,'no_use');E(0x60);L('no_use')")
    replace("L('no_save')", "L('no_save');L('music_controls')")
    replace("cmp(6);R(0xd0,'arena_check')", "cmp(6);R(0x90,'arena_check')")
    replace("L('sprite');reg(0x2102,0)", "L('sprite');ld(SCENE);cmp(7);longif(0xf0,'skate_sprite','world_sprite');reg(0x2102,0)")
    replace("L('hud');call('homecoming_update')",
            "L('hud');ld(SCENE);cmp(7);longif(0xf0,'skate_hud','world_hud');call('homecoming_update')")

    routines = f"""
    def skate_note(n):
        setdp({NOTE},n);dirty()
    L('skate_enter')
    for p in range({POS},{ARC_OFFSET}+1): E(0x64,p)
    setdp(SCENE,7);setdp(PX,4);setdp(PY,17);setdp({POS},32)
    call('draw_scene');E(0x60)
    L('skate_leave');setdp(SCENE,1);setdp(PX,11);setdp(PY,19)
    status(11);call('draw_scene');E(0x60)

    # Buffer A before gating simulation on region. A quick press on an NTSC
    # skipped tick still starts a jump. B dismisses practice immediately.
    L('skate_tick');ld(EH);E(0x29,0x80);longif(0xd0,'skate_leave','skate_staying')
    ld(JH);E(0x29,1);R(0xf0,'no_push');setdp({COAST},12);L('no_push')
    ld(EL);E(0x29,0x80);R(0xf0,'no_ollie')
    ld({AIR});R(0xd0,'no_ollie');ld({COAST});R(0xd0,'start_ollie')
    ld({RAIL});R(0xf0,'no_ollie');L('start_ollie')
    ld({RAIL});R(0xf0,'flat_ollie');imm({len(ARC)});L('flat_ollie');st({ARC_OFFSET})
    E(0x64,{RAIL},0x64,{GRACE});setdp({AIR},1);skate_note(1);nz(MOVED)
    L('no_ollie');ld({PHASE});E(0x18,0x69,50,0xc5,88);R(0xb0,'skate_step')
    st({PHASE});E(0x60);L('skate_step');E(0x38,0xe5,88);st({PHASE})
    # Coast loses speed over twelve ticks. Locking onto a rail carries the board forward.
    ld({RAIL});R(0xd0,'skate_fast');ld({COAST});R(0xf0,'after_roll')
    E(0xc6,{COAST});cmp(7);R(0xb0,'skate_fast');imm(1);R(0x80,'skate_roll')
    L('skate_fast');imm(2);L('skate_roll');E(0x18,0x65,{POS});cmp(216)
    R(0x90,'still_on_course');imm(216);L('still_on_course');st({POS});nz(MOVED)
    L('after_roll');ld(PX);st(OLDX);ld({POS});E(0x4a,0x4a,0x4a);st(PX)
    ld({AIR});R(0xf0,'not_airborne');jmp('skate_airborne')
    L('not_airborne');ld({RAIL});R(0xf0,'skate_ground');jmp('skate_grinding')

    L('skate_ground');ld({GRACE});R(0xf0,'skate_finish')
    E(0xc6,{GRACE});R(0xd0,'skate_finish');call('skate_bank')
    L('skate_finish');ld({POS});cmp(216);R(0x90,'skate_done');call('skate_bank')
    call('skate_rack');skate_note(6);L('skate_done');E(0x60)

    L('skate_airborne');ld({AIR});E(0x18,0x65,{ARC_OFFSET},0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20)
    W(0xbd,'skate_arc');st({HEIGHT});nz(MOVED);ld({AIR});cmp({CATCH});R(0xd0,'air_continue')
    ld(PX);cmp(12);R(0x90,'air_continue');cmp(19);R(0xb0,'air_continue')
    ld(JL);E(0x29,0x40);longif(0xf0,'skate_bail','catch_rail')
    E(0x64,{AIR});nz({RAIL});imm(5);call('skate_add');skate_note(2);E(0x60)
    L('air_continue');ld({AIR});cmp({len(ARC)-1});R(0xb0,'skate_landed')
    E(0xe6,{AIR},0x60)
    L('skate_landed');E(0x64,{AIR},0x64,{RAIL},0x64,{HEIGHT})
    imm(5);call('skate_add');setdp({GRACE},24);skate_note(3);nz(MOVED);E(0x60)
    L('skate_grinding');ld(PX);cmp(19);R(0xb0,'skate_landed')
    ld(JL);E(0x29,0x40);R(0xf0,'skate_bail');ld(PX);E(0xc5,OLDX);R(0xf0,'skate_done')
    imm(2);call('skate_add');E(0x60)
    L('skate_bail');call('skate_rack');skate_note(5);E(0x60)
    L('skate_rack');setdp({POS},32);setdp(PX,4)
    for p in ({COAST},{AIR},{HEIGHT},{RAIL},{GRACE},{COMBO}): E(0x64,p)
    nz(MOVED);E(0x60)

    # Keep a two-digit live combo and a three-digit bank. Practice never pays wages.
    L('skate_add');E(0x18,0x65,{COMBO});cmp(100);R(0x90,'combo_ok');imm(99)
    L('combo_ok');st({COMBO});dirty();E(0x60)
    L('skate_bank');ld({COMBO});R(0xf0,'bank_done');E(0x64,{COMBO},0x18,0x65,{BANK})
    cmp(100);R(0x90,'store_bank');E(0x38,0xe9,100);st({BANK});ld({HUNDREDS});cmp(9)
    R(0xb0,'bank_max');E(0xe6,{HUNDREDS});R(0x80,'bank_post')
    L('bank_max');imm(99);L('store_bank');st({BANK});L('bank_post');skate_note(4)
    L('bank_done');E(0x60)

    L('skate_sprite');reg(0x2102,0);reg(0x2103,0);ld({POS});E(0x38,0xe9,4);sta(0x2104)
    imm(17*8-8);E(0x38,0xe5,{HEIGHT});sta(0x2104)
    ld({RAIL});R(0xf0,'board_off_rail');imm({SKATE_GRIND});R(0x80,'board_pose')
    L('board_off_rail');ld({AIR});R(0xf0,'board_grounded');imm({SKATE_OLLIE});R(0x80,'board_pose')
    L('board_grounded');imm({SKATE_ROLL});L('board_pose');sta(0x2104);reg(0x2104,0x30)
    jmp('enemy_hidden')
    L('skate_hud');E(0x64,DIRTY);num_at({COMBO},2*32+9);ascii_at({HUNDREDS},2*32+25);num_at({BANK},2*32+26)
    addr(4*32+1);ld({NOTE});E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0xaa,0xe2,0x20)
    W(0xa0,16);L('skate_note_char');W(0xbd,'skate_notes');sta(0x2118);W(0x9c,0x2119)
    E(0xe8,0x88);R(0xd0,'skate_note_char');E(0x60)
    L('skate_arc');a.b.extend(bytes({(ARC+RAIL_ARC)!r}))
    L('skate_notes');a.b.extend(tile(ch) for note in {NOTES!r} for ch in note.ljust(16))
"""
    replace("    L('irq');E(0x40)", routines+"    L('irq');E(0x40)")
    return source


def build():
    return m6.build(transform=upgrade)


if __name__=='__main__':
    rom,_ = build()
    path = Path(sys.argv[1] if len(sys.argv)>1 else 'bore1-m10.sfc')
    path.write_bytes(rom)
    print(f'{path.name}  {len(rom)} bytes  SHA-256 {hashlib.sha256(rom).hexdigest()}')
