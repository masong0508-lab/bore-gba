"""Exercise the expansion objectives using the emitted ROM and controller input."""
import unittest

import build_milestone7 as previous
from build_milestone8 import build
from build_milestone2 import CASH, FAMILY, PACK, PX, PY, REST, SCENE
from build_milestone4 import ATICK, CHAP, ENX, ENY, HP, PROG, TASK
from test_milestone7 import HouseholdMachine


class CampaignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = build()

    def setUp(self):
        self.c = HouseholdMachine(*self.rom)
        self.use_at(15, 19)
        self.assertEqual(self.c.mem[SCENE], 1)

    def use_at(self, x, y):
        self.c.walk(x, y)
        self.c.taps(0x80)

    def select_space(self):
        self.c.taps(0x2000, 4)
        self.c.taps(0x40)
        self.assertEqual(self.c.mem[PACK], 7)

    def hint(self):
        return self.c.text(1, 1, 23).rstrip()

    def test_all_space_objectives_and_saved_turn_in(self):
        c = self.c
        self.select_space()
        # Native mission order. Each tuple is (scene, X, Y, instruction).
        shift = (1, 7, 10, 'WORK A TOWN SHIFT')
        shop = (1, 24, 10, 'BUY FLIGHT SUPPLIES')
        park = (1, 7, 19, 'TRAIN AT THE PARK')
        bed = (0, 24, 10, 'REST IN YOUR BED')
        beacon = (6, 7, 10, 'ORBIT / TEST THE BEACON')
        oxygen = (6, 24, 10, 'ORBIT / CHECK OXYGEN')
        array = (6, 23, 19, 'ORBIT / ALIGN THE ARRAY')
        antenna = (6, 7, 19, 'ORBIT / FIX THE ANTENNA')
        for mission, steps in enumerate(((shift, shop, park, beacon), (park, shop, bed, oxygen),
                                         (beacon, oxygen, park, array), (shop, oxygen, array, antenna))):
            for chapter, (scene, x, y, hint) in enumerate(steps):
                self.assertEqual(self.hint(), hint)
                if scene == 0:
                    self.use_at(15, 19)
                elif scene == 6:
                    self.use_at(15, 10)
                    self.assertEqual(c.mem[SCENE], 6)
                    self.assertEqual(c.text(1, 0, 19).rstrip(), 'BORE 1 / ORBIT')
                    self.assertEqual(c.oam[5], 240)  # Arena rival stays hidden.
                    self.use_at(15, 15)
                    self.assertEqual(c.mem[TASK+7], 0)
                self.use_at(x, y)
                self.assertEqual(c.mem[TASK+7], 1)
                if scene == 6:
                    self.assertEqual(self.hint(), 'B LAND / GO TO THE DESK')
                    c.taps(0x8000)
                    self.assertEqual((c.mem[PX], c.mem[PY]), (15, 10))
                elif scene == 0:
                    self.use_at(15, 19)
                self.assertEqual(self.hint(), 'RETURN TO MISSION DESK')
                if mission == 0 and chapter == 3:
                    c.taps(0x1000)
                    self.c = c = HouseholdMachine(*self.rom, c.sram)
                    self.assertEqual(self.hint(), 'RETURN TO MISSION DESK')
                    self.use_at(15, 19)
                self.use_at(23, 19)
                self.assertEqual(c.mem[PROG+7]*4 + c.mem[CHAP+7], mission*4+chapter+1)
        self.assertEqual(self.hint(), 'CAMPAIGN COMPLETE')
        cash = c.mem[CASH]
        self.use_at(23, 19)
        self.assertEqual(c.mem[CASH], cash)

    def test_wrong_or_failed_activity_cannot_award_space_credit(self):
        c = self.c
        self.use_at(15, 10)
        self.assertEqual(c.mem[SCENE], 1)
        self.use_at(7, 10)  # Legacy campaign still receives an ordinary work shift.
        self.assertEqual(c.mem[TASK+6], 1)
        self.assertEqual(c.mem[TASK+7], 0)
        self.select_space()
        self.use_at(7, 19)
        c.mem[REST] = 0
        self.use_at(7, 10)
        self.assertEqual(c.mem[TASK+7], 0)

    def test_last_hit_ends_arena_without_losing_household_members(self):
        c = self.c
        c.taps(0x2000, 2)
        self.use_at(23, 19)
        self.assertIn(c.mem[SCENE], range(2, 6))
        c.mem[HP] = 1
        c.mem[ENX], c.mem[ENY] = c.mem[PX], c.mem[PY]
        c.mem[ATICK] = 14
        c.frame()
        self.assertEqual((c.mem[SCENE], c.mem[HP], c.mem[REST]), (1, 0, 0))
        self.assertEqual(c.mem[FAMILY], 1)

    def test_previous_save_keeps_earned_objective(self):
        old = previous.build()
        c = HouseholdMachine(*old)
        c.mem[PACK], c.mem[TASK+7], c.mem[CHAP+7] = 7, 1, 2
        c.taps(0x1000)
        self.c = HouseholdMachine(*self.rom, c.sram)
        self.assertEqual(self.hint(), 'RETURN TO MISSION DESK')
        self.use_at(15, 19)
        self.use_at(23, 19)
        self.assertEqual(self.c.mem[CHAP+7], 3)


if __name__ == '__main__':
    unittest.main()
