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


def hinted_cell(rows):
    marked=[]
    for cell in range(9):
        x=10*(cell%3)
        y=5*(cell//3)
        # The flanking arrows occupy the two outer dots on each side.
        west=[(rows[y+i]>>x)&3 for i in (1,2,3)]
        east=[(rows[y+i]>>(x+8))&3 for i in (1,2,3)]
        if any(west) or any(east):
            assert west==[1,3,1] and east==[2,3,2], (cell,west,east)
            marked.append(cell)
    assert len(marked)<=1
    return marked[0] if marked else None


def check_dots(rows):
    """Pixel reference for all sixteen LCD rows, including unused background."""
    board,cursor=lights(rows)
    hint=hinted_cell(rows)
    expected=[0]*16
    for cell in range(9):
        x=10*(cell%3)
        y=5*(cell//3)
        lamp=(14,31,14) if board&(1<<cell) else (4,10,4)
        for i,bits in enumerate(lamp):
            expected[y+i+1]|=bits<<(x+3)
        if cell==hint:
            for i,(west,east) in enumerate(((1,2),(3,3),(1,2))):
                expected[y+i+1]|=(west<<x)|(east<<(x+8))
        if cell==cursor:
            expected[y]|=99<<(x+2)
            expected[y+4]|=99<<(x+2)
    assert tuple(expected)==tuple(rows)


def flip(board, cell):
    for other in range(9):
        if abs(cell % 3 - other % 3) + abs(cell // 3 - other // 3) <= 1:
            board ^= 1 << other
    return board


def play(rows, level, win, captions):
    """Solve the on-screen board, independently of the cartridge's initial data."""
    initial, cursor = lights(rows())
    assert cursor == 4 and initial==(0x145,0x054,0x011,0x1a2,0x1cd)[level]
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
    yield 256
    assert lights(rows())==(initial,4)
    marked=hinted_cell(rows())
    assert marked==(solutions[0]&-solutions[0]).bit_length()-1
    assert captions()==(level+3,"A AT MARK  SEL RESET",level+1)
    yield 16
    assert lights(rows()) == (initial, 5) and hinted_cell(rows())==marked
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
    assert lights(rows()) == (flip(initial, 0), 0) and hinted_cell(rows()) is None
    yield 256
    remaining=solutions[0]^1
    assert remaining&(1<<hinted_cell(rows())) and captions()[0]==level+2
    yield 4
    assert lights(rows()) == (initial, 4) and hinted_cell(rows()) is None
    yield 0
    board=initial
    remaining=solutions[0]
    budget=level+3

    def move_to(cell):
        nonlocal cursor
        while cursor%3!=cell%3:
            dx=1 if cursor%3<cell%3 else -1
            cursor+=dx
            yield 16 if dx>0 else 32
            assert lights(rows())==(board,cursor)
            yield 0
        while cursor//3!=cell//3:
            dy=1 if cursor<cell else -1
            cursor+=3*dy
            yield 128 if dy>0 else 64
            assert lights(rows())==(board,cursor)
            yield 0

    # One unnecessary flip leaves exactly enough to recover. Two distinct
    # unnecessary flips put the solution outside the remaining allowance.
    mistakes=[cell for cell in range(9) if not (remaining>>cell)&1]
    for cell in mistakes[:1 if win else 2]:
        yield from move_to(cell)
        board=flip(board,cursor)
        remaining^=1<<cursor
        budget-=1
        yield 1
        yield 0
    if not win:
        yield 256
        assert lights(rows())==(board,cursor) and hinted_cell(rows()) is None
        assert captions()==(budget,"TOO FEW  SEL RESET",remaining.bit_count())
        for _ in range(budget):
            yield 1
            yield 0
    else:
        while remaining:
            yield 256
            cell=hinted_cell(rows())
            assert cell==(remaining&-remaining).bit_length()-1
            assert lights(rows())==(board,cursor)
            assert captions()==(budget,"A AT MARK  SEL RESET",remaining.bit_count())
            yield 0
            yield from move_to(cell)
            remaining^=1<<cursor
            budget-=1
            board=flip(board,cursor)
            yield 1
            assert lights(rows())==(board,cursor) and hinted_cell(rows()) is None
            yield 0
    raise AssertionError("No round result after final flip")

def verify_hint_states():
    """Compare every board/allowance with the independent cross-flip model."""
    import os
    from pathlib import Path
    import subprocess
    import tempfile

    source = r'''#include <stdio.h>
#include "ep7_handheld.c"
int main(void){
    for(unsigned mask=0;mask<512;mask++){
        printf("%u",firefly_lights(mask));
        for(int budget=0;budget<=9;budget++){
            FireflyHint hint=firefly_hint(mask,budget);
            printf(" %d %d",hint.cell,hint.minimum);
        }
        puts("");
    }
    return 0;
}
'''
    with tempfile.TemporaryDirectory() as tmp:
        src=Path(tmp)/"hints.c"
        exe=Path(tmp)/"hints"
        src.write_text(source)
        subprocess.run([os.environ.get("CC","cc"),"-std=c11","-O2",
                        "-I",str(Path(__file__).parent.resolve()),str(src),"-o",str(exe)],check=True)
        data=subprocess.check_output([str(exe)],text=True).splitlines()
    boards=set()
    assert len(data)==512
    for mask,line in enumerate(data):
        board,*hints=map(int,line.split())
        reference=511
        for cell in range(9):
            if mask&(1<<cell):
                reference=flip(reference,cell)
        assert board==reference and len(hints)==20
        boards.add(board)
        assert hints[1::2]==[mask.bit_count()]*10
        for budget,hint in enumerate(hints[::2]):
            if not mask:
                assert hint==-1
            elif mask.bit_count()>budget:
                assert hint==-2
            else:
                assert hint==(mask&-mask).bit_length()-1
    assert len(boards)==512
    return len(boards)*10
