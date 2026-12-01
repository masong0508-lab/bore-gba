#!/usr/bin/env python3
"""M42: contextual atlas controls, directory return and a readable help page."""
import argparse
import functools
import hashlib
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'milestone41'))
import build_milestone41 as m41
import build_milestone29 as m29
import m35_zoom_art as zoom_art
from build_prototype import chars

m40 = m41.m40
m35 = m41.m35
m33 = m41.m33
# The M39 finder ends at $018B. Dedicated transient selection, never saved.
DIRECTORY_LOT = 0x18C
TEXT_OFFSET = m40.TABLES_END
TEXT_ADDRESS = 0x8000 + TEXT_OFFSET - m40.PAGE
HINTS = (
    'YOUR HOME / A ENTER',
    'SEL&X MOVE 10J / A VISIT',
    'NEED 10J / A FREE VISIT',
    'COMMUNITY / A VISIT',
    'A CHOOSE HOME / NO FEE',
    'SELECT A HOME LOT FIRST',
)
HELP = (
    'LIFE / HOME',
    'D-PAD MOVE / A USE OBJECT',
    'X ROTATE / START PAUSE',
    'EAT SLEEP WASH / CHECK NEEDS',
    'SAVE GAME IN PAUSE MENU',
    '',
    'NEIGHBORHOOD / ATLAS',
    'UP DOWN LOT / A VISIT',
    'R ZOOM / L OUT / B BACK',
    'SEL D-PAD PAN / SEL RECENTER',
    'X VENUES / SEL&X MOVE 10J',
    'Y OPEN LAND EDITOR',
    '',
    'BUILD / LAND EDITOR',
    'L R BRUSH / A PAINT BUILD',
    'SEL D-PAD SIZE / SEL&A FIND',
    'SEL&X GROW BLANK / X VISIT',
)
assert all(len(t) <= 28 and set(t) <= set(chars) for t in HINTS + HELP)
TEXT = b''.join(m29.words(t, 32, 7) for t in HINTS)


def finish_menu(source, enhanced):
    def replace(old, new):
        nonlocal source
        assert source.count(old) == 1, old
        source = source.replace(old, new)

    title = 'BORE 1 SA1' if enhanced else 'BORE 1 ISO'
    replace(f"b'{title} M41'", f"b'{title} M42'")
    replace("L('atlas_open_directory');reg(308,0);imm(15);jmp('flow_show')",
            f"L('atlas_open_directory');W(0xad,{m33.SEL});sta({DIRECTORY_LOT});reg(308,0);imm(15);jmp('flow_show')")
    replace("L('newflow_back_dir');cmp(15);R(0xd0,'newflow_back_counter');imm(14);jmp('flow_show')",
            f"L('newflow_back_dir');cmp(15);R(0xd0,'newflow_back_counter');W(0xad,{DIRECTORY_LOT});sta({m33.SEL});reg({m33.FLOW},14);jmp('atlas_draw')")
    replace("L('atlas_label_route');W(0xad,307);cmp(1);R(0xd0,'atlas_visit_label');imm(3);R(0x80,'atlas_label_status');L('atlas_visit_label');jmp('move_hint');L('atlas_label_status');jmp('world_message')",
            "L('atlas_label_route');jmp('move_hint')")
    # The atlas inherited text palette from whichever screen opened it.
    # Give native palette-7 glyphs a fixed bright foreground every draw.
    replace("L('atlas_finish_draw');call('atlas_icons');",
            "L('atlas_finish_draw');reg(0x2121,113);reg(0x2122,255);reg(0x2122,127);call('atlas_icons');")
    begin = source.index("    L('move_hint');")
    end = source.index("    L('irq');", begin)
    bank = m40.table_bank(enhanced)
    replace(source[begin:end], f"""
    L('move_hint');call('venue_cash');W(0xad,{m33.SEL});call('land_kind');st(TMP)
    W(0xad,{m33.ROUTE});cmp(1);R(0xd0,'menu_visit');ld(TMP);R(0xf0,'menu_first');imm(5);R(0x80,'menu_hint_draw')
    L('menu_first');imm(4);R(0x80,'menu_hint_draw')
    L('menu_visit');ld(TMP);cmp(255);R(0xf0,'menu_invalid');cmp(0);R(0xd0,'menu_venue')
    W(0xad,{m33.HOME});st(TMP);W(0xad,{m33.SEL});E(0xc5,TMP);R(0xf0,'menu_own');ld(CASH);cmp({m41.FEE});R(0x90,'menu_short');imm(1);R(0x80,'menu_hint_draw')
    L('menu_own');imm(0);R(0x80,'menu_hint_draw');L('menu_short');imm(2);R(0x80,'menu_hint_draw')
    L('menu_venue');imm(3);R(0x80,'menu_hint_draw');L('menu_invalid');imm(5)
    L('menu_hint_draw');st(TMP);addr(24*32+2);reg(0x4304,{bank});ld(TMP);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,{TEXT_ADDRESS});sta(0x4302);W(0xa9,56);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);E(0x60)
""")
    return source


def patch_menus(rom):
    p = m29.MAPBANK * 0x8000 + 8 * 2048
    # Restore the last two columns from an originally empty help row.
    # Older strings extended through column 31; leaving them would ghost.
    right_edge = bytes(rom[p+(13*32+30)*2:p+14*64])
    assert len(right_edge) == 4
    for i, row in enumerate(HELP, 9):
        off = p + (i * 32 + 2) * 2
        rom[off:off+60] = m29.words(row, 28, 7 if i in (9, 15, 22) else 6) + right_edge
    for addr in (zoom_art.MAP, zoom_art.OVERVIEW):
        p = zoom_art.BANK * 0x8000 + addr - 0x8000
        for y, row in ((25, 'Y BUILD / X VENUES / B BACK'), (26, 'UP DOWN CHOOSE LOT')):
            off = p + (y * 32 + 2) * 2
            rom[off:off+56] = m29.words(row, 28, 0)


@functools.lru_cache(maxsize=2)
def build(enhanced):
    m38, m39 = m40.m38, m40.m39
    with m38.m36._build_lock:
        original = m35.transform

        def transform(source, e=False):
            source = m38.m36.finish_world_palette(original(source, e), e)
            source = m38.m37.finish_construction(source, e)
            source = m38.finish_plots(source, e)
            source = m40.finish_m40(m39.finish_finder(source, e), e)
            return finish_menu(m41.finish_move(source, e), e)

        m35.transform = transform
        try:
            rom, labels = m35.build(enhanced)
        finally:
            m35.transform = original
    assert not any(rom[m40.PAGE:m40.PAGE_END])
    for table in m40.TABLES:
        start = m40.PAGE + table.low - 0x8000
        rom[start:start+len(table.data)] = table.data
        labels[table.name] = m40.table_bank(enhanced) << 16 | table.low
    assert TEXT_OFFSET + len(TEXT) < m40.PAGE_END
    rom[TEXT_OFFSET:TEXT_OFFSET+len(TEXT)] = TEXT
    patch_menus(rom)
    assert labels['chapter_limits']+8 < 0xffc0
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
    for name, cls in (('stock', Stock), ('sa1', Enhanced)):
        rom, labels = cls.build()
        path = out / f'bore1-m42-{name}.sfc'
        path.write_bytes(rom)
        print(path.name, len(rom), hashlib.sha256(rom).hexdigest(),
              'free bank-zero bytes', 0xffc0-labels['chapter_limits']-8, flush=True)
