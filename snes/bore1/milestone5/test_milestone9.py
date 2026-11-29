"""Play the SNES homecoming from a fourth-mission turn-in and from M8 SRAM."""
import unittest

import build_milestone8 as m8
from build_milestone9 import build
from build_milestone2 import CASH, FAMILY, PACK, SCENE
from build_milestone4 import CHAP, PROG, TASK
from test_milestone7 import HouseholdMachine


class HomecomingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = build()
        cls.old = m8.build()

    def load_progress(self, missions, chapter=0, ready=0, pack=7):
        old = HouseholdMachine(*self.old)
        old.mem[PACK], old.mem[PROG+7], old.mem[CHAP+7], old.mem[TASK+7] = pack, missions, chapter, ready
        old.taps(0x1000)
        self.c = HouseholdMachine(*self.rom, old.sram)

    def use(self, x, y):
        self.c.walk(x,y)
        self.c.taps(0x80)

    def hint(self):
        return self.c.text(1,1,23).rstrip()

    def test_finish_fourth_mission_then_play_homecoming_solo(self):
        self.load_progress(3, 3, 1)
        c = self.c
        self.use(15,19)
        self.use(23,19)
        self.assertEqual(self.hint(), 'GO HOME FROM TOWN')
        self.assertEqual(c.text(9,25,5), '05/05')
        self.assertEqual(c.text(26,25,5), '01/04')
        self.assertEqual(c.text(1,26,30).rstrip(), 'PLANET EARTH IS BLUE')
        self.assertEqual(c.oam[37], 240)
        cash = c.mem[CASH]
        self.use(15,19)
        self.assertEqual(self.hint(), 'A HUG YOUR NEIGHBOR')
        self.assertEqual(c.mem[FAMILY], 1)
        self.assertEqual(c.oam[36:38], bytes((140,104)))
        self.use(15,10)                  # Calling ahead cannot replace the hug.
        self.use(16,14)                  # Two cells away.
        self.assertEqual(c.mem[CHAP+7], 1)
        self.use(17,14)                  # Within one cell.
        self.assertEqual(self.hint(), 'USE THE PHONE AT HOME')
        self.assertEqual(c.oam[37], 240)
        self.use(15,10)
        self.assertEqual(self.hint(), 'A TELL YOUR SPACE STORY')
        c.taps(0x1000)
        self.c = c = HouseholdMachine(*self.rom, c.sram)
        self.assertEqual(c.oam[36:38], bytes((140,104)))
        self.assertEqual(c.mem[FAMILY], 1)
        self.use(15,19)
        self.assertEqual(c.oam[37], 240)
        self.use(18,14)
        self.use(23,19)
        self.assertEqual(c.mem[TASK+7], 0)
        self.use(15,19)
        self.use(18,15)
        self.assertEqual(self.hint(), 'RETURN TO MISSION DESK')
        self.use(18,15)
        self.assertEqual(c.mem[CASH], cash)
        self.use(15,19)
        self.use(23,19)
        self.assertEqual((c.mem[PROG+7],c.mem[CHAP+7],c.mem[TASK+7]), (5,0,0))
        self.assertGreater(c.mem[CASH], cash)
        reward = c.mem[CASH]
        self.use(23,19)
        self.assertEqual(c.mem[CASH], reward)
        c.taps(0x1000)
        self.c = c = HouseholdMachine(*self.rom, c.sram)
        self.assertEqual(self.hint(), 'CAMPAIGN COMPLETE')
        self.assertEqual(c.text(9,25,5), '05/05')
        self.assertEqual(c.text(26,25,5), '04/04')
        self.assertEqual((c.mem[CASH],c.mem[PROG+7],c.oam[37]), (reward,5,240))

    def test_old_completed_save_opens_finale_without_stale_credit(self):
        self.load_progress(4, ready=1, pack=6)
        c = self.c
        self.use(15,10)
        self.assertEqual((c.mem[CHAP+7], c.oam[37]), (0,240))
        c.taps(0x40)
        self.assertEqual(c.mem[PACK],7)
        self.assertEqual(self.hint(),'A HUG YOUR NEIGHBOR')
        c.taps(0x40)
        self.assertEqual(c.oam[37],240)
        self.use(18,14)
        self.assertEqual(c.mem[CHAP+7],1)
        c.taps(0x40)
        self.assertEqual(c.oam[37],104)
        self.use(15,19)
        self.use(23,19)
        self.assertEqual((c.mem[CHAP+7],c.mem[TASK+7]),(1,0))


if __name__ == '__main__':
    unittest.main()
