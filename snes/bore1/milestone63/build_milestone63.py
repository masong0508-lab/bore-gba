"""Build the handheld-style BORE cartridge on the verified M62 simulation."""

from pathlib import Path
import sys, struct, argparse, json
from hashlib import sha256

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "milestone62"))
import build_milestone62 as previous
from native import Bank, FLOW, SEL, ART, OLDPAGE, EH, EL, lo, far, CODE
from panels import page, PALETTE
from tiles import graphics

# The previous windows belong only to these pages. Do not move the Boardwalk
# animation strip (23), which has its own DMA and S-CPU table pointers.
PAGES = {
    1: 1,
    2: 2,
    3: 3,
    4: 4,
    5: 5,
    8: 6,
    10: 7,
    11: 8,
    12: 9,
    13: -1,
    9: -3,
    24: -4,
    **{n: n - 8 for n in range(18, 23)},
}
COUNTS = {2: 6, 3: 3, 4: 4, 5: 6, 8: 8, 10: 9, 11: 3, 12: 2, 13: 5}
SPLIT = {8: 0x290000, 2: 0x298000, 10: 0x2A0000, 5: 0x2A8000}


def update(rom, labels, name):
    b = Bank(rom, name)
    e, L, W = b.raw, b.label, b.op
    old_end = labels["m62_bank_bytes"]
    b.data.extend(rom[CODE : CODE + old_end])

    def cpu(pos):
        return ((b.bank + (pos - CODE) // 0x8000) << 16) | 0x8000 | (pos & 0x7FFF)

    def old(k):
        return labels["m62_bank_" + k] & 65535

    def patch(p, expected, replacement):
        assert rom[p : p + len(expected)] == expected and len(expected) == len(replacement), hex(p)
        rom[p : p + len(replacement)] = replacement

    def near(s):
        return labels[s] - 32768

    def link(s):
        return b"\x22" + far(b.entries()[s])

    def jsr(s):
        return b"\x20" + lo(labels[s])

    end = labels["m62_code_end"]

    def stub(s, code):
        nonlocal end
        labels["m63_" + s] = end
        patch(end - 32768, bytes(len(code)), code)
        end += len(code)

    def done(value=0):
        b.lit(value)
        e(0x6B)

    # Keep each map bank-local. The focused and inactive widgets share
    # tiles. Moving the selection uploads only a tilemap, never new art.
    def draw(n):
        b.store(0x2100, 128)
        b.ld(SEL)
        e(0xC2, 32, 0x29, 255, 0, *([0x0A] * 11), 0x18)
        W(0x69, bases[n] & 65535)
        b.st(0x4302)
        W(0xA9, 1792)
        b.st(0x4305)
        W(0xA9, 0)
        b.st(0x2116)
        e(0xE2, 32)
        b.store(0x4304, bases[n] >> 16)
        b.store(0x420B, 1)
        b.store(0x4304, 0)

    bases = {}
    for n, delta in PAGES.items():
        offset = CODE + delta * 32768
        frames, data, colors = graphics(n, COUNTS.get(n, 1))
        assert len(data) <= 896 * 32, (n, len(data))
        atlas = colors + data
        maps = b"".join(f.ljust(2048, b"\0") for f in frames)
        if n in SPLIT:
            p = SPLIT[n]
            b.put(p, maps)
        else:
            p = offset + len(atlas)
            atlas += maps
        assert len(atlas) <= 32768 and p // 32768 == (p + len(maps) - 1) // 32768, (n, len(atlas))
        bases[n] = cpu(p)
        prior = page(n) + PALETTE
        patch(offset, prior.ljust(32768, b"\0"), atlas.ljust(32768, b"\0"))
        addr = old("page" + str(n)) - 32768
        assert b.data[addr : addr + 5] == bytes.fromhex("a9 80 8d 00 21")
        b.data[addr : addr + 3] = b"\x4c" + lo(32768 + len(b.data))
        L("art" + str(n))
        b.store(0x2100, 128)
        b.dma(bases[n], 1792, 0)
        if n >= 18:
            b.ld(OLDPAGE)
            b.ifeq(n, "loaded" + str(n))
            b.store(OLDPAGE, n)
        for j in range(0, len(data), 4096):
            b.dma(cpu(offset) + 128 + j, min(4096, len(data) - j), 0x2800 + j // 2)
        b.store(0x2121, 64)
        W(0xA2, 0)
        L("colors" + str(n))
        b.far(0xBF, cpu(offset))
        b.st(0x2122)
        e(0xE8)
        W(0xE0, 128)
        b.ne("colors" + str(n))
        L("loaded" + str(n))
        b.store(ART, 0)
        b.store(0x4304, 0)
        if n >= 18:
            e(0x60)
        else:
            done(1)
    for op in ("clear", "focus"):
        L(op)
        b.ld(FLOW)
        for n in COUNTS:
            b.ifeq(n, "handled" if op == "clear" else "draw" + str(n))
        done()
    for n in COUNTS:
        L("draw" + str(n))
        draw(n)
        b.jump("handled")
    L("handled")
    done(1)

    # Run before the old Pause and venue shortcuts. Normal Up/Down
    # traversal keeps its established seven-action order. Left/Right
    # selects adjacent columns, including the Y and X shortcuts.
    L("input")
    b.ld(FLOW)
    b.ifeq(8, "shelf")
    b.ifeq(10, "pause")
    L("old_counter")
    W(0x4C, old("counter"))
    L("shelf")
    for mask, press in [(1, 4), (2, 8)]:
        nxt = b.new()
        b.ld(EH)
        e(0x29, mask)
        b.eq(nxt)
        b.store(EH, press)
        done()
        L(nxt)
    done()
    L("pause")
    b.key(EH, 1, "right")
    b.key(EH, 2, "left")
    b.ld(SEL)
    b.cmp(7)
    b.lt("old_counter")
    b.key(EH, 8, "highup")
    b.key(EH, 4, "highdown")
    b.key(EL, 128, "tile_a")
    b.jump("old_counter")
    L("tile_a")
    b.ld(SEL)
    b.ifeq(7, "tile_sim")
    b.ld(22)
    b.ne("deny")
    b.ld(305)
    W(0xCD, 313)
    b.ne("deny")
    W(0x4C, old("studio"))
    L("tile_sim")
    done(18)
    L("deny")
    b.store(EL, 0)
    done()
    for key, choices in [
        ("right", [3, 4, 5, 6, 7, 8, 0, 1, 2]),
        ("left", [6, 7, 8, 0, 1, 2, 3, 4, 5]),
        ("highup", [6, 7]),
        ("highdown", [8, 6]),
    ]:
        L(key)
        b.ld(SEL)
        if key.startswith("high"):
            e(0x38, 0xE9, 7)
        b.pick(choices)
        b.st(SEL)
        b.jump("moved")
    L("moved")
    b.store(EH, 0)
    b.store(EL, 0)
    draw(10)
    b.store(0x2100, 15)
    done()
    for key, buf in b.romdata:
        b.label(key)
        b.data.extend(buf)
    for i, k, _ in b.fix:
        struct.pack_into("<H", b.data, i, b.labels[k])
    assert len(b.data) < 32768
    patch(CODE, bytes(rom[CODE : CODE + old_end]) + bytes(len(b.data) - old_end), bytes(b.data))
    # Clear and show fall through for Jukebox, Options and all native
    # service counters. None of those surfaces uses a new selection map.
    stub(
        "clear",
        link("clear")
        + b"\xf0\x01\x60"
        + jsr("flow_cursor_addr")
        + b"\x4c"
        + lo(labels["flow_cursor_clear"] + 3),
    )
    stub(
        "focus",
        link("focus")
        + b"\xf0\x09"
        + jsr("flow_refresh")
        + jsr("unblank")
        + b"\xa9\x00\x60\x4c"
        + lo(labels["flow_count"]),
    )
    patch(near("flow_cursor_clear"), jsr("flow_cursor_addr"), b"\x4c" + lo(labels["m63_clear"]))
    patch(near("flow_cursor_show"), jsr("flow_count"), jsr("m63_focus"))
    patch(near("m62_counter"), b"\x22" + far(labels["m62_bank_counter"]), link("input"))
    assert end <= 0xFFC0 - 128
    labels.update(m63_code_end=end, m63_bank_bytes=len(b.data))
    labels.update({"m63_bank_" + k: v for k, v in b.entries().items()})
    for n, pos in bases.items():
        labels["m63_tilemap_" + str(n)] = pos
    hdr = rom[0x7FC0:0x7FD5]
    assert hdr.count(b"M62") == 1
    rom[0x7FC0:0x7FD5] = hdr.replace(b"M62", b"M63")
    struct.pack_into("<HH", rom, 0x7FDC, 65535, 0)
    checksum = sum(rom) & 65535
    struct.pack_into("<HH", rom, 0x7FDC, checksum ^ 65535, checksum)
    assert sum(rom) & 65535 == checksum
    print("M63", name, 0xFFC0 - end, 32768 - len(b.data), sha256(rom).hexdigest())
    return rom, labels


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--src", type=Path, default=Path("build"))
    p.add_argument("--out", type=Path, default=Path("build"))
    p.add_argument("--fast", action="store_true")
    args = p.parse_args()
    for speed in ("standard", "safe"):
        dest = args.out / f"m63-{speed}"
        dest.mkdir(exist_ok=True, parents=True)
        for name in ("stock", "sa1"):
            rom, labels = previous.build(args.src, name, speed)
            rom, labels = update(rom, labels, name)
            path = dest / ("bore1-m63-" + name)
            path.with_suffix(".sfc").write_bytes(rom)
            path.with_suffix(".labels.json").write_text(json.dumps(labels, sort_keys=True) + "\n")
            if args.fast:
                return


if __name__ == "__main__":
    main()
