#!/usr/bin/env python3
"""Exercise M38 construction and cold saves through a real Snes9x controller."""
import argparse
import ctypes as C
import json
from pathlib import Path
import struct
import subprocess
import sys

PREVIOUS = Path(__file__).resolve().parents[1] / "milestone36"
sys.path.insert(0, str(PREVIOUS))
from smoke_snes9x import (  # noqa: E402
    Snes9x as BaseSnes9x, require, sha, FLOW, SELECTED, TOWN, ZOOM, CAMERA_X, CAMERA_Y,
    BRUSH, LAND, PX, PY, SCENE, APPEARANCE, HOME, CURRENT_LOT, LOT_COUNT,
    play as previous_play,
)

STATUS = 0x169
CURSOR_X, CURSOR_Y = 0x140, 0x141
LOTS = 0xA40
PLOT_WIDTH, PLOT_DEPTH = 0x173, 0x174
TERRAIN_SIZE, TERRAIN_MAP_ORIGIN, TILEMAP_STRIDE = 24, 65, 32
GROUND_PALETTE, CLEAR_PALETTE, BLOCKED_PALETTE = 4, 5, 6


class Snes9x(BaseSnes9x):
    def vram(self):
        # The pinned Snes9x snapshot exposes a 64 KiB VRA block. Observe it
        # without loading a snapshot or advancing gameplay.
        size = self.core.retro_serialize_size()
        state = C.create_string_buffer(size)
        require(self.core.retro_serialize(state, size), "Could not observe tilemap VRAM")
        payload = state.raw
        marker = b"VRA:065536:"
        require(payload.count(marker) == 1, "Missing Snes9x VRAM snapshot block")
        start = payload.index(marker) + len(marker)
        vram = payload[start:start + 65536]
        require(len(vram) == 65536, "Incomplete Snes9x VRAM snapshot block")
        return vram

    def require_terrain_preview(self, label, x, y, width, depth, palette):
        vram = self.vram()
        for row in range(TERRAIN_SIZE):
            for column in range(TERRAIN_SIZE):
                land = self.byte(LAND + row * TERRAIN_SIZE + column)
                tile = (land + 128) & 0xFF
                inside = x <= column < x + width and y <= row < y + depth
                expected = tile | ((palette if inside else GROUND_PALETTE) << 10)
                address = TERRAIN_MAP_ORIGIN + row * TILEMAP_STRIDE + column
                actual, = struct.unpack_from("<H", vram, 2 * address)
                require(actual == expected,
                        f"{label}: terrain tile ({column},{row}) is ${actual:04X}, "
                        f"expected ${expected:04X}")

    def life(self):
        state = super().life()
        # Compare the complete saved terrain, all sixteen lot records and the
        # count after a fresh process. Two sample terrain cells cannot establish
        # rectangular geometry survived Continue.
        state["land_record"] = bytes(self.byte(LAND + n) for n in range(0x2C1)).hex()
        home = self.byte(HOME)
        require(home < self.byte(LOT_COUNT) <= 16, "Saved home is outside the lot table")
        state["home_dimensions"] = [self.byte(LOTS + 8 * home + n) for n in (2, 3)]
        return state


def play(args, core, report):
    if args.resume:
        # The existing cold-start checks compare home, town, current lot,
        # appearance, exact terrain, built residence and player position.
        previous_play(args, core, report)
        require(report["restored_life"]["home_dimensions"] == [4, 3],
                "The constructed 4x3 residence did not survive Continue")
        return

    def check(name, flow):
        return core.checkpoint(name, flow, report, args.output)

    def context():
        return [core.byte(SELECTED), core.byte(ZOOM),
                core.byte(CAMERA_X), core.byte(CAMERA_Y)]

    def land_snapshot():
        return bytes(core.byte(LAND + n) for n in range(0x2C1))

    def status(value, label):
        require(core.byte(STATUS) == value,
                f"{label}: construction status {core.byte(STATUS)}, expected {value}")
        check(label, 17)

    core.run(750)
    check("title", 1)
    core.tap("START")
    check("main-menu", 2)
    core.tap("A")
    check("play", 3)
    core.tap("DOWN")
    core.tap("A")
    check("new-player", 4)
    core.tap("A")
    check("appearance-presets", 5)
    core.tap("DOWN")
    core.tap("DOWN")
    core.tap("A")
    check("town-selector", 13)
    require(core.byte(APPEARANCE) == 2, "Appearance preset 2 did not take effect")
    for _ in range(4):
        core.tap("DOWN")
    core.tap("A")
    check("atlas", 14)
    require(core.byte(TOWN) == 4, "Wrong neighborhood")

    core.tap("R")
    zoom_image = check("atlas-closeup", 14)
    focus = context()
    require(focus[1] == 1, "Close-up did not engage")
    direction = "RIGHT" if focus[2] < 12 else "LEFT"
    core.tap("SELECT", direction)
    pan_image = check("atlas-pan", 14)
    panned = context()
    require(panned[2:] != focus[2:] and pan_image != zoom_image
            and panned[0] == focus[0], "Pan did not move independently of selection")

    # All three editor exits preserve a deliberate off-center close-up.
    for button in ("B", "Y", "START"):
        core.tap("Y")
        check(f"editor-before-{button.lower()}", 17)
        core.tap(button)
        check(f"atlas-after-{button.lower()}", 14)
        require(context() == panned, f"Leaving the editor with {button} lost atlas context")
    report["camera"] = {"focus": focus, "pan": panned, "editor_returns": ["B", "Y", "START"]}

    core.tap("Y")
    check("land-editor", 17)
    require(core.byte(LAND) == 0, "Expected empty initial terrain")
    for _ in range(5):
        core.tap("R")
    require(core.byte(BRUSH) == 5, "Wrong road brush")
    core.tap("A")
    require(core.byte(LAND) == 5, "Road paint did not change the terrain")
    for _ in range(11):
        core.tap("R")
    require(core.byte(BRUSH) == 16, "Residential construction brush did not engage")
    status(6, "blocked-road-preview")
    before = land_snapshot()
    core.tap("A")
    status(6, "blocked-road-attempt")
    require(land_snapshot() == before, "Rejected construction changed land or lots")

    # Resize using only controller input, then build exactly a 4x3 residence.
    core.tap("RIGHT")
    core.tap("DOWN")
    core.tap("DOWN")
    require((core.byte(CURSOR_X), core.byte(CURSOR_Y)) == (1, 2), "Wrong construction cursor")
    status(1, "valid-residence-preview")
    require((core.byte(PLOT_WIDTH), core.byte(PLOT_DEPTH)) == (3, 3),
            "Construction did not start at 3x3")
    check("default-plot-size", 17)
    core.require_terrain_preview("default plot", 1, 2, 3, 3, CLEAR_PALETTE)
    before = land_snapshot()
    core.tap("SELECT", "RIGHT")
    require((core.byte(PLOT_WIDTH), core.byte(PLOT_DEPTH)) == (4, 3),
            "SELECT + RIGHT did not resize the plot to 4x3")
    require((core.byte(CURSOR_X), core.byte(CURSOR_Y)) == (1, 2),
            "Resizing moved the construction cursor")
    require(land_snapshot() == before, "Resizing changed terrain or lots")
    check("rectangular-residence-preview", 17)
    core.require_terrain_preview("widened plot", 1, 2, 4, 3, CLEAR_PALETTE)

    core.tap("SELECT", "LEFT")
    require((core.byte(PLOT_WIDTH), core.byte(PLOT_DEPTH)) == (3, 3),
            "SELECT + LEFT did not shrink the plot to 3x3")
    core.require_terrain_preview("shrunken plot", 1, 2, 3, 3, CLEAR_PALETTE)
    core.tap("LEFT")
    core.require_terrain_preview("moved plot", 0, 2, 3, 3, CLEAR_PALETTE)
    core.tap("RIGHT")
    core.tap("SELECT", "RIGHT")
    core.require_terrain_preview("restored plot", 1, 2, 4, 3, CLEAR_PALETTE)
    require(land_snapshot() == before, "Moving and resizing the preview changed terrain or lots")
    require(core.byte(LOT_COUNT) == 1, "Expected one starter lot")
    core.tap("A")
    status(7, "residence-built")
    after = land_snapshot()
    changed = [n for n in range(576) if before[n] != after[n]]
    expected = [49, 50, 51, 52, 73, 74, 75, 76, 97, 98, 99, 100]
    require(changed == expected, f"Construction changed unexpected terrain cells: {changed}")
    require(all(after[n] == 81 for n in expected) and core.byte(LOT_COUNT) == 2,
            "Constructed residence has the wrong cells or lot count")
    require([core.byte(LOTS + 8 + n) for n in range(4)] == [1, 2, 4, 3],
            "Lot record does not contain the constructed rectangle")
    core.require_terrain_preview("built residence", 1, 2, 4, 3, CLEAR_PALETTE)
    core.tap("A")
    status(4, "blocked-existing-residence")
    require(land_snapshot() == after, "Repeated construction altered an existing residence")
    core.require_terrain_preview("occupied plot", 1, 2, 4, 3, BLOCKED_PALETTE)

    # The 16-cell town clips the four-wide plot to three columns at x=13
    # and one column at x=15. Check the full map for departing highlights.
    for _ in range(12):
        core.tap("RIGHT")
    core.require_terrain_preview("first clipped plot", 13, 2, 3, 3, BLOCKED_PALETTE)
    for _ in range(2):
        core.tap("RIGHT")
    status(3, "blocked-town-edge")
    core.require_terrain_preview("clipped town edge", 15, 2, 1, 3, BLOCKED_PALETTE)
    core.tap("A")
    require(land_snapshot() == after, "Edge construction changed land")
    core.require_terrain_preview("rejected edge construction", 15, 2, 1, 3, BLOCKED_PALETTE)
    core.tap("B")
    check("edited-atlas", 14)
    require(context() == panned, "Construction lost the retained atlas camera")

    # Also retain a non-home selection, then move into that new residence.
    core.tap("DOWN")
    require(core.byte(SELECTED) == 1, "Could not select newly built lot")
    selected_context = context()
    core.tap("Y")
    require((core.byte(PLOT_WIDTH), core.byte(PLOT_DEPTH)) == (3, 3),
            "Reopening the editor did not reset the plot size")
    core.tap("B")
    check("selected-residence-return", 14)
    require(context() == selected_context, "Editor return reset selection to the owned home")
    core.tap("A")
    check("home", 0)
    require((core.byte(SCENE), core.byte(HOME), core.byte(CURRENT_LOT),
             core.byte(APPEARANCE)) == (0, 1, 1, 2), "Wrong home or appearance after move-in")
    report["construction"] = {"road_rejected": True, "occupied_rejected": True,
                              "edge_rejected": True, "changed_cells": changed,
                              "dimensions": [4, 3], "resize_kept_cursor_and_terrain": True,
                              "editor_reentry_reset_size": True,
                              "atlas_context_preserved": True}

    worker = core.worker() if args.rom.read_bytes()[0x7FD5] == 0x23 else None
    before_position = [core.byte(PX), core.byte(PY)]
    core.run(20, "RIGHT")
    core.run(20)
    require(before_position != [core.byte(PX), core.byte(PY)], "Room movement had no effect")
    check("home-after-walking", 0)
    if worker:
        after_worker = core.worker()
        require(worker["order"] != after_worker["order"], "SA-1 worker did not respond to movement")
        report["sa1_worker"] = {"before": worker, "after": after_worker}

    core.tap("START")
    check("pause", 10)
    old_battery = core.save_ram()
    core.tap("DOWN")
    core.tap("A")
    battery = core.save_ram()
    require(battery and battery != old_battery, "Save command did not update battery RAM")
    (args.output / "cartridge.srm").write_bytes(battery)
    report["battery_sha256"] = sha(battery)
    saved = core.life()
    (args.output / "saved-life.json").write_text(json.dumps(saved) + "\n")
    report["saved_life"] = saved
    report["audio"] = core.audio_report()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", type=Path, required=True)
    parser.add_argument("--rom", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--region", choices=("ntsc", "pal"), required=True)
    parser.add_argument("--resume", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    report = {"passed": False, "milestone": 38, "region": args.region, "screens": {}}
    path = args.output / ("continue.json" if args.resume else "system.json")
    try:
        report.update(rom_sha256=sha(args.rom.read_bytes()), core_sha256=sha(args.core.read_bytes()))
        core = Snes9x(args)
        try:
            play(args, core, report)
        finally:
            core.close()
        if not args.resume:
            subprocess.run([sys.executable, __file__, *sys.argv[1:], "--resume"], check=True)
            report["fresh_process_continue"] = json.loads((args.output / "continue.json").read_text())
        report["passed"] = True
    except Exception as exc:
        report["error"] = str(exc)
        raise
    finally:
        path.write_text(json.dumps(report, indent=2) + "\n")
    print(f"M38 Snes9x {args.region.upper()} passed: {path}", flush=True)


if __name__ == "__main__":
    main()
