"""Native LCD and controller replays for trail, gates and tower."""

DIRECTIONS={'GO LEFT':32,'GO RIGHT':16,'GO UP':64,'GO DOWN':128}


def guided(round_num,rows,status):
    # Baseline openings and exact shortest routes, independently searched
    # forward by tools/test_gotchi_games.py across all 2,560 table entries.
    best=(8,13,20,22,23)[round_num]
    capacity=(14,18,24,24,24)[round_num]
    start=rows()
    assert status()[:2]==(capacity,best)
    # Waste steps revisiting two squares until the optimum exceeds budget.
    away,back=((16,32),(128,64),(32,16),(32,16),(32,16))[round_num]
    while status()[0]>=best:
        yield away
        yield 0
        yield back
        yield 0
        assert rows()==start
    budget,need,legend=status()
    assert need==best and budget>0 and legend=='TOO FAR  SEL UNDO OR A RESET'
    yield 256
    assert status()==(budget,need,legend) and rows()==start
    yield 4
    assert status()[0]==budget+1
    yield 1
    assert rows()==start and status()[:2]==(capacity,best)
    for n in range(best):
        before=rows()
        yield 256
        budget,need,legend=status()
        assert budget==capacity-n and need==best-n and rows()==before
        yield DIRECTIONS[legend]
        yield 0
    raise AssertionError('Guidance exceeded the exact starting distance')


class Dash:
    patterns=((1,0,2,1),(2,0,1,2,0),(0,2,1,0,1,2),
              (1,2,0,2,1,0,2),(2,1,0,2,0,1,2,0))

    # Upper case means hold A at contact. Lower case means release it.
    courses=('cLrCrl','RlCrLcR','lRLcrLrC','CrLrlRcLR','rLcLRlRCrL')

    def __init__(self,round_num,seed,rush=False):
        course=self.courses[round_num]
        self.rush=rush
        self.pattern=tuple('lcr'.index(c.lower()) for c in course) if rush else self.patterns[round_num]
        self.stars=tuple(c.isupper() and rush for c in course)
        self.ticks=(5-round_num//2 if rush else 6-round_num)*9
        self.polls=0
        self.failure='GATE HIT'

        if seed>>24&1:
            self.pattern=tuple(2-x for x in self.pattern)
        self.gate=-1
        self.height=-1
        self.previous_key=0
        self.lane=1

    def picture(self,rows):
        lanes=[i for i in range(3) if (rows[15]>>(4+10*i))&7==7]
        assert len(lanes)==1
        self.lane=lanes[0]
        gate_rows=[y for y in range(3,13) if any(((rows[y]>>(2+10*i))&127)==127 for i in range(3))]
        assert len(gate_rows)==2 and gate_rows[1]==gate_rows[0]+1
        y=gate_rows[0]
        if y==3 and self.height!=3:
            self.gate+=1
        assert y in (self.height,self.height+1) or y==3
        self.height=y
        expected=[0,0xffffffff]+[(1<<10)|(1<<20)]*14
        def bars(safe):
            return sum(127<<(2+10*i) for i in range(3) if i!=safe)
        safe=self.pattern[self.gate]
        if self.gate+1<len(self.pattern):
            preview=self.pattern[self.gate+1]
            expected[0]=bars(preview)
            if self.stars[self.gate+1]:
                expected[0]|=1<<(5+10*preview)
        expected[y]|=bars(safe)
        expected[y+1]|=bars(safe)
        if self.stars[self.gate]:
            for dy,shape in ((-1,2),(0,7),(1,2)):
                expected[y+dy]|=shape<<(4+10*safe)
        shift=4+10*self.lane
        if self.rush and self.previous_key&1:
            expected[14]|=17<<(shift-1)
        for row,shape in ((13,2),(14,7),(15,7)):
            expected[row]|=shape<<shift
        assert tuple(expected)==rows

    def key(self,win,miss_star=False):
        key=0
        if self.gate>=0:
            self.polls+=1
            if self.rush:
                # Leave the input change until the last poll, so judging or
                # displaying A one frame too early will fail this replay.
                on=self.stars[self.gate]
                if not win and miss_star:
                    self.failure='HOLD A ON STARS' if on else 'RELEASE A ON PLAIN GATES'
                    on=not on
                key=int(on if self.polls%self.ticks==self.ticks-1 else not on)
        if self.gate>=0 and not self.previous_key&48:
            safe=self.pattern[self.gate]
            target=safe if win or miss_star else (safe+1)%3
            key|=32 if target<self.lane else 16 if target>self.lane else 0
        self.previous_key=key
        return key

    def finished(self,win):
        assert self.height==11
        assert self.gate==(len(self.pattern)-1 if win else 0)
        assert self.polls+1==(self.gate+1)*self.ticks
        correct=self.lane==self.pattern[self.gate] and bool(self.previous_key&1)==self.stars[self.gate]
        assert correct==win


# Ring locations, smallest first. Build an independent graph of legal moves
# for the displayed puzzle. A hint must reduce the remaining distance by one.
TOWERS=(('LL',6),('RCL',8),('LLL',9),('LRCL',12),('LLLL',16))
PEGS=('LEFT','MID','RIGHT')


def tower_moves(board):
    top=[board.find(i) for i in 'LCR']
    for src,i in enumerate(top):
        if i<0:continue
        for dest,j in enumerate(top):
            if j<0 or i<j:
                yield src,dest,board[:i]+'LCR'[dest]+board[i+1:]


def tower_distances(n):
    goal='R'*n
    dist={goal:0}
    queue=[goal]
    for board in queue:
        for _,_,moved in tower_moves(board):
            if moved not in dist:
                queue.append(moved)
                dist[moved]=1+dist[board]
    assert len(dist)==3**n
    return dist


def tower_picture(board,cursor,origin=-1):
    rows=[0]*16
    held=board.find('LCR'[origin]) if origin>=0 else -1
    for x,peg in zip((4,15,26),'LCR'):
        for y in range(4,15):
            rows[y]|=1<<x
        rows[15]|=(511<<(x-4)) if peg=='R' else 31<<(x-2)
        y=12
        for i in reversed(range(len(board))):
            if board[i]!=peg or i==held:continue
            bits=((1<<(3+2*i))-1)<<(x-i-1)
            rows[y]|=bits
            rows[y+1]|=bits
            y-=3
    if board=='R'*len(board):
        for y,bits in enumerate((10,31,14,4)):
            rows[y]|=bits<<2|bits<<13
        return tuple(rows)
    x=4+11*cursor
    if held>=0:
        rows[0]=rows[1]=((1<<(3+2*held))-1)<<(x-held-1)
    else:
        rows[:3]=[31<<(x-2),7<<(x-1),1<<x]
    return tuple(rows)


def tower(round_num,rows,win,status):
    opening,limit=TOWERS[round_num]
    dist=tower_distances(len(opening))
    assert dist[opening]==(3,5,7,10,15)[round_num]
    board,budget,cursor,origin=opening,limit,0,-1

    def check(caption=None):
        assert rows()==tower_picture(board,cursor,origin),(board,cursor,origin,status())
        moves,need,legend=status()
        assert (moves,need)==(budget,dist[board]),status()
        if caption:assert legend==caption,(legend,caption)

    def to(peg):
        nonlocal cursor
        while cursor!=peg:
            delta=1 if cursor<peg else -1
            cursor+=delta
            yield 16 if delta>0 else 32
            check()
            yield 0

    def lift(peg,frames=1):
        nonlocal origin
        yield from to(peg)
        origin=peg
        for _ in range(frames):yield 1
        check()
        yield 0

    def drop(peg,moved):
        nonlocal origin,board,budget
        yield from to(peg)
        origin=-1
        board=moved
        budget-=1
        yield 1
        check()
        yield 0

    # A held through the menu cannot grab a ring, nor can holding it again
    # immediately drop one. Invalid actions and hints spend no moves.
    for _ in range(8):yield 1
    check()
    yield 0
    if round_num==0:
        yield from to(1)
        yield 1
        check('EMPTY PEG')
        yield 0
        yield from lift(0,10)
        yield from drop(1,'CL')
        yield from lift(0)
        yield from to(1)
        yield 1
        check('TOO BIG  TRY ANOTHER PEG')
        yield 0
        yield 256
        check('LEFT TO RIGHT')
        yield from to(0)
        origin=-1
        yield 1
        check()
        yield 0
    # Reset while holding a ring, including on later rounds.
    yield from lift('LCR'.index(board[0]))
    yield 256
    if round_num==0:check('RETURN TO MID')
    yield 4
    board,budget,cursor,origin=opening,limit,0,-1
    check()
    yield 0
    while budget and dist[board]:
        choices=list(tower_moves(board))
        if win:
            yield 256
            src,dest,moved=next(m for m in choices if dist[m[2]]<dist[board])
            hint=PEGS[src]+' TO '+PEGS[dest]
            check(hint)
            yield 0
            yield from lift(src)
            check(hint)
        else:
            src,dest,moved=max(choices,key=lambda m:dist[m[2]])
            if budget<dist[board]:
                yield 256
                check('TOO FEW MOVES  SEL RESET')
                yield 0
            yield from lift(src)
        yield from drop(dest,moved)
    raise AssertionError("Tower failed to finish after last drop")


def verify_tower_hints():
    """Check the compiled solver against every legal two-, three- and four-ring arrangement."""
    import os
    from pathlib import Path
    import subprocess
    import tempfile

    probe=r'''#include <stdio.h>
#include "ep7_handheld.c"
int main(void){
    char cells[5];
    while(scanf("%4s",cells)==1){
        Tower board={0};
        while(cells[board.count]){
            int i=board.count++;
            board.peg[i]=cells[i]=='L'?0:cells[i]=='C'?1:2;
        }
        TowerHint h=tower_hint(&board);
        printf("%d %d %d\n",h.need,h.src,h.dest);
    }
}
'''
    dist={key:d for n in (2,3,4) for key,d in tower_distances(n).items()}
    with tempfile.TemporaryDirectory() as tmp:
        src=Path(tmp)/'tower.c'
        exe=Path(tmp)/'tower'
        src.write_text(probe)
        subprocess.run([os.environ.get('CC','cc'),'-std=c11','-O2',
                        '-I',str(Path(__file__).parent.resolve()),str(src),'-o',str(exe)],check=True)
        lines=subprocess.check_output([str(exe)],input='\n'.join(dist),text=True).splitlines()
    assert len(lines)==len(dist)==117
    for board,line in zip(dist,lines):
        need,src,dest=map(int,line.split())
        assert need==dist[board]
        if need:
            assert any((a,b)==(src,dest) and dist[moved]==need-1
                       for a,b,moved in tower_moves(board)),(board,line)
        else:
            assert (src,dest)==(-1,-1)
    return len(lines)
