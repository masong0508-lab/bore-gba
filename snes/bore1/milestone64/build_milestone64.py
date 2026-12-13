"""M64, BORE for stock, SA-1 and Super FX 2."""

import argparse, sys, struct, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "milestone63"))
import build_milestone63 as prev
from native import Bank, FLOW, SEL, ART, EL, EH, TAB, JOB, lo, far, CODE, tile
import studio, superfx

# Separate draft and live appearance. Shirt follows the legacy Options
# swatch. Save name, skin, hair and trousers in a slot-bound companion.
ACTIVE = 0x1C64
LIVE = ACTIVE + 1
DRAFT = 0x1C70
SKIN, HAIR, LEGS = DRAFT, DRAFT + 1, DRAFT + 2
NAME = DRAFT + 3
SHIRT, ROLE, PAGE, ROW, LETTER, VIEW, CACHE, SEED, SUM, PROOF = range(0x1C7A, 0x1C84)
CHARS = " ABCDEFGHIJKLMNOPQRSTUVWXYZ"
LENGTH = 9
VERSION = 0x64


def create(rom, labels, name):
    fx = name == "fx2"
    b = Bank(rom, name)
    oldsize = labels["m63_bank_bytes"]
    b.data.extend(rom[CODE : CODE + oldsize])
    if fx:
        b.bank = 0xF0
    L, E, W = b.label, b.raw, b.op

    def prior(label):
        return labels[label] & 65535

    def rompos(slot):
        return (0x2C0000 + slot * 65536) if fx else (0x380000 + slot * 32768)

    def bus(slot):
        return (
            (0xEC0000 + slot * 65536) if fx else ((0xB08000 if b.sa else 0xF08000) + slot * 65536)
        )

    def fix(buf, i, expected, new):
        assert len(new) == len(expected) and buf[i : i + len(new)] == expected, (
            hex(i),
            buf[i : i + len(new)].hex(),
            expected.hex(),
        )
        buf[i : i + len(expected)] = new

    def patch(k, offset, before, after):
        if labels[k] > 65535:
            fix(b.data, prior(k) - 32768 + offset, before, after)
        else:
            fix(rom, prior(k) - 32768 + offset, before, after)

    def link(k):
        return b"\x22" + far(b.entries()[k])

    def to(k):
        return b"\x4c" + lo(b.labels[k])

    def jmp(k):
        return b"\x4c" + lo(prior(k))

    def restore(k):
        W(0x4C, prior(k))

    def done(v=0):
        b.lit(v)
        E(0x6B)

    def upload_palette(cpu, index, n, key):
        b.store(0x2121, index)
        W(0xA2, 0)
        L(key)
        b.far(0xBF, cpu)
        b.st(0x2122)
        E(0xE8)
        W(0xE0, n)
        b.ne(key)

    def symbols(src, addr, pal=7):
        b.word(0x2116, addr)
        for i in range(6):
            b.ld(src + i)
            b.pick([tile(c) for c in CHARS])
            b.st(0x2118)
            b.store(0x2119, pal * 4)

    def cursor(x, y, src, gap):
        b.ld(src)
        E(0xC2, 32, 0x29, 255, 0, *([10] * (gap.bit_length() - 1)), 0x18)
        W(0x69, 32 * y + x)
        b.st(0x2116)
        W(0xA9, 0x1C2B)
        b.st(0x2118)
        E(0xE2, 32)

    def tint(src, dest, idx, count, world=False):
        # M22 palette includes all six original sets and four times of day.
        b.ld(src)
        E(10, 10, 0x18)
        if world:
            E(0x65, 222)
        else:
            E(0x69, 2)
        E(0xC2, 32, 0x29, 255, 0, 10, 10, 10, 10, 10, 0xAA, 0xE2, 32)
        b.store(0x2121, dest)
        for i in range(count * 2):
            b.far(0xBF, 0x0EF000 + idx * 2 + i)
            b.st(0x2122)

    def hair(src, dest, world=False):
        # The old brown and gold costumes share a hair color. Make the
        # third independent swatch ink black on both preview and sprite.
        tint(src, dest, 6, 1, world)
        skip = b.new()
        b.ld(src)
        b.cmp(2)
        b.ne(skip)
        b.store(0x2121, dest)
        b.store(0x2122, 0x42)
        b.store(0x2122, 0x0C)
        L(skip)

    L("world")
    tint(253, 240, 0, 16, True)
    b.ld(ACTIVE)
    b.eq("vanilla")
    tint(LIVE, 247, 7, 3, True)
    hair(LIVE + 1, 246, True)
    tint(LIVE + 2, 243, 3, 3, True)
    L("vanilla")
    E(0x6B)

    L("defaults")
    b.store(ACTIVE, 0)
    restore("m62_bank_defaults")
    L("launch")
    b.ld(FLOW)
    b.ifeq(5, "accept")
    done()
    L("accept")
    for i in range(LENGTH):
        b.mov(DRAFT + i, LIVE + i)
    b.mov(ROLE, JOB)
    b.store(ACTIVE, VERSION)
    done()

    # The old M62 extension ends at +22. Leave a gap, invalidate first
    # and commit the new record only after all values and checks are stored.
    addr = b.sram + 0xE18
    for saving in (False, True):
        mode = "save" if saving else "load"
        L(mode)
        if saving:
            b.ld(ACTIVE)
            b.ne("writing")
            b.far(0xBF, addr)
            b.cmp(VERSION)
            b.ne("save_end")
            b.lit(0)
            b.far(0x9F, addr)
            b.jump("save_end")
            L("writing")
            b.lit(0)
            b.far(0x9F, addr)
        else:
            b.store(ACTIVE, 0)
            b.far(0xBF, addr)
            b.cmp(VERSION)
            b.ne("load_end")
        b.far(0xBF, b.sram + 0x131)
        E(0x49, 0x3D)
        b.st(SUM)
        for i in range(LENGTH):
            if saving:
                b.ld(LIVE + i)
                b.far(0x9F, addr + 1 + i)
            else:
                b.far(0xBF, addr + 1 + i)
                b.cmp(6 if i < 3 else len(CHARS))
                b.ge("load_end")
                b.st(LIVE + i)
            b.ld(SUM)
            E(0x0A, 0x69, 0)
            W(0x4D, LIVE + i)
            b.st(SUM)
        b.far(0xBF, b.sram + 0x132)
        W(0x4D, SUM)
        b.st(SUM)
        if saving:
            b.far(0x9F, addr + LENGTH + 1)
            b.lit(VERSION)
            b.far(0x9F, addr)
        else:
            b.far(0xBF, addr + LENGTH + 1)
            W(0xCD, SUM)
            b.ne("load_end")
            b.store(ACTIVE, VERSION)
        L(mode + "_end")
        restore("m62_bank_" + mode)

    atlas, maps, art = studio.assets()

    def put(slot, data):
        assert len(data) <= 32768
        if fx:
            start = rompos(slot)
            # This is the unused lower half of a relocated Super FX bank.
            fxdata[start] = data
        else:
            b.put(rompos(slot), data)

    fxdata = {}
    put(0, atlas)
    put(1, maps if fx else maps + b"".join(map(studio.planar_view, art)))
    if fx:
        programs = [studio.plot(im) for im in art]
        for j in (0, 1):
            put(2 + j, b"".join(x.ljust(16384, b"\0") for x in programs[2 * j : 2 * j + 2]))
    L("start")
    b.store(0x2100, 128)
    for a in [
        SKIN,
        HAIR,
        LEGS,
        SHIRT,
        ROLE,
        PAGE,
        ROW,
        LETTER,
        VIEW,
        SEL,
        ART,
        PROOF,
        *range(PROOF + 1, PROOF + 5),
    ]:
        b.store(a, 0)
    for i, c in enumerate("BORE  "):
        b.store(NAME + i, CHARS.index(c))
    b.store(CACHE, 255)
    b.mov(0x128, SEED)
    for j in range(0, len(atlas) - 128, 4096):
        b.dma(bus(0) + 128 + j, min(4096, len(atlas) - 128 - j), 0x2800 + j // 2)
    upload_palette(bus(0), 64, 128, "pals")
    b.store(0x4304, 0)
    done(1)

    # Dynamic 64x96 view. Only the selected camera angle is uploaded.
    L("rotation")
    b.ld(VIEW)
    W(0xCD, CACHE)
    b.eq("already")
    b.st(CACHE)
    for j in range(4):
        b.ifeq(j, "view" + str(j))
    base = 0x4000
    for j in range(4):
        L("view" + str(j))
        if fx:
            # Copy the GSU program into unbacked cartridge RAM so that the
            # S-CPU can continue to fetch ROM while the GSU owns RAM.
            # Keep each program in its own aligned slice for subsequent
            # turns. Invalidate the cache when starting a new creator.
            b.ld(PROOF + 1 + j)
            b.ne("cached" + str(j))
            E(0xC2, 32)
            W(0xA2, 0)
            L("copy" + str(j))
            b.far(0xBF, bus(2 + j // 2) + (j % 2) * 16384)
            b.far(0x9F, 0x700000 + base)
            E(0xE8, 0xE8)
            W(0xE0, (len(programs[j]) + 1) & ~1)
            b.lt("copy" + str(j))
            E(0xE2, 32)
            b.store(PROOF + 1 + j, 1)
            L("cached" + str(j))
            W(0xA2, base)
            base += (len(programs[j]) + 511) & ~511
            assert base <= 65536
            b.jump("gsu")
        else:
            b.dma(bus(1) + 8192 + 4096 * j, 4096, 0x5800)
            b.jump("already")
    if fx:
        L("gsu")
        # Mask the completion IRQ. Run at 21 MHz with 4bpp/128-line
        # columns at cartridge RAM +$1000. No ROM bus grant is needed.
        b.store(0x3037, 0x80)
        b.store(0x3039, 1)
        b.store(0x3034, 0x70)
        b.store(0x3038, 4)
        b.word(0x3000, 0)
        b.store(0x303A, 9)
        W(0x8E, 0x301E)
        W(0xA2, 0xFFFF)
        L("gsuwait")
        b.ld(0x3030)
        E(0x29, 32)
        b.eq("gsudone")
        E(0xCA)
        b.ne("gsuwait")
        b.store(0x3030, 0)
        L("gsudone")
        b.store(0x303A, 0)
        b.ld(0x3000)
        b.st(PROOF)
        b.call("view_active")
        b.dma(0x701000, 4096, 0x5800)
    L("already")
    E(0x60)

    # The visible tiles remain unchanged for the whole render. Wait
    # for the leading edge of VBlank so even the slowest NTSC turn
    # has enough time for the entire 4096-byte transfer.
    L("view_active")
    b.ld(0x4212)
    E(0x29, 128)
    b.ne("view_active")
    L("view_vblank")
    b.ld(0x4212)
    E(0x29, 128)
    b.eq("view_vblank")
    E(0x60)

    L("render")
    b.store(0x2100, 128)
    b.call("rotation")
    hair(HAIR, 71)
    tint(SKIN, 72, 7, 2)
    tint(SHIRT, 74, 10, 3)
    tint(LEGS, 77, 5, 1)
    tint(LEGS, 78, 3, 1)
    for i in range(4):
        b.ld(PAGE)
        b.ifeq(i, "page" + str(i))
    for i in range(4):
        L("page" + str(i))
        b.dma(bus(1) + 2048 * i, 1792, 0)
        if i == 0:
            # Variable pitch label art, one native cursor at the row edge.
            b.ld(SHIRT)
            b.pick([6, 9, 11, 14, 16, 19])
            E(0xC2, 32, 0x29, 255, 0, 10, 10, 10, 10, 10, 0x18)
            W(0x69, 16)
            b.st(0x2116)
            W(0xA9, 0x1C2B)
            b.st(0x2118)
            E(0xE2, 32)
        elif i == 1:
            for j, (reg, names) in enumerate(
                zip(
                    [SKIN, HAIR, SHIRT, LEGS],
                    [
                        ("PEACH", "TAN", "BRONZE", "DEEP", "LIGHT", "ORCHID"),
                        ("BROWN", "AUBURN", "BLACK", "BLOND", "SILVER", "ROSE"),
                        ("TEAL", "RED", "GOLD", "GREEN", "BLUE", "VIOLET"),
                        ("NAVY", "BLACK", "UMBER", "GREY", "SAND", "FOREST"),
                    ],
                )
            ):
                b.ld(reg)
                b.text(18, 8 + j * 4, names, 7, 10)
            b.ld(ROW)
            b.pick([7, 11, 15, 19])
            E(0xC2, 32, 0x29, 255, 0, 10, 10, 10, 10, 10, 0x18)
            W(0x69, 16)
            b.st(0x2116)
            W(0xA9, 0x1C2B)
            b.st(0x2118)
            E(0xE2, 32)
        elif i == 2:
            b.ld(ROLE)
            b.pick([6, 8, 10, 12, 14, 16, 18, 20])
            E(0xC2, 32, 0x29, 255, 0, 10, 10, 10, 10, 10, 0x18)
            W(0x69, 16)
            b.st(0x2116)
            W(0xA9, 0x1C2B)
            b.st(0x2118)
            E(0xE2, 32)
        else:
            for j in range(6):
                b.ld(NAME + j)
                b.text(16 + 2 * j, 9, tuple(CHARS), 6)
            cursor(16, 12, LETTER, 2)
        b.jump("base")
    L("base")
    symbols(NAME, 24 * 32 + 4)
    b.store(0x4304, 0)
    E(0x60)
    L("first")
    b.call("render")
    done(1)
    L("input")
    b.ld(FLOW)
    b.ifeq(5, "edit")
    restore("m63_bank_input")
    L("edit")
    b.key(EH, 128, "pass")
    b.key(EL, 32, "prev")
    b.key(EL, 16, "next")
    b.key(EH, 64, "turn")
    b.key(EL, 64, "mix")
    b.key(EH, 16, "accept_key")
    b.key(EL, 128, "confirm")
    for mask, key in [(1, "right"), (2, "left"), (4, "down"), (8, "up")]:
        b.key(EH, mask, key)
    L("pass")
    done()
    L("confirm")
    b.ld(PAGE)
    b.ifeq(3, "forward")
    L("accept_key")
    b.mov(SHIRT, SEL)
    b.store(EH, 0)
    b.store(EL, 128)
    done()
    L("prev")
    b.cycle(PAGE, 4, -1)
    b.jump("refresh")
    L("next")
    b.cycle(PAGE, 4, 1)
    b.jump("refresh")
    L("turn")
    b.cycle(VIEW, 4, 1)
    # Keep the menu and palette intact. Only transfer the portrait.
    b.store(EH, 0)
    b.store(EL, 0)
    if not fx:
        b.call("view_active")
    b.call("rotation")
    b.store(0x4304, 0)
    done()
    L("mix")
    b.ld(PAGE)
    b.ifeq(3, "erase")
    for j, reg in enumerate([SKIN, HAIR, SHIRT, LEGS]):
        b.ld(SEED)
        E(0x0A, 0x69, 37 + j * 6)
        b.st(SEED)
        b.pick([(i * 5 + (i // 16) * 3) % 6 for i in range(256)])
        b.st(reg)
    b.store(PAGE, 1)
    b.jump("refresh")
    for key, step, hor in [
        ("left", -1, True),
        ("right", 1, True),
        ("up", -1, False),
        ("down", 1, False),
    ]:
        L(key)
        b.ld(PAGE)
        b.ifeq(1, key + "_color")
        b.ifeq(2, key + "_job")
        b.ifeq(3, key + "_letter")
        b.cycle(SHIRT, 6, step)
        for reg in [SKIN, HAIR, LEGS]:
            b.mov(SHIRT, reg)
        b.jump("refresh")
        L(key + "_job")
        b.cycle(ROLE, 8, step)
        b.jump("refresh")
        L(key + "_color")
        if hor:
            for j, reg in enumerate([SKIN, HAIR, SHIRT, LEGS]):
                nxt = b.new()
                b.ld(ROW)
                b.cmp(j)
                b.ne(nxt)
                b.cycle(reg, 6, step)
                b.jump("refresh")
                L(nxt)
        else:
            b.cycle(ROW, 4, step)
        b.jump("refresh")
        L(key + "_letter")
        if hor:
            b.cycle(LETTER, 6, step)
            b.jump("refresh")
        else:
            b.jump("alpha" + key)
    L("forward")
    b.cycle(LETTER, 6, 1)
    b.jump("refresh")
    for key, step in [("erase", 0), ("alphaup", 1), ("alphadown", -1)]:
        L(key)
        b.ld(LETTER)
        b.index()
        W(0xBD, NAME)
        if not step:
            b.lit(0)
        elif step > 0:
            E(0x1A, 0xC9, len(CHARS), 0x90, 2, 0xA9, 0)
        else:
            E(0xD0, 2, 0xA9, len(CHARS), 0x3A)
        W(0x9D, NAME)
        b.jump("refresh")
    L("refresh")
    b.store(EH, 0)
    b.store(EL, 0)
    b.call("render")
    if fx:
        L("wait_blank")
        b.ld(0x4212)
        E(0x29, 128)
        b.eq("wait_blank")
    b.store(0x2100, 15)
    done()
    L("display")
    b.ld(ACTIVE)
    b.eq("no_name")
    symbols(LIVE + 3, 32 + 12)
    L("no_name")
    E(0x60)
    L("pause_name")
    b.call("display")
    restore("m63_bank_handled")
    L("pause_side")
    b.call("display")
    b.store(0x2100, 15)
    done()
    L("sim_name")
    b.ld(TAB)
    b.ne("sim_done")
    b.call("display")
    L("sim_done")
    b.store(0x4304, 0)
    done(255)

    for k, buf in b.romdata:
        L(k)
        b.data.extend(buf)
    for i, k, _ in b.fix:
        struct.pack_into("<H", b.data, i, b.labels[k])
    assert len(b.data) <= 32768, len(b.data)
    patch("m62_counter", 0, b"\x22" + far(labels["m63_bank_input"]), link("input"))
    for mode in ("save", "load", "defaults"):
        patch("m62_" + mode, 4, b"\x22" + far(labels["m62_bank_" + mode]), link(mode))
    patch("look_palette", 0, bytes.fromhex("a5fd0a0a18"), link("world") + b"\x60")
    patch("m62_bank_page5", 0, jmp("m63_bank_art5"), to("start"))
    patch("m63_bank_draw5", 0, b"\xa9\x80\x8d", to("first"))
    patch("m63_bank_draw10", 60, jmp("m63_bank_handled"), to("pause_name"))
    patch("m63_bank_moved", 70, bytes.fromhex("a90f8d0021"), to("pause_side") + b"\xea\xea")
    patch("m62_bank_ready", 0, bytes.fromhex("a9008d0443a9ff6b"), to("sim_name") + bytes(5))
    end = labels["m63_code_end"]
    launch = b"\x20" + lo(labels["flow_fresh"]) + link("launch") + b"\x60"
    fix(rom, end - 32768, bytes(len(launch)), launch)
    patch("flow_new_begin", 0, launch[:3], b"\x20" + lo(end))
    fix(rom, CODE, bytes(rom[CODE : CODE + oldsize]) + bytes(len(b.data) - oldsize), bytes(b.data))
    labels.update(m64_code_end=end + len(launch), m64_bank_bytes=len(b.data))
    labels.update({"m64_bank_" + k: v for k, v in b.entries().items()})
    assert labels["m64_code_end"] <= 0xFFC0 - 128
    if fx:
        rom = superfx.repack(rom, labels)
        for start, data in fxdata.items():
            fix(rom, start, bytes(len(data)), data)
    else:
        fix(rom, 0x7FCB, b"M63", b"M64")
    print(
        name,
        hex(0xFFC0 - labels["m64_code_end"]),
        32768 - len(b.data),
        superfx.checksum(rom),
        flush=True,
    )
    return rom, labels


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", type=Path, default=Path("build"))
    parser.add_argument("--out", type=Path, default=Path("build"))
    args = parser.parse_args()
    for speed in ("standard", "safe"):
        dest = args.out / f"m64-{speed}"
        dest.mkdir(exist_ok=True, parents=True)
        for source in ("stock", "sa1"):
            rom, labels = prev.previous.build(args.src, source, speed)
            rom, labels = prev.update(rom, labels, source)
            for name in (("fx2", "stock") if source == "stock" else ("sa1",)):
                img, table = create(rom[:], labels.copy(), name)
                p = dest / f"bore1-m64-{name}"
                p.with_suffix(".sfc").write_bytes(img)
                p.with_suffix(".labels.json").write_text(json.dumps(table, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
