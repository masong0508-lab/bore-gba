#!/usr/bin/env python3
"""M55: source-faithful, native SPC conversions with measurable fidelity gates."""
import argparse, collections, hashlib, inspect, json, math, subprocess, sys, tempfile
from fractions import Fraction
from pathlib import Path
import numpy as np
from scipy import signal

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent/'milestone5'
sys.path.insert(0,str(ROOT))
import toukebox_to_spc as original
import native_audio as N
from verify_audio import run

NEW={'meltdown_in_mars_house':'MELTDOWN IN MARS',
     'mi_cora_zone':'MI CORA ZONE','excuses_house':'EXCUSES'}
AIM='aim_and_shoot'
OLD_HASH='269634fef3171e7ac58538307b0fe2620f50574324dd26389b7a447ca122b148'
# Actual GBA arrangement channels, from tools/make_aimandshoot_rework.py:
# oud / qanun ostinato and ornament, ney, strings lead, darbuka, bass.
LEADS={6,7,11,12,13}
PRIORITY={0:5,2:10,5:8,6:18,7:14,11:24,12:20,13:18}
WEIGHT={ch:(2.0 if ch in LEADS else 1.25 if ch in (0,2,5) else 1.0) for ch in range(16)}

def allocate(events,hz,policy):
    """Schedule the actual source events, not new notes. Never steal a voice
    assigned earlier in the same emitted timer tick (it would never sound).
    Old notes can yield to new attacks; competing attacks prioritize lead."""
    age,bonus,margin=policy
    def priority(e):
        return 60+e['v']*.5+bonus*PRIORITY.get(e['ch'],0)
    for e in events:
        e['t']=round(e['t']*hz)/hz
        e['end']=max(e['t']+1/hz,round(e['end']*hz)/hz)
        e['p']=priority(e)
    events.sort(key=lambda e:(e['t'],-e['p'],e['ch']))
    active=[];accepted=[];steals=dropped=0
    for e in events:
        t=e['t']
        active=[q for q in active if q['end']>t+1e-7]
        for q in active:
            if q['ch']==e['ch'] and q['t']<t:q['end']=t
        active=[q for q in active if q['end']>t+1e-7]
        if len(active)==8:
            older=[q for q in active if q['t']<t-1e-7]
            if not older:dropped+=1;continue
            def remaining(q):
                return q['p']-min(38,(t-q['t'])*age)-max(0,.08-(q['end']-t))*120
            old=min(older,key=remaining)
            if e['p']+margin<remaining(old):dropped+=1;continue
            old['end']=t;active.remove(old);steals+=1
        e['voice']=next(v for v in range(8) if v not in {q['voice'] for q in active})
        active.append(e);accepted.append(e)
    return accepted,steals,dropped

def note_report(events,accepted,hz):
    # Count unique emitted (voice,tick) note starts, not the misleading raw
    # accepted count from the old allocator. Report truncation independently.
    audible={(e['voice'],round(e['t']*hz)):e for e in accepted}
    per_channel=[]
    for ch in range(16):
        source=[e for e in events if e['ch']==ch]
        emitted=[e for e in audible.values() if e['ch']==ch]
        per_channel.append({'channel':ch,'source':len(source),'emitted':len(emitted)})
    def duration(e):
        return max(0,e['source_end']-e['source_t'])
    total=sum(duration(e)*WEIGHT[e['ch']]*math.sqrt(e['v']) for e in events)
    heard=sum(min(duration(e),max(0,e['end']-e['t']))*WEIGHT[e['ch']]*math.sqrt(e['v'])
              for e in audible.values())
    return {'emitted_starts':len(audible),
            'lead_starts':sum(r['emitted'] for r in per_channel if r['channel'] in LEADS),
            'weighted_starts':sum(r['emitted']*WEIGHT[r['channel']] for r in per_channel),
            'weighted_duration_fraction':heard/max(1e-12,total),'channels':per_channel}

def encoder(policy,score):
    # Reuse the exact proven BRR encoder, driver, packet compressor, stereo
    # pan and independent packet decode check. Adapt only allocation and
    # reporting in a private function namespace, never edit old source files.
    src=inspect.getsource(N.encode_samples)
    marker="    events.sort(key=lambda e:(e['t'],e['ch']));active=[];accepted=[];steals=dropped=0"
    start=src.index(marker);end=src.index('    needed={}',start)
    metadata="    for e in events:e['source_t']=e['t'];e['source_end']=e['end']\n"
    schedule=src[start:end] if policy is None else "    accepted,steals,dropped=allocate(events,HZ,policy)\n"
    src=src[:start]+metadata+schedule+src[end:]
    marker='    return ram,end,rep'
    assert src.count(marker)==1
    src=src.replace(marker,"    rep.update(note_report(events,accepted,HZ))\n"+marker)
    env=dict(vars(N),score=score,allocate=allocate,policy=policy,note_report=note_report)
    exec(compile(src,'<M55 guarded native encoder>','exec'),env)
    return env['encode_samples']

def waveform_report(r,path):
    wave=run(path,r['duration_seconds']+4)
    f=wave[:len(wave)//44100*44100].astype(float).reshape(-1,88200)
    rms=np.sqrt(np.mean(f*f,axis=1))
    return {'peak':int(np.abs(wave.astype(int)).max()),'active_seconds':int((rms>40).sum()),
            'clip_fraction':float((np.abs(wave.astype(int))>=32767).mean()),
            'stereo_rms':float(np.sqrt(np.mean((wave[:,0].astype(float)-wave[:,1])**2)))}

def audible(r):
    return r['peak']>1000 and r['active_seconds']>=.8*r['duration_seconds'] and r['clip_fraction']<.005 and r['stereo_rms']>20

def save(out,ident,ram,end,r):
    out.mkdir(parents=True,exist_ok=True)
    data=bytes(ram[N.ENTRY:end])
    assert len(data)<0xfe00
    path=out/(ident+'.spc')
    path.write_bytes(N.make_spc(ram,r['title'],r['duration_seconds']))
    r.update(waveform_report(r,path))
    assert audible(r),r
    r.update(id=ident,payload_sha256=hashlib.sha256(data).hexdigest(),payload_bytes=len(data))
    (out/(ident+'.bin')).write_bytes(data)
    (out/(ident+'.json')).write_text(json.dumps(r,indent=2)+'\n')
    return r

def aim(out):
    bank=original.Bank(original.GBA);x=bank.get(AIM)
    assert x['meta']['title']=='AIM AND SHOOT' and not x['meta']['hidden'] and not x['meta']['locked']
    grid=x['grid'];rs=(x['rowN']+x['rfr']/256)/18157
    samples={i:np.frombuffer(b,np.int8).astype(float)/128 for i,b in enumerate(x['samples']) if b}
    rates={i:x['anc'][i]/2**28*18157 for i in samples}
    pan=np.array([x['bl'],x['br']])/128
    use=collections.defaultdict(collections.Counter)
    for row in grid:
        for ch,i,b,n,v in row:
            if n<96 and v and i in samples:use[i][ch]+=1
    featured={i for i,chs in use.items() if any(ch in LEADS for ch in chs)}
    # Use several ratios between the old coarse 1/2 and 3/4 steps, plus
    # mixed rates that preferentially preserve the plucked and breath timbres.
    ratios=[]
    for lo,hi in (('1/2','1/2'),('5/8','5/8'),('2/3','2/3'),('3/4','3/4'),
                  ('1/2','3/4'),('1/2','7/8'),('1/2','1'),('5/8','3/4'),
                  ('5/8','7/8'),('2/3','3/4')):
        ratios.append({i:Fraction(hi if i in featured else lo) for i in samples})
    policies=(None,(15,.5,0),(24,.5,8),(35,.7,15),(24,1.0,10),(35,1.0,22),(45,.8,30))
    def prepare(config):
        converted={};tuned={};errors={}
        for i,s in samples.items():
            f=config[i];y=signal.resample_poly(s,f.numerator,f.denominator) if f!=1 else s.copy()
            restored=signal.resample_poly(y,f.denominator,f.numerator)[:len(s)] if f!=1 else y
            if len(restored)<len(s):restored=np.pad(restored,(0,len(s)-len(restored)))
            errors[i]=float(np.sum((s-restored)**2)/max(1e-20,np.sum(s*s)))
            converted[i]=y;tuned[i]=rates[i]*float(f)
        w={i:2 if i in featured else 1 for i in samples}
        error=sum(errors[i]*w[i] for i in samples)/sum(w.values())
        return converted,tuned,errors,error
    trials=[];eligible=[]
    with tempfile.TemporaryDirectory() as td:
        lib=Path(td)/'brr.so'
        subprocess.run(['cc','-O2','-shared','-fPIC',str(ROOT/'brr.c'),'-o',str(lib)],check=True)
        baseline=None
        for config in ratios:
            converted,tuned,errors,error=prepare(config)
            for policy in policies:
                # The unchanged original allocator at half rate must reproduce
                # the exact verified M54 asset before comparing anything else.
                score=lambda *_:('AIM AND SHOOT',grid,dict(tuned),dict(converted),pan,rs)
                try:
                    ram,end,r=encoder(policy,score)(bank.bin,lib,compact=True)
                except AssertionError as exc:
                    if exc.args and isinstance(exc.args[0],tuple) and isinstance(exc.args[0][0],str) and exc.args[0][0].startswith('0x'):
                        continue
                    raise
                assert abs(r['duration_seconds']-len(grid)*rs)<=.01
                assert r['emitted_starts']==r['accepted']-r['same_tick_replaced']
                r.update(sample_rates={str(i):str(f) for i,f in config.items()},
                         sample_errors=errors,weighted_resampling_error=error,
                         featured_instruments=sorted(featured),policy=policy,
                         payload_bytes=end-N.ENTRY)
                trials.append(r)
                if baseline is None:
                    assert policy is None and all(f==Fraction(1,2) for f in config.values())
                    assert hashlib.sha256(ram[N.ENTRY:end]).hexdigest()==OLD_HASH
                    baseline=r.copy()
                    save(out,'aim_and_shoot_m54',ram,end,baseline)
                    continue
                # No metric-only downgrade: require extra actual starts, no
                # lost lead attacks, better resampling fidelity, and comparable
                # weighted sounded note duration before considering playback.
                if (r['emitted_starts']>baseline['emitted_starts']
                    and r['lead_starts']>=baseline['lead_starts']
                    and r['weighted_starts']>=baseline['weighted_starts']
                    and r['weighted_duration_fraction']>=baseline['weighted_duration_fraction']*.97
                    and error<baseline['weighted_resampling_error']
                    and r['same_tick_replaced']==0):
                    rank=(r['lead_starts'],r['weighted_starts'],r['weighted_duration_fraction'],-error,-end)
                    eligible.append((rank,bytes(ram),end,r))
        assert baseline is not None
        (out/'aim-trials.json').write_text(json.dumps(trials,indent=2)+'\n')
        for _,ram,end,r in sorted(eligible,key=lambda a:a[0],reverse=True):
            path=Path(td)/'candidate.spc';path.write_bytes(N.make_spc(ram,r['title'],r['duration_seconds']))
            if not audible(dict(r,**waveform_report(r,path))):continue
            result=save(out,AIM,ram,end,r)
            (out/'aim-comparison.json').write_text(json.dumps({'baseline':baseline,'improved':result,
                'trial_count':len(trials),'eligible_count':len(eligible),
                'limitation':'resampling error is a source-sample proxy, not end-to-end waveform similarity; 8 hardware voices remain'},indent=2)+'\n')
            print(json.dumps({'baseline':baseline,'improved':result},indent=2),flush=True)
            return
        raise RuntimeError('No AIM candidate satisfied fidelity and audible playback gates; preserve M54')

def extra(ident,out):
    original.IDS=(ident,);original.TITLES=(NEW[ident],)
    _,reports=original.convert_all(out)
    r=reports[0];r.update(waveform_report(r,out/(ident+'.spc')))
    assert audible(r),r
    r.update(payload_bytes=(out/(ident+'.bin')).stat().st_size)
    (out/(ident+'.json')).write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(r,indent=2),flush=True)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--track',choices=(AIM,*NEW),required=True)
    p.add_argument('--out-dir',type=Path,required=True)
    a=p.parse_args()
    if a.track==AIM:aim(a.out_dir)
    else:extra(a.track,a.out_dir)
if __name__=='__main__':main()
