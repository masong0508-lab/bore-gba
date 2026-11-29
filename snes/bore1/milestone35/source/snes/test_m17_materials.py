"""Regression: native multi-palette GBA materials + mirror-deduplicated map tiles."""
import struct,sys
from render_m14_preview import Machine,decode
from test_milestone4 import SCENE,CLOCK
from test_iso_camera import expected

def test(b):
    rom,l=b.build(); c=Machine(rom,l,apu=False);c.run_to_frame()
    # Actual emitted tilemaps, not the art generator alone.
    palettes={(v>>10)&7 for v in c.vram[7*32:22*32]}
    assert 5 in palettes and 6 in palettes, ('home must use native wood and tile palettes',palettes)
    assert any(v&0xc000 for v in c.vram[7*32:22*32]), 'flipped tiles must reuse VRAM data'
    assert 'material_light_palettes' in l, 'native lighting must include added palettes'
    from gba_materials import MATERIAL_PALETTES,PHASE_MATERIALS
    for q,phase in ((44,1),(59,2),(134,3),(149,0)):
        c.mem[88]=q;c.mem[CLOCK]=239;c.frame()
        actual=struct.unpack('<256H',c.cgram)[80:128]
        assert actual==PHASE_MATERIALS[phase],(phase,actual)
    count=0
    for scene in range(6):
        for view in range(4):
            c.mem[SCENE]=scene;c.mem[98]=view;c.stack.append(l['frame']);c.pc=l['draw_scene'];c.run_to_frame()
            from gba_materials import encode,banks
            words,art,n,stats=encode(scene,view,3)
            assert tuple(c.vram[224:704])==words
            assert struct.pack('<%dH'%(len(art)//2),*c.vram[0x2800:0x2800+len(art)//2])==art
            assert n==len(art)//32 and stats['raw_unique']>=n
            assert all(((w>>10)&7) in (1,5,6,7) for w in words)
            if scene==1: assert any(((w>>10)&7)==7 for w in words)
            count+=1
    return dict(frames=c.frames,instructions=c.instructions,scene_views=count)
if __name__=='__main__':
    import build_milestone16 as b
    if '--new' in sys.argv:import build_milestone17 as b
    print(test(b))
