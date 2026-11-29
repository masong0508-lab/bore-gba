#!/usr/bin/env python3
"""Run table relocation, campaign and palette checks on both ROMs (--red uses M39)."""
import hashlib
import struct
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "milestone39"))
import build_milestone39 as baseline
from build_milestone22 import PALETTES
from test_m26_runtime import call
from test_milestone4 import CHAP, PACK, PROG
from verify_m28 import FastSA1, Machine

if "--red" in sys.argv:
    sys.argv.remove("--red")
    target = baseline
else:
    import build_milestone40 as target

TARGETS = (
    ("stock", False, Machine, 0x40, 4 << 20,
     "ed470f682cd4ab4cdd805480b0ac2d082ddfb415ebc55fe4b5f3db0c355535f8"),
    ("sa1", True, FastSA1, 0x80, 8 << 20,
     "6a3ec3af06c2eda5c93cb466ca5037c78e4b97571af443aa0290a6613edf1b16"),
)
TABLES = (
    ("goal_table", 0x8000, 1024),
    ("light_palettes", 0x8400, 512),
    ("material_light_palettes", 0x8600, 512),
    ("furniture_light_palettes", 0x8800, 512),
)


class Tables(unittest.TestCase):
    def test_preserved_rom_regions_header_and_checksum(self):
        for name, enhanced, _, _, size, digest in TARGETS:
            with self.subTest(name=name):
                old, _ = baseline.build(enhanced)
                rom, _ = target.build(enhanced)
                self.assertEqual(hashlib.sha256(old).hexdigest(), digest)
                self.assertEqual(len(rom), size)
                self.assertEqual(rom[0x7fd5:0x7fdc], old[0x7fd5:0x7fdc])
                complement, checksum = struct.unpack_from("<HH", rom, 0x7fdc)
                self.assertEqual(complement ^ checksum, 0xffff)
                self.assertEqual(sum(rom) & 0xffff, checksum)
                self.assertFalse(any(old[0x200000:0x208000]))
                self.assertTrue(rom[0x8000:0x200000] == old[0x8000:0x200000])
                self.assertTrue(rom[0x200a00:] == old[0x200a00:])

    def test_reclaimed_bank_zero_capacity(self):
        for name, enhanced, *_ in TARGETS:
            with self.subTest(name=name):
                _, old = baseline.build(enhanced)
                rom, labels = target.build(enhanced)
                end = labels["chapter_limits"] + 8
                self.assertEqual(old["chapter_limits"] + 8 - end, 2555 - 271)
                self.assertLess(end, 0xffc0)
                self.assertFalse(any(rom[end-0x8000:0x7fc0]))

    def test_table_bytes_at_file_and_cpu_addresses(self):
        for name, enhanced, model, bank, *_ in TARGETS:
            old, labels = baseline.build(enhanced)
            rom, current = target.build(enhanced)
            cpu = model(rom, current, apu=False)
            for table, low, size in TABLES:
                with self.subTest(name=name, table=table):
                    start = labels[table] - 0x8000
                    expected = old[start:start+size]
                    offset = 0x200000 + low - 0x8000
                    self.assertTrue(rom[offset:offset+size] == expected, "wrong physical table")
                    address = bank << 16 | low
                    self.assertEqual(current[table], address)
                    self.assertEqual(bytes(cpu.ra_long(address+i) for i in range(size)), expected)

    def test_chapter_goal_for_every_campaign_slot(self):
        for name, enhanced, model, *_ in TARGETS:
            with self.subTest(name=name):
                old, labels = baseline.build(enhanced)
                start = labels["goal_table"] - 0x8000
                cpu = model(*target.build(enhanced), apu=False)
                for pack in range(8):
                    cpu.mem[PACK] = pack
                    for mission in range(16):
                        cpu.mem[PROG+pack] = mission
                        for chapter in range(8):
                            cpu.mem[CHAP+pack] = chapter
                            call(cpu, "chapter_goal")
                            index = pack*128 + mission*8 + chapter
                            goal = old[start+index]
                            self.assertEqual((cpu.a, cpu.z, cpu.n, cpu.x, cpu.m),
                                             (goal, int(goal == 0), 0, index, 8),
                                             (pack, mission, chapter))

    def test_full_cgram_for_every_phase_and_appearance(self):
        canary = bytes((i*7 + 0x53) & 255 for i in range(512))
        for name, enhanced, model, *_ in TARGETS:
            old, labels = baseline.build(enhanced)
            cpu = model(*target.build(enhanced), apu=False)
            for phase, clock in enumerate((0, 45, 60, 135)):
                for look in range(6):
                    with self.subTest(name=name, phase=phase, look=look):
                        expected = bytearray(canary)
                        for table, cgram_word, byte_index, count in (
                            ("light_palettes", 16, 0, 32),
                            ("light_palettes", 128, 32, 96),
                            ("material_light_palettes", 80, 0, 96),
                            ("furniture_light_palettes", 176, 0, 128),
                        ):
                            start = labels[table] - 0x8000 + 128*phase + byte_index
                            expected[2*cgram_word:2*cgram_word+count] = old[start:start+count]
                        expected[480:] = struct.pack("<16H", *PALETTES[look][phase])
                        cpu.cgram[:] = canary
                        cpu.mem[88], cpu.mem[222], cpu.mem[253] = clock, 255, look
                        cpu.io[0x4304] = 0x37
                        call(cpu, "light_tick")
                        self.assertEqual(cpu.cgram, expected)
                        self.assertEqual((cpu.mem[222], cpu.m, cpu.io[0x4304], cpu.dma_count),
                                         (phase, 8, 0x37, 0))
                        # A cached phase must skip all palette writes.
                        cpu.cgram[:] = canary
                        call(cpu, "light_tick")
                        self.assertEqual(cpu.cgram, canary)

    def test_five_compiled_readers_use_the_mapper_window(self):
        for name, enhanced, _, bank, *_ in TARGETS:
            rom, labels = target.build(enhanced)
            for table, low, _ in TABLES:
                with self.subTest(name=name, table=table):
                    instruction = struct.pack("<BHB", 0xbf, low, bank)
                    if table == "goal_table":
                        goal = rom[labels["chapter_goal"]-0x8000:labels["credit_goal"]-0x8000]
                        self.assertEqual(goal.count(instruction), 1)
                    else:
                        readers = {"light_palettes": ("light_bg", "light_obj"),
                                   "material_light_palettes": ("light_material",),
                                   "furniture_light_palettes": ("light_furniture",)}
                        for reader in readers[table]:
                            offset = labels[reader] - 0x8000
                            self.assertEqual(rom[offset:offset+4], instruction, reader)


if __name__ == "__main__":
    unittest.main()
