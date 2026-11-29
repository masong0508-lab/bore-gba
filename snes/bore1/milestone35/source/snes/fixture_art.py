"""32x32 large native objects and a dedicated 4bpp OBJ tile page."""
import functools
from PIL import Image,ImageDraw
from build_prototype import planar
import iso_art
from live_furniture_art import add_live_art
# World position, first tile, native size and view stride.
FIXTURES=(('FRIDGE',6,9,192,32,4),('BED',23,9,0,32,4),('BATH',6,18,128,32,4),('PET',22,18,64,16,2))

def fixture_image(kind,view,size):
    im=Image.new('P',(size,size),0);d=ImageDraw.Draw(im)
    old_project,old_view=iso_art.project,iso_art.VIEW
    def local(x,y,z=0):
        u,v=((x,y),(-y,x),(-x,-y),(y,-x))[view]
        return round(size//2+6*(u-v)),round(size-4+3*(u+v)-z)
    try:
        iso_art.project=local;iso_art.VIEW=view
        # Centre the original GBA-style object geometry around the physical
        # fixture position; the interaction diamond stays in front of it.
        x,y={'FRIDGE':(.65,.65),'BED':(.90,.85),'BATH':(.90,.65),'PET':(.70,.55)}[kind]
        iso_art.furniture(d,kind,x,y)
    finally:iso_art.project=old_project;iso_art.VIEW=old_view
    return im

@functools.lru_cache(maxsize=1)
def object_tiles():
    data=bytearray(add_live_art(iso_art.actor_art(bytes(128*32))));data.extend(bytes(256*32-len(data)))
    used=set()
    for kind,x,y,first,size,stride in FIXTURES:
        for view in range(4):
            idx=first+stride*view;im=fixture_image(kind,view,size)
            for dy in range(size//8):
                for dx in range(size//8):
                    p=list(im.crop((8*dx,8*dy,8*dx+8,8*dy+8)).getdata());t=idx+16*dy+dx
                    assert t not in used and not 96<=t<128 and t<256;used.add(t)
                    data[t*32:(t+1)*32]=planar([p[i:i+8] for i in range(0,64,8)])
    return bytes(data)
