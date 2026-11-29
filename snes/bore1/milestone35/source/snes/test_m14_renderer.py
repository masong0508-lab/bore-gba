"""Native OBJ queue tests: verify actual OAM records, large size bits, art DMA and depth."""
import sys,struct
from test_iso_camera import Machine,expected
from test_milestone4 import PX,PY,SCENE
FIXTURES=((6,9,192,32),(23,9,0,32),(6,18,128,32),(22,18,64,16))

def records(c,n):
    out=[]
    for i in range(n):
        x,y,t,attr=c.oam[4*i:4*i+4];bits=(c.oam[512+i//4]>>(2*(i%4)))&3
        size=32 if bits&2 else 16;x+=256*(bits&1)
        out.append((x,y,t,attr,size,y+size-1))
    return out

def test(b):
    rom,l=b.build();c=Machine(rom,l,apu=False);c.run_to_frame()
    assert c.io[0x2101]==0x63,'requires dedicated native OBJ page, not BG tiles'
    from fixture_art import object_tiles
    art=object_tiles();assert struct.pack('<4096H',*c.vram[0x6000:0x7000])==art
    count=0
    for v in range(4):
        assert c.mem[98]==v
        for px,py in ((4,9),(7,10),(15,15),(24,10),(27,19),(12,12),(19,17),(10,18)):
            c.mem[PX]=px;c.mem[PY]=py;c.stack.append(l['frame']);c.pc=l['sprite'];c.run_to_frame()
            r=records(c,7);assert [p[5] for p in r]==sorted([p[5] for p in r],reverse=True),r
            player=[p for p in r if p[2] in (96,98)];assert len(player)==1 and player[0][:2]==expected(v,px,py)
            for x,y,t,size in FIXTURES:
                index=t+(2 if size==16 else 4)*v;rs=[p for p in r if p[2]==index];assert len(rs)==1,(v,t,r)
                xx,yy=expected(v,x,y);off=(size-16)//2
                assert rs[0][:2]==(xx-off,yy-2*off) and rs[0][4]==size,(v,t,rs[0],(xx-off,yy-2*off))
            count+=1
        c.taps(0x2040)
    c.mem[PX]=15;c.mem[PY]=15;c.use_at(15,19);assert c.mem[SCENE]==1
    if "live_town" in l:assert all(p[1]<224 for p in records(c,7))
    else:assert all(p[1]==240 and p[4]==16 for p in records(c,7)[1:]),records(c,7)
    c.taps(0x2000,2);c.mem[5]=8;c.use_at(23,19);assert c.mem[SCENE]==2
    assert all(p[1]==240 and p[4]==16 for p in records(c,7)[2:])
    # All scene data lives below the dedicated OBJ page.
    assert c.io[0x4304]==0
    return dict(frames=c.frames,instructions=c.instructions,sorted_fixture_positions=count,fixture_views=16,large_sprites=3,art_bytes=len(art))
if __name__=='__main__':
    if '--baseline' in sys.argv:import build_milestone13 as b
    else:import build_milestone14 as b
    print(test(b))
