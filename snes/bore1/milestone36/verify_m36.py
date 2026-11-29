#!/usr/bin/env python3
"""Run inherited M35 instruction checks against M36 and write fresh JSON reports."""
import argparse
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
from types import ModuleType


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "milestone35" / "source" / "snes"
GROUPS = {
    "flow": ("verify_m35.py", ("flow", "community", "hud", "residences", "land"), "m35_regression_flow.json"),
    "geometry": ("verify_m35.py", ("geometry", "sa1"), "m35_regression_geometry.json"),
    "legacy": ("verify_m35.py", ("legacy",), "m35_regression_legacy.json"),
    "audio": ("verify_m35.py", ("audio",), "m35_regression_audio.json"),
    "zoom": ("test_m35_zoom.py", (), "m35_zoom_report.json"),
    "pan": ("test_m35_pan.py", (), "m35_pan_report.json"),
    "dense": ("test_m35_dense.py", (), "m35_dense_report.json"),
    "towns": ("test_m35_all_towns.py", (), "m35_all_towns_report.json"),
    "saves": ("verify_m35_saves.py", (), "m35_save_integrity.json"),
}


def run_group(group, output):
    import build_milestone36 as current

    # Tests import build_milestone35 by name. Give them M36's cartridges and
    # the original layout constants. M36 itself keeps its real M35 dependency.
    original = current.m35
    target = ModuleType(original.__name__)
    target.__dict__.update(vars(original))
    target.Stock, target.Enhanced = current.Stock, current.Enhanced
    script, arguments, report_name = GROUPS[group]
    original_argv = sys.argv
    previous_directory = Path.cwd()

    with tempfile.TemporaryDirectory(prefix="bore1-m36-") as temporary:
        work = Path(temporary)
        (work / "previews").mkdir()
        try:
            sys.modules[original.__name__] = target
            sys.argv = [str(SOURCE / script), *arguments]
            os.chdir(work)
            try:
                runpy.run_path(str(SOURCE / script), run_name="__main__")
            except SystemExit as exc:
                if exc.code not in (None, 0):
                    raise
        finally:
            os.chdir(previous_directory)
            sys.argv = original_argv
            sys.modules[original.__name__] = original
        results = json.loads((work / report_name).read_text())

    report = {"milestone": 36, "group": group, "results": results}
    output.mkdir(parents=True, exist_ok=True)
    path = output / f"m36_{group}.json"
    path.write_text(json.dumps(report, indent=2) + "\n")
    print(f"{group} passed, wrote {path}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", nargs="?", choices=("all", *GROUPS), default="all")
    parser.add_argument("--out-dir", type=Path, default=Path.cwd())
    args = parser.parse_args()
    output = args.out_dir.resolve()
    if args.group != "all":
        run_group(args.group, output)
        return

    # Legacy suites change process-global harness adapters. Give each group
    # its own interpreter, matching the original M35 handoff commands.
    for group in GROUPS:
        subprocess.run([sys.executable, str(HERE / "verify_m36.py"), group,
                        "--out-dir", str(output)], check=True)


if __name__ == "__main__":
    main()
