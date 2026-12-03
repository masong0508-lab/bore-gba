#!/usr/bin/env python3
"""Measure the new arrangement's first audible PCM and exercise queued A presses."""
import argparse
import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "milestone58"))
from smoke_jukebox import PLAYLIST, m41, ready

QUEUED = 0x01FB
FLOW, SELECTION, TRACK, STATE = 0x120, 0x121, 21, 72


def enter(core):
    core.run(750)
    for button in ("START", "DOWN", "DOWN", "A"):
        core.tap(button)
    assert core.byte(FLOW) == 6
    ready(core, 1)


def measure_song(core, track):
    """Frame 1 starts at the A press. Exclude old PCM tail using upload silence."""
    input_frame = onset = ready_frame = None
    quiet_frames = 0
    crossed_silence = False
    for frame in range(1, 902):
        core.audio.clear()
        core.run(1, *(("A",) if frame <= 4 else ()))
        pcm = np.frombuffer(core.audio, dtype=np.int16).astype(np.int32)
        peak = int(np.abs(pcm).max()) if len(pcm) else 0
        target = core.byte(TRACK) == track
        state = core.byte(STATE)
        if target and input_frame is None:
            input_frame = frame
        if target and len(pcm) and state in (1, 2):
            quiet_frames = quiet_frames + 1 if peak <= 16 else 0
            crossed_silence |= quiet_frames >= 8
        if target and state == 0 and core.byte(33) and ready_frame is None:
            ready_frame = frame
        # The IPL accepted this song in full (state 3 or ready). Eight
        # consecutive quiet upload frames separate it from the old DSP tail.
        if crossed_silence and target and state in (0, 3) and peak > 100 and onset is None:
            onset = frame
        if onset is not None and ready_frame is not None:
            assert input_frame <= 4
            return {"accepted": input_frame, "ready": ready_frame, "first_audible": onset}
    raise AssertionError((track, input_frame, crossed_silence, onset, ready_frame))


def button_latency(core, button, target, expected):
    for frame in range(1, 6):
        core.run(1, button)
        if core.byte(target) == expected:
            core.run(3)
            return frame
    raise AssertionError((button, hex(target), expected, core.byte(target)))


def measure(args, rom, exercise_queue):
    core = m41.old.legacy.Snes9x(SimpleNamespace(core=args.core, rom=rom, output=args.output, region=args.region))
    report = {"sha256": hashlib.sha256(rom.read_bytes()).hexdigest(), "tracks": {}}
    try:
        enter(core)
        for row, track in enumerate(PLAYLIST[:-1]):
            if row:
                core.tap("DOWN")
            assert core.byte(SELECTION) == row
            report["tracks"][str(track)] = measure_song(core, track)
            core.run(24)
        if exercise_queue:
            core.tap("DOWN")  # voice mode loading; choose the next song while busy
            core.tap("A")
            assert core.byte(TRACK) == 5 and core.byte(STATE)
            timings = {}
            timings["down_while_uploading"] = button_latency(core, "DOWN", SELECTION, 0)
            timings["queue_track_2"] = button_latency(core, "A", QUEUED, 2)
            assert "QUEUED" in m41.text(core, 25) and core.byte(TRACK) == 5
            timings["next_row"] = button_latency(core, "DOWN", SELECTION, 1)
            timings["replace_with_track_3"] = button_latency(core, "A", QUEUED, 3)
            seen = set()
            for frame in range(1300):
                seen.add(core.byte(TRACK))
                if core.byte(TRACK) == 3 and core.byte(33) and not core.byte(STATE):
                    break
                core.run(1)
            else:
                raise AssertionError("The queued native song never started")
            assert seen == {5, 3} and not core.byte(QUEUED)
            core.run(2)
            assert "QUEUED" not in m41.text(core, 25)
            core.audio.clear()
            core.run(120)
            assert np.abs(np.frombuffer(core.audio, dtype=np.int16).astype(np.int32)).max() > 100
            report["controller_frames"] = timings
            report["queued_selection_to_ready_frames_after_release"] = frame
    finally:
        core.close()
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for n in ("core", "rom", "reference-rom", "output"):
        parser.add_argument("--" + n, type=Path, required=True)
    parser.add_argument("--region", choices=("ntsc", "pal"), required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    report = {"passed": False, "region": args.region, "units": "emulated video frames since A press"}
    try:
        report["m60"] = measure(args, args.reference_rom, False)
        report["m61"] = measure(args, args.rom, True)
        totals = {k: sum(row["first_audible"] for row in report[k]["tracks"].values()) for k in ("m60", "m61")}
        report["first_audible_total"] = totals
        for track, baseline in report["m60"]["tracks"].items():
            candidate = report["m61"]["tracks"][track]
            assert candidate["first_audible"] <= baseline["first_audible"], (track, candidate, baseline)
        assert totals["m61"] < totals["m60"], totals
        report["passed"] = True
    finally:
        (args.output / "transitions.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
