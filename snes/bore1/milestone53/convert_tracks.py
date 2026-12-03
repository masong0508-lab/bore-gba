#!/usr/bin/env python3
"""Convert actual GBA tracks to native SPC700 candidate assets; not yet wired into M53."""
import argparse
import json
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'milestone5'))
import toukebox_to_spc as native
from verify_audio import run

TRACKS = {'aim_and_shoot':'AIM AND SHOOT',
          'amiga_music':'AMIGA MUSIC',
          'emergency_hitech':'EMERGENCY ON THE DANCE FLOOR'}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--track',choices=TRACKS,required=True)
    p.add_argument('--out-dir',type=Path,required=True)
    a=p.parse_args()
    native.IDS=(a.track,)
    native.TITLES=(TRACKS[a.track],)
    _, reports=native.convert_all(a.out_dir)
    r=reports[0]
    x=run(a.out_dir/(a.track+'.spc'),r['duration_seconds']+4)
    f=x[:len(x)//44100*44100].astype(float).reshape(-1,88200)
    rms=np.sqrt(np.mean(f*f,axis=1))
    r.update(peak=int(np.abs(x.astype(int)).max()),
             active_seconds=int((rms>40).sum()),
             clip_fraction=float((np.abs(x.astype(int))>=32767).mean()),
             stereo_rms=float(np.sqrt(np.mean((x[:,0].astype(float)-x[:,1])**2))),
             status='standalone SPC candidate; not in M53 game playlist')
    assert r['peak']>1000 and r['active_seconds']>=.8*r['duration_seconds'] and r['clip_fraction']<.005 and r['stereo_rms']>20,r
    (a.out_dir/(a.track+'.json')).write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(r,indent=2),flush=True)

if __name__=='__main__': main()
