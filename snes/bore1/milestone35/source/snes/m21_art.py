"""GBA wallpaper material adaptation and new community activity pads.
Source: source/wallpapers.h, commit 899950681bfc4ab324ed4e110522c6a59e3285cc.
Native BG palettes remain the M20 palettes; per-tile quantization and flip sharing
are offline.  All service art is walkable floor art (no false solid geometry).
"""
import functools,collections,struct
import iso_art as iso
import gba_materials as gm
from light_palettes import tint

SERVICES=((11,17,'CAFE', 'A: CAFE'),(19,11,'LIBRARY','A: LIBRARY'),(19,17,'FITNESS','A: FITNESS'))
# Native-size floor pictograms: mug, open book and dumbbell. The full
# venue name appears in the contextual HUD instead of a floating sign.
SERVICE_ICONS={
 'CAFE':('..####.','..#..##','..#..##','..####.','#######'),
 'LIBRARY':('###.###','#.###.#','#..#..#','#..#..#','###.###'),
 'FITNESS':('.#...#.','###.###','#######','###.###','.#...#.'),
}

WALLPAPERS={
 'PEACH STRIPE':(((30,23,18),(31,29,24),(26,16,15)),('11102000',)*8),
 'TEAL PAINT':(((8,20,22),),('00000000',)*8),
 'GREEN TILE':(((10,20,14),(22,24,22),(14,25,18)),gm.TILE),
 'WOOD PANEL':(((18,11,5),(11,6,3),(22,14,7)),('10201000','10001020','10021002','10001000','10201020','10001000','10021002','10001000')),
}
OLD_ENCODE=gm.encode
WORK=list(gm.WORK)
wall_idx={}
for name,(colors,_) in WALLPAPERS.items():
    for shade in (9,12):
        indices=[]
        for rgb in colors:
            c=tuple(v*shade//16 for v in rgb)
            if c not in WORK:WORK.append(c)
            indices.append(WORK.index(c))
        wall_idx[name,shade]=indices
LOOKUP={}
for pal,colors in gm.PALETTES.items():
    def err(a,b):return 2*(a[0]-b[0])**2+3*(a[1]-b[1])**2+(a[2]-b[2])**2
    LOOKUP[pal]=tuple(min(((err(c,b),i) for i,b in enumerate(colors) if i),key=lambda x:x[0]) for c in WORK)

# Render a wall's inward-facing plane, preserving the previous edge treatment.
# Sample the GBA 8x8 texels on the same world-space face in all four rotations.
def scene_image(scene,view,live=3):
    original_wall,original_scene=iso.wall,iso.scene_image
    def wall(d,x,y,w,h):
        original_wall(d,x,y,w,h)
        fx,fy=iso.FACE[view]
        if h<1:
            start=(x,y+h if fy>0 else y);end=(x+w,start[1]);shade=12 if fy>0 else 9
        else:
            start=(x+w if fx>0 else x,y);end=(start[0],y+h);shade=9 if fx>0 else 12
        sx0,sy0=iso.project(*start);sx1,sy1=iso.project(*end)
        if sx0==sx1:return
        for px in range(min(sx0,sx1)+1,max(sx0,sx1)):
            t=(px-sx0)/(sx1-sx0)
            wx=start[0]+(end[0]-start[0])*t;wy=start[1]+(end[1]-start[1])*t
            by=sy0+(sy1-sy0)*t
            # Three room sections; use wall-side coordinates so wallpaper stays
            # attached to its logical room across camera angles.
            if wx<=10 and wy>=15:mat='GREEN TILE'
            elif wx>=21:mat='PEACH STRIPE'
            elif wx<=10:mat='WOOD PANEL'
            else:mat='TEAL PAINT'
            coords=(wx if h<1 else wy)*8
            pattern=WALLPAPERS[mat][1];ids=wall_idx[mat,shade]
            for py in range(round(by)-14,round(by)-3):
                z=int((by-py)*4/3)
                d.point((px,py),fill=ids[int(pattern[z%8][int(coords)%8])])
    try:
        if scene==0:iso.wall=wall
        im=gm.textured_scene(scene,view,live)
    finally:iso.wall=original_wall
    if scene==1:
        # gm.textured_scene restores the global projection view only on the next
        # scene invocation; set explicitly so newly painted pads rotate with it.
        prev=iso.VIEW;iso.VIEW=view
        try:
            from PIL import ImageDraw
            d=ImageDraw.Draw(im)
            for x,y,name,hint in SERVICES:
                # A painted double diamond and a compact name, not an obstacle.
                iso.floor_rect(d,x-.7,y-.7,1.4,1.4,3)
                iso.floor_rect(d,x-.5,y-.5,1,1,13 if name=='LIBRARY' else 9 if name=='CAFE' else 12)
                iso.marker(d,x,y)
                a,b=iso.project(x,y)
                for j,row in enumerate(SERVICE_ICONS[name]):
                    for i,ch in enumerate(row):
                        if ch=='#':d.point((a+i-3,b+j-2),fill=7)
        finally:iso.VIEW=prev
    im.putpalette([v for c in WORK for v in gm.rgb8(c)]+[0]*(768-3*len(WORK)))
    return im

@functools.lru_cache(maxsize=32)
def encode(scene,view=0,live=3):
    if scene>=2:return OLD_ENCODE(scene,view,live)
    im=scene_image(scene,view,live);tiles=[];seen={};words=[];raw=set();pc=collections.Counter();error=0
    for y in range(7,22):
        for x in range(32):
            p=list(im.crop((x*8,y*8,x*8+8,y*8+8)).getdata());counts=collections.Counter(p)
            e,pal=min((sum(LOOKUP[k][c][0]*n for c,n in counts.items()),k) for k in LOOKUP)
            error+=e;pc[pal]+=1;pixels=tuple(LOOKUP[pal][c][1] for c in p)
            options=list(gm.variants(pixels));raw.add(options[0][1]);flip,data=min(options,key=lambda t:t[1])
            if data not in seen:seen[data]=iso.FIRST+len(tiles);tiles.append(data)
            words.append(seen[data]|pal<<10|flip)
    data=b''.join(tiles);assert len(data)<=iso.CAP
    return tuple(words),data,len(tiles),dict(raw_unique=len(raw),unique=len(tiles),palette_counts=dict(pc),weighted_error=error)

@functools.lru_cache(maxsize=4)
def banks(live=3):
    payloads=[];addresses=[];lengths=[]
    for scene in range(6):
        bank=bytearray()
        for v in range(4):
            words,data,_,_=encode(scene,v,live);addresses.append(0x8000+len(bank));lengths.append(len(data));bank.extend(struct.pack('<480H',*words));bank.extend(data)
        assert len(bank)<=0x8000,(scene,len(bank));payloads.append(bytes(bank))
    return tuple(payloads),tuple(addresses),tuple(lengths)
