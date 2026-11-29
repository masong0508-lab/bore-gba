"""Exercise emitted native projection, PPU scene upload, and scene reach."""
import sys, struct, hashlib
from test_milestone6 import Machine
from test_milestone4 import PX,PY,SCENE,ENX,ENY,REST,FOOD,CHAP,PROG,PACK

def anchor(x,y):return (102+6*(x-y),18+3*(x+y))
def player(c):return next(tuple(c.oam[i:i+2]) for i in range(0,28,4) if c.oam[i+2] in (96,98) and c.oam[i+1]<224)

def test(b):
    rom,labels=b.build(); c=Machine(rom,labels,apu=False); c.run_to_frame()
    assert player(c)==anchor(15,15), 'avatar must use isometric feet projection'
    assert all(((v>>10)&7) in ((1,5,6,7) if 'material_light_palettes' in labels else (1,)) for v in c.vram[7*32:22*32]),'scene uses dedicated art palettes'
    for y in range(9,20):
        for x in range(4,28):
            c.mem[PX]=x;c.mem[PY]=y;c.mem[25]=1
            # call sprite directly to verify every emitted position without changing life state
            c.stack.append(labels['frame']);c.pc=labels['sprite'];c.run_to_frame()
            assert player(c)==anchor(x,y),(x,y,c.oam[:2])
    c.mem[PX]=15;c.mem[PY]=15;c.use_at(7,10);assert c.mem[FOOD]==8
    maps=[tuple(c.vram[7*32:22*32])]; gfx=[tuple(c.vram[0x2800:0x4600])]
    c.use_at(15,19);assert c.mem[SCENE]==1
    maps.append(tuple(c.vram[7*32:22*32]));gfx.append(tuple(c.vram[0x2800:0x4600]))
    c.taps(0x2000,2);c.mem[REST]=8
    for i in range(4):
        c.mem[CHAP+3]=i;c.mem[PROG+3]=0;c.mem[REST]=8;c.use_at(23,19);assert c.mem[SCENE]==i+2
        assert next(tuple(c.oam[i:i+2]) for i in (0,4) if c.oam[i+2]==100)==anchor(c.mem[ENX],c.mem[ENY])
        maps.append(tuple(c.vram[7*32:22*32]));gfx.append(tuple(c.vram[0x2800:0x4600]));c.taps(0x8000)
    assert len(set(gfx))==6 and len(set(maps))==6
    assert sum(rom)&65535==struct.unpack_from('<H',rom,0x7fde)[0]
    return dict(frames=c.frames,instructions=c.instructions,sha256=hashlib.sha256(rom).hexdigest(),projection_positions=264,scene_maps=6)
if __name__=='__main__':
    if '--baseline' in sys.argv:import build_milestone11 as b
    else:import build_milestone12 as b
    print(test(b))
