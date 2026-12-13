"""Step the actual shared shelf controller, including the original four-word EP4 gate."""

import struct


def verify(rom):
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE, UC_HOOK_MEM_WRITE, UC_HOOK_MEM_INVALID
    from unicorn.arm_const import (
        UC_ARM_REG_R0,
        UC_ARM_REG_R1,
        UC_ARM_REG_R2,
        UC_ARM_REG_R4,
        UC_ARM_REG_LR,
        UC_ARM_REG_SP,
        UC_ARM_REG_PC,
    )

    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    for at, size in ((0x08000000, 0x2000000), (0x02000000, 0x40000), (0x03000000, 0x8000),
                     (0x06000000, 0x20000)):
        cpu.mem_map(at, size)
    cpu.mem_write(0x08000000, bytes(rom))
    # Copy the same native IWRAM routines as crt0, including formatting
    # helpers reached when the shelf paints an installed pack.
    source, iwram, end = struct.unpack_from('<III', rom, 0x1dc)
    cpu.mem_write(iwram, bytes(rom[source-0x08000000:source-0x08000000+end-iwram]))
    stop, sp = 0x08010000, 0x03007400
    key, pack, night, menu = 0x080279C4, 0x080B49CC, 0x099EB008, 0x0804870C
    want = []
    observe_poll = None
    done_count, playable_count = 0x08037624, 0x08026b10
    counts = []
    labels, pills = [], []
    tram = 0x09b60028
    guest = 0x09b60038
    bus_fault = []

    def monitor(uc, addr, size, ctx):
        value = 0
        if addr == key:
            if observe_poll:
                observe_poll()
            assert keys, "unexpected button poll"
            value = keys.pop(0)
        elif addr == pack:
            opened.append((uc.reg_read(UC_ARM_REG_R0), uc.reg_read(UC_ARM_REG_R1)))
        elif addr == night:
            opened.append(("night", uc.reg_read(UC_ARM_REG_R0)))
        elif addr == tram:
            opened.append("tram")
        elif addr == guest:
            opened.append("guest")
        elif addr in (done_count, playable_count):
            # The fixture has no loaded mission journal or player record.
            # Stub display-only counts, just as it stubs the native text.
            counts.append((addr, uc.reg_read(UC_ARM_REG_R0)))
            value = 2 if addr == done_count else 5
        elif addr == menu:
            p = uc.reg_read(UC_ARM_REG_R0)
            opened.append(bytes(uc.mem_read(p, 40)).split(b"\0")[0].decode())
            value = 0xFFFFFFFF
        elif addr in (0x0300072C, 0x0803953C):
            p = uc.reg_read(UC_ARM_REG_R2)
            target = labels if addr == 0x0300072C else pills
            target.append(bytes(uc.mem_read(p, 48)).split(b"\0")[0])
        elif addr in (
            0x08027FA8,
            0x08027E08,
            0x080524D0,
            0x08050280,
            0x08038FEC,
            0x03000420,
        ):
            pass  # original presentation primitives
        else:
            return
        if addr in (pack, night, menu, tram, guest):
            assert opened == want[: len(opened)], (opened, want)
        uc.reg_write(UC_ARM_REG_R0, value)
        uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))

    for address in (
        key,
        pack,
        night,
        menu,
        tram,
        guest,
        done_count,
        playable_count,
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

    def unmapped(uc, access, address, size, value, ctx):
        bus_fault.append((hex(uc.reg_read(UC_ARM_REG_PC)), hex(uc.reg_read(UC_ARM_REG_LR)),
                          hex(address), size, list(opened), list(keys)))
        return False
    cpu.hook_add(UC_HOOK_MEM_INVALID, unmapped)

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
        labels.clear()
        pills.clear()
        bus_fault.clear()
        try:
            cpu.emu_start(0x080B6939, stop, count=500000)
        except Exception as exc:
            raise AssertionError(f"shelf fault: PC={cpu.reg_read(UC_ARM_REG_PC):#x}, "
                                 f"LR={cpu.reg_read(UC_ARM_REG_LR):#x}, "
                                 f"SP={cpu.reg_read(UC_ARM_REG_SP):#x}, "
                                 f"opened={opened}, remaining={keys}, bus={bus_fault}") from exc
        assert opened == expected, (opened, expected)
        assert not keys and cpu.reg_read(UC_ARM_REG_PC) == stop
        assert cpu.reg_read(UC_ARM_REG_SP) == sp and cpu.reg_read(UC_ARM_REG_R4) == 0x1234ABCD
        assert cpu.mem_read(0x0203C698, 1)[0] == active

    keys, opened = [], []
    gate4 = struct.pack("<4I", 0x4B505842, 3, 1, 0x098E0000)
    gate5 = b"BORE5GBA"
    original = bytes(cpu.mem_read(tram-8, 32))
    cpu.mem_write(tram-8, b"\xff"*32)
    cases = 0
    for h4, h5, expected in [
        (gate4, gate5, ("night", 1)),
        (gate4, b"\xff" * 8, "INSTALL EP5"),
        (b"\xff" * 16, gate5, "INSTALL EP4 BORTUA FIGHTER"),
        (b"\xff" * 16, b"\xff" * 8, "INSTALL EP4 AND EP5"),
    ]:
        cpu.mem_write(0x098E0000, h4)
        cpu.mem_write(0x099EB000, h5)
        # Right+A launches and B held while returning from it cannot close
        # the shelf. After release, Left+A must open Bortua Fighter again.
        attempt(4, [0, 17, 2, 2, 0, 33, 0, 2], [expected, (3, 1)], ingame=1)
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

    attempt(4, [0, 17, 0, 2], [("night", 0)])
    cases += 1
    # The first build exercises a ROM without EP9. Its synthetic target
    # must contain a valid return opcode, not an empty page of ARM data.
    cpu.mem_write(tram, b"\x70\x47")
    cpu.mem_write(0x09b60020,struct.pack("<II",0x32525442,tram+1))
    counts.clear()
    attempt(4,[0,4,4,0,2],["tram"],ingame=1)
    assert counts == [(done_count, 3), (playable_count, 3)], counts
    attempt(4,[0,4,0,2],[],ingame=0)
    cpu.mem_write(guest,b"\x70\x47")
    cpu.mem_write(guest-8,struct.pack("<II",0x31544742,guest+1))
    # Each cover reads its own revision, even when its neighbors are newer.
    # EP9 ships with this shelf, plus an optional guest game in the shared bank.
    cards = (
        (4, 0, 3, 0x099EAFF8, b"SURVIVAL", b"CROSSOVER CUP"),
        (4, 16, "night", 0x09A1FFF8, b"PRECISION SHIFT", b"STOCKROOM"),
        (8, 0, 7, 0x09B5FFF8, b"ROYAL DISPATCH", b"CROWN RUN"),
        (5, 0, 4, 0x09A5FFF8, b"LANTERN RUSH", b"TREAT TOWER"),
        (6, 0, 5, 0x09A9FFF8, b"WATCH RELAY", b"LOCKSTEP"),
    )
    danny = 0x09113000
    full_game = b"THE LAST DAYS OF DANNY STEEL"
    for _, _, _, addr, _, _ in cards:
        cpu.mem_write(addr, b"TIP2")
    for active, move, pid, addr, old, new in cards:
        for tag in (b"\xff"*4, b"TIP3", b"TIP1"):
            cpu.mem_write(addr, tag)
            for button in (64, 128):
                attempt(active, [0, move, 0, button, button, 0, button, 0, 2], [])
                assert new not in labels and labels.count(old) == int(tag == b"TIP1"), (tag, labels)
                expected = b"UP TIPS" if tag == b"TIP1" else b"LEFT RIGHT PICK"
                assert pills[-1] == expected
                cases += 1
        for ingame in (0, 1):
            attempt(active, [0, move, 0, 64, 0, 1, 0, 2], [(pid, ingame)], ingame)
            assert old in labels and new not in labels
            cases += 1
        cpu.mem_write(addr, b"TIP2")
    # A marked EP5 slot cannot bypass the Bortua Fighter dependency.
    cpu.mem_write(0x098E0000, b"\xff"*16)
    attempt(4, [0, 16, 0, 64, 0, 128, 0, 1, 0, 2], ["INSTALL EP4 BORTUA FIGHTER"])
    assert b"PRECISION SHIFT" not in labels and b"STOCKROOM" not in labels
    cases += 1
    cpu.mem_write(0x098E0000, gate4)
    for marker in (b"\xff"*4, b"DSB0", b"DSB1"):
        cpu.mem_write(danny, marker)
        attempt(1, [0, 32, 0, 64, 0, 2], [])
        assert (full_game in labels) == (marker == b"DSB1")
        assert (b"NIGHT LINE" in labels) == (marker != b"DSB1")
        if marker == b"DSB1":
            assert b"Press Start at the Last Tram desk." in labels
            assert b"L opens the Night Line puzzles." in labels
        cases += 1
    for ingame, destination in ((0,"guest"), (1,"tram")):
        # Up starts with the new challenge, Down with the previous one.
        # A held direction moves once, and a third press restores the cover.
        for active, move, pid, addr, old, new in (*cards, (1, 32, None, None, b"LAST CALL", full_game)):
            launch = destination if pid is None else (pid, ingame)
            for button, first, second in ((64, new, old), (128, old, new)):
                attempt(active, [0, move, 0, button, button, 0, 1, 0, 2], [launch], ingame)
                assert labels.count(first) == 1 and second not in labels, (first, labels)
                attempt(active, [0, move, 0, button, 0, button, 0, button, 0, 2], [], ingame)
                assert [s for s in labels if s in (first, second)] == [first, second], labels
                assert pills[-1] == b"UP/DN TIPS", pills
                cases += 2
        for active in (1, 2, 3):
            counts.clear()
            attempt(active, [0, 0, 64, 0, 128, 0, 2], [], ingame)
            assert len(counts) <= 2
            cases += 1
        attempt(4, [0, 128, 0, 16, 0, 2], [], ingame)
        assert b"SURVIVAL" in labels and b"PRECISION SHIFT" not in labels and b"STOCKROOM" not in labels
        attempt(4, [0, 128, 0, 4, 0, 2], [destination], ingame)
        assert labels.count(b"SURVIVAL") == 1
        cases += 2
        # Wrap from 1 to 9, open the same cover after a held B, then
        # return to EP1. Right from 8 and Select also enter the same trip.
        attempt(1,[0,32,0,1,2,2,0,1,0,17,0,2],[destination,destination,(0,ingame)],ingame)
        attempt(6,[0,17,0,2],[destination],ingame)
        attempt(4,[0,4,4,0,2],[destination],ingame)
        cases += 3
    for offset in range(8):
        header=bytearray(struct.pack("<II",0x31544742,guest+1))
        header[offset]^=1
        cpu.mem_write(guest-8,bytes(header))
        attempt(1,[0,4,0,33,0,2],[(5,0)])
        cases += 1
    for signature,entry in ((0,tram+1),(0x31525442,tram+1),(0x32525442,tram),(0x32525442,tram+3),(0x32525442,0x08000001),(0x32525442,0xffffffff)):
        cpu.mem_write(0x09b60020,struct.pack("<II",signature,entry))
        attempt(4,[0,4,0,2],[],ingame=1)
        cases += 1
    cpu.mem_write(tram-8, original)
    cases += 2

    # The native idle path uses the static shadow as its backing store. Give
    # that buffer known artwork including all nine antialias levels, then
    # compare each displayed tick to a fresh composite across the full wrap.
    def rgb(r, g, b):
        return r | g << 5 | b << 10

    def white_over(color, opacity):
        return rgb(*[((color >> shift & 31) * (8 - opacity) + 31 * opacity) // 8
                     for shift in (0, 5, 10)])

    sky = [rgb(2 + y // 12, 6 + y // 5, 14 + y // 6) if y < 20 else rgb(3, 9, 14)
           for y in range(8, 21)]
    static = []
    for y, color in enumerate(sky, 8):
        for x in range(240):
            pixel = (rgb(2, 4, 9) if x < 144 or (x >= 157 and y <= 12)
                     else white_over(color, (x + y) % 9) if x < 160 else color)
            static.append(pixel)
    scanlines = struct.Struct('<' + str(len(static)) + 'H')
    source, video = 0x02027270 + 8 * 480, 0x06000000 + 8 * 480
    cpu.mem_write(source, scanlines.pack(*static))
    cpu.mem_write(video, scanlines.pack(*static))
    frames, writes, last = -1, [], [0]  # first poll is outside the frame loop

    def count_write(uc, access, address, size, value, ctx):
        assert video <= address < video + scanlines.size and size == 2
        last[0] += size

    def observe_poll():
        nonlocal frames
        if frames > 0:
            expected = static.copy()
            # Frame 1 draws once, then the crane advances every eighth tick.
            cx = 143 + ((frames // 8 * 2) & 63)
            for row in range(13):
                for dx in (range(3, 4) if row < 7 else range(7)):
                    x, y = cx + dx, 8 + row
                    if x < 144 or (x >= 157 and y <= 12):
                        continue
                    paint = rgb(19, 26, 22) if row < 7 else rgb(22, 16, 6)
                    if (y == 16 and 1 <= dx <= 5) or (16 <= y <= 19 and dx == 3):
                        paint = rgb(30, 24, 10)
                    expected[row * 240 + x] = white_over(paint, (x + y) % 9 if x < 160 else 0)
            assert cpu.mem_read(video, scanlines.size) == scanlines.pack(*expected), frames
            writes.append(last[0])
            last[0] = 0
        frames += 1

    # Use the controller's actual key polling boundary to sample a completed frame.
    cpu.hook_add(UC_HOOK_MEM_WRITE, count_write, begin=0x06000000, end=0x0601FFFF)
    attempt(4, [0, 16] + [0] * 256 + [2], [])
    assert len(writes) == 257 and 0 < max(writes) <= 196
    assert all(n == 0 for i, n in enumerate(writes, 1) if i != 1 and i % 8)
    assert cpu.mem_read(source, scanlines.size) == scanlines.pack(*static)
    return {"shelf_thumb_routes": cases, "crane_frames_checked": len(writes),
            "crane_max_vram_bytes": max(writes)}


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path, help="A GBA ROM with the EP5 shelf installed")
    print(verify(parser.parse_args().rom.read_bytes()))
