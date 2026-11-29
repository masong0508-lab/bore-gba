#!/usr/bin/env python3
"""Build both M40 cartridges from the M39 isometric engine and recovered assets."""
import argparse
import functools
import hashlib
import struct
import sys
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "milestone39"))
import build_milestone39 as m39
from build_milestone6 import TABLE as GOALS
from gba_furniture_art import LEGACY_PHASES, PHASES
from gba_materials import PHASE_MATERIALS

m38, m35 = m39.m38, m39.m35
PAGE = 0x200000
PAGE_END = PAGE + 0x8000
TABLES_END = PAGE + 0x0a00


class Table(NamedTuple):
    name: str
    low: int
    data: bytes
    readers: tuple


TABLES = (
    Table("goal_table", 0x8000, GOALS, ("chapter_goal",)),
    Table("light_palettes", 0x8400, struct.pack("<256H", *(
        color for phase in LEGACY_PHASES for palette in phase for color in palette)),
          ("light_bg", "light_obj")),
    Table("material_light_palettes", 0x8600, struct.pack("<256H", *(
        color for phase in PHASE_MATERIALS for color in phase + (0,) * 16)),
          ("light_material",)),
    Table("furniture_light_palettes", 0x8800, struct.pack("<256H", *(
        color for phase in PHASES for color in phase)), ("light_furniture",)),
)


def table_bank(enhanced):
    return 0x80 if enhanced else 0x40


def blank_town_growth():
    """Emit the two border extensions and sidebar, with only synchronous TMP scratch."""
    m33 = m39.m33
    land = m33.LAND
    # X is the original row or column offset. Each store has a fixed
    # displacement, so every one of the 320 new cells is written exactly once.
    east = ";".join(f"W(0x9d,{land + column})" for column in range(16, 24))
    south = ";".join(f"W(0x9d,{land + 24*row})" for row in range(16, 24))
    hints = b"".join(m33.a33.words(text, 6)[::2] for text in ("SEL&X", "GROW", "24X24", "MAX"))
    return f"""
    L('land_grow');W(0xad,{m33.TOWN});cmp(4);R(0xd0,'land_grow_done')
    W(0xad,{m33.SIZE});cmp(16);R(0xf0,'land_grow_ground')
    L('land_grow_done');E(0x60)
    L('land_grow_ground');W(0xad,{land + 15*24 + 15});cmp(80);R(0xb0,'land_grow_grass')
    E(0x29,7);cmp(1);R(0xf0,'land_grow_fill');cmp(2);R(0xf0,'land_grow_fill')
    L('land_grow_grass');imm(0)
    L('land_grow_fill');st(TMP);W(0xa2,0)
    L('land_grow_east');W(0xbd,{land+15});call('land_extend_edge');{east}
    E(0xc2,0x20,0x8a,0x18);W(0x69,24);E(0xaa,0xe2,0x20)
    W(0xe0,384);R(0xd0,'land_grow_east')
    W(0xa2,0)
    L('land_grow_south');W(0xe0,16);R(0xb0,'land_grow_corner')
    W(0xbd,{land+15*24});call('land_extend_edge');R(0x80,'land_grow_column')
    L('land_grow_corner');ld(TMP)
    L('land_grow_column');{south};E(0xe8);W(0xe0,24);R(0xd0,'land_grow_south')
    reg({m33.SIZE},24);reg(0x2100,128);call('land_draw_map')
    call('land_growth_hint');call('land_refresh_brush');jmp('unblank')

    L('land_extend_edge');cmp(80);R(0xb0,'land_extend_ground');E(0x29,7)
    cmp(5);R(0xf0,'land_extend_done');cmp(6);R(0xf0,'land_extend_done')
    L('land_extend_ground');ld(TMP);L('land_extend_done');E(0x60)

    L('land_growth_hint');W(0xa2,'land_max_hint');W(0xad,{m33.SIZE});cmp(16)
    R(0xd0,'land_growth_sidebar');W(0xa2,'land_compact_hint')
    L('land_growth_sidebar');addr(17*32+26);W(0xa0,6);call('land_upload_glyph')
    addr(18*32+26);W(0xa0,6);jmp('land_upload_glyph')
    L('land_compact_hint');a.b.extend({hints[:12]!r})
    L('land_max_hint');a.b.extend({hints[12:]!r})
"""


def finish_m40(source, enhanced):
    def replace(old, new):
        nonlocal source
        assert source.count(old) == 1, old
        source = source.replace(old, new)

    title = "BORE 1 SA1" if enhanced else "BORE 1 ISO"
    replace(f"b'{title} M39'", f"b'{title} M40'")
    for table in TABLES:
        # Match the final emitter's complete payload, including M20's palette
        # substitutions. Any upstream change to the data must be reconciled here.
        data = repr(table.data) if table.name == "goal_table" else (
            f"struct.pack('<256H',*{struct.unpack('<256H', table.data)!r})")
        replace(f"L('{table.name}');a.b.extend({data})", "")
        near = f"W(0xbd,'{table.name}')"
        far = f"a.long(0xbf,{table_bank(enhanced) << 16 | table.low})"
        for reader in table.readers:
            # The chapter_goal calculation precedes its load; each palette
            # loop begins directly at its own LDA instruction.
            prefix = "" if reader == "chapter_goal" else f"L('{reader}');"
            replace(prefix + near, prefix + far)
        assert f"'{table.name}'" not in source, table.name

    m33 = m39.m33
    # Back and A have already consumed their edges. Holding SELECT reserves
    # this rising X even when Blank Town is already full, or in another town.
    visit = "R(0xf0,'land_no_enter');call('land_offset')"
    replace(visit, "R(0xf0,'land_no_enter');ld(JH);E(0x29,32);R(0xf0,'land_visit_x');"
            "jmp('land_grow');L('land_visit_x');call('land_offset')")
    replace("call('land_editor_init');call('land_draw_map')",
            "call('land_editor_init');call('land_growth_hint');call('land_draw_map')")
    # Only a fully validated, copied terrain record reaches this fallthrough.
    # Bad magic/checksums/count jump directly to land_home_validate.
    replace("R(0xd0,'land_load_loop');L('land_home_validate')",
            f"R(0xd0,'land_load_loop');W(0xad,{m33.TOWN});cmp(4);R(0xd0,'land_home_validate');"
            f"W(0xad,{m33.LAND+575});cmp(112);R(0xb0,'land_home_validate');reg({m33.SIZE},24);"
            "L('land_home_validate')")
    irq = "    L('irq');E(0x40)"
    replace(irq, blank_town_growth() + irq)
    return source


@functools.lru_cache(maxsize=2)
def build(enhanced):
    # Run the preserved transforms in order under their shared lock. m35.build
    # assembles a fresh cartridge, bypassing every public M39 ROM cache.
    with m38.m36._build_lock:
        original = m35.transform

        def transform(source, enhanced=False):
            source = m38.m36.finish_world_palette(original(source, enhanced), enhanced)
            source = m38.m37.finish_construction(source, enhanced)
            source = m38.finish_plots(source, enhanced)
            return finish_m40(m39.finish_finder(source, enhanced), enhanced)

        m35.transform = transform
        try:
            rom, labels = m35.build(enhanced)
        finally:
            m35.transform = original

    assert PAGE < TABLES_END <= PAGE_END <= len(rom) and not any(rom[PAGE:PAGE_END])
    next_offset = PAGE
    for table in TABLES:
        start = PAGE + table.low - 0x8000
        end = start + len(table.data)
        assert start == next_offset and start < end <= TABLES_END, table.name
        rom[start:end] = table.data
        next_offset = end
        # Publish full CPU addresses only after all near-label fixups finish.
        labels[table.name] = table_bank(enhanced) << 16 | table.low
    assert next_offset == TABLES_END
    assert labels["chapter_limits"] + 8 < 0xffc0
    struct.pack_into("<HH", rom, 0x7fdc, 0xffff, 0)
    checksum = sum(rom) & 0xffff
    struct.pack_into("<HH", rom, 0x7fdc, checksum ^ 0xffff, checksum)
    return rom, labels


class Stock:
    @staticmethod
    def build():
        return build(False)


class Enhanced:
    @staticmethod
    def build():
        return build(True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=Path.cwd())
    output = parser.parse_args().out_dir
    output.mkdir(parents=True, exist_ok=True)
    for name, builder in (("stock", Stock), ("sa1", Enhanced)):
        rom, _ = builder.build()
        path = output / f"bore1-m40-{name}.sfc"
        path.write_bytes(rom)
        print(f"{path.name}  {len(rom)} bytes  SHA-256 {hashlib.sha256(rom).hexdigest()}", flush=True)
