"""Isolate long-running inherited audio/voice cases on the M27 stock ROM."""
import json,types
from pathlib import Path
import build_milestone27 as m,build_milestone25 as old
import verify_m25_stock as v
import test_milestone5 as apu
from test_milestone7 import test as audio_test
import build_milestone24 as m24
b=types.SimpleNamespace(**{**vars(old),'build':m.Stock.build});v.b=b
apu.PAYLOADS=list(m24.AUDIO)+[b.voice_payload()[0]]
if __import__('sys').argv[1]=='voice':
    r=v.voice_test();print(json.dumps(r,indent=2));Path('m27_voice_verification.json').write_text(json.dumps(r,indent=2))
else:
    audio=v.adapted(audio_test,[("len(rom)==0x80000", "len(rom)==expected_size"),("rom[(2*idx+1)*0x8000:(2*idx+1)*0x8000+len(p)]==p","rom[m24.AUDIO_OFFSETS[idx]:m24.AUDIO_OFFSETS[idx]+len(p)]==p")])
    r=audio(b);print(json.dumps(r,indent=2));Path('m27_audio_verification.json').write_text(json.dumps(r,indent=2))
