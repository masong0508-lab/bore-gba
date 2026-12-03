#!/usr/bin/env python3
"""M60: exact native transfer, real state feedback and bounded turbo route."""
import argparse,json,types,unittest
from pathlib import Path
import build_milestone60 as m
from verify_m28 import Machine,FastSA1,A,B,START,UP,DOWN,FLOW,SEL
from test_m34_audio import apu,PAYLOADS
from render_m14_preview import draw

def status(c):
    return c.text(3,25,m.STATUS_SIZE//2).strip()

def verify(baseline,name,model,speed,out):
    rom,labels=m.build(baseline,name,speed)
    payloads=[*PAYLOADS]+[b'']*8
    for track,(p,n,_) in m.EXTRA.items():payloads[track-1]=bytes(rom[p:p+n])
    old_payloads,old_chunk=apu.PAYLOADS,apu.b.CHUNK
    apu.PAYLOADS=payloads;apu.b.CHUNK=m.CAPS[speed]
    try:
        c=model(rom,labels);c.run_to_frame();c.ready(1)
        assert bytes(c.apu_upload)==payloads[0]
        assert max(c.upload_frame_sizes)<=min(192,m.CAPS[speed])
        c.taps(START);assert c.mem[FLOW]==2
        c.taps(DOWN,2);c.taps(A);assert c.mem[FLOW]==6
        assert c.text(3,24,28).strip()=='TITLE MUSIC' and status(c)=='PLAYING'
        for row,track in enumerate(m.PLAYLIST):
            assert c.text(3,9+row,28).strip()==('GAMEPLAY VOICES' if track==5 else m.TITLES[track])
        for y in range(28):
            line=c.text(0,y,32);assert 'EXCUSES' not in line and 'THE DIPPER MAN' not in line
        report={}
        for row,track in enumerate(m.PLAYLIST):
            if row:c.taps(DOWN)
            assert c.mem[SEL]==row and c.vram[(9+row)*32+2]&1023==43
            begin=c.frames;c.taps(A)
            assert c.mem[72] and status(c)=='LOADING'
            c.ready(track);report[str(track)]=c.frames-begin
            c.frame();assert status(c)==('VOICE MODE' if track==5 else 'PLAYING')
            assert bytes(c.apu_upload)==payloads[track-1],track
            before=len(c.completed);c.taps(A);assert len(c.completed)==before
            if track==8 and speed=='standard':draw(c,out/f'{name}-playing.png')
        for i in range(30):
            c.taps(0x40);assert c.apu_ports[2]==i+1
        assert 13 not in c.completed and 14 not in c.completed
        if speed=='standard':assert max(c.upload_frame_sizes)==m.CAPS[speed]
        # Move and press A while busy: no restart, no disappearing title.
        c.taps(UP);c.taps(A);assert c.mem[21]==15 and status(c)=='LOADING'
        c.taps(UP);c.taps(A);assert c.mem[21]==15 and status(c)=='LOADING'
        assert c.text(3,24,28).strip()=='HOT DAMN'
        if speed=='standard':draw(c,out/f'{name}-loading.png')
        c.taps(B);assert c.mem[FLOW]==2
        c.upload_frame_sizes.clear();c.ready(15)
        assert bytes(c.apu_upload)==payloads[14]
        if c.upload_frame_sizes:assert max(c.upload_frame_sizes)<=min(192,m.CAPS[speed])
        c.taps(DOWN,2);c.taps(A);assert c.mem[FLOW]==6
        assert status(c)=='PLAYING'
        # No-APU model must remain navigable and never report playback.
        no=model(rom,labels,apu=False);no.run_to_frame()
        for _ in range(250):no.frame()
        assert no.mem[72]==0 and no.mem[33]==0
        no.taps(START);no.taps(DOWN,2);no.taps(A)
        assert no.mem[FLOW]==6 and status(no)=='AUDIO UNAVAILABLE'
        no.taps(A);assert status(no)=='LOADING'
        for _ in range(250):no.frame()
        assert status(no)=='AUDIO UNAVAILABLE'
        # Same selected song must retry after failure, not silently no-op.
        assert no.mem[21]==m.PLAYLIST[0]
        no.taps(A);assert status(no)=='LOADING' and no.mem[72]!=0
        for _ in range(250):no.frame()
        assert status(no)=='AUDIO UNAVAILABLE' and no.mem[72]==0
        no.taps(B);assert no.mem[FLOW]==2
        return {'track_frames':report,'max_cap':m.CAPS[speed],'tested_timeout':True}
    finally:apu.PAYLOADS=old_payloads;apu.b.CHUNK=old_chunk

def verify_options(baseline,out):
    import test_milestone52 as ui
    from test_milestone53 import verify_rows
    stock=types.SimpleNamespace(build=lambda:m.build(baseline,'stock','safe'))
    enhanced=types.SimpleNamespace(build=lambda:m.build(baseline,'sa1','safe'))
    ui.m=types.SimpleNamespace(base=m.m53.base,PAL=m.m53.PAL,FONT_BYTES=m.m53.FONT_BYTES)
    ui.TARGETS=((Machine,stock),(FastSA1,enhanced));ui.verify_rows=verify_rows
    ui.OUT=out/'options';ui.OUT.mkdir(parents=True,exist_ok=True)
    suite=unittest.TestSuite(ui.Tests(n) for n in ('test_graphical_tabs_controls_and_exit','test_pause_save_reset_and_old_reader'))
    assert unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--baseline',type=Path,required=True);p.add_argument('--out-dir',type=Path,required=True)
    a=p.parse_args();a.out_dir.mkdir(parents=True,exist_ok=True);report={}
    for name,model in (('stock',Machine),('sa1',FastSA1)):
        report[name]={speed:verify(a.baseline,name,model,speed,a.out_dir) for speed in m.CAPS}
        assert sum(report[name]['standard']['track_frames'].values())<sum(report[name]['safe']['track_frames'].values())
    verify_options(a.baseline,a.out_dir)
    (a.out_dir/'model-report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
