"""M20: actual emitted OAM furniture palettes, directional art, fixture collisions."""
import struct,sys
from render_m14_preview import Machine
from test_m14_renderer import records
from test_iso_camera import expected
from test_milestone4 import PX,PY,SCENE,CLOCK
from build_milestone2 import OLDX,OLDY

TABLE_IDS=(110,72,74,76)
FIXTURES={(6,9),(23,9),(6,18),(22,18)}

def test(b):
    rom,l=b.build();c=Machine(rom,l,apu=False);c.run_to_frame()
    assert 'furniture_light_palettes' in l, 'GBA furniture needs dedicated RGB555 palettes'
    from gba_furniture_art import PHASES,object_tiles,art_stats,indexed
    assert len(rom)==524288
    c.mem[88]=59;c.mem[CLOCK]=239;c.frame()
    assert tuple(struct.unpack('<256H',c.cgram)[176:240])==PHASES[2]
    assert struct.pack('<4096H',*c.vram[0x6000:0x7000])==object_tiles()
    def sprite(t):return next(r for r in records(c,7) if r[2]==t)
    for v in range(4):
        assert c.mem[98]==v
        for t,p in [(192+4*v,3),(128+4*v,4),(4*v,5),(102+2*v,6),(TABLE_IDS[v],6)]:assert (sprite(t)[3]>>1)&7==p,(v,t,sprite(t))
        c.taps(0xa000);assert (sprite(102+2*v)[3]>>1)&7==2
        c.taps(0x40);assert (sprite(TABLE_IDS[v])[3]>>1)&7==2
        c.taps(0x8000);c.taps(0x2040)
    for q,p in ((134,3),(149,0),(44,1),(59,2)):
        c.mem[88]=q;c.mem[CLOCK]=239;c.frame();assert tuple(struct.unpack('<256H',c.cgram)[176:240])==PHASES[p]
    # All fixed art and all legal editor placements remain inside the scene,
    # including after camera rotation. The test uses the emitted projection.
    bounds=0
    for kind,places in [("FRIDGE",[(6,9)]),("BED",[(23,9)]),("BATH",[(6,18)]),("SOFA",[(x,y) for x in range(10,22) for y in range(11,18)]),("TABLE",[(x,y) for x in range(10,22) for y in range(11,18)])]:
        for v in range(4):
            im=indexed(kind,v);bb=im.getbbox();off=(im.width-16)//2
            for x,y in places:
                a,d=expected(v,x,y);r=(a-off+bb[0],d-2*off+bb[1],a-off+bb[2],d-2*off+bb[3]);assert 0<=r[0]<r[2]<=256 and 56<=r[1]<r[3]<=176,(kind,v,x,y,r);bounds+=1
    # Test every home cell by exercising the cartridge's actual move_accept.
    c.mem[OLDX]=15;c.mem[OLDY]=15
    count=0
    for y in range(9,20):
        for x in range(4,28):
            c.mem[PX]=x;c.mem[PY]=y;c.mem[OLDX]=14;c.mem[OLDY]=14;c.stack.append(l['frame']);c.pc=l['move_accept'];c.run_to_frame()
            blocked=(x,y) in FIXTURES|{(c.mem[112],c.mem[113]),(c.mem[114],c.mem[115])}
            assert (c.mem[PX],c.mem[PY])==((14,14) if blocked else (x,y)),(x,y,blocked)
            count+=1
    # Ordinary movement does not upload any new art.
    c.mem[PX]=15;c.mem[PY]=15;c.mem[24]=0;c.mem[217]=0;c.dma_lengths=[]
    for _ in range(4):c.frame(0x100)
    assert all(n<=64 for n in c.dma_lengths)
    return dict(frames=c.frames,instructions=c.instructions,home_cells=count,furniture_bounds=bounds,source_sprite_views=20,**art_stats())
if __name__=='__main__':
    if '--baseline' in sys.argv:import build_milestone19 as b
    else:import build_milestone20 as b
    print(test(b))
