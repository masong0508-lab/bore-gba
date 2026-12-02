#!/usr/bin/env python3
"""Actual emitted-code tests for path choices, care and save compatibility."""
import hashlib, unittest
import build_milestone47 as m
import test_milestone46 as old
from verify_m28 import A,B,START,UP,DOWN,FLOW,Machine,FastSA1,call
from test_m33 import X,Y
from test_milestone4 import FAMILY,CASH,SCENE,PX,PY
from test_milestone41 import enter_home
from verify_m35_saves import boot,cont,save
from test_milestone40 import record

TARGETS=((Machine,m.Stock,old.m.Stock),(FastSA1,m.Enhanced,old.m.Enhanced))
HASHES=('2615ce4b369d1f9ba97c6d10590c2888bdac02852955dd501557b74309b18a63','75c6c6c789bdc4d5b74cfdc1cba82c60590587146cce6b4adedf2f2333d06b8e')
def positions(c):return tuple(c.mem[m.POS:m.POS+7])
def requests(c):return tuple(c.mem[m.REQUEST:m.REQUEST+7])
def setup(model,cls,n=8):
    c=enter_home(model,cls);c.mem[92]=3;c.mem[FAMILY]=n;call(c,'sprite');return c

def run_step(c):
    call(c,'walk_flush');c.mem[296]&=254;oldpos=positions(c);call(c,'walk_step');newpos=positions(c)
    assert sum(a!=b for a,b in zip(oldpos,newpos))<=1
    active=[v for v in newpos[:min(7,c.mem[FAMILY]-1)] if v!=255]
    assert len(active)==len(set(active)) and all(v in m.INDEX.values() for v in active)
    for a,b in zip(oldpos,newpos):
        if a!=b and a!=255:assert b in m.neighbors(a),(a,b)
    return newpos

class Tests(unittest.TestCase):
    def test_route_tables_exhaustive(self):
        data=m.tables()
        for goal,targets in enumerate(m.TARGETS):
            for node in m.INDEX.values():
                cur=node;seen=set()
                while cur not in targets:
                    self.assertNotIn(cur,seen);seen.add(cur)
                    off=m.ROUTE_OFF+goal*1024+cur*4
                    nxt=data[off];self.assertIn(nxt,m.neighbors(cur));cur=nxt
                self.assertEqual(data[m.ROUTE_OFF+goal*1024+cur*4],m.ARRIVED)

    def test_care_on_arrival_and_single_oam_update(self):
        for model,cls,_ in TARGETS:
            c=setup(model,cls,2);start=positions(c)[0];c.mem[92]=0;c.mem[m.base.NEED]=2
            c.mem[m.prior.ROSTER:m.prior.ROSTER+4]=bytes((2,8,8,8));c.mem[m.prior.TURN]=0
            before=bytes(c.sram);land=record(c);call(c,'hh_quantum')
            self.assertEqual((requests(c)[0],c.mem[m.prior.ROSTER],c.mem[m.prior.LAST_CARE]),(1,1,0))
            old.open_roster(c);self.assertEqual(c.text(20,18,8).strip(),'MEAL');c.taps(B);c.taps(B);c.taps(B)
            # The path step performs no OAM writes; the following flush writes four.
            writes=[];wa=c.wa
            def trace(p,v):
                if p==0x2104:writes.append(v)
                wa(p,v)
            c.wa=trace;c.mem[m.CURSOR]=0;c.mem[296]&=254;call(c,'walk_step')
            self.assertNotEqual(positions(c)[0],start);self.assertEqual(writes,[])
            self.assertEqual(c.mem[m.PENDING],1);call(c,'walk_flush');self.assertEqual(len(writes),4);self.assertEqual(c.mem[m.PENDING],0)
            c.wa=wa
            for _ in range(250):
                pos=run_step(c)[0]
                if requests(c)[0]==0:break
                self.assertEqual(c.mem[m.prior.ROSTER],1)
            self.assertIn(pos,m.TARGETS[0]);self.assertEqual(c.mem[m.prior.ROSTER],6);self.assertEqual(c.mem[m.prior.LAST_CARE],1)
            self.assertEqual(record(c),land);self.assertEqual(bytes(c.sram),before)
            # Projection follows all four cameras exactly, without a new geometry pass.
            for view in range(4):
                c.mem[98]=view;call(c,'sprite');p=m.PAGE+m.POSE_OFF+view*512+pos*2
                self.assertEqual(bytes(c.oam[28:30]),bytes(c.rom[p:p+2]))

    def test_crowds_and_dynamic_blockers(self):
        for model,cls,_ in TARGETS:
            c=setup(model,cls);c.mem[92]=0;c.mem[m.base.NEED]=2
            for req in ((1,2,3,4,1,2,3),(1,)*7,(4,)*7):
                c.mem[m.REQUEST:m.REQUEST+7]=bytes(req)
                for i,r in enumerate(req):c.mem[m.prior.ROSTER+i*5+r-1]=1
                for i in range(650):
                    run_step(c)
                    if not any(requests(c)):break
                self.assertFalse(any(requests(c)),(req,positions(c)))
                self.assertTrue(all(c.mem[m.prior.ROSTER+5*j+r-1]>=6 for j,r in enumerate(req)))
            # Place the player, sofa and table on candidate cells. No actor may
            # enter one of these cells, even if it is the best route choice.
            c.mem[m.CURSOR]=0;c.mem[m.REQUEST]=1
            n=positions(c)[0];candidates=m.neighbors(n);blocked=[k for k in candidates if k not in positions(c)]
            for (x,y),p in zip(((PX,PY),(112,113),(114,115)),blocked):c.mem[x],c.mem[y]=m.CELLS[p]
            result=run_step(c)[0];self.assertTrue(result==n or result not in blocked[:3]);self.assertEqual(len(set(positions(c))),7)
            # Paused time, disabled needs, and off-home scenes do not move.
            for address,value in ((92,3),(m.base.NEED,3),(SCENE,1)):
                original=c.mem[address];c.mem[address]=value;p=positions(c);q=requests(c);run_step(c);self.assertEqual(positions(c),p);self.assertEqual(requests(c),q);c.mem[address]=original

    def test_meal_cancel_away_and_battery(self):
        for model,cls,prior in TARGETS:
            c=setup(model,cls,2);c.mem[m.prior.ROSTER]=1;c.mem[m.REQUEST]=1;old.open_roster(c);cash=c.mem[CASH];c.taps(X)
            self.assertEqual((requests(c)[0],c.mem[m.prior.ROSTER],c.mem[CASH]),(0,8,cash-1));self.assertEqual(c.text(20,18,8).strip(),'NONE')
            c.taps(B);c.taps(B);c.taps(B)
            c.mem[SCENE]=1;c.mem[m.base.NEED]=2;c.mem[m.prior.TURN]=0;c.mem[m.prior.ROSTER]=2;call(c,'hh_quantum');self.assertEqual(c.mem[m.prior.ROSTER],6)
            c.mem[SCENE]=0;c.mem[92]=3;c.mem[m.prior.ROSTER+4]=5;c.mem[m.REQUEST]=2;expected=old.roster(c);save(c)
            d=boot(model,*cls.build(),bytes(c.sram));cont(d);self.assertEqual(old.roster(d),expected);self.assertFalse(any(requests(d)));self.assertEqual(record(c),record(d))
            legacy=boot(model,*prior.build(),bytes(c.sram));cont(legacy);self.assertEqual(old.roster(legacy),expected);self.assertEqual(record(legacy),record(d))
    def test_inherited_social_and_migration(self):
        # Reuse unchanged M46 social, migration and M45 game/justice regressions.
        saved=old.TARGETS;old.TARGETS=TARGETS
        try:
            for name in ('test_individual_social_meal_and_navigation','test_save_migration_both_slots_and_corruption','test_real_controller_counter_and_preserved_m45'):
                with self.subTest(case=name):
                    print("Inherited",name,flush=True);getattr(old.Tests(name),name)()
        finally:old.TARGETS=saved

    def test_exact_previous_rom_and_asset_preservation(self):
        for (_,cls,prior),digest in zip(TARGETS,HASHES):
            r,l=cls.build();p,pl=prior.build();self.assertEqual(hashlib.sha256(p).hexdigest(),digest)
            for key,off,n in (('goals16',0,640),('campaigns16',640,512)):
                self.assertEqual(r[m.PAGE+off:m.PAGE+off+n],p[pl[key]-0x8000:pl[key]-0x8000+n])
            self.assertEqual(r[0x7fd5:0x7fdc],p[0x7fd5:0x7fdc]);self.assertEqual(len(r),len(p));self.assertLess(l['chapter_limits']+8,0xffc0)
            self.assertFalse(any(p[m.PAGE:m.PAGE+0x8000]))
            masked=bytearray(r);masked[m.PAGE:m.PAGE+0x8000]=p[m.PAGE:m.PAGE+0x8000]
            a=m.life.PAGE+m.prior.MAP+(18*32+2)*2;masked[a:a+56]=p[a:a+56]
            self.assertEqual(masked[0x8000:],p[0x8000:])
if __name__=='__main__':unittest.main()
