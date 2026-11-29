#!/usr/bin/env python3
"""Verify original BORE 1 GBA V15 and native PR102 cartridges and expansion patches."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import tarfile
import tempfile
import zlib

from make_packs import bps_apply
from verify_bore1_current_gba import original_clips


ROOT = Path(__file__).resolve().parents[1]
RECOVERY = ROOT / "recovery" / "bore1-m35-gba"
VARIANTS = ("GBA_Native_PR102", "GBA_V15")
SLOTS = (
    ("BORE-EP1-BORE-OUT-MAN.bps", 0x1800000, 0x1840000),
    ("BORE-EP2-BOREZIES.bps", 0x1840000, 0x18A0000),
    ("BORE-EP3-WORLD-WAR-BORE.bps", 0x18A0000, 0x18E0000),
    ("BORE-EP4-BORTUA-FIGHTER.bps", 0x18E0000, 0x1A20000),
    ("BORE-EP7-BOREAGOTCHI.bps", 0x1A20000, 0x1A60000),
    ("BORE-EP8-BOREPILOGUE.bps", 0x1A60000, 0x1AA0000),
    ("BORE-EP6-BOREFORE-TIME.bps", 0x1AA0000, 0x1B60000),
)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def check_file(path, expected):
    check(path.stat().st_size == expected["bytes"], f"Wrong size for {path.name}")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    check(digest.hexdigest() == expected["sha256"], f"SHA-256 mismatch for {path.name}")


def read_archive(staging):
    manifest = json.loads((RECOVERY / "manifest.json").read_text())
    archive_spec = manifest["archive"]
    combined = staging.parent / "recovered-gba.tar.xz"
    with combined.open("xb") as output:
        for part in archive_spec["parts"]:
            name = part["name"]
            check(Path(name).name == name and name not in ("", ".", ".."), "Unexpected part name")
            path = RECOVERY / name
            check_file(path, part)
            with path.open("rb") as src:
                shutil.copyfileobj(src, output)
    check_file(combined, archive_spec)

    names = ["README.txt", "bore-base.gba", "bore.gba"]
    names.extend(f"packs/{name}" for name, _, _ in SLOTS)
    pending = {f"{variant}/{name}" for variant in VARIANTS for name in names}
    pending.add("GBA_V15/pack_verification.json")
    check(set(manifest["files"]) == pending, "Expected the 21 original files")
    with tarfile.open(combined, "r|xz") as tar:
        for member in tar:
            # Compare against complete names before opening a filesystem destination.
            check(member.name in pending and member.isreg(), f"Unexpected archive member {member.name!r}")
            pending.remove(member.name)
            expected = manifest["files"][member.name]
            check(member.size == expected["bytes"], f"Wrong member size for {member.name}")
            dest = staging / member.name
            dest.parent.mkdir(parents=True, exist_ok=True)
            with tar.extractfile(member) as src, dest.open("xb") as output:
                shutil.copyfileobj(src, output)
            check_file(dest, expected)
    check(not pending, f"Missing members: {sorted(pending)}")


def verify_variant(folder, voices):
    base = (folder / "bore-base.gba").read_bytes()
    full = (folder / "bore.gba").read_bytes()
    check(len(base) == len(full) == SLOTS[-1][2], "Unexpected GBA ROM length")
    for filename, rom in (("bore.gba", full), ("bore-base.gba", base)):
        for name, clip in voices.items():
            check(clip in rom, f"{folder.name}/{filename} lacks original voice {name}")

    patches = []
    for name, start, end in SLOTS:
        patch = (folder / "packs" / name).read_bytes()
        check(bps_apply(patch, base) == base[:start] + full[start:end] + base[end:],
              f"Unexpected slot contents for {name}")
        patches.append(patch)
    for order in (patches, reversed(patches)):
        current = base
        for patch in order:
            current = bps_apply(patch, current)
        check(current == full, f"All seven patches did not reconstruct {folder.name}/bore.gba")

    base_crc = zlib.crc32(base)
    for mask in range(1 << len(SLOTS)):
        partial = bytearray(base)
        for i, (_, start, end) in enumerate(SLOTS):
            if mask & (1 << i):
                partial[start:end] = full[start:end]
        check(zlib.crc32(partial) == base_crc, f"Bad CRC for subset {mask}")
    print(f"{folder.name}: 54 exact voices in each ROM, 7 patches, 128 subset CRCs "
          f"and both full application orders passed (CRC32 {base_crc:08X})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="extract into a new or empty directory after verification")
    output = parser.parse_args().output
    if output is not None:
        output = output.absolute()
        if output.is_symlink() or (output.exists() and (not output.is_dir() or any(output.iterdir()))):
            parser.error("--output must name a new or empty directory")
        output.parent.mkdir(parents=True, exist_ok=True)
    # Check the pinned originals, so future appended voices do not invalidate
    # these historical cartridges. The original sound IDs and bytes stay fixed.
    voices = original_clips()
    check(len(voices) == len(set(voices.values())) == 54 and all(voices.values()),
          "Expected 54 distinct original GBA voice assets")
    with tempfile.TemporaryDirectory(dir=output.parent if output else None) as temp:
        staging = Path(temp) / "verified"
        staging.mkdir()
        read_archive(staging)
        for variant in VARIANTS:
            verify_variant(staging / variant, voices)
        if output is not None:
            os.replace(staging, output)
    print("Verified all 21 original files" + (f" and extracted to {output}" if output else ""))


if __name__ == "__main__":
    main()
