#!/usr/bin/env python3
"""Run existing instruction-model suites against M44 without changing history."""
import argparse
import json
import sys
import unittest
from pathlib import Path
import build_milestone44 as current
import test_milestone40 as growth
import verify_m40 as inherited


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('group', choices=('growth', *inherited.GROUPS))
    parser.add_argument('--out-dir', type=Path, required=True)
    args = parser.parse_args()
    out = args.out_dir.resolve()
    out.mkdir(parents=True, exist_ok=True)
    if args.group == 'growth':
        growth.TARGETS = tuple((name, model, current.Stock if name == 'stock' else current.Enhanced, old)
                               for name, model, _, old in growth.TARGETS)
        result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(growth))
        if not result.wasSuccessful():
            raise SystemExit(1)
        report = {'milestone': 44, 'tests': result.testsRun, 'passed': True}
    else:
        inherited.current = current
        inherited.run_group(args.group, out)
        path = out / f'm40_{args.group}.json'
        report = json.loads(path.read_text())
        report['milestone'] = 44
        path.unlink()
    (out / f'm44_{args.group}.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    main()
