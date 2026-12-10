"""Generate and test BOREpilogue's optional watch puzzles inside the EP8 slot."""
from collections import deque
from pathlib import Path
import random
import struct
import tempfile
import subprocess
from . import ep8

ENTRY=ep8.START+0x11000
HOOK=ep8.START+0x598
# Short notes revealed on fixing each watch. No mission or credit rewards.
NOTES=[
 'THE WATCH RUNS ON BISCUIT CRUMBS',
 'SOMEONE SANG INTO THE WRONG END',
 'YOUR BEAN HAS OUTGROWN ITS POT',
 'THEIR NUMBER IS STILL IN YOUR COAT',
 'A THIRD MUG IS DRYING BY THE SINK',
 'YOU BOTH BROUGHT THE SAME APOLOGY',
 'THE LAST PAGE HAS A COFFEE RING',
 'THE DISCOUNT COVERS ONE OLIVE',
 'THE GHOST HAS TAKEN THE NIGHT SHIFT',
 'THE LAST GUEST IS A PAIR OF SHOES',
 'THE DOG SIGNED WITH A MUDDY PAW',
 'YOU BEAT THE LIFT UP THE STAIRS',
 'THAT OLD PHOTO HAS A NEW CREASE',
 'THE BEACH IS STILL IN YOUR SHOES',
 'THE BOARD REMEMBERS THE WAY HOME',
 'MAUREEN CHECKS YOUR CARD TWICE',
 'THE EXTRA INGREDIENT WAS A SONG',
 'THE GOOD CHAIR FACES THE STREET',
 'THE KETTLE HAS ONE MORE CUP LEFT',
 'AT EIGHT THE SUGAR STARTS TO SING',
]

# Title, note, target positions (clockwise from noon), shortest turn count.
APPOINTMENTS = (
    ('LAST BUS', 'THE DRIVER SAVED YOU A SEAT', (0, 1, 2), 3),
    ('BAKERY WINDOW', 'THE FIRST LOAF IS STILL WARM', (3, 0, 1), 5),
    ('PLATFORM CHANGE', 'THE TRAIN WAS ON THE OTHER SIDE', (1, 3, 2, 0), 6),
    ('DOUBLE FEATURE', 'YOU MADE IT BEFORE THE CARTOON', (2, 1, 3, 0), 7),
    ('KETTLE QUARTET', 'FOUR CUPS RING IN THE HOUR', (0, 2, 1, 3), 9),
    ('SUNDAY SERVICE', 'THE BELLS WAKE EVERYONE BUT YOU', (3, 2, 0, 1), 11),
)

def target(page):
    if page < len(NOTES):
        return 0
    hands = APPOINTMENTS[page - len(NOTES)][2]
    return sum(hand << (2 * i) for i, hand in enumerate(hands))

def turn(code,mask):
    for j in range(4):
        if mask>>j&1:
            x=2*j
            code=(code&~(3<<x))|((((code>>x)+1)&3)<<x)
    return code

def routes(masks, goal):
    # Reverse breadth-first search. Each move is the inverse of three turns.
    route = {goal: ()}
    queue = deque([goal])
    while queue:
        state = queue.popleft()
        for j, mask in enumerate(masks):
            previous = turn(turn(turn(state, mask), mask), mask)
            if previous not in route:
                route[previous] = (j,) + route[state]
                queue.append(previous)
    return route

def make_levels():
    rng=random.Random(4918)
    levels=[]
    chapters = [2,3,4,4,5,6,7,4,5,5,6,6,7,7,8,8,9,9,10,11]
    sizes = [3]*7 + [4]*13 + [len(a[2]) for a in APPOINTMENTS]
    depths = chapters + [a[3] for a in APPOINTMENTS]
    for i,(n,depth) in enumerate(zip(sizes,depths)):
        for k in range(1000):
            if i<3: masks=[3,6,4]
            else:
                masks=[(1<<j)|(rng.randrange(1,1<<n)&((1<<n)-1)) for j in range(n)]
                if max(map(int.bit_count,masks))>3 or len(set(masks))<n:continue
            route=routes(masks,target(i))
            if len(route)!=4**n:continue
            candidates=[c for c,v in route.items() if len(v)==depth and
                        len(set(v))>=min(n,depth) and c not in {r[0] for r in levels}]
            if candidates:
                code=rng.choice(candidates)
                levels.append((code,masks,route[code]))
                break
        else:raise ValueError(i)
    return levels

def build(rom):
    here=Path(__file__).resolve().parent
    rows=[]
    hints=[]
    for i,(code,masks,path) in enumerate(make_levels()):
        if i < len(NOTES):
            title=rom[ep8.TABLE+i*404:ep8.TABLE+i*404+28].split(b'\0')[0].decode().replace("'","")
            note=NOTES[i]
        else:
            title,note=APPOINTMENTS[i-len(NOTES)][:2]
        assert len(title)<=30 and len(note)<=36
        route=routes(masks,target(i))
        # Store just the shortest next move in two bits per hand configuration.
        packed=bytearray(len(route)//4)
        for state,solution in route.items():
            if solution:packed[state//4] |= solution[0] << (2*(state%4))
        hints.append('static const B hint%d[]={%s};'%(i,','.join(map(str,packed))))
        rows.append('{%d,%d,%d,%d,{%s},"%s","%s",hint%d}'%(
            code,target(i),len(masks),len(path),','.join(map(str,masks)),title,note,i))
    assert len(rows)<=32  # in-session completion bits
    with tempfile.TemporaryDirectory() as folder:
        d=Path(folder)
        (d/'watches.h').write_text('\n'.join(hints)+'\nstatic const Watch decks[]={\n'+',\n'.join(rows)+'\n};\n')
        (d/'link.ld').write_text('SECTIONS { . = '+hex(ep8.CART+ENTRY)+'; .code : { KEEP(*(.entry)) *(.text*) *(.rodata*) } .vars : { *(.data*) *(.bss*) *(COMMON) } ASSERT(SIZEOF(.vars)==0,"stack only") }')
        subprocess.run(['arm-none-eabi-gcc','-mcpu=arm7tdmi','-mthumb','-Os','-ffreestanding','-fno-builtin','-fno-unwind-tables','-Wall','-Werror','-nostdlib','-Wl,-T,link.ld','-I.',str(here/'watch.c'),'-o','w.elf','-lgcc'],cwd=d,check=True)
        subprocess.run(['arm-none-eabi-objcopy','-O','binary','w.elf','w.bin'],cwd=d,check=True)
        return (d/'w.bin').read_bytes()

def apply(rom):
    from .ep4 import _bl
    block=build(rom)
    assert rom[ENTRY:ENTRY+len(block)]==b'\xff'*len(block)
    assert ENTRY+len(block)<ep8.START+0x40000-4
    assert rom[HOOK:HOOK+4]==_bl(HOOK,ep8.START+0x782)
    rom[ENTRY:ENTRY+len(block)]=block
    rom[HOOK:HOOK+4]=_bl(HOOK,ENTRY)
    return dict(watch_puzzles=len(NOTES)+len(APPOINTMENTS),appointments=len(APPOINTMENTS),
                watch_cameo=True,watch_rows=6,watch_bytes=len(block),open='Hold R in the active EP8 mission journal')

def verify(rom):
    from .ep4 import _bl
    from .test_ep8_watch import verify_native
    assert rom[HOOK:HOOK+4]==_bl(HOOK,ENTRY)
    n=0
    levels=make_levels()
    for page,(c,masks,route) in enumerate(levels):
        for j in route:
            assert c!=target(page)
            c=turn(c,masks[j])
            n+=1
        assert c==target(page)
    return dict(puzzles=len(levels),optimal_turns=n,all_reachable=True,**verify_native(rom))
