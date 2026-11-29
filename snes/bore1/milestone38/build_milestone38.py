#!/usr/bin/env python3
"""Build M38 rectangular plots using the preserved M37 cartridge sources."""
import argparse
import functools
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "milestone37"))
import build_milestone37 as m37
from build_milestone37 import (
    BUILD_REASON,
    BUILD_STATUS,
    BUILT,
    CLEAR,
    EDGE,
    FOOTPRINT_COLUMNS,
    FOOTPRINT_LAND,
    FOOTPRINT_MAP,
    FOOTPRINT_PALETTE,
    FOOTPRINT_ROWS,
    FOOTPRINT_WIDTH,
    FULL,
    OCCUPIED,
    ORDINARY,
    ROAD,
    STATUS_MAP_ROW,
    WATER,
)

m36, m35, m33 = m37.m36, m37.m35, m37.m33
PLOT_WIDTH, PLOT_DEPTH = 0x173, 0x174
# Rectangles contain x, y, exclusive right and exclusive bottom in that order.
OLD_RECT, NEW_RECT, DRAW_RECT = 0x175, 0x179, 0x17D
OLD_PALETTE, STRIP_AXIS = 0x181, 0x182
PLOT_MIN, PLOT_MAX = 3, 10
DIMENSION_MAP_ROW = 27
GROUND, GOLD, RED = 16, 20, 24
STATUS_ROWS = (
    "A PAINT  X ENTER LOT",
    "CLEAR PLOT / A BUILD / X VISIT",
    "LOT LIMIT REACHED / X VISIT",
    "PLOT PAST TOWN EDGE / X VISIT",
    "LOT IN FOOTPRINT / X VISIT",
    "WATER IN FOOTPRINT / X VISIT",
    "ROAD IN FOOTPRINT / X VISIT",
    "LOT BUILT / X VISIT",
)


def rectangle_loop(name, width, cell, row_setup="", row_advance=""):
    """Iterate positive dimensions. A holds depth and FOOTPRINT_LAND the start."""
    return f"""
    sta({FOOTPRINT_ROWS})
    L('{name}_row');E(0xc2,0x20)
    {row_setup}
    W(0xad,{FOOTPRINT_LAND});E(0xaa,0xe2,0x20)
    W(0xad,{width});sta({FOOTPRINT_COLUMNS})
    L('{name}_cell');{cell}
    L('{name}_next');E(0xe8)
    W(0xad,{FOOTPRINT_COLUMNS});E(0x3a);sta({FOOTPRINT_COLUMNS});R(0xd0,'{name}_cell')
    W(0xad,{FOOTPRINT_ROWS});E(0x3a);sta({FOOTPRINT_ROWS});R(0xf0,'{name}_done')
    E(0xc2,0x20);W(0xad,{FOOTPRINT_LAND});E(0x18);W(0x69,24);sta({FOOTPRINT_LAND})
    {row_advance}
    E(0xe2,0x20);R(0x80,'{name}_row')
    L('{name}_done')
"""


def placement():
    """Validate every cell before any write to land or the lot table."""
    land, count, size, x, y = m33.LAND, m33.COUNT, m33.SIZE, m33.CX, m33.CY
    scan = f"""
    W(0xbd,{land});call('land_cell_reason');cmp({OCCUPIED});R(0xd0,'land_scan_try_reason');E(0x60)
    L('land_scan_try_reason');cmp(255);R(0xf0,'land_scan_next');st(TMP)
    W(0xad,{BUILD_REASON});E(0xc5,TMP);R(0x90,'land_scan_next');ld(TMP);sta({BUILD_REASON})"""
    fill = f"W(0xad,{m33.CODE});W(0x9d,{land})"
    return f"""
    L('land_validate');W(0xad,{count});cmp(16);R(0x90,'land_validate_width');imm({FULL});E(0x60)
    L('land_validate_width');W(0xad,{x});E(0x18);W(0x6d,{PLOT_WIDTH});st(TMP)
    W(0xad,{size});E(0xc5,TMP);R(0x90,'land_validate_edge')
    W(0xad,{y});E(0x18);W(0x6d,{PLOT_DEPTH});st(TMP)
    W(0xad,{size});E(0xc5,TMP);R(0xb0,'land_validate_scan')
    L('land_validate_edge');imm({EDGE});E(0x60)
    L('land_validate_scan');reg({BUILD_REASON},255);call('land_plot_start')
    {rectangle_loop("land_scan", PLOT_WIDTH, scan)}
    W(0xad,{BUILD_REASON});cmp(255);R(0xd0,'land_validated');imm({CLEAR})
    L('land_validated');E(0x60)

    L('land_cell_reason');cmp(80);R(0xb0,'land_cell_occupied')
    E(0x29,7);cmp(3);R(0xf0,'land_cell_water');cmp(5);R(0xb0,'land_cell_road');imm(255);E(0x60)
    L('land_cell_occupied');imm({OCCUPIED});E(0x60)
    L('land_cell_water');imm({WATER});E(0x60)
    L('land_cell_road');imm({ROAD});E(0x60)

    L('land_store_plot');call('land_plot_start')
    {rectangle_loop("land_fill", PLOT_WIDTH, fill)}
    E(0x60)
    L('land_plot_start');call('land_offset');E(0xc2,0x20,0x8a);sta({FOOTPRINT_LAND});E(0xe2,0x20)
    W(0xad,{PLOT_DEPTH});E(0x60)
"""


def rectangle_drawing():
    """Render a clipped rectangle or one departing/entering strip."""
    clip = ""
    for coord, dimension, offset, axis in ((m33.CX, PLOT_WIDTH, 2, "right"),
                                           (m33.CY, PLOT_DEPTH, 3, "bottom")):
        clip += f"""
    W(0xad,{coord});E(0x18);W(0x6d,{dimension});st(TMP)
    W(0xad,{m33.SIZE});E(0xc5,TMP);R(0x90,'land_clip_{axis}');ld(TMP)
    L('land_clip_{axis}');sta({NEW_RECT + offset})
"""
    cell = f"W(0xbd,{m33.LAND});E(0x18,0x69,128);sta(0x2118);W(0xad,{FOOTPRINT_PALETTE});sta(0x2119)"
    row_setup = f"W(0xad,{FOOTPRINT_MAP});sta(0x2116)"
    row_advance = f"W(0xad,{FOOTPRINT_MAP});E(0x18);W(0x69,32);sta({FOOTPRINT_MAP})"
    return f"""
    L('land_prepare_rect')
    E(0xc2,0x20);W(0xad,{m33.CX});sta({NEW_RECT});E(0xe2,0x20)
    {clip}
    E(0x60)

    L('land_cache_rect');E(0xc2,0x20);W(0xad,{NEW_RECT});sta({OLD_RECT})
    W(0xad,{NEW_RECT+2});sta({OLD_RECT+2});E(0xe2,0x20,0x60)
    L('land_clear_plot');imm({GROUND});R(0x80,'land_draw_old_palette')
    L('land_draw_old');W(0xad,{OLD_PALETTE})
    L('land_draw_old_palette');sta({FOOTPRINT_PALETTE});W(0xa2,0);call('land_copy_rect');jmp('land_render_rect')
    L('land_copy_rect');E(0xc2,0x20);W(0xbd,{OLD_RECT});sta({DRAW_RECT})
    W(0xbd,{OLD_RECT+2});sta({DRAW_RECT+2});E(0xe2,0x20,0x60)

    # X names the rectangle to draw, Y the other rectangle. The two
    # rectangles differ by at most one cell at each end of the moving axis.
    L('land_draw_strip');call('land_copy_rect');W(0xad,{STRIP_AXIS})
    R(0xf0,'land_strip_compare');E(0xe8,0xc8)
    L('land_strip_compare');W(0xbd,{OLD_RECT});W(0xd9,{OLD_RECT})
    R(0x90,'land_strip_start')
    W(0xbd,{OLD_RECT+2});W(0xd9,{OLD_RECT+2})
    R(0x90,'land_strip_empty');R(0xf0,'land_strip_empty')
    W(0xb9,{OLD_RECT+2});st(TMP);W(0xa2,0);R(0x80,'land_strip_trim')
    L('land_strip_start');W(0xb9,{OLD_RECT});st(TMP);W(0xa2,2)
    L('land_strip_trim');W(0xad,{STRIP_AXIS});R(0xf0,'land_strip_trim_axis');E(0xe8)
    L('land_strip_trim_axis');ld(TMP);W(0x9d,{DRAW_RECT});R(0x80,'land_render_rect')
    L('land_strip_empty');E(0x60)

    L('land_render_rect')
    W(0xad,{DRAW_RECT+2});E(0x38);W(0xed,{DRAW_RECT});sta({FOOTPRINT_WIDTH})
    # y*24+x indexes terrain, y*32+x+65 addresses its tilemap word.
    E(0xc2,0x20);W(0xad,{DRAW_RECT+1});W(0x29,255);E(0x0a,0x0a,0x0a);sta({FOOTPRINT_LAND})
    E(0x0a,0x0a);sta({FOOTPRINT_MAP});E(0x38);W(0xed,{FOOTPRINT_LAND});sta({FOOTPRINT_LAND})
    W(0xad,{DRAW_RECT});W(0x29,255);E(0x18);W(0x6d,{FOOTPRINT_LAND});sta({FOOTPRINT_LAND})
    W(0xad,{DRAW_RECT});W(0x29,255);E(0x18);W(0x6d,{FOOTPRINT_MAP});E(0x18);W(0x69,65);sta({FOOTPRINT_MAP})
    E(0xe2,0x20);W(0xad,{DRAW_RECT+3});E(0x38);W(0xed,{DRAW_RECT+1})
    {rectangle_loop("land_render", FOOTPRINT_WIDTH, cell, row_setup, row_advance)}
    E(0x60)
"""


def preview_controls():
    """Maintain the visible preview and handle SELECT only for build brushes."""
    brush = m33.BRUSH
    return f"""
    L('land_clear_cursor');reg(0x2100,128)
    W(0xad,{brush});cmp(16);R(0xb0,'land_clear_plot_jump');imm({GROUND});jmp('land_draw_cell')
    L('land_clear_plot_jump');jmp('land_clear_plot')
    L('land_before_move');W(0xad,{brush});cmp(16);R(0x90,'land_clear_cursor');E(0x60)

    L('land_move_cursor');W(0xad,{brush});cmp(16);R(0xb0,'land_move_footprint')
    imm({GOLD});call('land_draw_cell');jmp('unblank')
    L('land_move_footprint');call('land_validate');call('land_blank_with_status')
    call('land_prepare_rect');call('land_status_palette');st(TMP)
    W(0xad,{OLD_PALETTE});E(0xc5,TMP);R(0xd0,'land_move_redraw')
    reg({STRIP_AXIS},0);W(0xad,{m33.CX});st(TMP);W(0xad,{OLD_RECT});E(0xc5,TMP)
    R(0xd0,'land_move_strips');reg({STRIP_AXIS},1)
    L('land_move_strips');reg({FOOTPRINT_PALETTE},{GROUND})
    W(0xa2,0);W(0xa0,4);call('land_draw_strip')
    W(0xad,{OLD_PALETTE});sta({FOOTPRINT_PALETTE});W(0xa2,4);W(0xa0,0);call('land_draw_strip')
    call('land_cache_rect');jmp('unblank')
    L('land_move_redraw');call('land_clear_plot');call('land_draw_new');jmp('unblank')

    L('land_refresh_brush');W(0xad,{brush});cmp(16);R(0xb0,'land_refresh_plot')
    W(0xad,{BUILD_STATUS});R(0xf0,'land_refresh_cursor');call('land_paint_footer')
    imm({ORDINARY});call('land_status_set')
    L('land_refresh_cursor');imm({GOLD});jmp('land_draw_cell')
    L('land_refresh_plot');W(0xad,{BUILD_STATUS});R(0xd0,'land_refresh_preview');call('land_build_footer')
    L('land_refresh_preview');call('land_validate');call('land_status_set');call('land_prepare_rect')
    L('land_draw_new');call('land_status_palette');sta({OLD_PALETTE})
    call('land_cache_rect');jmp('land_draw_old')

    L('land_build_invalid');call('land_blank_with_status');call('land_status_palette');st(TMP)
    W(0xad,{OLD_PALETTE});E(0xc5,TMP);R(0xf0,'land_build_finish')
    ld(TMP);sta({OLD_PALETTE});call('land_draw_old');R(0x80,'land_build_finish')
    L('land_build_complete');imm({BUILT});call('land_blank_with_status')
    reg({OLD_PALETTE},{GOLD});call('land_draw_old')
    L('land_build_finish');jmp('unblank')

    L('land_status_palette');W(0xad,{BUILD_STATUS});cmp({CLEAR});R(0xf0,'land_status_gold')
    cmp({BUILT});R(0xf0,'land_status_gold');imm({RED});E(0x60)
    L('land_status_gold');imm({GOLD});E(0x60)
    L('land_blank_with_status');st(TMP);reg(0x2100,128);ld(TMP);jmp('land_status_set')

    L('land_resize');W(0xa2,0);ld(EH);E(0x29,15)
    cmp(1);R(0xf0,'land_plot_inc');cmp(2);R(0xf0,'land_plot_dec')
    E(0xe8);cmp(4);R(0xf0,'land_plot_inc');cmp(8);R(0xf0,'land_plot_dec');E(0x60)
    L('land_plot_inc');W(0xbd,{PLOT_WIDTH});cmp({PLOT_MAX});R(0xb0,'land_plot_no_resize')
    E(0x1a);R(0x80,'land_plot_resize')
    L('land_plot_dec');W(0xbd,{PLOT_WIDTH});cmp({PLOT_MIN});R(0x90,'land_plot_no_resize')
    R(0xf0,'land_plot_no_resize');E(0x3a)
    L('land_plot_resize');W(0x9d,{PLOT_WIDTH})
    call('land_validate');call('land_blank_with_status')
    call('land_clear_plot');call('land_dimension_digits')
    call('land_prepare_rect');call('land_draw_new');jmp('unblank')
    L('land_plot_no_resize');E(0x60)
"""


def footer():
    a33 = m33.a33
    paint_help = a33.words("L/R BRUSH   B BACK")
    build_help = a33.words("      HOLD SELECT  D-PAD SIZE")
    return f"""
    L('land_editor_init');reg({PLOT_WIDTH},{PLOT_MIN});reg({PLOT_DEPTH},{PLOT_MIN})
    # Clear the old sidebar 3X3 label. Terrain ends at column 24.
    addr(24*32+26);W(0xa2,0);imm(0);call('land_footer_char')
    call('land_footer_char');jmp('land_footer_char')

    L('land_build_footer');W(0xa2,'land_build_help');call('land_display_footer');jmp('land_dimension_digits')
    L('land_paint_footer');W(0xa2,'land_paint_help')
    L('land_display_footer');addr({DIMENSION_MAP_ROW}*32);reg(0x4304,0)
    E(0xc2,0x20,0x8a);sta(0x4302);W(0xa9,64);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);E(0x60)

    L('land_dimension_digits');addr({DIMENSION_MAP_ROW}*32);W(0xa2,0)
    W(0xad,{PLOT_WIDTH});call('land_dimension_number')
    imm({a33.tile('X')});call('land_footer_char')
    W(0xad,{PLOT_DEPTH});call('land_dimension_number')
    L('land_pad_dimensions');W(0xe0,5);R(0xf0,'land_digits_done')
    imm(0);call('land_footer_char');R(0x80,'land_pad_dimensions')
    L('land_digits_done');E(0x60)
    L('land_dimension_number');cmp(10);R(0x90,'land_one_digit')
    imm({a33.tile('1')});call('land_footer_char');imm(0)
    L('land_one_digit');E(0x18,0x69,{a33.tile('0')})
    L('land_footer_char');sta(0x2118);W(0x9c,0x2119);E(0xe8,0x60)
    L('land_paint_help');a.b.extend({paint_help!r})
    L('land_build_help');a.b.extend({build_help!r})
"""


def finish_plots(source, enhanced):
    def replace(before, after, count=1):
        nonlocal source
        assert source.count(before) == count, (before, source.count(before), count)
        source = source.replace(before, after)

    title = "BORE 1 SA1" if enhanced else "BORE 1 ISO"
    replace(f"b'{title} M37'", f"b'{title} M38'")
    replace("call('land_preview_palette');call('land_draw_map')",
            "call('land_preview_palette');call('land_editor_init');call('land_draw_map')")
    replace("L('land_move');ld(EH);",
            f"L('land_move');W(0xad,{m33.BRUSH});cmp(16);R(0x90,'land_move_dpad');"
            "ld(JH);E(0x29,32);R(0xf0,'land_move_dpad');jmp('land_resize');L('land_move_dpad');ld(EH);")
    for position in (m33.CX, m33.CY):
        replace(f"call('land_clear_cursor');W(0xad,{position});",
                f"call('land_before_move');W(0xad,{position});", count=2)
    replace("L('land_place_ok');call('land_offset');", "L('land_place_ok');")
    stores = "".join(f"    W(0x9d,{m33.LAND + row * 24 + column})\n"
                     for row in range(3) for column in range(3))
    replace(stores, "    call('land_store_plot')\n")
    replace(f"imm(3);W(0x9d,{m33.LOTS+2});W(0x9d,{m33.LOTS+3});",
            f"W(0xad,{PLOT_WIDTH});W(0x9d,{m33.LOTS+2});"
            f"W(0xad,{PLOT_DEPTH});W(0x9d,{m33.LOTS+3});")

    # Keep the palette upload and status DMA from M37. Replace their text data
    # and the fixed-shape validation, drawing and input around them.
    previous_preview = m37.preview_renderer()
    palette = previous_preview[:previous_preview.index("    L('land_clear_cursor')")]
    status = previous_preview[previous_preview.index("    L('land_status_set')"):
                              previous_preview.index("    L('land_draw_footprint')")]
    blocked = previous_preview[previous_preview.index("    L('land_blocked_palette')"):]
    rows = b"".join(m33.a33.words(row) for row in STATUS_ROWS)
    new_preview = (palette + status + f"    L('land_status_rows');a.b.extend({rows!r})\n" + blocked
                   + rectangle_drawing() + preview_controls() + footer())
    replace(m37.placement_validation() + previous_preview, placement() + new_preview)
    return source


@functools.lru_cache(maxsize=2)
def build(enhanced):
    with m36._build_lock:
        original = m35.transform

        def transform(source, enhanced=False):
            source = m36.finish_world_palette(original(source, enhanced), enhanced)
            source = m37.finish_construction(source, enhanced)
            return finish_plots(source, enhanced)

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
        path = output / f"bore1-m38-{label}.sfc"
        path.write_bytes(rom)
        print(f"{path.name}  {len(rom)} bytes  SHA-256 {hashlib.sha256(rom).hexdigest()}", flush=True)
