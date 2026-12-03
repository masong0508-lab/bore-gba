"""Compare the relocated executable and venue uploads with exact M60 images."""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "milestone60"))
import build_milestone60 as m60
from verify_m28 import FastSA1, Machine, call


def check_reserve(image, old_end, new_end):
    assert old_end - new_end >= 450, "expected at least 450 recovered contiguous bytes"
    assert not any(image[new_end - 0x8000:0x7fc0]), "nonempty bank-zero reserve"


def venues(reference, candidate, model):
    machines = [model(*build, apu=False) for build in (reference, candidate)]
    for machine in machines:
        machine.run_to_frame()
        machine.wa(0x2100, 0x80)
    before, after = machines
    cases = 0
    for venue in range(1, 24):
        for view in range(4):
            for cached in (False, True):
                for machine in machines:
                    machine.a = venue
                    machine.mem[m60.VEN] = venue
                    machine.mem[98] = view
                    if not cached:
                        machine.mem[0x100] = 0
                    call(machine, "venue_upload")
                assert before.vram == after.vram, (venue, view, cached, "tile data")
                assert before.io == after.io and before.va == after.va
                assert before.dma_count == after.dma_count
                assert before.mem == after.mem and before.sram == after.sram
                assert (before.a, before.x, before.m, before.c) == (after.a, after.x, after.m, after.c)
                cases += 1
    return cases


def main():
    from capacity import apply

    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", type=Path, required=True, help="M59 input for the M60 builder")
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    report = {}
    for speed in ("standard", "safe"):
        for name, model in (("stock", Machine), ("sa1", FastSA1)):
            original, labels = m60.build(args.baseline, name, speed)
            candidate, moved = original.copy(), labels.copy()
            apply(candidate, moved, name, speed)
            old_end, new_end = labels["m60_code_end"], moved["m61_code_end"]
            check_reserve(candidate, old_end, new_end)
            cases = venues((original, labels), (candidate, moved), model)
            report[f"{speed}-{name}"] = {
                "uncached_and_cached_venue_views": cases,
                "recovered_bytes": old_end - new_end,
                "free_bytes_before_features": 0xffc0 - new_end,
            }
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "m61-capacity.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
