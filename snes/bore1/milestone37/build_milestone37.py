#!/usr/bin/env python3
"""Build the M37 construction editor on top of the preserved M36 cartridges."""
import argparse
import functools
import hashlib
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "milestone36"))
import build_milestone36 as m36

m35 = m36.m35
m33 = m35.m.m33

BUILD_STATUS = 0x169
BUILD_REASON = 0x16A
FOOTPRINT_PALETTE = 0x16B
FOOTPRINT_WIDTH = 0x16C
FOOTPRINT_ROWS = 0x16D
FOOTPRINT_COLUMNS = 0x16E
FOOTPRINT_LAND = 0x16F  # 16-bit land index
FOOTPRINT_MAP = 0x171  # 16-bit VRAM word address
STATUS_MAP_ROW = 26  # Map rows 2–25 belong to the 24-cell editor.

ORDINARY, CLEAR, FULL, EDGE, OCCUPIED, WATER, ROAD, BUILT = range(8)
STATUS_ROWS = (
    "A PAINT  X ENTER LOT",
    "CLEAR 3X3 / A BUILD / X VISIT",
    "LOT LIMIT REACHED / X VISIT",
    "TOWN EDGE / NEED 3X3 / X VISIT",
    "LOT IN FOOTPRINT / X VISIT",
    "WATER IN FOOTPRINT / X VISIT",
    "ROAD IN FOOTPRINT / X VISIT",
    "LOT BUILT / X VISIT",
)


def placement_validation():
    """Return the highest-priority obstruction for the same nine cells A uses."""
    land, count, size, x, y = m33.LAND, m33.COUNT, m33.SIZE, m33.CX, m33.CY
    code = f"""
    L('land_validate');W(0xad,{count});cmp(16);R(0x90,'land_validate_size');imm({FULL});E(0x60)
    L('land_validate_size');W(0xad,{x});E(0x18,0x69,2);st(TMP);W(0xad,{size});E(0xc5,TMP);R(0xf0,'land_validate_edge');R(0x90,'land_validate_edge')
    W(0xad,{y});E(0x18,0x69,2);st(TMP);W(0xad,{size});E(0xc5,TMP);R(0xf0,'land_validate_edge');R(0x90,'land_validate_edge')
    R(0x80,'land_validate_scan');L('land_validate_edge');imm({EDGE});E(0x60)
    L('land_validate_scan');call('land_offset');reg({BUILD_REASON},255)
"""
    for row in range(3):
        for column in range(3):
            index = 24 * row + column
            code += f"""
    W(0xbd,{land + index});call('land_cell_reason');cmp({OCCUPIED});R(0xd0,'land_reason_{index}');E(0x60)
    L('land_reason_{index}');cmp(255);R(0xf0,'land_clear_{index}');st(TMP)
    W(0xad,{BUILD_REASON});E(0xc5,TMP);R(0x90,'land_clear_{index}');ld(TMP);sta({BUILD_REASON})
    L('land_clear_{index}')
"""
    return code + f"""
    W(0xad,{BUILD_REASON});cmp(255);R(0xd0,'land_validated');imm({CLEAR});L('land_validated');E(0x60)
    L('land_cell_reason');cmp(80);R(0xb0,'land_cell_occupied');E(0x29,7);cmp(3);R(0xf0,'land_cell_water');cmp(5);R(0xb0,'land_cell_road');imm(255);E(0x60)
    L('land_cell_occupied');imm({OCCUPIED});E(0x60)
    L('land_cell_water');imm({WATER});E(0x60)
    L('land_cell_road');imm({ROAD});E(0x60)
"""


def preview_renderer():
    """Emit bounded tilemap writes for the preview, plus its status text."""
    land, size, x, y, brush = m33.LAND, m33.SIZE, m33.CX, m33.CY, m33.BRUSH
    rows = b"".join(m33.a33.words(row) for row in STATUS_ROWS)
    palette = list(m33.a33.P)
    palette[1] = m33.a33.color(31, 10, 8)
    colors = struct.pack("<16H", *palette)
    return f"""
    L('land_preview_palette');reg(0x2121,96);W(0xa2,0)
    L('land_preview_palette_loop');W(0xbd,'land_blocked_palette');sta(0x2122);E(0xe8);W(0xe0,32);R(0xd0,'land_preview_palette_loop');E(0x60)

    L('land_clear_cursor');W(0xad,{brush});cmp(16);R(0xb0,'land_clear_footprint');imm(16);jmp('land_draw_cell')
    L('land_clear_footprint');reg(0x2100,128);imm(16);jmp('land_draw_footprint')
    L('land_move_cursor');W(0xad,{brush});cmp(16);R(0xb0,'land_move_footprint');imm(20);jmp('land_draw_cell')
    L('land_move_footprint');call('land_preview');jmp('unblank')

    L('land_refresh_brush');W(0xad,{brush});cmp(16);R(0xb0,'land_preview');imm({ORDINARY});call('land_status_set');imm(20);jmp('land_draw_cell')
    L('land_preview');call('land_validate');L('land_show_reason');call('land_status_set')
    W(0xad,{BUILD_STATUS});cmp({CLEAR});R(0xd0,'land_preview_blocked');imm(20);jmp('land_draw_footprint')
    L('land_preview_blocked');imm(24);jmp('land_draw_footprint')
    L('land_build_invalid');st(TMP);reg(0x2100,128);ld(TMP);call('land_show_reason');jmp('unblank')
    L('land_build_complete');reg(0x2100,128);imm({BUILT});call('land_status_set');imm(20);call('land_draw_footprint');jmp('unblank')

    L('land_status_set');st(TMP);W(0xad,{BUILD_STATUS});E(0xc5,TMP);R(0xd0,'land_status_draw');E(0x60)
    L('land_status_draw');ld(TMP);sta({BUILD_STATUS});addr({STATUS_MAP_ROW}*32);reg(0x4304,0)
    W(0xad,{BUILD_STATUS});E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,'land_status_rows');sta(0x4302)
    W(0xa9,64);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);E(0x60)

    L('land_draw_footprint');sta({FOOTPRINT_PALETTE})
    W(0xad,{size});E(0x38);W(0xed,{x});cmp(3);R(0x90,'land_footprint_width');imm(3);L('land_footprint_width');sta({FOOTPRINT_WIDTH})
    W(0xad,{size});E(0x38);W(0xed,{y});cmp(3);R(0x90,'land_footprint_height');imm(3);L('land_footprint_height');sta({FOOTPRINT_ROWS})
    call('land_offset');E(0xc2,0x20,0x8a);sta({FOOTPRINT_LAND})
    W(0xad,{y});W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a);sta({FOOTPRINT_MAP})
    W(0xad,{x});W(0x29,255);E(0x18);W(0x6d,{FOOTPRINT_MAP});E(0x18);W(0x69,65);sta({FOOTPRINT_MAP})
    L('land_footprint_row');W(0xad,{FOOTPRINT_MAP});sta(0x2116);W(0xad,{FOOTPRINT_LAND});E(0xaa,0xe2,0x20);W(0xad,{FOOTPRINT_WIDTH});sta({FOOTPRINT_COLUMNS})
    L('land_footprint_col');W(0xbd,{land});E(0x18,0x69,128);sta(0x2118);W(0xad,{FOOTPRINT_PALETTE});sta(0x2119);E(0xe8)
    W(0xad,{FOOTPRINT_COLUMNS});E(0x3a);sta({FOOTPRINT_COLUMNS});R(0xd0,'land_footprint_col')
    W(0xad,{FOOTPRINT_ROWS});E(0x3a);sta({FOOTPRINT_ROWS});R(0xf0,'land_footprint_done')
    E(0xc2,0x20);W(0xad,{FOOTPRINT_LAND});E(0x18);W(0x69,24);sta({FOOTPRINT_LAND})
    W(0xad,{FOOTPRINT_MAP});E(0x18);W(0x69,32);sta({FOOTPRINT_MAP});R(0x80,'land_footprint_row')
    L('land_footprint_done');E(0x60)
    L('land_status_rows');a.b.extend({rows!r})
    L('land_blocked_palette');a.b.extend({colors!r})
"""


def finish_construction(source, enhanced):
    """Patch final emitted source without changing any historical builders."""
    def replace(before, after, count=1):
        nonlocal source
        assert source.count(before) == count, (before, source.count(before), count)
        source = source.replace(before, after)

    title = "BORE 1 SA1" if enhanced else "BORE 1 ISO"
    replace(f"b'{title} M36'", f"b'{title} M37'")
    # A return from the editor can use the live atlas draw directly. The atlas
    # selection and camera were never overwritten, and only selection changes
    # should cause the camera to follow the selected lot.
    replace("R(0xf0,'land_no_back');imm(14);jmp('flow_show')",
            f"R(0xf0,'land_no_back');reg({m33.FLOW},14);jmp('atlas_draw')")
    replace("L('atlas_label');call('zoom_follow');call('atlas_cursor')",
            "L('atlas_label');call('zoom_follow');L('atlas_draw_label');call('atlas_cursor')")
    replace("reg(0x212c,17);call('atlas_label');jmp('unblank')",
            "reg(0x212c,17);call('atlas_draw_label');jmp('unblank')")

    replace(f"reg({m33.BRUSH},0);reg(0x2100,128)",
            f"reg({m33.BRUSH},0);reg({BUILD_STATUS},{ORDINARY});reg(0x2100,128)")
    replace("R(0xd0,'land_pal_loop');call('land_draw_map')",
            "R(0xd0,'land_pal_loop');call('land_preview_palette');call('land_draw_map')")
    replace("R(0xf0,'land_brush_right');W(0xad", "R(0xf0,'land_brush_right');call('land_clear_cursor');W(0xad")
    replace("R(0xf0,'land_move');W(0xad", "R(0xf0,'land_move');call('land_clear_cursor');W(0xad")
    brush_start = source.index("L('land_brush_label')")
    brush_end = source.index("L('land_tick')", brush_start)
    brush_code = source[brush_start:brush_end]
    replace(brush_code, brush_code.replace("jmp('unblank')", "call('land_refresh_brush');jmp('unblank')"))
    replace("imm(16);call('land_draw_cell');W(0xad", "call('land_clear_cursor');W(0xad", count=4)
    replace("imm(20);jmp('land_draw_cell');L('land_edge", "jmp('land_move_cursor');L('land_edge", count=4)

    placement_start = source.index("    L('land_buildable')")
    placement_end = source.index("L('land_place_ok');", placement_start)
    replace(
        source[placement_start:placement_end],
        "    L('land_place');call('land_validate');"
        f"cmp({CLEAR});R(0xf0,'land_place_ok');jmp('land_build_invalid');",
    )
    replace("L('land_place_ok');", "L('land_place_ok');call('land_offset');")
    replace(f"sta({m33.COUNT});reg(0x2100,128);call('land_draw_map');jmp('unblank')",
            f"sta({m33.COUNT});jmp('land_build_complete')")
    irq = "    L('irq');E(0x40)"
    replace(irq, placement_validation() + preview_renderer() + irq)
    return source


@functools.lru_cache(maxsize=2)
def build(enhanced):
    with m36._build_lock:
        original = m35.transform

        def transform(source, enhanced=False):
            historical = original(source, enhanced)
            m36_source = m36.finish_world_palette(historical, enhanced)
            return finish_construction(m36_source, enhanced)

        m35.transform = transform
        try:
            return m35.build(enhanced)
        finally:
            m35.transform = original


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
    for label, builder in (("stock", Stock), ("sa1", Enhanced)):
        rom, _ = builder.build()
        path = output / f"bore1-m37-{label}.sfc"
        path.write_bytes(rom)
        print(f"{path.name}  {len(rom)} bytes  SHA-256 {hashlib.sha256(rom).hexdigest()}", flush=True)
