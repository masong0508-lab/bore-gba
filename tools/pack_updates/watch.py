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

def turn(code,mask):
    for j in range(4):
        if mask>>j&1:
            x=2*j
            code=(code&~(3<<x))|((((code>>x)+1)&3)<<x)
    return code

def make_levels():
    rng=random.Random(4918)
    levels=[]
    for i in range(20):
        n=3 if i<7 else 4
        depth=[2,3,4,4,5,6,7,4,5,5,6,6,7,7,8,8,9,9,10,11][i]
        for k in range(1000):
            if i<3: masks=[3,6,4]
            else:
                masks=[(1<<j)|(rng.randrange(1,1<<n)&((1<<n)-1)) for j in range(n)]
                if max(map(int.bit_count,masks))>3 or len(set(masks))<n:continue
            # Reverse breadth-first search from all hands pointing north.
            route={0:()}; queue=deque([0])
            while queue:
                z=queue.popleft()
                for j,m in enumerate(masks):
                    v=turn(turn(turn(z,m),m),m)
                    if v not in route:
                        route[v]=(j,)+route[z]
                        queue.append(v)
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
    for i,(code,masks,path) in enumerate(make_levels()):
        title=rom[ep8.TABLE+i*404:ep8.TABLE+i*404+28].split(b'\0')[0].decode().replace("'","")
        note=NOTES[i]
        assert len(title)<=30 and len(note)<=36
        rows.append('{%d,%d,%d,{%s},"%s","%s"}'%(code,len(masks),len(path),','.join(map(str,masks)),title,note))
    with tempfile.TemporaryDirectory() as folder:
        d=Path(folder)
        (d/'watches.h').write_text('static const Watch decks[20]={\n'+',\n'.join(rows)+'\n};\n')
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
    return dict(watch_puzzles=20,watch_cameo=True,watch_rows=6,watch_bytes=len(block),open='Hold R in the active EP8 mission journal')

def verify(rom):
    from .ep4 import _bl
    assert rom[HOOK:HOOK+4]==_bl(HOOK,ENTRY)
    n=0
    for c,masks,route in make_levels():
        for j in route:
            assert c
            c=turn(c,masks[j])
            n+=1
        assert not c
    return dict(puzzles=20,optimal_turns=n,all_reachable=True)
