"""Run the exact resident SPC700 program, with each of 30 automatic test triggers.
No full-system timing claim. The four native music files are tested independently.
"""
import json,struct,tempfile,hashlib
from pathlib import Path
import numpy as np
from build_milestone25 import voice_ram,driver,ROOT
from native_audio import make_spc,ENTRY
from verify_audio import run

def verify():
    report=[]
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/'voice.spc'
        meta=json.loads((ROOT/'gameplay_voices.json').read_text())
        for i,c in enumerate(meta['clips']):
            ram,end,_=voice_ram(auto=i);p.write_bytes(make_spc(ram,c['name'],max(1,round(c['seconds']+1))))
            a=run(p,c['seconds']+1.0).astype(float);peak=int(np.abs(a).max());rms=float(np.sqrt(np.mean(a*a)))
            # Confirm this is actual sounding SPC output, not a silent test bank.
            assert peak>200 and rms>15,(i,c['name'],peak,rms)
            tail=a[-11025:];tail_rms=float(np.sqrt(np.mean(tail*tail)));assert tail_rms<max(30,rms*.15),(i,c['name'],tail_rms,rms)
            report.append(dict(index=i,name=c['name'],peak=peak,rms=round(rms,2),tail_rms=round(tail_rms,2),seconds=c['seconds']))
            print(i+1,c['name'],peak,round(rms,2),flush=True)
    Path('m25_brr_verification.json').write_text(json.dumps(dict(clips=report,passed=len(report),emulator='libgme SPC700/S-DSP; automatic trigger variant of resident driver'),indent=2))
if __name__=='__main__':verify()
