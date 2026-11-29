#!/usr/bin/env python3
"""Exercise construction and menu graphics in both emitted SNES cartridges."""
import importlib
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "milestone35" / "source" / "snes"))
sys.path.insert(0, str(HERE.parent / "milestone36"))

RED = "--red" in sys.argv
if RED:
    sys.argv.remove("--red")
TARGET = importlib.import_module("build_milestone36" if RED else "build_milestone37")

import test_milestone36 as prior_tests
from test_m33 import BRUSH, COUNT, LAND, LOTS, L, R, RIGHT, LEFT, Y
from test_m35_pan import SELECT
from test_m35_zoom import ZOOM, ZX, ZY, zoom_check
from verify_m28 import A, B, DOWN, FLOW, SEL, START, FastSA1, Machine

BUILD_STATUS = 0x169
TERRAIN_MAP = 65
GROUND_PALETTE = 4
CLEAR_PALETTE = 5
BLOCKED_PALETTE = 6
STATUS_ROW = 26
STATUS_WORDS = range(STATUS_ROW * 32, (STATUS_ROW + 1) * 32)
TARGETS = (("stock", Machine, TARGET.Stock), ("sa1", FastSA1, TARGET.Enhanced))


def start_town(machine_type, builder, town=4):
    rom, labels = builder.build()
    machine = machine_type(rom, labels, apu=False)
    machine.run_to_frame()
    for button in (START, A, DOWN, A, DOWN, A):
        machine.taps(button)
    machine.taps(DOWN, town)
    machine.taps(A)
    return machine


def tile_word(machine, x, y):
    return machine.vram[TERRAIN_MAP + y * 32 + x]


def tile_palette(machine, x, y):
    return (tile_word(machine, x, y) >> 10) & 7


def footprint_words(x, y, width, height):
    return [
        TERRAIN_MAP + row * 32 + column
        for row in range(y, y + height)
        for column in range(x, x + width)
    ]


def editor_writes(machine, button):
    """Record every VRAM word written by the actual PPU data port."""
    writes = []
    original = machine.wa

    def record(address, value):
        if address == 0x2119:
            writes.append(machine.va)
        original(address, value)

    machine.wa = record
    try:
        machine.taps(button)
    finally:
        machine.wa = original
    return writes


class Construction(unittest.TestCase):
    def assert_footprint(self, machine, x, y, width, height, palette):
        for row in range(y, y + height):
            for column in range(x, x + width):
                self.assertEqual(tile_palette(machine, column, row), palette, (column, row))

    def assert_status(self, machine, status, words):
        self.assertEqual(machine.mem[BUILD_STATUS], status)
        self.assertIn(words, machine.text(0, STATUS_ROW, 32))
        self.assertEqual(machine.io[0x2100], 15)

    def test_preview_spans_nine_cells_and_clears_when_moving_or_switching_brush(self):
        for name, machine_type, builder in TARGETS:
            with self.subTest(cartridge=name):
                machine = start_town(machine_type, builder)
                machine.taps(Y)
                self.assertEqual(machine.mem[FLOW], 17)
                machine.taps(L, 2)
                self.assertEqual(machine.mem[BRUSH], 16)
                self.assert_footprint(machine, 0, 0, 3, 3, CLEAR_PALETTE)
                self.assert_status(machine, 1, "CLEAR")
                self.assertEqual(tile_palette(machine, 3, 0), GROUND_PALETTE)
                self.assertCountEqual(editor_writes(machine, RIGHT),
                                      footprint_words(0, 0, 3, 3) + footprint_words(1, 0, 3, 3))
                self.assert_footprint(machine, 0, 0, 1, 3, GROUND_PALETTE)
                self.assert_footprint(machine, 1, 0, 3, 3, CLEAR_PALETTE)
                machine.taps(R, 2)
                self.assertEqual(machine.mem[BRUSH], 0)
                self.assert_status(machine, 0, "A PAINT  X ENTER LOT")
                self.assertEqual(tile_palette(machine, 1, 0), CLEAR_PALETTE)
                self.assert_footprint(machine, 2, 0, 2, 3, GROUND_PALETTE)
                self.assert_footprint(machine, 1, 1, 1, 2, GROUND_PALETTE)

    def test_invalid_placements_explain_their_reason_and_leave_land_intact(self):
        for name, machine_type, builder in TARGETS:
            machine = start_town(machine_type, builder)
            machine.taps(Y)
            # Seed different blockers in order so priority cannot depend on scan
            # order. The third cell represents the same occupied code as lot 0.
            for codes, count, status, words in (
                ((5, 3, 80), 1, 4, "LOT"),
                ((5, 3, 0), 1, 5, "WATER"),
                ((5, 0, 0), 1, 6, "ROAD"),
                ((5, 3, 80), 16, 2, "LOT LIMIT"),
            ):
                with self.subTest(cartridge=name, reason=words):
                    machine.mem[LAND:LAND + 3] = bytes(codes)
                    machine.mem[COUNT] = count
                    machine.taps(L)
                    self.assertEqual(machine.mem[BRUSH], 17)
                    before = bytes(machine.mem[LAND:COUNT + 1])
                    machine.taps(A)
                    self.assert_status(machine, status, words)
                    self.assert_footprint(machine, 0, 0, 3, 3, BLOCKED_PALETTE)
                    self.assertEqual(bytes(machine.mem[LAND:COUNT + 1]), before)
                machine.taps(R)

    def test_edge_preview_clips_in_blank_and_full_size_towns(self):
        for name, machine_type, builder in TARGETS:
            for town, edge in ((4, 15), (3, 23)):
                with self.subTest(cartridge=name, town=town):
                    machine = start_town(machine_type, builder, town)
                    machine.taps(Y)
                    machine.taps(L)
                    machine.taps(RIGHT, edge - 1)
                    machine.taps(DOWN, edge - 1)
                    self.assert_status(machine, 3, "EDGE")
                    writes = editor_writes(machine, RIGHT)
                    self.assert_status(machine, 3, "EDGE")
                    self.assert_footprint(machine, edge, edge - 1, 1, 2, BLOCKED_PALETTE)
                    # Both positions have EDGE status. Only the old 2×2 and
                    # new 1×2 footprints need writes, including their overlap.
                    self.assertCountEqual(writes, footprint_words(edge - 1, edge - 1, 2, 2) +
                                          footprint_words(edge, edge - 1, 1, 2))
                    before = bytes(machine.mem[LAND:COUNT + 1])
                    machine.taps(A)
                    self.assertEqual(bytes(machine.mem[LAND:COUNT + 1]), before)
                    self.assert_status(machine, 3, "EDGE")

    def test_home_and_park_redraw_only_the_nine_constructed_cells(self):
        for name, machine_type, builder in TARGETS:
            with self.subTest(cartridge=name):
                machine = start_town(machine_type, builder)
                machine.taps(Y)
                machine.taps(L, 2)
                for x, kind, code in ((0, 0, 81), (3, 1, 98)):
                    with self.subTest(kind=kind):
                        if x:
                            machine.taps(RIGHT, 3)
                            machine.taps(R)
                        writes = editor_writes(machine, A)
                        self.assertEqual(machine.mem[COUNT], 2 + kind)
                        self.assertEqual(
                            machine.mem[LOTS + 8 * (kind + 1):LOTS + 8 * (kind + 1) + 5],
                            bytes((x, 0, 3, 3, kind)),
                        )
                        terrain_writes = [word for word in writes if word not in STATUS_WORDS]
                        status_writes = [word for word in writes if word in STATUS_WORDS]
                        self.assertEqual(len(terrain_writes), 9, "Only the nine changed cells need writes")
                        self.assertCountEqual(terrain_writes, footprint_words(x, 0, 3, 3))
                        self.assertCountEqual(status_writes, STATUS_WORDS)
                        for row in range(3):
                            self.assertEqual(machine.mem[LAND + row * 24 + x:LAND + row * 24 + x + 3],
                                             bytes((code,)) * 3)
                            for column in range(x, x + 3):
                                self.assertEqual(tile_word(machine, column, row) & 0x3FF, 128 + code)
                        self.assert_status(machine, 7, "LOT BUILT")
                        before = bytes(machine.mem[LAND:COUNT + 1])
                        machine.taps(A)
                        self.assert_status(machine, 4, "LOT")
                        self.assertEqual(bytes(machine.mem[LAND:COUNT + 1]), before)

    def test_b_y_and_start_restore_atlas_selection_zoom_and_free_pan(self):
        for name, machine_type, builder in TARGETS:
            for button in (B, Y, START):
                with self.subTest(cartridge=name, button=button):
                    machine = start_town(machine_type, builder, 0)
                    machine.taps(DOWN)
                    self.assertEqual(machine.mem[SEL], 1)
                    machine.taps(R)
                    focus_x = machine.mem[ZX]
                    machine.taps(SELECT | (LEFT if focus_x == 12 else RIGHT))
                    self.assertNotEqual(machine.mem[ZX], focus_x)
                    earlier = (machine.mem[SEL], machine.mem[ZOOM], machine.mem[ZX], machine.mem[ZY])
                    machine.taps(Y)
                    self.assertEqual(machine.mem[FLOW], 17)
                    machine.taps(button)
                    self.assertEqual(machine.mem[FLOW], 14)
                    self.assertEqual(
                        (machine.mem[SEL], machine.mem[ZOOM], machine.mem[ZX], machine.mem[ZY]), earlier,
                    )
                    zoom_check(machine, visible=False)


class VisibleMenus(prior_tests.VisibleMenus):
    def test_stock_menu_pages_are_visible(self):
        self.exercise(Machine, TARGET.Stock)

    def test_sa1_menu_pages_are_visible(self):
        self.exercise(FastSA1, TARGET.Enhanced)


if __name__ == "__main__":
    unittest.main()
