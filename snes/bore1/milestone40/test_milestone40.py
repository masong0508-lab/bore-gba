#!/usr/bin/env python3
"""Exercise Blank Town growth, rendering and cold save recovery on both cartridges."""
import struct
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "milestone39"))
import build_milestone39 as legacy
from test_milestone38 import WriteTrace, cells, editor, terrain_word
from test_milestone37 import start_town
from test_milestone4 import CASH
from test_m32 import HOME, LOT, TOWN, layout
from test_m33 import BRUSH, COUNT, CX, CY, L, LAND, LOTS, R, RIGHT, X, Y
from test_m34 import check as overview_check
from test_m35_pan import SELECT
from test_m35_zoom import ZOOM, ZX, ZY, zoom_check
from verify_m28 import A, B, DOWN, FLOW, SEL, START, FastSA1, Machine
from verify_m35_saves import boot, cont, save
from test_m26_runtime import call
from build_milestone2 import EH, EL, JH, TMP
from build_prototype import fonts, tile
from render_m14_preview import decode

import build_milestone40 as current
m38 = legacy.m38
SIZE = legacy.m33.SIZE
GROW = SELECT | X
TARGETS = (("stock", Machine, current.Stock, legacy.Stock),
           ("sa1", FastSA1, current.Enhanced, legacy.Enhanced))


def record(machine):
    return bytes(machine.mem[LAND:COUNT+1])


def preserved(machine):
    # Core life/position, progression, extended needs, live and cached
    # residence layouts, map/lot context, selected plot and finder storage.
    mem = machine.mem
    return tuple(bytes(mem[a:b]) for a, b in (
        (0, 12), (18, 19), (22, 24), (40, 72), (79, 116), (0x106, 0x107),
        (TOWN, TOWN+4), (LOT, LOT+4), (CX, BRUSH+1),
        (m38.PLOT_WIDTH, m38.PLOT_DEPTH+1), (0x183, 0x18c),
        (0x600, 0x680), (LOTS, COUNT+1))) + (bytes(machine.sram),)


def expected_growth(before):
    """Coordinate oracle independent of the ROM's traversal and scratch."""
    corner = before[15*24+15]
    ground = corner % 8 if corner < 80 and corner % 8 in (1, 2) else 0
    result = bytearray(before)
    for y in range(24):
        for x in range(24):
            if x < 16 and y < 16:
                continue
            source = before[min(y, 15)*24+min(x, 15)]
            road = (x < 16 or y < 16) and source < 80 and source % 8 in (5, 6)
            result[24*y+x] = source % 8 if road else ground
    return bytes(result)


def varied_terrain(memory, corner):
    # Retain distinctive values for every old row and lot byte. Both axes
    # contain roads/avenues, decorations, water, and lot codes aliasing roads.
    edges = (5, 6, 77, 78, 85, 102, 21, 22, 3, 4, 0, 1, 2, 7, 65)
    for y in range(16):
        for x in range(16):
            memory[LAND+24*y+x] = (y*11+x*3) % 112
    for i, edge in enumerate(edges):
        memory[LAND+24*i+15] = edge
        memory[LAND+24*15+i] = edges[14-i]
    memory[LAND+24*15+15] = corner
    memory[LOTS:COUNT] = bytes((i*17+3) & 255 for i in range(128))
    memory[COUNT] = 16
    memory[0x183:0x18c] = bytes(range(51, 60))


def assert_hint(test, machine, small):
    for row, label in ((17, "SEL&X" if small else "24X24"), (18, "GROW" if small else "MAX")):
        for column, char in enumerate(label.ljust(6), 26):
            word = machine.vram[32*row+column]
            test.assertEqual(word, tile(char), (row, column, char))
            if char != " ":
                test.assertNotEqual(word, 0)
                base = 0x2000 + 16*word
                pixels = decode(struct.pack("<16H", *machine.vram[base:base+16]))
                expected = {(x+1,y+1) for y,line in enumerate(fonts[char]) for x in range(5)
                            if line & (16 >> x)}
                test.assertEqual({(x,y) for y,line in enumerate(pixels) for x,v in enumerate(line)
                                  if v == 1}, expected)


def assert_editor_map(test, machine, terrain, footprint, palette=5):
    for y in range(24):
        for x in range(24):
            color = palette if (x, y) in footprint else 4
            test.assertEqual(machine.vram[terrain_word((x,y))],
                             color*1024+128+terrain[y*24+x], (x, y))


class BlankTown(unittest.TestCase):
    def test_growth_map_every_cell_lot_and_life(self):
        for name, model, builder, _ in TARGETS:
            for corner in (0, 65, 74, 81, 5, 78):
                with self.subTest(cartridge=name, corner=corner):
                    machine = editor(model, builder, setup=lambda mem: varied_terrain(mem, corner))
                    machine.taps(R, 2)
                    before = record(machine)
                    state = preserved(machine)
                    trace = WriteTrace(machine, GROW)
                    self.assertEqual(machine.mem[SIZE], 24)
                    expected = expected_growth(before)
                    self.assertEqual(record(machine), expected)
                    self.assertEqual(preserved(machine), state)
                    self.assertCountEqual(trace.land, [(LAND+24*y+x, expected[24*y+x])
                        for y in range(24) for x in range(24) if x >= 16 or y >= 16])
                    self.assertTrue(all(blank for _, _, blank in trace.vram))
                    assert_editor_map(self, machine, expected, {(0,0)})
                    assert_hint(self, machine, False)

    def test_growth_handler_writes_only_new_cells_and_renderer_scratch(self):
        for name, model, builder, _ in TARGETS:
            with self.subTest(cartridge=name):
                machine = editor(model, builder)
                machine.taps(L, 2)
                # Simulate the already-sampled edge at the land_tick entry;
                # isolating that handler lets us audit every WRAM/store address
                # independently of the always-running input/audio/RNG ticks.
                machine.mem[JH], machine.mem[EH], machine.mem[EL] = SELECT >> 8, 0, X
                addresses = []
                blank = []
                original = machine.wa
                def observe(address, value):
                    if address < 0x2000:
                        addresses.append(address)
                    if address == 0x2100:
                        blank.append(value & 255)
                    original(address, value)
                machine.wa = observe
                before = bytes(machine.sram)
                try:
                    call(machine, "land_tick")
                finally:
                    machine.wa = original
                self.assertEqual(machine.mem[SIZE], 24)
                self.assertEqual(blank, [128, 15])
                allowed = {TMP, 82, SIZE}   # unblank clears the inherited frame flag at 82
                allowed.update(range(0x144, 0x149))   # M33 offset, row, cursor palette
                allowed.update(range(0x169, 0x173))   # M37 validation and drawing
                allowed.update(range(0x175, 0x182))   # M38 cached rectangles and palette
                allowed.update(LAND+24*y+x for y in range(24) for x in range(24)
                               if x >= 16 or y >= 16)
                self.assertFalse(set(addresses)-allowed)
                self.assertEqual(bytes(machine.sram), before)

    def test_held_and_repeated_chord_on_lot_and_ordinary_visit(self):
        for name, model, builder, _ in TARGETS:
            for town in (4, 0):
                with self.subTest(cartridge=name, town=town):
                    machine = editor(model, builder, town)
                    x,y = machine.mem[LOTS:LOTS+2]
                    machine.taps(RIGHT, x)
                    machine.taps(DOWN, y)
                    assert_hint(self, machine, town == 4)
                    before, state = record(machine), preserved(machine)
                    for pad in (SELECT, GROW, GROW, X, X, 0):
                        machine.frame(pad)
                    self.assertEqual((machine.mem[FLOW],machine.mem[SIZE]), (17,24))
                    self.assertEqual(record(machine), expected_growth(before) if town == 4 else before)
                    self.assertEqual(preserved(machine), state)
                    trace = WriteTrace(machine, GROW)
                    self.assertFalse(trace.land)
                    self.assertEqual(preserved(machine), state)
                    self.assertEqual(machine.mem[FLOW], 17)
                    machine.taps(X)
                    self.assertEqual((machine.mem[FLOW],machine.mem[LOT]), (0,0))

    def test_paint_and_back_take_priority_over_growth(self):
        for name, model, builder, _ in TARGETS:
            with self.subTest(cartridge=name):
                machine = editor(model, builder)
                before = bytearray(record(machine))
                machine.taps(R, 2)
                machine.taps(A | GROW)
                before[0] = 2
                self.assertEqual(record(machine), bytes(before))
                self.assertEqual(machine.mem[SIZE], 16)
                machine.taps(B | A | GROW)
                self.assertEqual((machine.mem[FLOW], machine.mem[SIZE]), (14,16))
                self.assertEqual(record(machine), bytes(before))

    def test_boundary_growth_revalidates_full_rectangles_and_cleans_map(self):
        for name, model, builder, _ in TARGETS:
            for w,h in ((3,4),(10,10)):
                with self.subTest(cartridge=name, shape=(w,h)):
                    def clear_old(mem):
                        for row in range(16):
                            mem[LAND+24*row:LAND+24*row+16] = bytes(16)
                    machine = editor(model, builder, setup=clear_old)
                    machine.taps(RIGHT, 14)
                    machine.taps(DOWN, 14)
                    machine.taps(L, 2)
                    machine.taps(SELECT | RIGHT, w-3)
                    machine.taps(SELECT | DOWN, h-3)
                    before, state = record(machine), preserved(machine)
                    panel = machine.vram[:896]
                    expected = expected_growth(before)
                    assert_editor_map(self, machine, before, cells(14,14,2,2), 6)
                    trace = WriteTrace(machine, GROW)
                    self.assertEqual(preserved(machine), state)
                    self.assertEqual(record(machine), expected)
                    self.assertEqual(machine.mem[m38.BUILD_STATUS], m38.CLEAR)
                    self.assertIn(f"{w}X{h}", machine.text(0,27,32))
                    self.assertIn("A FIND", machine.text(0,27,32))
                    footprint = cells(14,14,w,h)
                    assert_editor_map(self, machine, expected, footprint)
                    # All 896 visible tilemap words: preserve title, brush,
                    # sidebar, dimension/search help and every other margin.
                    for y in range(24):
                        for x in range(24):
                            pal = 5 if (x, y) in footprint else 4
                            panel[terrain_word((x,y))] = pal*1024 + 128 + expected[24*y+x]
                    for row, col, text in ((17,26,"24X24 "), (18,26,"MAX   "),
                                           (26,0,legacy.STATUS_ROWS[m38.CLEAR].ljust(32))):
                        pos = row*32+col
                        panel[pos:pos+len(text)] = [tile(ch) for ch in text]
                    self.assertEqual(machine.vram[:896], panel)
                    # Exactly one complete background pass plus preview. The
                    # old map routine also highlights the cursor after its pass.
                    terrain_words = {terrain_word(pos) for pos in cells(0,0,24,24)}
                    writes = [word for word in trace.words() if word in terrain_words]
                    self.assertCountEqual(writes, list(terrain_words) + [terrain_word((14,14))] +
                                          [terrain_word(pos) for pos in footprint])
                    self.assertTrue(all(blank for _, _, blank in trace.vram))
                    machine.taps(RIGHT, 11)
                    machine.taps(DOWN, 11)
                    self.assertEqual(tuple(machine.mem[CX:CY+1]), (23,23))
                    assert_editor_map(self, machine, expected, {(23,23)}, 6)
                    machine.taps(R, 2)
                    assert_editor_map(self, machine, expected, {(23,23)})

    def test_find_priority_then_build_and_visit_outside_old_boundary(self):
        for name, model, builder, _ in TARGETS:
            with self.subTest(cartridge=name):
                machine = editor(model, builder)
                machine.taps(RIGHT, 15)
                machine.taps(DOWN, 15)
                machine.taps(L, 2)
                # A still dispatches SELECT+A search before a simultaneous X.
                before = record(machine)
                machine.taps(GROW | A)
                self.assertEqual(machine.mem[SIZE], 16)
                self.assertEqual(tuple(machine.mem[CX:CY+1]), (13,13))
                self.assertEqual(record(machine), before)
                machine.taps(GROW)
                machine.taps(RIGHT, 8)
                machine.taps(DOWN, 8)
                self.assertEqual(tuple(machine.mem[CX:CY+1]), (21,21))
                self.assertEqual(machine.mem[m38.BUILD_STATUS], m38.CLEAR)
                expected = bytearray(expected_growth(before))
                count = expected[-1]
                for x, y in cells(21,21,3,3):
                    expected[24*y+x] = 80+count
                entry = LOTS-LAND+8*count
                expected[entry:entry+8] = bytes((21,21,3,3,0,0,0,0))
                expected[-1] += 1
                machine.taps(A)
                self.assertEqual(record(machine), bytes(expected))
                machine.taps(X)
                self.assertEqual((machine.mem[FLOW],machine.mem[HOME],machine.mem[LOT]),
                                 (0,count,count))
                save(machine)
                restored = boot(model, *builder.build(), bytes(machine.sram))
                cont(restored)
                self.assertEqual((restored.mem[HOME],restored.mem[LOT],restored.mem[SIZE]),
                                 (count,count,24))
                self.assertEqual(record(restored), bytes(expected))

    def test_return_buttons_render_both_atlas_views_after_growth(self):
        for name, model, builder, _ in TARGETS:
            for zoom in (0,1):
                with self.subTest(cartridge=name, zoom=zoom):
                    machine = start_town(model, builder)
                    if zoom:
                        machine.taps(R)
                        machine.taps(SELECT | RIGHT)
                    context = tuple(machine.mem[i] for i in (SEL, ZOOM, ZX, ZY))
                    for back in (B, Y, START):
                        machine.taps(Y)
                        machine.taps(GROW)
                        machine.taps(back)
                        self.assertEqual((machine.mem[FLOW], machine.mem[SIZE]), (14,24))
                        self.assertEqual(tuple(machine.mem[i] for i in (SEL,ZOOM,ZX,ZY)), context)
                        if zoom:
                            zoom_check(machine, visible=False)
                        else:
                            overview_check(machine)

    def test_compact_m39_save_expanded_roundtrip_and_torn_snapshots(self):
        for name, model, builder, old in TARGETS:
            with self.subTest(cartridge=name):
                # Create a genuine edited compact snapshot using M39's ROM.
                first = editor(model, old)
                first.taps(R, 5)
                first.taps(A)
                first.taps(RIGHT, 4)
                first.taps(L, 7)
                first.taps(A)
                self.assertEqual(first.mem[COUNT], 2)
                first.taps(X)
                self.assertEqual((first.mem[FLOW], first.mem[HOME], first.mem[LOT]), (0,1,1))
                first.mem[CASH] = 39
                compact = record(first)
                self.assertEqual(compact[575], 112)
                save(first)
                s1 = bytes(first.sram)

                def resume(sram):
                    loaded = boot(model, *builder.build(), sram)
                    cont(loaded)
                    return loaded

                machine = resume(s1)
                self.assertEqual((machine.mem[SIZE], record(machine), machine.mem[CASH]), (16,compact,39))
                machine.use_at(15,19)
                machine.taps(Y)
                machine.taps(GROW)
                self.assertEqual(machine.mem[SIZE], 24)
                self.assertEqual(bytes(machine.sram), s1)
                discarded = resume(bytes(machine.sram))
                self.assertEqual((discarded.mem[SIZE],record(discarded)), (16,compact))
                machine.taps(RIGHT, 23)
                machine.taps(DOWN, 23)
                machine.taps(R, 5)
                machine.taps(A)
                expanded = record(machine)
                self.assertEqual(expanded[575], 5)
                machine.taps(B)
                machine.taps(B)
                machine.mem[CASH] = 63
                save(machine)
                s2 = bytes(machine.sram)
                slot = s2[0x100] & 1
                rec = 0x110 + 1536 + 1024*slot
                self.assertEqual(s2[rec:rec+706], bytes([0xda])+expanded)
                restored = resume(s2)
                self.assertEqual((restored.mem[SIZE], record(restored), restored.mem[CASH]), (24,expanded,63))
                self.assertEqual((restored.mem[HOME], restored.mem[LOT], layout(restored)),
                                 (machine.mem[HOME], machine.mem[LOT], layout(machine)))
                # All integrity gates use the selected snapshot. Bad count has
                # valid sum and xor so this also exercises the last gate.
                for offset in (0, 1, 706, 707, 705):
                    damaged = bytearray(s2)
                    if offset == 705:
                        count = damaged[rec+705]
                        damaged[rec+705] = 17
                        damaged[rec+706] = (damaged[rec+706] + 17 - count) & 255
                        damaged[rec+707] ^= count ^ 17
                    else:
                        damaged[rec+offset] ^= 1
                    fallback = resume(damaged)
                    self.assertEqual((fallback.mem[SIZE], record(fallback), fallback.mem[CASH]),
                                     (16, legacy.m33.a33.starter(4), 63), offset)
                # Probe the documented strict <112 test, retaining valid
                # checksums and all other bytes of the production snapshot.
                for last, size in ((111,24), (112,16), (113,16), (255,16)):
                    changed = bytearray(s2)
                    original = changed[rec+1+575]
                    changed[rec+1+575] = last
                    changed[rec+706] = (changed[rec+706] + last - original) & 255
                    changed[rec+707] ^= original ^ last
                    loaded = resume(changed)
                    self.assertEqual(loaded.mem[SIZE], size)
                    self.assertEqual(record(loaded), changed[rec+1:rec+706])
                torn = bytearray(s2)
                torn[0x110+slot*64] = 0
                fallback = resume(torn)
                self.assertEqual((fallback.mem[SIZE], record(fallback), fallback.mem[CASH],
                                  fallback.mem[HOME], fallback.mem[LOT]), (16,compact,39,1,1))


if __name__ == "__main__":
    unittest.main()
