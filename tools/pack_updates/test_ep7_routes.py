"""Native LCD and controller replays for the numbered pack's trail and gates."""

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
