#!/usr/bin/env python3
"""M48: urgency-driven requests and native walking/idle poses."""
import argparse
import functools
import hashlib
import importlib.util
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'milestone47'))
spec = importlib.util.spec_from_file_location('m48_m47', HERE.parent / 'milestone47/build_milestone47.py')
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
original = prior.transform
base = prior.base
life = prior.life
hh = prior.prior
m35 = prior.m35

# The node parity alternates on every cardinal move. Idle and stride reuse
# the existing resident art at 96/98, never the rival sprite at 100.
POSE_TILE_OFF = 0x4300


def transform(source, enhanced):
    s = original(source, enhanced)

    def replace(old, new):
        nonlocal s
        assert s.count(old) == 1, (old, s.count(old))
        s = s.replace(old, new)

    title = 'BORE 1 SA1' if enhanced else 'BORE 1 ISO'
    replace(f"b'{title} M47'", f"b'{title} M48'")
    bank = base.m40.table_bank(enhanced) + 2
    far = bank << 16 | 0x8000
    # Urgency uses the lowest need below 3; ties keep the original order.
    # An existing request remains stable until care/meal cancellation.
    start = s.index("    L('walk_request');")
    end = s.index("    L('walk_set_request');", start)
    new = f"    L('walk_request');imm(0);sta({prior.CHOICE});imm(3);st(TMP)\n"
    for i in range(4):
        new += (f"    W(0xbd,{hh.ROSTER+i});E(0xc5,TMP);R(0xb0,'urgent_next{i}');"
                f"st(TMP);imm({i+1});sta({prior.CHOICE});L('urgent_next{i}')\n")
    replace(s[start:end], new)
    # Choose an idle or stride tile from the existing native sprite sheet.
    replace(f"W(0xad,{prior.WHO});E(0x29,1,0x0a,0x0a,0x18,0x69,96);sta(0x2104)",
            "call('walk_pose_tile');sta(0x2104)")
    # A care completion is also a visual state change. Defer its four-byte
    # OAM update, exactly as for a movement, to the next frame.
    replace("L('walk_care_done');E(0x60)", "L('walk_care_done');jmp('walk_mark')")
    code = f"""
    L('walk_pose_tile');W(0xad,{prior.WHO});call('walk_x');W(0xbd,{prior.PREVIOUS});cmp(255);R(0xf0,'walk_pose_idle');W(0xbd,{prior.POS});sta({prior.NODE});W(0xbd,{prior.REQUEST});R(0xd0,'walk_pose_stride')
    W(0xad,{prior.WHO});E(0x0a,0x0a,0x0a);call('walk_x');a.long(0xbf,{far+prior.SPAWN_OFF});st(TMP);W(0xad,{prior.NODE});E(0xc5,TMP);R(0xf0,'walk_pose_idle')
    L('walk_pose_stride');W(0xad,{prior.NODE});call('walk_x');a.long(0xbf,{far+POSE_TILE_OFF});E(0x60)
    L('walk_pose_idle');imm(96);E(0x60)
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
    start = prior.PAGE + POSE_TILE_OFF
    assert not any(rom[start:start+256])
    tiles = bytes(96+2*((x+y)&1) for x,y in prior.CELLS).ljust(256, bytes((96,)))
    rom[start:start+256] = tiles
    struct.pack_into('<HH', rom, 0x7fdc, 65535, 0)
    checksum = sum(rom) & 65535
    struct.pack_into('<HH', rom, 0x7fdc, checksum ^ 65535, checksum)
    assert sum(rom)&65535 == checksum and labels['chapter_limits']+8 < 0xffc0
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
    for name, builder in [('stock', Stock), ('sa1', Enhanced)]:
        rom, labels = builder.build()
        (args.out_dir / f'bore1-m48-{name}.sfc').write_bytes(rom)
        print(name, len(rom), hashlib.sha256(rom).hexdigest(), 0xffc0-labels['chapter_limits']-8, flush=True)
