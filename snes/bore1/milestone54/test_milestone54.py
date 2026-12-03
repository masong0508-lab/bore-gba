#!/usr/bin/env python3
"""Controller-driven native transfers, UI text, original data preservation."""
import argparse,json
from pathlib import Path
import build_milestone54 as m
from verify_m28 import Machine,FastSA1,A,B,START,UP,DOWN,FLOW,SEL
from test_m34_audio import apu,PAYLOADS
from render_m14_preview import draw

def verify(enhanced,model,data,fast,out):
    rom,labels=m.build(enhanced,data,fast)
    old,_=m.prior.build(enhanced,fast)
    masked=bytearray(rom)
    # Only these explicit windows can differ from M53.
    ranges=[(0,0x8000),(m.TEXT_START,m.TEXT_START+11*160),
            (m.m29.MAPBANK*0x8000+5*2048,m.m29.MAPBANK*0x8000+6*2048),
            (m.prior.base.VALUE_OFFSET+(6*8+7)*32,m.prior.base.VALUE_OFFSET+(6*8+8)*32),
            (m.prior.base.MAP_OFFSET+3*2048,m.prior.base.MAP_OFFSET+4*2048)]
    ranges += [(m.TRACK_START+i*m.STRIDE,m.TRACK_START+i*m.STRIDE+len(d)) for i,d in enumerate(data)]
    for a,b in ranges:masked[a:b]=old[a:b]
    assert masked==old
    old_payloads,old_chunk=apu.PAYLOADS,apu.b.CHUNK
    apu.PAYLOADS=[*PAYLOADS,*data];apu.b.CHUNK=m.prior.CAP if fast else m.prior.OLD_CAP
    try:
        c=model(rom,labels);c.run_to_frame();c.taps(START);c.taps(DOWN,2);c.taps(A)
        assert c.mem[FLOW]==6 and c.mem[SEL]==0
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
            if track in (8,9,10):
                assert ('NOW: '+m.TITLES[track])[:27] in c.text(3,24,27)
                draw(c,out/f'{model.__name__}-{track}-{fast}.png')
        for i in range(30):
            c.taps(0x40);assert c.apu_ports[2]==i+1
        c.taps(DOWN);assert c.mem[SEL]==0
        c.taps(UP);assert c.mem[SEL]==9
        c.taps(UP,3);assert c.mem[SEL]==6
        c.taps(A);c.ready(8);c.taps(B);assert c.mem[FLOW]==2
        c.taps(DOWN,3);c.taps(A);assert c.mem[FLOW]==7
        from test_milestone43 import page,value
        page(c,3);assert value(c,0)=='JUKEBOX TRACK'
        c.taps(0x100);c.ready(1);assert value(c,0)=='DIPPER MAN'
        assert max(c.upload_frame_sizes)<=apu.b.CHUNK
        return {'track_frames':report,'max_upload_bytes':max(c.upload_frame_sizes)}
    finally:apu.PAYLOADS=old_payloads;apu.b.CHUNK=old_chunk

def main():
    p=argparse.ArgumentParser();p.add_argument('--tracks',type=Path,required=True);p.add_argument('--out-dir',type=Path,required=True)
    a=p.parse_args();a.out_dir.mkdir(parents=True,exist_ok=True);data=m.payloads(a.tracks);report={}
    for name,enhanced,model in (('stock',False,Machine),('sa1',True,FastSA1)):
        slow=verify(enhanced,model,data,False,a.out_dir)
        fast=verify(enhanced,model,data,True,a.out_dir)
        assert sum(fast['track_frames'].values())<sum(slow['track_frames'].values())
        report[name]={'standard':slow,'fast_experimental':fast}
    (a.out_dir/'model-report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
