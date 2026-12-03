#!/usr/bin/env python3
"""M49: reciprocal household collision, clean travel and idle routing fast path."""
import argparse
import functools
import hashlib
import importlib.util
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'milestone48'))
spec = importlib.util.spec_from_file_location('m49_m48', HERE.parent / 'milestone48/build_milestone48.py')
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
original = prior.transform
walk, hh, life, base = prior.prior, prior.hh, prior.life, prior.base
m35 = prior.m35
ROW_OFF = 0x4400
ROWS = bytes(22*y for y in range(10))


def transform(source, enhanced):
    s = original(source, enhanced)

    def replace(old, new):
        nonlocal s
        assert s.count(old) == 1, (old, s.count(old))
        s = s.replace(old, new)

    title = 'BORE 1 SA1' if enhanced else 'BORE 1 ISO'
    replace(f"b'{title} M48'", f"b'{title} M49'")
    bank = base.m40.table_bank(enhanced) + 2
    far = bank << 16 | 0x8000
    # Only the owned home has resident actors. Player and furniture use
    # the same exact occupied-node rule as the companion path scheduler.
    replace("L('home_collision');call('home_fixed_block');R(0xb0,'blocked_move');",
            "L('home_collision');call('home_fixed_block');R(0xb0,'blocked_move');call('player_people_block');R(0xb0,'blocked_move');")
    replace("L('edit_apply');ld(111)",
            "L('edit_apply');call('edit_people_block');R(0xb0,'edit_blocked');ld(111)")
    # Reset only transient routes when the visible household leaves the scene.
    # A newly entered home must spawn against the actual current layout.
    replace(f"L('life_no_people');reg({life.ACTOR_COUNT},0);W(0xad,{life.ACTOR_LAST});R(0xd0,'life_people_begin');E(0x60)",
            f"L('life_no_people');reg({life.ACTOR_COUNT},0);W(0xad,{life.ACTOR_LAST});R(0xf0,'walk_no_departure');call('walk_defaults');jmp('life_people_begin');L('walk_no_departure');E(0x60)")
    # Exact idle goal: no collision search, no route table access and no OAM
    # write. Walking pace/cursor scheduling remain unchanged.
    replace(f"L('walk_route');sta({walk.NODE});W(0xbd,{walk.REQUEST});R(0xd0,'walk_goal_need');W(0xad,{walk.WHO});E(0x18,0x69,4)",
            f"L('walk_route');sta({walk.NODE});W(0xbd,{walk.REQUEST});R(0xd0,'walk_goal_need');W(0xad,{walk.NODE});st(TMP);W(0xad,{walk.WHO});E(0x0a,0x0a,0x0a);call('walk_x');a.long(0xbf,{far+walk.SPAWN_OFF});E(0xc5,TMP);R(0xd0,'walk_idle_return');E(0x60);L('walk_idle_return');W(0xad,{walk.WHO});E(0x18,0x69,4)")
    code = f"""
    L('player_people_block');ld(PX);sta({walk.CX});ld(PY);sta({walk.CY});jmp('people_block')
    L('edit_people_block');ld(133);sta({walk.CX});ld(134);sta({walk.CY})
    L('people_block');call('life_home_check');R(0xb0,'people_clear');call('hh_limit');R(0xf0,'people_clear');W(0xad,{walk.CX});cmp(5);R(0x90,'people_clear');cmp(27);R(0xb0,'people_clear');E(0x38,0xe9,5);st(TMP);W(0xad,{walk.CY});cmp(9);R(0x90,'people_clear');cmp(19);R(0xb0,'people_clear');E(0x38,0xe9,9);call('walk_x');a.long(0xbf,{far+ROW_OFF});E(0x18,0x65,TMP);sta({walk.NODE});W(0xad,{hh.LIMIT});st(TMP);W(0xa2,0)
    L('people_scan');W(0xad,{walk.NODE});W(0xdd,{walk.POS});R(0xf0,'people_blocked');E(0xe8,0x8a,0xc5,TMP);R(0x90,'people_scan');L('people_clear');E(0x18,0x60);L('people_blocked');E(0x38,0x60)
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
    start = walk.PAGE + ROW_OFF
    assert not any(rom[start:start+len(ROWS)])
    rom[start:start+len(ROWS)] = ROWS
    struct.pack_into('<HH', rom, 0x7fdc, 65535, 0)
    cs = sum(rom) & 65535
    struct.pack_into('<HH', rom, 0x7fdc, cs ^ 65535, cs)
    assert sum(rom)&65535 == cs and labels['chapter_limits']+8 < 0xffc0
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
        (args.out_dir / f'bore1-m49-{name}.sfc').write_bytes(rom)
        print(name, len(rom), hashlib.sha256(rom).hexdigest(), 0xffc0-labels['chapter_limits']-8, flush=True)
