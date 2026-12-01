#!/usr/bin/env python3
"""M44: deferred Options save feedback and non-destructive preference reset."""
import argparse
import hashlib
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Isolate successor-only tables and transform overrides from historical imports.
sys.path.insert(0, str(HERE.parent / 'milestone43'))
spec = importlib.util.spec_from_file_location('bore_m44_base', HERE.parent / 'milestone43/build_milestone43.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
RESET_PENDING, SAVE_NOTICE = 0x1a1, 0x1a2
PREFERENCES = (92, 98, base.NEED, base.LIGHT, base.REPEAT, base.CLOCK_MODE, base.PLOT_SIZE)
base.PAGES = base.PAGES[:-1] + (('DATA', (10, 11)),)
base.OPTIONS += (('RESET PREFS', ('A RESET',), 0, 'A TWICE / NO LIFE ERASE'),)
base.HELP_OFFSET = 0x205c00
base.NOTICE_OFFSET = 0x205f00
base.CLOCK_OFFSET = 0x206100
base.NOTICES += ('A AGAIN TO RESET PREFS', 'PREFERENCES RESET / UNSAVED')
base.VALUES = b''.join(b''.join(base.m29.words(v,16,7) for v in vs+('',)*(8-len(vs))) for _,vs,_,_ in base.OPTIONS)
base.HELPS = b''.join(base.m29.words(h,32,7) for _,_,_,h in base.OPTIONS)
base.NOTICE = b''.join(base.m29.words(h,32,7) for h in base.NOTICES)
assert all(len(t)<=28 and set(t)<=set(base.chars) for t in base.NOTICES)
original = base.transform


def transform(source, enhanced):
    source = original(source, enhanced)
    def replace(old,new):
        nonlocal source
        assert source.count(old)==1, old
        source=source.replace(old,new)
    title='BORE 1 SA1' if enhanced else 'BORE 1 ISO'
    replace(f"b'{title} M43'", f"b'{title} M44'")
    replace("L('opt_open');",f"L('opt_open');reg({RESET_PENDING},0);reg({SAVE_NOTICE},0);")
    # Long SRAM writes can consume the rest of vblank. Defer just the status
    # DMA to the next normal menu frame (after the main loop's vblank wait).
    replace("call('save_game');imm(1);jmp('opt_notice');L('opt_save_combat')",
            f"call('save_game');reg({SAVE_NOTICE},1);E(0x60);L('opt_save_combat')")
    replace("L('opt_tick');ld(EH)",f"L('opt_tick');W(0xad,{SAVE_NOTICE});R(0xf0,'opt_notice_done');reg({SAVE_NOTICE},0);imm(1);call('opt_notice');L('opt_notice_done');ld(EH)")
    replace(f"sta({base.PAGE});reg({base.KEY},0);jmp('opt_draw')",f"sta({base.PAGE});reg({RESET_PENDING},0);reg({base.KEY},0);jmp('opt_draw')")
    # STZ preserves the original direction in A and the flags.
    replace("L('opt_nav_go');sta",f"L('opt_nav_go');W(0x9c,{RESET_PENDING});sta")
    replace("call('opt_item');cmp(10);R(0xd0,'opt_adjust')", "call('opt_item');cmp(11);R(0xd0,'opt_not_reset');jmp('opt_reset_action');L('opt_not_reset');cmp(10);R(0xd0,'opt_adjust')")
    # Reset only documented settings, never life, location, layout or SRAM.
    code=f"""
    L('opt_reset_action');ld(EL);E(0x29,128);R(0xd0,'opt_reset_press');reg({RESET_PENDING},0);imm(0);jmp('opt_notice')
    L('opt_reset_press');W(0xad,{RESET_PENDING});R(0xd0,'opt_reset_confirm');reg({RESET_PENDING},1);imm(5);jmp('opt_notice')
    L('opt_reset_confirm');reg({RESET_PENDING},0);{''.join(f'reg({p},0);' for p in PREFERENCES)}nz(94);setdp(251,255);imm(6);jmp('opt_notice')
"""
    replace("    L('irq');E(0x40)",code+"    L('irq');E(0x40)")
    return source

base.transform=transform
build=base.build
m35 = base.m35
Stock, Enhanced=base.Stock, base.Enhanced

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out-dir',type=Path,required=True);args=p.parse_args();args.out_dir.mkdir(parents=True,exist_ok=True)
    for name,cls in (('stock',Stock),('sa1',Enhanced)):
        rom,l=cls.build();path=args.out_dir/f'bore1-m44-{name}.sfc';path.write_bytes(rom);print(path.name,len(rom),hashlib.sha256(rom).hexdigest(),'free bank-zero bytes',0xffc0-l['chapter_limits']-8,flush=True)
