#!/usr/bin/env python3
"""Native SNES expansion objectives and a playable BORE-OUT MAN orbital station."""
from pathlib import Path
import hashlib
import struct
import sys

import build_milestone6 as m6
import build_milestone7 as m7
from build_prototype import picture, planar, tile

# The first eight HUD strings already belong to the eight campaign ledgers.
READY, LANDED_HINT, COMPLETE = 8, 9, 10
SHIFT, SHOP, PARK, BED, BEACON, OXYGEN, ARRAY, ANTENNA = range(11, 19)
HINTS = ('RETURN TO MISSION DESK', 'B LAND / GO TO THE DESK', 'CAMPAIGN COMPLETE',
         'WORK A TOWN SHIFT', 'BUY FLIGHT SUPPLIES', 'TRAIN AT THE PARK', 'REST IN YOUR BED',
         'ORBIT / TEST THE BEACON', 'ORBIT / CHECK OXYGEN', 'ORBIT / ALIGN THE ARRAY',
         'ORBIT / FIX THE ANTENNA')
FLIGHTS = (
    ('BURNT OUT', (SHIFT, SHOP, PARK, BEACON)),
    ('PROTEIN PILLS', (PARK, SHOP, BED, OXYGEN)),
    ('HELMET ON', (BEACON, OXYGEN, PARK, ARRAY)),
    ('TIN CAN', (SHOP, OXYGEN, ARRAY, ANTENNA)),
)
# Unused BG tile IDs between the M6 furniture and OBJ poses.
STAR, DECK, PORT, SIGNAL, AIR, DISH, PANEL = range(118, 125)
STATIONS = ((7, 10, SIGNAL, 'BEACON', BEACON), (24, 10, AIR, 'OXYGEN', OXYGEN),
            (7, 19, DISH, 'ANTENNA', ANTENNA), (23, 19, PANEL, 'ARRAY', ARRAY))


def space_tiles(data):
    tiles = (
        '00000000 00000000 00000000 00000100 00000000 00000000 00000000 00000000',
        '55555555 53333335 53533335 53333335 53333335 53333535 53333335 55555555',
        '00011000 001cc100 001ff100 001cc100 011cc110 01cccc10 00499400 00099000',
        '00010000 001c1000 00010000 00555000 000c0000 000c0000 000c0000 05555500',
        '00055000 00511500 00511500 005cc500 005cc500 00511500 00511500 00055000',
        '01000010 0c100c10 00cc1100 000cc000 00050000 00055000 00005000 00555500',
        '1cc55cc1 1cc55cc1 1cc55cc1 55555555 1cc55cc1 1cc55cc1 00055000 00555500',
    )
    data = bytearray(data)
    for index, art in enumerate(tiles, STAR):
        pos = index * 32
        assert data[pos:pos+32] == bytes(32)
        data[pos:pos+32] = planar(picture(art))
    return bytes(data)


def town_port(cells):
    cells[10*32+15] = PORT
    cells[8*32+13:8*32+17] = map(tile, 'PORT')


def orbit_map(town):
    # Use the same HUD addresses and movement bounds as home/town.
    cells = list(struct.unpack('<1024H', town))
    def write(x, y, label):
        cells[y*32+x:y*32+x+len(label)] = map(tile, label)
    write(1, 0, 'BORE 1 / ORBIT'.ljust(23))
    write(1, 22, 'MOVE / A USE / B LAND'.ljust(30))
    write(1, 23, 'BORE OUT MAN / ORBITAL STATION')
    for y in range(7, 22):
        for x in range(3, 29):
            cells[y*32+x] = (
                DECK if y in (10, 14, 19) or x in (7, 15, 23, 24)
                else STAR if (x*7+y*3) % 5 == 0 else 0
            )
    for x, y, icon, label, _ in STATIONS:
        cells[y*32+x] = icon
        write(x-len(label)//2, y-2, label)
    cells[14*32+15] = PORT
    return struct.pack('<1024H', *cells)


def upgrade(source, *, flights=FLIGHTS, hints=HINTS):
    def replace(old, new):
        nonlocal source
        assert source.count(old) == 1, old
        source = source.replace(old, new)

    replace('def screen(scene):',
            'from build_milestone8 import space_tiles, town_port, orbit_map\n\ndef screen(scene):')
    replace('return extend_tiles(data)', 'return space_tiles(extend_tiles(data))')
    replace('    decorate_scene(a,scene)', '    decorate_scene(a,scene)\n    if scene==1: town_port(a)')
    replace("    L('maps')", "    L('orbit');a.b.extend(orbit_map(screen(1)))\n    L('maps')")
    replace("'arena2','arena3'):", "'arena2','arena3','orbit'):")
    replace("b'BORE 1 NATIVE M7'", "b'BORE 1 NATIVE M8'")

    # Only award activity credit after the interaction has actually succeeded.
    replace("nz(TASK+6);nz(TASK+7)", f"nz(TASK+6);imm({SHIFT});call('flight_event')")
    replace("nz(TASK);status(9)", f"nz(TASK);imm({SHOP});call('flight_event');status(9)")
    replace("nz(TASK+2);status(11)", f"nz(TASK+2);imm({PARK});call('flight_event');status(11)")
    replace("setdp(TASK+task,1);E(0x60)", f"setdp(TASK+task,1)\n        if i==1: imm({BED});call('flight_event')\n        E(0x60)")
    replace("(23,19,'mission')]", "(23,19,'mission'),(15,10,'launch')]")

    # Scene 6 shares the level controls with the arenas, but has no rival, HP
    # display, strikes or combat update. B lands at the port in town.
    replace("L('use');ld(SCENE);cmp(2)", "L('use');ld(SCENE);cmp(6);longif(0xf0,'orbit_use','not_orbit');cmp(2)")
    replace("L('exit_arena');setdp", "L('exit_arena');ld(SCENE);cmp(6);longif(0xf0,'land','combat_exit');setdp")
    for guard, end in (("R(0x90,'enemy_hidden')", 'enemy_hidden'), ("R(0x90,'hud_done')", 'hud_done')):
        replace(guard, guard+";cmp(6);R(0xf0,'"+end+"')")
    replace("L('arena_tick');ld(SCENE);cmp(2)", "L('arena_tick');ld(SCENE);cmp(6);R(0xd0,'arena_check');E(0x60);L('arena_check');cmp(2)")
    # dirty() loads 1 into A and changes Z. Branch on the actual remaining HP.
    replace("E(0xc6,HP);dirty();R(0xd0,'arena_tick_done')", "E(0xc6,HP);dirty();ld(HP);R(0xd0,'arena_tick_done')")

    replace('for s in TASK_NAMES for c', f'for s in TASK_NAMES+{hints!r} for c')
    titles = tuple('BORE OUT MAN / '+title if len(title) <= 15 else title for title, _ in flights)
    assert all(len(title) <= 30 for title in titles)
    replace('for s in CAMPAIGNS for c', f'for s in CAMPAIGNS+{titles!r} for c')
    replace("'ARENA EXITED')", "'ARENA EXITED','SELECT BORE OUT MAN TO FLY','DOCKED AT ORBITAL STATION','LANDED AT TOWN PORT','STATION CHECKED')")
    # Select string indices before the existing fixed-width HUD transfer.
    replace("addr(where);ld(p);E(0xc2,0x20);", """addr(where)
        if tag=='taskline': call('objective_hint')
        elif tag=='campaignline': call('campaign_title')
        else: ld(p)
        E(0xc2,0x20);""")

    flight_steps = tuple(action for _, steps in flights for action in steps)
    code = f"""
    L('launch');ld(PACK);cmp(7);R(0xf0,'lift_off')
    status(24);E(0x60)
    L('lift_off');setdp(SCENE,6);setdp(PX,15);setdp(PY,14)
    status(25);call('draw_scene');E(0x60)
    L('land');setdp(SCENE,1);setdp(PX,15);setdp(PY,10)
    status(26);call('draw_scene');E(0x60)
    L('orbit_use')
    for x,y,event in {tuple((x,y,e) for x,y,_,_,e in STATIONS)!r}:
        skip='other_station'+str(event)
        ld(PX);cmp(x);R(0xd0,skip);ld(PY);cmp(y);R(0xd0,skip)
        imm(event);call('flight_event');status(27);E(0x60);L(skip)
    E(0x60)

    # The M5 save layout already has four missions with four chapters each.
    L('flight_step');ld(PROG+7);E(0x0a,0x0a,0x18,0x65,CHAP+7)
    E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'flight_steps');E(0x60)
    L('flight_event');st(TMP);ld(PACK);cmp(7);R(0xd0,'event_done')
    ld(PROG+7);cmp({len(flights)});R(0xb0,'event_done')
    call('flight_step');E(0xc5,TMP);R(0xd0,'event_done');nz(TASK+7)
    L('event_done');E(0x60)
    L('flight_steps');a.b.extend(bytes({flight_steps!r}))

    L('objective_hint');call('campaign_x');E(0xb5,PROG);W(0xdd,'mission_limits')
    R(0x90,'ongoing');imm({COMPLETE});E(0x60)
    L('ongoing');E(0xb5,TASK);R(0xf0,'pending_task');ld(SCENE);cmp(6)
    R(0xf0,'return_from_orbit');imm({READY});E(0x60)
    L('return_from_orbit');imm({LANDED_HINT});E(0x60)
    L('pending_task');ld(PACK);cmp(7);R(0xd0,'generic_task');jmp('flight_step')
    L('generic_task');E(0x60)
    L('campaign_title');ld(PACK);cmp(7);R(0xd0,'title_ready')
    ld(PROG+7);cmp({len(flights)});R(0xb0,'space_complete');E(0x18,0x69,8,0x60)
    L('space_complete');imm(7);L('title_ready');E(0x60)
"""
    replace("    L('irq');E(0x40)", code+"    L('irq');E(0x40)")
    return source


def build():
    return m6.build(transform=lambda source: upgrade(m7.upgrade(source)))


if __name__ == '__main__':
    rom, _ = build()
    path = Path(sys.argv[1] if len(sys.argv)>1 else 'bore1-m8.sfc')
    path.write_bytes(rom)
    print(f'{path.name}  {len(rom)} bytes  SHA-256 {hashlib.sha256(rom).hexdigest()}')
