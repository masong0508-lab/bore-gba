"""EP7 handheld update for the December 9 GBA build.

Offsets relative to XP_AT4. Keep the original 15 mission slots, their task
bits and the GO record. New code uses the original game's stack, goDot
bitmap, option-aware controls, RNG, display calls and PLAY reward/exit paths.
"""
import hashlib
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


def _star_catch(string):
    """Five falling stars. Hold LEFT/RIGHT to slide the basket underneath."""
    t = _Thumb(STAR)
    eq, ne, hi, lo = 0, 1, 8, 3
    # Enter in place of HEARTBEAT's initial keyNow(). R3 still holds the
    # menu index. For index 2, tail call the original without changing LR.
    t.op(0x2B03)                            # cmp r3,3
    t.branch('start', eq)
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


def _arrows():
    """Only the three forced looks get arrows. Neutral poses have none."""
    t = _Thumb(ARROW)
    t.op(0xB510, 0x000C)                   # push r4,lr and save look
    t.call(SCENE)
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
    'Talk to a neighbour, finish a handheld game and have three friends. All four games count.',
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

    assert (word(0x300), word(0x159C), word(0x15A8), word(0x15AC)) == (DOT, SEED, 1664525, 1013904223)
    assert slot[0x12EC:0x12EE] == b'\x03\x22' and slot[0x1314:0x1318] == _bl(0x1314, KEY)
    menu = word(0x1594) - 0x08000000
    old_games = struct.unpack_from('<III', rom, menu)
    assert [original(v) for v in old_games] == ['WHICH WAY?', 'COPY CAT', 'HEARTBEAT']
    point(0x1594, add(struct.pack('<IIII', *old_games, string('STAR CATCH'))))
    slot[0x12EC] = 4
    game = _star_catch(string)
    arrows = _arrows()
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
    assert len(slot) == SIZE and slot[:16] == rom[OFFSET:OFFSET+16]
    rom[OFFSET:OFFSET+SIZE] = slot
    return {'new_game': 'STAR CATCH', 'rounds': 5, 'games': 4,
            'direction_cues': ['COPY CAT', 'WHICH WAY?'],
            'lcd_poses': len(ART), 'care_and_control_hints': len(HINTS),
            'mission_briefs': len(BRIEFS), 'extra_story_pages': len(PAGES),
            'original_task_records_preserved': 45, 'save_bytes': 20,
            'native_game_bytes': len(game), 'native_arrow_bytes': len(arrows)}


def verify_gameplay(rom):
    """Exercise the emitted Thumb and original scene code with Unicorn 2.
    Stub menu, key reads, display, sounds and math/memory veneers. Stop at
    the original reward/cancel addresses before any save is attempted.
    """
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
    from unicorn.arm_const import UC_ARM_REG_R0 as R0, UC_ARM_REG_R1 as R1, UC_ARM_REG_R2 as R2, UC_ARM_REG_R3 as R3, UC_ARM_REG_R4 as R4, UC_ARM_REG_R5 as R5, UC_ARM_REG_R6 as R6, UC_ARM_REG_R7 as R7, UC_ARM_REG_LR as LR, UC_ARM_REG_PC as PC, UC_ARM_REG_SP as SP
    uc=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
    uc.mem_map(0x08000000,0x02000000)
    uc.mem_write(0x08000000, bytes(rom))
    uc.mem_map(0x02000000,0x40000)
    uc.mem_map(0x03000000,0x8000)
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

    def hook(u, a, size, state):
        nonlocal done, roundNum, winning, actions
        a -= BASE
        if a in (0x105E,0x1492,0x1318,0x1876,0x170A,0x1302,0x1760,0x1912,0x1B1C):
            done=a
            u.emu_stop()
            return
        if a==KEY:
            key=0
            if cancel and winning==feedback:
                key=cancel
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
        elif a==0x1C28:
            assert u.reg_read(R2)==4
            items=struct.unpack('<4I',u.mem_read(u.reg_read(R1),16))
            assert [u.mem_read(i,32).split(b'\0')[0] for i in items]==[b'WHICH WAY?',b'COPY CAT',b'HEARTBEAT',b'STAR CATCH']
            u.reg_write(R0,pick & 0xffffffff)
        elif a==ROUND:
            title=u.mem_read(u.reg_read(R0),50).split(b'\0')[0].decode()
            roundNum=u.reg_read(R1)
            winning=not title.startswith('STAR CATCH')
            assert roundNum<5
            assert u.reg_read(R2)==(mask&((1<<(roundNum+winning))-1)).bit_count()
            if winning: assert title==('A STAR FOR BEEP!' if mask>>roundNum&1 else 'IT BOUNCED AWAY')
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
            assert u.reg_read(R0)==DOT and u.reg_read(R1)==0 and u.reg_read(R2)==64
            u.mem_write(DOT,bytes(64))
        elif a==0x1D14: # signed /mod helper on nonnegative frame counters
            q,r=divmod(u.reg_read(R0),u.reg_read(R1))
            u.reg_write(R0,q)
            u.reg_write(R1,r)
        elif a==SOUND:
            assert u.reg_read(R0)==(12 if mask>>roundNum&1 else 0)
        u.reg_write(PC,u.reg_read(LR))
    for addr in (KEY,WAIT,SOUND,PRESENT,LCD,ROUND,0x1C28,0x5E8,0x105E,0x1492,0x1318,0x1876,0x170A,0x1302,0x1760,0x1912,0x1B1C,0x1CC4,0x1D14):
        uc.hook_add(UC_HOOK_CODE,hook,None,BASE+addr,BASE+addr)
    lanes,basket=set(),set()
    runs=0
    # Drive all four menu choices, every win mask and both exit buttons
    # during the descent and the score pause. Read the LCD, not RNG state.
    for pick in (-1,0,1,2,3):
     for mask in range(32 if pick==3 else 1):
      for cancel,feedback in ([(0,False),(2,False),(8,False),(2,True),(8,True)] if pick==3 and mask==0 else [(0,False)]):
        init()
        uc.mem_write(SEED,struct.pack('<I',mask*23457111))
        done=actions=0
        uc.emu_start(BASE+0x12ED, 0, count=100000)
        assert done=={0:0x1876,1:0x170A,2:0x1318,3:(0x105E if cancel else 0x1492),-1:0x1302}[pick],(hex(done),pick,mask)
        assert int.from_bytes(uc.mem_read(fp+0x28,4),'little')==(0xffffffff if cancel or pick!=3 else mask.bit_count())
        if pick==3 and not cancel: assert actions==200
        assert uc.reg_read(SP)==fp and [uc.reg_read(r)for r in (R5,R6,R7)]==[101,102,103]
        assert uc.mem_read(DOT-4,4)==b'\x55'*4
        assert uc.mem_read(DOT+64,4)==b'\xaa'*4
        runs+=1
    assert runs == 40
    assert len(lanes)==16 and len(basket)==26
    # Now run the real goScene with all seven post-hatch forms.
    looks=0
    for stage,form in ((1,0),(2,0),(3,0),(3,1),(4,0),(4,1),(4,2)):
     for offset in (0x175C,0x190E,0x1B18):
      for look in (-1,1):
        init()
        uc.mem_write(DOT+64,bytes([stage,form])+bytes(7)+bytes([32])+bytes(6))
        uc.reg_write(R0,1)
        uc.reg_write(R1,look&0xffffffff)
        uc.emu_start(BASE+offset+1,0,count=20000)
        assert done==offset+4 and uc.reg_read(SP)==fp
        arrow=[8,4,31,4,8] if look<0 else [2,4,31,4,2]
        for y,v in enumerate(arrow):
          assert ((rows()[6+y]>>(0 if look<0 else 27))&31)==v
        assert sum(r.bit_count() for r in rows())>=29
        looks+=1
    assert looks == 42
    return {'game_routes': runs, 'star_catch_win_masks': 32, 'lanes': len(lanes),
            'basket_positions': len(basket), 'scene_arrow_cases': looks}
