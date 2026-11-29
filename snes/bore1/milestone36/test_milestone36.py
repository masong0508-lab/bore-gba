#!/usr/bin/env python3
"""Controller-driven regressions for visible menus after graphics-bank changes.

--red runs the same expectations on original M35 and must fail. These checks
execute emitted 65816 instructions with modeled PPU registers; full-system
coverage lives in smoke_snes9x.py.
"""
import importlib
from pathlib import Path
import sys
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "milestone35" / "source" / "snes"
sys.path.insert(0, str(SOURCE))
RED = "--red" in sys.argv
if RED:
    sys.argv.remove("--red")
TARGET = importlib.import_module("build_milestone35" if RED else "build_milestone36")
from verify_m28 import Machine, FastSA1, A, B, START, DOWN, FLOW


class VisibleMenus(unittest.TestCase):
    def visible(self, machine, context):
        self.assertEqual(machine.io.get(0x2100), 15,
                         f"{context}: display must be unblanked after the page upload")
        self.assertTrue(any(machine.vram[:896]), f"{context}: a page must be drawn")

    def new_player(self, cls, builder):
        rom, labels = builder.build()
        machine = cls(rom, labels, apu=False)
        machine.run_to_frame()
        for button, context in ((START, "main menu"), (A, "play menu"),
                                (DOWN, "new player selection"), (A, "creator menu"),
                                (DOWN, "premade selection"), (A, "neighborhood selector")):
            machine.taps(button)
            self.visible(machine, context)
        self.assertEqual(machine.mem[FLOW], 13)
        return machine

    def exercise(self, cls, builder):
        machine = self.new_player(cls, builder)
        machine.taps(DOWN)
        self.visible(machine, "second neighborhood selection")
        machine.taps(A)
        self.assertEqual(machine.mem[FLOW], 14)
        self.visible(machine, "neighborhood atlas")
        # The initial move-in flow deliberately requires choosing a home
        # before it allows the public venue directory.
        machine.taps(A)
        self.assertEqual(machine.mem[FLOW], 0)
        self.visible(machine, "new home")
        machine.use_at(15, 19)
        self.assertEqual(machine.mem[FLOW], 14)
        machine.taps(0x40)
        self.assertEqual(machine.mem[FLOW], 15)
        self.visible(machine, "venue directory")
        machine.taps(A)
        self.assertEqual(machine.mem[FLOW], 0)
        self.visible(machine, "venue room")
        machine.use_at(15, 11)
        self.assertEqual(machine.mem[FLOW], 16)
        self.visible(machine, "venue activity menu after bank switch")
        machine.taps(B)
        self.visible(machine, "venue return")
        machine.use_at(15, 11)
        self.visible(machine, "reopened venue activity menu")
        machine.taps(B)
        machine.use_at(15, 19)
        self.assertEqual(machine.mem[FLOW], 14)
        self.visible(machine, "return to atlas")
        machine.taps(0x40)
        self.visible(machine, "reopened directory")

    def test_stock_menu_pages_are_visible(self):
        self.exercise(Machine, TARGET.Stock)

    def test_sa1_menu_pages_are_visible(self):
        self.exercise(FastSA1, TARGET.Enhanced)


if __name__ == "__main__":
    unittest.main()
