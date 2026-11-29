#!/usr/bin/env python3
"""Play Blank Town growth and cold Continue in the Snes9x libretro core."""
import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys


HERE = Path(__file__).resolve().parent
M39_SMOKE = HERE.parent / "milestone39/smoke_snes9x.py"
spec = importlib.util.spec_from_file_location("bore1_m39_system", M39_SMOKE)
legacy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(legacy)
editor = legacy.previous
require, sha = legacy.require, legacy.sha
SIZE = legacy.TOWN_SIZE
LEGACY_SHA256 = {
    0x20: "ed470f682cd4ab4cdd805480b0ac2d082ddfb415ebc55fe4b5f3db0c355535f8",
    0x23: "6a3ec3af06c2eda5c93cb466ca5037c78e4b97571af443aa0290a6613edf1b16",
}
sys.path.insert(0, str(HERE.parent / "milestone35/source/snes"))
import m34_atlas_art as atlas
from build_prototype import chars, fonts, planar

LOT_1 = 576 + 8


def repeat(core, button, count):
    for _ in range(count):
        core.tap(button)


def expect_text(vram, row, column, text):
    words = struct.unpack_from(f"<{len(text)}H", vram, 2 * (32 * row + column))
    expected = tuple(chars.index(char) for char in text)
    require(words == expected, f"Expected {text!r} at tilemap ({column},{row}), got {words}")
    for word in expected:
        char = chars[word]
        # The HUD font offsets the glyph one row and one column and uses
        # palette index 8 for the background, including the blank tile.
        rows = b"\x00" + fonts.get(char, bytes(7))
        glyph = planar([[1 if 1 <= x <= 5 and row & (32 >> x) else 8 for x in range(8)]
                        for row in rows])
        start = 0x4000 + 32 * word
        require(vram[start:start + 32] == glyph, f"Unreadable font glyph {char!r}")


def expect_hint(vram, size):
    labels = ("SEL&X ", "GROW  ") if size == 16 else ("24X24 ", "MAX   ")
    expect_text(vram, 17, 26, labels[0])
    expect_text(vram, 18, 26, labels[1])


def doubled_tile(tile):
    pixels = [
        [sum(((tile[16 * (bit // 2) + 2 * y + bit % 2] >> (7 - x)) & 1) << bit
             for bit in range(4)) for x in range(8)]
        for y in range(8)
    ]
    return b"".join(
        planar([[pixels[(top + y) // 2][(left + x) // 2] for x in range(8)] for y in range(8)])
        for top in (0, 8) for left in (0, 8))


def check_atlas(core, label, zoom, check, report):
    check(label, 14)
    require(core.byte(editor.ZOOM) == zoom, f"{label}: incorrect atlas scale")
    x, y = core.byte(editor.CAMERA_X), core.byte(editor.CAMERA_Y)
    expected_tiles = atlas.raster(core.land_record()[:576])
    if zoom:
        require(0 <= x <= 12 and 0 <= y <= 6, f"{label}: camera outside the atlas")
        expected_tiles = b"".join(
            doubled_tile(expected_tiles[32 * i:32 * (i + 1)])
            for row in range(y, y + 6) for i in range(24 * row + x, 24 * row + x + 12))
    vram = core.vram()
    actual_tiles = vram[0x5000:0x5000 + 9216]
    require(actual_tiles == expected_tiles, f"{label}: atlas graphics differ from current terrain")
    for row in range(12):
        offset = 2 * ((7 + row) * 32 + 4)
        actual = struct.unpack_from("<24H", vram, offset)
        tile = lambda column: ((row // 2 * 12 + column // 2) * 4 + (row % 2) * 2 + column % 2
                               if zoom else row * 24 + column)
        expected = tuple(0x1080 + tile(column) for column in range(24))
        require(actual == expected, f"{label}: incorrect atlas tilemap row {row}")
    report.setdefault("atlas", {})[label] = {
        "zoom": zoom, "camera": [x, y], "selected_lot": core.byte(editor.SELECTED),
        "tilemap_words_compared": 288, "graphics_bytes_compared": len(actual_tiles),
        "graphics_sha256": sha(actual_tiles),
    }


def start_blank_town(core, check):
    core.run(750)
    check("title", 1)
    core.tap("START")
    core.tap("A")
    core.tap("DOWN")
    core.tap("A")
    core.tap("A")
    check("appearance-presets", 5)
    repeat(core, "DOWN", 2)
    core.tap("A")
    check("town-selector", 13)
    repeat(core, "DOWN", 4)
    core.tap("A")
    check("compact-atlas", 14)
    require((core.byte(editor.TOWN), core.byte(editor.APPEARANCE), core.byte(SIZE)) == (4, 2, 16),
            "Expected compact Blank Town and appearance preset 2")
    core.tap("Y")
    check("compact-editor", 17)


def play_growth(args, core, report):
    def check(label, flow):
        core.checkpoint(label, flow, report, args.output)

    start_blank_town(core, check)
    repeat(core, "RIGHT", 15)
    repeat(core, "R", 5)
    core.tap("A")
    repeat(core, "DOWN", 15)
    repeat(core, "L", 3)
    core.tap("A")
    core.tap("LEFT")
    repeat(core, "R", 4)
    core.tap("A")
    core.tap("R")
    core.tap("A")
    core.tap("RIGHT")
    repeat(core, "R", 9)
    core.tap("SELECT", "RIGHT")
    require(core.cursor() == (15, 15) and core.byte(editor.BRUSH) == 16
            and core.byte(editor.STATUS) == 3
            and (core.byte(editor.PLOT_WIDTH), core.byte(editor.PLOT_DEPTH)) == (4, 3),
            "Expected 4x3 construction blocked by the compact edge")
    core.require_terrain_preview("compact plot", 15, 15, 1, 1, editor.BLOCKED_PALETTE)
    check("compact-edge", 17)
    compact_panel = core.vram()
    compact = core.land_record()
    require((compact[15], compact[24 * 15 + 14], compact[24 * 15 + 15],
             compact[575], compact[-1]) == (5, 14, 2, 112, 1),
            "Expected bare road, decorated avenue and sand at the compact boundary")
    old_battery = core.save_ram()
    core.tap("SELECT", "X")
    require(core.byte(SIZE) == 24,
            f"SELECT+X did not expand Blank Town: expected SIZE 24, got {core.byte(SIZE)}")
    expected = bytearray(compact)
    for y in range(24):
        for x in range(24):
            if x >= 16 or y >= 16:
                expected[24 * y + x] = 5 if y == 0 else 6 if x == 14 else 2
    require(core.land_record() == expected,
            "Growth did not preserve the compact terrain and lot table or add the expected outer terrain")
    require(core.save_ram() == old_battery, "Growth wrote battery RAM without an explicit Save Game")
    require(core.cursor() == (15, 15) and core.byte(editor.BRUSH) == 16
            and core.byte(editor.STATUS) == 1
            and (core.byte(editor.PLOT_WIDTH), core.byte(editor.PLOT_DEPTH)) == (4, 3),
            "Growth changed the selected plot or failed to refresh its placement status")
    core.require_terrain_preview("expanded plot", 15, 15, 4, 3, editor.CLEAR_PALETTE)
    check("expanded-editor", 17)
    expect_hint(compact_panel, 16)
    grown_panel = core.vram()
    expect_hint(grown_panel, 24)
    expect_text(compact_panel, 26, 0, "PLOT PAST TOWN EDGE / X VISIT")
    expect_text(grown_panel, 26, 0, "CLEAR PLOT / A BUILD / X VISIT")
    expect_text(grown_panel, 27, 0, "4X3   SELECT D-PAD SIZE / A FIND")
    core.tap("SELECT", "X")
    require(core.land_record() == expected and core.save_ram() == old_battery,
            "Repeating growth changed terrain, lots or battery RAM")
    report["growth"] = {"size_before": 16, "size_after": 24, "added_cells": 320,
                        "record_bytes_compared": len(expected), "battery_unchanged": True,
                        "road_extension": [16, 0, 23, 0], "avenue_extension": [14, 16, 14, 23],
                        "hint_before": ["SEL&X", "GROW"], "hint_after": ["24X24", "MAX"]}

    core.tap("RIGHT")
    repeat(core, "UP", 15)
    require(core.cursor() == (16, 0), "Could not reach the extended road")
    repeat(core, "R", 9)
    core.tap("A")
    expected[16] = 13
    require(core.land_record() == expected, "Tree brush did not decorate the extended road")
    check("extended-road-edit", 17)

    repeat(core, "DOWN", 15)
    repeat(core, "L", 6)
    require(core.cursor() == (16, 15) and core.byte(editor.BRUSH) == 1,
            "Could not select dirt on the new land")
    core.tap("A")
    expected[24 * 15 + 16] = 1
    require(core.land_record() == expected, "Dirt brush did not paint just the outer cell")
    repeat(core, "L", 3)
    core.tap("DOWN")
    require(core.cursor() == (16, 16) and core.byte(editor.BRUSH) == 16
            and core.byte(editor.STATUS) == 1, "Expected valid placement on the new land")
    core.require_terrain_preview("outer plot", 16, 16, 4, 3, editor.CLEAR_PALETTE)
    core.tap("A")
    cells = [24 * y + x for y in range(16, 19) for x in range(16, 20)]
    lot = [16, 16, 4, 3, 0, 0, 0, 0]
    for cell in cells:
        expected[cell] = 81
    expected[LOT_1:LOT_1 + 8] = bytes(lot)
    expected[-1] = 2
    require(core.land_record() == expected and core.byte(editor.STATUS) == 7,
            "Outer construction did not write the exact 4x3 residence")
    require(core.save_ram() == old_battery, "Painting or construction wrote battery RAM")
    core.require_terrain_preview("built outer plot", 16, 16, 4, 3, editor.CLEAR_PALETTE)
    check("outer-residence-built", 17)
    report["construction"] = {"changed_cells": cells, "lot_record": lot, "lot_count": 2}

    core.tap("B")
    check_atlas(core, "expanded-atlas-overview", 0, check, report)
    core.tap("DOWN")
    core.tap("R")
    require(core.byte(editor.SELECTED) == 1, "Atlas did not select the outer residence")
    check_atlas(core, "expanded-atlas-closeup", 1, check, report)
    core.tap("A")
    check("outer-home", 0)
    core.tap("START")
    check("outer-home-pause", 10)
    core.tap("DOWN")
    core.tap("A")
    battery = core.save_ram()
    require(battery and battery != old_battery, "Save Game did not update battery RAM")
    saved = core.life()
    require((saved["scene"], saved["town"], saved["home"], saved["current_lot"],
             saved["appearance"], saved["home_dimensions"]) == (0, 4, 1, 1, 2, [4, 3])
            and saved["land_record"] == expected.hex() and core.byte(SIZE) == 24,
            "The outer 4x3 residence and expected terrain were not saved")
    (args.output / "cartridge.srm").write_bytes(battery)
    (args.output / "saved-life.json").write_text(json.dumps(saved) + "\n")
    report["battery_sha256"] = sha(battery)
    report["saved_life"] = saved


def resume_town(args, core, report):
    def check(label, flow):
        core.checkpoint(label, flow, report, args.output)

    size = args.continue_size
    battery = (args.output / "cartridge.srm").read_bytes()
    expected_life = json.loads((args.output / "saved-life.json").read_text())
    core.restore_battery(battery)
    core.run(750)
    check("continue-title", 1)
    core.tap("START")
    check("continue-menu", 2)
    core.tap("A")
    core.tap("A")
    check("continued-home", 0)
    actual_life = core.life()
    require(actual_life == expected_life, "Cold Continue changed saved life or the full terrain/lot record")
    require(core.byte(SIZE) == size, f"Cold Continue restored SIZE {core.byte(SIZE)}, expected {size}")
    restored_land = core.land_record()
    require((restored_land[575] < 112) if size == 24 else (restored_land[575] == 112),
            "The last terrain cell disagrees with the restored town size")
    if size == 16:
        require(restored_land[0] == 5 and restored_land[LOT_1:LOT_1 + 8] == bytes((1, 0, 4, 3, 0, 0, 0, 0))
                and actual_life["home"] == actual_life["current_lot"] == 1,
                "The compact M39 road and constructed home were not restored")
    report.update(restored_life=actual_life, restored_size=size, battery_sha256=sha(battery))

    # Both routes save at the standard home spawn (15,15).
    require(core.byte(editor.PX) == 15, "Continued player is not aligned with the home doorway")
    for _ in range(90):
        if core.byte(editor.PY) == 19:
            break
        core.run(1, "DOWN")
    require(core.byte(editor.PY) == 19, "Continued player could not reach the doorway")
    core.run(12)
    core.tap("A")
    check_atlas(core, "continued-atlas-overview", 0, check, report)
    core.tap("R")
    check_atlas(core, "continued-atlas-closeup", 1, check, report)
    core.tap("Y")
    check("continued-editor", 17)
    expect_hint(core.vram(), size)
    repeat(core, "RIGHT", 24)
    repeat(core, "DOWN", 24)
    corner = size - 1
    require(core.cursor() == (corner, corner), f"Restored editor did not clamp at ({corner},{corner})")
    core.tap("R")
    core.tap("A")
    edited = bytearray(restored_land)
    edited[24 * corner + corner] = 1
    require(core.land_record() == edited and edited != restored_land,
            "Painting the restored boundary did not change exactly one cell to dirt")
    require(core.save_ram() == battery, "Editing after Continue rewrote the saved battery")
    check("continued-edit", 17)
    core.tap("B")
    check_atlas(core, "continued-edited-closeup", 1, check, report)
    core.tap("L")
    check_atlas(core, "continued-edited-overview", 0, check, report)
    report["post_continue_edit"] = {"cursor": [corner, corner], "terrain": 1,
                                    "battery_unchanged": True}


def run_route(args, script, rom, output, *flags):
    subprocess.run([sys.executable, str(script), "--core", str(args.core), "--rom", str(rom),
                    "--output", str(output), "--region", args.region, *flags], check=True)


def route_report(output, path, rom_sha256, core_sha256, region):
    report = json.loads((output / path).read_text())
    require(report["passed"] and report["rom_sha256"] == rom_sha256
            and report["core_sha256"] == core_sha256 and report["region"] == region,
            f"Unexpected emulator provenance for {output / path}")
    return report


def play_suite(args, report, cartridge):
    old_sha256 = sha(args.legacy_rom.read_bytes())
    require(old_sha256 == LEGACY_SHA256.get(cartridge[0x7fd5]),
            "--legacy-rom must be the hash-pinned M39 cartridge for the current ROM's mapper")
    digest = report["rom_sha256"]
    core = report["core_sha256"]

    growth = args.output / "growth"
    run_route(args, __file__, args.rom, growth, "--growth-only")
    played = route_report(growth, "system.json", digest, core, args.region)
    continued = route_report(growth, "continue.json", digest, core, args.region)
    require(played["battery_sha256"] == continued["battery_sha256"],
            "The expanded Continue used a different battery from the growth route")
    report["expanded_town"] = {"play": "growth/system.json", "continue": "growth/continue.json",
                               "battery_sha256": continued["battery_sha256"]}

    inherited = args.output / "inherited"
    run_route(args, M39_SMOKE, args.rom, inherited)
    for path in ("system.json", "continue.json", "find-and-build/system.json",
                 "find-and-build/continue.json"):
        route_report(inherited, path, digest, core, args.region)
    # The historical JSON says "milestone": 39 for its harness. Every route
    # here ran on the current cartridge identified by the top-level digest.
    report["inherited_routes"] = {"harness_milestone": 39, "cartridge_milestone": 40,
                                  "rom_sha256": digest, "report": "inherited/system.json"}

    fixture = args.output / "legacy-m39"
    run_route(args, M39_SMOKE, args.legacy_rom, fixture, "--find-and-build")
    old = route_report(fixture, "system.json", old_sha256, core, args.region)
    route_report(fixture, "continue.json", old_sha256, core, args.region)
    imported = args.output / "legacy-import"
    imported.mkdir(exist_ok=True)
    for name in ("cartridge.srm", "saved-life.json"):
        shutil.copy2(fixture / name, imported / name)
    run_route(args, __file__, args.rom, imported, "--continue-size", "16")
    new = route_report(imported, "continue.json", digest, core, args.region)
    require(old["battery_sha256"] == new["battery_sha256"],
            "The compact Continue used a different battery from the preserved M39 route")
    report["legacy_import"] = {"source_milestone": 39, "source_rom_sha256": old_sha256,
                               "source_report": "legacy-m39/system.json",
                               "continue": "legacy-import/continue.json",
                               "battery_sha256": new["battery_sha256"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", type=Path, required=True)
    parser.add_argument("--rom", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--region", choices=("ntsc", "pal"), required=True)
    parser.add_argument("--legacy-rom", type=Path, help="matching preserved M39 cartridge")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--growth-only", action="store_true", help="run only the growth and cold Continue route")
    mode.add_argument("--continue-size", type=int, choices=(16, 24), help=argparse.SUPPRESS)
    args = parser.parse_args()
    if not (args.growth_only or args.continue_size or args.legacy_rom):
        parser.error("--legacy-rom is required for the complete suite")
    args.output.mkdir(parents=True, exist_ok=True)
    report = {"passed": False, "harness_milestone": 40, "region": args.region, "screens": {}}
    path = args.output / ("continue.json" if args.continue_size else "system.json")
    try:
        cartridge = args.rom.read_bytes()
        digest = sha(cartridge)
        report.update(rom_sha256=digest, core_sha256=sha(args.core.read_bytes()))
        if digest in LEGACY_SHA256.values():
            report["cartridge_milestone"] = 39
        if args.growth_only or args.continue_size:
            core = legacy.Snes9x(args)
            try:
                if args.continue_size:
                    resume_town(args, core, report)
                else:
                    play_growth(args, core, report)
            finally:
                core.close()
            if args.growth_only:
                run_route(args, __file__, args.rom, args.output, "--continue-size", "24")
        else:
            play_suite(args, report, cartridge)
        report.setdefault("cartridge_milestone", 40)
        report["passed"] = True
    except Exception as exc:
        report["error"] = str(exc)
        raise
    finally:
        path.write_text(json.dumps(report, indent=2) + "\n")
    print(f"M40 Snes9x {args.region.upper()} passed: {path}", flush=True)


if __name__ == "__main__":
    main()
