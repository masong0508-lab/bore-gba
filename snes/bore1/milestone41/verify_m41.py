#!/usr/bin/env python3
"""Run the M40 growth and inherited instruction suites on M41 cartridges."""
import argparse
import json
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
import build_milestone41 as current
import test_milestone40 as growth
import verify_m40 as inherited


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('group', nargs='?', choices=('all', 'growth', *inherited.GROUPS), default='all')
    parser.add_argument('--out-dir', type=Path, required=True)
    args = parser.parse_args()
    out = args.out_dir.resolve()
    out.mkdir(parents=True, exist_ok=True)
    if args.group == 'all':
        for group in ('growth', *inherited.GROUPS):
            subprocess.run([sys.executable, __file__, group, '--out-dir', str(out)], check=True)
    elif args.group == 'growth':
        growth.TARGETS = tuple((name, model, current.Stock if name == 'stock' else current.Enhanced, old)
                               for name, model, _, old in growth.TARGETS)
        suite = unittest.defaultTestLoader.loadTestsFromModule(growth)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        if not result.wasSuccessful():
            raise SystemExit(1)
        (out / 'm41_growth.json').write_text(json.dumps({'milestone': 41, 'tests': result.testsRun, 'passed': True})+'\n')
    else:
        inherited.current = current
        inherited.run_group(args.group, out)
        path = out / f'm40_{args.group}.json'
        report = json.loads(path.read_text())
        report['milestone'] = 41
        (out / f'm41_{args.group}.json').write_text(json.dumps(report, indent=2)+'\n')
        path.unlink()


if __name__ == '__main__':
    main()
