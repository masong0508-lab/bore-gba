"""Generate one direct upgrade from the verified depth edition.

The six numbered patches are still for the pinned December 9 ROM. This
separate BPS accepts the previous EP9 cartridge, installs the new EP4–9,
and leaves the first three optional slots exactly as they were. It writes
only ROM data; never opens or modifies a battery save.
"""
from pathlib import Path
import hashlib
import json
import zlib

from make_packs import bps_apply
from .shelf_install import write_bps

PREVIOUS_SHA = "a5bdfc7945430173462e263318a1d5c4ce6c689c1cc951bcb06c0c659ffdabad"
PREVIOUS_REV = "d4a87993112867c429a585e1c8a36a8b695fff0c"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def make(previous, final, original_base, bounds, shared_spans, dest):
    if sha(previous) != PREVIOUS_SHA:
        raise ValueError("Incorrect depth-edition reference cartridge")
    first, last = bounds[1][0], bounds[3][1]
    end = max(hi for lo, hi in bounds.values())
    assert len(original_base) == end and len(previous) > end and len(final) > end
    assert previous[first:last] == final[first:last]
    # Refuse unexpected base changes. The shared spans are precisely the
    # audited EP9 engine and menu hooks. All other base bytes are copied.
    cursor = 0
    for lo, hi in sorted(shared_spans):
        assert cursor <= lo < hi <= first
        assert previous[cursor:lo] == final[cursor:lo]
        cursor = hi
    assert previous[cursor:first] == final[cursor:first]
    spans = sorted(list(shared_spans) + [(last, len(final))])
    crc = zlib.crc32(previous)
    patch = write_bps(len(previous), crc, final, spans,
                      "BORE depth edition to current EP4–9; keep optional EP1–3")
    assert bps_apply(patch, previous) == final
    # Every legal optional layout has the same CRC. Apply the real patch
    # to all 256 layouts of the previous verified resident cartridge.
    # Installing this full upgrade intentionally fills EP4–8, while
    # EP1–3 remain installed or absent exactly as before.
    slot_crc = {}
    for i, (lo, hi) in bounds.items():
        blank = original_base[lo:hi]
        assert blank == b'\xff' * len(blank)
        assert zlib.crc32(previous[lo:hi]) == zlib.crc32(blank)
        assert zlib.crc32(final[lo:hi]) == zlib.crc32(blank)
        slot_crc[i] = f'{zlib.crc32(blank):08x}'
    src = bytearray(previous)
    checked = 0
    for mask in range(256):
        for i, (lo, hi) in bounds.items():
            src[lo:hi] = (previous if mask & (1 << (i-1)) else original_base)[lo:hi]
        assert zlib.crc32(src) == crc
        target = bps_apply(patch, src)
        assert target[:first] == final[:first]
        assert target[first:last] == src[first:last]
        assert target[last:] == final[last:]
        checked += 1
    # A nonmatching version must not be accepted by the standard patcher.
    damaged = bytearray(previous)
    damaged[0x1000] ^= 1
    try:
        bps_apply(patch, damaged)
    except ValueError:
        pass
    else:
        raise AssertionError("refresh accepted a damaged source")
    dest.mkdir(parents=True, exist_ok=True)
    name = 'BORE-EP4-9-Refresh-from-Depth.bps'
    (dest/name).write_bytes(patch)
    report = dict(source_revision=PREVIOUS_REV, source_sha256=PREVIOUS_SHA,
                  target_sha256=sha(final), patch_sha256=sha(patch),
                  source_size=len(previous), target_size=len(final),
                  tested_optional_layouts=checked, original_optional_packs_preserved=True,
                  installs_all_ep4_to_ep9=True, source_corruption_rejected=True,
                  slot_crc32=slot_crc)
    (dest/'refresh-verification.json').write_text(json.dumps(report, indent=2)+'\n')
    return report
