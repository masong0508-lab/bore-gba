"""Native transparent 16x16 objects; geometry is projected from local world units."""
from PIL import Image, ImageDraw
from build_prototype import planar
from iso_art import RGB
# Palette 2 highlights selection without touching the actual object geometry.
HIGHLIGHT_PAL=tuple((min(31,(r>>3)+5))|(min(31,(g>>3)+5)<<5)|(min(31,(b>>3)+2)<<10) for r,g,b in RGB)

def object_image(kind,view):
    im=Image.new('P',(16,16),0);d=ImageDraw.Draw(im)
    def project(x,y,z):
        u,v=((x,y),(x,-y),(-x,-y),(-x,y))[view]
        if view&1:u,v=v,u
        return round(8+6*(u-v)),round(15+3*(u+v)-z)
    def poly(p,c):d.polygon([project(*q) for q in p],fill=c)
    def slab(x,y,w,h,z0,z1,cs):
        fx,fy=((1,1),(1,-1),(-1,-1),(-1,1))[view];xf=x+w if fx>0 else x;yf=y+h if fy>0 else y
        poly([(xf,y,z0),(xf,y+h,z0),(xf,y+h,z1),(xf,y,z1)],cs[1]);poly([(x,yf,z0),(x+w,yf,z0),(x+w,yf,z1),(x,yf,z1)],cs[2]);poly([(x,y,z1),(x+w,y,z1),(x+w,y+h,z1),(x,y+h,z1)],cs[0])
    # Offset back a little, so 15 is the front foot line for both kinds.
    if kind=='sofa':
        # Seat, wooden feet, arms, and back. Draw components from rear to front.
        parts=[(-.65,-.48,1.25,.75,1,5,(13,3,4)),(-.65,-.48,1.25,.18,5,10,(13,3,4)),(-.65,-.48,.16,.75,5,8,(13,3,4)),(.44,-.48,.16,.75,5,8,(13,3,4)),(-.58,-.22,.98,.4,5,6,(5,4,3))]
        for x,y,w,h,z0,z1,cs in sorted(parts,key=lambda p:project(p[0]+p[2]/2,p[1]+p[3]/2,0)[1]):slab(x,y,w,h,z0,z1,cs)
    else:
        for x,y in ((-.55,-.55),(.43,-.55),(-.55,.43),(.43,.43)):slab(x,y,.13,.13,0,5,(9,8,8))
        slab(-.65,-.65,1.3,1.3,4,6,(10,8,9));poly([(-.4,-.3,6),(.3,-.3,6),(.3,.2,6),(-.4,.2,6)],7)
    return im

def add_live_art(data):
    data=bytearray(data);data.extend(bytes(128*32-len(data)))
    for idx,kind,view in [(102+2*v,'sofa',v) for v in range(4)]+[(110,'table',0)]:
        im=object_image(kind,view)
        for dy in range(2):
            for dx in range(2):
                p=list(im.crop((8*dx,8*dy,8*dx+8,8*dy+8)).getdata());t=idx+16*dy+dx;data[t*32:(t+1)*32]=planar([p[i:i+8] for i in range(0,64,8)])
    return bytes(data)
