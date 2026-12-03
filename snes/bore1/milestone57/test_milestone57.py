#!/usr/bin/env python3
"""M57 exact native payload, hidden-title, removed-track and adaptive-cap gates."""
import argparse,json,types,unittest
from pathlib import Path
import build_milestone57 as m
from verify_m28 import Machine,FastSA1,A,B,START,UP,DOWN,FLOW,SEL
from test_m34_audio import apu,PAYLOADS
from render_m14_preview import draw

def verify(enhanced,model,original,prior,entries,speed,out):
    rom,labels=m.build(enhanced,original,prior,entries,speed)
    # Preserve all old track IDs and leave retired IDs 13/14 inaccessible.
    payloads=[*PAYLOADS,*[e[-1] for e in entries[:5]],b'',b'',entries[-1][-1]]
    assert len(payloads)==15
    old_payloads,old_chunk=apu.PAYLOADS,apu.b.CHUNK
    apu.PAYLOADS=payloads;apu.b.CHUNK=m.CAPS[speed]
    try:
        c=model(rom,labels);c.run_to_frame();c.ready(1)
        assert bytes(c.apu_upload)==payloads[0], 'title music lost'
        assert max(c.upload_frame_sizes)<=min(192,m.CAPS[speed])
        c.taps(START);assert c.mem[FLOW]==2
        c.taps(DOWN,2);c.taps(A)
        assert c.mem[FLOW]==6 and c.mem[SEL]==0
        assert c.text(3,24,28).strip()=='TITLE MUSIC'
        assert c.text(2,27,28).strip()=='A PLAY  X VOICE  B BACK'
        for row,track in enumerate(m.PLAYLIST):
            expected='GAMEPLAY VOICES' if track==5 else m.TITLES[track]
            assert c.text(3,9+row,28).strip()==expected
        for y in range(28):
            text=c.text(0,y,32)
            assert 'EXCUSES' not in text and 'THE DIPPER MAN' not in text
        report={}
        for row,track in enumerate(m.PLAYLIST):
            if row:c.taps(DOWN)
            assert c.mem[SEL]==row and c.vram[(9+row)*32+2]&1023==43
            begin=c.frames;c.taps(A);c.ready(track)
            assert bytes(c.apu_upload)==payloads[track-1],track
            report[str(track)]=c.frames-begin
            if track!=5:assert c.text(3,24,28).strip()==m.TITLES[track]
            before=len(c.completed);c.taps(A);assert len(c.completed)==before
            if track==8 and speed=='fast':draw(c,out/f'{model.__name__}-aim.png')
        for i in range(30):
            c.taps(0x40);assert c.apu_ports[2]==i+1
        c.taps(DOWN);assert c.mem[SEL]==0
        c.taps(UP);assert c.mem[SEL]==len(m.PLAYLIST)-1
        assert max(c.upload_frame_sizes)<=m.CAPS[speed]
        if speed=='fast':assert max(c.upload_frame_sizes)==240
        assert 13 not in c.completed and 14 not in c.completed
        # Begin a new track in the Jukebox, leave while busy, and confirm the
        # remainder completes at the slower non-Jukebox budget.
        c.taps(UP);c.taps(A)
        assert c.mem[21]==15
        c.taps(B);assert c.mem[FLOW]==2
        c.upload_frame_sizes.clear()
        c.ready(15);assert bytes(c.apu_upload)==payloads[14]
        if c.upload_frame_sizes:assert max(c.upload_frame_sizes)<=min(192,m.CAPS[speed])
        c.taps(DOWN,3);c.taps(A);assert c.mem[FLOW]==7
        from test_milestone43 import page,value
        page(c,3);assert value(c,0)=='JUKEBOX TRACK'
        c.taps(0x100);c.ready(1);assert value(c,0)=='DIPPER MAN'
        return {'track_frames':report,'max_jukebox_cap':m.CAPS[speed]}
    finally:apu.PAYLOADS=old_payloads;apu.b.CHUNK=old_chunk

def verify_options(original,prior,entries,out):
    import test_milestone52 as ui
    from test_milestone53 import verify_rows
    stock=types.SimpleNamespace(build=lambda:m.build(False,original,prior,entries,'safe'))
    enhanced=types.SimpleNamespace(build=lambda:m.build(True,original,prior,entries,'safe'))
    ui.m=types.SimpleNamespace(base=m.m53.base,PAL=m.m53.PAL,FONT_BYTES=m.m53.FONT_BYTES)
    ui.TARGETS=((Machine,stock),(FastSA1,enhanced));ui.verify_rows=verify_rows
    ui.OUT=out/'options';ui.OUT.mkdir(parents=True,exist_ok=True)
    suite=unittest.TestSuite(ui.Tests(n) for n in ('test_graphical_tabs_controls_and_exit','test_pause_save_reset_and_old_reader'))
    assert unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()

def main():
    p=argparse.ArgumentParser()
    for n in ('old-tracks','new-tracks','out-dir'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();a.out_dir.mkdir(parents=True,exist_ok=True)
    original,prior,entries=m.load(a.old_tracks,a.new_tracks);report={}
    for name,enhanced,model in (('stock',False,Machine),('sa1',True,FastSA1)):
        report[name]={speed:verify(enhanced,model,original,prior,entries,speed,a.out_dir)
                      for speed in m.CAPS}
        assert sum(report[name]['fast']['track_frames'].values())<sum(report[name]['balanced']['track_frames'].values())
    verify_options(original,prior,entries,a.out_dir)
    (a.out_dir/'model-report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
