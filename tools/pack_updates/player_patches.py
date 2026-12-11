"""Assemble and verify the six numbered expansions for a standard BPS patcher."""
import zlib

from make_packs import bps_apply
from . import shelf_install


def write(folder, packs, base, full, final, episode, bounds, names):
    # EP5 needs the shared shelf as well as its own independent game data.
    slot = bps_apply((packs / 'packs' / names[5]).read_bytes(), base)
    with_menu = bps_apply((packs / shelf_install.PRE_PATCH).read_bytes(), slot)
    five = shelf_install.write_bps(len(base), zlib.crc32(base), with_menu,
                                   [*shelf_install.SPANS, bounds[5]],
                                   "BORE EP5 Doin' BorverTime / requires EP4 Bortua Fighter")
    assert bps_apply(five, base) == with_menu
    items = {i: (packs / 'packs' / names[i]).read_bytes() for i in (4, 6, 7, 8)}
    items.update({5: five, 9: episode})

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

    folder.mkdir(exist_ok=False, parents=True)
    for i in range(4, 10):
        filename = names[i] if i != 9 else 'BORE-EP9-Bore-1.5.bps'
        (folder / filename).write_bytes(items[i])
