#!/usr/bin/env python3
"""Play the four resident SPC images with the libgme SPC700/S-DSP emulator."""
from verify_audio import run, R
from pathlib import Path
import numpy as np, json, hashlib

def verify():
    results={}
    for idx in (0,31,8,24):
        p=R/f'track_{idx}.spc';r=json.loads((R/f'track_{idx}.json').read_text());x=run(p,r['duration_seconds']+4)
        f=x[:len(x)//44100*44100].astype(float).reshape(-1,88200);rms=np.sqrt(np.mean(f*f,axis=1));active=np.flatnonzero(rms>40)
        peak=int(np.abs(x.astype(int)).max());stereo=float(np.sqrt(np.mean((x[:,0].astype(float)-x[:,1])**2)))
        assert len(active)>r['duration_seconds']*.8 and peak>1000 and stereo>20
        r.update(peak=peak,active_seconds=int(len(active)),max_silent_gap_seconds=int(np.diff(active).max()-1),stereo_rms_difference=stereo,emulator='libgme SPC700/S-DSP',spc_sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        results[str(idx)]=r;print(r['title'],r['active_seconds'],r['peak'],round(stereo,2),flush=True)
    (R/'m7_native_verification.json').write_text(json.dumps(results,indent=2));return results
if __name__=='__main__':verify()
