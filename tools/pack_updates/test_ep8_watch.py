"""Gold Watch route checks, including shortest solutions independent of the generator."""
from itertools import product
from collections import deque
import unittest

from . import watch


# Hands run clockwise from 12. The appointments have individually marked dials.
TARGETS = ((0, 1, 2), (3, 0, 1), (1, 3, 2, 0), (2, 1, 3, 0),
           (0, 2, 1, 3), (3, 2, 0, 1))


def read_hands(code, count):
    return tuple(code >> (2 * i) & 3 for i in range(count))


def turn_hands(hands, mask):
    return tuple((hand + ((mask >> i) & 1)) % 4 for i, hand in enumerate(hands))


def minimum_turns(hands, masks, target):
    # Four identical turns cancel and moves commute. Enumerating the count of
    # turns of each dial therefore covers every possible shortest solution.
    best = None
    for counts in product(range(4), repeat=len(masks)):
        if best is not None and sum(counts) >= best:
            continue
        final = hands
        for moves, mask in zip(counts, masks):
            for _ in range(moves):
                final = turn_hands(final, mask)
        if final == target:
            best = sum(counts)
    return best


class AppointmentTests(unittest.TestCase):
    def test_six_appointments_follow_the_twenty_chapters_at_solvable_par(self):
        levels = watch.make_levels()
        self.assertEqual(len(levels), 20 + len(TARGETS))
        for page, (start, masks, path) in enumerate(levels):
            hands = read_hands(start, len(masks))
            goal = TARGETS[page - 20] if page >= 20 else (0,) * len(masks)
            with self.subTest(page=page + 1):
                self.assertNotEqual(hands, goal)
                self.assertEqual(len(path), minimum_turns(hands, masks, goal))
                for index in path:
                    hands = turn_hands(hands, masks[index])
                self.assertEqual(hands, goal)


class WatchJournal:
    """Drive the installed Thumb journal hook. Stub only BIOS/game services."""
    key = 0x080279c4
    draw_return = watch.ep8.CART + watch.HOOK + 4

    def __init__(self, rom, chapter, book=False):
        from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_PROT_READ, UC_PROT_EXEC
        from unicorn.arm_const import (UC_ARM_REG_R0, UC_ARM_REG_R2, UC_ARM_REG_LR,
                                       UC_ARM_REG_PC, UC_ARM_REG_SP)

        self.cpu = cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
        read_exec = UC_PROT_READ | UC_PROT_EXEC
        cpu.mem_map(0x08020000, 0x10000, read_exec)
        region = watch.ep8.START
        cpu.mem_map(watch.ep8.CART + region, 0x40000, read_exec)
        cpu.mem_write(watch.ep8.CART + region, bytes(rom[region:region+0x40000]))
        cpu.mem_map(0x02000000, 0x40000, UC_PROT_READ)  # resident data
        cpu.mem_map(0x03000000, 0x1000, read_exec)      # journal text
        cpu.mem_map(0x03006000, 0x2000)                 # stack
        cpu.mem_map(0x04000000, 0x1000, UC_PROT_READ)
        cpu.mem_map(0x06000000, 0x13000)                # mode 3 screen
        for fn in (0x0300072c, 0x08027e08, 0x0802f1f8):
            cpu.mem_write(fn, b'\x70\x47')  # bx lr
        entry_keys = 768 if book else 256
        cpu.mem_write(0x04000130, (1023 ^ entry_keys).to_bytes(2, 'little'))
        self.r0, self.lr, self.pc = UC_ARM_REG_R0, UC_ARM_REG_LR, UC_ARM_REG_PC
        cpu.reg_write(UC_ARM_REG_SP, 0x03007e00)
        cpu.reg_write(UC_ARM_REG_R2, watch.ep8.CART + watch.ep8.STRINGS + 53 + 848*chapter)
        self.run(watch.ep8.CART + watch.HOOK + 1)
        self.frame(entry_keys)
        self.frame(entry_keys)
        self.frame(0)

    def run(self, address, until=None):
        target = self.key if until is None else until
        self.cpu.emu_start(address, target, count=1200000)
        assert self.cpu.reg_read(self.pc) == target, 'Watch did not reach its next input'

    def frame(self, keys, until=None):
        self.cpu.reg_write(self.r0, keys)
        self.run(self.cpu.reg_read(self.lr), until)

    def tap(self, keys):
        self.frame(keys)
        self.frame(0)

    def hint(self):
        # Shoulders can physically arrive and release on different frames.
        for keys in (512, 768, 256, 0):
            self.frame(keys)

    def notebook(self):
        for keys in (512,512|128,128,0):
            self.frame(keys)

    def leave(self):
        self.frame(2)
        self.frame(0, self.draw_return)

    def pixel(self, x, y):
        return int.from_bytes(self.cpu.mem_read(0x06000000 + 2*(240*y+x), 2), 'little')

    def region(self, x, y, width, height):
        return b''.join(self.cpu.mem_read(0x06000000 + 2*(row*240+x), 2*width)
                        for row in range(y, y+height))

    def dial_xs(self, count):
        return (52, 120, 188) if count == 3 else (36, 92, 148, 204)

    def hands(self, count):
        colors = {31 | 29<<5 | 24<<10, 11 | 30<<5 | 24<<10}
        directions = ((0,-9), (9,0), (0,9), (-9,0))
        return tuple(next((i for i,(dx,dy) in enumerate(directions)
                           if self.pixel(x+dx,72+dy) in colors), None)
                     for x in self.dial_xs(count))

    def marks(self, count):
        mint = 11 | 30<<5 | 24<<10
        directions = ((0,-16), (16,0), (0,16), (-16,0))
        return tuple(next((i for i,(dx,dy) in enumerate(directions)
                           if self.pixel(x+dx,72+dy) == mint), None)
                     for x in self.dial_xs(count))

    def cursor(self, count):
        gold = 31 | 23<<5 | 8<<10
        return next((i for i,x in enumerate(self.dial_xs(count))
                     if self.pixel(x,98) == gold), None)

    def screen_text(self, x, y, length, background_x=0):
        # Read the actual mode-3 glyph pixels. The Watch uses five ROM font
        # columns per character plus one blank column.
        if not hasattr(self, 'letters'):
            data = bytes(self.cpu.mem_read(watch.ep8.CART + watch.ENTRY, 0x10000))
            offset = data.index(bytes((126,9,9,9,126,127,73,73,73,54)))
            self.letters = {bytes(5): ' '}
            for i, ch in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/-'):
                self.letters[data[offset+5*i:offset+5*i+5]] = ch
        background = self.pixel(background_x,y)
        word = []
        for column in range(x, x+length*6, 6):
            mask = bytes(sum((self.pixel(column+dx,y+dy)!=background)<<dy for dy in range(7))
                         for dx in range(5))
            word.append(self.letters.get(mask,'?'))
        return ''.join(word)


def verify_appointment_hud(rom):
    game = WatchJournal(rom, 19)
    game.tap(256)
    previous = 0
    for moves, distance, status in (
        (0,3,'ON PAR'), (1,2,'ON PAR'), (2,5,'PAR LOST  UNDO OR RETRY'),
        (97,2,'99 IN REACH'), (98,5,'99 LIMIT  UNDO OR RETRY')
    ):
        for _ in range(moves-previous):
            game.tap(1)
        assert game.screen_text(8,116,8) == 'MIN LEFT', 'Missing shortest-distance readout'
        assert game.screen_text(62,116,2) == f'{distance:02}', moves
        assert game.screen_text(84,116,len(status)) == status, moves
        previous = moves
    game.tap(64)  # the 97-turn position can still finish at exactly 99
    assert game.screen_text(62,116,2) == '02' and game.screen_text(84,116,11) == '99 IN REACH'
    for _ in range(2):
        game.hint()
        game.tap(1)
    assert game.hands(3) == TARGETS[0]
    game.tap(128)
    assert game.screen_text(62,116,2) == '03' and game.screen_text(84,116,6) == 'ON PAR'
    game.leave()

def verify_set_jump(rom):
    levels = watch.make_levels()
    game = WatchJournal(rom, 8)
    def jump():
        for keys in (256,256|128,128,0):
            game.frame(keys)
    def on_page(index):
        start, masks, _ = levels[index]
        assert game.hands(len(masks)) == read_hands(start,len(masks)), index
    jump()
    on_page(20)
    game.tap(256)
    on_page(21)
    jump()
    on_page(8)
    game.tap(512)
    on_page(7)
    jump()
    on_page(21)
    game.tap(1)
    game.tap(128)  # Down by itself still retries the selected board
    on_page(21)
    game.leave()

def verify_repaint(rom):
    from unicorn import UC_HOOK_MEM_WRITE
    game = WatchJournal(rom, 19)
    writes = 0
    def record(cpu,access,address,size,value,data):
        nonlocal writes
        writes += size//2
    game.cpu.hook_add(UC_HOOK_MEM_WRITE,record,begin=0x06000000,end=0x06012bff)
    game.tap(16)
    pick = writes
    assert 0 < pick < 3000, f'Changing the cursor wrote {pick} pixels'
    writes = 0
    game.tap(1)
    turn = writes
    assert 0 < turn < 12000, f'A turn wrote {turn} pixels'
    game.hint()
    writes = 0
    game.hint()
    assert writes == 0, 'An identical hint repainted the same pixels'
    game.leave()
    return dict(chapter_pick_pixel_writes=pick,chapter_turn_pixel_writes=turn)

def verify_reverse(rom):
    levels = watch.make_levels()
    game = WatchJournal(rom,0,book=True)
    assert game.screen_text(8,5,13) == 'WATCH JOURNAL', 'Both shoulders should open the notebook directly'
    game.tap(16)
    assert game.screen_text(8,5,15) == 'REVERSE JOURNAL'
    game.tap(256)  # page by five rows
    game.tap(512)
    game.tap(1)
    turns = 0
    for page,(start,masks,_) in enumerate(levels):
        n = len(masks)
        goal = TARGETS[page-20] if page>=20 else (0,)*n
        distance = {goal:0}
        queue = deque([goal])
        while queue:
            state=queue.popleft()
            for mask in masks:  # the predecessor of a left turn is a right turn
                prev=turn_hands(state,mask)
                if prev not in distance:
                    distance[prev]=distance[state]+1
                    queue.append(prev)
        hands=read_hands(start,n)
        assert game.hands(n)==hands
        assert game.screen_text(217,105,2)==f'{distance[hands]:02}', page
        while hands!=goal:
            game.hint()
            pick=game.cursor(n)
            game.tap(1)
            after=game.hands(n)
            want=tuple((v-((masks[pick]>>i)&1))%4 for i,v in enumerate(hands))
            assert after==want and distance[after]==distance[hands]-1,(page,hands,after)
            turns+=1
            if after==goal:
                game.tap(64)
                assert game.hands(n)==hands
                game.tap(1)
            hands=after
        game.tap(1)
    game.notebook()
    assert game.screen_text(146,5,2)=='26' and game.screen_text(219,5,2)=='26'
    game.tap(16)
    assert game.screen_text(146,5,2)=='00' and game.screen_text(219,5,2)=='00'
    game.tap(4)  # next unsolved board in this deck
    game.tap(1)
    assert game.hands(3)==read_hands(levels[1][0],3)
    game.tap(1)
    frame=game.region(0,20,240,107)
    game.notebook()
    game.tap(16)
    game.tap(256)
    game.tap(2)  # cancelling retains the move and undo history
    assert game.region(0,20,240,107)==frame
    game.tap(64)
    assert game.hands(3)==read_hands(levels[1][0],3)
    game.leave()

    # A fresh visit starts both medal books empty. Beat a six-turn score
    # at chapter one's par, then check that a slower replay keeps the gold.
    game = WatchJournal(rom,0,book=True)
    for mode in range(2):
        assert game.screen_text(146,5,2)=='00' and game.screen_text(219,5,2)=='00'
        game.tap(16)
    game.tap(1)
    for detour,best,rank in ((4,'06','SOLVED'),(0,'02','GOLD'),(4,'02','GOLD')):
        game.tap(128)
        for _ in range(detour):
            game.tap(1)
        for _ in range(2):
            game.hint()
            game.tap(1)
        game.notebook()
        assert game.screen_text(146,5,2)=='01'
        assert game.screen_text(119,31,2,9)==best
        assert game.screen_text(166,31,len(rank),9)==rank
        game.tap(2)
    game.leave()
    return dict(native_reverse_boards=len(levels),native_reverse_hint_turns=turns,
                native_separate_medal_books=True,native_best_score_replay=True)


def verify_relays(rom):
    """Play each turn-limited route in the installed hook. Check the LCD and controls."""
    levels = watch.make_levels()
    game = WatchJournal(rom, 0)
    game.tap(16)
    game.tap(1)
    practice = game.region(0, 0, 240, 160)
    game.notebook()
    game.tap(16)  # browse the other book without opening a practice board
    game.tap(128)
    game.tap(8)

    def centered(y, word):
        assert game.screen_text(120-3*len(word), y, len(word)) == word, word

    def start(name, budget):
        assert game.screen_text(8,5,11) == 'WATCH RELAY'
        centered(24, name)
        game.tap(1)
        assert game.screen_text(8,5,len(name)) == name
        assert game.screen_text(200,105,2) == f'{budget:02}'

    # Last Bus needs all three wheels. Repeating the first wheel cannot win.
    start('FIRST LIGHT', 22)
    initial = game.region(0,0,240,160)
    for _ in range(22):
        game.tap(1)
    assert game.screen_text(12,105,12) == 'OUT OF TURNS'
    locked = game.region(0,0,240,160)
    game.tap(1)
    game.hint()
    assert game.region(0,0,240,160) == locked
    game.tap(64)
    assert game.screen_text(200,105,2) == '01'
    game.tap(128)
    assert game.region(0,0,240,160) == initial
    game.tap(2)
    game.tap(2)
    assert game.screen_text(8,5,15) == 'REVERSE JOURNAL'
    assert game.screen_text(12,42,2,9) == '02' and game.pixel(6,42) == (31 | 23<<5 | 8<<10)
    game.tap(8)

    # Positive numbers are clockwise, negatives rewind. Replaying the first
    # run with a four-turn detour should retain the lower visit record.
    runs = (
        ('FIRST LIGHT', (21,-1,22), 22, 14, 0, False),
        ('FIRST LIGHT', (21,-1,22), 22, 14, 4, True),
        ('GHOST TRAIN', (9,-26,23), 20, 16, 4, True),
        ('ENCORE', (-24,10,-25), 21, 21, 0, True),
        ('LATE SHIFT', (17,-3,-22), 28, 24, 0, True),
        ('HOMECOMING', (-8,26,-23), 36, 33, 0, False),
    )
    for name, route, budget, par, extra, advance in runs:
        start(name,budget)
        spent = 0
        for stop, board in enumerate(route):
            page = abs(board)-1
            state, masks, _ = levels[page]
            n = len(masks)
            goal = read_hands(watch.target(page), n)
            current = read_hands(state,n)
            assert game.hands(n) == current and game.marks(n) == goal
            assert game.screen_text(62,116,2) == f'{par-spent+(extra if stop else 0):02}'
            if stop == 0:
                for _ in range(extra):
                    game.tap(1)
                spent += extra
            if name == 'ENCORE' and stop == 1:
                # At par every turn matters. Prevent committing a split
                # that would leave fewer than seven turns for the last stop.
                for _ in range(4):
                    game.tap(1)
                spent += 4
            while current != goal:
                assert spent < budget
                game.hint()
                pick = game.cursor(n)
                game.tap(1)
                delta = 1 if board > 0 else -1
                current = tuple((hand + delta*((masks[pick]>>i)&1))%4
                                for i,hand in enumerate(current))
                assert game.hands(n) == current
                spent += 1
            if name == 'ENCORE' and stop == 1:
                game.tap(1)
                assert game.hands(n) == goal
                centered(38, 'BEHIND SCHEDULE')
                assert game.screen_text(84,116,13) == 'TOO FEW TURNS'
                for _ in range(9):
                    game.tap(64)
                assert game.hands(n) == read_hands(state,n)
                for _ in range(5):
                    game.hint()
                    game.tap(1)
                spent -= 4
            game.tap(64)
            assert game.hands(n) != goal
            game.tap(1)
            assert game.hands(n) == goal
            if stop < 2:
                game.tap(1)
        assert spent == par + extra
        centered(38, 'RELAY CLEAR' if extra else 'RELAY GOLD')
        assert game.screen_text(48,105,2) == f'{spent:02}'
        assert game.screen_text(200,105,2) == ('14' if name=='FIRST LIGHT' else f'{spent:02}')
        game.tap(1)
        if advance:
            game.tap(16)
    game.tap(16)  # wrap to First Light with its best still in place
    centered(24,'FIRST LIGHT')
    assert game.screen_text(200,100,2) == '14'
    game.tap(2)
    for _ in range(2):
        assert game.screen_text(146,5,2) == '00' and game.screen_text(219,5,2) == '00'
        game.tap(16)
    game.tap(2)
    assert game.region(0,0,240,160) == practice
    game.tap(64)
    assert game.hands(3) == read_hands(levels[0][0],3)
    game.leave()
    game = WatchJournal(rom, 0, book=True)
    game.tap(8)
    assert game.screen_text(200,100,2) == '--'
    game.tap(2)
    game.tap(2)
    game.leave()
    return dict(native_relay_routes=5, native_relay_stops=15, native_relay_undo_retry=True,
                native_relay_visit_bests=True, native_relay_practice_preserved=True)


class LockstepTests(unittest.TestCase):
    def test_every_lock_position_has_an_optimal_legal_hint(self):
        # Prove the distance recurrence independently on the forward game
        # graph. Every non-final step must descend to a goal by exactly one.
        self.assertEqual([row[-1] for row in watch.LOCKSTEP], [3,5,7,8,10,11,9,11,12,12])
        for name, _, start, target, masks, first, par in watch.LOCKSTEP:
            n = len(start)
            moves = watch.lock_table(masks, target)
            def value(hands, lock):
                code = sum(h << (2*i) for i, h in enumerate(hands))
                return moves[lock * 4**n + code]
            self.assertEqual(value(start, first) & 15, par, name)
            for lock in range(n):
                legal = ((lock-1)%n, (lock-2)%n)
                for hands in product(range(4), repeat=n):
                    move = value(hands, lock)
                    if hands == target:
                        self.assertEqual(move, 0)
                        continue
                    after = {pick: value(turn_hands(hands,masks[pick]), (lock+1)%n) & 15
                             for pick in legal}
                    self.assertEqual(move & 15, 1 + min(after.values()))
                    self.assertEqual(move & 15, 1 + after[move >> 4])
        # A nominal three-turn repair needs a detour to wait out the lock.
        _, _, start, goal, masks, _, _ = watch.LOCKSTEP[2]
        self.assertEqual(minimum_turns(start, masks, goal), 3)


def verify_lockstep(rom):
    game = WatchJournal(rom, 0)
    game.tap(1)
    practice = game.region(0,0,240,160)
    game.notebook()
    game.tap(8)
    game.tap(128)
    def expect(x,y,s):
        assert game.screen_text(x,y,len(s)) == s, (s,game.screen_text(x,y,len(s)))
    def center(y,s):
        expect(120-3*len(s),y,s)
    expect(8,5,'LOCKSTEP')
    game.tap(64)
    expect(8,5,'WATCH RELAY')
    game.tap(128)
    turns = 0
    for page,(title,note,start,goal,masks,first,par) in enumerate(watch.LOCKSTEP):
        n = len(masks)
        center(27,title)
        expect(200,116,'--')
        game.tap(1)
        initial = game.region(0,0,240,160)
        expect(217,105,f'{par:02}')
        assert game.hands(n)==start and game.marks(n)==goal
        for _ in range(first):
            game.tap(16)
        expect(12,105,'LOCKED')
        frozen=game.region(0,0,240,160)
        game.tap(1)
        assert game.region(0,0,240,160)==frozen
        game.tap(128)
        assert game.region(0,0,240,160)==initial
        state=start
        for i in range(par):
            lock=(first+i)%n
            orange = 28 | 13<<5 | 6<<10
            padlocks = {j for j,x in enumerate(game.dial_xs(n)) if game.pixel(x,48)==orange}
            assert padlocks == {(lock+j)%n for j in range(n-2)}
            expect(62,116,f'{par-i:02}')
            game.hint()
            pick=game.cursor(n)
            assert pick in ((lock-1)%n,(lock-2)%n)
            assert game.hands(n)==state
            game.tap(1)
            before=state
            state=turn_hands(state,masks[pick])
            assert game.hands(n)==state
            turns+=1
            if i==0:
                snap=game.region(0,0,240,160)
                game.tap(4)
                game.tap(2)
                assert game.region(0,0,240,160)==snap
        assert state==goal
        center(38,'LOCKSTEP GOLD')
        center(116,note)
        game.tap(64)
        assert game.hands(n)==before
        game.tap(1)
        game.tap(1)
        expect(200,116,f'{par:02}')
        game.tap(16)
    center(27,watch.LOCKSTEP[0][0])
    expect(200,116,'03')
    expect(68,5,'ALL GOLD')

    # A double tap spends two moves on the first crown. The lock then
    # rolls over that crown, forcing a detour and a seven-turn clear.
    game.tap(1)
    game.tap(1)
    game.tap(1)
    expect(62,116,'05')
    expect(84,116,'PAR LOST')
    for _ in range(5):
        game.hint()
        game.tap(1)
    center(38,'LOCKSTEP CLEAR')
    expect(48,105,'07')
    expect(200,105,'03')

    # This pattern never uses the third crown. Reach the limit, then
    # undo twice and take the remaining two optimal turns to finish at 99.
    game.tap(128)
    for _ in range(33):
        for button in (1,1,16,1,32):
            game.tap(button)
    expect(12,105,'OUT OF TURNS')
    frozen=game.region(0,0,240,160)
    game.hint()
    game.tap(1)
    assert game.region(0,0,240,160)==frozen
    game.tap(64)
    game.tap(64)
    expect(84,116,'99 IN REACH')
    for _ in range(2):
        game.hint()
        game.tap(1)
    expect(48,105,'99')
    expect(200,105,'03')
    game.tap(2)
    game.tap(2)
    expect(146,5,'00')
    game.tap(2)
    assert game.region(0,0,240,160)==practice
    game.leave()
    game=WatchJournal(rom,0,book=True)
    game.tap(8)
    game.tap(64)
    expect(200,116,'--')
    game.tap(2)
    game.tap(2)
    game.leave()
    return dict(native_lockstep_boards=len(watch.LOCKSTEP),native_lockstep_hint_turns=turns,
                native_lockstep_undo_retry=True,native_lockstep_practice_preserved=True,
                native_lockstep_visit_bests=True,native_lockstep_finish_at_limit=True)


def verify_native(rom):
    levels = watch.make_levels()
    for chapter, (start, masks, _) in enumerate(levels[:20]):
        game = WatchJournal(rom, chapter)
        assert game.hands(len(masks)) == read_hands(start, len(masks)), chapter
        game.leave()
    game = WatchJournal(rom, 19)
    game.tap(256)  # R from the last original chapter
    hints = 0
    for page, goal in enumerate(TARGETS, 20):
        start, masks, _ = levels[page]
        count = len(masks)
        initial = read_hands(start, count)
        assert game.hands(count) == initial, f'Chapter navigation missed appointment {page - 19}'
        assert game.marks(count) == goal, f'Wrong target marks on appointment {page - 19}'
        game.tap(16)
        game.tap(1)
        assert game.hands(count) == turn_hands(initial, masks[1])
        partial = game.region(0,37,240,88)
        game.tap(4)
        game.tap(2)  # cancelling the portrait editor forces a full repaint
        assert game.region(0,37,240,88) == partial, 'Partial dial/HUD repaint left stale pixels'
        game.tap(64)  # Up restores the real hand positions
        assert game.hands(count) == initial
        game.tap(1)
        game.tap(128)
        assert game.hands(count) == initial and game.cursor(count) == 0
        game.tap(4)  # enter and cancel the portrait editor
        game.tap(2)
        assert game.hands(count) == initial

        for distance in range(minimum_turns(initial, masks, goal), 0, -1):
            before = game.hands(count)
            assert game.screen_text(62,116,2) == f'{distance:02}', (page, before)
            game.hint()
            assert game.hands(count) == before, 'A hint spent a turn or changed the board'
            selected = game.cursor(count)
            assert selected is not None
            game.tap(1)
            after = game.hands(count)
            assert after == turn_hands(before, masks[selected])
            assert minimum_turns(after, masks, goal) == distance - 1, 'Hint is off the shortest path'
            hints += 1
        assert game.hands(count) == goal and game.cursor(count) is None
        game.tap(64)  # undo the winning turn, replay it, then move on
        assert game.hands(count) != goal
        game.tap(1)
        assert game.hands(count) == goal
        game.tap(1)
    assert game.hands(3) == read_hands(levels[0][0], 3), 'Final A must wrap to the first chapter'
    game.tap(512)
    assert game.hands(4) == read_hands(levels[-1][0], 4), 'L must wrap to the last appointment'
    game.leave()

    # A long wrong route hits the original 99-turn cap. The same hint works
    # from a detour. At the limit, the Watch directs the player to undo/retry.
    game = WatchJournal(rom, 0)
    _, masks, _ = levels[0]
    game.tap(1)
    before = game.hands(3)
    distance = minimum_turns(before, masks, (0, 0, 0))
    nonzero_score = game.region(170, 105, 12, 7)
    game.hint()
    assert game.hands(3) == before and game.region(170, 105, 12, 7) == nonzero_score
    game.tap(1)
    assert minimum_turns(game.hands(3), masks, (0, 0, 0)) == distance-1
    game.tap(128)
    assert game.region(170, 105, 12, 7) != nonzero_score
    for _ in range(99):
        game.tap(1)
    before = game.hands(3)
    locked_hud = game.region(0, 103, 240, 20)
    game.tap(1)
    assert game.hands(3) == before
    game.hint()
    assert game.region(0, 103, 240, 20) == locked_hud, 'The limit must show only valid moves'
    game.tap(64)
    assert game.hands(3) != before
    for remaining in range(97, -1, -1):
        game.tap(64)
        assert game.screen_text(170,105,2) == f'{remaining:02}', remaining
    assert game.hands(3) == read_hands(levels[0][0], 3)
    initial = game.region(0,37,240,88)
    game.tap(64)
    assert game.region(0,37,240,88) == initial
    game.tap(1)
    game.tap(128)
    assert game.hands(3) == read_hands(levels[0][0], 3)
    game.leave()
    verify_appointment_hud(rom)
    verify_set_jump(rom)
    return dict(native_journal_entries=20, native_appointments=6, native_hint_turns=hints,
                native_set_bookmarks=True, **verify_repaint(rom), **verify_reverse(rom), **verify_relays(rom), **verify_lockstep(rom),
                native_appointment_distance_readouts=hints, native_finish_at_limit=True,
                native_off_route_hint=True, native_turn_limit_retry=True, native_full_undo_turns=99)


if __name__ == '__main__':
    unittest.main()
