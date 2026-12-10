"""The Land Borefore Time, for the 9 December GBA release.

The engine and the save code live below the slots. Only the 16 XMs records,
their new exTell pages and the kingdom's own hardware graphics change here.
Addresses below are *relative to EP6*, from the exact release's kingart.h
arrays and the xmKing table. The slot digest pins their layouts.
"""
import hashlib
import struct

START = 0x1AA0000
SIZE = 0xC0000
ADDRESS = 0x08000000 + START
DIGEST = "3ce8db41411a751e74fad2518620bca1f40d493c9f2b26af38d4cac9278abe7c"
MISSIONS = 0x3610
STRIDE = 404
STORIES = 0x10000
TILES = 0x10
BG = 0x4F50
CURSOR = 0xEF0C
OBJ = 0xF08C
GIANTS = (0x796C, 0x556C, 0xC17C, 0x9D7C)

# In shelf order. The two help lines scroll on the shelf and on GOALS.
# The last two strings are the incoming and outgoing chapter cards. Both
# are accessible to returning players with SELECT on a completed mission.
CHAPTERS = [
    ("BIG FEET, SMALL FIELD",
     "Open KINGDOM MODE. A new realm starts with a storehouse and two hut sites. Let the haulers finish them.",
     "Pick ROAD with L or R. Hold A on fresh grass and walk to extend the six starting road cells. Save and return to life.",
     "A tiny person in one blue boot raps on your ankle. 'Pip. Surveyor. You are standing in our new town.' You lift a foot. Four Nubbins peer into the print. Pip draws a street down the middle.",
     "Pip reads out eight names at supper. The ninth place is a thimble on its side. 'For my sister Kit. She lives across the water.'"),
    ("TIMBER!",
     "Build a woodcutter near trees and a sawmill by the road. Each plank costs two wood.",
     "Short on timber? Select HAND and tap A on a tree. Wait for ten planks before spending them on houses.",
     "A letter from Kit arrives folded into a boat. She wants a way home. Pip draws a ferry on the back, then hands you the plans. They look like a speck of pepper.",
     "You present a single plank. Pip calls it a pier. The sawyer puts a bench on it and calls it a day."),
    ("A ROCK AND A HARD PLACE",
     "Place a quarry beside rock. Reach 20 raw stone before the mason starts cutting it. HAND and A on rocks helps.",
     "A mason needs three planks to build. If the quarry runs dry, choose MOVE and put it near fresh rock and a road.",
     "The new pier stands up beautifully until the tide comes in. By lunch it is a raft. By tea it is a rumour. 'Perhaps,' says Pip, 'we should weigh it down.'",
     "The mason cuts a square block, ties it to the pier and stands back. The pier stays put. Everyone cheers, including the ducks."),
    ("FLUFF",
     "Look for flowers. Build a sheep pen beside the meadow and leave some flowers for the sheep.",
     "Reach ten wool before you build the weaver. The pen keeps grazing the same meadow. Two wool make one cloth.",
     "Pip orders a sail. The sheep take a vote. Three approve, two eat the ballot and one follows you home. The weaver has agreed to work on credit.",
     "The sail goes up. On it, in red thread, is an excellent portrait of the sheep who followed you home."),
    ("SHINY THINGS",
     "Set a MINE near bright crystals. The CUTTER costs three cut stone and makes one polished crystal from two raw ones.",
     "Move the mine when deposits run out. HAND can gather crystal too. Keep your polished stock for the castle.",
     "Fog hides the far bank. Kit sends a note asking you to light the pier at night. There is a small damp drawing of a boat going round and round.",
     "Pip mounts the crystals in a lamp. A flash comes back from the far bank. Then two. Then a very long one that means Kit is hungry."),
    ("RULES OF THE ROAD",
     "Run roads along the sides of workshops and storehouses. Diagonal corners leave haulers stranded.",
     "Complete 20 deliveries in one visit. START opens GOALS for advice or the speed setting to hurry a busy route.",
     "The first cargo is a pie. It goes past the same window six times. On the seventh pass, the baker takes it back and cuts himself a slice.",
     "Twenty loads arrive. The baker counts nineteen. Pip takes the last crate off his own head and amends the tally."),
    ("TOO MANY MOUTHS",
     "Houses cost three planks and hold eight. A hut holds four. Each home with room takes in one new Nubbin a day.",
     "Use NUBBIN and tap A at an empty workshop. Some folk must stay free to carry supplies. Build more homes if needed.",
     "Six people apply for the job of testing the ferry beds. There is one bed. A very polite queue forms outside the bedroom.",
     "Pip finishes the housing list. You offer your spare sock. Someone has already moved in."),
    ("THE FAR BANK",
     "Prepare a ferry landing on dry ground. Keep four cut stone ready, finish two storehouses and reach 16 buildings.",
     "The mason cuts two stone into one block. Keep both depots on the road network. Stay on land for this job.",
     "The current is too strong for your boots. Pip measures the bank with a bit of string. 'Good news. We only have to build our half of the landing. Kit has done hers.'",
     "The first ferry bumps the landing. Kit steps off carrying a parcel. Inside is a blue boot. 'You left this at my house,' she says."),
    ("FOUNDATIONS",
     "Choose a permanent castle site beside a road. Its foundation takes six planks followed by six cut stone.",
     "For the walls, send eight more cut stone and four planks. Stand on the castle to see which load is due.",
     "The siblings want a place where every family can meet. Pip draws four walls. Kit draws a very large door. You put a finger by it. She makes it larger.",
     "The walls stand. The door is just wide enough for you to shake hands with the entire council at once."),
    ("A CROWN, PROPERLY",
     "The towers use six cut stone and four polished crystals. The throne room needs six polished crystals and six cloth.",
     "Keep the castle supplied through both stages. Grow the settlement to 25. The royal years begin after the crown.",
     "The council finds a bottle cap in the mud. It fits Kit. Pip promptly puts her in charge of the most pressing matter in the realm. 'Where do we keep the spare chairs?'",
     "Kit puts on the cap. Her first royal decree is that nobody has to stand through her speeches. The second is that this one is over."),
    ("ROYAL TASTES",
     "Put a well and tavern within eight cells of workshops. Each kind speeds production. Two wells offer no extra boost.",
     "A well costs four stone and a tavern six planks. Leave enough beds for 40 Nubbins.",
     "The royal tasting panel has spent a week investigating the water. Its verdict is that there should be some. The tavern keeper nods vigorously.",
     "The pump coughs twice and fills a glass. The tavern keeper names the drink after you. It comes in a bucket."),
    ("THE LONG WAY ROUND",
     "Connect 60 road cells on land and weave 12 cloth for ferry sails. Keep wool flowing to a staffed weaver.",
     "Get 100 deliveries in one visit. Run several workshops at once. Leaving and reopening starts the load count over.",
     "The ferry brings all of Kit's cousins at once. They pile their luggage on the quay. You can see a little hat travelling slowly underneath it.",
     "The last crate reaches the storehouse. The hat turns out to be Pip. He would like his entire week off now, please."),
    ("A PROPER TOWN",
     "Get 30 buildings finished and 80 Nubbins settled. Only finished buildings count. START and GOALS shows stalled jobs.",
     "Provide ten workplaces. Each staffed gatherer or processor counts once. Stores and houses do not employ workers.",
     "With Pip on holiday, the sign painter guesses the town limits. His new sign reads WELCOME TO TOWM. Nobody spots the error until the paint dries.",
     "Pip comes back by the east road. He adds a stroke, sighs, and orders a new sign. The old one sells out as a souvenir."),
    ("THE FULL LARDER",
     "Pause new builds. For 60 planks, 40 cut stone and 20 cloth from scratch, process 120 wood, 80 stone and 40 wool.",
     "Check the stock with SELECT twice. Save trading until the task ticks. HAND and A near the wagon opens sales.",
     "Winter has a way of making the storeroom look smaller. Kit asks you to count the shelves. Halfway through, one of them bleats.",
     "The winter stores are in. The sheep has been promoted to keeper of the wool. She sleeps on the job."),
    ("STANDING ROOM ONLY",
     "Open a second tavern near another group of workshops. Spread the benefit across town.",
     "Twelve houses meet the building goal. For 150 residents, aim for 19 full houses if you have no huts.",
     "The old tavern is so full that the band has to play outside. The conductor is up a tree and the drummer is borrowing your knee.",
     "Both taverns open their windows. The two halves of the band play together for the first time. You have never heard anything so loud."),
    ("A REALM THAT NEVER ENDS",
     "Plan around the 64 building limit. With four founders, 37 full houses can bring the population to 300.",
     "Finish 50 buildings in total and staff 12 workplaces. Save the realm and return to life to collect your reward.",
     "Pip brings the first map back to the square. One muddy footprint, one crooked street. 'Could you put your foot there again?' he asks.",
     "Three hundred Nubbins trace the old outline in lanterns. From up here you can still see that first street. Kit sets a thimble beside the pier. This time, it is for you."),
]


def _require(ok, message):
    if not ok:
        raise ValueError("EP6 " + message)


def _fit(text, width):
    raw = text.encode("ascii")
    _require(0 < len(raw) < width, "text field overflow " + text)
    return raw.ljust(width, b"\0")


def _page_rows(text):
    # main.c tw(..., 1) and expand.h exWrap. Pin the small font advances
    # of the ASCII characters used here so the updater works without assets.
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!+-.,:;'?/()=>%abcdefghijklmnopqrstuvwxyz"
    widths = (6,5,5,6,5,5,6,6,3,4,6,5,6,6,6,5,6,5,5,5,5,6,7,5,
              5,5,5,5,5,5,5,5,5,5,5,5,3,5,3,3,3,3,3,3,4,3,3,3,
              5,4,7,4,4,4,4,4,4,4,4,2,3,4,3,6,4,4,4,4,4,4,4,4,
              4,6,4,4,4)
    advance = dict(zip(chars, widths))
    advance[' '] = 3
    line, rows = '', 1
    for word in text.split():
        candidate = (line + ' ' + word).strip()
        if sum(advance[c] for c in candidate[:54]) > 204:
            rows += 1
            line = word
        else:
            _require(len(candidate) <= 54, "exWrap staging buffer " + candidate)
            line = candidate
    _require(rows <= 8, "story height")
    return rows


def _campaign(data):
    pos = STORIES
    heights = []
    _require(len(CHAPTERS) == 16, "mission count")
    for index, (name, line1, line2, intro, ending) in enumerate(CHAPTERS):
        at = MISSIONS + index * STRIDE
        _require(data[at:at + 28] == _fit(name, 28), "mission order")
        data[at + 28:at + 268] = _fit(line1, 120) + _fit(line2, 120)
        _require(data[at + 396:at + 404] == bytes(8), "mission already has a story")
        for pointer, page in ((at + 396, intro), (at + 400, ending)):
            # GBA small caps keep complete words inside exWrap’s 54-byte candidate.
            page = page.upper()
            heights.append(_page_rows(page))
            encoded = page.encode("ascii") + b"\0"
            end = pos + len(encoded)
            _require(end < SIZE - 4 and data[pos:end] == b"\xff" * len(encoded), "story space")
            data[pos:end] = encoded
            struct.pack_into("<I", data, pointer, ADDRESS + pos)
            pos = (end + 3) & ~3

    # The giant cannot stand on open water (kgcWalk), but ROAD acts only
    # under its feet (kpRun). Use cut stone for the landing, then
    # cloth for sails. Retain original counts, tasks and saved task bits.
    for index, task, amount, good, label in ((7, 0, 4, 5, "CUT STONE"), (11, 1, 12, 6, "CLOTH")):
        at = MISSIONS + index * STRIDE + 272 + task * 40
        _require(struct.unpack_from("<BB2xI", data, at) == (108, 0, amount), "bridge task")
        data[at:at + 2] = bytes((104, good))  # QK_KGOOD, G_CUT or G_CLOTH
        data[at + 8:at + 39] = _fit("HAVE %d %s" % (amount, label), 31)
    return heights


def _pixel(data, base, stride, x, y, color=None):
    """4bpp tile-major pixel, stride in tiles. GBA index 0 is transparent."""
    offset = base + ((y // 8) * stride + x // 8) * 32 + (y & 7) * 4 + (x & 7) // 2
    shift = 4 * (x & 1)
    if color is not None:
        _require(0 <= color <= 15, "palette index")
        data[offset] = (data[offset] & ~(15 << shift)) | color << shift
    return (data[offset] >> shift) & 15


def _color(data, table, bank, index, r, g, b):
    struct.pack_into('<H', data, table + 32 * bank + index * 2, r | g << 5 | b << 10)


def _map(data):
    # A flower cluster with bright petals in each meadow tile. Ordinary grass
    # has only individual flecks. Use shape as well as hue through all seasons.
    for tile in range(8):
        base = TILES + (8 + tile) * 32
        cx, cy = 2 + tile * 3 % 4, 2 + tile * 5 % 3
        petal = (11, 13, 11, 12)[tile % 4]
        for y in range(8):
            for x in range(8):
                ink = _pixel(data, base, 1, x, y)
                if ink in (11, 12, 13):
                    _pixel(data, base, 1, x, y, 4)
        for dx, dy, ink in [(0, 3, 1), (-1, 2, 5), (0, 2, 2), (1, 2, 14),
                            (0, -1, petal), (-1, 0, petal), (1, 0, petal),
                            (0, 1, petal), (0, 0, 12 if petal != 12 else 13)]:
            _pixel(data, base, 1, cx + dx, cy + dy, ink)
    # Stepped pavers follow the old road silhouette. Preserve all 4 quarters,
    # both random variants and the edges selected by the adjacency masks.
    for t in range(32):
        base = TILES + (88 + t) * 32
        for y in range(8):
            for x in range(8):
                if _pixel(data, base, 1, x, y) not in (9, 10):
                    continue
                seam = (x + 2 * (y // 4) + (t & 1)) % 4
                ink = 8 if not seam or y % 4 == 3 else 10 if y % 4 == 0 or seam == 1 else 9
                _pixel(data, base, 1, x, y, ink)
    for color, red, green, blue in ((8, 12, 7, 5), (9, 22, 15, 9), (10, 29, 23, 14)):
        _color(data, BG, 0, color, red, green, blue)
    # Give mineral deposits a different silhouette and purple facets so they
    # stand apart from turquoise surf. The two crystal colors are bank 1 only.
    for t, x, y in ((44, 3, 3), (48, 12, 4)):
        for dx, dy, color in ((0, -2, 13), (0, 2, 13), (0, 0, 14), (-1, 0, 14),
                              (1, 0, 14), (0, -1, 14), (0, 1, 14)):
            _pixel(data, TILES + 32 * t, 2, x + dx, y + dy, color)
    _color(data, BG, 1, 12, 12, 5, 24)
    _color(data, BG, 1, 13, 26, 15, 31)
    _color(data, BG, 10, 13, 12, 5, 24)
    _color(data, BG, 10, 14, 26, 15, 31)
    _color(data, BG, 7, 13, 12, 5, 24)
    _color(data, BG, 7, 14, 26, 15, 31)
    _color(data, OBJ, 5, 7, 12, 5, 24)
    _color(data, OBJ, 5, 8, 26, 15, 31)

    # Makers' signs on the top left of finished workplaces. Read the same
    # icon as the haulers carry, mapping it to each building's own palette.
    # Tile, good, icon-to-building remap. 0 is BG transparency, so 11 is ink.
    signs = (
        (176, 0, {2: 5, 3: 15}),              # timber
        (192, 1, {4: 5, 5: 13, 6: 15}),       # stone
        (256, 2, {6: 14, 9: 13, 15: 15}),       # wool
        (272, 3, {7: 13, 8: 14, 15: 15}),     # crystal
        (208, 4, {3: 6, 10: 14}),             # planks
        (224, 5, {4: 5, 6: 6, 15: 15}),       # cut stone
        (288, 6, {11: 7, 12: 13, 15: 15}),    # cloth
        (304, 7, {7: 13, 8: 14, 15: 15}),     # polished crystal
    )
    for tile, good, shades in signs:
        for y in range(8):
            for x in range(8):
                ink = _pixel(data, 0xE57C + good * 32, 1, x, y)
                if ink:
                    _pixel(data, TILES + tile * 32, 1, x, y, 11 if ink == 1 else shades[ink])

    # The untinted target stays clear over the day/night and winter palettes.
    # Keep the inner 10x10 clear so tiny goods and roads remain visible.
    _color(data, OBJ, 7, 14, 2, 1, 7)
    _color(data, OBJ, 7, 15, 31, 25, 1)
    _color(data, OBJ, 7, 13, 31, 31, 31)
    for y in range(16):
        for x in range(16):
            u, v = sorted((min(x, 15 - x), min(y, 15 - y)))
            color = 0
            if v < 6 and u < 3:
                if u == 1 and v < 5:
                    color = 13 if v <= 2 else 15
                else:
                    color = 14
            _pixel(data, CURSOR, 2, x, y, color)


def _backpacks(data):
    # Rear and side packs follow each giant's walk cycle, including the
    # one-pixel lift on the first step. White emblems identify the four roles.
    emblems = (('..#..', '.###.', '#####', '..#..', '..#..'),
               ('#.#..', '.#.#.', '..#.#', '.#.#.', '#.#..'),
               ('.#.#.', '##.##', '#####', '##.##', '.#.#.'),
               ('..##.', '.####', '..#..', '..#..', '..#..'))
    for i, start in enumerate(GIANTS):
        for frame in range(3, 9):
            base = start + frame * 1024
            top = 35 - int(frame % 3 == 1)
            if frame < 6:
                x0 = 16 - (6, 6, 8, 6)[i] - 3
                pattern = ('0111', '1887', '1877', '1777', '1dd7', '1777', '1877', '1777', '1111')
                for y, row in enumerate(pattern):
                    for x, ch in enumerate(row):
                        if ch != '0':
                            _pixel(data, base, 4, x0 + x, top + y, int(ch, 16))
            else:
                for y, row in enumerate(('011111110', '18ddddd71', '1977777a1', '1977777a1',
                                         '1977777a1', '1977777a1', '1977777a1', '1aaaaaaa1', '011111110')):
                    for x, ch in enumerate(row):
                        if ch != '0':
                            _pixel(data, base, 4, 12 + x, top + y, int(ch, 16))
                for y, row in enumerate(emblems[i]):
                    for x, ch in enumerate(row):
                        if ch == '#':
                            _pixel(data, base, 4, 14 + x, top + 2 + y, 15)


def apply(rom: bytearray):
    old = rom[START:START + SIZE]
    _require(hashlib.sha256(old).hexdigest() == DIGEST, "wrong December 9 slot")
    data = old.copy()
    heights = _campaign(data)
    _map(data)
    _backpacks(data)
    for i, (_, a, b, intro, ending) in enumerate(CHAPTERS):
        at = MISSIONS + i * STRIDE
        _require(data[at+28:at+268] == _fit(a, 120) + _fit(b, 120), "brief readback")
        _require(old[at+268:at+272] == data[at+268:at+272], "scenario or reward changed")
        for n in range(3):
            t = at + 272 + n * 40
            if (i, n) not in ((7, 0), (11, 1)):
                _require(data[t:t+40] == old[t:t+40], "unrelated task changed")
            else:
                _require(data[t:t+8] == bytes((104, 5 if i == 7 else 6, 0, 0, 4 if i == 7 else 12, 0, 0, 0)), "task readback")
        for pointer, page in zip(struct.unpack_from('<II', data, at + 396), (intro, ending)):
            pos = pointer - ADDRESS
            _require(STORIES <= pos < SIZE - 4 and pos % 4 == 0, "story pointer")
            _require(data[pos:pos+len(page)+1] == page.upper().encode("ascii") + b"\0", "story readback")
    _require(data[:16] == old[:16] and data[-4:] == old[-4:] and len(data) == SIZE, "slot shape")
    rom[START:START + SIZE] = data
    return dict(missions=16, story_pages=len(heights), max_story_lines=max(heights),
                controls="SELECT on an open mission replays its introduction. Completed entries include the ending.",
                objectives={"8": "4 cut stone for the landing", "12": "12 cloth for ferry sails"},
                art="8 workplace signs, meadow flowers, paved roads, violet crystals, high-contrast cursor and 4 giant backpacks",
                saved_task_positions_preserved=47)
