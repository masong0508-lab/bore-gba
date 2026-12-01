#!/usr/bin/env python3
"""Run inherited Options tests and new save timing / reset safety checks."""
import hashlib
import unittest
import build_milestone44 as m
import test_milestone43 as old
from verify_m28 import A,B,START,UP,DOWN,FLOW,SEL,Machine,FastSA1
from test_m33 import L,R,LEFT,RIGHT,X
from test_m35_pan import SELECT
from test_milestone41 import enter_home
from verify_m35_saves import boot,cont,save
from test_m32 import HOME,LOT,layout
from test_milestone4 import CASH
from test_milestone40 import record

TARGETS=((Machine,m.Stock,old.m.Stock),(FastSA1,m.Enhanced,old.m.Enhanced))
HASHES=('f80700f9b8d2cff7870985d1f7854d2e379c9ad53c33455d576cd1e3ca8e4c75','3c59f3656e359beb558f8ef2a9a129aba9e05c0dbbe1f0e3d2f7c11886b70280')

def values(c):return tuple(c.mem[p] for p in m.PREFERENCES)
def notice(c):return c.text(2,24,28).strip()
def life(c):return (c.mem[HOME],c.mem[LOT],c.mem[CASH],c.mem[253],c.mem[0x106],layout(c),record(c),bytes(c.mem[0x600:0x680]))

class Tests(unittest.TestCase):
    def test_deferred_notice_and_cold_save(self):
        for model,cls,prior in TARGETS:
            legacy=enter_home(model,prior);legacy.mem[CASH]=42;save(legacy)
            c=boot(model,*cls.build(),bytes(legacy.sram));cont(c)
            old.options(c,True);old.page(c,1);old.pick(c,1);c.taps(LEFT)
            old.page(c,7);before=bytes(c.sram);preserved=life(c)
            # First frame writes the full save, but must not DMA a notice
            # afterwards. Next frame publishes the confirmation in vblank.
            dma=c.dma_count;c.frame(A)
            self.assertEqual(c.mem[m.SAVE_NOTICE],1)
            self.assertEqual(c.dma_count,dma)
            self.assertNotEqual(bytes(c.sram),before)
            self.assertNotIn('GAME AND OPTIONS SAVED',notice(c))
            c.frame(0);self.assertEqual(c.mem[m.SAVE_NOTICE],0)
            self.assertEqual(notice(c),'GAME AND OPTIONS SAVED')
            self.assertEqual(life(c),preserved)
            d=boot(model,*cls.build(),bytes(c.sram));cont(d)
            self.assertEqual(d.mem[m.base.NEED],3);self.assertEqual(d.mem[CASH],42)
            self.assertEqual(record(d),record(c));self.assertEqual(layout(d),layout(c))

    def test_reset_confirmation_cancel_and_held_buttons(self):
        for model,cls,_ in TARGETS:
            c=enter_home(model,cls);old.options(c,True)
            # Non-default settings, including max plot and hidden clock.
            for p,v in zip(m.PREFERENCES,(1,2,3,2,3,2,7)):c.mem[p]=v
            old.page(c,7);old.pick(c,1);before=bytes(c.sram);p=values(c);preserved=life(c)
            self.assertIn('RESET PREFS',c.text(3,11,13))
            c.frame(A)
            for _ in range(30):c.frame(A)
            c.frame(0)
            self.assertEqual(c.mem[m.RESET_PENDING],1);self.assertEqual(values(c),p)
            self.assertEqual(notice(c),'A AGAIN TO RESET PREFS')
            c.taps(UP);c.taps(DOWN);self.assertEqual(c.mem[m.RESET_PENDING],0)
            c.taps(A);c.taps(L);c.taps(R);self.assertEqual(c.mem[m.RESET_PENDING],0)
            c.taps(A);c.taps(LEFT);self.assertEqual(c.mem[m.RESET_PENDING],0)
            self.assertEqual(values(c),p)
            c.taps(A);c.taps(A)
            self.assertEqual(values(c),(0,)*7);self.assertEqual(notice(c),'PREFERENCES RESET / UNSAVED')
            self.assertEqual(life(c),preserved);self.assertEqual(bytes(c.sram),before)
            # Verify displayed defaults on a different page.
            old.page(c,1);self.assertEqual(old.value(c,0),'12 MIN');self.assertEqual(old.value(c,1),'NORMAL')
            old.page(c,7);old.pick(c,0);c.taps(A)
            d=boot(model,*cls.build(),bytes(c.sram));cont(d)
            self.assertEqual(values(d),(0,)*7);self.assertEqual(life(d),preserved)

    def test_title_reset_does_not_erase_battery(self):
        for model,cls,prior in TARGETS:
            legacy=enter_home(model,prior);save(legacy)
            c=boot(model,*cls.build(),bytes(legacy.sram));old.options(c)
            old.page(c,7);before=bytes(c.sram);c.taps(A)
            self.assertEqual(notice(c),'START OR CONTINUE LIFE FIRST')
            old.pick(c,1);c.taps(A);c.taps(B)
            self.assertEqual(c.mem[FLOW],2)
            # Re-enter Options, the confirmation must not survive.
            # Back returns to title menu with row selection reset.
            for _ in range(8):
                if c.mem[SEL]==3:break
                c.taps(DOWN)
            c.taps(A);self.assertEqual(c.mem[FLOW],7);old.page(c,7);old.pick(c,1)
            c.taps(A);self.assertEqual(notice(c),'A AGAIN TO RESET PREFS');c.taps(A)
            self.assertEqual(bytes(c.sram),before)

    def test_m43_reproduction_and_asset_preservation(self):
        for (_,cls,prior),digest in zip(TARGETS,HASHES):
            prev,_=prior.build();rom,labels=cls.build()
            self.assertEqual(hashlib.sha256(prev).hexdigest(),digest)
            self.assertEqual(len(rom),len(prev));self.assertEqual(rom[0x7fd5:0x7fdc],prev[0x7fd5:0x7fdc])
            self.assertEqual(rom[0x8000:m.base.MAP_OFFSET],prev[0x8000:m.base.MAP_OFFSET]);self.assertEqual(rom[m.base.m40.PAGE_END:],prev[m.base.m40.PAGE_END:])
            self.assertLess(labels['chapter_limits']+8,0xffc0)

    def test_inherited_m43_options(self):
        saved=old.TARGETS;old.TARGETS=tuple((model,cls,prior) for (model,cls,_),(_,_,prior) in zip(TARGETS,saved))
        try:
            for name in ('test_tabs_bidirectional_help_reset_and_title_save_lock','test_saved_options_and_corrupt_extension_fallback','test_passive_need_rates_light_clock_and_plot_are_real','test_input_repeat_and_native_audio','test_m42_menu_and_relocation_inherited'):
                with self.subTest(case=name):getattr(old.OptionTests(name),name)()
        finally:old.TARGETS=saved

if __name__=='__main__':unittest.main()
