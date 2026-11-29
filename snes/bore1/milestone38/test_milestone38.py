#!/usr/bin/env python3
"""Exercise rectangular construction and all tilemap writes in both SNES ROMs."""
import importlib
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "milestone37"))
sys.path.insert(0, str(HERE.parent / "milestone35" / "source" / "snes"))

RED = "--red" in sys.argv
if RED:
    sys.argv.remove("--red")

import test_milestone37 as m37
from test_m32 import HOME, LOT
from test_m33 import BRUSH, COUNT, CX, CY, L, LAND, LEFT, LOTS, R, RIGHT, X, Y
from test_m35_pan import SELECT
from test_m35_zoom import ZOOM, ZX, ZY, zoom_check
from verify_m28 import A, B, DOWN, FLOW, SEL, START, UP, FastSA1, Machine
from verify_m35_saves import boot, cont, save

TARGET = importlib.import_module("build_milestone37" if RED else "build_milestone38")

PLOT_WIDTH, PLOT_DEPTH = 0x173, 0x174
STATUS_ROW, DIMENSION_ROW = 26, 27
STATUS_WORDS = set(range(STATUS_ROW * 32, DIMENSION_ROW * 32))
DIMENSION_WORDS = set(range(DIMENSION_ROW * 32, (DIMENSION_ROW + 1) * 32))
MAP_WORDS = range(64, STATUS_ROW * 32)
TARGETS = (("stock", Machine, TARGET.Stock), ("sa1", FastSA1, TARGET.Enhanced))


def editor(machine_type, builder, town=4, setup=None):
    machine = m37.start_town(machine_type, builder, town)
    if setup is not None:
        setup(machine.mem)
    machine.taps(Y)
    assert machine.mem[FLOW] == 17
    return machine


def cells(x, y, width, depth):
    return {(column, row) for row in range(y, y + depth)
            for column in range(x, x + width)}


def terrain_word(position):
    x, y = position
    return 65 + y * 32 + x


class WriteTrace:
    """Observe both VRAM data ports, plus individual writes to the land record."""

    def __init__(self, machine, pad):
        self.vram = []
        self.land = []
        original = machine.wa

        def capture(address, value):
            if address in (0x2118, 0x2119):
                self.vram.append((address, machine.va, machine.io[0x2100] & 128))
            elif LAND <= address <= COUNT:
                self.land.append((address, value & 255))
            original(address, value)

        machine.wa = capture
        try:
            machine.taps(pad)
        finally:
            machine.wa = original

    def words(self):
        assert len(self.vram) % 2 == 0, self.vram
        words = []
        for low, high in zip(self.vram[::2], self.vram[1::2]):
            assert (low[0], high[0], low[1]) == (0x2118, 0x2119, high[1]), (low, high)
            words.append(high[1])
        return words


class Construction(unittest.TestCase):
    def assert_status(self, machine, value, text):
        self.assertEqual(machine.mem[m37.BUILD_STATUS], value)
        self.assertIn(text, machine.text(0, STATUS_ROW, 32))
        self.assertEqual(machine.io[0x2100], 15)

    def assert_dimensions(self, machine, width, depth):
        self.assertEqual(tuple(machine.mem[PLOT_WIDTH:PLOT_DEPTH + 1]), (width, depth))
        footer = machine.text(0, DIMENSION_ROW, 32)
        self.assertTrue(footer.startswith(f"{width}X{depth} "), footer)
        self.assertIn("HOLD SELECT", footer)
        self.assertIn("D-PAD", footer)
        self.assertNotIn("3X3", machine.text(26, 24, 6))

    def assert_map(self, machine, ground, footprint, palette):
        expected = dict(ground)
        for position in footprint:
            word = terrain_word(position)
            expected[word] = (expected[word] & 0x3FF) | (palette << 10)
        self.assertEqual(dict(zip(MAP_WORDS, machine.vram[MAP_WORDS.start:MAP_WORDS.stop])), expected)

    def ground_map(self, machine):
        ground = dict(zip(MAP_WORDS, machine.vram[MAP_WORDS.start:MAP_WORDS.stop]))
        # Derive every terrain word from the input record, including the padded
        # cells outside the 16-cell town. Keep nonterrain words for comparison.
        for x, y in cells(0, 0, 24, 24):
            ground[terrain_word((x, y))] = (4 << 10) | (128 + machine.mem[LAND + y * 24 + x])
        return ground

    def assert_preview_writes(self, trace, old, new, exact=None):
        permitted = {terrain_word(position) for position in old | new}
        writes = trace.words()
        self.assertTrue(set(writes) <= permitted | STATUS_WORDS | DIMENSION_WORDS, writes)
        self.assertFalse(trace.land)
        self.assertTrue(all(blanked for _, _, blanked in trace.vram))
        if exact is not None:
            self.assertCountEqual([word for word in writes if word in permitted],
                                  [terrain_word(position) for position in exact])

    def assert_build(self, machine, x, y, width, depth, kind, code):
        footprint = cells(x, y, width, depth)
        count = machine.mem[COUNT]
        ground = dict(zip(MAP_WORDS, machine.vram[MAP_WORDS.start:MAP_WORDS.stop]))
        expected = bytearray(machine.mem[LAND:COUNT + 1])
        for column, row in footprint:
            expected[row * 24 + column] = code
            ground[terrain_word((column, row))] = (5 << 10) | (128 + code)
        index = LOTS - LAND + 8 * count
        entry = bytes((x, y, width, depth, kind, 0, 0, 0))
        expected[index:index + 8] = entry
        expected[-1] += 1

        trace = WriteTrace(machine, A)
        self.assertEqual(bytes(machine.mem[LAND:COUNT + 1]), bytes(expected))
        self.assertCountEqual(trace.land,
                              [(LAND + row * 24 + column, code) for column, row in footprint]
                              + list(enumerate(entry, LOTS + 8 * count)) + [(COUNT, count + 1)])
        self.assertCountEqual(trace.words(),
                              [terrain_word(position) for position in footprint] + list(STATUS_WORDS))
        self.assertTrue(all(blanked for _, _, blanked in trace.vram))
        self.assert_map(machine, ground, set(), 5)
        self.assert_status(machine, 7, "LOT BUILT")

    def test_select_resizes_one_dimension_on_dpad_edges_and_clamps(self):
        for name, machine_type, builder in TARGETS:
            with self.subTest(cartridge=name):
                machine = editor(machine_type, builder)
                original = bytes(machine.mem[LAND:COUNT + 1])
                # SELECT does not change the ordinary paint brushes' movement.
                machine.taps(SELECT | RIGHT)
                self.assertEqual(tuple(machine.mem[CX:CY + 1]), (1, 0))
                machine.taps(L, 2)
                self.assertEqual(machine.mem[BRUSH], 16)
                machine.taps(SELECT | LEFT)
                machine.taps(SELECT | UP)
                machine.frame(SELECT)
                machine.frame(SELECT | RIGHT)
                machine.frame(SELECT | RIGHT)
                machine.frame(SELECT | RIGHT)
                machine.frame(SELECT)
                self.assertEqual(tuple(machine.mem[CX:CY + 1]), (1, 0),
                                 "SELECT+D-pad should resize without moving the cursor")
                self.assert_dimensions(machine, 4, 3)
                machine.frame(SELECT | DOWN)
                machine.frame(0)
                self.assert_dimensions(machine, 4, 4)
                machine.taps(SELECT | RIGHT, 10)
                self.assert_dimensions(machine, 10, 4)
                machine.taps(SELECT | DOWN, 10)
                self.assert_dimensions(machine, 10, 10)
                machine.taps(SELECT | LEFT, 10)
                self.assert_dimensions(machine, 3, 10)
                machine.taps(SELECT | UP, 10)
                self.assert_dimensions(machine, 3, 3)
                self.assertEqual(tuple(machine.mem[CX:CY + 1]), (1, 0))
                self.assertEqual(bytes(machine.mem[LAND:COUNT + 1]), original)

    def test_home_4x3_and_park_3x4_in_both_town_sizes(self):
        for name, machine_type, builder in TARGETS:
            for town in (4, 3):
                with self.subTest(cartridge=name, town=town):
                    machine = editor(machine_type, builder, town)
                    machine.taps(L, 2)
                    machine.taps(SELECT | RIGHT)
                    self.assert_build(machine, 0, 0, 4, 3, 0, 81)
                    machine.taps(RIGHT, 9)
                    machine.taps(R)
                    self.assertEqual(machine.mem[BRUSH], 17)
                    machine.taps(SELECT | LEFT)
                    machine.taps(SELECT | DOWN)
                    self.assert_build(machine, 9, 0, 3, 4, 1, 98)

    def test_full_10x10_constructs_and_persists_through_cold_continue(self):
        for name, machine_type, builder in TARGETS:
            with self.subTest(cartridge=name):
                machine = editor(machine_type, builder, 3)
                machine.taps(RIGHT, 10)
                machine.taps(DOWN, 13)
                machine.taps(L, 2)
                machine.taps(SELECT | RIGHT, 7)
                machine.taps(SELECT | DOWN, 7)
                self.assert_build(machine, 10, 13, 10, 10, 0, 81)
                machine.taps(X)
                self.assertEqual((machine.mem[FLOW], machine.mem[HOME], machine.mem[LOT]),
                                 (0, 1, 1))
                save(machine)
                resumed = boot(machine_type, *builder.build(), bytes(machine.sram))
                cont(resumed)
                self.assertEqual((resumed.mem[HOME], resumed.mem[LOT]), (1, 1))
                self.assertEqual(bytes(resumed.mem[LAND:COUNT + 1]),
                                 bytes(machine.mem[LAND:COUNT + 1]))
                self.assertEqual(bytes(resumed.mem[LOTS + 8:LOTS + 13]), bytes((10, 13, 10, 10, 0)))
                resumed.use_at(15, 19)
                resumed.taps(Y)
                resumed.taps(L, 2)
                self.assert_dimensions(resumed, 3, 3)

    def test_10x10_rejects_a_single_blocker_at_the_far_corner(self):
        for name, machine_type, builder in TARGETS:
            for code, status, label in ((81, 4, "LOT IN FOOTPRINT"),
                                        (11, 5, "WATER"), (13, 6, "ROAD")):
                with self.subTest(cartridge=name, reason=label):
                    def setup(memory):
                        for row in range(13, 23):
                            start = LAND + row * 24 + 10
                            memory[start:start + 10] = bytes(10)
                        memory[LAND + 22 * 24 + 19] = code

                    machine = editor(machine_type, builder, 3, setup)
                    ground = self.ground_map(machine)
                    machine.taps(RIGHT, 10)
                    machine.taps(DOWN, 13)
                    machine.taps(L, 2)
                    machine.taps(SELECT | RIGHT, 7)
                    machine.taps(SELECT | DOWN, 6)
                    self.assert_status(machine, 1, "CLEAR")
                    machine.taps(SELECT | DOWN)
                    self.assert_status(machine, status, label)
                    footprint = cells(10, 13, 10, 10)
                    self.assert_map(machine, ground, footprint, 6)

                    snapshot = bytes(machine.mem[LAND:COUNT + 1])
                    trace = WriteTrace(machine, A)
                    self.assert_status(machine, status, label)
                    self.assertEqual(trace.land, [])
                    self.assertEqual(trace.words(), [])
                    self.assertEqual(bytes(machine.mem[LAND:COUNT + 1]), snapshot)
                    self.assert_map(machine, ground, footprint, 6)

    def test_mixed_blockers_outside_default_footprint_keep_priority_and_data(self):
        for name, machine_type, builder in TARGETS:
            for road, water, occupied, count, status, label in (
                (13, 11, 81, 16, 2, "LOT LIMIT"),
                (13, 11, 81, 1, 4, "LOT IN FOOTPRINT"),
                (13, 11, 0, 1, 5, "WATER"),
                (13, 0, 0, 1, 6, "ROAD"),
            ):
                with self.subTest(cartridge=name, reason=label):
                    def setup(memory):
                        memory[LAND + 3] = road
                        memory[LAND + 2 * 24 + 3] = water
                        memory[LAND + 3 * 24] = occupied
                        memory[COUNT] = count

                    machine = editor(machine_type, builder, setup=setup)
                    ground = self.ground_map(machine)
                    machine.taps(L)
                    machine.taps(SELECT | RIGHT)
                    machine.taps(SELECT | DOWN)
                    snapshot = bytes(machine.mem[LAND:COUNT + 1])
                    trace = WriteTrace(machine, A)
                    self.assert_status(machine, status, label)
                    self.assertFalse(trace.land)
                    self.assertEqual(bytes(machine.mem[LAND:COUNT + 1]), snapshot)
                    self.assert_map(machine, ground, cells(0, 0, 4, 4), 6)

    def test_full_adjacent_moves_touch_six_or_twenty_terrain_words(self):
        for name, machine_type, builder in TARGETS:
            for side in (3, 10):
                with self.subTest(cartridge=name, side=side):
                    machine = editor(machine_type, builder, 3)
                    ground = self.ground_map(machine)
                    # Use the wide clearing south of the starter roads.
                    machine.taps(RIGHT, 10)
                    machine.taps(DOWN, 13)
                    machine.taps(L, 2)
                    machine.taps(SELECT | RIGHT, side - 3)
                    machine.taps(SELECT | DOWN, side - 3)
                    old = cells(10, 13, side, side)
                    for pad, x, y in ((RIGHT, 11, 13), (DOWN, 11, 14),
                                      (LEFT, 10, 14), (UP, 10, 13)):
                        new = cells(x, y, side, side)
                        trace = WriteTrace(machine, pad)
                        self.assert_preview_writes(trace, old, new, old ^ new)
                        self.assertEqual(len(old ^ new), 2 * side)
                        self.assertFalse(set(trace.words()) & (STATUS_WORDS | DIMENSION_WORDS))
                        self.assert_status(machine, 1, "CLEAR")
                        self.assert_map(machine, ground, new, 5)
                        old = new

    def test_color_transitions_and_dimension_changes_leave_no_stale_tiles(self):
        for name, machine_type, builder in TARGETS:
            with self.subTest(cartridge=name):
                def setup(memory):
                    memory[LAND + 3] = 5

                machine = editor(machine_type, builder, setup=setup)
                ground = self.ground_map(machine)
                machine.taps(L)
                old = cells(0, 0, 3, 3)
                self.assert_map(machine, ground, old, 5)
                for pad, new, status, label, palette in (
                    (RIGHT, cells(1, 0, 3, 3), 6, "ROAD", 6),
                    (LEFT, cells(0, 0, 3, 3), 1, "CLEAR", 5),
                    (SELECT | RIGHT, cells(0, 0, 4, 3), 6, "ROAD", 6),
                    (SELECT | DOWN, cells(0, 0, 4, 4), 6, "ROAD", 6),
                    (SELECT | LEFT, cells(0, 0, 3, 4), 1, "CLEAR", 5),
                    (SELECT | UP, cells(0, 0, 3, 3), 1, "CLEAR", 5),
                ):
                    trace = WriteTrace(machine, pad)
                    self.assert_preview_writes(trace, old, new)
                    self.assert_status(machine, status, label)
                    self.assert_map(machine, ground, new, palette)
                    old = new

    def test_clipping_updates_only_exposed_strips_and_edge_blocks_placement(self):
        for name, machine_type, builder in TARGETS:
            for town, edge in ((4, 15), (3, 23)):
                with self.subTest(cartridge=name, town=town):
                    machine = editor(machine_type, builder, town)
                    ground = self.ground_map(machine)
                    machine.taps(RIGHT, edge - 1)
                    machine.taps(DOWN, edge - 1)
                    machine.taps(L)
                    machine.taps(SELECT | RIGHT, 3)
                    machine.taps(SELECT | DOWN, 3)
                    self.assert_status(machine, 3, "TOWN EDGE")
                    self.assertNotIn("3X3", machine.text(0, STATUS_ROW, 32))
                    old = cells(edge - 1, edge - 1, 2, 2)
                    self.assert_map(machine, ground, old, 6)
                    for pad, new in (
                        (RIGHT, cells(edge, edge - 1, 1, 2)),
                        (DOWN, cells(edge, edge, 1, 1)),
                        (LEFT, cells(edge - 1, edge, 2, 1)),
                        (UP, cells(edge - 1, edge - 1, 2, 2)),
                    ):
                        trace = WriteTrace(machine, pad)
                        self.assert_preview_writes(trace, old, new, old ^ new)
                        self.assert_map(machine, ground, new, 6)
                        old = new
                    snapshot = bytes(machine.mem[LAND:COUNT + 1])
                    self.assertFalse(WriteTrace(machine, A).land)
                    self.assertEqual(bytes(machine.mem[LAND:COUNT + 1]), snapshot)
                    self.assert_status(machine, 3, "TOWN EDGE")

    def test_brush_switch_keeps_dimensions_and_fresh_entry_resets_with_atlas_context(self):
        for name, machine_type, builder in TARGETS:
            for back in (B, Y, START):
                with self.subTest(cartridge=name, back=back):
                    machine = m37.start_town(machine_type, builder, 0)
                    machine.taps(DOWN)
                    machine.taps(R)
                    focus_x = machine.mem[ZX]
                    machine.taps(SELECT | (LEFT if focus_x == 12 else RIGHT))
                    self.assertNotEqual(machine.mem[ZX], focus_x)
                    context = (machine.mem[SEL], machine.mem[ZOOM], machine.mem[ZX], machine.mem[ZY])
                    machine.taps(Y)
                    ground = self.ground_map(machine)
                    machine.taps(L)
                    machine.taps(SELECT | RIGHT, 2)
                    machine.taps(SELECT | DOWN)
                    self.assert_dimensions(machine, 5, 4)
                    machine.taps(R)
                    self.assertEqual(machine.mem[BRUSH], 0)
                    self.assert_status(machine, 0, "A PAINT")
                    self.assert_map(machine, ground, cells(0, 0, 1, 1), 5)
                    machine.taps(L)
                    self.assert_dimensions(machine, 5, 4)
                    machine.taps(back)
                    self.assertEqual(machine.mem[FLOW], 14)
                    self.assertEqual((machine.mem[SEL], machine.mem[ZOOM], machine.mem[ZX],
                                      machine.mem[ZY]), context)
                    zoom_check(machine, visible=False)
                    machine.taps(Y)
                    machine.taps(L)
                    self.assert_dimensions(machine, 3, 3)


if __name__ == "__main__":
    unittest.main()
