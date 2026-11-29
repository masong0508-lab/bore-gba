"""Exercise live furniture, camera ordering and editing in the emitted cartridge."""
import sys
from test_iso_camera import Machine,expected
from test_milestone4 import PX,PY,SCENE,FAMILY,PACK,FOOD,FUN,REST
from test_milestone11 import test as timing_test
# Direct page fields for the editor and live furnishings.
CAM=98; EDIT=110; SELECTED=111; SOFAX=112; SOFAY=113; TABLEX=114; TABLEY=115
CHORD=0x2080 # SELECT+B
A=0x80; B=0x8000; X=0x40
# Note: SELECT is high byte 0x20 and B is high byte 0x80, so chord is 0xA000.
CHORD=0xA000

def actor_record(c,tiles):
    for i in range(7 if c.io.get(0x2101)==0x63 else 3):
        r=tuple(c.oam[i*4:i*4+4])
        if r[2] in tiles and r[1]<224:return i,r
    raise AssertionError(('missing live object',tiles,c.oam[:12]))

def check_scene(c):
    p,pr=actor_record(c,(96,98));s,sr=actor_record(c,(102,104,106,108));t,tr=actor_record(c,(110,72,74,76) if "table_views" in c.labels else (110,))
    view=c.mem[CAM]
    assert pr[:2]==expected(view,c.mem[PX],c.mem[PY])
    assert sr[:2]==expected(view,c.mem[SOFAX],c.mem[SOFAY]);assert tr[:2]==expected(view,c.mem[TABLEX],c.mem[TABLEY])
    assert sr[2]==102+2*view
    normal=12 if "table_views" in c.labels else 2
    if "table_views" in c.labels:assert tr[2]==(110,72,74,76)[view]
    assert sr[3]&14==(4 if c.mem[EDIT] and not c.mem[SELECTED] else normal) and tr[3]&14==(4 if c.mem[EDIT] and c.mem[SELECTED] else normal)
    assert [r[1] for _,r in sorted(((p,pr),(s,sr),(t,tr))) ]==sorted([pr[1],sr[1],tr[1]],reverse=True)
    assert len({p,s,t})==3

def test(module):
    rom,l=module.build();c=Machine(rom,l,apu=False);c.run_to_frame()
    assert (c.mem[SOFAX],c.mem[SOFAY],c.mem[TABLEX],c.mem[TABLEY])==(12,12,19,17),'M13 must initialize live furniture coordinates'
    check_scene(c)
    p0=(c.mem[PX],c.mem[PY]);old=(c.mem[SOFAX],c.mem[SOFAY]);pack,fam=c.mem[PACK],c.mem[FAMILY];c.dma_count=0
    c.taps(CHORD);assert c.mem[EDIT]==1 and (c.mem[PACK],c.mem[FAMILY])==(pack,fam)
    c.taps(0x100);assert c.mem[SOFAX]==old[0]+1 and c.mem[SOFAY]==old[1];assert (c.mem[PX],c.mem[PY])==p0
    assert c.dma_count==0 or c.dma_count<20 # small HUD text transfers are allowed
    check_scene(c);c.taps(X);assert c.mem[SELECTED]==1;c.taps(0x200);assert c.mem[TABLEX]==18
    c.taps(B);assert c.mem[EDIT]==0 and (c.mem[SOFAX],c.mem[TABLEX])==(12,19),'cancel restores both items'
    c.taps(CHORD);c.taps(0x100);c.taps(A);assert c.mem[EDIT]==0 and c.mem[SOFAX]==13
    # Movement blocked by live furnishing footprint, but A from adjacent can use it.
    c.walk(12,12);c.mem[REST]=1;c.mem[FUN]=1;c.frame(0);c.taps(0x100);assert c.mem[PX]==12
    c.taps(A);assert c.mem[FUN]==8 and c.mem[REST]>1
    # All orientations share the same moved world coordinate, not a baked graphic.
    for _ in range(4):
        check_scene(c);c.taps(0x2040)
    c.taps(0x2040);c.taps(0x1000);s=bytes(c.sram)
    d=Machine(rom,l,s,apu=False);d.run_to_frame();assert (d.mem[SOFAX],d.mem[SOFAY],d.mem[CAM])==(13,12,1);check_scene(d)
    # Bad furniture extension falls back independently of core state.
    bad=bytearray(s);slot=bad[0x100]&1;bad[0x110+slot*64+48]^=0x80
    e=Machine(rom,l,bad,apu=False);e.run_to_frame()
    if 'load_residences' in l:
        # The newer per-lot record is independent of the old active-room
        # extension, so valid redundant furnishings survive damage to it.
        assert (e.mem[SOFAX],e.mem[SOFAY],e.mem[CAM])==(13,12,0)
        # Invalidate the new record too: the original fallback is still tested.
        bad[0x110+768+slot*256]=0
        f=Machine(rom,l,bad,apu=False);f.run_to_frame()
        assert (f.mem[SOFAX],f.mem[SOFAY],f.mem[CAM])==(12,12,0)
    else:assert (e.mem[SOFAX],e.mem[SOFAY],e.mem[CAM])==(12,12,0)
    # Returning to town must hide both furniture sprites.
    d.use_at(15,19);assert d.mem[SCENE]==1
    if "live_town" in l:assert not any(d.oam[i+2] in ((102,104,106,108,110,72,74,76) if "table_views" in l else (102,104,106,108,110)) for i in range(0,28,4))
    else:assert d.oam[5]==240 and d.oam[9]==240
    return dict(frames=sum(q.frames for q in (c,d,e)),instructions=sum(q.instructions for q in (c,d,e)),passed=['live coordinates','sorted OBJ depth','editor commit and cancel','collision','sofa recovery','four views','layout and camera save','damaged extension fallback','hide furniture outside home'])
if __name__=='__main__':
    if '--baseline' in sys.argv:import build_milestone12 as b
    else:import build_milestone13 as b
    print(test(b))
