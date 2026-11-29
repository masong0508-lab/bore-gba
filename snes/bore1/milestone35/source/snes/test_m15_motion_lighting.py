"""Native CPU motion and CGRAM transitions; no full system timing claims."""
import sys,struct
from render_m14_preview import Machine
from test_iso_camera import expected
from test_milestone4 import PX,PY,SCENE,CLOCK,ENX,ENY,REST
from test_m14_renderer import records

def player(c):return next(p for p in records(c,7) if p[2] in (96,98) and p[1]<224)
def rival(c):return next(p for p in records(c,7) if p[2]==100 and p[1]<224)

def test(b):
    rom,l=b.build();c=Machine(rom,l,apu=False);c.run_to_frame()
    assert c.mem[222]==0, 'initial night phase'
    p0=player(c)[:2];c.dma_count=0;c.frame(0x100);p1=player(c)[:2];p2=expected(0,16,15)
    assert c.mem[PX]==16 and p0!=p1!=p2,('must draw a sub-tile motion step',p0,p1,p2)
    assert p1==(p0[0]+2,p0[1]+1);c.frame();assert player(c)[:2]==(p0[0]+4,p0[1]+2);c.frame();assert player(c)[:2]==p2 and not c.mem[217]
    assert c.dma_count==0,'no VRAM DMA for actor interpolation'
    c.frame(0x100);assert c.mem[217];c.taps(0x2040);assert not c.mem[217] and player(c)[:2]==expected(1,c.mem[PX],c.mem[PY]);c.taps(0x2040);c.taps(0x2040);c.taps(0x2040)
    from light_palettes import PHASE_PALETTES
    def colors():return tuple(struct.unpack('<256H',c.cgram))
    before=colors();hud=before[32:80]
    assert before[16:32]==PHASE_PALETTES[0][0]
    for q,phase in ((44,1),(59,2),(134,3),(149,0)):
        c.mem[88]=q;c.mem[CLOCK]=239;c.frame()
        cc=colors();assert c.mem[222]==phase and cc[16:32]==PHASE_PALETTES[phase][0]
        assert cc[128:144]==PHASE_PALETTES[phase][1] and cc[144:160]==PHASE_PALETTES[phase][2] and cc[160:176]==PHASE_PALETTES[phase][3]
        assert cc[32:80]==hud,'needs UI palettes must not dim with scenery'
    # Enter an arena and provoke a real CPU-driven rival movement.
    c.use_at(15,19);c.taps(0x2000,2);c.mem[REST]=8;c.use_at(23,19);assert c.mem[SCENE]==2
    old=(c.mem[ENX],c.mem[ENY]);prev=rival(c)[:2]
    for _ in range(30):
        c.frame()
        if (c.mem[ENX],c.mem[ENY])!=old:break
    assert (c.mem[ENX],c.mem[ENY])!=old and rival(c)[:2]!=prev and rival(c)[:2]!=expected(0,c.mem[ENX],c.mem[ENY]),'rival must interpolate too'
    for _ in range(3):c.frame()
    assert rival(c)[:2]==expected(0,c.mem[ENX],c.mem[ENY]);c.taps(0x8000);assert not c.mem[224]
    return dict(frames=c.frames,instructions=c.instructions,lighting_phases=4,actor_interpolation='2 horizontal, 1 vertical pixel per frame',no_geometry_dma=True)
if __name__=='__main__':
    if '--baseline' in sys.argv:import build_milestone14 as b
    else:import build_milestone15 as b
    print(test(b))
