#!/usr/bin/env python3
"""Direct interaction, cadence and preservation on emitted native code."""
import hashlib
import unittest
import build_milestone50 as m
import test_milestone49 as old
from verify_m28 import Machine, FastSA1, call, A, B, START, FLOW, SEL
from test_milestone4 import PX, PY, FAMILY, FOOD, REST, SCENE
from test_m32 import LOT, HOME
from test_m33 import X,Y
from test_milestone40 import record

TARGETS=((Machine,m.Stock,old.m.Stock),(FastSA1,m.Enhanced,old.m.Enhanced))
HASHES=('dad3b131fcc671328b20772a19cb7a2abefc81655c88fa334e0ff85799902c4e','c7d58344dde7ac7f27978704c539a3fd2361c1da45070b2e2fa3a6739dfa92f1')

class Tests(unittest.TestCase):
    def test_walk_to_companion_and_direct_return(self):
        for model,cls,_ in TARGETS:
            c=old.setup(model,cls,2)
            self.assertEqual(m.walk.CELLS[old.positions(c)[0]],(13,11))
            c.walk(14,11)
            self.assertEqual((c.mem[PX],c.mem[PY]),(14,11))
            saved=bytes(c.sram);land=record(c);needs=old.needs(c);rest=c.mem[REST]
            c.taps(A)
            self.assertEqual((c.mem[FLOW],c.mem[SEL],c.mem[m.hh.SELECTED]),(20,1,0))
            self.assertIn('HOUSEHOLD / INDIVIDUAL NEEDS',c.text(2,7,28))
            c.taps(A)
            self.assertEqual(c.mem[m.hh.ROSTER+4],needs[4]+1)
            self.assertEqual(c.mem[REST],rest-1)
            self.assertEqual(old.needs(c)[5:],needs[5:])
            c.taps(B);self.assertEqual(c.mem[FLOW],0)
            self.assertEqual((c.mem[PX],c.mem[PY]),(14,11))
            self.assertEqual(record(c),land);self.assertEqual(bytes(c.sram),saved)
            c.taps(START);c.taps(Y);c.taps(X)
            self.assertEqual((c.mem[FLOW],c.mem[SEL]),(20,0))
            c.taps(B);self.assertEqual(c.mem[FLOW],18)
            c.taps(B);c.taps(B);self.assertEqual(c.mem[FLOW],0)
            c.taps(A);self.assertEqual(c.mem[FLOW],20)
            c.taps(START);self.assertEqual(c.mem[FLOW],0)

    def test_fixture_priority_and_resident_selection(self):
        for model,cls,_ in TARGETS:
            c=old.setup(model,cls,4)
            c.mem[m.walk.POS:m.walk.POS+3]=bytes(m.walk.INDEX[p] for p in ((17,12),(19,12),(18,13)))
            c.mem[PX],c.mem[PY]=18,12
            c.taps(A);self.assertEqual((c.mem[FLOW],c.mem[m.hh.SELECTED]),(20,0));c.taps(B)
            c.mem[PX],c.mem[PY]=19,13;c.mem[m.walk.POS+2]=m.walk.INDEX[(22,15)]
            c.taps(A);self.assertEqual((c.mem[FLOW],c.mem[m.hh.SELECTED]),(20,1));c.taps(B)
            c.mem[m.walk.POS]=m.walk.INDEX[(8,10)]
            c.mem[PX],c.mem[PY]=7,10;c.mem[FOOD]=1
            c.taps(A);self.assertEqual(c.mem[FOOD],8);self.assertEqual(c.mem[FLOW],0)
            c.mem[PX],c.mem[PY]=18,12;c.mem[LOT]=1
            call(c,'neighbor_action');self.assertEqual(c.mem[FLOW],0)
            c.mem[LOT]=c.mem[HOME];c.mem[SCENE]=1
            call(c,'neighbor_action');self.assertEqual(c.mem[FLOW],0)
            c.mem[SCENE]=0;c.mem[FAMILY]=1
            call(c,'neighbor_action');self.assertEqual(c.mem[FLOW],0)

    def test_adaptive_cadence(self):
        for model,cls,_ in TARGETS:
            for n in range(2,9):
                c=old.setup(model,cls,n);c.mem[92]=0;c.mem[m.base.NEED]=2;c.mem[296]&=254
                span=max(3,n-1);c.mem[m.walk.CURSOR]=255
                p=old.positions(c);visits=[]
                for j in range(span*2):
                    call(c,'walk_step');visits.append(c.mem[m.walk.WHO])
                    self.assertEqual(c.mem[m.walk.CURSOR],(j+1)%span)
                    self.assertEqual(old.positions(c),p);self.assertEqual(c.mem[m.walk.PENDING],0)
                self.assertEqual(visits,list(range(span))*2)
            c.mem[FAMILY]=2;c.mem[m.walk.CURSOR]=6
            call(c,'walk_step');self.assertEqual((c.mem[m.walk.WHO],c.mem[m.walk.CURSOR]),(0,1))

    def test_prior_hashes_and_unchanged_assets(self):
        for (_,cls,prior),digest in zip(TARGETS,HASHES):
            p,_=prior.build();r,l=cls.build()
            self.assertEqual(hashlib.sha256(p).hexdigest(),digest)
            self.assertEqual(len(p),len(r));self.assertEqual(r[0x8000:],p[0x8000:])
            self.assertEqual(r[0x7fd5:0x7fdc],p[0x7fd5:0x7fdc])
            self.assertLess(l['chapter_limits']+8,0xffc0)

    def test_inherited_collision_and_movement(self):
        saved=old.TARGETS;old.TARGETS=TARGETS
        try:
            for name in ('test_collision_queries_exhaustive','test_real_move_and_furniture_accept_paths',
                         'test_departure_clears_transient_routes_only','test_inherited_m48'):
                with self.subTest(case=name):getattr(old.Tests(name),name)()
        finally:old.TARGETS=saved

if __name__=='__main__':unittest.main()
