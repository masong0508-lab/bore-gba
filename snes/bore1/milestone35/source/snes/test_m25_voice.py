"""Verify current 4 MiB stock LoROM voice bank and trigger paths."""
import sys
import build_milestone25 as b,build_milestone24 as m24
import test_milestone5 as apu
from verify_m25_stock import voice_test
if __name__=='__main__':
    apu.PAYLOADS=list(m24.AUDIO)+[b.voice_payload()[0]]
    print(voice_test())
