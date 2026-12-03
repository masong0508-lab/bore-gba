#!/usr/bin/env python3
"""M53 candidate: less menu text, plus separately gated faster native uploads.

M52 remains reproducible; no historical file or save layout is modified.
"""
import argparse
import functools
import hashlib
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'milestone52'))
import build_milestone52 as previous

base, m35, PAL, FONT_BYTES = previous.base, previous.m35, previous.PAL, previous.FONT_BYTES
CAP = 192
OLD_CAP = 128
OPT_SIZE = 8 * 2048
old_words = previous.prior.words
native_words = base.m29.words

def option_row(rom, page, y, x, width, text, palette):
    p = base.MAP_OFFSET + page * 2048 + (y * 32 + x) * 2
    rom[p:p+width*2] = struct.pack('<%dH' % width, *old_words(text, width, palette))

def simplify(rom):
    for page, (title, _) in enumerate(base.PAGES):
        option_row(rom, page, 8, 1, 30, f' {title}  {page+1}/8', 4)
        option_row(rom, page, 18, 2, 28, '', 7)
        # Contextual description at row 19 and live notices at row 24 remain.
        for y in (21, 22, 23):
            option_row(rom, page, y, 2, 28, '', 4)
        if page == 3:
            option_row(rom, page, 21, 2, 28, 'X VOICE PREVIEW', 4)
            option_row(rom, page, 22, 2, 28, 'TRACK CHOICE IS SESSION ONLY', 4)
        elif page == 7:
            option_row(rom, page, 21, 2, 28, 'RESET PREFS KEEPS YOUR LIFE', 4)
            option_row(rom, page, 22, 2, 28, 'TITLE SETTINGS ARE TEMPORARY', 4)
        option_row(rom, page, 25, 2, 28, '', 7)
        option_row(rom, page, 26, 2, 28, 'L/R TAB   A SET   B BACK', 7)
        option_row(rom, page, 27, 2, 28, '', 7)
    # Replace only verified, byte-exact static navigation prompts on ordinary
    # menu pages. Do not touch tutorials, dynamic statuses or gameplay HUD.
    old = 'UP DOWN SELECT   A OK   B BACK'
    new = 'A OK   B BACK'
    old_bytes = native_words(old, len(old), 7)
    new_bytes = native_words(new.center(len(old)), len(old), 7)
    changed = 0
    start = base.m29.MAPBANK * 0x8000
    for state in (2, 3, 4, 5, 6, 8, 10, 11, 12):
        p = start + (state-1)*2048 + 27*64 + ((32-len(old))//2)*2
        if rom[p:p+len(old_bytes)] == old_bytes:
            rom[p:p+len(old_bytes)] = new_bytes
            changed += 1
    assert changed >= 2, 'expected ordinary menu footer matches'
    return changed

def rechecksum(rom):
    struct.pack_into('<HH', rom, 0x7fdc, 65535, 0)
    cs = sum(rom) & 65535
    struct.pack_into('<HH', rom, 0x7fdc, cs ^ 65535, cs)
    assert sum(rom) & 65535 == cs

def speed_patch(rom, labels):
    # setdp(77,128) is LDA #$80 / STA $4d, at the start of the
    # per-frame native transfer routine. Never patch an ambiguous match.
    p = labels['native_transfer'] - 0x8000
    needle = bytes((0xa9, OLD_CAP, 0x85, 77))
    window = bytes(rom[p:p+24])
    assert window.count(needle) == 1, ('native transfer opcode', window.hex())
    off = p + window.index(needle) + 1
    rom[off] = CAP
    return off

@functools.lru_cache(maxsize=4)
def build(enhanced, fast=False):
    old, labels = previous.build(enhanced)
    rom = bytearray(old)
    changed = simplify(rom)
    title = bytes(rom[0x7fc0:0x7fd5])
    assert title.count(b'M52') == 1
    rom[0x7fc0:0x7fd5] = title.replace(b'M52', b'M53')
    if fast:
        speed_patch(rom, labels)
    rechecksum(rom)
    assert len(rom) == len(old)
    print('simplified ordinary menu footers:', changed, flush=True)
    return rom, dict(labels)

class Stock:
    @staticmethod
    def build(): return build(False)
class Enhanced:
    @staticmethod
    def build(): return build(True)

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out-dir', type=Path, required=True)
    p.add_argument('--fast', action='store_true', help='experimental only; not a verified baseline')
    a = p.parse_args()
    a.out_dir.mkdir(parents=True, exist_ok=True)
    for name, enhanced in (('stock', False), ('sa1', True)):
        rom, _ = build(enhanced, a.fast)
        suffix = '-fast-experimental' if a.fast else ''
        path = a.out_dir / f'bore1-m53-{name}{suffix}.sfc'
        path.write_bytes(rom)
        print(hashlib.sha256(rom).hexdigest(), path, flush=True)

if __name__ == '__main__':
    main()
