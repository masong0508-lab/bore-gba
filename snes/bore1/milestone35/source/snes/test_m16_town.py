"""Town foreground page switching, collision and contextual action prompts."""
import struct,sys
from render_m14_preview import Machine
from test_iso_camera import expected
from test_m14_renderer import records
from test_milestone4 import SCENE,PX,PY,REST,CASH

def test(b):
    rom,l=b.build();c=Machine(rom,l,apu=False);c.run_to_frame()
    assert c.text(1,22,16).strip()=='D-PAD / A USE','context hint missing'
    c.walk(7,11);assert c.text(1,22,16).strip()=='A: FRIDGE'
    c.walk(13,12);assert c.text(1,22,16).strip()=='A: SOFA'
    c.use_at(15,19);assert c.mem[SCENE]==1
    from town_art import town_tiles,TOWN_OBJECTS
    count=0
    for v in range(4):
        assert c.mem[227]==v+1
        assert struct.pack('<2048H',*c.vram[0x6000:0x6800])==town_tiles(v)
        r=records(c,7);assert [q[5] for q in r]==sorted([q[5] for q in r],reverse=True)
        for kind,x,y,t,size in TOWN_OBJECTS:
            rs=[q for q in r if q[2]==t];assert len(rs)==1
            xx,yy=expected(v,x,y);off=(size-16)//2
            assert rs[0][:2]==(xx-off,yy-2*off) and rs[0][4]==size,(v,kind,rs)
        c.taps(0x2040);count+=1
    c.walk(7,9);cash=c.mem[CASH];c.taps(0x200);assert c.mem[PX]==7 and c.mem[PY]==9,'solid town building footprint'
    assert c.text(1,22,16).strip()=='A: WORK';c.mem[REST]=8;c.taps(0x80);assert c.mem[CASH]>cash
    c.use_at(15,19);assert c.mem[SCENE]==0 and c.mem[227]==0
    from fixture_art import object_tiles
    assert struct.pack('<4096H',*c.vram[0x6000:0x7000])==object_tiles()
    return dict(frames=c.frames,instructions=c.instructions,town_views=count,live_town_objects=6,collision_and_prompt=True)
if __name__=='__main__':
    if '--baseline' in sys.argv:import build_milestone15 as b
    else:import build_milestone16 as b
    print(test(b))
