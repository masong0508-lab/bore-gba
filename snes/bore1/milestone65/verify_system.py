#!/usr/bin/env python3
"""Run the release Snes9x routes on packaged cartridges in isolated processes."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
TARGETS = ("stock-ntsc", "stock-pal", "sa1-ntsc", "fx2-ntsc", "fx2-pal")
SPEEDS = ("standard", "safe")
M42_HASH = {
    "stock": "7b6ac75c923546ec3554a74b8f263f89869f7075276e51fb4fc855b68311bd76",
    "sa1": "5c823e61492c9e0917b1512c7bf193487d43bf2e07a7d28c1a5d32b3535bfc4e",
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="suite", required=True)
    for name in ("audio", "gameplay"):
        route = sub.add_parser(name)
        route.add_argument("--core", required=True, type=Path)
        route.add_argument("--target", required=True, choices=TARGETS)
        route.add_argument("--output", required=True, type=Path)
        route.add_argument("--build-root", type=Path, default=Path("build"))
        route.add_argument("--milestone", type=int, choices=(65,), default=65)
        if name == "gameplay":
            route.add_argument("--speed", required=True, choices=SPEEDS)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    mapper, region = args.target.split("-")
    baseline = "stock" if mapper == "fx2" else mapper
    core_sha = digest(args.core)
    report = {
        "milestone": args.milestone,
        "target": args.target,
        "core_sha256": core_sha,
        "rom_sha256": {},
        "passed_routes": [],
        "passed": False,
    }

    def cartridge(speed):
        stem = f"m{args.milestone}"
        path = args.build_root / f"{stem}-{speed}" / f"bore1-{stem}-{mapper}.sfc"
        report["rom_sha256"][speed] = digest(path)
        return path

    def run(script, rom, dest, *extra):
        output = args.output / dest
        subprocess.run(
            [
                sys.executable,
                str(HERE.parent / script),
                "--core",
                str(args.core),
                "--rom",
                str(rom),
                "--region",
                region,
                "--output",
                str(output),
                *map(str, extra),
            ],
            check=True,
        )
        report["passed_routes"].append(dest)

    try:
        if args.suite == "audio":
            totals = {}
            for speed in SPEEDS:
                rom = cartridge(speed)
                run("milestone58/smoke_jukebox.py", rom, speed)
                evidence = json.loads((args.output / speed / "jukebox-system.json").read_text())
                assert evidence["passed"] and len(evidence["tracks"]) == 12
                totals[speed] = sum(s["wait_frames_after_tap"] for s in evidence["tracks"].values())
                if args.milestone == 65:
                    reference = args.build_root / f"m60-{speed}" / f"bore1-m60-{baseline}.sfc"
                    report.setdefault("m60_sha256", {})[speed] = digest(reference)
                    run(
                        "milestone61/smoke_transitions.py",
                        rom,
                        speed + "-transitions",
                        "--reference-rom",
                        reference,
                    )
            report["track_wait_totals"] = totals
            assert totals["standard"] < totals["safe"], totals
            # The complete 12-entry M59 route took 1243 frames on NTSC and 1229 on PAL.
            assert totals["standard"] <= (1229 if region == "pal" else 1243), totals
        else:
            rom = cartridge(args.speed)
            fixture = args.build_root / "m42" / f"bore1-m42-{baseline}.sfc"
            report["fixture_sha256"] = digest(fixture)
            assert report["fixture_sha256"] == M42_HASH[baseline]
            run("milestone40/smoke_snes9x.py", fixture, "legacy", "--growth-only")
            run("milestone40/smoke_snes9x.py", rom, "growth", "--growth-only")
            routes = [
                ("milestone41/smoke_snes9x.py", "relocation", "legacy"),
                ("milestone42/smoke_snes9x.py", "menu", "legacy"),
                ("milestone58/smoke_options.py", "options", "legacy"),
                ("milestone44/smoke_snes9x.py", "reset", "options"),
                ("milestone46/smoke_snes9x.py", "life", "reset"),
                ("milestone51/smoke_walking.py", "walking", "reset"),
                ("milestone50/smoke_snes9x.py", "direct-social", "reset"),
                ("milestone59/smoke_services.py", "added-services", "legacy"),
                ("milestone60/smoke_night.py", "night-services", "legacy"),
            ]
            if args.milestone == 65:
                routes.append(("milestone61/smoke_gameplay.py", "venue-progression", "legacy"))
                routes.append(("milestone65/smoke_port.py", "new-life", "legacy"))
            for script, dest, battery in routes:
                run(script, rom, dest, "--battery", args.output / battery / "cartridge.srm")
        report["passed"] = True
    finally:
        (args.output / "suite.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
