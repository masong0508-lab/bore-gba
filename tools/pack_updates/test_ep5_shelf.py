"""Step the actual shared shelf controller, including the original four-word EP4 gate."""

import struct


def verify(rom):
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
    from unicorn.arm_const import (
        UC_ARM_REG_R0,
        UC_ARM_REG_R1,
        UC_ARM_REG_R4,
        UC_ARM_REG_LR,
        UC_ARM_REG_SP,
        UC_ARM_REG_PC,
    )

    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    for at, size in ((0x08000000, 0x2000000), (0x02000000, 0x40000), (0x03000000, 0x8000)):
        cpu.mem_map(at, size)
    cpu.mem_write(0x08000000, bytes(rom))
    stop, sp = 0x08010000, 0x03007400
    key, pack, night, menu = 0x080279C4, 0x080B49CC, 0x099EB008, 0x0804870C
    want = []

    def monitor(uc, addr, size, ctx):
        value = 0
        if addr == key:
            assert keys, "unexpected button poll"
            value = keys.pop(0)
        elif addr == pack:
            opened.append((uc.reg_read(UC_ARM_REG_R0), uc.reg_read(UC_ARM_REG_R1)))
        elif addr == night:
            opened.append("night")
        elif addr == menu:
            p = uc.reg_read(UC_ARM_REG_R0)
            opened.append(bytes(uc.mem_read(p, 40)).split(b"\0")[0].decode())
            value = 0xFFFFFFFF
        elif addr in (
            0x08027FA8,
            0x08027E08,
            0x080524D0,
            0x08050280,
            0x08038FEC,
            0x03000420,
            0x0300072C,
            0x0803953C,
        ):
            pass  # original presentation primitives
        else:
            return
        if addr in (pack, night, menu):
            assert opened == want[: len(opened)], (opened, want)
        uc.reg_write(UC_ARM_REG_R0, value)
        uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))

    for address in (
        key,
        pack,
        night,
        menu,
        0x08027FA8,
        0x08027E08,
        0x080524D0,
        0x08050280,
        0x08038FEC,
        0x03000420,
        0x0300072C,
        0x0803953C,
    ):
        cpu.hook_add(UC_HOOK_CODE, monitor, begin=address, end=address)

    # With a mission active, the shelf starts at its native pack. One press
    # can navigate and open simultaneously. No render stubs choose the route.
    def attempt(active, actions, expected, ingame=0, modal=0):
        nonlocal keys, opened, want
        want = expected
        cpu.mem_write(0x0203C698, bytes([active]))
        cpu.mem_write(0x0203D1B1, bytes([modal]))
        keys, opened = list(actions), []
        cpu.reg_write(UC_ARM_REG_SP, sp)
        cpu.reg_write(UC_ARM_REG_LR, stop + 1)
        cpu.reg_write(UC_ARM_REG_R0, ingame)
        cpu.reg_write(UC_ARM_REG_R4, 0x1234ABCD)
        cpu.emu_start(0x080B6939, stop, count=500000)
        assert opened == expected, (opened, expected)
        assert not keys and cpu.reg_read(UC_ARM_REG_PC) == stop
        assert cpu.reg_read(UC_ARM_REG_SP) == sp and cpu.reg_read(UC_ARM_REG_R4) == 0x1234ABCD
        assert cpu.mem_read(0x0203C698, 1)[0] == active

    keys, opened = [], []
    gate4 = struct.pack("<4I", 0x4B505842, 3, 1, 0x098E0000)
    gate5 = b"BORE5GBA"
    cases = 0
    for h4, h5, expected in [
        (gate4, gate5, "night"),
        (gate4, b"\xff" * 8, "INSTALL EP5"),
        (b"\xff" * 16, gate5, "INSTALL EP4 BORTUA FIGHTER"),
        (b"\xff" * 16, b"\xff" * 8, "INSTALL EP4 AND EP5"),
    ]:
        cpu.mem_write(0x098E0000, h4)
        cpu.mem_write(0x099EB000, h5)
        # Right+A launches and B held while returning from it cannot close
        # the shelf. After release, Left+A must open Bortua Fighter again.
        attempt(4, [0, 17, 2, 2, 0, 33, 0, 2], [expected, (3, 0)])
        cases += 1
    for i in range(4):
        broken = bytearray(gate4)
        broken[4 * i] ^= 1
        cpu.mem_write(0x098E0000, bytes(broken))
        cpu.mem_write(0x099EB000, gate5)
        attempt(4, [0, 257, 0, 2], ["INSTALL EP4 BORTUA FIGHTER"])
        cases += 1
    cpu.mem_write(0x098E0000, gate4)
    for i in range(8):
        broken = bytearray(gate5)
        broken[i] ^= 1
        cpu.mem_write(0x099EB000, bytes(broken))
        attempt(8, [0, 513, 0, 2], ["INSTALL EP5"])
        cases += 1
    cpu.mem_write(0x099EB000, gate5)
    for pid in (0, 1, 2, 3, 7, 4, 5):
        for ingame in (0, 1):
            attempt(pid + 1, [0, 1, 0, 2], [(pid, ingame)], ingame)
            cases += 1
    for active, press, want in ((6, 17, 0), (1, 33, 5), (7, 1, 0), (8, 17, 4), (4, 33, 2)):
        attempt(active, [0, press, 0, 2], [(want, 0)])
        cases += 1
    attempt(8, [0, 1], [(7, 1)], 1, 1)
    cases += 1
    return {"shelf_thumb_routes": cases}


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path, help="A GBA ROM with the EP5 shelf installed")
    print(verify(parser.parse_args().rom.read_bytes()))
