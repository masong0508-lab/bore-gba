"""BORE, milestone 62. Extend four verified M61 cartridges without rebuilding historical emitters."""

from hashlib import sha256
from pathlib import Path
import argparse, json, struct
from native import *
import simulation, boardwalk

INPUTS = Path(__file__).with_name("inputs.json")


def build(src, name, speed):
    if not __debug__:
        raise RuntimeError("Build without -O to enable cartridge guards")
    spec = json.loads(INPUTS.read_text())["variants"][speed][name]
    base = src / f"m61-{speed}" / f"bore1-m61-{name}"
    rom = bytearray(base.with_suffix(".sfc").read_bytes())
    assert sha256(rom).hexdigest() == spec["rom"], f"M61 ROM mismatch at {base}"
    labels = json.loads(base.with_suffix(".labels.json").read_bytes())
    assert (
        sha256(json.dumps(labels, sort_keys=True).encode()).hexdigest() == spec["labels"]
    ), f"M61 labels mismatch at {base}"

    def patch(k, offset, old, new):
        i = labels[k] - 32768 + offset
        assert rom[i : i + len(old)] == old and len(new) <= len(old), (
            k,
            rom[i : i + len(old)],
            old,
        )
        rom[i : i + len(old)] = new.ljust(len(old), b"\xea")

    b = Bank(rom, name)
    interface(b)
    simulation.emit(b)
    boardwalk.emit(b)
    b.finish()
    extras = b.entries()

    def jsl(k):
        return b"\x22" + far(extras[k])

    def jsr(k):
        return b"\x20" + lo(labels[k])

    def jmp(k):
        return b"\x4c" + lo(labels[k])

    def trampoline(title, data):
        nonlocal end
        assert end + len(data) <= 0xFFC0 and not any(rom[end - 32768 : end - 32768 + len(data)])
        labels["m62_" + title] = end
        dst = lo(end)
        rom[end - 32768 : end - 32768 + len(data)] = data
        end += len(data)
        return dst

    end = labels["m61_code_end"]
    # Leave the legacy Jukebox transfer path, graphical Options, justice,
    # in-world HUD and atlas rendering to their existing handlers.
    # Draw the town picker through the menu renderer. The atlas and
    # service overlays (14..17) still use the world renderer.
    patch("flow_show", 13, bytes.fromhex("c9 0d 90 03"), bytes.fromhex("c9 0e 90 03"))
    k = "opt_other_page"
    old = bytes.fromhex("a9 14 8d 04 43")
    addr = trampoline(
        "front",
        jsl("menu") + b"\xf0\x03\x4c" + lo(labels[k] + 62) + old + b"\x4c" + lo(labels[k] + 5),
    )
    assert rom[labels[k] + 62 - 32768 : labels[k] + 65 - 32768] == jsr("flow_cursor_show")
    patch(k, 0, old, b"\x4c" + addr)
    # Both dispatchers already hold the FLOW value. Preserve flow 19,
    # which is the original justice-result dialog.
    for k, entry in [("life_draw", "enter"), ("life_tick", "tick")]:
        old = bytes.fromhex("ad 20 01 c9 14 d0 03") + jmp(
            "hh_draw" if k == "life_draw" else "hh_tick"
        )
        stub = (
            jsl(entry)
            + b"\xc9\xfd\xd0\x06"
            + jsr("editor_begin")
            + jmp("flow_resume")
            + b"\xc9\xfc\xd0\x03"
            + jmp("flow_resume")
            + b"\xc9\xff\xd0\x03"
            + jmp("unblank")
            + b"\xc9\x00\xd0\x01\x60\xc9\xfe\xd0\x03"
            + jmp("neighbor_back")
            + jmp("flow_show")
        )
        dest = trampoline(entry, stub)
        patch(k, 0, old, bytes.fromhex("c9 13 f0 06 4c") + dest)
    # One hook each inside the accepted slot, after slot_x. Never scan
    # ROM data for opcodes. The new record is optional for both readers.
    for k, new in [("hh_save", "save"), ("hh_load", "load"), ("hh_defaults", "defaults")]:
        original = jsr(k)
        a, z = {
            "hh_save": ("write_slot", 0x2B0),
            "hh_load": ("chapter_valid7", 0x110),
            "hh_defaults": ("life_defaults", 3),
        }[k]
        start = labels[a] - 32768
        span = rom[start : start + z]
        assert span.count(original) == 1, (a, k)
        stub = b"\x08\x48\xda\x5a" + jsl(new) + b"\x7a\xfa\x68\x28" + jmp(k)
        patch(a, span.index(original), original, b"\x20" + trampoline(new, stub))
    # Select the normal lowest need first, then apply a resident routine
    # if no need is critical. The movement and arrival code stays intact.
    patch("walk_set_request", 11, bytes.fromhex("ad f3 01 9d e2 01"), jsl("routine"))
    patch("m61_finish_effect", 3, bytes.fromhex("bf 05 ec 1e"), jsl("venue"))
    # The first two controls of the Skate Park remain intact. X opens
    # Boardwalk Jam and Back restores the original service menu.
    old = bytes.fromhex("ad 20 01 c9 12")
    addr = trampoline(
        "counter",
        jsl("counter")
        + b"\xf0\x03"
        + jmp("flow_show")
        + old
        + b"\x4c"
        + lo(labels["flow_tick"] + 5),
    )
    patch("flow_tick", 0, old, b"\x4c" + addr)
    p = labels["newflow_addresses"] - 32768 + 28 * 2
    z = (
        rom[labels["newflow_banks"] - 32768 + 28] * 32768
        + struct.unpack_from("<H", rom, p)[0]
        - 32768
        + (20 * 32 + 3) * 2
    )
    rom[z : z + 52] = words("X BOARDWALK JAM", 26, 7)
    # Native help text uses real glyphs so the old VRAM smoke test can
    # still read the atlas, movement and build instructions.
    hdr = rom[0x7FC0:0x7FD5]
    assert hdr.count(b"M61") == 1
    rom[0x7FC0:0x7FD5] = hdr.replace(b"M61", b"M62")
    struct.pack_into("<HH", rom, 0x7FDC, 0xFFFF, 0)
    cs = sum(rom) & 65535
    struct.pack_into("<HH", rom, 0x7FDC, cs ^ 65535, cs)
    assert sum(rom) & 65535 == cs and 0xFFC0 - end >= 128
    labels.update({"m62_bank_" + k: v for k, v in extras.items()})
    labels.update(m62_code_end=end, m62_bank_bytes=len(b.data))
    print(
        name,
        speed,
        "free bytes in bank 0",
        0xFFC0 - end,
        "new bank",
        32768 - len(b.data),
        sha256(rom).hexdigest(),
    )
    return rom, labels


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--src", type=Path, default=Path("build"))
    p.add_argument("--out", type=Path, default=Path("build"))
    p.add_argument("--fast", action="store_true")
    args = p.parse_args()
    for speed in ("standard", "safe"):
        dest = args.out / f"m62-{speed}"
        dest.mkdir(exist_ok=True, parents=True)
        for name in ("stock", "sa1"):
            r, l = build(args.src, name, speed)
            path = dest / ("bore1-m62-" + name)
            path.with_suffix(".sfc").write_bytes(r)
            path.with_suffix(".labels.json").write_text(json.dumps(l, sort_keys=True) + "\n")
            if args.fast:
                return


if __name__ == "__main__":
    main()
