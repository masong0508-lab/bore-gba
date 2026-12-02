#!/usr/bin/env python3
"""Controller and native instruction tests of independent household records."""
import hashlib, unittest
import build_milestone46 as m
import test_milestone45 as old
from verify_m28 import A,B,START,UP,DOWN,FLOW,SEL,Machine,FastSA1,call
from test_m33 import X,Y
from test_milestone4 import FOOD,REST,WASH,FUN,FAMILY,CASH,SCENE,PX,PY,DAY
from test_m32 import HOME,LOT,VEN
from test_milestone41 import enter_home
from verify_m35_saves import boot,cont,save
from test_milestone40 import record
from render_m14_preview import draw
from pathlib import Path
TARGETS=((Machine,m.Stock,old.m.Stock),(FastSA1,m.Enhanced,old.m.Enhanced))
HASHES=('41bb9c5ef11e70cd7b1d4c3a88464e2e37e6bb7dc276d5123c33454650abe965','0a964d9f2977946843524d8a3cef048827e2ff92917f3194018b7a70f4168699')
def roster(c):return bytes(c.mem[m.ROSTER:m.ROSTER+m.SIZE])
def member(c,i):return tuple(c.mem[m.ROSTER+5*i:m.ROSTER+5*i+5])
def open_roster(c):old.sim(c);c.taps(X);assert c.mem[FLOW]==20

class Tests(unittest.TestCase):
    def test_individual_social_meal_and_navigation(self):
        for model,cls,_ in TARGETS:
            c=enter_home(model,cls);c.mem[92]=3;old.sim(c);c.taps(X)
            self.assertEqual(c.mem[FLOW],18);self.assertIn('NO HOUSEMATES YET',c.text(2,24,28));c.mem[old.m.BOND]=6
            c.taps(Y);c.taps(Y);c.taps(X);self.assertEqual(c.mem[FLOW],20)
            self.assertEqual(c.text(2,7,28).strip(),'HOUSEHOLD / INDIVIDUAL NEEDS')
            self.assertEqual(c.text(24,9,2),'02');self.assertEqual(c.text(24,10,2),'03')
            self.assertEqual(member(c,0),m.DEFAULT);self.assertEqual(member(c,1),m.DEFAULT);self.assertEqual(c.text(20,17,8).strip(),'NONE')
            before=bytes(c.sram);land=record(c);cash=c.mem[CASH];rest=c.mem[REST]
            c.taps(A);self.assertEqual(member(c,0)[4],2);self.assertEqual(c.mem[REST],rest-1);self.assertEqual(member(c,1),m.DEFAULT)
            c.taps(UP);self.assertEqual(c.text(24,9,2),'03');c.mem[m.ROSTER+5]=2;c.taps(X)
            self.assertEqual(member(c,1)[0],8);self.assertEqual(c.mem[CASH],cash-1)
            c.taps(X);self.assertEqual(c.mem[CASH],cash-1);self.assertIn('ALREADY FULL',c.text(2,24,28))
            c.mem[CASH]=0;c.mem[m.ROSTER+5]=1;c.taps(X);self.assertEqual(member(c,1)[0],1);self.assertIn('NEED 1 JENE',c.text(2,24,28))
            c.taps(DOWN);self.assertEqual(c.mem[m.SELECTED],0);self.assertEqual(member(c,0)[4],2)
            c.mem[REST]=0;c.taps(A);self.assertEqual(member(c,0)[4],2)
            self.assertEqual(bytes(c.sram),before);self.assertEqual(record(c),land)
            c.taps(B);self.assertEqual(c.mem[FLOW],18);c.taps(B);c.taps(B);self.assertEqual(c.mem[FLOW],0)
            c.use_at(15,19);c.taps(DOWN);c.taps(A);open_roster(c);v=roster(c);c.taps(A);c.taps(X);self.assertEqual(roster(c),v);self.assertIn('VISIT YOUR OWN HOME FIRST',c.text(2,24,28))
    def test_round_robin_self_care_and_time_settings(self):
        for model,cls,_ in TARGETS:
            c=enter_home(model,cls);c.mem[FAMILY]=8;c.mem[92]=0;c.mem[m.base.NEED]=0;c.mem[m.TIMER]=0
            before=roster(c);cash=c.mem[CASH];c.mem[m.ROSTER:m.ROSTER+5]=bytes((2,2,2,2,3));c.mem[m.ROSTER+5:m.ROSTER+10]=bytes((7,2,7,7,6))
            c.mem[m.TURN]=0
            call(c,'hh_quantum');self.assertEqual(c.mem[m.TURN],0);self.assertEqual(member(c,0),(2,2,2,2,3))
            call(c,'hh_quantum');self.assertEqual(c.mem[m.TURN],1);self.assertEqual(member(c,0),(6,1,1,1,3));self.assertEqual(member(c,1),(7,2,7,7,6));self.assertEqual(c.mem[m.LAST_CARE],1)
            c.mem[m.base.NEED]=2;call(c,'hh_quantum');self.assertEqual(member(c,1),(6,6,6,6,6));self.assertEqual(c.mem[m.TURN],2);self.assertEqual(c.mem[m.LAST_CARE+1],2)
            for _ in range(5):call(c,'hh_quantum')
            self.assertEqual(c.mem[m.TURN],0);self.assertEqual(member(c,6),(7,7,7,7,1));self.assertEqual(c.mem[CASH],cash)
            c.mem[SCENE]=2;v=roster(c);call(c,'hh_quantum');self.assertEqual(roster(c),v);c.mem[SCENE]=0
            # Exercise actual life clock, not just the scheduler entry point.
            c.mem[FAMILY]=2;c.mem[m.TURN]=0;c.mem[11]=239;c.mem[93]=0;c.mem[92]=0;c.mem[m.base.NEED]=3
            c.frame();self.assertEqual(roster(c),v)
            c.mem[m.base.NEED]=2;c.mem[11]=239;c.mem[93]=0;c.mem[92]=3;c.frame();self.assertEqual(roster(c),v)
            c.mem[92]=0;c.mem[11]=239;c.mem[93]=0;c.frame();self.assertNotEqual(roster(c),v)
            c.mem[FAMILY]=255;c.mem[m.TURN]=255;call(c,'hh_quantum');self.assertEqual(c.mem[m.TURN],1);self.assertEqual(c.mem[m.LIMIT],7)
            self.assertTrue(all(v<=8 for v in roster(c)))
            c.mem[FAMILY]=2;c.mem[m.LAST_CARE]=1;open_roster(c);self.assertEqual(c.text(20,17,8).strip(),'MEAL')
    def test_save_migration_both_slots_and_corruption(self):
        for model,cls,prior in TARGETS:
            c=enter_home(model,prior);c.mem[92]=3;c.mem[FAMILY]=3;c.mem[CASH]=43;save(c)
            d=boot(model,*cls.build(),bytes(c.sram));cont(d);self.assertEqual(roster(d),bytes(m.DEFAULT)*7)
            for i in range(2):
                d.mem[m.ROSTER:m.ROSTER+m.SIZE]=bytes((j+i)%9 for j in range(m.SIZE));d.mem[old.m.SHIFTS]=19+i
                expected=roster(d);save(d);battery=bytes(d.sram);d=boot(model,*cls.build(),battery);cont(d)
                self.assertEqual(roster(d),expected);self.assertEqual(d.mem[CASH],43);self.assertEqual(d.mem[old.m.SHIFTS],19+i)
            e=boot(model,*prior.build(),battery);cont(e);self.assertEqual(e.mem[CASH],43);self.assertEqual(e.mem[FAMILY],3);self.assertEqual(e.mem[old.m.SHIFTS],20)
            slot=battery[0x100]&1;off=0x110+slot*64+m.OFFSET
            for p,value in ((off,0),(off+1,99),(off+36,battery[off+36]^1),(off+37,battery[off+37]^1)):
                damaged=bytearray(battery);damaged[p]=value;f=boot(model,*cls.build(),damaged);cont(f)
                self.assertEqual(roster(f),bytes(m.DEFAULT)*7);self.assertEqual(f.mem[CASH],43);self.assertEqual(f.mem[old.m.SHIFTS],20);self.assertEqual(record(f),record(d))
    def test_real_controller_counter_and_preserved_m45(self):
        for model,cls,_ in TARGETS:
            c=enter_home(model,cls);c.mem[92]=3;c.use_at(15,19);c.taps(X);c.taps(DOWN,5);c.taps(A)
            self.assertEqual(c.mem[VEN],6);self.assertEqual(c.mem[PX],15)
            c.walk(15,12);c.taps(A);self.assertEqual(c.mem[FLOW],0)
            c.walk(15,11);c.taps(A);self.assertEqual(c.mem[FLOW],16)
        saved=old.TARGETS;old.TARGETS=tuple((model,cls,prior) for (model,cls,_),(_,_,prior) in zip(TARGETS,saved))
        try:
            for name in ('test_social_housemates_and_cap','test_venue_career_and_study','test_chance_results_and_no_prison_scene','test_legacy_battery_extension_and_fallback'):
                with self.subTest(case=name):getattr(old.LifeTests(name),name)()
        finally:old.TARGETS=saved
    def test_pinned_prior_and_non_ui_assets(self):
        for (_,cls,prior),digest in zip(TARGETS,HASHES):
            r,l=cls.build();p,_=prior.build();self.assertEqual(hashlib.sha256(p).hexdigest(),digest)
            self.assertEqual(r[0x7fd5:0x7fdc],p[0x7fd5:0x7fdc]);self.assertEqual(len(r),len(p))
            masked=bytearray(r);page=m.prior.PAGE
            for off,n in ((m.MAP,2048),(m.NOTICE,512),(m.CARE,16*len(m.CARE_NAMES)),(m.prior.NOTICE_OFF+7*64,64),(m.prior.MAP_OFF+(22*32+2)*2,56)):
                masked[page+off:page+off+n]=p[page+off:page+off+n]
            self.assertEqual(masked[0x8000:],p[0x8000:]);self.assertLess(l['chapter_limits']+8,0xffc0)
            self.assertLess(m.OFFSET+38,320)
if __name__=='__main__':unittest.main()
