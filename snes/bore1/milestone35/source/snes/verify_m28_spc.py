"""Audition every new resident song with independent SPC700 / S-DSP emulation."""
from verify_audio import run
from pathlib import Path
import numpy as np,json,hashlib
results={}
for i in (14,9,11,5):
    p=Path(f'new_track_{i}.spc');r=json.loads(Path(f'new_track_{i}.json').read_text());x=run(p,r['duration_seconds']+4)
    # Score durations are from the actual GBA order table, not ID666 tags.
    f=x[:len(x)//44100*44100].astype(np.float32).reshape(-1,88200);rms=np.sqrt(np.mean(f*f,axis=1));active=np.flatnonzero(rms>40)
    peak=int(np.abs(x.astype(int)).max());stereo=float(np.sqrt(np.mean((x[:,0].astype(np.float32)-x[:,1])**2)));assert len(active)>r['duration_seconds']*.8 and peak>1000 and stereo>20,(i,len(active),r['duration_seconds'],peak,stereo)
    r.update(active_seconds=int(len(active)),peak=peak,stereo_rms_difference=stereo,max_silent_gap_seconds=int(np.diff(active).max()-1),emulator='libgme SPC700/S-DSP',spc_sha256=hashlib.sha256(p.read_bytes()).hexdigest());results[str(i)]=r
    print(r['title'],r['duration_seconds'],r['active_seconds'],peak,round(stereo,2),flush=True)
    del x,f,rms
Path('m28_spc_verification.json').write_text(json.dumps(results,indent=2))
