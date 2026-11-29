"""Town-specific native OBJ page: four buildings, two trees, shared actors."""
import functools
from PIL import Image,ImageDraw
from build_prototype import planar
import iso_art
# Position, OBJ tile index, native object size. Each view is a separate page.
TOWN_OBJECTS=(('WORK',6,9,0,32),('CLINIC',14,9,4,32),('SHOP',23,9,8,32),('MISSION',22,18,12,32),('TREE',5,17,64,16),('TREE2',27,17,66,16))
FOOTPRINTS=((5,6,8,9),(13,14,8,9),(22,23,8,9),(21,22,17,18))

def town_object(kind,view,size):
    im=Image.new('P',(size,size),0);d=ImageDraw.Draw(im)
    if kind.startswith('TREE'):
        d.ellipse((3,12,13,15),fill=3);d.polygon([(7,7),(9,7),(10,14),(7,14)],fill=8);d.ellipse((1,1,14,11),fill=11);d.ellipse((2,0,12,8),fill=12);d.point((5,2),fill=6);return im
    old_project,old_view=iso_art.project,iso_art.VIEW
    def local(x,y,z=0):
        u,v=((x,y),(-y,x),(-x,-y),(y,-x))[view]
        return round(16+6*(u-v)),round(27+3*(u+v)-z)
    z,cs={'WORK':(12,(6,3,5)),'CLINIC':(15,(7,4,6)),'SHOP':(16,(10,8,9)),'MISSION':(14,(6,3,4))}[kind]
    try:
        iso_art.project=local;iso_art.VIEW=view
        iso_art.building(d,-1,-.95,2,1.9,z,cs)
        if kind=='CLINIC':
            fx,fy=iso_art.FACE[view];x=1 if fx>0 else -1;y=.95 if fy>0 else -.95
            a,b=local(x,0,9);d.rectangle((a-1,b-3,a+1,b+3),fill=14);d.rectangle((a-3,b-1,a+3,b+1),fill=14)
        if kind=='SHOP':
            fx,fy=iso_art.FACE[view];y=.95 if fy>0 else -.95
            iso_art.line(d,[(-1,y,5),(1,y,5)],15,2)
    finally:iso_art.project=old_project;iso_art.VIEW=old_view
    return im

@functools.lru_cache(maxsize=4)
def town_tiles(view):
    # Actor indices remain identical to the home page, so combat can use
    # either tile page; no copy is needed during movement.
    data=bytearray(iso_art.actor_art(bytes(128*32)))
    for kind,x,y,idx,size in TOWN_OBJECTS:
        im=town_object(kind,view,size)
        for dy in range(size//8):
            for dx in range(size//8):
                p=list(im.crop((8*dx,8*dy,8*dx+8,8*dy+8)).getdata());t=idx+16*dy+dx;assert t<96
                data[t*32:(t+1)*32]=planar([p[i:i+8] for i in range(0,64,8)])
    return bytes(data)
