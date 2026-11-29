"""Independent visibility and path coverage checks for native foreground assets."""
from town_art import town_object,TOWN_OBJECTS
from fixture_art import object_tiles
from test_iso_camera import expected
from walk_harness import TOWN_SOLID,next_direction
from render_m14_preview import Machine,decode
from test_milestone4 import SCENE,PX,PY
from test_m14_renderer import records
import struct

def test(module):
    checks=0
    for k,x,y,_,size in TOWN_OBJECTS:
        for v in range(4):
            a,b=expected(v,x,y);off=(size-16)//2
            x0,y0,x1,y1=town_object(k,v,size).getbbox()
            assert 0<=a-off+x0 and a-off+x1<=256 and 56<=b-2*off+y0 and b-2*off+y1<=176,(k,v,(a-off+x0,b-2*off+y0,a-off+x1,b-2*off+y1))
            checks+=1
    # All action cells can be reached from the entrance with building footprints solid.
    for goal in ((7,10),(24,10),(15,10),(23,19),(7,19)):
        p=(15,15);steps=0
        while p!=goal:
            i=next_direction(p,goal,TOWN_SOLID);dx,dy=((1,0),(-1,0),(0,1),(0,-1))[i];p=(p[0]+dx,p[1]+dy);steps+=1
            assert steps<40 and p not in TOWN_SOLID
    # Exercise the emitted collision subroutine against every town cell,
    # independently derived expected occupancy. No simulated button routing.
    rom,l=module.build();c=Machine(rom,l,apu=False);c.run_to_frame()
    for y in range(9,20):
        for x in range(4,28):
            c.mem[PX]=x;c.mem[PY]=y;c.stack.append(l['frame']);c.pc=l['town_block'];c.run_to_frame()
            assert c.c==int((x,y) in TOWN_SOLID),(x,y,c.c)
    # Foreground scanline capacity: actual native OAM never exceeds hardware
    # object count or 8px sliver limit, across representative scene/camera positions.
    maximum_objects=0;maximum_slivers=0
    for scene in (0,1):
        c.mem[SCENE]=scene
        for v in range(4):
            c.mem[98]=v;c.stack.append(l['frame']);c.pc=l['draw_scene'];c.run_to_frame()
            for x,y in ((4,9),(27,19),(15,15),(7,10),(24,10),(7,19),(23,19)):
                c.mem[PX]=x;c.mem[PY]=y;c.stack.append(l['frame']);c.pc=l['sprite'];c.run_to_frame()
                r=records(c,7)
                for scan in range(224):
                    active=[p for p in r if p[1]<=scan<p[1]+p[4]]
                    maximum_objects=max(maximum_objects,len(active));maximum_slivers=max(maximum_slivers,sum(p[4]//8 for p in active))
    assert maximum_objects<=32 and maximum_slivers<=34
    return dict(frames=c.frames,instructions=c.instructions,art_bounds=checks,collision_cells=264,max_objects_per_scanline=maximum_objects,max_slivers_per_scanline=maximum_slivers)
if __name__=='__main__':
    import build_milestone16 as b
    print(test(b))
