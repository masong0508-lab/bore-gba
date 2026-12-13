"""Native 4bpp interface art. No host fonts or generated screenshots."""

from pathlib import Path
from PIL import Image, ImageDraw
from functools import lru_cache
import struct, sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "milestone35/source/snes"))
from build_prototype import fonts, planar, tile
from m28_flow_art import LOGO_RLE, LOGO_PAL
import base64

# Four 16-color palettes, installed only on the menu layer.
COLORS = "0b152b fff9ec 11203b 182f51 26486b 41739a 92b8d5 45d9bc 188a8f ffc658 ef8558 f0a8a2 de516a 957bc4 87c5ed 080e21".split()


def rgb(s):
    r, g, b = bytes.fromhex(s)
    return r // 8 + (g // 8) * 32 + (b // 8) * 1024


P = [rgb(s) for s in COLORS]
P[8] = P[2]
G = P.copy()
G[1] = G[9]
G[11] = G[9]
G[8] = G[2]
PALETTE = struct.pack("<64H", *P, 0, *LOGO_PAL, *P, *G)


def words(s, n=28, p=6):
    assert len(s) <= n, (n, s)
    return struct.pack("<%dH" % n, *(tile(c) | (p << 10) for c in s.ljust(n)))


def icon(d, x, y, data, scale=1):
    for j, r in enumerate(data.split()):
        for i, c in enumerate(r):
            if c != ".":
                px = x + i * scale
                py = y + j * scale
                d.rectangle((px, py, px + scale - 1, py + scale - 1), int(c, 16))


def txt(d, x, y, s, c=1, k=1, center=False):
    if center:
        x -= (len(s) * 6 - 1) * k // 2
    assert x >= 0 and x + (len(s) * 6 - 1) * k <= 256, (x, y, s)
    for i, ch in enumerate(s):
        for j, b in enumerate(fonts.get(ch, ())):
            for col in range(5):
                if b & (16 >> col):
                    px = x + (i * 6 + col) * k
                    py = y + j * k
                    d.rectangle((px, py, px + k - 1, py + k - 1), c)


def card(d, x, y, w, h, c=3, edge=4):
    d.rounded_rectangle((x, y, x + w - 1, y + h - 1), radius=5, fill=c, outline=edge)


def skyline(d, top, base):
    for i, c in enumerate((2, 3, 4, 13, 11, 10)):
        d.rectangle((0, top + i * (base - top) // 6, 255, top + (i + 1) * (base - top) // 6), c)
    d.ellipse((189, base - 37, 219, base - 7), fill=9)
    for i in range(21):
        x = i * 13 - 4
        y = base - 7 - (i * 17 + 3) % 23
        d.rectangle((x, y, x + 11, base), fill=4)
    for i in range(16):
        x = i * 17 - 2
        y = base - 6 - (i * 7) % 26
        d.rectangle((x, y, x + 14, base), fill=2)
        if i % 3 == 0:
            d.line((x + 7, y - 6, x + 7, y), fill=2)
        for j in range(3):
            for z in range(3):
                if y + z * 5 + 5 < base and (j + i + z * 3) % 5:
                    d.rectangle(
                        (x + 3 + j * 4, y + 3 + z * 5, x + 4 + j * 4, y + 4 + z * 5),
                        9 if (j + z + i) % 4 == 2 else 5,
                    )
    d.line((0, base, 255, base), fill=7)
    for x, y in ((12, 7), (38, 17), (76, 5), (172, 10), (229, 7), (241, 15)):
        d.point((x, top + y), 1)


# The original game's type and logo stay on the title. The six looks use
# individual color swatches rather than duplicating the text in two columns.
FACE = "..fffff.. .f44444f. f4444444f f44aaaaaf f4aafaafa .faaaaaa. .faaffa.. ...aaa... ..77777.. .7777777. .a77777a. ..77777.. ...4.4... ..ff.ff.."
ICONS = [
    "...7... ..777.. .77777. 7777777 .77777. .77.77. .77.77.",
    "..111.. .11111. .11111. ..111.. .77777. 7777777 7777777",
    "...9999 ...9..9 ...9..9 ...9..9 .999.99 999.999 .9...9.",
    "...e... .e...e. ..eee.. e.e2e.e ..eee.. .e...e. ...e...",
    "...9... ..999.. 1119111 .99999. ..999.. .99.99. .9...9.",
    ".11111. 11...11 .....11 ...111. ...1... ....... ...1...",
]
MENU = {
    2: ("MAIN MENU", ["PLAY", "CREATE A BORE", "JUKEBOX", "OPTIONS", "EXPANSIONS", "HOW TO PLAY"]),
    3: ("PLAY", ["CONTINUE", "NEW PLAYER", "VISIT TOWN"]),
    4: ("START A LIFE", ["CREATE A BORE", "PRE-MADE BORE", "RANDOM BORE", "STORY MODE"]),
    5: ("CREATE A BORE", ["CLASSIC TEAL", "RED", "GOLD", "GREEN", "BLUE", "VIOLET"]),
    8: (
        "EXPANSIONS",
        [
            "BASE GAME",
            "BOREAGOTCHI",
            "LAND BOREFORE TIME",
            "BOREZIES",
            "WORLD WAR BORE",
            "BORTUA FIGHTER",
            "BOREPILOGUE / LEGACY",
            "BORE OUT MAN",
        ],
    ),
    10: (
        "PAUSED",
        [
            "RESUME LIFE",
            "SAVE GAME",
            "BUILD / BUY",
            "STORY / EXPANSIONS",
            "OPTIONS",
            "JUKEBOX",
            "MAIN MENU",
        ],
    ),
    11: ("LEAVE THIS LIFE", ["SAVE AND EXIT", "EXIT WITHOUT SAVE", "BACK"]),
    12: ("STORY DETAILS", ["NEW PLAYER", "BACK"]),
    13: (
        "CHOOSE A TOWN",
        ["GREEN SUBURB", "DESERT TOWN", "LAKESIDE", "EMPTY LAND", "BLANK 16 X 16"],
    ),
}


def menu(im, d, n):
    heading, items = MENU[n]
    skyline(d, 0, 50)
    d.rounded_rectangle((9, 8, 145, 38), 5, 2)
    txt(d, 17, 15, "BORE", 9, 2)
    txt(d, 73, 18, "SUPER NES", 7)
    card(d, 8, 54, 240, 155, 2, 4)
    txt(d, 21, 58, heading, 7)
    if n == 10:
        txt(d, 89, 58, "Y MY SIM  X ROOM AT HOME", 9)
    if n == 8:
        txt(d, 147, 58, "8 CAMPAIGNS", 9)
    for i, label in enumerate(items):
        y = 72 + 16 * i
        card(d, 27, y - 3, 202, 14, 3, 4)
        if n == 5:
            icon(d, 33, y - 3, FACE.replace("7", "7c98ed"[i]))
        elif n == 2:
            icon(d, 33, y, ICONS[i])
        else:
            txt(d, 33, y, str(i + 1), 7)
        txt(d, 51, y, label)
        if n == 2:
            txt(
                d,
                157,
                y,
                ["START HERE", "6 LOOKS", "11 SONGS", "SETTINGS", "STORIES", "CONTROLS"][i],
                6,
            )
        if n == 13:
            txt(d, 146, y, ["BOREVILLE", "MESA FLATS", "PINE COVE", "NEW TOWN", "BLANK TOWN"][i], 6)
        if n == 8:
            txt(d, 177, y, ["11", "08", "06", "04", "06", "04", "15", "04"][i] + " GOALS", 6)
    hints = {
        2: ["LIFE IS WHAT YOU MAKE IT"],
        3: ["SAVE YOUR PROGRESS FROM PAUSE"],
        4: ["CHOOSE A TOWN AFTER YOUR LOOK"],
        5: ["A CHOOSE LOOK AND MOVE IN"],
        10: [],
        13: ["A PREVIEW TOWN   B BACK", "CHOOSE YOUR FIRST HOME FOR FREE"],
        11: ["UNSAVED CHANGES WILL BE LOST"],
    }
    for i, s in enumerate(hints.get(n, ())):
        txt(d, 128, 174 + 10 * i, s, 6, center=True)
    if n == 12:
        txt(d, 24, 103, "STORY CAMPAIGN", 7)
        txt(d, 24, 128, "MISSION GOALS", 7)
        txt(d, 24, 159, "STARTS A NEW LIFE", 6)
        txt(d, 24, 172, "YOUR SAVED LIFE IS KEPT", 6)
    txt(d, 128, 213, "UP DOWN PICK    A OK    B BACK", 7, center=True)


def title(im, d):
    skyline(d, 0, 126)
    d.rounded_rectangle((42, 17, 213, 90), 9, 2, outline=5)
    # Native logo colors are included in a separate palette.
    raw = []
    for b in base64.b64decode(LOGO_RLE):
        raw.extend([b >> 4] * ((b & 15) + 1))
    for i, v in enumerate(raw[: 140 * 56]):
        if v:
            im.putpixel((56 + i % 140, 24 + i // 140), v + 16)
    txt(d, 128, 138, "LIFE IS WHAT YOU MAKE IT", 1, center=True)
    card(d, 63, 157, 130, 26, 7, 1)
    txt(d, 128, 163, "START", 2, 2, True)
    txt(d, 128, 195, "DIPPINN PRODUCTIONS", 9, center=True)
    txt(d, 128, 208, "BORE  /  SUPER NES", 6, center=True)


def life(im, d, p):
    skyline(d, 0, 34)
    card(d, 10, 5, 139, 24, 2, 4)
    txt(d, 17, 10, ("MY SIM", "CAREER", "SKILLS", "SKATE", "HOUSEHOLD")[p], 1, 2)
    for i, title in enumerate(
        ("LIFE", "JOBS", "SKILLS", "SKATE") if p < 4 else ("CHAT", "MEALS", "FRIENDS", "ROUTINE")
    ):
        sel = p == i if p < 4 else i == 3
        card(d, 9 + 60 * i, 40, 57, 15, 7 if sel else 3, 7 if sel else 4)
        txt(d, 37 + 60 * i, 44, title, 2 if sel else 6, center=True)
    card(d, 8, 59, 240, 126, 3, 4)
    card(d, 8, 188, 240, 17, 2, 5)
    if p == 0:
        icon(d, 20, 70, FACE, 3)
        for i, s in enumerate(["FOOD", "REST", "WASH", "FUN"]):
            txt(d, 58, (64, 80, 88, 104)[i], s, 1)
        for i, s in enumerate(["DAY", "JENES", "BOND", "FAMILY"]):
            txt(d, 176, (64, 80, 88, 104)[i], s, 6)
        d.line((17, 117, 237, 117), 4)
        txt(d, 20, 122, "A CALL A FRIEND", 1)
        txt(d, 148, 122, "COSTS 1 REST", 9)
        txt(d, 20, 135, "Y INVITE HOME", 1)
        txt(d, 148, 135, "NEEDS 3 BOND", 9)
        txt(d, 20, 148, "X HOUSEMATES", 1)
        txt(d, 148, 148, "CARE / CHAT", 7)
        txt(d, 20, 168, "ARRESTS", 6)
        txt(d, 121, 168, "DAYS SERVED", 6)
    if p == 1:
        txt(d, 21, 66, "UP DOWN / BROWSE TRACKS", 7)
        for y, s in [(96, "SKILL"), (112, "SHIFTS"), (128, "RANK"), (144, "PAY")]:
            txt(d, 22, y, s, 6)
        txt(d, 140, 112, "TODAY", 6)
        txt(d, 140, 128, "NEED XP", 6)
        txt(d, 140, 144, "REST", 6)
        txt(d, 21, 159, "A APPLY OR WORK AT HOME", 1)
        txt(d, 21, 172, "X PICK BRANCH AT RANK 3", 9)
    if p == 2:
        card(d, 174, 6, 76, 21, 2, 4)
        txt(d, 184, 13, "XP    LV", 9)
        for i, s in enumerate(
            (
                "COOKING",
                "LOGIC",
                "BODY",
                "CHARISMA",
                "CREATIVITY",
                "GRINDING",
                "AIR TRICKS",
                "BALANCE",
            )
        ):
            y = 65 + i * 16
            txt(d, 29, y, s)
            d.rectangle((96, y - 1, 175, y + 6), fill=2)
    if p == 3:
        txt(d, 24, 68, "BOARDWALK JAM", 9, 2)
        txt(d, 24, 96, "BEST", 6)
        txt(d, 128, 96, "TEAM GOAL  12", 7)
        txt(d, 24, 110, "RIGHT PUSH    LEFT BRAKE", 1)
        txt(d, 24, 124, "A OLLIE    X FLIP IN AIR", 1)
        txt(d, 24, 138, "HOLD Y AS YOU LAND ON RAIL", 1)
        txt(d, 24, 155, "CLEAR CONES AND LINK TRICKS", 6)
        txt(d, 24, 169, "A START RUN   /   1 REST", 7)
    if p == 4:
        txt(d, 22, 65, "MEMBER", 7)
        txt(d, 133, 65, "OF", 6)
        txt(d, 179, 65, "JENES", 6)
        for i, s in enumerate(["FOOD", "REST", "WASH", "FUN", "FRIENDSHIP"]):
            txt(d, 22, 80 + i * 8, s, 1)
        txt(d, 22, 161, "A CHAT   X MEAL   Y HANG OUT", 1)
        txt(d, 22, 173, "UP DOWN PICK   L R ROUTINE", 7)
    txt(
        d,
        128,
        211,
        "L R TABS    B OR START TO PAUSE" if p != 4 else "B BACK     SAVE FROM PAUSE",
        6,
        center=True,
    )


def pack(im, extra=()):
    lookup = {}
    tiles = bytearray()
    m = []

    def encode(cells):
        b = planar(cells)
        if b not in lookup:
            lookup[b] = 128 + len(lookup)
            tiles.extend(b)
        return lookup[b]

    for c in (7, 4):
        encode([[c if x < 7 and 0 < y < 7 else 2 for x in range(8)] for y in range(8)])
    for y in range(28):
        for x in range(32):
            px = list(im.crop((x * 8, y * 8, x * 8 + 8, y * 8 + 8)).getdata())
            logo = max(px) >= 16
            if logo:
                px = [v - 16 if v >= 16 else 0 for v in px]
            m.append(encode([px[i : i + 8] for i in range(0, 64, 8)]) | ((5 if logo else 6) << 10))
    ids = [encode(c) | 6 << 10 for c in extra]
    assert len(lookup) <= 750, len(lookup)
    return struct.pack("<896H", *m) + tiles, ids


@lru_cache(None)
def page(n):
    im = Image.new("P", (256, 224), 2)
    d = ImageDraw.Draw(im)
    if n == 1:
        title(im, d)
    elif n in MENU:
        menu(im, d, n)
    elif 18 <= n <= 22:
        life(im, d, n - 18)
    elif n == 24:
        room(im, d)
    elif n == 9:
        return help_page(im, d)
    elif n == 23:
        return park(im, d)
    else:
        raise ValueError(n)
    return pack(im)[0]


SKATER_TILES = []


def park(im, d):
    skyline(d, 19, 90)
    txt(d, 10, 8, "LAP", 7)
    txt(d, 75, 8, "SCORE", 9)
    txt(d, 157, 8, "CHAIN", 7)
    # Piers, moonlight on the inlet and lane markings.
    d.rectangle((0, 91, 255, 159), 4)
    for i in range(29):
        x = (i * 73) % 252
        y = 92 + (i * 13) % 12
        d.line((x, y, x + 2 + i % 7, y), 5 if abs(x - 202) > 18 else 9)
    for i in range(0, 256, 16):
        d.line((i + 4, 112, i + 9, 112), 5)
        d.line((i + 10, 123, i + 15, 123), 5)
        d.rectangle((i, 129, i + 1, 159), 3)
    d.line((0, 130, 255, 130), 6)
    d.line((0, 146, 255, 146), 3)
    d.rectangle((0, 160, 255, 179), 3)
    d.line((0, 160, 255, 160), 6)
    for x in range(1, 256, 16):
        d.line((x, 172, x + 8, 172), 5)
    card(d, 8, 181, 240, 15, 3, 4)
    txt(d, 128, 200, "A OLLIE   X FLIP   Y GRIND", 7, center=True)
    txt(d, 128, 211, "LEFT BRAKE  RIGHT PUSH  B EXIT", 6, center=True)
    for x in (8, 24):
        icon(
            d, x * 8, 152, "...99... ...99... ..aaaa.. ..1111.. .aaaaaa. .111111. aaaaaaaa 33333333"
        )
    for x in (113, 150):
        d.rectangle((x, 145, x + 2, 159), 2)
    d.rectangle((109, 144, 155, 146), 3)
    d.line((109, 144, 155, 144), 9)
    extras = []
    # Composite just the occupied 3x3 tiles against the strip at build
    # time. Repeated pier details share tiles. No opaque patch follows
    # the skater or erases a cone as it approaches.
    poses = [(0, 0), (1, 0), (4, 2), (5, 0)] + [(state, h) for state in (2, 3) for h in range(1, 5)]
    for state, h in poses:
        for pos in range(64):
            dx = (pos & 1) * 4
            sx, sy = min(pos // 2, 29) * 8, (17 - h) * 8
            s = im.crop((sx, sy, sx + 24, sy + 24))
            a = ImageDraw.Draw(s)

            def put(x, y, data):
                icon(a, x + dx, y, data)

            crouch = state in (1, 3, 4, 5)
            y = 3 if crouch else 0
            if state == 5:
                put(
                    1,
                    12,
                    "....77...cc... .99a7777aaa... aaa.7777aaf... ....77a....... ..3333a.3333..",
                )
                put(4, 20, "99999999999 .f......f..")
            else:
                put(5, y, "..cccc.. .ccccccc fffaaff. .faafaa. ..aaaaa. ...aaa..")
                put(4, y + 6, "..7777.. .777777. a777777a a.7777.a a.8888.a ..eeee..")
                if crouch:
                    put(2, 14, "..33333333. .33....3333 .333.....33 ...33...33. ...11...111")
                else:
                    put(5, 12, "333333 33..33 33..33 33..33 33..33 33..33 33..33 11..11")
                if state == 3:
                    put(3, 20, "...f..f.. .eeeeeeee ...ffff..")
                else:
                    put(1, 20, "9............9 .999999999999. ..ff......ff..")
                if state == 4:
                    put(0, 21, "1.9. .9.. 9.1.")
            for j in range(3):
                for i in range(3):
                    piece = s.crop((8 * i, 8 * j, 8 * i + 8, 8 * j + 8))
                    pixels = list(piece.getdata())
                    extras.append([pixels[row : row + 8] for row in range(0, 64, 8)])
    data, ids = pack(im, extras)
    SKATER_TILES[:] = ids
    return data


def room(im, d):
    skyline(d, 0, 34)
    card(d, 10, 5, 165, 24, 2, 4)
    txt(d, 17, 10, "ROOM STUDIO", 1, 2)
    txt(d, 128, 42, "UP DOWN FINISHES  /  L R VIEW", 7, center=True)
    for i, label in enumerate(("CLASSIC", "WARM OAK", "COOL TEAL", "BRIGHT BIRCH")):
        x, y = 18, 56 + 24 * i
        card(d, x, y, 218, 22, 3, 4)
        txt(d, x + 20, y + 7, label)
        for k, color in enumerate(((10, 11, 6), (10, 9, 3), (8, 7, 6), (9, 1, 10))[i]):
            u = x + 151 + 18 * k
            d.rectangle((u, y + 4, u + 13, y + 17), color, 2)
            d.line((u + 1, y + 5, u + 12, y + 5), 1)
            d.line((u + 1, y + 12, u + 12, y + 12), 2)
    txt(d, 21, 160, "VIEW", 6)
    txt(d, 103, 160, "CURRENT", 6)
    txt(d, 128, 177, "A APPLY     Y APPLY AND FURNISH", 9, center=True)
    txt(d, 128, 192, "IN BUILD MODE USE X TO SWAP", 6, center=True)
    txt(d, 128, 204, "A PLACE   B CANCEL FURNITURE", 7, center=True)
    txt(d, 128, 216, "B BACK", 1, center=True)


def help_page(im, d):
    card(d, 7, 5, 242, 58, 3, 4)
    txt(d, 19, 11, "CONTROLS", 9, 2)
    txt(d, 19, 31, "PAUSE   Y MY SIM   X ROOM AT HOME", 1)
    txt(d, 19, 42, "MY SIM  L R TABS   UP DOWN PICK", 1)
    txt(d, 19, 53, "SKATE   A JUMP   X FLIP   Y GRIND", 7)
    txt(d, 128, 212, "B BACK", 7, center=True)
    buf = bytearray(pack(im)[0])
    lines = (
        "LIFE / HOME",
        "D-PAD MOVE / A USE OBJECT",
        "X ROTATE / START PAUSE",
        "EAT SLEEP WASH / CHECK NEEDS",
        "SAVE GAME IN PAUSE MENU",
        "",
        "NEIGHBORHOOD / ATLAS",
        "UP DOWN LOT / A VISIT",
        "R ZOOM / L OUT / B BACK",
        "SEL D-PAD PAN / SEL RECENTER",
        "X VENUES / SEL&X MOVE 10J",
        "Y OPEN LAND EDITOR",
        "",
        "BUILD / LAND EDITOR",
        "L R BRUSH / A PAINT BUILD",
        "SEL D-PAD SIZE / SEL&A FIND",
        "SEL&X GROW BLANK / X VISIT",
    )
    for i, s in enumerate(lines, 9):
        buf[i * 64 + 4 : i * 64 + 60] = words(s, 28, 7 if i in (9, 15, 22) else 6)
    return bytes(buf)
