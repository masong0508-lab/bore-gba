#!/usr/bin/env python3
"""Exercise graphical Options on actual native instructions, including old settings."""
import hashlib, os, unittest
from pathlib import Path
import build_milestone52 as m
import build_milestone51 as baseline
from test_milestone43 import options,page,pick,value,verify_rows
from verify_m28 import Machine,FastSA1,A,B,UP,DOWN,START,FLOW,SEL
from test_m33 import L,R,LEFT,RIGHT
from test_m35_pan import SELECT
from test_milestone41 import enter_home
from verify_m35_saves import boot,cont,save
from render_m14_preview import draw
TARGETS=((Machine,m.Stock),(FastSA1,m.Enhanced))
HASHES=('51822b6393c6bec6dbf3f7614cdb0b3c8b57d5379ea19d308a0f9557781429e1','7ee845a5275aaa8c4e6947cd0b8b647e4924e322f6972ee30a489a1648b928ec')
OUT=Path(os.environ.get('BORE_M52_PREVIEW_DIR','build/m52-previews'))

def bar(c,row):return tuple(c.vram[(10+2*row)*32+16:(10+2*row)*32+30])
def focus(c,row):return c.vram[(9+2*row)*32+3]>>10&7
def glyphs(c):return tuple(c.vram[0x2000:0x2000+m.FONT_BYTES//2])

class Tests(unittest.TestCase):
    def test_graphical_tabs_controls_and_exit(self):
        OUT.mkdir(parents=True,exist_ok=True)
        for model,cls in TARGETS:
            r,l=cls.build();c=boot(model,r,l);c.taps(START)
            font=glyphs(c);pal=bytes(c.cgram[128:256]);battery=bytes(c.sram)
            c.taps(DOWN,3);c.taps(A);self.assertEqual(c.mem[FLOW],7)
            self.assertNotEqual(glyphs(c),font);self.assertEqual(bytes(c.cgram[128:256]),m.PAL)
            for p in range(8):
                page(c,p);verify_rows(c);self.assertEqual(c.mem[m.base.PAGE],p)
                self.assertEqual(focus(c,0),5)
                draw(c,OUT/f'{model.__name__}-{p}.png')
                if len(m.base.PAGES[p][1])>1:
                    c.taps(DOWN);self.assertEqual(c.mem[SEL],1);self.assertEqual((focus(c,0),focus(c,1)),(4,5))
                    c.taps(R);c.taps(L);self.assertEqual(c.mem[SEL],1);self.assertEqual(focus(c,1),5);c.taps(UP)
            page(c,0);before=bar(c,0);self.assertEqual(value(c,0),'12 MIN');c.taps(RIGHT)
            self.assertEqual(value(c,0),'24 MIN');self.assertNotEqual(bar(c,0),before);self.assertEqual(c.mem[92],1)
            c.taps(LEFT);self.assertEqual(bar(c,0),before);c.taps(SELECT);self.assertEqual(value(c,0),'12 MIN')
            c.taps(DOWN);c.taps(RIGHT);self.assertEqual(value(c,1),'VIEW 2');draw(c,OUT/f'{model.__name__}-selection.png')
            page(c,7);pick(c,0);c.taps(A);self.assertIn('START OR CONTINUE LIFE FIRST',c.text(2,24,28));self.assertEqual(bytes(c.sram),battery)
            c.taps(B);self.assertEqual(c.mem[FLOW],2);self.assertEqual(glyphs(c),font);self.assertEqual(bytes(c.cgram[128:256]),pal)
            draw(c,OUT/f'{model.__name__}-back.png')
    def test_pause_save_reset_and_old_reader(self):
        for model,cls in TARGETS:
            legacy=enter_home(model,baseline.Stock if model is Machine else baseline.Enhanced);legacy.mem[23]=42;save(legacy)
            c=boot(model,*cls.build(),bytes(legacy.sram));cont(c);options(c,True);page(c,1);pick(c,1);c.taps(RIGHT);self.assertEqual(c.mem[m.base.NEED],1)
            page(c,7);pick(c,0);c.taps(A);self.assertIn('GAME AND OPTIONS SAVED',c.text(2,24,28))
            d=boot(model,*cls.build(),bytes(c.sram));cont(d);self.assertEqual((d.mem[23],d.mem[m.base.NEED]),(42,1))
            old=boot(model,*(baseline.Stock if model is Machine else baseline.Enhanced).build(),bytes(c.sram));cont(old);self.assertEqual((old.mem[23],old.mem[m.base.NEED]),(42,1))
            options(d,True);page(d,7);pick(d,1);battery=bytes(d.sram);d.taps(A);self.assertIn('A AGAIN TO RESET PREFS',d.text(2,24,28));d.taps(A);self.assertEqual(d.mem[m.base.NEED],0);self.assertEqual(bytes(d.sram),battery)
            d.taps(B);d.taps(B);self.assertEqual(d.mem[FLOW],0);self.assertEqual(d.mem[23],42)
    def test_prior_roms_and_exact_asset_boundaries(self):
        for i,(_,cls) in enumerate(TARGETS):
            r,l=cls.build();old,_=(baseline.Stock if i==0 else baseline.Enhanced).build();self.assertEqual(hashlib.sha256(old).hexdigest(),HASHES[i]);self.assertEqual(len(old),len(r))
            masked=bytearray(r);masked[m.PAGE:m.PAGE+0x8000]=old[m.PAGE:m.PAGE+0x8000]
            for a,n in ((m.base.MAP_OFFSET,8*2048),(m.base.VALUE_OFFSET,len(m.base.OPTIONS)*8*32)):masked[a:a+n]=old[a:a+n]
            self.assertNotEqual(r[m.PAGE:m.PAGE+0x8000],old[m.PAGE:m.PAGE+0x8000])
            self.assertEqual(masked[0x8000:],old[0x8000:]);self.assertLess(l['chapter_limits']+8,0xffc0)
            out=Path(os.environ.get('BORE_M52_ROM_DIR','build/m52'));out.mkdir(parents=True,exist_ok=True)
            name='stock' if i==0 else 'sa1';(out/f'bore1-m52-{name}.sfc').write_bytes(r)
            print(name,hashlib.sha256(r).hexdigest(),0xffc0-l['chapter_limits']-8,flush=True)

if __name__=='__main__':unittest.main()
