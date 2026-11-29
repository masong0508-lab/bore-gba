#!/usr/bin/env python3
"""Native SNES homecoming for the fifth GBA BORE-OUT MAN mission."""
from pathlib import Path
import hashlib
import sys

import build_milestone4 as m4
import build_milestone6 as m6
import build_milestone7 as m7
import build_milestone8 as m8
from build_prototype import picture, planar

HINTS = m8.HINTS + ('GO HOME FROM TOWN', 'A HUG YOUR NEIGHBOR',
                     'USE THE PHONE AT HOME', 'A TELL YOUR SPACE STORY')
FIRST_HOME_HINT = 8 + len(m8.HINTS)
FLIGHTS = m8.FLIGHTS + (('PLANET EARTH IS BLUE', tuple(range(FIRST_HOME_HINT, FIRST_HOME_HINT+4))),)
PHONE_TILE = 125
GUEST_VISIBLE = 95  # Transient OAM state, zeroed at reset. Slot 9 follows the seven housemates.
GUEST_X, GUEST_Y = 18, 14


def phone_graphics(data):
    art = '00000000 00111100 01cccc10 01c11c10 00011000 001cc100 01c55c10 01111110'
    start = PHONE_TILE * 32
    assert data[start:start+32] == bytes(32)
    return data[:start] + planar(picture(art)) + data[start+32:]


def upgrade(source):
    source = m8.upgrade(m7.upgrade(source), flights=FLIGHTS, hints=HINTS)

    def replace(old, new):
        nonlocal source
        assert source.count(old) == 1, old
        source = source.replace(old, new)

    # Both the mission desk and the SRAM validator use this same table.
    limits = m4.LIMITS[:-1] + (len(FLIGHTS),)
    replace(f'MISSIONS={m4.LIMITS!r}', f'MISSIONS={limits!r}')
    replace("b'BORE 1 NATIVE M8'", "b'BORE 1 NATIVE M9'")
    replace('def screen(scene):', 'from build_milestone9 import phone_graphics\n\ndef screen(scene):')
    replace('return space_tiles(extend_tiles(data))', 'return phone_graphics(space_tiles(extend_tiles(data)))')
    replace('    if scene==1: town_port(a)', f"""    if scene==1: town_port(a)
    if scene==0:
        put(13,8,'PHONE')
        a[10*32+15]={PHONE_TILE}""")
    replace("'STATION CHECKED')", "'STATION CHECKED','WELCOME BACK HOME','A HUG AT THE DOOR','YOUR GUEST HAS ARRIVED','THEY LISTENED TO IT ALL','NO NEW MESSAGES')")
    # Set OBJ9 to the same 16x16 size as the housemates. Its low OAM bytes
    # change only when the visitor arrives or leaves, including campaign swaps.
    replace('reg(0x2104,0xaa);reg(0x2104,2)', 'reg(0x2104,0xaa);reg(0x2104,10)')
    replace("L('hud');E(0x64,DIRTY)", "L('hud');call('homecoming_update');E(0x64,DIRTY)")
    replace("    E(0x60)\n    L('town_use')", "    jmp('home_social')\n    L('town_use')")
    # PROG and CHAP count completed entries. Show the active entry number
    # during play and the last entry number on a completed campaign.
    replace("ld(PACK);E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20,0xb5,PROG);call('number')",
            "call('campaign_x');E(0xb5,PROG);W(0xdd,'mission_limits');R(0xb0,'show_mission');"
            "E(0x18,0x69,1);L('show_mission');call('number')")
    replace("addr(25*32+26);call('campaign_x');E(0xb5,CHAP);call('number')",
            "addr(25*32+26);call('campaign_x');E(0xb5,PROG);W(0xdd,'mission_limits');"
            "R(0x90,'active_chapter');W(0xbd,'chapter_limits');R(0x80,'show_chapter');"
            "L('active_chapter');E(0xb5,CHAP,0x18,0x69,1);L('show_chapter');call('number')")
    # Older builds could leave a work-shift flag set even after the fourth
    # mission. Only the last homecoming chapter uses this flag for a desk visit.
    replace("L('load_ok');status(16)", """L('load_ok');ld(PROG+7);cmp(4);R(0xd0,'loaded_progress')
    ld(CHAP+7);cmp(3);R(0xb0,'loaded_progress');E(0x64,TASK+7)
    L('loaded_progress');status(16)""")

    social = f"""
    # Carry set when home with the finale selected. Other campaigns, the town
    # and orbit must never advance a homecoming chapter.
    L('homecoming_active');ld(SCENE);R(0xd0,'home_inactive')
    ld(PACK);cmp(7);R(0xd0,'home_inactive')
    ld(PROG+7);cmp(4);R(0xd0,'home_inactive');E(0x38,0x60)
    L('home_inactive');E(0x18,0x60)

    L('homecoming_update');call('homecoming_active');R(0x90,'visitor_absent')
    ld(CHAP+7);R(0xd0,'at_home');E(0xe6,CHAP+7);status(28)
    L('at_home');ld(CHAP+7);E(0x29,1);R(0x80,'visitor_check')
    L('visitor_absent');imm(0)
    L('visitor_check');E(0xc5,{GUEST_VISIBLE});R(0xf0,'visitor_done');st({GUEST_VISIBLE})
    reg(0x2102,18);reg(0x2103,0);reg(0x2104,{GUEST_X*8-4})
    ld({GUEST_VISIBLE});R(0xf0,'visitor_hidden');imm({GUEST_Y*8-8});R(0x80,'visitor_y')
    L('visitor_hidden');imm(240)
    L('visitor_y');sta(0x2104);reg(0x2104,128);reg(0x2104,0x30)
    L('visitor_done');E(0x60)

    L('home_social');ld(PX);cmp(15);R(0xd0,'meet_neighbor');ld(PY);cmp(10);R(0xd0,'meet_neighbor')
    call('homecoming_active');R(0x90,'phone_idle');ld(CHAP+7);cmp(2);R(0xd0,'phone_idle')
    E(0xe6,CHAP+7);status(30);E(0x60)
    L('phone_idle');status(32);E(0x60)
    L('meet_neighbor');call('homecoming_active');R(0x90,'social_done')
    for pos,center in ((PX,{GUEST_X}), (PY,{GUEST_Y})):
        ld(pos);cmp(center-1);R(0x90,'social_done');cmp(center+2);R(0xb0,'social_done')
    ld(CHAP+7);cmp(1);R(0xd0,'tell_story');E(0xe6,CHAP+7);status(29);E(0x60)
    L('tell_story');cmp(3);R(0xd0,'social_done');nz(TASK+7);status(31)
    L('social_done');E(0x60)
"""
    replace("    L('irq');E(0x40)", social+"    L('irq');E(0x40)")
    return source


def build():
    return m6.build(transform=upgrade)


if __name__ == '__main__':
    rom, _ = build()
    out = Path(sys.argv[1] if len(sys.argv)>1 else 'bore1-m9.sfc')
    out.write_bytes(rom)
    print(f'{out.name}  {len(rom)} bytes  SHA-256 {hashlib.sha256(rom).hexdigest()}')
