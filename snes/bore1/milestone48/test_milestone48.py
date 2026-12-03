#!/usr/bin/env python3
"""Urgency, native walk poses, and preservation on emitted 65816 code."""
import hashlib
import unittest
import build_milestone48 as m
import test_milestone47 as old
from verify_m28 import Machine, FastSA1, call

TARGETS = ((Machine, m.Stock, old.m.Stock), (FastSA1, m.Enhanced, old.m.Enhanced))
HASHES = ('db28dba5c788950f9ac7970caf7a55b61932a75af80ac14d8a736b446461a961',
          '19e070e1007ac347fc2d859fef74bf9f2811436129d3369326c2dd1ba57c025b')


class Tests(unittest.TestCase):
    def test_urgent_need_priority_and_stable_request(self):
        for model, cls, _ in TARGETS:
            c = old.setup(model, cls, 2)
            c.mem[92] = 0
            c.mem[m.base.NEED] = 2
            for needs, expected in (((3,1,3,3),2), ((2,2,2,2),1),
                                    ((8,8,2,1),4), ((4,4,4,4),0),
                                    ((8,0,0,8),2), ((2,0,0,0),2)):
                c.mem[m.hh.ROSTER:m.hh.ROSTER+4] = bytes(needs)
                c.mem[m.prior.REQUEST] = 0
                c.mem[m.hh.TURN] = 0
                call(c,'hh_quantum')
                self.assertEqual(c.mem[m.prior.REQUEST],expected,(needs,expected))
                self.assertEqual(c.mem[m.hh.ROSTER:m.hh.ROSTER+4],bytearray(max(0,v-1) for v in needs))
            c.mem[m.prior.REQUEST] = 3
            c.mem[m.hh.ROSTER:m.hh.ROSTER+4] = bytes((0,8,1,8))
            call(c,'hh_quantum')
            self.assertEqual(c.mem[m.prior.REQUEST],3)

    def test_stride_tiles_and_idle_after_care(self):
        for model, cls, _ in TARGETS:
            c = old.setup(model, cls, 2)
            p = m.prior
            self.assertEqual(c.oam[30],96)
            c.mem[92] = 0
            c.mem[m.base.NEED] = 2
            c.mem[m.hh.ROSTER] = 1
            c.mem[m.hh.TURN] = 0
            call(c,'hh_quantum')
            self.assertEqual(c.mem[p.REQUEST],1)
            seen = set()
            for _ in range(250):
                before = old.positions(c)[0]
                old.run_step(c)
                pos = old.positions(c)[0]
                if before != pos and c.mem[p.REQUEST] == 1:
                    call(c,'walk_flush')
                    x,y = p.CELLS[pos]
                    self.assertEqual(c.oam[30],96+2*((x+y)&1))
                    seen.add(c.oam[30])
                if not c.mem[p.REQUEST]: break
            self.assertEqual(seen,{96,98})
            self.assertIn(old.positions(c)[0],p.TARGETS[0])
            self.assertEqual(c.mem[m.hh.ROSTER],6)
            self.assertEqual(c.mem[p.PENDING],1)
            call(c,'walk_flush')
            self.assertEqual(c.oam[30],96)
            for _ in range(250):
                old.run_step(c)
                if old.positions(c)[0] in p.TARGETS[4]:break
            self.assertIn(old.positions(c)[0],p.TARGETS[4])
            call(c,'walk_flush')
            self.assertEqual(c.oam[30],96)

    def test_previous_hashes_and_assets(self):
        for (_,cls,prior),digest in zip(TARGETS,HASHES):
            r,l = cls.build(); p,_ = prior.build()
            self.assertEqual(hashlib.sha256(p).hexdigest(),digest)
            self.assertEqual(len(r),len(p))
            a = m.prior.PAGE+m.POSE_TILE_OFF
            self.assertFalse(any(p[a:a+256]))
            self.assertEqual(r[0x8000:a],p[0x8000:a])
            self.assertEqual(r[a+256:],p[a+256:])
            self.assertLess(l['chapter_limits']+8,0xffc0)

    def test_inherited_navigation(self):
        saved=old.TARGETS
        old.TARGETS=TARGETS
        try:
            for name in ('test_care_on_arrival_and_single_oam_update',
                         'test_crowds_and_dynamic_blockers', 'test_meal_cancel_away_and_battery'):
                with self.subTest(case=name):getattr(old.Tests(name),name)()
        finally:old.TARGETS=saved

if __name__=='__main__':unittest.main()
