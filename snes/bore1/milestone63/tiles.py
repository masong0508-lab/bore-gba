"""Select one of the four available BG palettes per 8 x 8 tile."""

from collections import Counter
from functools import lru_cache
import struct
from menus import page
from art import *
from panels import help_page
from build_prototype import planar


def colors(s):
    return tuple(tuple(bytes.fromhex(c)) for c in s.split())


NAVY = colors(
    "000000 ffffff 182139 10316b 215394 2963c6 52a5ff 63d684 122956 ffcf29 848ca5 a5b5c6 182d52 102044 394a8c 318442"
)
GOLD = colors(
    "000000 ffcf29 182139 084a31 297342 318442 4a9c63 63ffad 122956 fff7bd 8cce8c fff273 214231 84a584 ffffff 101829"
)
TOWN = colors(
    "000000 ffffff 182139 184a21 316b18 398c21 6bad39 421810 8c1008 b57321 846342 a59c94 d6d6ce 424239 8794de d6e773"
)
SHINE = colors(
    "000000 ffffff 082042 296bd6 639cde 73b5ff 8cc6ff a5d6ff bde7ff d6efff efffff 397b08 63bd18 94de39 bdf763 184208"
)
ROOM = colors(
    "000000 ffffff 182139 291808 524239 84634a b58463 f7bd8c f7e7ce 316363 4aa5b5 101021 273373 3a408c 9355bd de3942"
)
SHELF = colors(
    "000000 ffffff 080e29 164717 74ce42 c39a42 74512a 701b07 ff8431 783a76 e784c6 d8bbff 30204e ffce42 4aa5ff 1842b5"
)
LOGO = tuple([tuple([0] * 3)] + gold[1:])


@lru_cache(None)
def palettes(n):
    if n == 1:
        pp = pal(cover, "titlePal")
        return (
            LOGO,
            tuple(pp[:1] + pp[1:]),
            tuple(
                [(0, 0, 0)]
                + [tuple(j * 7 // 16 for j in c) for c in pp[:13]]
                + [(255, 255, 255), (155, 200, 110)]
            ),
            tuple(
                [(0, 0, 0)]
                + pp[0:9]
                + [
                    (0, 0, 0),
                    (222, 165, 0),
                    (255, 236, 68),
                    (107, 236, 56),
                    (255, 255, 255),
                    (74, 53, 32),
                ]
            ),
        )
    if n == 2:
        return (
            TOWN,
            SHINE,
            LOGO,
            colors(
                "000000 ffffff 102963 6373d6 8484de 949cef 6394ef 94a5ef 84de29 326ac6 2153b5 316bce 21428c 082042 52a5ff 132963"
            ),
        )
    return (
        (ROOM if n == 5 else SHELF if n == 8 else SHINE),
        colors(
            "000000 ffffff 182139 10316b 284284 39529c 4263ad 4a73b5 6384cd 96adce 3963a5 adbdce 2963c6 183773 ffcf29 318442"
        ),
        NAVY,
        GOLD,
    )


@lru_cache(120000)
def nearest(px, p):
    r, g, b = px
    return min(
        ((r - a) ** 2 + (g - c) ** 2 + (b - d) ** 2, k) for k, (a, c, d) in enumerate(p) if k
    )


@lru_cache(32768)
def tile_data(block, pals):
    pix = list(zip(block[::3], block[1::3], block[2::3]))
    freq = Counter(pix)

    def cost(k):
        return sum(n * nearest(px, pals[k])[0] for px, n in freq.items())

    k = min(range(4), key=cost)
    m = {px: nearest(px, pals[k])[1] for px in freq}
    a = [m[px] for px in pix]
    return planar([a[i : i + 8] for i in range(0, 64, 8)]), ((k + 4) << 10)


@lru_cache(None)
def graphics(n, count):
    pals = palettes(n)
    table = {}

    def encode(b):
        if b not in table:
            table[b] = 128 + len(table)
        return table[b]

    for col in (7, 4):
        encode(planar([[col if 0 < y < 7 and x < 7 else 8 for x in range(8)] for y in range(8)]))
    maps = []
    for i in range(count):
        im = page(n, i)
        m = []
        for y in range(0, 224, 8):
            for x in range(0, 256, 8):
                cell, attr = tile_data(im.crop((x, y, x + 8, y + 8)).tobytes(), pals)
                m.append(encode(cell) | attr)
        buf = bytearray(struct.pack("<896H", *m))
        if n == 9:
            tmp = Image.new("P", (256, 224), 2)
            old = help_page(tmp, ImageDraw.Draw(tmp))
            for j in range(9, 26):
                buf[j * 64 + 4 : j * 64 + 60] = old[j * 64 + 4 : j * 64 + 60]
        maps.append(bytes(buf))
    colors = struct.pack(
        "<64H", *(r // 8 + (g // 8) * 32 + (b // 8) * 1024 for pal in pals for r, g, b in pal)
    )
    return maps, b"".join(table), colors
