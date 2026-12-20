"""EP7 handheld update for the December 9 GBA build.

Offsets relative to XP_AT4. Keep the original 15 mission slots, their task
bits and the GO record. New code uses the original game's stack, goDot
bitmap, option-aware controls, RNG, display calls and PLAY reward/exit paths.
"""
import hashlib
from pathlib import Path
import subprocess
import tempfile
import struct

BASE = 0x09A20000
OFFSET = BASE - 0x08000000
SIZE = 0x40000
ORIGINAL = 'f4a1e6c72b1c8031a16ca1f18fd991a8884f0c467677809dec4969afde16ec2a'
STAR = 0x4000
ARROW = 0x4400
DOT = 0x02001FF8
SEED = 0x03005F18
KEY, WAIT, PRESENT, SOUND = 0x1C84, 0x1C38, 0x1CB4, 0x1CD4
LCD, ROUND, SCENE = 0x484, 0xA6C, 0x10


def _bl(pc, dest):
    n = dest - pc - 4
    assert not (n & 1) and -(1 << 22) <= n < (1 << 22)
    return struct.pack('<HH', 0xF000 | ((n >> 12) & 2047), 0xF800 | ((n >> 1) & 2047))


class _Thumb:
    """Small Thumb-1 emitter so generating the patch needs only Python."""
    def __init__(self, start):
        self.pc, self.code = start, bytearray()
        self.labels, self.fixups, self.pool = {}, [], []

    def op(self, *halfwords):
        self.code.extend(struct.pack('<' + 'H'*len(halfwords), *halfwords))
        self.pc += 2 * len(halfwords)

    def label(self, name):
        assert name not in self.labels
        self.labels[name] = self.pc

    def branch(self, name, condition=None):
        self.fixups.append((len(self.code), self.pc, name, condition))
        self.op(0)

    def call(self, dest):
        self.code.extend(_bl(self.pc, dest))
        self.pc += 4

    def literal(self, reg, value):
        self.pool.append((len(self.code), (self.pc + 4) & ~3, reg, value))
        self.op(0)

    def finish(self):
        if self.pc % 4:
            self.op(0x46C0)
        for pos, pc, name, condition in self.fixups:
            disp = (self.labels[name] - pc - 4) // 2
            if condition is None:
                assert -1024 <= disp < 1024
                op = 0xE000 | (disp & 2047)
            else:
                assert -128 <= disp < 128
                op = 0xD000 | (condition << 8) | (disp & 255)
            struct.pack_into('<H', self.code, pos, op)
        for pos, pc, reg, value in self.pool:
            disp = (self.pc - pc) // 4
            assert 0 <= disp < 256
            struct.pack_into('<H', self.code, pos, 0x4800 | (reg << 8) | disp)
            self.code.extend(struct.pack('<I', value))
            self.pc += 4
        return self.code


def _compile_handheld():
    """Place code and literals in the empty tail of the original EP7 slot."""
    src = Path(__file__).with_name('ep7_handheld.c').resolve()
    with tempfile.TemporaryDirectory() as td:
        p = Path(td)
        (p / 'pet.ld').write_text('SECTIONS { . = 0x09a30000; .code : { *(.text*) *(.rodata*) } .vars : { *(.data*) *(.bss*) *(COMMON) } ASSERT(SIZEOF(.vars)==0,"No writable globals") }')
        subprocess.run(['arm-none-eabi-gcc','-mcpu=arm7tdmi','-mthumb','-Os',
                        '-ffreestanding','-fno-builtin','-nostdlib','-fno-unwind-tables',
                        '-Wall','-Werror','-Wl,-T,pet.ld','-o','pet.elf',str(src),'-lgcc'],
                        cwd=p,check=True)
        subprocess.run(['arm-none-eabi-objcopy','-O','binary','pet.elf','pet.bin'],cwd=p,check=True)
        nm = subprocess.check_output(['arm-none-eabi-nm','pet.elf'],cwd=p,text=True)
        symbols = {name:int(addr,16)-BASE for addr,kind,name in
                   (line.split() for line in nm.splitlines() if len(line.split())==3) if kind=='T'}
        data = (p/'pet.bin').read_bytes()
        assert all(0x10000<=symbols[k]<0x10000+len(data) for k in ['shell','care_icons','extra_play'])
        return data,symbols


def _star_catch(string, extra):
    """Five falling stars. Hold LEFT/RIGHT to slide the basket underneath."""
    t = _Thumb(STAR)
    eq, ne, hi, lo = 0, 1, 8, 3
    # Enter in place of HEARTBEAT's initial keyNow(). R3 still holds the
    # menu index. For index 2, tail call the original without changing LR.
    t.op(0x2B03)                            # cmp r3,3
    t.branch('start', eq)
    t.branch('heartbeat', lo)
    t.op(0x0018)                           # mov r0,r3 (selected game)
    t.call(extra)
    t.op(0x2800)
    t.branch('quit',4)                     # negative score = cancel
    t.op(0x900A)
    t.call(0x1492)
    t.label('quit')
    t.call(0x105E)
    t.label('heartbeat')
    t.literal(2, BASE + KEY + 1)
    t.op(0x4710)                            # bx r2
    t.label('start')
    # r4=round, r5=basket left, r6=star center, r7=star top
    # locals at sp+0 = row timer, sp+4 = catches. Retain 8-byte alignment.
    t.op(0xB4F0, 0xB082, 0x2400, 0x9401)    # save r4-r7, initialize wins
    t.label('round')
    t.literal(1, SEED)
    t.literal(2, 1664525)
    t.literal(3, 1013904223)
    t.op(0x6808, 0x4350, 0x18C0, 0x6008)    # same LCG as goHeartbeat
    t.op(0x0F06, 0x3602, 0x2E0A)            # center=2+(next>>28)
    t.branch('lane', lo)
    t.op(0x360C)                            # outer lanes 2..9 and 22..29
    t.label('lane')
    t.op(0x250C, 0x2700)                    # basket starts in the middle
    t.literal(0, string('STAR CATCH  MOVE LEFT OR RIGHT'))
    t.op(0x0021, 0x9A01)
    t.call(ROUND)
    t.label('drop')
    t.op(0x2006, 0x1B00, 0x9000)            # 6..2 updates per row
    t.label('draw')
    t.literal(0, DOT)
    t.op(0x2100, 0x223C)
    t.label('clear')
    t.op(0x5081, 0x3A04)                    # goDot[15..0] = 0
    t.branch('clear', 5)                    # bpl
    # 5x5 sparkle, center at r6. y=0..9, so last drawn row is 13.
    t.op(0x00B9, 0x1809, 0x1EB3)            # r1=goDot+4*y, r3=x-2
    for row, bits in enumerate((4, 4, 31, 14, 17)):
        t.op(0x2200 | bits, 0x409A, 0x600A | (row << 6))
    # Open basket has a five-dot catch area and two rails. OR the rails
    # with the last two star rows so contact stays visible.
    t.op(0x2141, 0x40A9)                    # r1=0b1000001 << left
    for row in (12, 13):
        t.op(0x6802 | (row << 6), 0x430A, 0x6002 | (row << 6))
    t.op(0x6381, 0x213E, 0x40A9, 0x63C1)    # rails row 14, base row 15
    t.op(0x2000)
    t.call(LCD)
    t.call(PRESENT)
    t.call(WAIT)
    t.call(WAIT)
    t.call(KEY)
    t.op(0x210A, 0x4208)                    # B/START also cancel feedback
    t.branch('cancel', ne)
    t.op(0x9900, 0x3901, 0x9100)
    t.branch('steer', ne)
    t.op(0x3701, 0x2F0A)
    t.branch('score', eq)                   # judge the basket as displayed
    t.op(0x2106, 0x1B09, 0x9100)            # row timer = 6 - round
    t.label('steer')
    t.op(0x2130, 0x4008, 0x2820)
    t.branch('right', ne)
    t.op(0x2D00)
    t.branch('draw', eq)
    t.op(0x3D01)
    t.branch('draw')
    t.label('right')
    t.op(0x2810)
    t.branch('draw', ne)
    t.op(0x2D19)
    t.branch('draw', eq)
    t.op(0x3501)
    t.branch('draw')
    t.label('score')
    t.op(0x1B70, 0x3801, 0x2804)            # unsigned (star-left-1) <= 4
    t.branch('miss', hi)
    t.op(0x9801, 0x3001, 0x9001, 0x200C)
    t.call(SOUND)
    t.literal(0, string('A STAR FOR BEEP!'))
    t.branch('result')
    t.label('miss')
    t.op(0x2000)
    t.call(SOUND)
    t.literal(0, string('IT BOUNCED AWAY'))
    t.label('result')
    t.op(0x0021, 0x9A01)
    t.call(ROUND)
    t.call(PRESENT)
    t.op(0x2524)
    t.label('pause')
    t.call(WAIT)
    t.call(KEY)
    t.op(0x210A, 0x4208)
    t.branch('cancel', ne)
    t.op(0x3D01)
    t.branch('pause', ne)
    t.op(0x3401, 0x2C05)
    t.branch('end', eq)
    t.branch('round')
    t.label('end')
    t.op(0x9801, 0xB002, 0xBCF0, 0x900A)   # hand wins to stock PLAY
    t.call(0x1492)                          # body, reward and GA_PLAY
    t.label('cancel')
    t.op(0xB002, 0xBCF0)
    t.call(0x105E)                          # body and return without reward
    return t.finish()


def _arrows(scene):
    """Only the three forced looks get arrows. Neutral poses have none."""
    t = _Thumb(ARROW)
    t.op(0xB510, 0x000C)                   # push r4,lr and save look
    t.call(scene)
    t.literal(0, DOT + 6*4)
    t.op(0x2C00)
    t.branch('left', 11)                    # blt
    rows = [(2, 4, 31, 4, 2), (8, 4, 31, 4, 8)]
    for i, arrow in enumerate(rows):
        if i:
            t.label('left')
        for y, bits in enumerate(arrow):
            t.op(0x2100 | bits)
            if not i:
                t.op(0x06C9)              # left shift by 27
            t.op(0x6802 | (y << 6), 0x430A, 0x6002 | (y << 6))
        t.op(0xBD10)
    return t.finish()


# Paint on the LCD's native grid. The original renderer only recognizes '#',
# so the dashes used as sleepy eyes in the two old poses were invisible.
ART = {
    0x1D80: (  # rocking egg
        '.....##.....', '....#..#....', '...#....#...', '..#..##..#..',
        '.#..####..#.', '.#...##...#.', '.#......#.#.', '.#.##.....#.',
        '.#.##.##..#.', '..#......#..', '...######...', '............'),
    0x1DB0: (
        '............', '....##......', '...#..##....', '..#.....#...',
        '.#..##...#..', '.#.####..#..', '.#..##..#.#.', '.#........#.',
        '.#.##.##..#.', '..#......#..', '...######...', '............'),
    0x1D60: (  # baby with a curl
        '.....##....', '....#......', '..######...', '.#......#..',
        '#...#..#.#.', '#.....#..#.', '.#......#..', '..######...'),
    0x1D38: (  # child with waving paw
        '....#...#...', '...######...', '..#......#..', '.#...#..#.#.',
        '.#...#..#.#.', '.#....##..##', '###.......#.', '...######...',
        '...#...#....', '..##...##...'),
    0x1E98: (  # teen with swept quiff
        '....#..##....', '...####.#....', '..#.....###..', '.#.........#.',
        '.#...##..###.', '.#....#...##.', '.#......#..#.', '..#.......#..',
        '..#########..', '.##.#....#.##', '....#....#...', '...##....##..'),
    0x1EC8: (  # slouchy teen
        '.............', '....#####....', '...#.....##..', '..#........#.',
        '.#..###.##.#.', '.#.........#.', '.#....###..#.', '..#.......#..',
        '..#########..', '..#.#....#.#.', '....#....#...', '...##....##..'),
    0x1DF0: (  # Super Bore with crown and cape
        '......#......', '..#..###..#..', '..#########..', '..#.......#..',
        '.#...#...#.#.', '.#...#...#.#.', '.#....#.#..#.', '..#....#..#..',
        '..#########..', '.##.#.##.#.##', '#...#..#.#...',
        '###.######...', '....#....#...', '...##....##..'),
    0x1E28: (  # Slob Bore with a sloping fringe and a broad base
        '....####.....', '..##....##...', '.#...###..#..', '.#.....##..#.',
        '.#...##..###.', '.#.........#.', '.#.....###.#.', '#..........#.',
        '#.##......#.#', '#..#.....#..#', '.#.........#.',
        '..#########..', '..##.....##..', '.............'),
    0x1E60: (  # Chill Bore with pompom and striped knit cap
        '.....##......', '.....##......', '...######....', '..#.#.#..#...',
        '.##########..', '.#.........#.', '.#..###.##.#.', '.#.........#.',
        '.#....#..#.#.', '..#....##.#..', '...#######...',
        '..#.#...#.#..', '..#.#...#.#..', '.##.#...#.##.'),
}

# Briefs use the actions and actual thresholds in petui.h and gotchi.h.
BRIEFS = (
    'Open THE HANDHELD. Stay with the egg until it hatches. Pick FEED and A MEAL. A snack only fills Happy.',
    'Adopt a dog or cat. Press R beside your pet and pick PET for a dog or SCRATCH CHIN for a cat.',
    'PET builds Love. At 40, CUDDLE opens up. Try PLAY FETCH or DANGLE A STRING too. Reach 60 Love.',
    'Press R by the puddle to mop it. Use HOUSE TRAIN on your pet until the meter reaches 30%.',
    'Let your pet rest. Try TRAIN A TRICK until it learns one, then pick DO A TRICK to perform.',
    'Reach CHILD and finish any game under PLAY. In STAR CATCH, slide the basket with Left and Right.',
    'Visit the Pet Shop. Pick up a squeaky toy and book grooming there. Both purchases count.',
    'Bring home a second pet. Choose FEED by a hungry pet. A meal costs 5 simoleons.',
    'Raise Beep to TEEN. Check ATTENTION before using SCOLD. Only a false alarm earns discipline.',
    'Teach three tricks to one pet. Rest between lessons. Build Love to 90 with cuddles and treats.',
    'Talk to a neighbour, finish a handheld game and have three friends. All nine games count.',
    'Keep two pets. Play with a pet and use SCOLD on a pet. A cuddle earns back the lost Love.',
    'Choose LET IT OUT by your pet. Visit the park. Build Love to 95 with cuddles or treats.',
    'Pick FEED and A MEAL on the handheld, feed a pet, and use HOUSE TRAIN until a pet reaches 60%.',
    'Keep a pet and reach 100 Love. Raise Beep to ADULT. Super, Slob and Chill all count.',
)

# Extra story pages are appended so existing dialogue remains available.
PAGES = {
    (1, 0): "A sticker on the box says 'KEEP CLOSE FOR TEN SECONDS. FEED ONE MEAL.' Somebody drew a tiny fork on it.",
    (3, 0): "Dr. Whisk taps the chart. 'CUDDLE opens at 40 Love. Start with SCRATCH CHIN for a cat.'",
    (5, 0): "The coach hangs a sign above a cushion. 'REST BETWEEN LESSONS.' Your pet is already snoring.",
    (6, 0): "Something falls from the top of the screen. Beep holds up a basket. Under PLAY, pick STAR CATCH and steer left or right. Catch three stars in five rounds.",
    (6, 1): "You hang a paper star above the keychain. Beep moves the basket right under it.",
    (9, 0): "Check ATTENTION. Use SCOLD on false alarms. Two correct guesses earn 50 discipline. A wrong guess costs a happy heart.",
    (7, 1): "The groomer polishes the handheld with a spare towel. A game lights up. MOON HOP. Press A just before a rock meets your toes.",
    (8, 0): "FRUIT TRAIL. Use the D PAD to gather the diamonds. SELECT undoes a step. A starts over.",
    (11, 0): "The keychain hums. 'FIREFLY FLIP. D PAD TO MOVE. A FLIPS A CROSS. LIGHT ALL NINE. SELECT TO RESET.'",
    (11, 1): "Beep posts a STAR CATCH video. Your thumb gets a credit.",
    (12, 1): "One cold nose nudges your knee. Then another. You sit still until both feet go numb.",
    (13, 0): "There is a map on the fridge. A paw print marks the park. Someone has circled the picnic tables twice.",
    (14, 0): "Dr. Whisk adds an event. 'HOUSE TRAINING. Sixty per cent.' The dog stares at the carpet.",
    (15, 1): "At bedtime you find the paper star at the bottom of the basket on the screen. You check the shelf. The hook is empty.",
    (15, 2): "Beep turns the star over. On the back, in your handwriting, it says HOME.",
}

HINTS = {
    0x0DFC: 'HATCHES IN 10 SECONDS', 0x1570: 'HATCHES IN 10 SECONDS',
    0x1580: 'WAIT FOR THE HATCH',
    0x19B8: 'A SNACK FOR HAPPY', 0x19BC: 'FEED A MEAL',
    0x1BC8: 'PLAY OR GIVE A SNACK', 0x1BCC: 'PICK CLEAN',
    0x1BE8: 'FALSE ALARM  SCOLD', 0x1BEC: 'PICK MEDICINE',
    0x1994: 'TURN OFF THE LIGHT', 0x19C4: 'COPY CAT  WATCH THE ARROWS',
    0x1BE4: 'REPEAT THE ARROWS  LEFT OR RIGHT',
    0x1BC0: 'GOOD TRY  WIN 3 OF 5 FOR A HEART',
}


def apply(rom: bytearray):
    slot = bytearray(rom[OFFSET:OFFSET+SIZE])
    if hashlib.sha256(slot).hexdigest() != ORIGINAL:
        raise ValueError('EP7 requires the original December 9 BOREagotchi slot')
    # exWrap first clamps each candidate to 54 bytes, *then* measures
    # its width. Longer words may be silently lost if that prefix fits.
    chars = rom[0xF75E04:0xF75E04+94].decode("ascii")
    widths = dict(zip(chars, rom[0x10B9624:0x10B9624+94]))
    widths[' '] = 3
    for text in PAGES.values():
        line, lines = '', 1
        for token in text.split():
            candidate = (line + ' ' + token).lstrip()
            if sum(widths[ch] for ch in candidate[:54]) > 204:
                line = token
                lines += 1
            else:
                assert len(candidate) <= 54, candidate
                line = candidate
        assert lines <= 8 and 0 < len(line) <= 54
    cursor = 0x4600
    strings = {}

    def add(data):
        nonlocal cursor
        end = cursor + len(data)
        assert end < SIZE - 4 and slot[cursor:end] == b'\xff' * len(data)
        here = cursor
        slot[here:end] = data
        cursor = (end + 3) & ~3
        return BASE + here

    def string(s):
        if s not in strings:
            strings[s] = add(s.encode('ascii') + b'\0')
        return strings[s]

    def original(addr):
        i = addr - 0x08000000
        return rom[i:rom.index(0, i)].decode('ascii')

    def word(at):
        return struct.unpack_from('<I', slot, at)[0]

    def point(at, addr):
        struct.pack_into('<I', slot, at, addr)

    assert (word(0x5c0), word(0x5c8), word(0x5d0))==(DOT-68,DOT-72,DOT)
    assert (word(0x300), word(0x159C), word(0x15A8), word(0x15AC)) == (DOT, SEED, 1664525, 1013904223)
    assert slot[0x12EC:0x12EE] == b'\x03\x22' and slot[0x1314:0x1318] == _bl(0x1314, KEY)
    menu = word(0x1594) - 0x08000000
    old_games = struct.unpack_from('<III', rom, menu)
    assert [original(v) for v in old_games] == ['WHICH WAY?', 'COPY CAT', 'HEARTBEAT']
    games = ['STAR CATCH','MOON HOP','FRUIT TRAIL','FIREFLY FLIP','LANTERN DASH','TREAT TOWER']
    point(0x1594, add(struct.pack('<9I', *old_games, *(string(name) for name in games))))
    slot[0x12EC] = 9
    # Framebuffer, LCD area, DMA and vsyncUi used by the original HEARTBEAT.
    assert tuple(word(i) for i in (0x15a4,0x15d0,0x15d4,0x15d8,0x15dc,0x15e0,0x15e4)) == (
        0x02027270,0x56a8,0xdda8,0x040000d4,0x040000d8,0x040000dc,0x84000044)
    assert slot[0x1426:0x142a]==_bl(0x1426,0x1d04)
    data,syms = _compile_handheld()
    assert 0x10000+len(data)<SIZE-4 and slot[0x10000:0x10000+len(data)]==b'\xff'*len(data)
    slot[0x10000:0x10000+len(data)] = data
    assert (word(0x780),word(0x784),word(0x96c),word(0xa58))==(0x02001fb4,0x03000420,DOT+64,0x0300072d)
    assert word(0xae0)==0x0203c4d8
    for old,target,sites in ((0x5e8,'open_case',(0xb78,)),
                             (KEY,'care_keys',(0xbd0,)),
                             (SCENE,'pet_scene',(0xb9a,0xc3c,0xce2,0xd4a,0x17a4,0x189a,0x1a76)),
                             (0x5e8,'shell',(0xd42,0x105e,0x10f4,0x12fa,0x1492,0x164a,0x197c)),
                             (0x7b8,'care_icons',(0xba6,0xc54,0xcfa,0xd56))):
        for site in sites:
            assert slot[site:site+4]==_bl(site,old)
            slot[site:site+4]=_bl(site,syms[target])
    # LCD tint, icon contrast, and matching lower message panel.
    for addr,old,color in ((0x5d8,0x0cc4,0x2482),(0x5dc,0x32b1,0x5331),
                           (0x5e0,0x3af3,0x5f77),(0x960,0x2048,0x34e5),
                           (0x964,0x5196,0x6317),(0x968,0x40d4,0x4185),(0xa5c,0x2048,0x34e5)):
        assert word(addr)==old
        point(addr,color)
    game = _star_catch(string,syms['extra_play'])
    arrows = _arrows(syms["pet_scene"])
    assert STAR + len(game) < ARROW and ARROW + len(arrows) < 0x4600
    assert all(b == 255 for b in slot[STAR:0x4600])
    slot[STAR:STAR+len(game)] = game
    slot[ARROW:ARROW+len(arrows)] = arrows
    slot[0x1314:0x1318] = _bl(0x1314, STAR)
    for off in (0x175C, 0x190E, 0x1B18):
        assert slot[off:off+4] == _bl(off, SCENE)
        slot[off:off+4] = _bl(off, ARROW)
    for off, rows in ART.items():
        for i, row in enumerate(rows):
            ptr = off + i*4
            assert set(original(word(ptr))) <= set('.#-')
            assert len(row) <= 14 and set(row) <= set('.#')
            point(ptr, string(row))
    for off, hint in HINTS.items():
        top = off in (0x19C4, 0x1BE4, 0x1BC0)
        assert sum(widths[ch] for ch in hint) <= (240 if top else 140)
        assert original(word(off))
        point(off, string(hint))
    # Every XMs is 404 bytes. Update only the second brief and optional
    # dialogue pointers. No objective, completion bit, pay or arena moves.
    for idx, brief in enumerate(BRIEFS, 1):
        rec = 0x1F40 + (idx-1)*404
        assert len(brief) < 120 and slot[rec+272]
        slot[rec+148:rec+268] = brief.encode('ascii').ljust(120, b'\0')
        for ending in (0, 1):
            page = PAGES.get((idx, ending))
            if page:
                ptr = rec + 396 + 4*ending
                old = original(word(ptr))
                if idx == 15 and ending:
                    page += '|' + PAGES[15, 2]
                assert old and all(len(p) <= 174 for p in page.split('|'))
                point(ptr, string(old + '|' + page))
        assert slot[rec+268:rec+396] == rom[OFFSET+rec+268:OFFSET+rec+396]
    assert cursor<0x10000
    assert len(slot) == SIZE and slot[:16] == rom[OFFSET:OFFSET+16]
    rom[OFFSET:OFFSET+SIZE] = slot
    return {'pocket_parts':['HEAD','EYES','MOUTH','BODY','FEET'],'choices_per_part':6,
            'editor_key':'SELECT on care screen','new_game': 'STAR CATCH', 'rounds': 5, 'games': 9, 'extra_games': games[1:],
            'treat_tower_hint_key':'R','treat_tower_min_moves':[3,5,7,10,15],
            'live_meters': ['HUNGER','HAPPY'], 'shell_and_games_bytes': len(data), 'firefly_hint_key':'R',
            'fruit_trail_hint_key':'R','lantern_dash_gates':[4,5,6,7,8],
            'lantern_rush_gates':[6,7,8,9,10], 'lantern_rush_key':'SELECT during Lantern Dash',
            'direction_cues': ['COPY CAT', 'WHICH WAY?'],
            'lcd_poses': len(ART), 'care_and_control_hints': len(HINTS),
            'mission_briefs': len(BRIEFS), 'extra_story_pages': len(PAGES),
            'original_task_records_preserved': 45, 'save_bytes': 20,
            'native_game_bytes': len(game), 'native_arrow_bytes': len(arrows)}


def verify_gameplay(rom):
    """Exercise the emitted Thumb and original scene code with Unicorn 2.
    Stub menu, key reads, display, sounds and math/memory veneers. Stop at
    the original reward/cancel addresses and exercise the EP7 save path.
    """
    from . import test_firefly,test_ep7_routes
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
    from unicorn.arm_const import UC_ARM_REG_CPSR as CPSR
    from unicorn.arm_const import UC_ARM_REG_R0 as R0, UC_ARM_REG_R1 as R1, UC_ARM_REG_R2 as R2, UC_ARM_REG_R3 as R3, UC_ARM_REG_R4 as R4, UC_ARM_REG_R5 as R5, UC_ARM_REG_R6 as R6, UC_ARM_REG_R7 as R7, UC_ARM_REG_LR as LR, UC_ARM_REG_PC as PC, UC_ARM_REG_SP as SP
    uc=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
    uc.mem_map(0x08000000,0x02000000)
    uc.mem_write(0x08000000, bytes(rom))
    uc.mem_map(0x02000000,0x40000)
    uc.mem_map(0x03000000,0x8000)
    uc.mem_map(0x04000000,0x1000)
    fp=0x03007000
    regs=[R4,R5,R6,R7]

    def init():
        uc.reg_write(SP,fp)
        for i,r in enumerate(regs):uc.reg_write(r,100+i)
        uc.mem_write(fp+0x28,b'\xff'*4)
        uc.mem_write(DOT-4,b'\x55'*4)
        uc.mem_write(DOT+64,b'\xaa'*4)

    def rows():
        return struct.unpack('<16I',uc.mem_read(DOT,64))
    roundNum, winning = 0, False
    saving=False
    events=[]
    video_frames=0
    previous_poll=None
    trail_paths=('rrrddrrr','drruurrddrruu','luullddduuurrrrrrddr',
                 'rruulllrrrrdddrrrluuru','drruuulllrddlldlllruuul')
    redraw_writes=[]
    redraw_count=0
    audit_writes=False

    def record_write(cpu,kind,address,size,value,state):
        assert size==4
        redraw_writes.append(address)

    frame, commands = 0, iter(())
    trail_status=[0,0,""]
    tower_status=[0,0,""]
    dash_run=None
    flip_count,legend,minimum=None,None,None

    def hook(u, a, size, state):
        nonlocal done, roundNum, winning, actions, frame, commands, video_frames, previous_poll
        nonlocal flip_count,legend,minimum,redraw_count,dash_run
        a -= BASE
        if saving and a in (0x105E,0x1492):
            return  # Execute the original reward or cancel continuation.
        if a in (0x1068,0x105E,0x1492,0x1318,0x1876,0x170A,0x1302,0x1760,0x1912,0x1B1C):
            done=a
            u.emu_stop()
            return
        if a==KEY:
            if pick in (5,6,8) and not winning:
                if previous_poll is not None:
                    assert video_frames==previous_poll+1
                previous_poll=video_frames
            key=0
            if cancel and winning==feedback and (pick<5 or feedback or frame>=3):
                key=cancel
            elif pick==4 and not winning:
                key=int(frame==21 and bool((mask>>roundNum)&1))
            elif pick in (5,8) and not winning:
                key=next(commands)
            elif pick==7 and not winning:
                # In the perfect run, win a classic round before switching.
                # The new course must start with a fresh round and score.
                if rush and not dash_run.rush and roundNum==int(mask==31) and frame>=1:
                    key=4
                else:
                    key=dash_run.key((mask>>roundNum)&1,dash_run.rush and mask%3!=1)
            elif pick==6 and not winning:
                key=1 if frame==0 else next(commands)
            elif pick==3 and not winning:
                top=next(r for r in rows() if r)
                x=top.bit_length()-1
                center=rows()[15].bit_length()-3
                if (mask>>roundNum)&1:
                    key=32 if center>x else 16 if center<x else 0
                else:
                    key=16 if x<16 else 32
                actions+=1
            u.reg_write(R0,key)
        elif a+BASE==0x0300072c and pick in (5,8):
            status=trail_status if pick==5 else tower_status
            x,y=u.reg_read(R0),u.reg_read(R1)
            value=bytes(u.mem_read(u.reg_read(R2),32)).split(b'\0')[0].decode()
            if (x,y)==(54,122):status[0]=int(value[:2])
            if (x,y)==(105,122):status[1]=int(value[5:])
            if (x,y)==(54,132):status[2]=value
        elif a+BASE==0x0300072c and pick==6:
            x,y=u.reg_read(R0),u.reg_read(R1)
            value=bytes(u.mem_read(u.reg_read(R2),32)).split(b'\0')[0].decode()
            if (x,y)==(54,122) and value.endswith(' FLIPS'):
                flip_count=int(value[:2])
            if (x,y)==(54,132):
                if value.startswith('NEED '):
                    minimum=int(value[5:])
                else:
                    minimum=None
                    legend=value
            if (x,y)==(92,132):
                legend=value
        elif a in (WAIT,PRESENT):
            video_frames+=1
        elif a==0x1C18:
            events.append((u.reg_read(R0),u.reg_read(R1)))
        elif a==0x1C28:
            assert u.reg_read(R2)==9
            items=struct.unpack('<9I',u.mem_read(u.reg_read(R1),36))
            assert [u.mem_read(i,32).split(b'\0')[0] for i in items]==[b'WHICH WAY?',b'COPY CAT',b'HEARTBEAT',b'STAR CATCH',b'MOON HOP',b'FRUIT TRAIL',b'FIREFLY FLIP',b'LANTERN DASH',b'TREAT TOWER']
            u.reg_write(R0,pick & 0xffffffff)
        elif a==ROUND:
            title=u.mem_read(u.reg_read(R0),50).split(b'\0')[0].decode()
            roundNum=u.reg_read(R1)
            winning=not title.startswith(('STAR CATCH','MOON HOP','FRUIT TRAIL','FIREFLY FLIP','LANTERN DASH','LANTERN RUSH','TREAT TOWER'))
            frame=0
            previous_poll=None
            assert roundNum<5
            assert u.reg_read(R2)==(mask&((1<<(roundNum+winning))-1)).bit_count()
            if winning:
                titles={3:('IT BOUNCED AWAY','A STAR FOR BEEP!'),
                        4:('MIND THE ROCK','OVER THE MOON!'),
                        5:('OUT OF STEPS','ALL FRUIT COLLECTED'),
                        6:('OUT OF FLIPS','ALL NINE AGLOW!'),
                        7:('GATE HIT','GATES CLEARED'),
                        8:('OUT OF MOVES','TREATS STACKED!')}
                if pick==7 and rush:
                    if dash_run.rush:
                        titles[7]=(dash_run.failure,'RUSH CLEARED')
                    else:
                        assert mask==31 and roundNum==0, 'SELECT did not enter Rush'
                assert title==titles[pick][(mask>>roundNum)&1], (pick,roundNum,title)
                if pick==6:
                    assert (test_firefly.lights(rows())[0]==511)==bool(mask>>roundNum&1)
                if pick==7:dash_run.finished((mask>>roundNum)&1)
                if pick==8:
                    assert (tower_status[1]==0)==bool(mask>>roundNum&1)
                    if tower_status[1]:assert tower_status[0]==0
                    else:
                        count=len(test_ep7_routes.TOWERS[roundNum][0])
                        assert rows()==test_ep7_routes.tower_picture('R'*count,2)
            elif pick==8:
                commands=test_ep7_routes.tower(roundNum,rows,mask>>roundNum&1,lambda:tuple(tower_status))
            elif pick==7:
                seed=int.from_bytes(uc.mem_read(SEED,4),'little')
                in_rush=title.startswith('LANTERN RUSH')
                if in_rush:
                    assert rush
                    if not dash_run.rush:
                        assert roundNum==0 and u.reg_read(R2)==0
                elif rush:
                    assert roundNum<=int(mask==31)
                dash_run=test_ep7_routes.Dash(roundNum,(seed*1664525+1013904223)&0xffffffff,in_rush)
            elif pick==6:
                commands=test_firefly.play(rows,roundNum,mask>>roundNum&1,lambda:(flip_count,legend,minimum))
            elif pick==5:
                # Move away, reset the puzzle, then solve or exhaust the budget.
                route=trail_paths[roundNum] if mask>>roundNum&1 else ('rl','du','lr','lr','lr')[roundNum]*12
                buttons=dict(l=32,r=16,u=64,d=128,a=1)
                taps=[k for c in route[0]+'a'+route for k in (buttons[c],0)]
                if roundNum==0 and mask==31:
                    def held_trail():
                        yield 0  # key state upon entering the board
                        for n in range(21):
                            yield 16
                            pos=1 if n<14 else 2 if n<19 else 3
                            assert (rows()[0]>>(4*pos))&15==7
                        yield 1
                        assert rows()[0]&15==7
                        yield 0
                        # Collect the first berry, undo it, and check the
                        # actual dot display against the pre-pickup board.
                        start=rows()
                        for _ in range(2):
                            yield 16
                            yield 0
                        before_berry=rows()
                        yield 16
                        yield 0
                        collected=rows()
                        assert collected!=before_berry
                        yield 4
                        assert rows()==before_berry
                        yield 0
                        yield 16
                        assert rows()==collected
                        yield 0
                        yield 1
                        assert rows()==start
                        yield 0
                        yield 4  # no history remains after reset
                        assert rows()==start
                        yield 0
                        yield from test_ep7_routes.guided(roundNum,rows,lambda:tuple(trail_status))
                    commands=held_trail()
                elif mask==31:
                    def guided_trail():
                        yield 0
                        yield from test_ep7_routes.guided(roundNum,rows,lambda:tuple(trail_status))
                    commands=guided_trail()
                else:
                    commands=iter([0]+taps)
        elif a==LCD and pick>=4:
            if audit_writes:
                assert sorted(redraw_writes)==list(range(DOT,DOT+64,4))
                redraw_writes.clear()
                redraw_count+=1
                test_firefly.check_dots(rows())
            frame+=1
            assert any(rows())
            if pick==4: assert rows()[14]==0xffffffff
            if pick==7: dash_run.picture(rows())
        elif a==LCD:
            x=u.reg_read(R6)
            y=u.reg_read(R7)
            left=u.reg_read(R5)
            assert x in (*range(2,10),*range(22,30)) and 0<=y<10 and 0<=left<=25
            lanes.add(x)
            basket.add(left)
            expected=[0]*16
            for dy,b in enumerate((4,4,31,14,17)):expected[y+dy]=b<<(x-2)
            for i in range(12,15):expected[i]|=65<<left
            expected[15]=62<<left
            assert tuple(expected)==rows()
        elif a==0x1CC4:
            assert u.reg_read(CPSR)&0x20, "EP7 memset veneer takes Thumb calls"
            ptr,n=u.reg_read(R0),u.reg_read(R2)
            assert u.reg_read(R1)==0 and ((ptr==DOT and n==64) or
                   (pick==5 and u.reg_read(SP)<=ptr<ptr+n<=fp and n<=32))
            u.mem_write(ptr,bytes(n))
        elif a==0x1D04:
            src,dst,ctl=struct.unpack('<III',uc.mem_read(0x040000d4,12))
            last=2*(117*240+52)
            assert (src,dst,ctl)==(0x02027270+last,0x06000000+last,0x84000044)
        elif a==0x1D14: # signed /mod helper on nonnegative frame counters
            q,r=divmod(u.reg_read(R0),u.reg_read(R1))
            u.reg_write(R0,q)
            u.reg_write(R1,r)
        elif a==SOUND and pick==3:
            assert u.reg_read(R0)==(12 if mask>>roundNum&1 else 0)
        u.reg_write(PC,u.reg_read(LR))
    a,b=struct.unpack_from('<HH',rom,OFFSET+0x12fa)
    shell=0x12fe+((a&2047)<<12)+((b&2047)<<1)
    assert 0x10000<=shell<SIZE
    for addr in (KEY,WAIT,SOUND,PRESENT,LCD,ROUND,0x1C28,shell,0x105E,0x1492,0x1318,0x1876,0x170A,0x1302,0x1760,0x1912,0x1B1C,0x1CC4,0x1D14,0x978,0x1CA4,0x1C18,0x1068,0x1D04):
        uc.hook_add(UC_HOOK_CODE,hook,None,BASE+addr,BASE+addr)
    for addr in (0x0300072c,0x03000420):
        uc.hook_add(UC_HOOK_CODE,hook,None,addr,addr)
    lanes,basket=set(),set()
    runs=0
    # Drive all nine menu choices, every win mask and both exit buttons
    # during the descent and the score pause. Read the LCD, not RNG state.
    choices=[(pick,False) for pick in range(-1,9)]+[(7,True)]
    for pick,rush in choices:
     for mask in range(32 if pick>=3 else 1):
      for cancel,feedback in ([(0,False),(2,False),(8,False),(2,True),(8,True)] if pick>=3 and mask==0 else [(0,False)]):
        init()
        uc.mem_write(SEED,struct.pack('<I',mask*23457111))
        done=actions=0
        audit_writes=pick==6 and mask==31
        if audit_writes:
            listener=uc.hook_add(UC_HOOK_MEM_WRITE,record_write,begin=DOT,end=DOT+63)
        uc.emu_start(BASE+0x12ED, 0, count=4000000 if pick==7 else 800000)
        if audit_writes:
            uc.hook_del(listener)
            assert redraw_count>0 and not redraw_writes
            audit_writes=False
        assert done=={0:0x1876,1:0x170A,2:0x1318,-1:0x1302}.get(pick,0x105E if cancel else 0x1492),(hex(done),pick,mask)
        assert int.from_bytes(uc.mem_read(fp+0x28,4),'little')==(0xffffffff if cancel or pick<3 else mask.bit_count())
        if pick==3 and not cancel: assert actions==200
        assert uc.reg_read(SP)==fp and [uc.reg_read(r)for r in (R5,R6,R7)]==[101,102,103]
        assert uc.mem_read(DOT-4,4)==b'\x55'*4
        assert uc.mem_read(DOT+64,4)==b'\xaa'*4
        runs+=1
    assert runs == 256
    assert len(lanes)==16 and len(basket)==26
    # Play a loss, cancel partway through a new game, then retry for three
    # wins with the very same pet and battery. Run stock goTick and goPack.
    # The menu, UI, voice and quest-event dispatcher remain the only relevant
    # boundaries here. The SRAM base follows the pinned build's indirection.
    saving=True
    sram=0x0e000000
    record=sram+7502
    uc.mem_map(sram,0x10000)
    uc.mem_write(0x03005ff4,struct.pack('<I',sram))
    for offset,value in [(12,0x0203c4d8),(24,0x0203c4dc),(28,0x0203c4e0),(32,0x03005ff4)]:
        uc.mem_write(fp+offset,struct.pack('<I',value))
    pet_addr=DOT+64
    for pick,rush in ((5,False),(6,False),(7,False),(7,True),(8,False)):
        uc.mem_write(record-1,b'\xa5'*22)
        uc.mem_write(pet_addr,bytes([2,0,1,0,3,2,50,5,0,32,0,0,0,0,0,0]))
        for mask,cancel,feedback in [(3,0,False),(0,8,False),(7,0,False)]:
            before=bytes(uc.mem_read(pet_addr,16))
            battery=bytes(uc.mem_read(record,20))
            events.clear()
            uc.reg_write(R5,pet_addr)
            done=0
            uc.emu_start(BASE+0x12ed,0,count=4000000 if pick==7 else 800000)
            assert done==0x1068 and uc.reg_read(SP)==fp
            after=bytes(uc.mem_read(pet_addr,16))
            saved=bytes(uc.mem_read(record,20))
            assert uc.mem_read(record-1,1)==b'\xa5' and uc.mem_read(record+20,1)==b'\xa5'
            if cancel:
                assert not events and before==after and saved==battery
            else:
                rewarded=mask.bit_count()>=3
                assert events==[(76,2)]  # QE_GOTCHI, GA_PLAY
                assert after[2]==before[2]+1
                assert after[5]==before[5]+rewarded and after[7]==before[7]-rewarded
                checksum=0x47
                for value in after+b'\0':
                    checksum=(checksum*5+value)&255
                assert saved==b'GO'+after+bytes([0,checksum])
    saving=False
    # Check both directions, including the feet, against each source
    # pose at the expected center. The two cue lanes must stay clear.
    layouts={(1,0):(0x1d60,11,7),(2,0):(0x1d38,10,5),
             (3,0):(0x1e98,9,3),(3,1):(0x1ec8,9,3),
             (4,0):(0x1df0,9,2),(4,1):(0x1e28,9,2),(4,2):(0x1e60,9,2)}
    looks=0
    for stage,form in ((1,0),(2,0),(3,0),(3,1),(4,0),(4,1),(4,2)):
     for offset in (0x175C,0x190E,0x1B18):
      for look in (-1,1):
        init()
        uc.mem_write(DOT+64,bytes([stage,form])+bytes(7)+bytes([32])+bytes(6))
        bob=int(offset==0x175C)
        uc.reg_write(R0,bob)
        uc.reg_write(R1,look&0xffffffff)
        uc.emu_start(BASE+offset+1,0,count=20000)
        assert done==offset+4 and uc.reg_read(SP)==fp
        arrow=[8,4,31,4,8] if look<0 else [2,4,31,4,2]
        art,x0,y0=layouts[stage,form]
        expected=[0]*16
        for y,line in enumerate(ART[art]):
            for x,ch in enumerate(line):
                if ch=='#':
                    expected[y0-bob+y]|=1<<(x0+x if look>0 else 31-x0-x)
        for y,v in enumerate(arrow):
            expected[6+y]|=v<<(0 if look<0 else 27)
        assert rows()==tuple(expected),(stage,form,bob,look)
        assert sum(r.bit_count() for r in rows())>=29
        looks+=1
    assert looks == 42
    # Every individual pocket part must produce distinct LCD pixels, even
    # with identical facing and animation state. Preserve both arrow lanes.
    for row in range(5):
        variants=set()
        for value in range(6):
            for look in (-1,1):
                init()
                state=bytes([4,0])+bytes(7)+bytes([32])+bytes(6)
                uc.mem_write(DOT+64,state)
                uc.mem_write(0x02001fb6,struct.pack('<H',0x8000|(value<<(3*row))))
                uc.reg_write(R0,1)
                uc.reg_write(R1,look&0xffffffff)
                done=0
                uc.emu_start(BASE+0x175d,0,count=30000)
                assert done==0x1760 and uc.reg_read(SP)==fp
                assert uc.mem_read(DOT-4,4)==b'\x55'*4
                assert uc.mem_read(DOT+64,len(state))==state
                arrow=[8,4,31,4,8] if look<0 else [2,4,31,4,2]
                for y,v in enumerate(arrow):
                    assert ((rows()[6+y]>>(0 if look<0 else 27))&31)==v
                if look>0:variants.add(rows())
        assert len(variants)==6
    return {'game_routes': runs, 'pocket_part_cases': 60, 'star_catch_win_masks': 32, 'moon_hop_win_masks': 32,
            'fruit_trail_win_masks': 32, 'fruit_trail_guided_steps': 86, 'lantern_dash_win_masks': 32,
            'lantern_rush_win_masks': 32, 'lantern_rush_save_routes': 3, 'firefly_flip_win_masks': 32,
            'treat_tower_hint_cases': test_ep7_routes.verify_tower_hints(),
            'treat_tower_win_masks': 32, 'treat_tower_save_routes': 3,
            'firefly_save_routes': 3, 'lantern_dash_save_routes': 3, 'fruit_trail_save_routes': 3,
            'firefly_hint_cases': test_firefly.verify_hint_states(), 'firefly_redraws_checked': redraw_count,
            'lanes': len(lanes),
            'basket_positions': len(basket), 'scene_arrow_cases': looks}
