"""Actual 65816 tests for appearance, SRAM and camera-only transfer savings."""
import sys,struct
from render_m14_preview import Machine
from test_m14_renderer import records
from test_milestone4 import CASH,SCENE,FAMILY,PACK,FOOD,REST,FUN,CLOCK
CHORD=0x2080

def test(b):
    rom,l=b.build();c=Machine(rom,l,apu=False);c.run_to_frame()
    assert 'look_palette' in l,'appearance presets not implemented'
    from build_milestone22 import PALETTES
    from test_m18_voxel import actor_bytes
    def pal():return tuple(struct.unpack('<256H',c.cgram)[240:256])
    def player():return next(p for p in records(c,7) if p[2] in (96,98) and p[1]<224)
    assert (player()[3]>>1)&7==7 and pal()==PALETTES[0][0]
    base=(c.mem[FAMILY],c.mem[PACK],c.mem[FOOD],c.mem[REST],c.mem[FUN],c.mem[CASH]);art=actor_bytes(c)
    for i in range(1,7):
        c.dma_lengths=[];c.taps(CHORD)
        assert c.mem[253]==i%6 and pal()==PALETTES[i%6][c.mem[222]]
        assert art==actor_bytes(c) and not any(n>64 for n in c.dma_lengths)
        assert (c.mem[FAMILY],c.mem[PACK],c.mem[FOOD],c.mem[REST],c.mem[FUN],c.mem[CASH])==base
    c.taps(CHORD);c.taps(CHORD);assert c.mem[253]==2
    # Camera-only change reuses static HUD and does not reset its dirty keys.
    c.mem[FOOD]=3;c.mem[24]=1;c.frame();hud=tuple(c.vram[7:15]);c.dma_lengths=[];c.taps(0x2040)
    lens=list(c.dma_lengths);assert 448 not in lens and 384 not in lens, lens # actor page uses two 192-byte transfers
    assert tuple(c.vram[7:15])==hud and c.mem[253]==2
    assert c.text(1,6,20).strip()=='A NEW MORNING'
    lighting_combinations=set()
    for q,phase in ((44,1),(59,2),(134,3),(149,0)):
        c.mem[88]=q;c.mem[CLOCK]=239;c.frame();assert pal()==PALETTES[2][phase]
        for _ in range(6):
            c.taps(CHORD);look=c.mem[253];assert pal()==PALETTES[look][phase]
            lighting_combinations.add((look,phase))
        assert c.mem[253]==2
    assert len(lighting_combinations)==24
    c.use_at(15,19);assert c.mem[SCENE]==1 and pal()==PALETTES[2][c.mem[222]]
    c.taps(CHORD);assert c.mem[253]==3
    c.mem[CASH]=47;c.taps(0x1000);s=bytes(c.sram)
    d=Machine(rom,l,s,apu=False);d.run_to_frame();assert d.mem[253]==3 and d.mem[CASH]==47
    bad=bytearray(s);slot=bad[0x100]&1;bad[0x110+64*slot+55]^=1
    e=Machine(rom,l,bad,apu=False);e.run_to_frame();assert e.mem[253]==0 and e.mem[CASH]==47
    import build_milestone20 as prev
    orom,ol=prev.build();f=Machine(orom,ol,s,apu=False);f.run_to_frame();assert f.mem[CASH]==47
    f.taps(0x1000);g=Machine(rom,l,bytes(f.sram),apu=False);g.run_to_frame();assert g.mem[CASH]==47
    return dict(frames=sum(q.frames for q in (c,d,e,f,g)),instructions=sum(q.instructions for q in (c,d,e,f,g)),presets=6,lighting_combinations=len(lighting_combinations),camera_hud_bytes_avoided=832,old_save_compatible=True)
if __name__=='__main__':
    if '--baseline' in sys.argv:import build_milestone21 as b
    else:import build_milestone22 as b
    print(test(b))
