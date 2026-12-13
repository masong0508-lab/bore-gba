#!/usr/bin/env python3
"""Run the inherited growth and gameplay models against packaged M65 ROMs."""

import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "milestone40"))
import verify_m40 as inherited
import test_milestone40 as growth


def main():
    import bank_model

    bank_model.install()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=("growth", *(g for g in inherited.GROUPS if g != "audio")))
    parser.add_argument("--rom-dir", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    originals = {}
    for name in ("stock", "sa1"):
        base = args.rom_dir / f"bore1-m65-{name}"
        originals[name] = (
            base.with_suffix(".sfc").read_bytes(),
            json.loads(base.with_suffix(".labels.json").read_text()),
        )

    def builder(name):
        rom, labels = originals[name]
        return SimpleNamespace(build=lambda: (bytearray(rom), dict(labels)))

    if args.group == "growth":
        growth.TARGETS = tuple(
            (name, model, builder(name), old) for name, model, _, old in growth.TARGETS
        )
        suite = unittest.defaultTestLoader.loadTestsFromModule(growth)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        if not result.wasSuccessful():
            raise SystemExit(1)
        report = {"tests": result.testsRun}
    else:
        inherited.current = SimpleNamespace(
            m35=inherited.current.m35, Stock=builder("stock"), Enhanced=builder("sa1")
        )
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            inherited.run_group(args.group, output)
            report = json.loads((output / f"m40_{args.group}.json").read_text())
    report.update(
        milestone=65,
        group=args.group,
        passed=True,
        rom_sha256={name: hashlib.sha256(rom).hexdigest() for name, (rom, _) in originals.items()},
    )
    (args.out_dir / f"m65_{args.group}.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
