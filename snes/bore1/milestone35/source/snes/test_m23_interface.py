"""Native pause/options: exercise actual ROM input, not a Python menu simulation."""
import sys,struct
from render_m14_preview import Machine,decode
from test_milestone4 import SCENE,FOOD,REST,WASH,FUN,CASH,PACK,PX,PY,CLOCK,DAY,FAMILY
from build_milestone2 import TRACK
OPEN=0x3000;UP=0x0800;DOWN=0x0400;A=0x80;B=0x8000

def test(b):
    rom,l=b.build();c=Machine(rom,l,apu=False);c.run_to_frame()
    def snapshot():return tuple(c.mem[x] for x in (PX,PY,FOOD,REST,WASH,FUN,CASH,PACK,DAY,CLOCK,TRACK,FAMILY))
    before=snapshot();c.taps(OPEN)
    assert c.text(2,1,28).strip()=='BORE 1 / PAUSE MENU', 'missing native pause/options screen'
    assert c.mem[255]==1 and c.io[0x212c]==1 and c.io[0x2100]==15
    assert snapshot()==before, 'open chord must not move, save, switch campaign or tick clock'
    for row,name in [(4,'RESUME'),(6,'SAVE GAME'),(8,'DAY LENGTH'),(10,'CAMERA'),(12,'APPEARANCE'),(14,'MUSIC'),(16,'FURNITURE'),(18,'CAMPAIGN')]:
        assert c.text(4,row,12).strip()==name
    assert c.text(17,8,14).strip()=='12 MIN' and c.text(17,12,14).strip()=='CLASSIC'
    c.direct_tile_writes=0;c.dma_lengths=[]
    for _ in range(40):c.frame()
    assert snapshot()==before and (c.direct_tile_writes,sum(c.dma_lengths))==(0,0),'idle menu should not advance life or transfer graphics'
    c.taps(UP);assert c.mem[255]==8
    c.taps(DOWN);assert c.mem[255]==1
    c.direct_tile_writes=0;c.dma_lengths=[];c.taps(DOWN)
    assert c.mem[255]==2 and c.direct_tile_writes==4 and not c.dma_lengths
    assert c.vram[4*32+2]&1023==0 and c.vram[6*32+2]&1023==43
    c.taps(DOWN);c.taps(A);assert c.mem[92]==1 and c.text(17,8,14).strip()=='24 MIN'
    c.taps(DOWN);c.taps(A);assert c.mem[98]==1 and c.text(17,10,14).strip()=='VIEW 2'
    c.taps(DOWN);c.taps(A);assert c.mem[253]==1 and c.text(17,12,14).strip()=='RED'
    c.taps(DOWN);c.mem[72]=0;c.taps(A);assert c.mem[TRACK]==2 and c.text(17,14,14).strip()=='TICKING BOMB'
    c.taps(DOWN,2);c.taps(A);assert c.mem[PACK]==1 and c.text(17,18,14).strip()=='BOREAGOTCHI'
    c.taps(DOWN,2);assert c.mem[255]==2;c.taps(A);assert c.text(2,21,28).strip()=='GAME SAVED'
    c.taps(B);assert not c.mem[255] and c.io[0x212c]==0x11 and c.text(1,0,20).startswith('BORE 1 / YOUR HOME')
    assert c.text(25,23,7).strip()=='24 MIN' and c.text(1,26,30).strip()=='BOREAGOTCHI'
    d=Machine(rom,l,bytes(c.sram),apu=False);d.run_to_frame();assert (d.mem[92],d.mem[253],d.mem[PACK])==(1,1,1)
    # Open via menu and cancel real editor; ensure no entry into editor in town.
    c.taps(OPEN);c.taps(UP,2);assert c.mem[255]==7;c.taps(A);assert not c.mem[255] and c.mem[110]==1;c.taps(B);assert not c.mem[110]
    c.use_at(15,19);assert c.mem[SCENE]==1;c.taps(OPEN);c.taps(UP,2);c.taps(A);assert c.mem[255]==7 and not c.mem[110] and c.text(2,21,28).strip()=='AVAILABLE AT HOME ONLY'
    c.taps(B);assert c.mem[SCENE]==1 and c.io[0x212c]==0x11
    # Check actual glyph tile/panel colors plus unchanged tile-ID semantics.
    pal=struct.unpack('<256H',c.cgram);assert pal[8]==(2|(4<<5)|(9<<10))
    vr=struct.pack('<32768H',*c.vram);glyph=decode(vr[0x4000+32:0x4000+64]);assert 8 in {v for row in glyph for v in row}
    return dict(frames=c.frames+d.frames,instructions=c.instructions+d.instructions,menu_entries=8,idle_writes=0,selection_writes=4,save_roundtrip=True)
if __name__=='__main__':
    if '--baseline' in sys.argv:import build_milestone22 as b
    else:import build_milestone23 as b
    print(test(b))
