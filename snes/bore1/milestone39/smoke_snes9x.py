#!/usr/bin/env python3
"""Check M39 nearest-space and construction alongside the M38 Snes9x playthrough."""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "bore1_m38_system", HERE.parent / "milestone38" / "smoke_snes9x.py")
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
require, sha = previous.require, previous.sha
TOWN_SIZE = 0x143


class Snes9x(previous.Snes9x):
    """Observe nearest-space searches driven by the controller."""

    def cursor(self):
        return self.byte(previous.CURSOR_X), self.byte(previous.CURSOR_Y)

    def land_record(self):
        return bytes(self.byte(previous.LAND + n) for n in range(0x2C1))

    def nearest(self, record, origin, width, depth, size):
        # Independent oracle: enumerate all legal origins, then sort by
        # distance/row/column. It reads terrain; no game search routine runs.
        def clear(x, y):
            return all(code < 80 and (code & 7) not in (3, 5, 6, 7)
                       for row in range(y, y + depth)
                       for code in record[row * 24 + x:row * 24 + x + width])

        origins = [(x, y) for y in range(size - depth + 1)
                   for x in range(size - width + 1) if clear(x, y)]
        require(origins, "The controller fixture has no construction space")
        return min(origins, key=lambda p: (max(abs(p[0] - origin[0]),
                                              abs(p[1] - origin[1])), p[1], p[0]))

    def probe_search(self, label, report, output, literal=None, hold=False, restore=True):
        origin = self.cursor()
        dimensions = self.byte(previous.PLOT_WIDTH), self.byte(previous.PLOT_DEPTH)
        before = self.land_record()
        battery = self.save_ram()
        original_status = self.byte(previous.STATUS)
        size = self.byte(TOWN_SIZE)
        destination = self.nearest(before, origin, *dimensions, size)
        if literal is not None:
            require(destination == literal, f"{label}: unexpected fixture destination {destination}")
        if label == "nearest-from-clipped-edge":
            require(max(abs(destination[i] - origin[i]) for i in (0, 1)) >= 3,
                    "The edge fixture does not exercise a distant preview jump")

        self.run(4, "SELECT", "A")
        if hold:
            self.run(24, "SELECT", "A")
        self.run(24)
        require(self.cursor() == destination,
                f"{label}: SELECT+A stayed at {self.cursor()}, expected {destination}")
        require(self.byte(previous.STATUS) == 1, f"{label}: found plot is not marked clear")
        require(self.land_record() == before, f"{label}: find changed terrain or lot records")
        require(self.save_ram() == battery, f"{label}: find changed battery RAM")
        require((self.byte(previous.PLOT_WIDTH), self.byte(previous.PLOT_DEPTH)) == dimensions,
                f"{label}: find changed plot dimensions")
        self.require_terrain_preview(label, *destination, *dimensions, previous.CLEAR_PALETTE)
        super().checkpoint(label, 17, report, output)
        report.setdefault("nearest_space", {})[label] = {
            "origin": list(origin), "destination": list(destination),
            "dimensions": list(dimensions), "terrain_and_lots_unchanged": True,
            "battery_unchanged": True, "held_chord_checked": hold,
            "full_tilemap_checked": True,
        }
        if not restore:
            return

        # Keep the inherited M38 assertions and subsequent build/save route
        # intact. Restoration uses ordinary controller movement only.
        for axis, negative, positive in ((0, "LEFT", "RIGHT"), (1, "UP", "DOWN")):
            step = -1 if destination[axis] > origin[axis] else 1
            for _ in range(abs(destination[axis] - origin[axis])):
                expected = list(self.cursor())
                expected[axis] += step
                self.tap(negative if step < 0 else positive)
                require(self.cursor() == tuple(expected),
                        f"{label}: restoring cursor reached {self.cursor()}, expected {tuple(expected)}")
        require(self.byte(previous.STATUS) == original_status,
                f"{label}: restoring the cursor changed its placement reason")
        width, depth = dimensions
        palette = previous.CLEAR_PALETTE if original_status == 1 else previous.BLOCKED_PALETTE
        self.require_terrain_preview(label + "-restored", *origin,
                                     min(width, size - origin[0]),
                                     min(depth, size - origin[1]), palette)
        require(self.land_record() == before, f"{label}: cursor restoration changed terrain")

    def checkpoint(self, label, flow, report, output):
        result = super().checkpoint(label, flow, report, output)
        if label == "blocked-road-attempt":
            self.probe_search("nearest-from-road", report, output, literal=(1, 0), hold=True)
        elif label == "valid-residence-preview":
            self.probe_search("nearest-already-clear", report, output, literal=(1, 2))
        elif label == "blocked-town-edge":
            self.probe_search("nearest-from-clipped-edge", report, output)
        return result


def play_find_and_build(args, core, report):
    def check(label, flow):
        core.checkpoint(label, flow, report, args.output)

    core.run(750)
    check("title", 1)
    core.tap("START")
    core.tap("A")
    core.tap("DOWN")
    core.tap("A")
    core.tap("A")
    check("appearance-presets", 5)
    for _ in range(2):
        core.tap("DOWN")
    core.tap("A")
    check("town-selector", 13)
    for _ in range(4):
        core.tap("DOWN")
    core.tap("A")
    check("atlas", 14)
    require((core.byte(previous.TOWN), core.byte(previous.APPEARANCE)) == (4, 2),
            "Find-and-build requires town 4 and appearance preset 2")

    core.tap("Y")
    check("land-editor", 17)
    require(core.cursor() == (0, 0) and core.byte(previous.LAND) == 0,
            "Find-and-build requires empty terrain at the origin")
    for _ in range(5):
        core.tap("R")
    core.tap("A")
    require(core.byte(previous.LAND) == 5, "Road paint did not change the origin")
    for _ in range(11):
        core.tap("R")
    core.tap("SELECT", "RIGHT")
    require(core.cursor() == (0, 0) and core.byte(previous.BRUSH) == 16
            and core.byte(previous.STATUS) == 6
            and (core.byte(previous.PLOT_WIDTH), core.byte(previous.PLOT_DEPTH)) == (4, 3)
            and core.byte(previous.LOT_COUNT) == 1,
            "Find-and-build requires a blocked 4x3 residence and one starter lot")

    # Independently specify the exact effects of building lot 1 at (1,0).
    cells = [1, 2, 3, 4, 25, 26, 27, 28, 49, 50, 51, 52]
    lot = [1, 0, 4, 3, 0, 0, 0, 0]
    expected = bytearray(core.land_record())
    for cell in cells:
        expected[cell] = 81
    index = previous.LOTS - previous.LAND + 8
    expected[index:index + 8] = bytes(lot)
    expected[-1] = 2

    core.probe_search("nearest-before-build", report, args.output, literal=(1, 0), restore=False)
    # The chord has been released. A is the very next controller input.
    core.tap("A")
    require(core.land_record() == expected,
            "Plain A after finding space did not build exactly the found 4x3 lot")
    require(core.cursor() == (1, 0) and core.byte(previous.STATUS) == 7,
            "The found site did not remain selected with a built status")
    core.require_terrain_preview("built found site", 1, 0, 4, 3, previous.CLEAR_PALETTE)
    check("residence-built", 17)
    report["construction"] = {"changed_cells": cells, "lot_record": lot, "lot_count": 2}

    core.tap("X")
    check("home", 0)
    core.tap("START")
    check("pause", 10)
    old_battery = core.save_ram()
    core.tap("DOWN")
    core.tap("A")
    battery = core.save_ram()
    require(battery and battery != old_battery, "Save command did not update battery RAM")
    saved = core.life()
    require((saved["scene"], saved["town"], saved["home"], saved["current_lot"],
             saved["appearance"]) == (0, 4, 1, 1, 2)
            and saved["home_dimensions"] == [4, 3] and saved["land_record"] == expected.hex(),
            "The newly built 4x3 residence was not the saved home")
    (args.output / "cartridge.srm").write_bytes(battery)
    (args.output / "saved-life.json").write_text(json.dumps(saved) + "\n")
    report["battery_sha256"] = sha(battery)
    report["saved_life"] = saved


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", type=Path, required=True)
    parser.add_argument("--rom", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--region", choices=("ntsc", "pal"), required=True)
    parser.add_argument("--resume", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--find-and-build", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    report = {"passed": False, "milestone": 39, "region": args.region, "screens": {}}
    path = args.output / ("continue.json" if args.resume else "system.json")
    try:
        report.update(rom_sha256=sha(args.rom.read_bytes()), core_sha256=sha(args.core.read_bytes()))
        core = Snes9x(args)
        try:
            if args.find_and_build and not args.resume:
                play_find_and_build(args, core, report)
            else:
                previous.play(args, core, report)
                if not args.resume:
                    require(len(report.get("nearest_space", {})) == 3,
                            "The inherited playthrough did not reach every nearest-space probe")
        finally:
            core.close()
        if not args.resume:
            subprocess.run([sys.executable, __file__, *sys.argv[1:], "--resume"], check=True)
            report["fresh_process_continue"] = json.loads((args.output / "continue.json").read_text())
        if not args.resume and not args.find_and_build:
            found_site = args.output / "find-and-build"
            subprocess.run([sys.executable, __file__, "--core", str(args.core),
                            "--rom", str(args.rom), "--region", args.region,
                            "--output", str(found_site), "--find-and-build"], check=True)
            report["find_and_build"] = json.loads((found_site / "system.json").read_text())
        report["passed"] = True
    except Exception as exc:
        report["error"] = str(exc)
        raise
    finally:
        path.write_text(json.dumps(report, indent=2) + "\n")
    print(f"M39 Snes9x {args.region.upper()} passed: {path}", flush=True)


if __name__ == "__main__":
    main()
