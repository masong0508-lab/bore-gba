#!/usr/bin/env python3
"""Controller-driven native transfers, UI text, original data preservation."""
import argparse,json,types,unittest
from pathlib import Path
import build_milestone56 as m
from verify_m28 import Machine,FastSA1,A,B,START,UP,DOWN,FLOW,SEL
from test_m34_audio import apu,PAYLOADS
from render_m14_preview import draw

def verify(enhanced,model,old,entries,fast,out):
    rom,labels=m.build(enhanced,old,entries,fast)
    data=[e[-1] for e in entries]
    old_payloads,old_chunk=apu.PAYLOADS,apu.b.CHUNK
    apu.PAYLOADS=[*PAYLOADS,*data];apu.b.CHUNK=m.m53.CAP if fast else m.m53.OLD_CAP
    try:
        c=model(rom,labels);c.run_to_frame();c.taps(START)
        assert c.mem[FLOW]==2
        if fast:draw(c,out/f'{model.__name__}-main-menu.png')
        c.taps(DOWN,2);c.taps(A)
        assert c.mem[FLOW]==6 and c.mem[SEL]==0
        assert c.text(2,27,28).strip()=='A PLAY  X VOICE  B BACK'
        assert c.text(3,25,28).strip()=='CURRENT TRACK'
        c.ready(1)
        for row,track in enumerate(m.PLAYLIST):
            expected='GAMEPLAY VOICES' if track==5 else m.TITLES[track]
            assert c.text(3,9+row,28).strip()==expected,(row,expected,c.text(3,9+row,28))
        report={}
        for row,track in enumerate(m.PLAYLIST):
            if row:c.taps(DOWN)
            assert c.mem[SEL]==row
            assert c.vram[(9+row)*32+2]&1023==43
            begin=c.frames;c.taps(A);c.ready(track)
            assert bytes(c.apu_upload)==apu.PAYLOADS[track-1],track
            report[str(track)]=c.frames-begin
            if track>=8:
                assert c.text(3,24,28).strip()==m.TITLES[track]
                draw(c,out/f'{model.__name__}-{track}-{fast}.png')
        for i in range(30):
            c.taps(0x40);assert c.apu_ports[2]==i+1
        c.taps(DOWN);assert c.mem[SEL]==0
        c.taps(UP);assert c.mem[SEL]==len(m.PLAYLIST)-1
        c.taps(UP,len(m.PLAYLIST)-7);assert c.mem[SEL]==6
        c.taps(A);c.ready(8);c.taps(B);assert c.mem[FLOW]==2
        c.taps(DOWN,3);c.taps(A);assert c.mem[FLOW]==7
        from test_milestone43 import page,value
        page(c,3);assert value(c,0)=='JUKEBOX TRACK'
        c.taps(0x100);c.ready(1);assert value(c,0)=='DIPPER MAN'
        assert max(c.upload_frame_sizes)<=apu.b.CHUNK
        # Recheck a new long track from a fresh request after the Options route.
        c.taps(B);assert c.mem[FLOW]==2
        c.taps(DOWN,2);c.taps(A);assert c.mem[FLOW]==6
        c.taps(UP,2);assert c.mem[SEL]==len(m.PLAYLIST)-2
        c.taps(A);c.ready(15);assert bytes(c.apu_upload)==data[-1]
        return {'track_frames':report,'max_upload_bytes':max(c.upload_frame_sizes)}
    finally:apu.PAYLOADS=old_payloads;apu.b.CHUNK=old_chunk

def verify_options(old,entries,out):
    import test_milestone52 as ui
    from test_milestone53 import verify_rows
    # Keep all existing option/notice/save/cold-load checks; adapt only the
    # already-approved short M53 headings. Never rewrite historical tests.
    stock=types.SimpleNamespace(build=lambda:m.build(False,old,entries,False))
    enhanced=types.SimpleNamespace(build=lambda:m.build(True,old,entries,False))
    ui.m=types.SimpleNamespace(base=m.m53.base,PAL=m.m53.PAL,FONT_BYTES=m.m53.FONT_BYTES)
    ui.TARGETS=((Machine,stock),(FastSA1,enhanced))
    ui.verify_rows=verify_rows;ui.OUT=out/'options';ui.OUT.mkdir(parents=True,exist_ok=True)
    suite=unittest.TestSuite(ui.Tests(n) for n in ('test_graphical_tabs_controls_and_exit','test_pause_save_reset_and_old_reader'))
    assert unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()


def main():
    p=argparse.ArgumentParser();p.add_argument('--old-tracks',type=Path,required=True);p.add_argument('--new-tracks',type=Path,required=True);p.add_argument('--out-dir',type=Path,required=True)
    a=p.parse_args();a.out_dir.mkdir(parents=True,exist_ok=True);old,entries=m.load(a.old_tracks,a.new_tracks);report={}
    for name,enhanced,model in (('stock',False,Machine),('sa1',True,FastSA1)):
        slow=verify(enhanced,model,old,entries,False,a.out_dir)
        fast=verify(enhanced,model,old,entries,True,a.out_dir)
        assert sum(fast['track_frames'].values())<sum(slow['track_frames'].values())
        report[name]={'standard':slow,'fast_experimental':fast}
    verify_options(old,entries,a.out_dir)
    (a.out_dir/'model-report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
