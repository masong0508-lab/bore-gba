"""Assemble and verify the six numbered expansions for a standard BPS patcher."""
import zlib

from make_packs import bps_apply, bps_make
from . import shelf_install


def write(folder, packs, base, full, final, episode, bounds, names):
    items = {i: (packs / 'packs' / names[i]).read_bytes() for i in range(4, 9)}
    items[9] = episode
    shared = bps_apply((packs / shelf_install.PRE_PATCH).read_bytes(), base)
    # Each standalone patch carries only the game code needed by that pack.
    for i, spans, label in (
        (5, shelf_install.SHELF_SPANS, "BORE EP5 Doin' BorverTime / requires EP4 Bortua Fighter"),
        (6, shelf_install.DISPATCH_SPANS, "BORE EP6 The Land Borefore Time"),
    ):
        target = bytearray(bps_apply(items[i], base))
        for lo, hi in spans:
            target[lo:hi] = shared[lo:hi]
        items[i] = bps_make(len(base), *bounds[i], target, zlib.crc32(base),
                            label.encode(), prefix_spans=spans)
        assert bps_apply(items[i], base) == target
        assert bps_apply(items[i], target) == target

    # Both hooks must coexist before EP9 adds its own title-screen entry.
    combined = bytearray(shared)
    for i in (5, 6):
        lo, hi = bounds[i]
        combined[lo:hi] = final[lo:hi]
    for a, b in ((5, 6), (6, 5)):
        assert bps_apply(items[b], bps_apply(items[a], base)) == combined

    # Verify the exact player-facing files, not just the slot-only inputs.
    # Installing one pack onto an untouched base or full cartridge must never
    # replace another pack. EP5 and EP6 own independent shared hooks.
    standalone = 0
    for source in (base, full):
        for i in range(4, 9):
            lo, hi = bounds[i]
            expected = bytearray(source)
            expected[lo:hi] = final[lo:hi]
            spans = (shelf_install.SHELF_SPANS if i == 5 else
                     shelf_install.DISPATCH_SPANS if i == 6 else ())
            for a, b in spans:
                expected[a:b] = shared[a:b]
            installed = bps_apply(items[i], source)
            assert installed == expected
            assert bps_apply(items[i], installed) == installed
            standalone += 1
        # EP4–8 are independent installations; EP9 must remain last because
        # its appended program changes the size and CRC of the cartridge.
        expected = final[:bounds[1][0]] + source[bounds[1][0]:bounds[3][1]] + final[bounds[3][1]:]
        for order in ((8, 7, 6, 5, 4), (5, 7, 4, 8, 6)):
            image = source
            for i in order:
                image = bps_apply(items[i], image)
            assert bps_apply(items[9], image) == expected

    # Install the actual six files with every combination of installed EP1–3.
    first, last = bounds[1][0], bounds[3][1]
    for mask in range(8):
        source = bytearray(full)
        for i in (1, 2, 3):
            lo, hi = bounds[i]
            if not mask & (1 << (i - 1)):
                source[lo:hi] = base[lo:hi]
        image = bytes(source)
        for i in range(4, 10):
            image = bps_apply(items[i], image)
            assert image[first:last] == source[first:last]
        assert image == final[:first] + source[first:last] + final[last:]

    assert standalone == 10
    folder.mkdir(exist_ok=False, parents=True)
    for i in range(4, 10):
        filename = names[i] if i != 9 else 'BORE-EP9-Bore-1.5.bps'
        (folder / filename).write_bytes(items[i])
