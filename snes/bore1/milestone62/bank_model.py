"""Add long-call/stack support to the historical, instruction-only harness.

The recovered model is preserved on disk. Its existing byte/word, flags,
SRAM mapping, APU, VRAM and DMA implementations still execute the ROM.
"""


def install():
    import verify_m25_stock as stock
    from test_milestone4 import Machine

    orig = Machine.step

    def step(c):
        op = c.rom[c.pc - 0x8000]
        if op not in (0x22, 8, 0x28, 0x48, 0x68, 0xDA, 0xFA, 0x5A, 0x7A):
            return orig(c)
        c.ip = c.pc
        c.instructions += 1
        c.byte()
        if op != 0x22:
            return extra(c, op)
        dest = c.long()
        assert dest >> 16 in (0x60, 0xA0)
        ret = c.pc
        depth = len(c.stack)
        c.pc = dest & 65535

        def byte():
            assert 0x8000 <= c.pc < 0x10000
            v = c.ra_long((dest & 0xFF0000) | c.pc)
            c.pc += 1
            return v

        c.byte = byte
        try:
            for i in range(20000):
                c.ip = c.pc
                op = c.byte()
                if op == 0x6B:
                    assert len(c.stack) == depth and c.m == 8
                    c.pc = ret
                    c.instructions += 1
                    return
                if op in (0x30, 0x10, 0x0D, 0x4A, 0x3A, 0x48, 0x68, 0x8E, 0xCD, 0xCE, 0xDA, 0xFA):
                    c.instructions += 1
                    extra(c, op)
                else:
                    c.pc -= 1
                    stock.orig(c)
            raise AssertionError(("banked loop", hex(c.pc)))
        finally:
            del c.byte

    Machine.step = step


def extra(c, op):
    if op == 8:
        c.stack.append((c.c, c.n, c.z, c.m))
    elif op == 0x28:
        c.c, c.n, c.z, c.m = c.stack.pop()
    elif op in (0x48, 0xDA, 0x5A):
        c.stack.append({0x48: c.a, 0xDA: c.x, 0x5A: c.y}[op])
    elif op == 0x68:
        c.a = c.nz(c.stack.pop())
    elif op == 0xFA:
        c.x = c.nz(c.stack.pop(), 16)
    elif op == 0x7A:
        c.y = c.nz(c.stack.pop(), 16)
    elif op == 0x0D:
        c.a = c.nz(c.a | c.rd(c.word()))
    elif op == 0xCD:
        v = c.rd(c.word())
        c.c = int(c.a >= v)
        c.nz(c.a - v)
    elif op == 0x3A:
        c.a = c.nz(c.a - 1)
    elif op == 0x4A:
        c.c = c.a & 1
        c.a = c.nz(c.a >> 1)
    elif op == 0xCE:
        p = c.word()
        c.wr(p, c.nz(c.rd(p) - 1))
    elif op == 0x8E:
        p = c.word()
        c.wa(p, c.x & 255)
        c.wa(p + 1, c.x >> 8)
    elif op in (0x10, 0x30):
        n = c.byte()
        if bool(c.n) == (op == 0x30):
            c.pc += n - 256 if n > 127 else n
    else:
        raise AssertionError(hex(op))
