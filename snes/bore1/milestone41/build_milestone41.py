#!/usr/bin/env python3
"""M41 candidate: explicit same-town primary-home relocation on both mappers."""
import argparse
import functools
import hashlib
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'milestone40'))
import build_milestone40 as m40
from build_milestone29 import words

FEE = 10
m35 = m40.m35
m33 = m40.m39.m33


def finish_move(source, enhanced):
    def replace(old, new):
        nonlocal source
        assert source.count(old) == 1, old
        source = source.replace(old, new)

    title = 'BORE 1 SA1' if enhanced else 'BORE 1 ISO'
    replace(f"b'{title} M40'", f"b'{title} M41'")
    # X alone still opens venues, SELECT+D-pad still pans in zoom.
    replace("L('atlas_no_back');ld(EL);E(0x29,64);R(0xf0,'atlas_no_dir');",
            "L('atlas_no_back');ld(EL);E(0x29,64);R(0xf0,'atlas_no_dir');"
            "ld(JH);E(0x29,32);R(0xf0,'move_plain_x');jmp('move_primary');L('move_plain_x');")
    replace("L('atlas_visit_label');imm(2);L('atlas_label_status');jmp('world_message')",
            "L('atlas_visit_label');jmp('move_hint');L('atlas_label_status');jmp('world_message')")
    # The existing move-in code is reserved for new games. Relocation uses
    # the existing residential entry and lot_restore after validating payment.
    code = f"""
    L('move_primary');W(0xad,{m33.ROUTE});cmp(1);R(0xd0,'move_validate');imm(1);jmp('world_message')
    L('move_validate');W(0xad,{m33.SEL});cmp(16);R(0xb0,'move_invalid');call('land_kind');R(0xf0,'move_residential')
    L('move_invalid');imm(1);jmp('world_message')
    L('move_residential');W(0xad,{m33.HOME});st(TMP);W(0xad,{m33.SEL});E(0xc5,TMP);R(0xd0,'move_price');jmp('atlas_enter')
    L('move_price');ld(CASH);cmp({FEE});R(0xb0,'move_pay');imm(5);jmp('world_message')
    L('move_pay');E(0x38,0xe9,{FEE});st(CASH);W(0xad,{m33.SEL});sta({m33.HOME});jmp('atlas_enter')
    L('move_hint');call('venue_cash');addr(24*32+2);reg(0x4304,0);E(0xc2,0x20);W(0xa9,'move_hint_text');sta(0x4302);W(0xa9,56);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);E(0x60)
    L('move_hint_text');a.b.extend({words('SEL&X MOVE 10J / X VENUES',28,7)!r})
"""
    replace("    L('irq');E(0x40)", code + "    L('irq');E(0x40)")
    return source


@functools.lru_cache(maxsize=2)
def build(enhanced):
    # Use the preserved transform chain; never change any historical builder.
    m38, m39 = m40.m38, m40.m39
    with m38.m36._build_lock:
        original = m35.transform

        def transform(source, e=False):
            source = m38.m36.finish_world_palette(original(source, e), e)
            source = m38.m37.finish_construction(source, e)
            source = m38.finish_plots(source, e)
            source = m40.finish_m40(m39.finish_finder(source, e), e)
            return finish_move(source, e)

        m35.transform = transform
        try:
            rom, labels = m35.build(enhanced)
        finally:
            m35.transform = original

    assert m40.PAGE < m40.TABLES_END <= m40.PAGE_END <= len(rom)
    assert not any(rom[m40.PAGE:m40.PAGE_END])
    end = m40.PAGE
    for table in m40.TABLES:
        start = m40.PAGE + table.low - 0x8000
        assert start == end
        end = start + len(table.data)
        rom[start:end] = table.data
        labels[table.name] = m40.table_bank(enhanced) << 16 | table.low
    assert end == m40.TABLES_END
    assert labels['chapter_limits'] + 8 < 0xffc0
    struct.pack_into('<HH', rom, 0x7fdc, 0xffff, 0)
    checksum = sum(rom) & 0xffff
    struct.pack_into('<HH', rom, 0x7fdc, checksum ^ 0xffff, checksum)
    assert sum(rom) & 0xffff == checksum
    return rom, labels


class Stock:
    @staticmethod
    def build():
        return build(False)


class Enhanced:
    @staticmethod
    def build():
        return build(True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out-dir', type=Path, default=Path.cwd())
    out = parser.parse_args().out_dir
    out.mkdir(parents=True, exist_ok=True)
    for name, builder in (('stock', Stock), ('sa1', Enhanced)):
        rom, labels = builder.build()
        path = out / f'bore1-m41-{name}.sfc'
        path.write_bytes(rom)
        print(path.name, len(rom), hashlib.sha256(rom).hexdigest(),
              'free bank-zero bytes', 0xffc0-labels['chapter_limits']-8, flush=True)
