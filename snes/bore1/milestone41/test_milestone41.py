#!/usr/bin/env python3
"""Controller-driven tests of M41's emitted 65816 relocation code."""
import hashlib
import sys
import unittest
from pathlib import Path

RED = '--red' in sys.argv
if RED:
    sys.argv.remove('--red')

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'milestone40'))
import build_milestone41 as current
import build_milestone40 as prior
from test_milestone40 import record
from test_milestone37 import start_town
from test_milestone4 import CASH, SCENE
from test_m32 import HOME, LOT, VEN, layout
from test_m33 import COUNT, LAND, LOTS, X, Y, L, R, RIGHT
from test_m35_pan import SELECT
from test_m35_zoom import ZOOM, zoom_check
from verify_m28 import A, B, DOWN, FLOW, SEL, FastSA1, Machine
from verify_m35_saves import boot, cont, save

TARGET = prior if RED else current
TARGETS = ((Machine, TARGET.Stock, prior.Stock), (FastSA1, TARGET.Enhanced, prior.Enhanced))
MOVE = SELECT | X


def enter_home(model, builder, town=0):
    c = start_town(model, builder, town)
    c.taps(A)
    assert c.mem[FLOW] == 0 and c.mem[HOME] == 0
    return c


def atlas(c, lot=1, zoom=False):
    c.use_at(15, 19)
    assert c.mem[FLOW] == 14
    while c.mem[SEL] != lot:
        c.taps(DOWN)
    if zoom:
        c.taps(R)
        zoom_check(c)


def state(c):
    return (c.mem[CASH], c.mem[HOME], c.mem[LOT], c.mem[SCENE], layout(c),
            bytes(c.mem[0x600:0x680]), record(c), bytes(c.sram))


class MoveHome(unittest.TestCase):
    def test_purchase_exact_fee_and_layouts_with_cold_continue(self):
        for model, builder, old in TARGETS:
            for zoom in (False, True):
                with self.subTest(model=model.__name__, zoom=zoom):
                    # Authentic M40 battery, with independent layout and cash.
                    legacy = enter_home(model, old)
                    legacy.mem[0x106] = 2
                    legacy.mem[112:116] = bytes((11, 12, 20, 17))
                    original_layout = layout(legacy)
                    legacy.mem[CASH] = current.FEE
                    save(legacy)
                    rom, labels = builder.build()
                    c = boot(model, rom, labels, bytes(legacy.sram))
                    cont(c)
                    self.assertEqual(layout(c), original_layout)
                    atlas(c, zoom=zoom)
                    self.assertIn('SEL&X MOVE 10J', c.text(0, 24, 32))
                    before = bytes(c.sram)
                    before_land = record(c)
                    other = bytes(c.mem[0x608:0x60d])
                    c.frame(MOVE)
                    c.frame(MOVE)
                    c.frame(0)
                    self.assertEqual((c.mem[FLOW], c.mem[HOME], c.mem[LOT], c.mem[CASH]), (0, 1, 1, 0))
                    self.assertEqual(layout(c), tuple(other))
                    self.assertEqual(bytes(c.sram), before)
                    self.assertEqual(record(c), before_land)
                    c.mem[0x106] = 3
                    c.mem[112:116] = bytes((13, 12, 18, 17))
                    new_layout = layout(c)
                    save(c)
                    d = boot(model, rom, labels, bytes(c.sram))
                    cont(d)
                    self.assertEqual((d.mem[HOME], d.mem[LOT], d.mem[CASH]), (1, 1, 0))
                    self.assertEqual(layout(d), new_layout)
                    atlas(d, 0)
                    d.taps(A)
                    self.assertEqual((d.mem[HOME], d.mem[LOT], d.mem[CASH]), (1, 0, 0))
                    self.assertEqual(layout(d), original_layout)
                    atlas(d, 1)
                    d.taps(MOVE)  # Already primary home: free even at zero cash.
                    self.assertEqual((d.mem[HOME], d.mem[LOT], d.mem[CASH]), (1, 1, 0))
                    self.assertEqual(layout(d), new_layout)

    def test_insufficient_cash_and_invalid_destination_do_not_mutate_state(self):
        for model, builder, _ in TARGETS:
            c = enter_home(model, builder)
            atlas(c)
            for cash in (0, current.FEE-1):
                c.mem[CASH] = cash
                before = state(c)
                c.taps(MOVE)
                self.assertEqual(state(c), before)
                self.assertEqual(c.mem[FLOW], 14)
                self.assertIn('NOT ENOUGH MONEY', c.text(0, 24, 32))
            c.mem[CASH] = 99
            community = next(i for i in range(c.mem[COUNT]) if c.mem[LOTS+8*i+4] != 0)
            for dest in (community, c.mem[COUNT], 16, 255):
                c.mem[SEL] = dest
                before = state(c)
                c.taps(MOVE)
                self.assertEqual(state(c), before)
                self.assertEqual(c.mem[FLOW], 14)
                self.assertIn('SELECT A HOME LOT FIRST', c.text(0, 24, 32))

    def test_free_first_home_and_normal_venues(self):
        for model, builder, _ in TARGETS:
            c = start_town(model, builder, 0)
            c.taps(DOWN)
            before = c.mem[CASH]
            c.taps(MOVE)
            self.assertEqual(c.mem[FLOW], 14)
            self.assertEqual(c.mem[CASH], before)
            c.taps(A)
            self.assertEqual((c.mem[HOME], c.mem[LOT], c.mem[CASH]), (1, 1, before))
            atlas(c, 0)
            c.taps(A)
            self.assertEqual((c.mem[HOME], c.mem[LOT], c.mem[CASH]), (1, 0, before))
            atlas(c, 0)
            c.taps(X)
            self.assertEqual(c.mem[FLOW], 15)

    def test_expanded_blank_town_new_home(self):
        for model, builder, _ in TARGETS:
            c = enter_home(model, builder, 4)
            atlas(c, 0)
            c.taps(Y)
            c.taps(MOVE)  # Editor still grows, not relocation.
            c.taps(L, 2)  # Build Home brush (16).
            c.taps(RIGHT, 16)
            c.taps(A)
            self.assertEqual(c.mem[COUNT], 2)
            self.assertEqual(bytes(c.mem[LOTS+8:LOTS+13]), bytes((16,0,3,3,0)))
            c.taps(B)
            c.taps(DOWN)
            c.mem[CASH] = 25
            c.taps(MOVE)
            self.assertEqual((c.mem[HOME], c.mem[LOT], c.mem[CASH]), (1,1,15))
            save(c)
            rom, labels = builder.build()
            d = boot(model, rom, labels, bytes(c.sram))
            cont(d)
            self.assertEqual((d.mem[HOME], d.mem[LOT], d.mem[CASH]), (1,1,15))
            self.assertEqual(record(d), record(c))

    def test_immutable_banks_and_m40_hashes(self):
        expected = ('d42bfd67af648ed9939dcd8a0293a6cc9047b6ed2a99018273c1261cf79fa520',
                    'a1ca87c7561ce90dd53463db703a1ce1c8c715d56999b249058f6b88962c5cf2')
        for (_, builder, old), digest in zip(TARGETS, expected):
            baseline, _ = old.build()
            rom, labels = builder.build()
            self.assertEqual(hashlib.sha256(baseline).hexdigest(), digest)
            self.assertEqual(rom[0x8000:], baseline[0x8000:])
            self.assertEqual(rom[0x7fd5:0x7fdc], baseline[0x7fd5:0x7fdc])
            self.assertLess(labels['chapter_limits']+8, 0xffc0)


if __name__ == '__main__':
    unittest.main()
