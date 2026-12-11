"""Install the expansion shelf while preserving compatibility with slot-only patches."""
import base64
import hashlib
import zlib
from struct import pack

from make_packs import cancel, num
from . import ep5_shelf, ep6_dispatch

PREFIX_END = 0x1800000
CRC_FIX = 0x1102000
DISPATCH_FIX = 0x1102200
SHELF_SPANS = [*ep5_shelf.SPANS, (CRC_FIX, CRC_FIX + 4)]
DISPATCH_SPANS = [*ep6_dispatch.SPANS, (DISPATCH_FIX, DISPATCH_FIX + 4)]
SPANS = sorted(SHELF_SPANS + DISPATCH_SPANS)
PRE_PATCH = 'BORE-Expansion-Menu.bps'
POST_PATCH = 'BORE-Expansion-Menu-after-EP9.bps'


def install_feature(original, feature, fix):
    rom = bytearray(original)
    feature.apply(rom)
    assert len(rom) == len(original) and original[fix:fix+4] == b'\xff' * 4
    cursor = 0
    changes = bytearray(fix + 4)
    for lo, hi in feature.SPANS:
        assert cursor <= lo < hi <= fix and rom[cursor:lo] == original[cursor:lo]
        changes[lo:hi] = bytes(a ^ b for a, b in zip(rom[lo:hi], original[lo:hi]))
        cursor = hi
    assert rom[cursor:] == original[cursor:]
    correction = cancel(len(changes), fix, 0, changes)
    rom[fix:fix+4] = bytes(b ^ 255 for b in correction)
    assert zlib.crc32(original[:PREFIX_END]) == zlib.crc32(rom[:PREFIX_END])
    return bytes(rom)


def install(original):
    # Each feature must preserve the source CRC on its own. Players can
    # install the shelf and the caravan preview on separate cartridges.
    shelf = install_feature(original, ep5_shelf, CRC_FIX)
    dispatch = install_feature(original, ep6_dispatch, DISPATCH_FIX)
    rom = bytearray(shelf)
    for lo, hi in DISPATCH_SPANS:
        assert shelf[lo:hi] == original[lo:hi]
        rom[lo:hi] = dispatch[lo:hi]
    assert zlib.crc32(rom) == zlib.crc32(original)
    catalog = dict(prefix=hashlib.sha256(rom[:PREFIX_END]).hexdigest(),
                   partialPrefixes=[hashlib.sha256(image[:PREFIX_END]).hexdigest()
                                    for image in (shelf, dispatch)],
                   spans=[[a, base64.b64encode(rom[a:b]).decode()] for a,b in SPANS])
    return bytes(rom), catalog


def write_bps(source_size, source_crc, target, spans, description):
    """Copy all source bytes outside sorted replacement spans, even for partial installs."""
    note = description.encode()
    out = bytearray(b'BPS1' + num(source_size) + num(len(target)) + num(len(note)) + note)
    cursor = 0
    for lo, hi in spans:
        assert cursor <= lo < hi <= len(target)
        if lo > cursor:
            assert lo <= source_size
            out.extend(num((lo - cursor - 1) * 4))
        out.extend(num((hi - lo - 1) * 4 + 1))
        out.extend(target[lo:hi])
        cursor = hi
    if cursor < len(target):
        assert len(target) <= source_size
        out.extend(num((len(target) - cursor - 1) * 4))
    out.extend(pack('<II', source_crc, zlib.crc32(target)))
    out.extend(pack('<I', zlib.crc32(out)))
    return bytes(out)
