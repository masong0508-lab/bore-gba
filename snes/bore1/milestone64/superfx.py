"""4 MiB GSU-2 map. The 65816 sees high ROM via C0-FF and the
GSU runs in cartridge RAM. The low 2 MiB keep their LoROM mapping.
"""

import struct
from hashlib import sha256

CODE = 0x300000


def repack(src, labels):
    assert len(src) == 0x400000
    r = bytearray(src)

    def fix(i, before, after):
        assert r[i : i + len(before)] == before and len(before) == len(after), hex(i)
        r[i : i + len(after)] = after

    # M40 through M61. Each table keeps its absolute offsets in the high half.
    for i in (
        0x1EA5,
        0x2A63,
        0x2A76,
        0x2A9A,
        0x2ABE,
        0x4610,
        0x4615,
        0x461A,
        0x7207,
        0x720F,
        0x7277,
        0x731A,
        0x735C,
        0x73C9,
        0x73D0,
        0x7485,
        0x7498,
        0x74E2,
        0x7525,
        0x752B,
        0x761E,
    ):
        assert r[i - 3] == 0xBF and 0x40 <= r[i] <= 0x44 and r[i - 1] >= 128
        r[i] += 0xA0
    for i in (
        0xF05,
        0xF42,
        0x1F03,
        0x2D87,
        0x61B3,
        0x6238,
        0x62B8,
        0x6305,
        0x6517,
        0x6673,
        0x699D,
        0x6B51,
        0x6E77,
        0x7042,
        0x7222,
        0x7570,
        0x7599,
        0x75C2,
        0x75EB,
        0x76C6,
        0x7748,
    ):
        assert r[i - 1] == 0xA9 and r[i + 1 : i + 4] == b"\x8d\x04\x43" and 0x40 <= r[i] <= 0x43
        r[i] += 0xA0
    fix(0x7ADA, bytes.fromhex("bf00805b"), bytes.fromhex("bf0000e4"))
    # Voices and six long SPC streams each occupy one whole HiROM bank.
    # X already includes the second half's 0x8000 at the segment boundary.
    for i, old in [(0x1B98, "bf0082fe"), (0x1BC4, "bf0002ff")]:
        fix(i - 3, bytes.fromhex(old), bytes.fromhex("bf0002e5"))
    music = [0x48, 0x4A, 0x4C, 0x4E, 0x50, 0x56]
    for idx, i in enumerate((0x7A4D, 0x4624, 0x7A0C, 0x4665, 0x46A6, 0x46E7)):
        for j in range(2):
            fix(
                i - 3 + 32 * j,
                bytes([0xBF, 0, 128 * (1 - j), music[idx] + j]),
                bytes([0xBF, 0, 0, 0xE6 + idx]),
            )
    # JSL stubs all enter the same code bank.
    calls = {v & 65535 for k, v in labels.items() if "_bank_" in k and v >> 16 == 0x60}
    count = 0
    for j in range(0x7FC0):
        if (
            r[j] == 0x22
            and r[j + 3] == 0x60
            and int.from_bytes(r[j + 1 : j + 3], "little") in calls
        ):
            r[j + 3] = 0xF0
            count += 1
    assert count >= 7, count
    # Relocate the fixed M62/63 instruction sites only. Never scan through
    # M64 graphics, string data or GSU programs for apparent operands.
    n = 0
    for i in range(CODE + 3, CODE + labels["m63_bank_bytes"]):
        bank = r[i]
        dma = r[i - 1] == 0xA9 and r[i + 1 : i + 4] == b"\x8d\x04\x43"
        read = r[i - 3] == 0xBF and r[i - 1] >= 128
        if 0x5C <= bank <= 0x6F and (dma or read):
            r[i] += 0x90
            n += 1
        elif 0x52 <= bank <= 0x55 and dma:
            r[i] += 0x8E
            if r[i + 4 : i + 7] == b"\xc2\x20\xa9":
                fix(i + 7, b"\0\x80\x8d\x02\x43", b"\0\0\x8d\x02\x43")
            else:
                fix(i - 21, b"\x69\0\x80\x8d\x02\x43", b"\x69\0\0\x8d\x02\x43")
    assert n == 245, n
    out = r[:0x200000] + bytearray(0x200000)

    def page(old, new, upper=True, length=32768):
        a = old * 32768
        b = (new - 0xC0) * 65536 + int(upper) * 32768
        assert not any(out[b : b + length]) and b + length <= len(out)
        out[b : b + length] = r[a : a + length]

    for j in range(5):
        page(0x40 + j, 0xE0 + j)
    for j in range(4):
        page(0x52 + j, 0xE0 + j, False)
    page(0x5B, 0xE4, False)
    page(0x7E, 0xE5, False, 65536)
    for j, bank in enumerate(music):
        page(bank, 0xE6 + j, False, 65536)
    for j in range(20):
        page(0x5C + j, 0xEC + j)
    # Super FX + RAM + battery. Preserve the 4 KiB save size on Snes9x.
    out[0x7FBD] = 2
    out[0x7FD5:0x7FD7] = b"\x20\x15"
    out[0x7FC0:0x7FD5] = b"BORE SUPER FX 2 M64".ljust(21)
    # Keep the exported debugger symbols consistent with the patched calls.
    for k, v in labels.items():
        if "_bank_" in k and v >> 16 == 0x60:
            labels[k] = 0xF00000 | (v & 0xFFFF)
    labels["gsu_relocations"] = n
    return out


def checksum(r):
    struct.pack_into("<HH", r, 0x7FDC, 65535, 0)
    cs = sum(r) & 65535
    struct.pack_into("<HH", r, 0x7FDC, cs ^ 65535, cs)
    assert sum(r) & 65535 == cs
    return sha256(r).hexdigest()
