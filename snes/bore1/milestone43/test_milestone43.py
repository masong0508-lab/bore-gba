#!/usr/bin/env python3
"""Actual emitted-code checks for the eight native Options pages."""
import hashlib
import sys
import unittest
from pathlib import Path
import build_milestone43 as m
import test_milestone42 as oldmenu
from test_milestone41 import enter_home, atlas
from test_milestone4 import CASH, FOOD, REST, WASH, FUN
from test_m33 import X,Y,L,R,LEFT,RIGHT
from test_m35_pan import SELECT
from verify_m28 import A,B,START,UP,DOWN,FLOW,SEL,Machine,FastSA1,call
from verify_m35_saves import boot,cont,save
from render_m14_preview import draw

TARGETS=((Machine,m.Stock,m.prior.Stock),(FastSA1,m.Enhanced,m.prior.Enhanced))
FIELDS=(m.NEED,m.LIGHT,m.REPEAT,98,m.CLOCK_MODE,m.PLOT_SIZE)
BASE_HASHES=('7b6ac75c923546ec3554a74b8f263f89869f7075276e51fb4fc855b68311bd76','5c823e61492c9e0917b1512c7bf193487d43bf2e07a7d28c1a5d32b3535bfc4e')


def options(c,paused=False):
    if paused:
        c.taps(START); assert c.mem[FLOW]==10
        c.taps(DOWN,4)
    else:
        c.taps(START); assert c.mem[FLOW]==2
        c.taps(DOWN,3)
    c.taps(A); assert c.mem[FLOW]==7 and c.mem[m.PAGE]==0


def page(c,n):
    while c.mem[m.PAGE]!=n:c.taps(R)


def pick(c,n):
    while c.mem[SEL]!=n:c.taps(DOWN)


def value(c,row):return c.text(16,9+2*row,14).strip()

def verify_rows(c):
    n=c.mem[m.PAGE]; title,ids=m.PAGES[n]
    assert c.text(1,8,30).strip()==f'{n+1}/8  {title} OPTIONS'
    for row,item in enumerate(ids):
        assert c.text(3,9+2*row,13).strip()==m.OPTIONS[item][0]
    assert c.text(2,19,28).strip()==m.OPTIONS[ids[c.mem[SEL]]][3]
    assert 'SELECT RESET / B BACK' in c.text(2,27,28)


class OptionTests(unittest.TestCase):
    def test_tabs_bidirectional_help_reset_and_title_save_lock(self):
        for model,builder,_ in TARGETS:
            c=boot(model,*builder.build())
            options(c);before=bytes(c.sram)
            for n in range(8):
                self.assertEqual(c.mem[m.PAGE],n);verify_rows(c)
                c.taps(R)
            self.assertEqual(c.mem[m.PAGE],0);c.taps(L);self.assertEqual(c.mem[m.PAGE],7)
            c.taps(A);self.assertIn('START OR CONTINUE LIFE FIRST',c.text(2,24,28));self.assertEqual(bytes(c.sram),before)
            c.taps(R);self.assertEqual(value(c,0),'12 MIN')
            c.taps(LEFT);self.assertEqual(value(c,0),'PAUSED');c.taps(RIGHT);self.assertEqual(value(c,0),'12 MIN')
            c.taps(A);self.assertEqual(c.mem[92],1);c.taps(SELECT);self.assertEqual(c.mem[92],0)
            pick(c,2);c.taps(LEFT);self.assertEqual(c.mem[253],5);self.assertEqual(value(c,2),'VIOLET');c.taps(SELECT);self.assertEqual(c.mem[253],0)
            c.taps(R);pick(c,1);c.taps(A);self.assertEqual(value(c,1),'SLOW');c.taps(R);c.taps(L);self.assertEqual(c.mem[SEL],1)
            c.taps(L);self.assertEqual(c.mem[SEL],2);verify_rows(c)
            self.assertEqual(bytes(c.sram),before);c.taps(B);self.assertEqual(c.mem[FLOW],2)

    def test_saved_options_and_corrupt_extension_fallback(self):
        for model,builder,prior in TARGETS:
            legacy=enter_home(model,prior);legacy.mem[CASH]=42;save(legacy)
            rom,labels=builder.build();c=boot(model,rom,labels,bytes(legacy.sram));cont(c)
            self.assertEqual(tuple(c.mem[p] for p in FIELDS),(0,)*6)
            before=bytes(c.sram);options(c,True)
            page(c,1);pick(c,1);c.taps(LEFT) # OFF
            page(c,2);pick(c,0);c.taps(A);pick(c,3);c.taps(A) # camera 2, forced daylight
            page(c,4);c.taps(A,2) # NORMAL repeat
            page(c,5);c.taps(A) # 12h
            page(c,6);pick(c,1);c.taps(LEFT) # 10x10
            self.assertEqual(tuple(c.mem[p] for p in FIELDS),(3,1,2,1,1,7))
            self.assertEqual(bytes(c.sram),before)
            page(c,7);c.taps(A);self.assertIn('GAME AND OPTIONS SAVED',c.text(2,24,28));self.assertNotEqual(bytes(c.sram),before)
            d=boot(model,rom,labels,bytes(c.sram));cont(d)
            self.assertEqual(tuple(d.mem[p] for p in FIELDS),(3,1,2,1,1,7));self.assertEqual(d.mem[CASH],42)
            self.assertEqual(d.text(25,5,6).strip(),'08:00A')
            # Old game can still load new core and terrain without parsing the extension.
            old=boot(model,*prior.build(),bytes(c.sram));cont(old);self.assertEqual(old.mem[CASH],42)
            # Corrupt only selected optional record. Core life and room remain valid.
            corrupt=bytearray(c.sram);slot=c.mem[30];off=0x110+m.SAVE_OFFSET+slot*64
            self.assertEqual(corrupt[off],0xe3);corrupt[off+7]^=1
            d=boot(model,rom,labels,bytes(corrupt));cont(d)
            self.assertEqual(tuple(d.mem[p] for p in FIELDS),(0,0,0,1,0,0));self.assertEqual(d.mem[CASH],42)

    def test_passive_need_rates_light_clock_and_plot_are_real(self):
        for model,builder,_ in TARGETS:
            c=enter_home(model,builder)
            for mode,want in ((0,1),(1,0),(2,2),(3,0)):
                c.mem[m.NEED]=mode;c.mem[92]=0;c.mem[93]=0;c.mem[88]=60;c.mem[11]=239
                for p in (87,89,90,91):c.mem[p]=0
                call(c,'clock');self.assertEqual(c.mem[88],61)
                self.assertEqual(tuple(c.mem[p] for p in (87,89,90,91)),(want,)*4)
            c.mem[m.NEED]=1;c.mem[88]=61;c.mem[11]=239;call(c,'clock');self.assertEqual(c.mem[87],1)
            c.mem[m.NEED]=3;c.mem[FOOD]=1;c.use_at(7,10);self.assertEqual(c.mem[FOOD],8)
            for mode,want in ((1,2),(2,0),(0,0)):
                c.mem[88]=0;c.mem[m.LIGHT]=mode;c.mem[222]=255;call(c,'light_tick');self.assertEqual(c.mem[222],want)
            # Native HUD formatting, including PM and hidden clock.
            c.mem[88]=105;c.mem[m.CLOCK_MODE]=1;c.mem[251]=255;call(c,'life_clock_hud');self.assertEqual(c.text(25,5,6),'02:00P')
            c.mem[m.CLOCK_MODE]=2;c.mem[251]=255;call(c,'life_clock_hud');self.assertEqual(c.text(25,5,6).strip(),'')
            c.mem[m.CLOCK_MODE]=0;c.mem[251]=255;call(c,'life_clock_hud');self.assertEqual(c.text(26,5,5),'14:00')
            c.mem[m.PLOT_SIZE]=5;atlas(c,0);c.taps(Y)
            self.assertEqual((c.mem[371],c.mem[372]),(8,8));c.taps(L,2);c.taps(SELECT|RIGHT)
            self.assertEqual((c.mem[371],c.mem[372]),(9,8))

    def test_input_repeat_and_native_audio(self):
        for model,builder,_ in TARGETS:
            c=model(*builder.build());c.run_to_frame();c.ready(1);options(c)
            page(c,3);self.assertEqual(value(c,0),'DIPPER MAN');c.taps(A);c.ready(2);self.assertEqual(value(c,0),'TICKING BOMB')
            c.taps(LEFT);c.ready(1);c.taps(LEFT);c.ready(7)
            c.taps(LEFT);c.ready(6);c.taps(LEFT);c.ready(5);self.assertEqual(value(c,0),'VOICES ONLY');c.taps(X);self.assertEqual(c.apu_ports[2],1)
            c.taps(SELECT);c.ready(1);self.assertEqual(value(c,0),'DIPPER MAN')
            page(c,4);c.taps(LEFT);self.assertEqual(value(c,0),'FAST');page(c,0)
            c.frame(DOWN);self.assertEqual(c.mem[SEL],1)
            for _ in range(6):c.frame(DOWN)
            self.assertEqual(c.mem[SEL],2);c.frame(0)
            # Held value buttons are still edge triggered, regardless of repeat mode.
            c.taps(UP,2);self.assertEqual(c.mem[SEL],0);c.frame(RIGHT)
            for _ in range(20):c.frame(RIGHT)
            c.frame(0);self.assertEqual(c.mem[92],1)

    def test_m42_roms_reproduce_and_non_ui_banks_unchanged(self):
        for (_,builder,prior),digest in zip(TARGETS,BASE_HASHES):
            old,_=prior.build();new,l=builder.build();self.assertEqual(hashlib.sha256(old).hexdigest(),digest)
            self.assertEqual(len(old),len(new));self.assertEqual(old[0x7fd5:0x7fdc],new[0x7fd5:0x7fdc]);self.assertLess(l['chapter_limits']+8,0xffc0)
            self.assertEqual(old[0x8000:m.MAP_OFFSET],new[0x8000:m.MAP_OFFSET]);self.assertEqual(old[m.m40.PAGE_END:],new[m.m40.PAGE_END:]);self.assertEqual(sum(new)&65535,int.from_bytes(new[0x7fde:0x7fe0],'little'))

    def test_m42_menu_and_relocation_inherited(self):
        targets=oldmenu.TARGETS;oldmenu.TARGETS=tuple((a,b) for a,b,_ in TARGETS)
        try:
            for name in ('test_contextual_hints_and_fee_rejection','test_directory_back_preserves_selection_camera_and_terrain','test_help_is_reachable_and_readable_in_tilemap','test_relocation_behavior_unchanged'):
                getattr(oldmenu.MenuTests(name),name)()
        finally:oldmenu.TARGETS=targets

if __name__=='__main__':unittest.main()
