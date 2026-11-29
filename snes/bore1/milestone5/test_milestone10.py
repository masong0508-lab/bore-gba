"""Play free skate using controller inputs and inspect the displayed score."""
import unittest

from build_milestone10 import BANK, HUNDREDS, build
from build_milestone2 import CASH, FAMILY, FUN, PACK, PX, PY, SCENE
from build_milestone4 import PROG, TASK
from test_milestone7 import HouseholdMachine

RIGHT, A, X, B = 0x100, 0x80, 0x40, 0x8000


class SkateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = build()

    def enter(self, pal=False):
        self.c = c = HouseholdMachine(*self.rom, pal=pal)
        self.use(15,19)
        self.use(11,19)
        self.assertEqual(c.text(1,1,22).strip(), 'BORE 1 / SKATE PARK')
        return c

    def use(self,x,y):
        self.c.walk(x,y)
        self.c.taps(A)

    def at_x(self, x, keys=RIGHT):
        for _ in range(240):
            if self.c.mem[PX]==x:
                return
            self.c.frame(keys)
        self.fail(f'did not roll to {x} with keys {keys:04x}')

    def wait(self, frames, pad=0):
        for _ in range(frames):
            self.c.frame(pad)

    def scores(self):
        return int(self.c.text(9,2,2)), int(self.c.text(25,2,3))

    def test_boarding_with_b_held_does_not_trigger_arena_exit(self):
        self.c = c = HouseholdMachine(*self.rom)
        self.use(15,19)
        c.walk(11,19)
        c.frame(A | B)
        self.assertEqual((c.mem[SCENE],c.mem[PX],c.mem[PY]),(7,4,17))
        c.frame()
        c.taps(B)
        self.assertEqual((c.mem[SCENE],c.mem[PX],c.mem[PY]),(1,11,19))

    def test_banked_score_carries_and_stops_at_999(self):
        for hundreds, expected in ((0,103), (9,999)):
            c=self.enter()
            c.mem[HUNDREDS], c.mem[BANK] = hundreds,98
            c.frame(RIGHT | A)
            self.wait(70)
            self.assertEqual(self.scores(),(0,expected))

    def test_ollie_links_then_banks_and_park_stays_available(self):
        c = self.enter()
        self.assertEqual(self.scores(),(0,0))
        transfers = c.dma_count
        base_y = c.oam[1]
        c.frame(RIGHT | A)
        self.wait(9, RIGHT)
        self.assertLess(c.oam[1],base_y)
        self.wait(22)
        combo, banked = self.scores()
        self.assertGreater(combo,0)
        self.assertEqual(banked,0)
        c.frame(RIGHT | A)
        self.wait(34)
        self.assertGreater(self.scores()[0],combo)
        self.wait(35)
        self.assertGreater(self.scores()[1],combo)
        self.assertEqual(self.scores()[0],0)
        self.assertEqual(c.dma_count,transfers)
        c.taps(B)
        self.assertEqual((c.mem[SCENE],c.mem[PX],c.mem[PY]),(1,11,19))
        c.mem[FUN]=0
        self.use(7,19)
        self.assertEqual((c.mem[SCENE],c.mem[FUN],c.mem[TASK+2]),(1,8,1))

    def test_airborne_rail_grinds_and_dropped_grind_loses_only_live_combo(self):
        c = self.enter()
        self.at_x(9)
        c.frame(RIGHT | A | X)
        self.at_x(15, RIGHT | X)
        self.assertEqual(c.text(1,4,20).strip(),'GRIND')
        self.assertGreater(self.scores()[0],0)
        self.at_x(20,RIGHT | X)
        self.wait(45)
        first = self.scores()[1]
        self.assertGreater(first,5)
        self.at_x(4)
        self.at_x(9)
        c.frame(RIGHT | A | X)
        self.at_x(15, RIGHT | X)
        self.wait(2,RIGHT)
        self.assertEqual(c.text(1,4,20).strip(),'BAIL')
        self.assertEqual(self.scores(),(0,first))
        self.assertEqual((c.mem[CASH],c.mem[FAMILY],c.mem[PACK]),(12,1,0))

    def test_ollie_off_the_rail_starts_above_the_deck(self):
        c = self.enter(pal=True)
        self.at_x(9)
        c.frame(RIGHT | A | X)
        self.at_x(15, RIGHT | X)
        on_rail = c.oam[1]
        c.frame(RIGHT | A | X)
        self.assertLess(c.oam[1],on_rail)
        self.assertEqual(c.text(1,4,20).strip(),'OLLIE')

    def test_landing_on_rail_without_grind_bails(self):
        self.enter()
        self.at_x(9)
        self.c.frame(RIGHT | A)
        self.wait(27,RIGHT)
        self.assertEqual(self.c.text(1,4,20).strip(),'BAIL')
        self.assertEqual(self.scores(),(0,0))

    def test_regions_roll_the_same_distance_and_practice_never_changes_campaign_saves(self):
        xs=[]
        for pal,hz in ((False,60),(True,50)):
            c=self.enter(pal)
            ledger=bytes(c.mem[PROG:TASK+8])
            self.wait(hz//2,RIGHT)
            xs.append(c.oam[0])
            before=c.mem[PX]
            self.wait(50)
            self.assertGreater(c.mem[PX],before)
            stopped=c.oam[0]
            self.wait(50)
            self.assertEqual(c.oam[0],stopped)
            c.taps(X)
            c.taps(0x4000)
            c.taps(B)
            c.taps(0x1000)
            restored=HouseholdMachine(*self.rom,c.sram)
            self.assertEqual((restored.mem[FAMILY],restored.mem[CASH],restored.mem[PACK]),(1,12,0))
            self.assertEqual(bytes(restored.mem[PROG:TASK+8]),ledger)
        self.assertLessEqual(abs(xs[0]-xs[1]),2)


if __name__=='__main__':
    unittest.main()
