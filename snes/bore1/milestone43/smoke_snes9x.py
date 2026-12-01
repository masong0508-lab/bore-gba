#!/usr/bin/env python3
"""Controller-only M43 Options and battery test using the pinned Snes9x core."""
import argparse
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m41_system', HERE.parent/'milestone41/smoke_snes9x.py')
m41 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m41)
require, sha = m41.require, m41.sha
FLOW, PAGE, ROW = 0x120, 0x190, 0x121
FIELDS = (0x18d, 0x18e, 0x18f, 98, 0x19f, 0x1a0)
TITLES = ('LIFE', 'TIME', 'VIDEO', 'AUDIO', 'INPUT', 'HUD', 'ROOMS', 'DATA')
EXPECTED = [3, 1, 2, 1, 1, 7]


def vals(core):
    return [core.byte(a) for a in FIELDS]


def options(core, pause=False):
    core.tap('START')
    require(core.byte(FLOW) == (10 if pause else 2), 'Options parent missing')
    for _ in range(4 if pause else 3): core.tap('DOWN')
    core.tap('A')
    require(core.byte(FLOW) == 7 and core.byte(PAGE) == 0, 'Options entry failed')


def page(core, n):
    for _ in range(8):
        if core.byte(PAGE) == n: break
        core.tap('R')
    require(core.byte(PAGE) == n, 'Tab navigation failed')


def row(core, n):
    for _ in range(4):
        if core.byte(ROW) == n: break
        core.tap('DOWN')
    require(core.byte(ROW) == n, 'Row navigation failed')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for opt in ('core','rom','output','battery'): p.add_argument('--'+opt, type=Path, required=True)
    p.add_argument('--region', choices=('ntsc','pal'), required=True)
    p.add_argument('--resume', action='store_true')
    args = p.parse_args(); args.output.mkdir(parents=True, exist_ok=True)
    report = {'milestone':43,'region':args.region,'rom_sha256':sha(args.rom.read_bytes()),'screens':{},'passed':False}
    core = m41.old.legacy.Snes9x(args)
    battery = args.battery.read_bytes()
    try:
        if args.resume:
            m41.boot(core,battery)
            require(vals(core)==EXPECTED, 'Saved Options failed cold Continue')
            require(m41.state(core)==json.loads((args.output/'state.json').read_text()), 'Ownership/cash changed')
            require(sha(core.land_record())==(args.output/'land.sha256').read_text().strip(), 'Terrain changed')
            core.checkpoint('cold-continue',0,report,args.output)
        else:
            core.run(750); options(core); before=core.save_ram()
            for n,title in enumerate(TITLES):
                require(core.byte(PAGE)==n and f'{n+1}/8  {title} OPTIONS' in m41.text(core,8), 'Missing Options page')
                core.checkpoint('options-'+title.lower(),7,report,args.output); core.tap('R')
            core.tap('L'); core.tap('A')
            require('START OR CONTINUE LIFE FIRST' in m41.text(core,24) and core.save_ram()==before, 'Title save not blocked')
            core.close(); core=m41.old.legacy.Snes9x(args)
            m41.boot(core,battery)
            require(vals(core)==[0]*6, 'M42 battery did not default new settings')
            land=core.land_record(); state=m41.state(core)
            options(core,True);core.tap('LEFT') # pause clock
            page(core,1);row(core,1);core.tap('LEFT') # needs OFF
            page(core,2);core.tap('A');row(core,3);core.tap('A')
            page(core,4);core.tap('A');core.tap('A')
            page(core,5);core.tap('A')
            page(core,6);row(core,1);core.tap('LEFT')
            require(vals(core)==EXPECTED, 'Settings did not reach requested values')
            require(core.save_ram()==battery and core.land_record()==land, 'Unexpected automatic write')
            page(core,7);core.tap('A')
            require('GAME AND OPTIONS SAVED' in m41.text(core,24), 'Save confirmation missing')
            require(core.save_ram()!=battery, 'Save did not write')
            (args.output/'cartridge.srm').write_bytes(core.save_ram())
            (args.output/'state.json').write_text(json.dumps(state)+'\n')
            (args.output/'land.sha256').write_text(sha(land)+'\n')
            core.checkpoint('options-saved',7,report,args.output)
        report['passed']=True; report['settings']=vals(core)
    finally:
        core.close(); (args.output/('continue.json' if args.resume else 'options-system.json')).write_text(json.dumps(report,indent=2)+'\n')
    if not args.resume:
        subprocess.run([sys.executable,__file__,'--core',str(args.core),'--rom',str(args.rom),'--region',args.region,'--output',str(args.output),'--battery',str(args.output/'cartridge.srm'),'--resume'],check=True)
    print('M43 Snes9x Options route passed',args.region,flush=True)


if __name__=='__main__': main()
