"""Install the expansion shelf while preserving compatibility with slot-only patches."""
import base64
import hashlib
import zlib
from struct import pack

from make_packs import cancel, num
from . import ep5_shelf

PREFIX_END = 0x1800000
CRC_FIX = 0x1102000
SPANS = sorted([*ep5_shelf.SPANS, (CRC_FIX, CRC_FIX + 4)])
PRE_PATCH = 'BORE-Expansion-Menu.bps'
POST_PATCH = 'BORE-Expansion-Menu-after-EP9.bps'


def install(original):
    rom = bytearray(original)
    ep5_shelf.apply(rom)
    assert len(rom) == len(original) and original[CRC_FIX:CRC_FIX+4] == b'\xff' * 4
    cursor = 0
    changes = bytearray(CRC_FIX + 4)
    for lo, hi in ep5_shelf.SPANS:
        assert cursor <= lo < hi <= CRC_FIX and rom[cursor:lo] == original[cursor:lo]
        changes[lo:hi] = bytes(a ^ b for a, b in zip(rom[lo:hi], original[lo:hi]))
        cursor = hi
    assert rom[cursor:] == original[cursor:]
    correction = cancel(len(changes), CRC_FIX, 0, changes)
    rom[CRC_FIX:CRC_FIX+4] = bytes(b ^ 255 for b in correction)
    assert zlib.crc32(original[:PREFIX_END]) == zlib.crc32(rom[:PREFIX_END])
    catalog = dict(prefix=hashlib.sha256(rom[:PREFIX_END]).hexdigest(),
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
