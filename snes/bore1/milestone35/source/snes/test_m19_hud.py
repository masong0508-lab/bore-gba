"""Check real ROM palette, meter artwork and selective HUD writes."""
import struct,sys
from render_m14_preview import Machine,decode
from test_milestone4 import FOOD,REST,WASH,FUN,SCENE
from build_prototype import tile

def test(b):
    rom,l=b.build();c=Machine(rom,l,apu=False);c.run_to_frame()
    # Count actual writes for a redundant dirty event (no gameplay values change).
    c.mem[24]=1;c.direct_tile_writes=0;c.dma_lengths=[];c.frame()
    redundant=(c.direct_tile_writes,sum(c.dma_lengths))
    assert redundant[0]<=38 and redundant[1]<=32,('redundant HUD transfer',redundant)
    # Needs tiles must be a contiguous, four-pixel-high gauge rather than separate squares.
    vr=struct.pack('<32768H',*c.vram);base=0x4000
    full=decode(vr[base+71*32:base+72*32]);empty=decode(vr[base+72*32:base+73*32])
    assert all(p==1 for p in full[3]) and all(p==3 for p in empty[3]),'meter must have a continuous fill/well'
    pal=struct.unpack('<256H',c.cgram)
    rgb=lambda r,g,b:r|(g<<5)|(b<<10)
    assert pal[1]==rgb(20,25,30) and pal[4]==rgb(5,9,18),'use the GBA HUD label and panel palette'
    # Only the changed bar should upload. Text remains correct after scene rotation.
    c.mem[FOOD]=2;c.mem[24]=1;c.direct_tile_writes=0;c.dma_lengths=[];c.frame();one=(c.direct_tile_writes,sum(c.dma_lengths))
    assert one[0]<=54 and one[1]<=32,('single need HUD transfer',one)
    assert all((x>>10)&7==4 for x in c.vram[2*32+7:2*32+15])
    assert [(x&1023) for x in c.vram[2*32+7:2*32+15]]==[71,71]+[72]*6
    c.mem[REST]=5;c.mem[24]=1;c.frame();assert all((x>>10)&7==3 for x in c.vram[2*32+23:2*32+31])
    c.taps(0x2040)
    assert [(x&1023) for x in c.vram[2*32+7:2*32+15]]==[71,71]+[72]*6
    assert c.text(1,1,23).strip()=='EAT AT THE FRIDGE'
    assert c.text(1,4,30).strip()=='THE DIPPER MAN'
    c.use_at(7,10);assert c.text(1,1,23).strip()=='REPORT TO MISSION DESK'
    c.use_at(15,19);assert c.mem[SCENE]==1 and c.text(1,1,23).strip()=='REPORT TO MISSION DESK'
    # Lighting must not alter HUD text or meter color palettes.
    for q in (44,59,134,149):
        c.mem[88]=q;c.mem[11]=239;c.frame()
        assert struct.unpack('<256H',c.cgram)[:16]==pal[:16]
    return dict(frames=c.frames,instructions=c.instructions,unchanged_direct_writes=redundant[0],unchanged_dma_bytes=redundant[1],one_need_direct_writes=one[0],one_need_dma_bytes=one[1])

if __name__=='__main__':
    if '--baseline' in sys.argv:import build_milestone18 as b
    else:import build_milestone19 as b
    print(test(b))
