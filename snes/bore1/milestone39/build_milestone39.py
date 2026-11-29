#!/usr/bin/env python3
"""Build the M39 construction-space finder over the preserved M38 ROM source."""
import argparse
import functools
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "milestone38"))
import build_milestone38 as m38

m35, m33 = m38.m35, m38.m33
BUILD_STATUS, PLOT_WIDTH, PLOT_DEPTH = m38.BUILD_STATUS, m38.PLOT_WIDTH, m38.PLOT_DEPTH
NO_SPACE = len(m38.STATUS_ROWS)
STATUS_ROWS = (*m38.STATUS_ROWS, "NO SPACE FOR THIS PLOT / X VISIT")
BUILD_HELP = "      SELECT D-PAD SIZE / A FIND"
# Dedicated transient storage. The two coordinates of each position are adjacent.
FIND_ORIGIN, FIND_BEST = 0x183, 0x185
FIND_MAX_X, FIND_MAX_Y = 0x187, 0x188
FIND_DISTANCE, FIND_ROW_DISTANCE, FIND_SCORE = 0x189, 0x18A, 0x18B


def finder():
    x, y = m33.CX, m33.CY
    # Carry after subtraction tells whether the 8-bit difference needs negation.
    def distance(axis, coord, origin):
        return f"""
    W(0xad,{coord});E(0x38);W(0xed,{origin});R(0xb0,'land_abs_{axis}')
    E(0x49,255,0x1a);L('land_abs_{axis}')
"""

    candidate_cell = f"""
    W(0xbd,{m33.LAND});call('land_cell_reason');cmp(255);R(0xd0,'land_candidate_blocked')"""
    return f"""
    L('land_find');call('land_validate');cmp({m38.CLEAR});R(0xf0,'land_find_stay')
    cmp({m38.FULL});R(0xd0,'land_find_start')
    L('land_find_stay');jmp('land_build_invalid')
    L('land_find_start');E(0xc2,0x20);W(0xad,{x});sta({FIND_ORIGIN});E(0xe2,0x20)
    W(0xad,{m33.SIZE});E(0x38);W(0xed,{PLOT_WIDTH});sta({FIND_MAX_X})
    W(0xad,{m33.SIZE});E(0x38);W(0xed,{PLOT_DEPTH});sta({FIND_MAX_Y})
    reg({FIND_DISTANCE},255);W(0x9c,{y})
    L('land_find_row');{distance('y', y, FIND_ORIGIN+1)}
    sta({FIND_ROW_DISTANCE});W(0x9c,{x})
    L('land_find_column');{distance('x', x, FIND_ORIGIN)}
    st(TMP);W(0xad,{FIND_ROW_DISTANCE});E(0xc5,TMP);R(0xb0,'land_find_score');ld(TMP)
    L('land_find_score');cmp(0);R(0xf0,'land_find_next')
    W(0xa2,0);W(0xdd,{FIND_DISTANCE});R(0xb0,'land_find_next');sta({FIND_SCORE})
    call('land_candidate');R(0x90,'land_find_next')
    E(0xc2,0x20);W(0xad,{x});sta({FIND_BEST});E(0xe2,0x20)
    W(0xad,{FIND_SCORE});sta({FIND_DISTANCE});cmp(1);R(0xf0,'land_find_found')
    L('land_find_next');W(0xa2,0);W(0xad,{x});W(0xdd,{FIND_MAX_X});R(0xf0,'land_find_next_row')
    E(0x1a);sta({x});jmp('land_find_column')
    L('land_find_next_row');W(0xad,{y});W(0xdd,{FIND_MAX_Y});R(0xf0,'land_find_done')
    E(0x1a);sta({y});jmp('land_find_row')
    L('land_find_done');W(0xad,{FIND_DISTANCE});cmp(255);R(0xd0,'land_find_found')
    E(0xc2,0x20);W(0xad,{FIND_ORIGIN});sta({x});E(0xe2,0x20)
    imm({NO_SPACE});jmp('land_build_invalid')
    L('land_find_found');E(0xc2,0x20);W(0xad,{FIND_BEST});sta({x});E(0xe2,0x20)
    imm({m38.CLEAR});call('land_blank_with_status');call('land_prepare_rect');jmp('land_move_redraw')

    # Candidate origins already fit. Reuse the placement classifier, exiting
    # immediately on the first blocker. SEC/CLC return suitability to the caller.
    L('land_candidate');call('land_plot_start')
    {m38.rectangle_loop("land_candidate_scan", PLOT_WIDTH, candidate_cell)}
    E(0x38,0x60);L('land_candidate_blocked');E(0x18,0x60)
"""


def glyphs(rows):
    """Remove the known-zero high byte from each map word of a 32-column row."""
    words = b"".join(m33.a33.words(row) for row in rows)
    assert all(len(row) <= 32 for row in rows) and not any(words[1::2])
    return words[::2]


def finish_finder(source, enhanced):
    def replace(before, after):
        nonlocal source
        assert source.count(before) == 1, before
        source = source.replace(before, after)

    title = "BORE 1 SA1" if enhanced else "BORE 1 ISO"
    replace(f"b'{title} M38'", f"b'{title} M39'")
    # land_place is reached only for a build brush and a rising A edge.
    replace("L('land_place');call('land_validate')",
            "L('land_place');ld(JH);E(0x29,32);R(0xf0,'land_place_normal');"
            "jmp('land_find');L('land_place_normal');call('land_validate')")

    # Both old DMA paths also reset the source bank for subsequent menus.
    old_status = m38.m37.preview_renderer()
    status_transfer = old_status[old_status.index("    L('land_status_draw')"):
                                 old_status.index("    L('land_draw_footprint')")]
    replace(status_transfer, f"""
    L('land_status_draw');ld(TMP);sta({BUILD_STATUS});addr({m38.STATUS_MAP_ROW}*32)
    W(0xad,{BUILD_STATUS});E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x18)
    W(0x69,'land_status_rows');E(0xaa,0xe2,0x20);jmp('land_upload_text')

""".lstrip("\n"))
    old_footer = m38.footer()
    footer_transfer = old_footer[old_footer.index("    L('land_display_footer')"):
                                 old_footer.index("    L('land_dimension_digits')")]
    replace(footer_transfer, f"""
    L('land_display_footer');addr({m38.DIMENSION_MAP_ROW}*32)
    L('land_upload_text');W(0x9c,0x4304);W(0xa0,32)
    L('land_upload_glyph');W(0xbd,0);sta(0x2118);W(0x9c,0x2119)
    E(0xe8,0x88);R(0xd0,'land_upload_glyph');E(0x60)

""".lstrip("\n"))
    for label, old_rows, rows in (
        ("land_status_rows", m38.STATUS_ROWS, STATUS_ROWS),
        ("land_paint_help", ("L/R BRUSH   B BACK",), ("L/R BRUSH   B BACK",)),
        ("land_build_help", ("      HOLD SELECT  D-PAD SIZE",), (BUILD_HELP,)),
    ):
        old_words = b"".join(m33.a33.words(row) for row in old_rows)
        replace(f"L('{label}');a.b.extend({old_words!r})",
                f"L('{label}');a.b.extend({glyphs(rows)!r})")
    irq = "    L('irq');E(0x40)"
    replace(irq, finder() + irq)
    return source


@functools.lru_cache(maxsize=2)
def build(enhanced):
    with m38.m36._build_lock:
        original = m35.transform

        def transform(source, enhanced=False):
            source = m38.m36.finish_world_palette(original(source, enhanced), enhanced)
            source = m38.m37.finish_construction(source, enhanced)
            return finish_finder(m38.finish_plots(source, enhanced), enhanced)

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
        path = output / f"bore1-m39-{label}.sfc"
        path.write_bytes(rom)
        print(f"{path.name}  {len(rom)} bytes  SHA-256 {hashlib.sha256(rom).hexdigest()}", flush=True)
