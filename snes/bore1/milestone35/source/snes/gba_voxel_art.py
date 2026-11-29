"""Offline 6x4x8 voxel starter models, four camera turns, native OBJ sprites.
BORE GBA source/main.c (89995068): W=6,D=4,H=8, buildLook/bodyPlan,
starter swatches, and top / 12/16 / 9/16 face shading. This is a small
adaptation of the starter humanoid, not the full creature creator.
"""
from PIL import Image,ImageDraw
import functools
from build_prototype import planar
from light_palettes import tint
from iso_art import PAL
from live_furniture_art import HIGHLIGHT_PAL

def shade(c,n):return tuple(v*n//16 for v in c)
def pack(c):return c[0]|c[1]<<5|c[2]<<10
SKIN=(30,23,17);HAIR=(5,3,2);TOP=(8,20,22);BOTTOM=(8,9,20);RIVAL=(28,8,6)
COLORS=((0,0,0),(30,30,30),(3,3,6),shade(BOTTOM,9),shade(BOTTOM,12),BOTTOM,HAIR,SKIN,shade(SKIN,12),shade(SKIN,9),TOP,shade(TOP,12),shade(TOP,9),RIVAL,shade(RIVAL,12),shade(RIVAL,9))
ACTOR_PAL=tuple(map(pack,COLORS))
PHASE_PALETTES=tuple(tuple(tint(p,i) for p in (PAL,ACTOR_PAL,PAL,HIGHLIGHT_PAL)) for i in range(4))
MATERIAL={'skin':(7,8,9),'pants':(5,4,3),'hair':(6,6,6),'shirt':(10,11,12),'rival':(13,14,15),'shoes':(2,2,2)}
# Actual 6x4x8 model coordinates: legs 3, torso 2, head 2, hair cap 1.
# Slight sub-voxel leg shifts give the alternate walk pose without expanding the footprint.
def render(view,style):
    im=Image.new('P',(16,16),0);d=ImageDraw.Draw(im)
    def rot(x,z):
        x-=3;z-=2
        return ((x,z),(-z,x),(-x,-z),(z,-x))[view]
    def p(x,z,y):
        u,v=rot(x,z)
        return round(7.5+1.95*(u-v)),round(14.0+.975*(u+v)-1.52*y)
    def poly(verts,color):d.polygon([p(*q) for q in verts],fill=color)
    # Draw individual exposed voxel faces, ordered back to front. Use the
    # same face shade proportions as the original renderer; no flat icon.
    vox={}
    def fill(x0,x1,z0,z1,y0,y1,m):
        for y in range(y0,y1):
            for z in range(z0,z1):
                for x in range(x0,x1):vox[x,z,y]=m
    shirt='rival' if style==2 else 'shirt'
    fill(2,4,1,3,0,1,'shoes');fill(2,4,1,3,1,3,'pants');fill(2,4,1,3,3,5,shirt)
    fill(1,2,1,2,3,5,'skin');fill(4,5,1,2,3,5,'skin')
    fill(1,2,1,2,4,5,shirt);fill(4,5,1,2,4,5,shirt)
    fill(2,4,1,3,5,7,'skin');fill(2,4,1,3,7,8,'hair');fill(2,4,1,2,6,7,'hair')
    if style==1:
        # Right foot forward, left foot back; top geometry remains unchanged.
        vox.pop((2,2,0),None);vox[2,0,0]='shoes';vox.pop((3,1,0),None);vox[3,3,0]='shoes'
    if style==2:vox[2,1,7]='hair';vox[3,1,7]='hair'
    d.ellipse((3,12,12,15),fill=2)
    fx,fz=((1,1),(1,-1),(-1,-1),(-1,1))[view]
    # Match the GBA painter's ordering on visible diagonals, then altitude.
    faces=[]
    for (x,z,y),m in vox.items():
        a,b,c=MATERIAL[m];u,v=rot(x+.5,z+.5);key=u+v+.55*y
        if (x+fx,z,y) not in vox:
            xx=x+(fx>0);verts=((xx,z,y),(xx,z+1,y),(xx,z+1,y+1),(xx,z,y+1));faces.append((key+.12,0,verts,c if view%2==0 else b))
        if (x,z+fz,y) not in vox:
            zz=z+(fz>0);verts=((x,zz,y),(x+1,zz,y),(x+1,zz,y+1),(x,zz,y+1));faces.append((key+.13,1,verts,b if view%2==0 else c))
        if (x,z,y+1) not in vox:
            verts=((x,z,y+1),(x+1,z,y+1),(x+1,z+1,y+1),(x,z+1,y+1));faces.append((key+.3,2,verts,a))
    for _,__,verts,col in sorted(faces,key=lambda a:a[:2]):poly(verts,col)
    # GBA face decals only on the front of the head, so the rear views
    # do not show eyes or mouths on the back of the skull.
    if fz>0:
        for x in (2.35,3.55):d.point(p(x,3.01,6.25),fill=2)
        d.point(p(3,3.01,5.45),fill=9)
    # Small sleeve/pants seams and front shirt decoration.
    if fz>0:d.point(p(2.6,3.01,4.4),fill=1)
    return im

@functools.lru_cache(maxsize=4)
def actor_page(view):
    # Two contiguous strips in the native 16-tile OBJ stride. Exactly 384 B.
    im=[render(view,s) for s in (0,1,2)];out=bytearray()
    for dy in range(2):
        for a in im:
            for dx in range(2):
                p=list(a.crop((dx*8,dy*8,dx*8+8,dy*8+8)).getdata());out.extend(planar([p[i:i+8] for i in range(0,64,8)]))
    assert len(out)==384
    return bytes(out)

def patch_actor_page(data,view):
    data=bytearray(data);payload=actor_page(view)
    for y,t in enumerate((96,112)):data[t*32:(t+6)*32]=payload[y*192:(y+1)*192]
    return bytes(data)
