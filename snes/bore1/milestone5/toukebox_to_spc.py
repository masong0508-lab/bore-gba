#!/usr/bin/env python3
"""Native SNES transcodes of actual, normally-visible GBA Toukebox songs.
Never replace a failed conversion with a new composition or shortened loop.
"""
from pathlib import Path
import hashlib,json,subprocess,sys,tempfile
import numpy as np
from scipy import signal
import native_audio as N

ROOT=Path(__file__).resolve().parent
GBA=ROOT.parents[2]
sys.path.insert(0,str(GBA/'tools'))
from toukebox_bank import Bank

# Shorter existing tracks first; eight hardware voices are the SNES limit.
IDS=("amiga_music","emergency_hitech")
TITLES=("AMIGA MUSIC","EMERGENCY ON THE DANCE FLOOR")
def convert_all(out=None, *, ids=IDS, titles=TITLES):
    bank=Bank(GBA)
    payloads=[];reports=[]
    with tempfile.TemporaryDirectory() as td:
        lib=Path(td)/'brr.so'
        subprocess.run(['cc','-O2','-shared','-fPIC',str(ROOT/'brr.c'),'-o',str(lib)],check=True)
        for sid,title in zip(ids,titles):
            x=bank.get(sid)
            assert x['meta']['title']==title and not x['meta']['hidden'] and not x['meta']['locked']
            grid=x['grid'];rowsec=(x['rowN']+x['rfr']/256)/18157
            original={i:np.frombuffer(b,np.int8).astype(float)/128 for i,b in enumerate(x['samples']) if b}
            rates={i:x['anc'][i]/2**28*18157 for i in original}
            pan=np.array([x['bl'],x['br']])/128
            # Try the largest retained sample bandwidth that fits SPC RAM.
            # The sample's pitch anchor follows the resampling, so note
            # lengths, melody and tempo never change.
            saved=N.score
            try:
                for up,dn in ((1,1),(3,4),(1,2),(3,8),(1,4),(3,16),(1,8)):
                    samples={i:signal.resample_poly(v,up,dn) if up!=dn else v for i,v in original.items()}
                    tuned={i:r*up/dn for i,r in rates.items()}
                    N.score=lambda *_:(title,grid,tuned,samples,pan,rowsec)
                    try:
                        ram,end,r=N.encode_samples(bank.bin,lib,compact=True)
                    except AssertionError as e:
                        # Only ARAM overflow merits another lower-rate try.
                        if not e.args or not isinstance(e.args[0],tuple) or not isinstance(e.args[0][0],str) or not e.args[0][0].startswith('0x'):raise
                        continue
                    break
                else:raise RuntimeError('Full arrangement cannot fit SPC RAM: '+title)
            finally:N.score=saved
            assert abs(r['duration_seconds']-len(grid)*rowsec)<=.01
            assert r['accepted']>=r['events']*.90,(title,r)
            payload=bytes(ram[N.ENTRY:end]);assert len(payload)<0xfe00
            r.update(id=sid,source_title=title,source_rows=len(grid),sample_rate_ratio=up/dn,payload_sha256=hashlib.sha256(payload).hexdigest())
            if out:
                out=Path(out);out.mkdir(parents=True,exist_ok=True)
                (out/(sid+'.bin')).write_bytes(payload)
                (out/(sid+'.spc')).write_bytes(N.make_spc(ram,title,r['duration_seconds']))
                (out/(sid+'.json')).write_text(json.dumps(r,indent=2))
            payloads.append(payload);reports.append(r)
    return payloads,reports

if __name__=='__main__':
    out=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'toukebox_native'
    _,reports=convert_all(out)
    from verify_audio import run
    for r in reports:
        wave=run(out/(r['id']+'.spc'),r['duration_seconds']+4)
        f=wave[:len(wave)//44100*44100].astype(float).reshape(-1,88200)
        rms=np.sqrt(np.mean(f*f,axis=1))
        r.update(peak=int(np.abs(wave.astype(int)).max()),active_seconds=int((rms>40).sum()),clip_fraction=float((np.abs(wave.astype(int))>=32767).mean()),stereo_rms=float(np.sqrt(np.mean((wave[:,0].astype(float)-wave[:,1])**2))))
        assert r['peak']>1000 and r['active_seconds']>=.8*r['duration_seconds'] and r['clip_fraction']<.005 and r['stereo_rms']>20,r
        (out/(r['id']+'.json')).write_text(json.dumps(r,indent=2))
    print(json.dumps(reports,indent=2))
