#!/usr/bin/env python3
"""Controller and emitted-instruction regressions for life systems and cap."""
import hashlib, unittest
from pathlib import Path
import build_milestone45 as m
import build_milestone44 as old
from verify_m28 import A,B,START,UP,DOWN,FLOW,SEL,Machine,FastSA1,call
from test_m33 import Y,X,RIGHT,LEFT
from test_milestone41 import enter_home
from test_m32 import HOME,LOT,VEN,layout
from test_milestone4 import CASH,SCENE,REST,FUN,FOOD,WASH,FAMILY,DAY
from verify_m35_saves import boot,cont,save
from test_milestone40 import record
from render_m14_preview import draw
TARGETS=((Machine,m.Stock,old.Stock),(FastSA1,m.Enhanced,old.Enhanced))
OLD_HASH=('6de67b7fcf6c655e127a87043fde400ae79b3259a9c9e42179e05bd39571a1a4','1e75e94b9dcc76eb4ee80190f94c54550c854c4d73823b40eed51d2c89188d51')

def sim(c):
    c.taps(START);assert c.mem[FLOW]==10
    assert 'Y MY SIM' in c.text(2,23,28)
    c.taps(Y);assert c.mem[FLOW]==18
    assert 'MY SIM / LIFE RECORD' in c.text(2,7,28)

def venue(c,group,row):
    c.use_at(15,19);assert c.mem[FLOW]==14
    c.taps(X);assert c.mem[FLOW]==15
    c.taps(RIGHT,group);c.taps(DOWN,row);c.taps(A);assert c.mem[SCENE]==1
    c.use_at(15,11);assert c.mem[FLOW]==16

def snap(c):return tuple(c.mem[p] for p in m.FIELDS)
def slots(c):return [i for i in range(7,14) if c.oam[4*i+1]!=240]

class LifeTests(unittest.TestCase):
    def test_social_housemates_and_cap(self):
        for model,cls,prior in TARGETS:
            c=enter_home(model,cls);c.mem[92]=3
            sim(c);before=bytes(c.sram);terrain=record(c)
            c.taps(Y);self.assertEqual(c.mem[FAMILY],1)
            for i in range(3):c.taps(A)
            self.assertEqual(c.mem[m.BOND],3);self.assertEqual(c.mem[REST],5)
            c.taps(Y);self.assertEqual(c.mem[FAMILY],2);self.assertEqual(c.mem[m.BOND],0)
            c.taps(B);c.taps(B);self.assertEqual(c.mem[FLOW],0)
            self.assertEqual(slots(c),[7])
            c.mem[FAMILY]=8;call(c,'sprite');self.assertEqual(len(slots(c)),7)
            self.assertTrue(all(c.oam[i*4+1]==240 for i in range(14,128)))
            for view in range(4):
                c.mem[98]=view
                for phase in (0,32):
                    c.mem[88]=phase;call(c,'sprite')
                    xy=[(c.oam[i*4],c.oam[i*4+1]) for i in slots(c)]
                    self.assertEqual(len(xy),7);self.assertEqual(len(set(xy)),7)
                    self.assertTrue(all(max(abs(x-u),abs(y-v))>=16 for i,(x,y) in enumerate(xy) for u,v in xy[i+1:]))
            c.mem[98]=0;c.mem[FAMILY]=255;call(c,'sprite');self.assertEqual(len(slots(c)),7)
            c.mem[FAMILY]=8;c.mem[m.BOND]=99;sim(c);c.taps(Y);self.assertEqual(c.mem[FAMILY],8);self.assertEqual(c.mem[m.BOND],99)
            self.assertEqual(record(c),terrain);self.assertEqual(bytes(c.sram),before)
            c.taps(B);c.taps(B);c.use_at(15,19);c.taps(DOWN);c.taps(A)
            self.assertEqual(c.mem[LOT],1);self.assertEqual(slots(c),[])

    def test_venue_career_and_study(self):
        for model,cls,_ in TARGETS:
            c=enter_home(model,cls);c.mem[92]=3;venue(c,0,5)
            self.assertEqual(c.mem[VEN],6);self.assertIn('RISKY JOB',c.text(3,11,26))
            for i in range(1,22):
                c.mem[REST]=8;c.mem[CASH]=0;c.taps(A)
                self.assertEqual(c.mem[m.SHIFTS],i)
                self.assertEqual(c.mem[CASH],8 if i<4 else 10)
            c.mem[REST]=1;c.taps(A);self.assertEqual(c.mem[m.SHIFTS],21)
            c.taps(B);venue(c,1,5);self.assertEqual(c.mem[VEN],12)
            for j in range(1,5):
                c.mem[CASH]=20;c.mem[REST]=8;c.taps(A);self.assertEqual(c.mem[m.SKILL],j)
                call(c,'career_pay');self.assertEqual(c.a&255,10 if j<2 else 12 if j<4 else 16)
            c.taps(B);venue(c,0,5);c.mem[REST]=8;c.mem[CASH]=0;c.taps(A);self.assertEqual(c.mem[CASH],16);self.assertEqual(c.mem[m.SHIFTS],22)
            c.taps(B);c.use_at(15,19);c.taps(DOWN,6);c.taps(A)
            self.assertEqual(c.mem[VEN],22);c.use_at(15,11);c.taps(DOWN);c.taps(A);self.assertEqual(c.mem[m.BOND],1)

    def test_chance_results_and_no_prison_scene(self):
        for model,cls,_ in TARGETS:
            c=enter_home(model,cls);c.mem[92]=3;venue(c,0,5);c.taps(DOWN)
            before=bytes(c.sram);terrain=record(c);location=(c.mem[SCENE],c.mem[VEN],c.mem[HOME],c.mem[LOT])
            outcomes=set()
            # Seed sweep executes actual controller action, not a Python result function.
            for roll in (0,95,96,191,192,255):
                c.mem[m.RNG]=(((roll ^ 20 ^ ((c.mem[0x128]+1)&255))-17)*205)&255;c.mem[CASH]=50;c.mem[DAY]=20;c.mem[REST]=8;c.mem[WASH]=8;c.mem[FUN]=8
                a,d=c.mem[m.ARRESTS],c.mem[m.SERVED]
                c.taps(A);self.assertEqual(c.mem[FLOW],19);r=c.mem[m.RESULT];outcomes.add(r);self.assertEqual(r,0 if roll<96 else 1 if roll<192 else 2)
                self.assertEqual((c.mem[SCENE],c.mem[VEN],c.mem[HOME],c.mem[LOT]),location)
                self.assertEqual(c.mem[CASH],(62,44,38)[r]);self.assertEqual(c.mem[m.ARRESTS],a+(r!=0));self.assertEqual(c.mem[m.SERVED],d+3*(r==2));self.assertEqual(c.mem[DAY],20+3*(r==2))
                self.assertIn('RISK RESULT',c.text(2,7,28));self.assertEqual(record(c),terrain);self.assertEqual(bytes(c.sram),before)
                c.frame(A);c.frame(A);c.frame(0) if c.mem[FLOW]==16 else None
                if c.mem[FLOW]==19:c.taps(B)
                self.assertEqual(c.mem[FLOW],16);self.assertEqual(c.mem[VEN],6)
                if c.mem[SEL]==0:c.taps(DOWN)
            self.assertEqual(outcomes,{0,1,2})

    def test_legacy_battery_extension_and_fallback(self):
        for model,cls,prior in TARGETS:
            legacy=enter_home(model,prior);legacy.mem[CASH]=42;save(legacy)
            c=boot(model,*cls.build(),bytes(legacy.sram));cont(c);self.assertEqual(snap(c),(0,0,0,0,0,117))
            for p,v in zip(m.FIELDS,(20,5,4,2,6,99)):c.mem[p]=v
            c.mem[FAMILY]=4;save(c);battery=bytes(c.sram)
            d=boot(model,*cls.build(),battery);cont(d);self.assertEqual(snap(d),(20,5,4,2,6,99));self.assertEqual(d.mem[FAMILY],4);self.assertEqual(d.mem[CASH],42)
            # Original reader still reads core and terrain without the optional extension.
            p=boot(model,*prior.build(),battery);cont(p);self.assertEqual(p.mem[CASH],42);self.assertEqual(p.mem[FAMILY],4);self.assertEqual(record(p),record(d))
            selected=battery[0x100]&1;off=0x110+selected*64+m.SAVE_OFFSET
            damaged=bytearray(battery);damaged[off+1]^=1
            e=boot(model,*cls.build(),damaged);cont(e);self.assertEqual(snap(e),(0,0,0,0,0,117));self.assertEqual(e.mem[CASH],42);self.assertEqual(record(e),record(d))

    def test_pinned_prior_and_relocated_tables(self):
        for (_,cls,prior),digest in zip(TARGETS,OLD_HASH):
            r,l=cls.build();p,pl=prior.build();self.assertEqual(hashlib.sha256(p).hexdigest(),digest)
            for label,off in [('clock_tiles',m.CLOCK_OFF),('hint_tiles',m.HINT_OFF)]:
                n=len(m.relocated[label]);self.assertEqual(r[m.PAGE+off:m.PAGE+off+n],p[pl[label]-0x8000:pl[label]-0x8000+n])
            self.assertEqual(r[0x7fd5:0x7fdc],p[0x7fd5:0x7fdc]);self.assertEqual(len(r),len(p));self.assertLess(l['chapter_limits']+8,0xffc0)
            # Only code, two intentional menu text windows and unused page differ.
            masked=bytearray(r);masked[m.PAGE:m.PAGE+0x8000]=p[m.PAGE:m.PAGE+0x8000]
            q=m.base.m29.MAPBANK*0x8000+9*2048+(23*32+2)*2;masked[q:q+56]=p[q:q+56]
            i=14;q=m.m31.MBANKS[i]*0x8000+m.m31.MADDRS[i]-0x8000+(11*32+3)*2;masked[q:q+52]=p[q:q+52]
            self.assertEqual(masked[0x8000:],p[0x8000:])

if __name__=='__main__':unittest.main()
