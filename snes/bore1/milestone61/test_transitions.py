#!/usr/bin/env python3
"""Exercise queued native song requests on the actual emitted stock/SA-1 code."""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "milestone60"))
import build_milestone60 as m60
from test_m34_audio import PAYLOADS, apu
from verify_m28 import A, B, DOWN, FLOW, START, UP, FastSA1, Machine

QUEUED, TRACK = 0x01FB, 21


def run(rom, labels, machine):
    payloads = list(PAYLOADS) + [b""] * 8
    for track, (pos, size, _) in m60.EXTRA.items():
        payloads[track - 1] = bytes(rom[pos:pos + size])
    previous = apu.PAYLOADS, apu.b.CHUNK
    cap = 448 if "m58_step" in labels else 128
    apu.PAYLOADS, apu.b.CHUNK = payloads, cap
    try:
        c = machine(rom, labels)
        c.run_to_frame()
        c.ready(1)
        c.mem[QUEUED] = 0xA5  # WRAM can contain anything before first entry.
        c.taps(START)
        c.taps(DOWN, 2)
        c.taps(A)
        assert c.mem[FLOW] == 6 and c.mem[QUEUED] == 0
        c.taps(A)                    # active upload of track 2
        c.taps(DOWN)
        c.taps(A)                    # queue track 3
        assert c.mem[21] == 2 and c.mem[QUEUED] == 3
        assert c.text(21, 25, 6) == "QUEUED"
        c.taps(DOWN)
        c.taps(A)                    # replace it with track 6
        assert c.mem[21] == 2 and c.mem[QUEUED] == 6
        c.taps(UP)                   # moving cursor never changes the request
        c.ready(6, limit=1100)
        assert c.mem[QUEUED] == 0 and c.completed[-2:] == [2, 6]
        assert bytes(c.apu_upload) == payloads[5]
        c.taps(A)                    # track 3 now loading
        c.taps(DOWN)
        c.taps(A)
        assert c.mem[QUEUED] == 6
        c.taps(UP)
        c.taps(A)                    # selecting active track cancels queue
        assert c.mem[QUEUED] == 0 and c.mem[21] == 3 and c.mem[72]
        c.taps(DOWN)
        c.taps(A)
        c.taps(B)                    # abandoning the queue preserves current transfer
        assert c.mem[FLOW] == 2 and c.mem[QUEUED] == 0
        c.ready(3)
        assert bytes(c.apu_upload) == payloads[2]
        assert max(c.upload_frame_sizes) == cap

        # No driver: each explicit request still receives just its finite
        # attempt. The one queued request is consumed even after a timeout.
        silent = machine(rom, labels, apu=False)
        silent.run_to_frame()
        for _ in range(250):
            silent.frame()
        silent.taps(START)
        silent.taps(DOWN, 2)
        silent.taps(A)
        silent.taps(A)
        silent.taps(DOWN)
        silent.taps(A)
        assert silent.mem[QUEUED] == 3
        for _ in range(500):
            silent.frame()
        assert silent.mem[TRACK] == 3 and silent.mem[QUEUED] == 0
        assert not silent.mem[72] and not silent.mem[33]
        assert silent.text(3, 25, 18).strip() == "AUDIO UNAVAILABLE"
        return {"completed": c.completed, "max_upload": max(c.upload_frame_sizes)}
    finally:
        apu.PAYLOADS, apu.b.CHUNK = previous


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rom-dir", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args()
    result = {}
    for name, model in (("stock", Machine), ("sa1", FastSA1)):
        path = args.rom_dir / f"bore1-m61-{name}.sfc"
        result[name] = run(path.read_bytes(), json.loads(path.with_suffix(".labels.json").read_text()), model)
    args.out_dir.mkdir(exist_ok=True, parents=True)
    (args.out_dir / "transition-model.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
