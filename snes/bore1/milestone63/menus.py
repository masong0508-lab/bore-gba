"""Handheld campaign shelf and controller-native pause and life pages."""

from art import *

# Each silhouette is a 9 x 9 tile, drawn at two sizes like the GBA shelf.
icons = [
    "...###... ..#####.. .#######. ###...### .##.#.##. .##...##. .#######. .##...##. .##...##.",
    "...###... ..#####.. .##.#.##. ##.#.#.## ##.....## ######### .#######. ..#####.. ...###...",
    "###.#.### ######### .#######. .#######. .##...##. .##...##. .#######. .###.###. .###.###.",
    "..#####.. .#######. ######### ###.#.### ######### .#######. ..#.#.#.. ..#.#.#.. .#######.",
    "....#.... ...###... ..#####.. .#######. ######### ...###... ...###... ..##.##.. ..##.##..",
    "..####... .######.. .#######. ..######. ...#####. ...####.. ...####.. ...####.. ...####..",
    "######### .#######. ..#####.. ...###... ....#.... ...###... ..#####.. .#######. #########",
    "....#.... ...###... ...#.#... ...###... ..#####.. ..#####.. .#######. ##.###.## ...#.#...",
]
campaigns = [
    ("BORE", "A VOXEL LIFE SIM", "Move in and make a home of your own.", 11, "#3688df"),
    ("BOREAGOTCHI!", "THE HANDHELD", "Keep a tiny friend fed and happy.", 8, "#e45799"),
    ("LAND BOREFORE TIME", "THE KINGDOM", "Build a life in the old kingdom.", 6, "#55b73d"),
    ("BOREZIES!", "THE HORDE", "Hold your ground against the horde.", 4, "#85b848"),
    ("WORLD WAR BORE", "THE FRONT", "Make your way through the campaign.", 6, "#c19b40"),
    ("BORTUA FIGHTER", "THE ARCADE", "Take on the next challenger.", 4, "#ee6b35"),
    ("BOREPILOGUE", "LEGACY", "See what the next generation inherits.", 15, "#bf85d8"),
    ("BORE-OUT MAN!", "A SPACE ODDITY", "Burnt out at a desk job. Next stop, space.", 4, "#599dff"),
]


def stamp(d, pattern, x, y, c, z=2):
    for v, row in enumerate(pattern.split()):
        for u, ch in enumerate(row):
            if ch == "#":
                fill(d, x + z * u, y + z * v, z, z, c)


def shelf(d, i):
    name, sub, desc, count, accent = campaigns[i]
    fill(d, 2, 4, 252, 216, D, A)
    fill(d, 4, 6, 248, 52, "#080e29")
    for j in range(32):
        x = 6 + (j * 79) % 242
        y = 8 + (j * j * 3 + 11 * j) % 49
        d.point((x, y), S)
    d.ellipse((175, 35, 262, 114), fill="#1842b5", outline=A, width=2)
    fill(d, 3, 58, 250, 60, D)
    fill(d, 4, 57, 248, 1, A)
    text(d, 245, 10, "EXPANSION PACKS", G, spacing=1, right=True)
    text(d, 10, 24, name, W, True)
    text(d, 11, 41, sub, A, spacing=1)
    for j, (_, _, _, _, c) in enumerate(campaigns):
        x = 8 + 30 * j
        y = 64 if i == j else 68
        col = bytes.fromhex(c[1:])
        for k in range(5):
            fill(d, x, y + 6 * k, 28, 6, tuple(v * (4 + k) // 10 for v in col))
        fill(d, x, y + 28, 28, 13, K)
        d.rectangle(
            (x, y, x + 27, y + (43 if i == j else 40)),
            outline=G if i == j else c,
            width=2 if i == j else 1,
        )
        stamp(d, icons[j], x + 5, y + 6, W if i == j else tuple(col))
        text(d, x + 14, y + 31, str(j) if j else "B", G if i == j else S, center=True)
    fill(d, 9, 114, 238, 77, "#10316b", A)
    stamp(d, icons[i], 16, 128, accent, 4)
    text(d, 59, 121, sub, G)
    text(d, 59, 137, str(count) + " MISSIONS", A)
    words = desc.split()
    lines = [""]
    for w in words:
        if len(lines[-1]) + len(w) > 29:
            lines.append("")
        lines[-1] = (lines[-1] + " " + w).strip()
    for j, s in enumerate(lines):
        text(d, 59, 153 + 8 * j, s, W)
    for x, w, s in [(8, 54, "A OPEN"), (66, 119, "LEFT RIGHT PICK"), (189, 57, "B BACK")]:
        grad(d, x, 197, w, 16, 2, rgb(9, 20, 30), rgb(4, 11, 22))
        text(d, x + w // 2, 202, s, W, center=True)


def pause(d, i):
    # The first seven positions preserve the original up/down action order.
    box(d, 4, 4, 248, 216, "PAUSED")
    text(d, 242, 11, "Y  MY SIM    X  ROOM", W, right=True)
    tiles = [
        (
            "RESUME",
            "BACK TO YOUR LIFE",
            "..#...... ..##..... ..####... ..######. ..####### ..######. ..####... ..##..... ..#......",
            M,
        ),
        (
            "SAVE",
            "SAVE YOUR LIFE AND HOUSE",
            "########. ##....### ##....### ######### #.......# #.#####.# #.#####.# #.#####.# #########",
            W,
        ),
        (
            "BUILD",
            "MOVE FURNITURE IN YOUR HOME",
            "....#.... ...###... ..#####.. .#######. ######### .#######. .##...##. .##...##. .##...##.",
            G,
        ),
        (
            "STORY",
            "STORIES AND EXPANSIONS",
            "########. #......#. #.####.#. #......#. #.####.#. #......#. #.####.#. #......#. ########.",
            "#ff9284",
        ),
        (
            "OPTIONS",
            "SOUND AND PLAY SETTINGS",
            "...###... .#######. ######### ###...### ###...### ###...### ######### .#######. ...###...",
            A,
        ),
        (
            "TOUKEBOX",
            "LISTEN TO YOUR SONGS",
            "..####### ..#.....# ..#.....# ..#.....# ..#.....# ###...### ###...### ##....##.",
            M,
        ),
        (
            "MAIN MENU",
            "RETURN TO THE MAIN MENU",
            "#####.... #...#.#.. #...#..#. #.####### #...#..#. #...#.#.. #...#.... #####....",
            "#ff7663",
        ),
        (
            "MY SIM",
            "CAREER  SKILLS  PEOPLE  MORE",
            "....#.... ...###... ...###... ######### .#######. ..#####.. ..#####.. .###.###. .##...##.",
            G,
        ),
        (
            "ROOM",
            "FINISHES AND FURNITURE",
            "######### #.......# #.#...#.# #.#####.# #.#####.# #.......# .#######. .#.....#.",
            M,
        ),
    ]
    for j, (label, _, art, color) in enumerate(tiles):
        x = 9 + (j // 3) * 80
        y = 28 + (j % 3) * 42
        sel = i == j
        fill(d, x, y, 78, 40, F if sel else "#39529c", G if sel else "#6384cd")
        stamp(d, art, x + 30, y + 5, color if sel else "#94adce")
        text(d, x + 39, y + 29, label, W if sel else S, center=True, spacing=1)
    fill(d, 9, 156, 238, 1, A)
    text(d, 12, 164, tiles[i][0], G, spacing=1)
    text(d, 12, 177, tiles[i][1], W, spacing=1)
    text(d, 12, 203, "D-PAD  PICK     A  OK     B  BACK", S, spacing=1)


def life(d, n):
    fill(d, 2, 3, 252, 218, D, A)
    grad(d, 4, 5, 248, 18, 0, rgb(7, 16, 28), rgb(3, 9, 18))
    text(d, 10, 11, "HOUSEHOLD" if n == 22 else "MY SIM", W, spacing=1)
    text(d, 245, 11, "L R  ROUTINE   B  BACK" if n == 22 else "L R  TABS   B  BACK", S, right=True)
    for j, s in enumerate(["SIM", "JOB", "SKILLS", "SKATE", "PEOPLE"]):
        x = 6 + 49 * j
        sel = n == 18 + j
        fill(d, x, 27, 47, 16, F if sel else D, G if sel else A)
        if not sel:
            grad(d, x + 1, 28, 45, 14, 2, rgb(6, 15, 25), rgb(3, 9, 17))
        text(d, x + 23, 32, s, W if sel else S, center=True)
    fill(d, 6, 47, 244, 162, D, A)
    grad(d, 7, 48, 242, 158, 0, rgb(3, 9, 19), rgb(1, 4, 10))
    fill(d, 8, 186, 240, 1, A)
    if n == 18:
        text(d, 14, 52, "YOU", G)
        text(d, 241, 52, "NEEDS", M, right=True)
        # The little mood square from the GBA HUD.
        fill(d, 17, 70, 31, 31, "#ffce84", N)
        for x in (23, 35):
            d.arc((x, 78, x + 7, 83), 180, 360, fill=N, width=1)
        d.arc((23, 80, 42, 94), 20, 160, fill=N, width=2)
        fill(d, 18, 103, 29, 4, M)
        for y, l, r in zip(
            (65, 81, 89, 105), ("FOOD", "REST", "WASH", "FUN"), ("DAY", "JENES", "BOND", "FAMILY")
        ):
            text(d, 56, y, l)
            text(d, 168, y, r, S)
        fill(d, 14, 118, 226, 1, A)
        for j, (l, r) in enumerate(
            [
                ("A   CALL A FRIEND", "1 REST"),
                ("Y   INVITE HOME", "3 BOND"),
                ("X   HOUSEMATES", "CARE AND CHAT"),
            ]
        ):
            text(d, 19, 125 + j * 12, l)
            text(d, 230, 125 + j * 12, r, M, right=True)
        text(d, 19, 169, "ARRESTS", S)
        text(d, 115, 169, "DAYS SERVED", S)
    if n == 19:
        text(d, 16, 62, "UP DOWN   CHANGE CAREER", W, spacing=1)
        for j, k in enumerate(("SKILL", "SHIFTS", "RANK", "PAY")):
            text(d, 22, 97 + j * 16, k, S)
        for j, k in enumerate(("TODAY", "NEED XP", "REST")):
            text(d, 133, 113 + j * 16, k, S)
        text(d, 22, 160, "A  APPLY OR WORK AT HOME", W)
        text(d, 22, 173, "X  PICK BRANCH AT RANK 3", M)
    if n == 20:
        text(d, 20, 53, "LIFE SKILLS", G)
        text(d, 191, 53, "XP   LV", G, spacing=1)
        for j, s in enumerate(
            [
                "COOKING",
                "LOGIC",
                "BODY",
                "CHARISMA",
                "CREATIVITY",
                "GRINDING",
                "AIR TRICKS",
                "BALANCE",
            ]
        ):
            text(d, 27, 65 + j * 16, s)
        fill(d, 13, 139, 226, 1, A)
    if n == 21:
        text(d, 19, 64, "BOARDWALK JAM", G, True)
        text(d, 20, 97, "BEST")
        text(d, 138, 97, "TEAM GOAL  12", M)
        for j, s in enumerate(
            (
                "RIGHT  PUSH     LEFT  BRAKE",
                "A  OLLIE    X  FLIP IN AIR",
                "Y  HOLD AS YOU LAND ON RAIL",
                "CLEAR THE CONES AND LINK TRICKS",
                "A  START RUN    1 REST",
            )
        ):
            text(d, 20, 113 + j * 14, s, M if j == 4 else W)
    if n == 22:
        text(d, 19, 65, "MEMBER", G)
        text(d, 134, 65, "OF", G)
        text(d, 181, 65, "JENES", G)
        for j, k in enumerate(("FOOD", "REST", "WASH", "FUN", "FRIENDSHIP")):
            text(d, 22, 81 + 8 * j, k)
        text(d, 21, 162, "A  CHAT    X  MEAL    Y  HANG OUT", W)
        text(d, 21, 174, "UP DOWN  PICK     L R  ROUTINE", M)
    mid(d, 212, "X  PEOPLE FROM SIM     B  BACK" if n != 22 else "SAVE GAME FROM PAUSE", S)


def page(n, i):
    im = Image.new("RGB", (256, 224), N)
    d = ImageDraw.Draw(im)
    if n == 1:
        title(im, d)
    if n == 2:
        town(im, d, i)
    if n in (3, 4, 13):
        players(d, n, i)
    if n == 5:
        creator(im, d, i)
    if n == 8:
        shelf(d, i)
    if n == 10:
        pause(d, i)
    if n == 9:
        grad(d, 2, 11, 252, 205, 11, rgb(23, 29, 31), rgb(13, 22, 31))
        im.paste(small, (93, 1), small)
        text(d, 13, 30, "How to Play", K, spacing=1)
        pill(d, 9, 43, 78, 16, True, "START  Y  SIM")
        pill(d, 89, 43, 78, 16, False, "X  ROOM")
        pill(d, 169, 43, 78, 16, False, "L R  TABS")
        fill(d, 8, 66, 240, 145, D, B)
        mid(d, 215, "B  BACK")
    if n == 11:
        box(d, 26, 52, 204, 116, "RETURN TO MAIN MENU?")
        for j, s in enumerate(["SAVE AND EXIT", "EXIT WITHOUT SAVING", "BACK"]):
            choice(d, 31, 77 + j * 19, 194, i, j, s)
        text(d, 35, 146, "A  OK       B  BACK", S)
    if n == 12:
        box(d, 8, 18, 240, 185, "STORY MODE")
        for j, s in enumerate(("NEW PLAYER", "BACK")):
            choice(d, 14, 68 + j * 16, 228, i, j, s)
        text(d, 17, 102, "CAMPAIGN", G)
        text(d, 17, 126, "GOALS", G)
        text(d, 17, 164, "STARTS A NEW LIFE", M)
        text(d, 17, 181, "YOUR SAVE IS KEPT UNTIL YOU SAVE", W)
    if 18 <= n <= 22:
        life(d, n)
    if n == 24:
        box(d, 5, 5, 246, 214, "ROOM STUDIO")
        text(d, 12, 35, "UP DOWN  FINISH     L R  ROTATE", S)
        for j, (s, col) in enumerate(
            zip(
                ["CLASSIC", "WARM OAK", "COOL TEAL", "BRIGHT BIRCH"],
                ["#b57652", "#ffac52", "#39adc6", "#e7ce9c"],
            )
        ):
            y = 51 + j * 24
            fill(d, 15, y, 226, 20, D, A)
            text(d, 41, y + 6, s)
            fill(d, 181, y + 3, 48, 14, col, K)
            for x in (191, 201, 211, 221):
                fill(d, x, y + 4, 1, 12, N)
        text(d, 18, 161, "VIEW")
        text(d, 98, 161, "CURRENT", S)
        mid(d, 179, "A APPLY    Y APPLY AND FURNISH", G)
        mid(d, 193, "X SWAP ITEM   A PLACE   B CANCEL")
        mid(d, 206, "B BACK", S)
    return im
