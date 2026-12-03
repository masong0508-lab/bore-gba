#!/usr/bin/env python3
"""Real Snes9x controller route through every native track, with audible PCM."""
import argparse,importlib.util,json
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('m41_system',HERE.parent/'milestone41/smoke_snes9x.py')
m41=importlib.util.module_from_spec(spec);spec.loader.exec_module(m41)
PLAYLIST=(2,3,6,7,4,8,9,10,11,12,15,5)

def ready(core,track):
    for f in range(900):
        if core.byte(21)==track and core.byte(33) and core.byte(72)==0:return f
        core.run(1)
    raise AssertionError(('native load timed out',track,core.byte(72),core.byte(33)))

def main():
    p=argparse.ArgumentParser()
    for n in ('core','rom','output'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--region',choices=('ntsc','pal'),required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    core=m41.old.legacy.Snes9x(a);report={'region':a.region,'tracks':{},'screens':{}}
    try:
        core.run(750);core.tap('START');core.tap('DOWN');core.tap('DOWN');core.tap('A')
        assert core.byte(0x120)==6;ready(core,1)
        assert 'TITLE MUSIC' in m41.text(core,24)
        core.run(2);assert 'PLAYING' in m41.text(core,25)
        for y in range(28):
            line=m41.text(core,y)
            assert 'EXCUSES' not in line and 'THE DIPPER MAN' not in line
        for row,track in enumerate(PLAYLIST):
            if row:core.tap('DOWN')
            assert core.byte(0x121)==row
            core.tap('A');assert 'LOADING' in m41.text(core,25)
            frames=ready(core,track);core.run(2)
            assert ('VOICE MODE' if track==5 else 'PLAYING') in m41.text(core,25)
            core.audio.clear()
            if track==5:core.tap('X')
            core.run(180)
            wave=np.frombuffer(core.audio,dtype=np.int16).astype(float)
            peak=float(np.max(np.abs(wave)));rms=float(np.sqrt(np.mean(wave*wave)))
            assert peak>100 and rms>5,(track,peak,rms)
            report['tracks'][str(track)]={'wait_frames_after_tap':frames,'peak':peak,'rms':rms}
            if track>=8:core.checkpoint('track-'+str(track),6,report,a.output)
        core.tap('UP');core.tap('A');assert 'LOADING' in m41.text(core,25)
        core.tap('UP');core.tap('A');assert core.byte(21)==15 and 'HOT DAMN' in m41.text(core,24)
        assert 'LOADING' in m41.text(core,25)
        core.tap('B');assert core.byte(0x120)==2;ready(core,15)
        core.tap('DOWN');core.tap('DOWN');core.tap('A');assert core.byte(0x120)==6
        assert 'PLAYING' in m41.text(core,25)
        report['passed']=True
    finally:
        core.close();(a.output/'jukebox-system.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
