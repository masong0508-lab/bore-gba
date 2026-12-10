"""Controller replay for the actual EP7 light puzzle. Read its 32x16 LCD."""


def lights(rows):
    board = 0
    selected = []
    for cell in range(9):
        x = 2 + 10 * (cell % 3)
        y = 5 * (cell // 3)
        center = (rows[y + 2] >> (x + 1)) & 31
        assert center in (0b01010, 0b11111), (cell, center)
        if center == 0b11111:
            board |= 1 << cell
        if (rows[y] >> x) & 127:
            assert (rows[y] >> x) & 127 == 0b1100011
            selected.append(cell)
    assert len(selected) == 1, selected
    return board, selected[0]


def flip(board, cell):
    for other in range(9):
        if abs(cell % 3 - other % 3) + abs(cell // 3 - other // 3) <= 1:
            board ^= 1 << other
    return board


def play(rows, level, win):
    """Solve the on-screen board, independently of the cartridge's initial data."""
    initial, cursor = lights(rows())
    assert cursor == 4
    solutions = []
    for mask in range(512):
        board = initial
        for cell in range(9):
            if mask & (1 << cell):
                board = flip(board, cell)
        if board == 511:
            solutions.append(mask)
    assert len(solutions) == 1 and solutions[0].bit_count() == level + 1
    # A from the PLAY menu must be released before it can spend a flip.
    for _ in range(16):
        yield 1
    assert lights(rows()) == (initial, 4)
    yield 16
    assert lights(rows()) == (initial, 5)
    # A new direction moves immediately. A hold repeats after the delay.
    for _ in range(9):
        yield 32
    assert lights(rows()) == (initial, 4)
    for _ in range(12):
        yield 32
    assert lights(rows()) == (initial, 3)
    yield 64
    for _ in range(18):
        yield 1
    assert lights(rows()) == (flip(initial, 0), 0)
    yield 4
    assert lights(rows()) == (initial, 4)
    yield 0
    if not win:
        # Repeat a non-solution until the flip allowance is spent.
        yield 32
        yield 64
        for _ in range(level + 3):
            yield 1
            yield 0
    else:
        board = initial
        for cell in range(9):
            if not solutions[0] & (1 << cell):
                continue
            while cursor % 3 != cell % 3:
                dx = 1 if cursor % 3 < cell % 3 else -1
                cursor += dx
                yield 16 if dx > 0 else 32
                assert lights(rows()) == (board, cursor)
                yield 0
            while cursor // 3 != cell // 3:
                dy = 1 if cursor < cell else -1
                cursor += 3 * dy
                yield 128 if dy > 0 else 64
                assert lights(rows()) == (board, cursor)
                yield 0
            board = flip(board, cursor)
            yield 1
            assert lights(rows()) == (board, cursor)
            yield 0
    raise AssertionError("No round result after final flip")
