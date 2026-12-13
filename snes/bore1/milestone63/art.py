"""Translate BORE's GBA font, logo, title art and widgets to 256 x 224."""

from pathlib import Path
from functools import lru_cache
import re, ast, zlib
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[2] / "source"
font = (SRC / "fontdata.h").read_text()
chars = ast.literal_eval(re.search(r"#define FNT_CHARS (.*)", font).group(1))


def array(n):
    return (
        bytes(map(int, re.findall(r"\d+", font.split(n + "[")[1].split("{")[1].split("}")[0])))
        if not n.startswith("fo")
        else list(map(int, re.findall(r"\d+", font.split(n + "[")[1].split("{")[1].split("}")[0])))
    )


@lru_cache(None)
def face(big):
    name = "m" if big else "s"
    off, width, advance, pixels = [array(f"f{k}_{name}") for k in "owap"]
    masks = {}
    crisp = (0, 0, 63, 127, 191, 255, 255, 255, 255)
    h = 17 if big else 9
    for i, c in enumerate(chars):
        row = pixels[off[i] : off[i] + width[i] * h]
        masks[c] = (
            advance[i],
            Image.frombytes(
                "L", (width[i], h), bytes(round(b * 255 / 8) if big else crisp[b] for b in row)
            ),
        )
    return masks


def rgb(r, g, b):
    return tuple(v * 255 // 31 for v in (r, g, b))


def pal(data, name):
    body = data.split("u16 " + name + "[")[1].split("};")[0]
    return [rgb(*map(int, g)) for g in re.findall(r"RGB\((\d+),(\d+),(\d+)\)", body)]


def bitmap(data, name, colors):
    rows = re.findall('"([a-f0-9]+)"', data.split(name + "[")[1].split("};")[0])
    im = Image.new("RGBA", (len(rows[0]), len(rows)))
    im.putdata([colors[int(c, 16)] for row in rows for c in row])
    return im


logos = (SRC / "titlelogo.h").read_text()
gold = [(0, 0, 0, 0)] + pal(logos, "logoPal")
large, small = [bitmap(logos, k, gold) for k in ("logoArt", "logoSmallArt")]
cover = (SRC / "titleimg.h").read_text()
photo = bitmap(cover, "titleArt", pal(cover, "titlePal")).convert("RGB")
raw = zlib.decompress((HERE / "town.vox").read_bytes())
outskirts = [Image.frombytes("RGB", (60, 150), raw[i : i + 27000]) for i in (0, 27000)]
studio = Image.frombytes("RGB", (124, 113), raw[54000:])
# Colors from s3Panel, the player picker and the Sim tabs.
N = "#182139"
B = "#2963c6"
G = "#ffcf29"
W = "#ffffff"
S = "#a5b5c6"
K = "#081021"
M = "#63ffad"
A = "#52a5ff"
D = "#10316b"
I = "#4263ad"
F = "#318442"


def fill(d, x, y, w, h, c, b=None):
    d.rectangle((x, y, x + w - 1, y + h - 1), fill=c, outline=b)


def text(d, x, y, s, c=W, big=False, center=False, right=False, spacing=0):
    glyphs = face(big)
    sp = 5 if big else 3
    wid = sum(glyphs.get(a, (sp,))[0] + spacing for a in s)
    if center:
        x -= wid // 2
    if right:
        x -= wid
    assert 0 <= x <= 256 - wid + 1, (x, wid, s)
    for k in s:
        if k in glyphs:
            adv, mask = glyphs[k]
            d.bitmap((x, y - (4 if big else 2)), mask, fill=c)
            x += adv
        else:
            x += sp
        x += spacing


def mid(d, y, s, c=W, big=False):
    text(d, 128, y, s, c, big, True)


def mix(a, b, j, h):
    return tuple((p * (h - j) + q * j) // h for p, q in zip(a, b))


def grad(d, x, y, w, h, r, a, b):
    r = min(h // 2, r)
    for j in range(h):
        dy = max(0, r - 1 - min(j, h - 1 - j))
        inset = r - int((r * r - dy * dy) ** 0.5 + 0.2)
        d.line((x + inset, y + j, x + w - 1 - inset, y + j), fill=mix(a, b, j, h - 1))


def pill(d, x, y, w, h, lit, s):
    grad(
        d,
        x,
        y,
        w,
        h,
        h // 2,
        rgb(4, 10, 2) if lit else rgb(6, 11, 20),
        rgb(3, 8, 1) if lit else rgb(5, 9, 17),
    )
    grad(
        d,
        x + 1,
        y + 1,
        w - 2,
        h - 2,
        h // 2 - 1,
        rgb(21, 30, 9) if lit else rgb(29, 31, 31),
        rgb(10, 22, 2) if lit else rgb(18, 25, 31),
    )
    grad(
        d,
        x + h // 2,
        y + 2,
        w - h,
        (h - 4) // 2,
        2,
        rgb(25, 31, 15) if lit else rgb(31, 31, 31),
        rgb(21, 30, 9) if lit else rgb(27, 30, 31),
    )
    text(
        d, x + w // 2, y + (h - 6) // 2, s, "#082008" if lit else "#102952", center=True, spacing=1
    )


def town(im, d, i):
    # Only the two exposed strips are stored. The central panel, logo,
    # focused buttons and hint line are separate native tiles.
    for x, layer in zip((0, 192), outskirts):
        im.paste(layer.resize((64, 208), Image.Resampling.NEAREST), (x, 0))
    fill(d, 63, 0, 130, 36, "#7584df")
    grad(d, 62, 26, 132, 180, 12, rgb(3, 8, 19), rgb(2, 5, 13))
    grad(d, 64, 28, 128, 176, 10, rgb(23, 29, 31), rgb(13, 22, 31))
    d.line((73, 30, 182, 30), W)
    im.paste(small, (93, 7), small)
    for j, name in enumerate(["Play", "Create a Bore", "Toukebox", "Options", "Expansions"]):
        pill(d, 73, 45 if j == 0 else 70 + 19 * (j - 1), 110, 22 if j == 0 else 17, i == j, name)
    grad(d, 93, 176, 89, 18, 9, rgb(6, 12, 24), rgb(3, 8, 18))
    for x, c, on in [(81, "?", i == 5), (117, "A", True)]:
        d.ellipse((x - 8, 177, x + 7, 192), fill="#84de29" if on else "#427bde", outline=K)
        text(d, x, 182, c, K if on else W, center=True)
    text(d, 132, 182, "Select", W, spacing=1)
    fill(d, 0, 208, 256, 16, "#102963")
    fill(d, 0, 208, 256, 1, A)
    mid(
        d,
        214,
        (
            "YOUR LIFE  YOUR TOWNS  OR A NEW GAME",
            "DESIGN YOUR OWN VOXEL CHARACTER",
            "LISTEN TO THE SONGS",
            "SPEED  GAMEPLAY  SOUND  AND MORE",
            "PICK A STORY AND ITS MISSIONS",
            "HOW TO PLAY",
        )[i],
    )


def title(im, d):
    bg = photo.resize((256, 224), Image.Resampling.NEAREST)
    im.paste(bg)
    im.paste(bg.crop((0, 165, 256, 224)).point(lambda v: v * 7 // 16), (0, 165))
    im.paste(large, (6, 6), large)
    text(d, 15, 66, "A VOXEL LIFE SIM", K, spacing=1)
    text(d, 14, 65, "A VOXEL LIFE SIM", M, spacing=1)
    text(d, 14, 175, "PUFF PUFF PASS THE CONTROLLER", "#a5ce73")
    text(d, 129, 195, "PRESS START", K, center=True, spacing=1)
    text(d, 128, 194, "PRESS START", W, center=True, spacing=1)


def box(d, x, y, w, h, name):
    fill(d, x, y, w, h, N, G)
    fill(d, x + 1, y + 1, w - 2, 18, B)
    text(d, x + 8, y + 7, name, G, spacing=1)


def choice(d, x, y, w, i, j, s):
    if i == j:
        fill(d, x, y, w, 15, F)
        fill(d, x, y, 2, 15, G)
        d.polygon(((x + 6, y + 4), (x + 6, y + 10), (x + 10, y + 7)), fill=W)
    text(d, x + 15, y + 5, s, W if i == j else S, spacing=1)


def players(d, n, i):
    fill(d, 2, 4, 252, 216, N, G)
    text(d, 12, 14, "PLAYERS", G, spacing=1)
    for j, s in enumerate(("CONTINUE", "NEW PLAYER", "NEIGHBORHOODS")):
        choice(d, 9, 29 + 19 * j, 238, i if n == 3 else 1, j, s)
    text(d, 13, 139, "UP DOWN PICK   A OK   B BACK", W, spacing=1)
    for y, s in enumerate(
        (
            "EVERY PLAYER HAS A SAVE FILE OF THEIR OWN",
            "AND LIVES ON A LOT IN THE SHARED TOWN.",
            "PAUSE  SAVE GAME SAVES AT ONCE.",
        )
    ):
        text(d, 13, 154 + y * 10, s, S)
    if n == 3:
        return
    if n == 4:
        box(d, 40, 57, 194, 112, "HOW DO YOU START?")
        names = ["CREATE A BORE", "A PRE-MADE BORE", "A TRULY RANDOM BORE", "STORY MODE"]
    else:
        box(d, 40, 57, 194, 132, "WHICH NEIGHBORHOOD?")
        names = ["BOREVILLE", "MESA FLATS", "PINE COVE", "NEW TOWN", "BLANK TOWN"]
    for j, s in enumerate(names):
        y = 79 + 16 * j
        choice(d, 45, y, 184, i, j, s)
        if n == 13:
            text(
                d,
                224,
                y + 5,
                ["GREEN SUBURB", "DESERT", "LAKESIDE", "EMPTY", "16 X 16"][j],
                W if i == j else S,
                right=True,
            )
    text(d, 50, 173 if n == 13 else 154, "A OK     B BACK", S)


def creator(im, d, i):
    grad(d, 0, 0, 135, 224, 0, rgb(3, 4, 10), rgb(7, 10, 23))
    text(d, 8, 13, "CREATE A BORE", G, spacing=1)
    shape = studio.copy()
    swatches = ["#319cb5", "#de3942", "#ffbb21", "#31ad4a", "#395ade", "#9c5ace"]
    for y in range(54, 91):
        for x in range(44, 80):
            r, g, b = shape.getpixel((x, y))
            if b > g > r and g - r > 30 and b - g < 30 and i:
                shape.putpixel(
                    (x, y), tuple(min(255, v * g // 141) for v in bytes.fromhex(swatches[i][1:]))
                )
    im.paste(shape, (4, 41))
    text(d, 65, 172, "CHOOSE A LOOK", G, center=True)
    text(d, 65, 190, "A   MOVE IN", W, center=True)
    text(d, 65, 202, "B   BACK", S, center=True)
    fill(d, 134, 4, 121, 216, I, A)
    fill(d, 134, 4, 121, 26, "#394a8c", W)
    text(d, 166, 12, "BODY", G, True)
    for j, name in enumerate(("TEAL", "RED", "GOLD", "GREEN", "BLUE", "VIOLET")):
        y = 36 + j * 25
        fill(d, 136, y, 20, 22, I if i == j else "#293973", W if i == j else N)
        text(d, 146, y + 5, str(j + 1), W if i == j else S, True, center=True)
        if i == j:
            fill(d, 158, y, 95, 22, F, G)
        fill(d, 164, y + 5, 12, 12, swatches[j], N)
        text(d, 181, y + 8, name, G if i == j else W, spacing=1)
    text(d, 143, 192, "UP DOWN   LOOK", W)
    text(d, 143, 205, "A   CHOOSE", G)
