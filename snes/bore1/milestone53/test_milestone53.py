#!/usr/bin/env python3
"""Keep M52 settings tests, and compare exact audio transfers on both mappers."""
import argparse
import hashlib
import json
import struct
import unittest
from pathlib import Path
import build_milestone53 as m
import test_milestone52 as prior_tests
from verify_m28 import Machine, FastSA1, A, START, DOWN, FLOW
from test_m34_audio import apu, PAYLOADS

def verify_rows(c):
    n = c.mem[m.base.PAGE]
    title, ids = m.base.PAGES[n]
    assert c.text(1,8,30).strip() == f'{title}  {n+1}/8'
    for row, item in enumerate(ids):
        assert c.text(3,9+2*row,13).strip() == m.base.OPTIONS[item][0]
    assert c.text(2,19,28).strip() == m.base.OPTIONS[ids[c.mem[0x121]]][3]
    assert c.text(2,18,28).strip() == ''
    assert c.text(2,26,28).strip() == 'L/R TAB   A SET   B BACK'
    assert c.text(2,25,28).strip() == c.text(2,27,28).strip() == ''

def check_audio(enhanced, model, fast):
    rom, labels = m.build(enhanced, fast)
    apu.PAYLOADS = PAYLOADS
    old = apu.b.CHUNK
    apu.b.CHUNK = m.CAP if fast else m.OLD_CAP
    try:
        c = model(rom, labels)
        c.run_to_frame()
        c.taps(START); c.taps(DOWN, 2); c.taps(A)
        assert c.mem[FLOW] == 6
        c.ready(1)
        report = {}
        for track in (2, 3, 6, 7, 4, 5):
            start = c.frames
            c.taps(DOWN); c.taps(A); c.ready(track)
            assert bytes(c.apu_upload) == PAYLOADS[track-1]
            report[str(track)] = c.frames - start
        assert max(c.upload_frame_sizes) <= apu.b.CHUNK
        return dict(track_frames=report, max_chunk=max(c.upload_frame_sizes))
    finally:
        apu.b.CHUNK = old

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output', type=Path, required=True)
    a=p.parse_args()
    a.output.mkdir(parents=True, exist_ok=True)
    prior_tests.m = m
    prior_tests.verify_rows = verify_rows
    prior_tests.TARGETS = ((Machine, m.Stock), (FastSA1, m.Enhanced))
    prior_tests.OUT = a.output / 'model-previews'
    suite = unittest.TestSuite(prior_tests.Tests(name) for name in (
        'test_graphical_tabs_controls_and_exit', 'test_pause_save_reset_and_old_reader'))
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
        raise SystemExit(1)
    report={}
    for name, enhanced, model in (('stock',False,Machine),('sa1',True,FastSA1)):
        baseline, _ = m.previous.build(enhanced)
        normal, labels = m.build(enhanced)
        fast, _ = m.build(enhanced, True)
        # Exact M52 baseline and identical audio/gameplay outside two menu
        # windows plus the header. Experimental ROM differs only by one
        # bounded instruction operand and its checksum.
        assert hashlib.sha256(baseline).hexdigest() == (
            'b6f8de5534616296480dbad7f875a8c868dcc70ffa98660f69e33df0754ef61c' if enhanced else
            '1feaa04e76930e0ce0ca6b49e1428934b94052f38522edd304e5099108fcaddf')
        masked = bytearray(normal)
        for p,n in ((m.base.MAP_OFFSET,m.OPT_SIZE),(m.base.m29.MAPBANK*0x8000,12*2048),(0x7fc0,32)):
            masked[p:p+n] = baseline[p:p+n]
        assert masked == baseline
        masked = bytearray(fast)
        off = m.speed_patch(bytearray(normal),labels)
        masked[off] = normal[off]
        masked[0x7fdc:0x7fe0] = normal[0x7fdc:0x7fe0]
        assert masked == normal
        slow_result = check_audio(enhanced,model,False)
        fast_result = check_audio(enhanced,model,True)
        assert fast_result['max_chunk'] > slow_result['max_chunk']
        assert sum(fast_result['track_frames'].values()) < sum(slow_result['track_frames'].values())
        report[name] = {'standard':slow_result,'experimental':fast_result}
    (a.output/'audio-transfer-model.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__': main()
