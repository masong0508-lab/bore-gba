"""Check the original playable voice clips in the current full and base GBA builds."""

import argparse
import hashlib
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROM_START = 0x08000000
FIRST_VOICE_ID = 29  # SFX_VOICE0 in the original GBA sound table
ORIGINAL_VOICES = 54
# Digest of each original voice name, NUL, and binary SHA-256 in sound ID order.
# This pins the original clips even if a source clip and both ROMs change together.
ORIGINAL_DIGEST = "7fa431f11ecea73254175b8df61423abb2d273377508ed2be606559c4ddc24d1"


def original_clips():
    header = (ROOT / "source/voices.h").read_text()
    names = re.findall(r"^\s*X\((\w+)\)", header, re.MULTILINE)[:ORIGINAL_VOICES]
    digest = hashlib.sha256()
    clips = {}
    for name in names:
        symbol = f"v_{name}"
        data = (ROOT / "source/sfx" / f"{symbol}.adp").read_bytes()
        digest.update(name.encode("ascii") + b"\0" + hashlib.sha256(data).digest())
        clips[symbol] = data
    if len(clips) != ORIGINAL_VOICES or digest.hexdigest() != ORIGINAL_DIGEST:
        raise SystemExit("Original GBA voice names, sound IDs, or source clip bytes have changed")
    return clips


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roms", type=Path, nargs="*", default=[ROOT / "bore.gba", ROOT / "bore-base.gba"])
    parser.add_argument("--elf", type=Path, default=ROOT / "bore.elf")
    args = parser.parse_args()
    clips = original_clips()
    listing = subprocess.check_output(["arm-none-eabi-nm", "--defined-only", str(args.elf)], text=True)
    symbols = {name: int(address, 16) for address, name in
               re.findall(r"^([0-9a-fA-F]+)\s+\w\s+(\S+)$", listing, re.MULTILINE)}
    missing = (set(clips) | {"sfxTab"}) - symbols.keys()
    if missing:
        raise SystemExit(f"{args.elf}: missing audio symbols: {', '.join(sorted(missing))}")
    for path in args.roms:
        rom = path.read_bytes()
        for sound_id, (symbol, data) in enumerate(clips.items(), start=FIRST_VOICE_ID):
            address = symbols[symbol]
            offset = address - ROM_START
            if offset < 0 or rom[offset:offset + len(data)] != data:
                raise SystemExit(f"{path}: {symbol} does not match its source clip at ROM address {address:#010x}")
            slot = symbols["sfxTab"] - ROM_START + 4 * sound_id
            if slot < 0 or rom[slot:slot + 4] != address.to_bytes(4, "little"):
                raise SystemExit(f"{path}: sound ID {sound_id} does not point to {symbol}")
        print(f"{path.name}: all {len(clips)} original voices match their source bytes and sound IDs")


if __name__ == "__main__":
    main()
