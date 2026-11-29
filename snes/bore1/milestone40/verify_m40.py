#!/usr/bin/env python3
"""Run the nine inherited instruction-model groups against both M40 ROMs."""
import argparse
import json
import os
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path
from types import ModuleType

import build_milestone40 as current
from verify_m36 import GROUPS, SOURCE

HERE = Path(__file__).resolve().parent


def run_group(group, output):
    script, arguments, report_name = GROUPS[group]
    historical = current.m35
    adapter = ModuleType(historical.__name__)
    adapter.__dict__.update(vars(historical))
    adapter.Stock, adapter.Enhanced = current.Stock, current.Enhanced
    original_argv = sys.argv
    original_directory = Path.cwd()

    with tempfile.TemporaryDirectory(prefix="bore1-m40-") as temporary:
        workspace = Path(temporary)
        (workspace / "previews").mkdir()
        try:
            sys.modules[historical.__name__] = adapter
            sys.argv = [str(SOURCE / script), *arguments]
            os.chdir(workspace)
            try:
                runpy.run_path(str(SOURCE / script), run_name="__main__")
            except SystemExit as error:
                if error.code not in (None, 0):
                    raise
        finally:
            os.chdir(original_directory)
            sys.argv = original_argv
            sys.modules[historical.__name__] = historical
        results = json.loads((workspace / report_name).read_text())

    output.mkdir(parents=True, exist_ok=True)
    path = output / f"m40_{group}.json"
    report = {"milestone": 40, "group": group, "results": results}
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

    # Legacy groups change process-global models and must run in isolation.
    for group in GROUPS:
        subprocess.run(
            [sys.executable, str(HERE / "verify_m40.py"), group, "--out-dir", str(output)],
            check=True,
        )


if __name__ == "__main__":
    main()
