#!/usr/bin/env python3
"""Run M7 household, clock and compatibility checks on the emitted ROM."""
import struct
import unittest

import build_milestone6 as m6
import build_milestone7 as m7
from build_milestone2 import CASH, CLOCK, DAY, FAMILY, FOOD, SCENE
from test_milestone5 import Machine


class HouseholdMachine(Machine):
    def __init__(self, rom, labels, sram=None, *, pal=False):
        super().__init__(rom, labels, sram, apu=False)
        self.io[0x213f] = 0x10 if pal else 0
        self.house_writes = []
        self.run_to_frame()

    def wa(self, address, value):
        if address == 0x2104 and 8 <= self.opos < 36:
            self.house_writes.append(self.opos)
        super().wa(address, value)

    def frame(self, pad=0):
        self.house_writes.clear()
        super().frame(pad)


class HouseholdTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.candidate = m7.build()

    def test_one_moving_resident_writes_only_its_own_sprite(self):
        c = HouseholdMachine(*self.candidate)
        c.taps(0x4000, 7)
        self.assertEqual(c.mem[FAMILY], 8)
        # Give only the last member a reason to leave their home cell.
        c.mem[m7.HF + 6] = 3
        dma_before = c.dma_count
        for _ in range(35):
            c.frame()
            if c.house_writes:
                break
        self.assertEqual(c.house_writes, [32, 33, 34, 35])
        self.assertEqual(c.mem[m7.HX + 6], 19)
        self.assertEqual(c.oam[32:34], bytes((148, 120)))
        for _ in range(4):
            c.frame()
            self.assertEqual(c.house_writes, [])
        self.assertEqual(c.dma_count, dma_before)

    def test_resident_faces_and_walks_to_each_object_then_stands(self):
        c = HouseholdMachine(*self.candidate)
        c.taps(0x4000)
        # Starting at (11,12), each trip takes at least two steps on both axes.
        for need, target, horizontal, vertical in (
            (m7.HF, (7, 10), 0, 2), (m7.HR, (24, 10), 1, 2),
            (m7.HW, (7, 19), 0, 3), (m7.HU, (23, 19), 1, 3),
        ):
            with self.subTest(target=target):
                c.mem[need] = 3
                for direction in (horizontal, vertical):
                    axis = 0 if direction < 2 else 1
                    steps = abs(target[axis] - (11, 12)[axis])
                    strides = []
                    for _ in range(120):
                        before = (c.mem[m7.HX], c.mem[m7.HY])
                        c.frame()
                        after = (c.mem[m7.HX], c.mem[m7.HY])
                        if before != after:
                            strides.append(c.oam[10])
                        if after[axis] == target[axis]:
                            break
                    pair = m6.AVATAR_TILES[3*direction+1:3*direction+3]
                    self.assertEqual(strides, [pair[i % 2] for i in range(steps)])
                for _ in range(5):
                    c.frame()
                self.assertEqual(c.mem[need], 8)
                self.assertEqual(c.oam[10], m6.AVATAR_TILES[3*vertical])
                # Let this resident walk back before starting the next trip.
                for _ in range(125):
                    c.frame()
                self.assertEqual((c.mem[m7.HX], c.mem[m7.HY]), (11, 12))

    def test_roster_and_scene_changes_refresh_visibility(self):
        c = HouseholdMachine(*self.candidate)
        c.taps(0x4000, 7)
        self.assertEqual(list(c.oam[9:36:4]), [88]*4 + [120]*3)
        c.walk(15, 19)
        c.taps(0x80)
        self.assertEqual(c.mem[SCENE], 1)
        self.assertEqual(list(c.oam[9:36:4]), [240]*7)
        c.taps(0x8000)
        c.walk(15, 19)
        c.taps(0x80)
        self.assertEqual(list(c.oam[9:36:4]), [88]*4 + [120]*2 + [240])
        c.taps(0x4000)
        self.assertEqual(c.oam[33], 120)

    def test_roster_refresh_wins_when_a_resident_moves_in_the_same_frame(self):
        c = HouseholdMachine(*self.candidate)
        c.taps(0x4000)
        c.mem[m7.HF] = 3
        c.mem[m7.HH_TICK] = 4
        c.frame(0x4000)
        self.assertEqual(c.house_writes, list(range(8, 36)))
        self.assertEqual(c.oam[8:10], bytes((76, 88)))    # First resident moved left.
        self.assertEqual(c.oam[12:14], bytes((100, 88)))  # New resident also visible.

    def test_scene_upload_keeps_sprites_and_hud_blank_until_ready(self):
        class SceneMonitor(HouseholdMachine):
            # After a tilemap DMA, all OAM/VRAM data for the new scene must
            # finish before visible scanout resumes. Normal frames use vblank.
            def wa(self, address, value):
                if address in (0x2104, 0x2118, 0x2119) and self.dma_count > self.previous_dmas:
                    if not self.io[0x2100] & 0x80:
                        self.early_write = address
                super().wa(address, value)

            previous_dmas = 0
            early_write = None

            def frame(self, pad=0):
                self.previous_dmas = self.dma_count
                super().frame(pad)

        previous = HouseholdMachine(*m6.build())
        previous.taps(0x4000, 3)
        previous.taps(0x1000)
        c = SceneMonitor(*self.candidate, previous.sram)
        self.assertIsNone(c.early_write, 'display enabled during saved household setup')
        self.assertEqual(c.io[0x2100], 15)
        c.walk(15, 19)
        c.taps(0x80)
        self.assertEqual(c.mem[SCENE], 1)
        self.assertIsNone(c.early_write, 'display enabled during town setup')
        self.assertEqual(c.io[0x2100], 15)

    def test_one_second_and_day_rollover_in_both_regions(self):
        for pal, frames in ((False, 60), (True, 50)):
            with self.subTest(pal=pal):
                c = HouseholdMachine(*self.candidate, pal=pal)
                c.mem[m6.DAY_SECONDS], c.mem[m6.DAY_MINUTES] = 59, 11
                c.mem[m6.NEED_TIMERS[0]] = 74
                for _ in range(frames - 1):
                    c.frame()
                self.assertEqual((c.mem[CLOCK], c.mem[DAY], c.mem[FOOD]), (frames-1, 1, 8))
                c.frame()
                self.assertEqual((c.mem[CLOCK], c.mem[DAY], c.mem[FOOD]), (0, 2, 7))

    def test_shared_save_round_trip_and_rom_checksum(self):
        previous = m6.build()
        c = HouseholdMachine(*previous)
        c.taps(0x4000, 3)
        c.taps(0x1000)
        d = HouseholdMachine(*self.candidate, c.sram)
        self.assertEqual((d.mem[FAMILY], d.oam[17]), (4, 88))
        d.mem[CASH] = 42
        d.taps(0x1000)
        e = HouseholdMachine(*previous, d.sram)
        self.assertEqual((e.mem[FAMILY], e.mem[CASH]), (4, 42))
        rom, _ = self.candidate
        checksum = sum(rom) & 0xffff
        self.assertEqual(len(rom), 512*1024)
        self.assertEqual(struct.unpack_from('<HH', rom, 0x7fdc), (checksum ^ 0xffff, checksum))


if __name__ == '__main__':
    unittest.main()
