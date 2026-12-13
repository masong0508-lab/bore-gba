"""Native tile maps, four voxel views and Super FX plot streams for the fitting room."""

import struct
from functools import lru_cache
from itertools import groupby
from PIL import Image, ImageDraw
from art import N, D, W, S, B, A, G, I, F, M, text, fill, grad, rgb
from tiles import tile_data, palettes
from build_prototype import planar


def portrait(view):
    """Project the same solid blocks from four directions. Material
    indices, including shadow values, are tinted by the game at run time."""
    im = Image.new("P", (64, 96), 2)
    d = ImageDraw.Draw(im)
    for x in range(-64, 96, 12):
        d.line((x, 14, x + 128, 78), 3)
        d.line((x, 78, x + 128, 14), 3)
    d.polygon([(0, 48), (32, 64), (63, 48), (63, 95), (0, 95)], fill=3)
    for j in range(5):
        d.line((0, 51 + 6 * j, 32, 67 + 6 * j, 63, 51 + 6 * j), 2)
    d.ellipse((4, 67, 59, 91), fill=1)
    d.ellipse((4, 65, 59, 88), fill=4, outline=6)
    d.ellipse((10, 68, 53, 84), fill=2)

    def point(x, y, z):
        for _ in range(view):
            x, y = -y, x
        return 32 + round(2.25 * (x - y)), 76 + round(1.125 * (x + y) - 2.85 * z)

    solids = []

    def box(x, y, z, w, h, l, c, dark, light):
        # Camera sees +x and +y. Keep material assignments fixed while turning.
        pts = [point(x + a, y + b, z + l) for a, b in ((0, 0), (w, 0), (w, h), (0, h))]
        bot = [point(x + a, y + b, z) for a, b in ((0, 0), (w, 0), (w, h), (0, h))]
        t = point(x + w / 2, y + h / 2, 0)[1]
        solids.append((z, t, pts, bot, c, dark, light))

    for x in [-4, 0.5]:
        box(x, -2, 0, 3.5, 5, 2, 1, 2, 6)
        box(x, -2, 2, 3.5, 4, 6, 13, 14, 13)
    box(-4, -2, 8, 8, 4, 8, 10, 11, 12)
    for x in (-6, 4):
        box(x, -2, 7, 2, 4, 2, 8, 9, 8)
        box(x, -2, 9, 2, 4, 7, 10, 11, 12)
    box(-4, -4, 16, 8, 8, 7, 8, 9, 8)
    box(-4.25, -4.25, 22, 8.5, 8.5, 2.5, 7, 7, 7)
    for _, _, pts, bot, c, k, h in sorted(solids):
        for i in range(4):
            j = (i + 1) % 4
            if pts[i][0] > pts[j][0]:
                poly = [pts[i], pts[j], bot[j], bot[i]]
                d.polygon(poly, fill=c if pts[i][1] > pts[j][1] else k, outline=1)
        d.polygon(pts, fill=h, outline=1)

    def face(x, z, w, h, c):
        d.polygon([point(x + a, 4, z + b) for a, b in ((0, 0), (w, 0), (w, h), (0, h))], fill=c)

    if view in (0, 3):
        for x in (-2.5, 1.5):
            face(x, 19.4, 1, 1.4, 1)
        face(-1, 17.8, 2, 0.25, 1)
        face(-4, 20.5, 1.4, 2, 7)
        face(-3, 21.5, 4, 1, 7)
        d.polygon([point(x, 2, z) for x, z in ((-2, 16), (0, 14), (2, 16))], fill=6)
        d.line([point(-3, 2, 11), point(3, 2, 11)], fill=12)
    if view in (1, 2):
        d.polygon([point(x, -4, z) for x, z in ((-4, 22), (4, 22), (4, 18), (-4, 18))], fill=7)
        d.line([point(-2, -2, 13), point(2, -2, 13)], fill=12, width=2)
    return im


def plot(data):
    """One GSU scanline stream. IBT sets Y and COLOR. PLOT advances R1,
    so no CPU pixel packing or writes to a frame tile are needed."""
    stream = bytearray()
    for y in range(96):
        stream.extend((0xA1, 0, 0xA2, y))
        for color, run in groupby(data[y * 64 : (y + 1) * 64]):
            stream.extend((0xA0, color, 0x4E))
            stream.extend(0x4C for _ in run)
    # R0 is the completion signature sampled by the 65816 after STOP.
    stream.extend((0xA0, 0x64, 0, 1))
    assert stream.count(0x4C) >= 6144 and len(stream) < 0x4000
    return bytes(stream)


def planar_view(data):
    out = bytearray(4096)
    for x in range(8):
        for y in range(12):
            off = (x * 16 + y) * 32
            i = y * 512 + x * 8
            out[off : off + 32] = planar([data[i + 64 * j : i + 64 * j + 8] for j in range(8)])
    return bytes(out)


def screen(tab):
    im = Image.new("RGB", (256, 224), N)
    d = ImageDraw.Draw(im)
    grad(d, 0, 0, 113, 224, 0, rgb(3, 4, 10), rgb(7, 10, 23))
    text(d, 8, 12, "CREATE A BORE", G, spacing=1)
    fill(d, 7, 27, 98, 136, D, A)
    fill(d, 10, 30, 92, 130, "#294684")
    for i in range(4):
        fill(d, 16 + 21 * i, 36, 17, 3, M if i == tab else A)
    fill(d, 23, 47, 66, 98, D, W)
    text(d, 56, 151, "Y  TURN", W, center=True, spacing=1)
    text(d, 56, 172, "PLAYER", M, center=True, spacing=1)
    fill(d, 14, 183, 84, 18, N, A)
    text(d, 56, 208, "B  BACK", S, center=True)
    fill(d, 112, 3, 142, 218, I, A)
    for j, label in enumerate(("LOOK", "TINT", "JOB", "NAME")):
        x = 115 + 34 * j
        fill(d, x, 7, 33, 15, F if j == tab else D, G if j == tab else A)
        text(d, x + 16, 12, label, W if j == tab else S, center=True)
    text(d, 183, 29, ("PICK A LOOK", "COLORS", "FIRST JOB", "YOUR NAME")[tab], G, True, center=True)
    if tab == 0:
        for j, name in enumerate(("CLASSIC", "RED", "GOLD", "GREEN", "BLUE", "VIOLET")):
            y = 46 + 20 * j
            fill(d, 122, y, 121, 18, D, A)
            fill(
                d,
                142,
                y + 4,
                10,
                10,
                ("#40a0b0", "#e04030", "#f0c030", "#50c040", "#4050d0", "#b050d0")[j],
                N,
            )
            text(d, 159, y + 6, name, W, spacing=1)
        tip = "UP DOWN     PICK A SET"
    elif tab == 1:
        for j, label in enumerate(("SKIN", "HAIR", "SHIRT", "PANTS")):
            y = 44 + 32 * j
            fill(d, 122, y, 121, 30, D, A)
            text(d, 144, y + 4, label, S, spacing=1)
        tip = "LEFT RIGHT     COLOR"
    elif tab == 2:
        for j, label in enumerate(
            (
                "ENTERTAINMENT",
                "SLACKER",
                "ATHLETIC",
                "BUSINESS",
                "CRIMINAL",
                "MILITARY",
                "EDUCATION",
                "FAST FOOD",
            )
        ):
            y = 44 + 16 * j
            fill(d, 122, y, 121, 15, D, A)
            text(d, 142, y + 4, label, W, spacing=1)
        tip = "UP DOWN     CHOOSE"
    else:
        fill(d, 121, 53, 124, 55, D, A)
        for j in range(6):
            fill(d, 125 + 16 * j, 67, 14, 19, N, A)
        text(d, 183, 119, "UP DOWN   LETTER", W, center=True)
        text(d, 183, 132, "LEFT RIGHT   MOVE", W, center=True)
        text(d, 183, 148, "X  CLEAR THIS LETTER", M, center=True)
        tip = "A   NEXT LETTER"
    for y, s, c in [
        (173, tip, M),
        (184, "L R   CHANGE TAB", W),
        (197, "START   FINISH", G),
        (209, "X  MIX COLORS" if tab != 3 else "B  BACK", S),
    ]:
        text(d, 183, y, s, c, center=True)
    return im


@lru_cache(None)
def assets():
    pp = list(palettes(3))
    # Reserve palette 4 solely for the changeable parts of the character.
    pp[0] = tuple([(0, 0, 0)] * 16)
    # Font palette 7 retains its ink and background while the middle
    # slots supply the six fabric samples. Use the world palette colors.
    pp[3] = (
        pp[3][:3]
        + tuple(
            tuple(bytes.fromhex(c))
            for c in "40a0b0 e04030 f0c030 50c040 4050d0 122956 b050d0".split()
        )
        + pp[3][10:]
    )
    table = {}
    maps = bytearray()
    for tab in range(4):
        im = screen(tab)
        for y in range(28):
            for x in range(32):
                if 3 <= x < 11 and 6 <= y < 18:
                    word = 0x1000 + 896 + 16 * (x - 3) + y - 6
                else:
                    a, b = tile_data(
                        im.crop((x * 8, y * 8, x * 8 + 8, y * 8 + 8)).tobytes(), tuple(pp)
                    )
                    word = table.setdefault(a, 128 + len(table)) | b
                maps.extend(struct.pack("<H", word))
        maps.extend(bytes(256))
    pp[0] = tuple(
        bytes.fromhex(c)
        for c in "000000 08132b 172c54 214479 428ce7 52a5ff f7fcff 000000 000000 000000 000000 000000 000000 000000 000000 a5b5c6".split()
    )
    colors = struct.pack(
        "<64H", *(r // 8 + g // 8 * 32 + b // 8 * 1024 for pal in pp for r, g, b in pal)
    )
    assert len(table) <= 768, len(table)
    data = [portrait(i).tobytes() for i in range(4)]
    return colors + b"".join(table), bytes(maps), data
