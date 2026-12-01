#!/usr/bin/env python3
"""M41 controller route using a battery created by M40; no live memory writes."""
import argparse
import importlib.util
import json
import struct
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('bore1_m40_system', HERE.parent / 'milestone40/smoke_snes9x.py')
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
from build_prototype import chars

require, sha = old.require, old.sha
HOME, LOT, CASH, SELECTED, FLOW, PX, PY = 0x131, 0x139, 23, 0x121, 0x120, 0, 2


def text(core, row):
    words = struct.unpack_from('<32H', core.vram(), row * 64)
    return ''.join(chars[w & 1023] if (w & 1023) < len(chars) else '?' for w in words)


def state(core):
    return [core.byte(a) for a in (HOME, LOT, CASH)]


def atlas(core):
    require(core.byte(PX) == 15, 'Home entry must align with the door')
    for _ in range(90):
        if core.byte(PY) == 19:
            break
        core.run(1, 'DOWN')
    require(core.byte(PY) == 19, 'Could not walk to home door')
    core.run(12)
    core.tap('A')
    require(core.byte(FLOW) == 14, 'Door did not open atlas')


def boot(core, battery):
    core.restore_battery(battery)
    core.run(750)
    core.tap('START')
    core.tap('A')
    core.tap('A')
    require(core.byte(FLOW) == 0, 'Continue failed')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for option in ('core', 'rom', 'output', 'battery'):
        p.add_argument('--'+option, type=Path, required=True)
    p.add_argument('--region', choices=('ntsc', 'pal'), required=True)
    p.add_argument('--resume', action='store_true')
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    report = {'milestone': 41, 'region': args.region, 'screens': {}, 'passed': False,
              'rom_sha256': sha(args.rom.read_bytes()), 'core_sha256': sha(args.core.read_bytes())}
    core = old.legacy.Snes9x(args)
    battery = args.battery.read_bytes()
    try:
        boot(core, battery)
        if args.resume:
            require(state(core) == [0, 0, 2], 'Paid move did not persist')
            require(core.life() == json.loads((args.output/'saved-life.json').read_text()), 'Life/land differs after Continue')
            core.checkpoint('cold-continue', 0, report, args.output)
        else:
            require(state(core) == [1, 1, 12], 'Expected M40 growth fixture with 12 Jenes')
            terrain = core.land_record()
            atlas(core)
            require(core.byte(SELECTED) == 1, 'Owned lot not selected')
            core.tap('UP')
            require(core.byte(SELECTED) == 0 and 'SEL&X MOVE 10J' in text(core,24), 'Relocation hint or selection missing')
            core.checkpoint('fee-preview', 14, report, args.output)
            core.tap('A')
            require(state(core) == [1, 0, 12], 'Ordinary visit changed cash/ownership')
            atlas(core)
            core.tap('UP')
            core.tap('R')
            core.checkpoint('zoomed-fee-preview', 14, report, args.output)
            core.run(28, 'SELECT', 'X')
            core.run(24)
            require(state(core) == [0, 0, 2] and core.byte(FLOW) == 0, 'Explicit move failed or charged repeatedly')
            require(core.land_record() == terrain and core.save_ram() == battery, 'Move changed terrain or wrote battery')
            atlas(core)
            core.tap('DOWN')
            core.tap('SELECT','X')
            require(state(core) == [0, 0, 2] and core.byte(FLOW) == 14, 'Insufficient-funds move changed state')
            require('NOT ENOUGH MONEY' in text(core,24), 'Missing insufficient-funds message')
            core.checkpoint('rejected-move', 14, report, args.output)
            core.tap('B')
            core.tap('START')
            core.tap('DOWN')
            core.tap('A')
            require(core.save_ram() != battery, 'Explicit save failed')
            (args.output/'cartridge.srm').write_bytes(core.save_ram())
            (args.output/'saved-life.json').write_text(json.dumps(core.life())+'\n')
        report['passed'] = True
        report['cash_home_lot'] = state(core)
    finally:
        core.close()
        (args.output/('continue.json' if args.resume else 'system.json')).write_text(json.dumps(report,indent=2)+'\n')
    if not args.resume:
        subprocess.run([sys.executable, __file__, '--core', str(args.core), '--rom', str(args.rom),
                        '--output', str(args.output), '--region', args.region,
                        '--battery', str(args.output/'cartridge.srm'), '--resume'], check=True)
    print('M41 Snes9x', args.region, 'passed', flush=True)


if __name__ == '__main__':
    main()
