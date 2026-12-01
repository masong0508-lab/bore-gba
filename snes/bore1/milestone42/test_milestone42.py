#!/usr/bin/env python3
"""Controller regressions for M42 menu text, navigation and preserved assets."""
import hashlib
import sys
import unittest
from pathlib import Path

RED = '--red' in sys.argv
if RED:
    sys.argv.remove('--red')
import build_milestone42 as menu
import test_milestone41 as relocation
from test_milestone37 import start_town
from test_m32 import HOME, LOT
from test_milestone4 import CASH
from test_m33 import COUNT, LOTS, X, Y, L, R, RIGHT, LEFT
from test_m35_pan import SELECT
from test_m35_zoom import ZOOM, ZX, ZY, zoom_check
from test_m34 import pixels
from verify_m28 import A, B, START, UP, DOWN, FLOW, SEL, Machine, FastSA1
from render_m14_preview import draw

TARGET = menu.m41 if RED else menu
TARGETS = ((Machine, TARGET.Stock), (FastSA1, TARGET.Enhanced))


def hint(c):
    return c.text(2, 24, 28).strip()


class MenuTests(unittest.TestCase):
    def test_contextual_hints_and_fee_rejection(self):
        for model, builder in TARGETS:
            with self.subTest(model=model.__name__):
                c = start_town(model, builder, 0)
                self.assertEqual(hint(c), menu.HINTS[4])
                community = next(i for i in range(c.mem[COUNT]) if c.mem[LOTS+8*i+4] != 0)
                c.taps(DOWN, community)
                self.assertEqual(hint(c), menu.HINTS[5])
                c.taps(UP, community)
                cash = c.mem[CASH]
                c.taps(A)
                self.assertEqual(c.mem[CASH], cash)
                relocation.atlas(c, 0)
                self.assertEqual(hint(c), menu.HINTS[0])
                self.assertEqual(bytes(c.cgram[226:228]), b"\xff\x7f")
                c.taps(DOWN)
                self.assertEqual(hint(c), menu.HINTS[1])
                c.mem[CASH] = 9
                c.taps(UP)
                c.taps(DOWN)
                self.assertEqual(hint(c), menu.HINTS[2])
                before = relocation.state(c)
                c.taps(SELECT | X)
                self.assertEqual(relocation.state(c), before)
                self.assertIn('NOT ENOUGH MONEY', hint(c))
                c.taps(DOWN, community-1)
                self.assertEqual(hint(c), menu.HINTS[3])
                self.assertIn('B BACK', c.text(2,25,28))
                self.assertEqual(c.mem[HOME],0)

    def test_directory_back_preserves_selection_camera_and_terrain(self):
        for model, builder in TARGETS:
            c = relocation.enter_home(model, builder)
            relocation.atlas(c, 1)
            for zoom in (False, True):
                if zoom:
                    c.taps(R)
                    c.taps(SELECT | RIGHT, 2)
                    c.taps(SELECT | DOWN)
                    zoom_check(c, visible=False)
                before = (c.mem[SEL], c.mem[ZOOM], c.mem[ZX], c.mem[ZY], pixels(c), hint(c), bytes(c.sram))
                for back in (B, START):
                    c.taps(X)
                    self.assertEqual(c.mem[FLOW],15)
                    c.taps(RIGHT,2)
                    c.taps(DOWN,3)
                    c.taps(back)
                    self.assertEqual(c.mem[FLOW],14)
                    self.assertEqual((c.mem[SEL],c.mem[ZOOM],c.mem[ZX],c.mem[ZY],pixels(c),hint(c),bytes(c.sram)),before)
                c.taps(DOWN)
                self.assertNotEqual(c.mem[SEL],before[0])

    def test_help_is_reachable_and_readable_in_tilemap(self):
        for model, builder in TARGETS:
            rom, labels = builder.build()
            c = model(rom, labels, apu=False)
            c.run_to_frame()
            c.taps(START)
            c.taps(UP)
            c.taps(A)
            self.assertEqual(c.mem[FLOW],9)
            for y, row in enumerate(menu.HELP, 9):
                self.assertEqual(c.text(2,y,28).strip(),row)
                self.assertEqual(c.vram[y*32+30:y*32+32],c.vram[13*32+30:13*32+32])
            c.taps(B)
            self.assertEqual(c.mem[FLOW],2)

    def test_previous_cartridge_and_only_allowed_data_changes(self):
        for enhanced, (model, builder) in enumerate(TARGETS):
            old, _ = menu.m41.build(bool(enhanced))
            new, labels = builder.build()
            expected = ('bore1-m41-stock.sfc','bore1-m41-sa1.sfc')[enhanced]
            self.assertEqual(len(new),len(old))
            self.assertEqual(new[0x7fd5:0x7fdc],old[0x7fd5:0x7fdc])
            self.assertLess(labels['chapter_limits']+8,0xffc0)
            # Mask only exact glyph windows and the new hint table. All other
            # data (terrain, geometry, voices, songs, previous tables) is pinned.
            masked = bytearray(new)
            p=menu.m29.MAPBANK*0x8000+8*2048
            ranges=[(p+(y*32+2)*2,60) for y in range(9,26)]
            for addr in (menu.zoom_art.MAP,menu.zoom_art.OVERVIEW):
                p=menu.zoom_art.BANK*0x8000+addr-0x8000
                ranges.extend((p+(y*32+2)*2,56) for y in (25,26))
            ranges.append((menu.TEXT_OFFSET,len(menu.TEXT)))
            for p,n in ranges:
                masked[p:p+n]=old[p:p+n]
            self.assertEqual(masked[0x8000:],old[0x8000:])
            print(expected,hashlib.sha256(old).hexdigest(),flush=True)

    def test_relocation_behavior_unchanged(self):
        # Existing M41 behavior tests remain authoritative; exclude only the
        # old whole-bank equality test since M42 intentionally changes UI data.
        orig=relocation.TARGETS
        relocation.TARGETS=tuple((model,builder,old) for (model,builder),(_,_,old) in zip(TARGETS,orig))
        try:
            for name in ('test_purchase_exact_fee_and_layouts_with_cold_continue',
                         'test_insufficient_cash_and_invalid_destination_do_not_mutate_state',
                         'test_free_first_home_and_normal_venues',
                         'test_expanded_blank_town_new_home'):
                with self.subTest(case=name):
                    getattr(relocation.MoveHome(name),name)()
        finally:
            relocation.TARGETS=orig


if __name__ == '__main__':
    unittest.main()
