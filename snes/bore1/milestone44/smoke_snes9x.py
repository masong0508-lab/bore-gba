#!/usr/bin/env python3
"""Controller-only reset checks on the battery written by the M43 Options route."""
import argparse
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m43_system', HERE.parent/'milestone43/smoke_snes9x.py')
m43 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m43)
m41=m43.m41
require,sha=m43.require,m43.sha
FIELDS=(92,98,0x18d,0x18e,0x18f,0x19f,0x1a0)
RESET_PENDING,SAVE_NOTICE=0x1a1,0x1a2


def prefs(core):return [core.byte(p) for p in FIELDS]
def notice(core):return m41.text(core,24).strip()
def life(core):return [m41.state(core),core.byte(253),core.byte(0x106),sha(core.land_record())]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for option in ('core','rom','output','battery'):p.add_argument('--'+option,type=Path,required=True)
    p.add_argument('--region',choices=('ntsc','pal'),required=True)
    p.add_argument('--resume',action='store_true');args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    report={'milestone':44,'region':args.region,'rom_sha256':sha(args.rom.read_bytes()),'passed':False,'screens':{}}
    core=m41.old.legacy.Snes9x(args);battery=args.battery.read_bytes()
    try:
        m41.boot(core,battery)
        if args.resume:
            require(prefs(core)==[0]*7,'Reset preferences were not restored')
            require(life(core)==json.loads((args.output/'life.json').read_text()),'Reset changed life or terrain')
            core.checkpoint('reset-continued',0,report,args.output)
        else:
            before=prefs(core);require(any(before),'Expected non-default Options fixture')
            preserved=life(core);m43.options(core,True);m43.page(core,7);m43.row(core,1)
            require('RESET PREFS' in m41.text(core,11),'Reset row missing')
            core.run(40,'A');core.run(24)
            require(prefs(core)==before and core.byte(RESET_PENDING)==1,'Holding A reset without second press')
            require('A AGAIN TO RESET PREFS' in notice(core),'Missing confirmation prompt')
            core.checkpoint('reset-confirmation',7,report,args.output)
            core.tap('UP');core.tap('DOWN');require(core.byte(RESET_PENDING)==0,'Row navigation did not cancel reset')
            core.tap('A');core.tap('L');core.tap('R');require(core.byte(RESET_PENDING)==0,'Tab navigation did not cancel reset')
            m43.row(core,1);core.tap('A');core.tap('A')
            require(prefs(core)==[0]*7 and 'PREFERENCES RESET / UNSAVED' in notice(core),'Reset did not apply')
            require(life(core)==preserved and core.save_ram()==battery,'Reset changed life or wrote SRAM')
            core.checkpoint('reset-unsaved',7,report,args.output)
            m43.row(core,0);core.tap('A')
            report['save_notice']=notice(core);report['save_pending']=core.byte(SAVE_NOTICE)
            report['battery_changed']=core.save_ram()!=battery
            require('GAME AND OPTIONS SAVED' in notice(core),'Deferred save confirmation missing')
            require(report['battery_changed'],'Explicit save did not write')
            core.checkpoint('reset-saved',7,report,args.output)
            (args.output/'cartridge.srm').write_bytes(core.save_ram())
            (args.output/'life.json').write_text(json.dumps(preserved)+'\n')
        report['passed']=True
    finally:
        report['settings']=prefs(core)
        core.close();(args.output/('continue.json' if args.resume else 'reset-system.json')).write_text(json.dumps(report,indent=2)+'\n')
    if not args.resume:
        subprocess.run([sys.executable,__file__,'--core',str(args.core),'--rom',str(args.rom),'--output',str(args.output),'--region',args.region,'--battery',str(args.output/'cartridge.srm'),'--resume'],check=True)
    print('M44 Snes9x reset route passed',args.region,flush=True)

if __name__=='__main__':main()
