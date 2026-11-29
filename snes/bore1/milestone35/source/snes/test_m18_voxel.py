"""Actual cartridge OBJ art must rotate with the camera, not merely change position."""
import struct,sys
from render_m14_preview import Machine
from test_milestone4 import SCENE,PX,PY

def actor_bytes(c):
    return b''.join(struct.pack('<96H',*c.vram[p:p+96]) for p in (0x6600,0x6700))
def test(b):
    rom,l=b.build();c=Machine(rom,l,apu=False);c.run_to_frame()
    seen=[]
    for v in range(4):
        seen.append(actor_bytes(c));c.taps(0x2040)
    assert len(set(seen))==4,'camera rotation must turn voxel faces and clothes'
    from gba_voxel_art import actor_page
    assert seen==[actor_page(v) for v in range(4)]
    c.dma_count=0;c.dma_lengths=[]
    for _ in range(4):c.frame(0x100)
    assert all(x<=64 for x in c.dma_lengths),'walking must not upload voxel art'
    c.use_at(15,19);assert c.mem[SCENE]==1
    for v in range(4):
        assert actor_bytes(c)==actor_page(v);c.taps(0x2040)
    c.taps(0x2040);c.use_at(15,19);assert c.mem[SCENE]==0 and actor_bytes(c)==actor_page(1)
    return dict(frames=c.frames,instructions=c.instructions,actor_views=4,home_and_town=True)
if __name__=='__main__':
    import build_milestone17 as b
    if '--new' in sys.argv:import build_milestone18 as b
    print(test(b))
