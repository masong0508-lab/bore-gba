#!/usr/bin/env python3
"""M50: direct neighbor interaction and population-aware walking cadence."""
import argparse
import functools
import hashlib
import importlib.util
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'milestone49'))
spec = importlib.util.spec_from_file_location('m50_m49', HERE.parent / 'milestone49/build_milestone49.py')
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
original = prior.transform
walk, hh, life, base = prior.walk, prior.hh, prior.life, prior.base
m35 = prior.m35


def transform(source, enhanced):
    s = original(source, enhanced)

    def replace(old, new):
        nonlocal s
        assert s.count(old) == 1, (old, s.count(old))
        s = s.replace(old, new)

    title = 'BORE 1 SA1' if enhanced else 'BORE 1 ISO'
    replace(f"b'{title} M49'", f"b'{title} M50'")
    far = (base.m40.table_bank(enhanced)+2)<<16 | 0x8000
    # Fixture and door actions keep priority. Only the existing unused-action
    # fallback in the home can open an adjacent companion's detail screen.
    replace("L('live_no_use');status(24);E(0x60)", "L('live_no_use');jmp('neighbor_action')")
    # SEL is cleared by flow_show and otherwise unused by flow 20. Set it
    # only after opening directly from play; My Sim retains its normal Back.
    replace("L('hh_tick');ld(EH);E(0x29,0x90);R(0xf0,'hh_select');imm(18);jmp('flow_show')",
            "L('hh_tick');ld(EH);E(0x29,0x90);R(0xf0,'hh_select');jmp('neighbor_back')")
    # At most one actor per eligible frame. Keep a three-turn minimum so a
    # solitary companion does not walk seven times faster than a full house.
    replace(f"W(0xad,{walk.CURSOR});sta({walk.WHO});E(0x1a);cmp(7);R(0x90,'walk_cursor_ok');imm(0);L('walk_cursor_ok');sta({walk.CURSOR})",
            f"W(0xad,{hh.LIMIT});cmp(3);R(0xb0,'walk_span_ready');imm(3);L('walk_span_ready');st(TMP);W(0xad,{walk.CURSOR});E(0xc5,TMP);R(0x90,'walk_span_valid');imm(0);L('walk_span_valid');sta({walk.WHO});E(0x1a,0xc5,TMP);R(0x90,'walk_cursor_ok');imm(0);L('walk_cursor_ok');sta({walk.CURSOR})")
    code = f"""
    L('neighbor_action');call('life_home_check');R(0xb0,'neighbor_none');call('hh_limit');R(0xf0,'neighbor_none');reg({walk.WHO},0)
    L('neighbor_scan');W(0xad,{walk.WHO});call('walk_x');W(0xbd,{walk.POS});cmp({len(walk.CELLS)});R(0xb0,'neighbor_next');call('walk_x');a.long(0xbf,{far+walk.X_OFF});st(84);a.long(0xbf,{far+walk.Y_OFF});st(85);call('near_action');R(0xb0,'neighbor_next');W(0xad,{walk.WHO});sta({hh.SELECTED});imm(20);call('flow_show');reg(289,1);E(0x60)
    L('neighbor_next');W(0xad,{hh.LIMIT});st(TMP);W(0xad,{walk.WHO});E(0x1a);sta({walk.WHO});E(0xc5,TMP);R(0x90,'neighbor_scan');L('neighbor_none');status(24);E(0x60)
    L('neighbor_back');W(0xad,289);R(0xf0,'neighbor_sim_back');jmp('flow_resume');L('neighbor_sim_back');imm(18);jmp('flow_show')
"""
    replace("    L('irq');E(0x40)", code + "    L('irq');E(0x40)")
    return s


@functools.lru_cache(maxsize=2)
def build(enhanced):
    prior.transform = transform
    try:
        rom, labels = prior.build(enhanced)
    finally:
        prior.transform = original
    rom, labels = bytearray(rom), dict(labels)
    assert labels['chapter_limits']+8 < 0xffc0
    return rom, labels


class Stock:
    @staticmethod
    def build(): return build(False)


class Enhanced:
    @staticmethod
    def build(): return build(True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out-dir', type=Path, required=True)
    args = p.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for name, cls in [('stock', Stock), ('sa1', Enhanced)]:
        rom, labels = cls.build()
        (args.out_dir / f'bore1-m50-{name}.sfc').write_bytes(rom)
        print(name, len(rom), hashlib.sha256(rom).hexdigest(), 0xffc0-labels['chapter_limits']-8, flush=True)
