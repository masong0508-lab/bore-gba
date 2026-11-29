#!/usr/bin/env python3
"""Execute the M39 search and text regressions on both cartridges (--red uses M38)."""
import hashlib
import importlib
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "milestone38"))
RED = "--red" in sys.argv
if RED:
    sys.argv.remove("--red")
import test_milestone38 as prior
import build_milestone38 as m38
from build_prototype import tile
from test_m26_runtime import call
from test_m33 import BRUSH, COUNT, CX, CY, L, LAND, R, RIGHT
from test_m35_pan import SELECT
from verify_m28 import A, B, DOWN, FastSA1, Machine

target = importlib.import_module("build_milestone38" if RED else "build_milestone39")
TARGETS = (("stock", Machine, target.Stock), ("sa1", FastSA1, target.Enhanced))
FIND = SELECT | A
NO_SPACE = 8
HELP = "      SELECT D-PAD SIZE / A FIND"
STATUSES = (*m38.STATUS_ROWS, "NO SPACE FOR THIS PLOT / X VISIT")


def site(memory, openings=(), count=1):
    memory[LAND:LAND + 576] = bytes([5]) * 576
    for x, y, width, depth in openings:
        for row in range(y, y + depth):
            offset = LAND + 24 * row + x
            memory[offset:offset + width] = bytes([8]) * width  # Decorated grass.
    memory[COUNT] = count


def cursor(machine):
    return tuple(machine.mem[CX:CY + 1])


def row_words(text):
    return [tile(char) for char in text.ljust(32)]


class NearestSpace(unittest.TestCase):
    assert_map = prior.Construction.assert_map
    ground_map = prior.Construction.ground_map
    assert_build = prior.Construction.assert_build
    assert_status = prior.Construction.assert_status
    assert_preview_writes = prior.Construction.assert_preview_writes

    def test_blocked_plot_finds_then_builds_on_separate_a(self):
        for name, machine_type, builder in TARGETS:
            for town, width, depth, destination, kind in (
                (4, 4, 3, (12, 13), 0), (3, 3, 4, (21, 20), 1),
                (3, 10, 10, (14, 14), 0),
            ):
                with self.subTest(cartridge=name, town=town, shape=(width, depth)):
                    # The origin fails only at its last cell.
                    def setup(memory):
                        site(memory, [(0, 0, width, depth), (*destination, width, depth)])
                        memory[LAND + (depth - 1) * 24 + width - 1] = 13
                    machine = prior.editor(machine_type, builder, town, setup)
                    ground = self.ground_map(machine)
                    machine.taps(L, 2 - kind)
                    machine.taps(SELECT | RIGHT, width - 3)
                    machine.taps(SELECT | DOWN, depth - 3)
                    before = bytes(machine.mem[LAND:COUNT + 1])
                    saved = bytes(machine.sram)
                    machine.taps(A)
                    self.assert_status(machine, m38.ROAD, "ROAD IN FOOTPRINT")
                    self.assertEqual(bytes(machine.mem[LAND:COUNT + 1]), before)
                    trace = prior.WriteTrace(machine, FIND)
                    self.assertEqual(cursor(machine), destination)
                    self.assertEqual(tuple(machine.mem[m38.PLOT_WIDTH:m38.PLOT_DEPTH+1]), (width, depth))
                    self.assertEqual(bytes(machine.mem[LAND:COUNT + 1]), before)
                    self.assertEqual(bytes(machine.sram), saved)
                    old = prior.cells(0, 0, width, depth)
                    new = prior.cells(*destination, width, depth)
                    self.assert_preview_writes(trace, old, new, old | new)
                    self.assert_map(machine, ground, new, 5)
                    self.assert_status(machine, m38.CLEAR, "CLEAR PLOT")
                    self.assert_build(machine, *destination, width, depth, kind, 81 + 16 * kind)

    def test_ties_and_find_after_construction_clear_all_gold_tiles(self):
        for name, machine_type, builder in TARGETS:
            with self.subTest(cartridge=name):
                # From (9,9), the first legal origin (0,0) is farther.
                # (9,3) wins on Manhattan distance, but three sites are
                # Chebyshev distance five. Row, then column, chooses (4,4).
                sites = [(9, 9, 3, 3), (0, 0, 3, 3), (9, 3, 3, 3),
                         (4, 4, 3, 3), (14, 4, 3, 3), (4, 14, 3, 3)]
                machine = prior.editor(machine_type, builder, 3, lambda mem: site(mem, sites))
                machine.taps(RIGHT, 9)
                machine.taps(DOWN, 9)
                machine.taps(L, 2)
                self.assert_build(machine, 9, 9, 3, 3, 0, 81)
                ground = self.ground_map(machine)
                before = bytes(machine.mem[LAND:COUNT + 1])
                trace = prior.WriteTrace(machine, FIND)
                self.assertEqual(cursor(machine), (4, 4))
                self.assertEqual(bytes(machine.mem[LAND:COUNT + 1]), before)
                old, new = prior.cells(9, 9, 3, 3), prior.cells(4, 4, 3, 3)
                self.assert_preview_writes(trace, old, new, old | new)
                self.assert_map(machine, ground, new, 5)

    def test_clear_origin_and_held_a_never_construct(self):
        for name, machine_type, builder in TARGETS:
            with self.subTest(cartridge=name):
                machine = prior.editor(machine_type, builder, setup=lambda mem: site(mem, [(1, 0, 3, 3)]))
                machine.taps(L)
                before = bytes(machine.mem[LAND:COUNT + 1])
                for pad in (SELECT, FIND, FIND, A, A, 0, FIND, 0):
                    machine.frame(pad)
                self.assertEqual(cursor(machine), (1, 0))
                self.assertEqual(bytes(machine.mem[LAND:COUNT + 1]), before)
                self.assert_status(machine, m38.CLEAR, "CLEAR PLOT")
                machine.taps(R)
                self.assertEqual(machine.mem[BRUSH], 0)
                machine.taps(FIND)
                self.assertEqual(machine.mem[LAND + 1], 0, "SELECT+A on grass must paint")
                self.assertEqual(cursor(machine), (1, 0))

    def test_full_and_no_space_keep_original_clipped_rectangle(self):
        for name, machine_type, builder in TARGETS:
            for count, status in ((1, NO_SPACE), (16, m38.FULL)):
                with self.subTest(cartridge=name, count=count):
                    machine = prior.editor(machine_type, builder, 3, lambda mem: site(mem, count=count))
                    machine.taps(RIGHT, 23)
                    machine.taps(DOWN, 23)
                    machine.taps(L)
                    ground = self.ground_map(machine)
                    before = bytes(machine.mem[LAND:COUNT + 1])
                    start = machine.instructions
                    trace = prior.WriteTrace(machine, FIND)
                    self.assert_status(machine, status, STATUSES[status])
                    self.assertEqual(cursor(machine), (23, 23))
                    self.assertEqual(bytes(machine.mem[LAND:COUNT + 1]), before)
                    self.assertEqual(trace.land, [])
                    self.assert_preview_writes(trace, {(23, 23)}, {(23, 23)})
                    self.assert_map(machine, ground, {(23, 23)}, 6)
                    if count == 16:
                        self.assertLess(machine.instructions - start, 2000, "full table should skip search")
                    machine.taps(SELECT | RIGHT)
                    self.assertEqual(machine.mem[m38.BUILD_STATUS], m38.FULL if count == 16 else m38.EDGE)

    def test_candidate_scan_checks_each_legal_alternate_once_and_stops_on_first_blocker(self):
        for name, machine_type, builder in TARGETS:
            with self.subTest(cartridge=name):
                machine = prior.editor(machine_type, builder, 3, site)
                machine.taps(L)
                machine.taps(SELECT | RIGHT, 7)
                machine.taps(SELECT | DOWN, 7)
                visited, probes = [], []
                # Observe the emitted checker and shared classifier, including
                # the separate priority validation of the selected 10x10 plot.
                checker = machine.labels.get("land_candidate")
                classifier = machine.labels["land_cell_reason"]
                step = machine.step
                def observe():
                    if machine.pc == checker:
                        visited.append(cursor(machine))
                    if machine.pc == classifier:
                        probes.append(machine.x)
                    step()
                machine.step = observe
                try:
                    machine.taps(FIND)
                finally:
                    machine.step = step
                self.assert_status(machine, NO_SPACE, STATUSES[NO_SPACE])
                legal = prior.cells(0, 0, 15, 15) - {(0, 0)}
                self.assertCountEqual(visited, legal)
                # M38 priority validation may inspect the origin; each other
                # all-road candidate is rejected on its very first cell.
                self.assertLessEqual(len(probes), len(legal) + 100)
                self.assertGreaterEqual(len(probes), len(legal))

    def test_all_status_footer_words_and_dma_bank_after_text_draw(self):
        for name, machine_type, builder in TARGETS:
            with self.subTest(cartridge=name):
                machine = prior.m37.start_town(machine_type, builder)
                original_atlas = machine.vram[:896]
                machine.taps(prior.Y)
                write = machine.wa
                def require_blank(address, value):
                    if address in (0x2118, 0x2119):
                        self.assertTrue(machine.io[0x2100] & 128)
                    write(address, value)
                machine.wa = require_blank
                status_start = 26 * 32
                footer_start = 27 * 32
                for index, text in enumerate(STATUSES):
                    with self.subTest(status=text):
                        machine.vram[status_start:footer_start] = [0xFFFF] * 32
                        machine.io[0x4304] = 63
                        machine.mem[m38.BUILD_STATUS] = 0xFF
                        machine.a = index
                        # Runtime entry which forces blank before setting a status.
                        call(machine, "land_blank_with_status")
                        self.assertTrue(machine.io[0x2100] & 128)
                        self.assertEqual(machine.io[0x4304], 0)
                        self.assertEqual(machine.vram[status_start:footer_start], row_words(text))
                for label, text in (("land_paint_footer", "L/R BRUSH   B BACK"),
                                    ("land_build_footer", "3X3" + HELP[3:])):
                    machine.vram[footer_start:footer_start+32] = [0xFFFF] * 32
                    machine.io[0x4304] = 63
                    call(machine, label)
                    self.assertEqual(machine.io[0x4304], 0)
                    self.assertEqual(machine.vram[footer_start:footer_start+32], row_words(text))
                machine.wa = write
                machine.taps(B)
                self.assertEqual(machine.vram[:896], original_atlas)
                self.assertEqual(machine.mem[prior.FLOW], 14)
                self.assertEqual(machine.io[0x2100], 15)

    def test_cartridge_banks_headers_and_code_budget(self):
        hashes = ("bed3dcc731682b04f9b96ab43237d0927548b7616dc0f69c7a75db7ee95c3347",
                  "01500b0be5df3948abc324cfac099bdf92e61d74b2760680d7a0b927631afa84")
        for (_, _, builder), previous, digest in zip(TARGETS, (m38.Stock, m38.Enhanced), hashes):
            oldrom, _ = previous.build()
            rom, labels = builder.build()
            self.assertEqual(hashlib.sha256(oldrom).hexdigest(), digest)
            self.assertEqual(len(rom), len(oldrom))
            self.assertEqual(rom[0x8000:], oldrom[0x8000:])
            self.assertEqual(rom[0x7fd5:0x7fdc], oldrom[0x7fd5:0x7fdc])
            self.assertLess(labels["chapter_limits"] + 8, 0xffc0)


if __name__ == "__main__":
    unittest.main()
