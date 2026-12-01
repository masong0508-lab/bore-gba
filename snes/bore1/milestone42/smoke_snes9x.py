#!/usr/bin/env python3
"""Check controller-only M42 menu navigation using an authentic M40 battery."""
import argparse
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m41_system', HERE.parent/'milestone41/smoke_snes9x.py')
m41 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m41)
require, sha = m41.require, m41.sha
FLOW, SEL, ZOOM, ZX, ZY = 0x120, 0x121, 0x15a, 0x15b, 0x15c


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for option in ('core','rom','output','battery'):
        p.add_argument('--'+option, type=Path, required=True)
    p.add_argument('--region', choices=('ntsc','pal'), required=True)
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    report = {'milestone':42, 'region':args.region, 'rom_sha256':sha(args.rom.read_bytes()), 'screens':{}, 'passed':False}
    core = m41.old.legacy.Snes9x(args)
    try:
        core.run(750)
        core.tap('START'); core.tap('UP'); core.tap('A')
        require(core.byte(FLOW)==9, 'How to Play is not reachable')
        for row, label in ((9,'LIFE / HOME'),(15,'NEIGHBORHOOD / ATLAS'),(22,'BUILD / LAND EDITOR'),(24,'SEL D-PAD SIZE / SEL&A FIND'),(25,'SEL&X GROW BLANK / X VISIT')):
            require(label in m41.text(core,row), 'Missing help line '+label)
        core.checkpoint('help',9,report,args.output)
    finally:
        core.close()
    core = m41.old.legacy.Snes9x(args)
    try:
        battery = args.battery.read_bytes()
        m41.boot(core,battery); m41.atlas(core)
        require('YOUR HOME / A ENTER' in m41.text(core,24),'Missing own-home label')
        core.checkpoint('own-home',14,report,args.output)
        core.tap('UP')
        require('SEL&X MOVE 10J / A VISIT' in m41.text(core,24),'Missing fee and free visit hint')
        core.tap('R'); core.tap('SELECT','RIGHT'); core.tap('SELECT','DOWN')
        def snapshot():
            return ([core.byte(a) for a in (SEL,ZOOM,ZX,ZY)], core.vram()[0x5000:0x7400], m41.text(core,24), core.land_record(), core.save_ram())
        before = snapshot()
        core.checkpoint('panned-atlas',14,report,args.output)
        for back in ('B','START'):
            core.tap('X'); require(core.byte(FLOW)==15,'Venue directory did not open')
            core.tap('RIGHT'); core.tap('DOWN'); core.tap(back)
            require(core.byte(FLOW)==14 and snapshot()==before,'Back lost atlas context')
        core.checkpoint('returned-atlas',14,report,args.output)
        report['passed']=True
    finally:
        core.close()
        (args.output/'menu-system.json').write_text(json.dumps(report,indent=2)+'\n')
    print('M42 Snes9x menu route passed',args.region,flush=True)


if __name__=='__main__':
    main()
