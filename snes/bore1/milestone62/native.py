"""Small 65C816 emitter. DBR remains zero, 8-bit A, 16-bit X/Y."""

from panels import words, PALETTE, MENU, page, tile
from struct import pack, pack_into


def lo(v):
    return pack("<H", v)


def far(v):
    return v.to_bytes(3, "little")


FLOW, SEL, ART = 0x120, 0x121, 0x124
HELD, LO, EH, EL = 12, 13, 16, 17
FOOD, REST, WASH, FUN, FAMILY, DAY, CASH = 4, 5, 6, 7, 8, 9, 23
SHIFTS, STUDY, BOND = 0x1A3, 0x1A4, 0x1A5
ROSTER, PERSON, TURN, LAST, REQUEST = 0x1AD, 0x1D2, 0x1D0, 0x1D4, 0x1E2
# $1C00 above the atlas comparison scratch and below the S-CPU stack.
BASE = 0x1C00
COOK, BODY, CHARM, ARTS, GRIND, AIR, BALANCE, BEST, JOB, RANK, WORK, LASTDAY, BRANCH = range(
    BASE, BASE + 13
)
ROUTINE = BASE + 13
SIZE = 20
SKILLS = (COOK, STUDY, BODY, CHARM, ARTS, GRIND, AIR, BALANCE)
NAMES = ("COOKING", "LOGIC", "BODY", "CHARISMA", "CREATIVITY", "GRINDING", "AIR TRICKS", "BALANCE")
TAB, MSG, FOCUS, CONFIRM, AMT, VALUE, TEMP, TM2, IX, JOBPAY, NEED, LEVEL, OLDPAGE, CS1, CS2 = range(
    BASE + 32, BASE + 47
)
CODE = 0x300000


class Bank:
    def __init__(self, rom, kind):
        self.rom = rom
        self.sa = kind == "sa1"
        self.bank = 0xA0 if self.sa else 0x60
        self.sram = 0x006000 if self.sa else 0x700000
        self.data = bytearray()
        self.fix = []
        self.labels = {}
        self.seq = 0
        self.blocks = {}
        self.static = {}
        self.romdata = []
        self.tables = {}

    def raw(self, *args):
        self.data.extend(args)

    def label(self, k):
        assert k not in self.labels, k
        self.labels[k] = 0x8000 + len(self.data)

    def new(self):
        self.seq += 1
        return "local_" + str(self.seq)

    def op(self, op, k):
        self.raw(op)
        if type(k) == str:
            self.fix.append((len(self.data), k, False))
            k = 0
        self.data.extend(lo(k))

    def far(self, op, k):
        self.raw(op, *far(k))

    def lit(self, a):
        self.raw(0xA9, a)

    def ld(self, a):
        self.op(0xAD, a)

    def st(self, a):
        self.op(0x8D, a)

    def store(self, a, v):
        self.lit(v)
        self.st(a)

    def mov(self, a, b):
        self.ld(a)
        self.st(b)

    def jump(self, k):
        self.op(0x4C, k)

    def call(self, k):
        self.op(0x20, k)

    def cmp(self, n):
        self.raw(0xC9, n)

    def branch(self, op, k):
        # invert the short branch and jump within this bank
        self.raw(op ^ 0x20, 3)
        self.jump(k)

    def eq(self, k):
        self.branch(0xF0, k)

    def ne(self, k):
        self.branch(0xD0, k)

    def ge(self, k):
        self.branch(0xB0, k)

    def lt(self, k):
        self.branch(0x90, k)

    def ifeq(self, n, k):
        self.cmp(n)
        self.eq(k)

    def key(self, pad, mask, k):
        self.raw(0xA5, pad, 0x29, mask)
        self.ne(k)

    def index(self):
        self.raw(0xC2, 32, 0x29, 255, 0, 0xAA, 0xE2, 32)

    def word(self, a, w):
        self.raw(0xC2, 32)
        self.op(0xA9, w)
        self.st(a)
        self.raw(0xE2, 32)

    def addr(self, x, y):
        self.word(0x2116, y * 32 + x)

    def dma(self, cpu, size, dest):
        self.word(0x2116, dest)
        self.store(0x4304, cpu >> 16)
        self.word(0x4302, cpu & 65535)
        self.word(0x4305, size)
        self.store(0x420B, 1)

    def block(self, items):
        items = bytes(items)
        if items not in self.blocks:
            key = self.new()
            self.blocks[items] = key
            self.romdata.append((key, items))
        return self.blocks[items]

    def table(self, items):
        self.raw(0xBF)
        self.fix.append((len(self.data), self.block(items), False))
        self.raw(0, 0, self.bank)

    def pick(self, items):
        self.index()
        self.table(items)

    def text(self, x, y, lines, pal=6, width=None):
        # A selects the row from a ROM table. Power-of-two strides make it
        # possible to send the requested number of columns with one DMA.
        if isinstance(lines, str):
            lines = [lines]
            self.lit(0)
        w = width or max(map(len, lines))
        assert x + w <= 32, (x, w, lines)
        n = 1 << (w - 1).bit_length()
        p = self.block(b"".join(words(s, n, pal) for s in lines))
        self.raw(0xC2, 32, 0x29, 255, 0, *([0x0A] * n.bit_length()), 0x18)
        self.op(0x69, p)
        self.st(0x4302)
        self.op(0xA9, w * 2)
        self.st(0x4305)
        self.op(0xA9, y * 32 + x)
        self.st(0x2116)
        self.raw(0xE2, 32)
        self.store(0x4304, self.bank)
        self.store(0x420B, 1)
        self.store(0x4304, 0)

    def num(self, x, y, a=None):
        if a is not None:
            self.ld(a)
        self.st(VALUE)
        self.addr(x, y)
        self.call("decimal")

    def meter(self, x, y, a, steps=8):
        self.ld(a)
        self.st(VALUE)
        self.addr(x, y)
        self.call("bar" + str(steps))

    def gain(self, a, delta=1, cap=99):
        self.ld(a)
        self.raw(0x18, 0x69, delta, 0xC9, cap, 0x90, 2)
        self.lit(cap)
        self.st(a)

    def mutate(self, a, delta):
        self.ld(a)
        self.raw(0x18, 0x69, delta & 255)
        self.st(a)

    def cycle(self, addr, n, step):
        self.ld(addr)
        if step < 0:
            self.raw(0xD0, 2, 0xA9, n, 0x3A)
        else:
            self.raw(0x1A, 0xC9, n, 0x90, 2, 0xA9, 0)
        self.st(addr)

    def put(self, p, b):
        assert not any(self.rom[p : p + len(b)]), (hex(p), len(b))
        self.rom[p : p + len(b)] = b

    def finish(self):
        for k, b in self.romdata:
            self.label(k)
            self.data.extend(b)
        for i, k, _ in self.fix:
            pack_into("<H", self.data, i, self.labels[k])
        assert len(self.data) < 0x8000, len(self.data)
        self.put(CODE, self.data)

    def entries(self):
        return {s: self.bank << 16 | a for s, a in self.labels.items() if not s.startswith("local")}


def interface(b):
    E, L, W = b.raw, b.label, b.op
    L("decimal")
    b.ld(VALUE)
    W(0xA2, 0)
    L("tens")
    E(0xC9, 10, 0x90, 7, 0x38, 0xE9, 10, 0xE8)
    b.jump("tens")
    b.st(VALUE)
    E(0x8A)
    b.call("digit")
    b.ld(VALUE)
    L("digit")
    E(0x18, 0x69, tile("0"))
    b.st(0x2118)
    b.store(0x2119, 28)
    E(0x60)
    for n in [8, 10]:
        L("bar" + str(n))
        b.ld(VALUE)
        for i in range(n):
            E(0xC9, i + 1, 0x48, 0x90, 5)
            W(0xA2, 0x1880)
            E(0x80, 3)
            W(0xA2, 0x1881)
            W(0x8E, 0x2118)
            E(0x68)
        E(0x60)
    L("menu")
    b.ld(FLOW)
    for n in (1, *MENU, 9):
        b.ifeq(n, "page" + str(n))
    b.lit(0)
    E(0x6B)
    L("showtab")
    b.ld(TAB)
    for i in range(7):
        b.ifeq(i, "page" + str(18 + i))
    b.jump("page18")
    # Each entry has a full page, its own deduplicated tiles and a common
    # 64-color palette. No DMA can cross a CPU bank boundary.
    banks = {
        1: 1,
        2: 2,
        3: 3,
        4: 4,
        5: 5,
        8: 6,
        10: 7,
        11: 8,
        12: 9,
        13: -1,
        9: -3,
        24: -4,
        **{n: n - 8 for n in range(18, 24)},
    }
    assert set(banks) == {1, *MENU, 9, *range(18, 25)}
    assert len(set(banks.values())) == len(banks) and banks[23] == 15
    for n, i in banks.items():
        p = page(n)
        assert len(p) + 256 < 32768
        cpu = (b.bank + i) << 16 | 0x8000
        b.put(CODE + i * 32768, p + PALETTE)
        L("page" + str(n))
        b.store(0x2100, 128)
        b.dma(cpu, 1792, 0)
        if n >= 18:
            b.ld(OLDPAGE)
            b.ifeq(n, "loaded" + str(n))
            b.store(OLDPAGE, n)
        for j in range(0, len(p) - 1792, 4096):
            b.dma(cpu + 1792 + j, min(len(p) - 1792 - j, 4096), 0x2800 + j // 2)
        b.store(0x2121, 64)
        W(0xA2, 0)
        L("colors" + str(n))
        b.far(0xBF, cpu + len(p))
        b.st(0x2122)
        E(0xE8)
        W(0xE0, 128)
        b.ne("colors" + str(n))
        if n >= 18:
            L("loaded" + str(n))
        b.store(ART, 0)
        b.store(0x4304, 0)
        if n >= 18:
            E(0x60)
        else:
            b.lit(1)
            E(0x6B)
