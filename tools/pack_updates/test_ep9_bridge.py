"""Execute the compiled EP9 bridge against a small GBA display-bus fixture."""

from pathlib import Path
import re
from struct import pack, unpack


def verify(rom):
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE, UC_HOOK_MEM_WRITE, UC_HOOK_MEM_READ
    from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_LR, UC_ARM_REG_SP

    uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    for at, size in ((0x08000000, 0x02000000), (0x02000000, 0x40000),
                     (0x03000000, 0x8000), (0x04000000, 0x1000),
                     (0x05000000, 0x1000), (0x06000000, 0x18000)):
        uc.mem_map(at, size)
    uc.mem_write(0x08000000, bytes(rom))
    entry, stop, sp = 0x09b60028, 0x08010000, 0x0203fa00
    assert bytes(uc.mem_read(entry-8, 8)) == pack("<II", 0x32525442, entry+1)
    guest = 0x09b60038
    assert bytes(uc.mem_read(guest-8, 8)) == pack("<II", 0x31544742, guest+1)
    wait = 0x08027e08
    uc.mem_write(wait, bytes.fromhex("7047"))
    reg, key = 0x04000000, 0x04000130
    palette, vram, frame = 0x05000000, 0x06000000, 0x02027270
    resident = 0x020235f0
    waits, transfers = [], []

    # Capture actual mode-4 pixels before each flip. A host text log alone
    # cannot catch a Thumb return that clobbers a draw call's coordinates.
    route = []
    cards = []
    def key_wait(cpu, address, size, context):
        display = unpack("<H", cpu.mem_read(reg, 2))[0]
        waits.append(display)
        if route and display in (0x404, 0x414):
            press, capture = route.pop(0)
            if capture:
                page = vram + (0 if display & 16 else 0xa000)
                cards.append(bytes(cpu.mem_read(page, 240*160)))
            cpu.mem_write(key, pack("<H", 0x3ff ^ press))
            return
        # The first mode-4 present draws the title. Press B to return,
        # and release on the next vertical wait.
        if display == 0x414 and waits.count(0x414) == 1:
            cpu.mem_write(key, pack("<H", 0x03fd))
        else:
            cpu.mem_write(key, pack("<H", 0x03ff))

    def dma(cpu, access, address, size, value, context):
        assert address == 0x040000dc and size == 4
        control = value & 0xffffffff
        if not control & 0x80000000:
            return
        src, dst = unpack("<II", cpu.mem_read(0x040000d4, 8))
        width = 4 if control & 0x04000000 else 2
        count = control & 0xffff
        assert count and not (src | dst) % width
        assert vram <= dst and dst + count * width <= vram + 0x18000
        assert control & 0x00600000 == 0  # increment destination
        mode = (control >> 23) & 3
        if mode == 2:
            data = bytes(cpu.mem_read(src, width)) * count
        else:
            assert mode == 0
            data = bytes(cpu.mem_read(src, count * width))
        transfers.append((dst, count * width))
        cpu.mem_write(dst, data)

    uc.hook_add(UC_HOOK_CODE, key_wait, begin=wait, end=wait)
    uc.hook_add(UC_HOOK_MEM_WRITE, dma, begin=0x040000dc, end=0x040000df)

    reads = []
    uc.hook_add(UC_HOOK_MEM_READ, lambda _, access, addr, size, value, ctx: reads.append(addr),
                begin=resident, end=resident+24)

    def call(display, start=entry):
        reads.clear()
        waits.clear()
        transfers.clear()
        uc.mem_write(reg, pack("<H", display))
        uc.mem_write(key, pack("<H", 0x03ff))
        uc.reg_write(UC_ARM_REG_SP, sp)
        uc.reg_write(UC_ARM_REG_LR, stop + 1)
        uc.emu_start(start + 1, stop, count=8_000_000)
        assert uc.reg_read(UC_ARM_REG_PC) == stop
        assert uc.reg_read(UC_ARM_REG_SP) == sp
        assert bytes(uc.mem_read(reg, 2)) == pack("<H", display)

    appearance = bytes((i * 17 + 3) & 255 for i in range(25))
    colors = b"".join(pack("<H", i * 127 & 0x7fff) for i in range(256))
    pixels = bytes((i * 29 + 13) & 255 for i in range(76800))
    sprites = bytes((i * 7 + 33) & 255 for i in range(0x4000))
    uc.mem_write(resident, appearance)
    uc.mem_write(palette, colors)
    uc.mem_write(frame, pixels)
    uc.mem_write(vram + 0x14000, sprites)

    for mode in (0x404, 0x400):
        call(mode)
        assert not waits and not transfers

    call(0x403, guest)
    assert not reads and 0x414 in waits
    assert bytes(uc.mem_read(palette, len(colors))) == colors
    assert bytes(uc.mem_read(vram, len(pixels))) == pixels
    # Guest -> new trip -> two left hops -> Dispatch -> Waterfront Run.
    # Read all six cards, back out to the street, leave via Notes.
    route.extend((k, False) for k in (1, 0, 1, 0, 512, 0, 512, 0, 1, 64, 1))
    for i in range(6):
        if i:
            route.append((0, True))
        route.append((128 if i < 5 else 2, i == 0))
    route.extend([(8, False), (4, False), (0, False)])
    call(0x403, guest)
    assert not route and len(cards) == 6 and not reads
    assert bytes(uc.mem_read(vram, len(pixels))) == pixels
    font = Path(__file__).with_name("night_shift.c").read_text().split("static const B glyph[][5]={")[1].split("};")[0]
    columns = re.findall(r"\{([0-9,]+)\}", font)
    glyph = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/-", (list(map(int, row.split(","))) for row in columns)))

    def check_label(image, x, y, label, color):
        for i, ch in enumerate(label):
            for j, mask in enumerate(glyph[ch] if ch != " " else [0]*5):
                at = y*240+x+i*6+j
                actual = sum((image[at+240*k] == color) << k for k in range(7))
                assert actual == mask, (label, i, ch, mask, actual)

    for i, card in enumerate(cards):
        check_label(card, 104, 21, str(i+1), 5)
        check_label(card, 8, 137, "RETURN TO DISPATCH / MIN", 4)
        check_label(card, 158, 137, str((8, 10, 6, 8, 6, 8)[i]), 6)
        check_label(card, 182, 137, "STOPS", 4)

    call(0x403)
    assert reads == list(range(resident, resident+25))
    assert 0x414 in waits and waits[-1] == 0x483
    assert transfers[-1] == (vram, len(pixels))
    assert bytes(uc.mem_read(frame, len(pixels))) == pixels
    assert bytes(uc.mem_read(vram, len(pixels))) == pixels
    assert bytes(uc.mem_read(vram + 0x14000, len(sprites))) == sprites
    assert bytes(uc.mem_read(palette, len(colors))) == colors
    assert bytes(uc.mem_read(resident, len(appearance))) == appearance
    return {"invalid_display_modes_rejected": 2, "dispatch_cards_drawn": len(cards),
            "live_title_return": True, "guest_title_return": True, "native_frame_bytes_restored": len(pixels),
            "resident_bytes_unchanged": len(appearance),
            "sprite_bytes_preserved": len(sprites), "dma_transfers": len(transfers)}
