"""M17: BORE GBA floor material port to SNES 4bpp native tilemaps.
Material texels and RGB555 values are from BORE 1 source/floorart.h and
source/wallpapers.h at commit 899950681bfc4ab324ed4e110522c6a59e3285cc.
The source's 8x8 world-aligned sampling is adapted to the SNES 6:3 projection.
All quantization, palette selection and mirror deduplication are offline.
"""
import functools,struct,collections
from PIL import Image,ImageDraw
import iso_art as iso
from build_prototype import planar
from light_palettes import tint

NOISE=('01000200','00020010','20001000','00100020','01000100','00200001','10002000','00010200')
PLANK=('11111111','10020000','10000200','10002000','11111111','02001000','00201000','00001002')
TILE=('11111111','12001200','10001000','10001000','11111111','12001200','10001000','10001000')
CONC=('00000100','02000000','00001000','00000020','00100000','00000002','20000000','00020100')
GRASS=('00100000','00000200','01000010','00000000','00020001','10000000','00001000','00200100')
MATS={
 'WOOD PLANKS':(((20,13,6),(12,7,3),(23,16,8)),PLANK),
 'PALE BIRCH':(((27,23,16),(22,18,12),(29,26,20)),PLANK),
 'CREAM CARPET':(((28,26,22),(25,23,19),(30,29,26)),NOISE),
 'TEAL CARPET':(((6,16,16),(4,12,13),(8,19,19)),NOISE),
 'BLUE TILE':(((9,19,26),(28,29,30),(14,24,29)),TILE),
 'CONCRETE':(((15,15,14),(18,18,17),(12,12,11)),CONC),
 'GRASS':(((8,18,6),(6,14,4),(11,22,8)),GRASS),
 'GREEN LINO':(((12,19,10),(14,22,12),(10,16,8)),NOISE),
}
def rgb555(c):return c[0]|c[1]<<5|c[2]<<10
def rgb8(c):return tuple(v*255//31 for v in c)
def c5(c):return tuple(v>>3 for v in c)
BASE=[c5(c) for c in iso.RGB]
# Each subpalette has common edge/white/backdrop values to preserve mixed tiles.
# Exact GBA RGB555 colors of the selected materials are retained wherever a tile
# can be represented without mixing unrelated material families.
P5=(BASE[0],BASE[1],BASE[2],BASE[3],BASE[6],BASE[7],*MATS['WOOD PLANKS'][0],*MATS['CREAM CARPET'][0],*MATS['PALE BIRCH'][0],BASE[15])
P6=(BASE[0],BASE[1],BASE[2],BASE[3],BASE[6],BASE[7],*MATS['TEAL CARPET'][0],*MATS['BLUE TILE'][0],BASE[8],BASE[9],BASE[13],BASE[15])
P7=(BASE[0],BASE[1],BASE[2],BASE[3],BASE[6],BASE[7],*MATS['CONCRETE'][0],*MATS['GRASS'][0],*MATS['GREEN LINO'][0],BASE[15])
PALETTES={1:tuple(BASE),5:P5,6:P6,7:P7}
MATERIAL_PALETTES=tuple(tuple(map(rgb555,PALETTES[i])) for i in (5,6,7))
PHASE_MATERIALS=tuple(tuple(v for pal in MATERIAL_PALETTES for v in tint(pal,phase)) for phase in range(4))
# Extended indexed working image (offline only). Keep all original art indices
# stable; new texture colors get an additional palette index for exact RGB555.
WORK=BASE[:]
IDX={}
for name,(colors,p) in MATS.items():
    IDX[name]=[]
    for c in colors:
        if c not in WORK:WORK.append(c)
        IDX[name].append(WORK.index(c))
WORK_RGB=[v for c in WORK for v in rgb8(c)]+[0]*(768-3*len(WORK))

def material(scene,x,y):
    if scene==0:
        if 13<=x<=18 and 13<=y<=17:return 'TEAL CARPET'
        if x<=10 and y>=16:return 'BLUE TILE'
        if x>=21:return 'CREAM CARPET'
        if x<=9 and y<=12:return 'PALE BIRCH'
        return 'WOOD PLANKS'
    if scene==1:return 'CONCRETE' if 12<=y<=16 else 'GRASS'
    if scene==2:return 'CONCRETE' if 12<=y<=16 else 'GRASS'
    if scene==3:return 'WOOD PLANKS'
    if scene==4:return 'GREEN LINO' if (x+y)%4 else 'GRASS'
    return 'BLUE TILE' if 7<x<24 and 10<y<18 else 'CONCRETE'

def textured_scene(scene,view,live=3):
    # Scene geometry, collision and foreground anchoring are unchanged. Rasterize
    # the old scene, repaint only the ground during its actual paint pass.
    original_floor,original_line=iso.floor_rect,iso.line
    def textured(d,x,y,w,h,c):
        if w!=1 or h!=1 or x%1!=.5 or y%1!=.5 or not (3.5<=x<=26.5 and 8.5<=y<=18.5):
            return original_floor(d,x,y,w,h,c)
        # floor_rect also draws the door on the home marker; distinguish that
        # pass by its explicit color and by the position after 264 ground tiles.
        if textured.count>=264:return original_floor(d,x,y,w,h,c)
        textured.count+=1
        tx,ty=int(x+.5),int(y+.5);name=material(scene,tx,ty);_,pattern=MATS[name];ids=IDX[name]
        sx,sy=iso.project(tx,ty)
        original_floor(d,x,y,w,h,ids[0])
        for yy in range(sy-3,sy+4):
            for xx in range(sx-6,sx+7):
                # Inverse 2:1 projection, world-aligned across all 4 rotations.
                dx,dy=xx-sx,yy-sy
                u,v=(dx+2*dy)/12,(-dx+2*dy)/12
                a,b=((u,v),(v,-u),(-u,-v),(-v,u))[view]
                if not (-.5<=a<.5 and -.5<=b<.5):continue
                iu,iv=int((a+.5)*8),int((b+.5)*8)
                d.point((xx,yy),fill=ids[int(pattern[iv][iu])])
    textured.count=0
    def lines(d,coords,c,w=1):
        # Replace the old coarse floor planking/grid with the GBA material
        # texels. Preserve markers, window trim, road lines, and arena lines.
        if textured.count<=264 and scene==0 and all(len(p)==3 and p[2]==0 for p in coords) and c in (3,8,13):return
        return original_line(d,coords,c,w)
    try:
        iso.floor_rect=textured;iso.line=lines
        im=iso.scene_image(scene,view,live);assert textured.count==264
    finally:iso.floor_rect=original_floor;iso.line=original_line
    im.putpalette(WORK_RGB)
    return im

# Precompute color-to-palette lookup in RGB555. No quantization at runtime.
# Transparent entry 0 is reserved: no opaque texture pixel becomes transparent.
LOOKUP={}
for p,colors in PALETTES.items():
    def err(a,b):return 2*(a[0]-b[0])**2+3*(a[1]-b[1])**2+(a[2]-b[2])**2
    LOOKUP[p]=tuple(min(((err(c,b),i) for i,b in enumerate(colors) if i),key=lambda x:x[0]) for c in WORK)

def variants(px):
    rows=[px[y:y+8] for y in range(0,64,8)]
    yield 0,planar(rows)
    yield 0x4000,planar([r[::-1] for r in rows])
    yield 0x8000,planar(rows[::-1])
    yield 0xc000,planar([r[::-1] for r in rows[::-1]])

@functools.lru_cache(maxsize=32)
def encode(scene,view=0,live=3):
    im=textured_scene(scene,view,live);tiles=[];seen={};words=[];raw=set();palette_counts=collections.Counter();error=0
    for y in range(7,22):
        for x in range(32):
            p=list(im.crop((x*8,y*8,x*8+8,y*8+8)).getdata());counts=collections.Counter(p)
            # Prefer palette 1 on ties (original scene art), choose exact GBA
            # colors on material-only tiles, and only quantize mixed boundaries.
            e,pal=min((sum(LOOKUP[k][c][0]*n for c,n in counts.items()),k) for k in PALETTES)
            error+=e;palette_counts[pal]+=1
            pixels=tuple(LOOKUP[pal][c][1] for c in p);options=list(variants(pixels));raw.add(options[0][1])
            # Canonical mirrored tile sharing works across palettes, too.
            flip,data=min(options,key=lambda t:t[1]);
            if data not in seen:seen[data]=iso.FIRST+len(tiles);tiles.append(data)
            words.append(seen[data]|(pal<<10)|flip)
    data=b''.join(tiles);assert len(data)<=iso.CAP
    return tuple(words),data,len(tiles),dict(raw_unique=len(raw),unique=len(tiles),palette_counts=dict(palette_counts),weighted_error=error)

@functools.lru_cache(maxsize=4)
def banks(live=3):
    payloads=[];addresses=[];lengths=[]
    for scene in range(6):
        bank=bytearray()
        for v in range(4):
            words,data,_,_=encode(scene,v,3);addresses.append(0x8000+len(bank));lengths.append(len(data));bank.extend(struct.pack('<480H',*words));bank.extend(data)
        assert len(bank)<=0x8000,(scene,len(bank));payloads.append(bytes(bank))
    return tuple(payloads),tuple(addresses),tuple(lengths)
