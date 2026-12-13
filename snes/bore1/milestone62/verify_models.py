#!/usr/bin/env python3
"""Exercise the M60 soundtrack, Options and venue invariants on packaged M62 ROMs."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "milestone60"))
import build_milestone60 as m60
import test_milestone60 as audio

# Both M59 and M60 have a test_venues.py. Historical builders prepend their
# dependencies to sys.path; select M60 by file so its 360 night-clock cases run.
venue_path = HERE.parent / "milestone60/test_venues.py"
spec = importlib.util.spec_from_file_location("m60_venue_tests", venue_path)
venues = importlib.util.module_from_spec(spec)
spec.loader.exec_module(venues)


def main():
    import bank_model

    bank_model.install()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--baseline", type=Path, required=True, help="verified M59 input directories"
    )
    parser.add_argument("--build-root", type=Path, default=Path("build"))
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    hashes = {}

    def packaged(_baseline, name, speed):
        base = args.build_root / f"m62-{speed}" / f"bore1-m62-{name}"
        rom = base.with_suffix(".sfc").read_bytes()
        hashes[f"{speed}-{name}"] = hashlib.sha256(rom).hexdigest()
        return bytearray(rom), json.loads(base.with_suffix(".labels.json").read_text())

    def expected_records(rom, labels):
        # Retain M60's GBA-derived records and independently describe the sole new slot.
        # Its food gain is 20 source points, or 2 on the SNES 0..8 scale.
        previous, counts = m60.make_actions(rom, labels)
        records = bytearray(previous)
        venue, row = 5, 3
        off = (venue - 1) * 64 + row * 8
        assert counts[venue] == row and not any(records[off : off + 8])
        records[off : off + 8] = bytes((40, 10, 8, 8, 8, 0, 0, 0))
        counts[venue] += 1
        return bytes(records), counts

    candidate = SimpleNamespace(**vars(m60))
    candidate.build = packaged
    audio.m = candidate
    candidate.make_actions = expected_records
    venues.m = candidate
    venues.verify_gba_actions()
    report = {"milestone": 62, "audio": {}, "venues": {}}
    machines = (("stock", audio.Machine), ("sa1", audio.FastSA1))
    for name, model in machines:
        checks = venues.run(args.baseline, name, model, "standard")
        assert checks["venue_indexes"] == 368 and checks["night_clock_cases"] == 360, checks
        assert checks["ordinary_actions"] == 65 and checks["rejected_actions"] == 44, checks
        # M60's old code-end label is historical; report current contiguous space.
        _, labels = packaged(args.baseline, name, "standard")
        checks["code_reserve"] = 0xFFC0 - labels["m62_code_end"]
        report["venues"][name] = checks
        print(name, "venue regression:", checks, flush=True)
    for name, model in machines:
        tracks = {}
        for speed in m60.CAPS:
            tracks[speed] = audio.verify(args.baseline, name, model, speed, args.out_dir)
        assert sum(tracks["standard"]["track_frames"].values()) < sum(
            tracks["safe"]["track_frames"].values()
        )
        report["audio"][name] = tracks
    audio.verify_options(args.baseline, args.out_dir)
    report.update(rom_sha256=hashes, passed=True)
    (args.out_dir / "m62-models.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
