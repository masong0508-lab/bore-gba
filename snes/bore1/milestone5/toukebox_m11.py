#!/usr/bin/env python3
"""Find an authentic public Toukebox song which fits the remaining SPC RAM.

M6's six song payloads remain untouched. This build-time tool validates one
additional full score, with its original instrument samples and pan. No
streaming and no newly composed substitutes.
"""
import hashlib,json
from pathlib import Path
import numpy as np
from toukebox_to_spc import convert_all
from verify_audio import run

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"m11_native"
CANDIDATES=(("earth_and_the_space_citizens","EARTH AND THE SPACE CITIZENS"),
            ("sunman_sunrise","SUNMAN SUNRISE"),("mi_cora_zone","MI CORA ZONE"),
            ("aim_and_shoot","AIM AND SHOOT"))

def make():
    OUT.mkdir(exist_ok=True)
    errors=[]
    for sid,title in CANDIDATES:
        try:
            payloads,reports=convert_all(OUT,ids=(sid,),titles=(title,))
            p=payloads[0];r=reports[0]
            wave=run(OUT/(sid+".spc"),r["duration_seconds"]+4)
            samples=wave.astype(np.float64)
            f=samples[:len(samples)//44100*44100].reshape(-1,88200)
            r.update(peak=int(np.abs(samples).max()),active_seconds=int((np.sqrt(np.mean(f*f,axis=1))>40).sum()),
                     clip_fraction=float((np.abs(samples)>=32767).mean()),
                     stereo_rms=float(np.sqrt(np.mean((samples[:,0]-samples[:,1])**2))))
            assert r["peak"]>1000 and r["active_seconds"]>=.8*r["duration_seconds"]
            assert r["clip_fraction"]<.005 and r["stereo_rms"]>20
            assert 0<len(p)<0xfe00
            r["rejected_candidates"]=errors
            (OUT/"extra.bin").write_bytes(p)
            (OUT/"extra.json").write_text(json.dumps(r,indent=2)+"\n")
            print(json.dumps(r,indent=2),flush=True)
            return p,r
        except (AssertionError,RuntimeError) as e:
            errors.append(dict(id=sid,reason=str(e)[:500]))
    raise RuntimeError("No additional full native song fit: "+str(errors))

def payload():
    if not (OUT/"extra.bin").exists() or not (OUT/"extra.json").exists():
        return make()
    p=(OUT/"extra.bin").read_bytes();r=json.loads((OUT/"extra.json").read_text())
    assert r["id"] in dict(CANDIDATES) and r["source_title"]==dict(CANDIDATES)[r["id"]]
    assert hashlib.sha256(p).hexdigest()==r["payload_sha256"]
    assert 0<len(p)<0xfe00
    return p,r

if __name__=="__main__":make()
