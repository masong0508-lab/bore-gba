#!/usr/bin/env python3
"""Reciprocal occupancy, travel reset, and idle-routing work tests."""
import hashlib
import unittest
import build_milestone49 as m
import test_milestone48 as old
from verify_m28 import Machine, FastSA1, call
from test_milestone4 import PX, PY, SCENE, FAMILY
from test_m32 import HOME, LOT
from test_milestone40 import record
from verify_m35_saves import boot, cont, save

TARGETS=((Machine,m.Stock,old.m.Stock),(FastSA1,m.Enhanced,old.m.Enhanced))
HASHES=('fa4385f3df70f92709fc0a4df8c66821d7085778dd4e26a208a26b99748a1cb6',
        '59737a8c6698fbe90398a83b3fa091ce6b25d34a454aeeaa708fd50ce3a511c9')

def positions(c):return tuple(c.mem[m.walk.POS:m.walk.POS+7])
def needs(c):return bytes(c.mem[m.hh.ROSTER:m.hh.ROSTER+m.hh.SIZE])
def setup(model,cls,n=8):
    return old.old.setup(model,cls,n)

class Tests(unittest.TestCase):
    def test_collision_queries_exhaustive(self):
        for model,cls,_ in TARGETS:
            c=setup(model,cls)
            resident=set(positions(c)); self.assertEqual(len(resident),7)
            before=needs(c); battery=bytes(c.sram); land=record(c)
            for y in range(8,21):
                for x in range(4,29):
                    c.mem[PX]=x;c.mem[PY]=y
                    call(c,'player_people_block')
                    self.assertEqual(bool(c.c),m.walk.INDEX.get((x,y)) in resident,(x,y))
            self.assertEqual(needs(c),before);self.assertEqual(bytes(c.sram),battery);self.assertEqual(record(c),land)
            c.mem[FAMILY]=2
            x,y=m.walk.CELLS[positions(c)[1]];c.mem[PX]=x;c.mem[PY]=y
            call(c,'player_people_block'); self.assertFalse(c.c)
            c.mem[FAMILY]=8;x,y=m.walk.CELLS[positions(c)[0]];c.mem[PX]=x;c.mem[PY]=y
            c.mem[LOT]=1;call(c,'player_people_block');self.assertFalse(c.c)
            c.mem[LOT]=c.mem[HOME];c.mem[SCENE]=1;call(c,'player_people_block');self.assertFalse(c.c)

    def test_real_move_and_furniture_accept_paths(self):
        for model,cls,_ in TARGETS:
            c=setup(model,cls,2)
            n=positions(c)[0];x,y=m.walk.CELLS[n]
            c.mem[26]=x+1;c.mem[27]=y;c.mem[PX]=x;c.mem[PY]=y;c.mem[25]=0
            call(c,'move_accept');self.assertEqual((c.mem[PX],c.mem[PY]),(x+1,y));self.assertEqual(c.mem[25],0)
            c.mem[PX]=x;c.mem[PY]=y+1;call(c,'move_accept');self.assertNotEqual(c.mem[25],0)
            c.mem[PX]=15;c.mem[PY]=15
            before=bytes(c.mem[112:116]);c.mem[111]=0;c.mem[133]=x;c.mem[134]=y
            call(c,'edit_validate');self.assertEqual(bytes(c.mem[112:116]),before)
            c.mem[133]=x+1;c.mem[134]=y
            call(c,'edit_validate');self.assertEqual(tuple(c.mem[112:114]),(x+1,y))
            self.assertEqual(positions(c)[0],n)

    def test_idle_route_fast_path(self):
        for model,cls,prior in TARGETS:
            vals=[]
            for builder in (prior,cls):
                c=setup(model,builder); c.mem[92]=0;c.mem[m.base.NEED]=2;c.mem[296]&=254
                p=positions(c); self.assertTrue(all(n in m.walk.TARGETS[4+i] for i,n in enumerate(p)))
                start=c.instructions;reads=[];reader=c.ra_long
                bank=m.base.m40.table_bank(model is FastSA1)+2
                lo=(bank<<16)|0x8000|m.walk.ROUTE_OFF;hi=lo+11*1024
                def trace(addr):
                    if lo<=addr<hi: reads.append(addr)
                    return reader(addr)
                c.ra_long=trace
                for _ in range(70):call(c,'walk_step')
                c.ra_long=reader
                vals.append((c.instructions-start,len(reads)))
                self.assertEqual(positions(c),p);self.assertEqual(c.mem[m.walk.PENDING],0)
            self.assertEqual(vals[0][1],70);self.assertEqual(vals[1][1],0)
            self.assertLess(vals[1][0],vals[0][0]);print(model.__name__,'idle work',vals,flush=True)

    def test_departure_clears_transient_routes_only(self):
        for model,cls,prior in TARGETS:
            c=setup(model,cls);p=positions(c);c.mem[m.walk.REQUEST]=1;c.mem[m.walk.PREVIOUS]=p[1];c.mem[m.walk.PENDING]=1
            c.mem[m.hh.ROSTER]=2;c.mem[m.hh.ROSTER+4]=5
            saved=needs(c);land=record(c);battery=bytes(c.sram)
            c.mem[SCENE]=1;call(c,'sprite')
            self.assertEqual(positions(c),(255,)*7);self.assertEqual(bytes(c.mem[m.walk.REQUEST:m.walk.REQUEST+7]),b'\0'*7)
            self.assertEqual(c.mem[m.walk.PENDING],0);self.assertEqual(needs(c),saved)
            self.assertTrue(all(c.oam[4*i+1]==240 for i in range(7,14)))
            c.mem[SCENE]=0;c.mem[PX],c.mem[PY]=m.walk.CELLS[p[0]]
            call(c,'sprite');self.assertNotIn(p[0],positions(c));self.assertEqual(len(set(positions(c))),7)
            self.assertEqual(record(c),land);self.assertEqual(bytes(c.sram),battery)
            save(c);d=boot(model,*prior.build(),bytes(c.sram));cont(d)
            self.assertEqual(needs(d),saved);self.assertEqual(record(d),land)

    def test_prior_hashes_and_assets(self):
        for (_,cls,prior),digest in zip(TARGETS,HASHES):
            r,l=cls.build();p,_=prior.build();self.assertEqual(hashlib.sha256(p).hexdigest(),digest)
            off=m.walk.PAGE+m.ROW_OFF
            self.assertEqual(r[0x8000:off],p[0x8000:off]);self.assertEqual(r[off+len(m.ROWS):],p[off+len(m.ROWS):]);self.assertFalse(any(p[off:off+len(m.ROWS)]))
            self.assertEqual(r[off:off+len(m.ROWS)],m.ROWS);self.assertEqual(len(r),len(p));self.assertLess(l['chapter_limits']+8,0xffc0)

    def test_inherited_m48(self):
        saved=old.TARGETS;old.TARGETS=TARGETS
        try:
            for name in ('test_urgent_need_priority_and_stable_request','test_stride_tiles_and_idle_after_care','test_inherited_navigation'):
                with self.subTest(case=name):getattr(old.Tests(name),name)()
        finally:old.TARGETS=saved

if __name__=='__main__':unittest.main()
