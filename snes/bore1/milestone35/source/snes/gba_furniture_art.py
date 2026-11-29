"""Original BORE GBA furniture box/texture art adapted to native SNES OBJ.
Reference: masong0508-lab/bore-gba@899950681bfc4ab324ed4e110522c6a59e3285cc,
source/itembake.h (fridge, drawBox, drawObj, outlineSpr), simart.h (bed, shower,
sofa), decorart.h (table), itemids.h (canvas and origin).
The integer rasterizer follows the original texel/face/shadow formulas, then
scales by 3/4 to the SNES's 6:3 world projection. Palette conversion is offline.
"""
from collections import Counter
from functools import lru_cache
from PIL import Image
from build_prototype import planar
from build_milestone18 import object_tiles as m18_tiles
from iso_art import PAL
from light_palettes import tint
from gba_voxel_art import PHASE_PALETTES as OLD_PHASES

KEY=0x8000
IW,IH,IOX,IOY=21,38,10,32

def rgb(r,g,b):return r|g<<5|b<<10
def rgb3(c):return tuple((c>>s)&31 for s in (0,5,10))
def shade(c,n):return rgb(*(v*n//16 for v in rgb3(c)))
def mat(p,*rows):return tuple(map(lambda c:rgb(*c),p)),rows
def one(p,c):return mat(p,c)
def allfaces(m):return (m,)*5

def box(a,b,A,B,z,Z,*m):return (a,b,A,B,z,Z,m)

def items():
    fr=((17,18,21),(31,31,31),(23,24,27),(7,8,12),(28,6,6))
    ff=mat(fr,'aaaaaa','abbbba','abbbba','abbdda','abbdda','abbbba','acccca','abbbba','abbdda','abedda','abbdda','abbdda','abbbba','abbbba','abbbba','aaaaaa')
    fs=mat(fr,'aaaaaa',*(['abbbba']*14),'aaaaaa');ft=mat(fr,'aaaaaa',*(['abbbba']*4),'aaaaaa')
    bed=((10,6,3),(8,12,26),(14,18,29),(30,30,28),(18,11,5))
    wood=one(bed,'e');side=one(bed,'b');bl=mat(bed,'bbbbbb','cccccc','bbbbbb','bbbbbb','cccccc','bbbbbb','bbbbbb');pil=mat(bed,'dddd','dddd');ps=one(bed,'d')
    sh=((24,25,28),(26,30,31),(15,22,27),(30,31,31),(9,9,13))
    tray,frame,head=(one(sh,c) for c in 'dae');wall=mat(sh,*(['cccccccc']*3+['dddddddd'])*4)
    glass=mat(sh,'aaaaaaaa','a......a','a.b....a','a.b....a','a......a','a......a','a....b.a','a....b.a','a......a','a......a','a......a','a.b....a','a.b....a','a......a','a......a','aaaaaaaa')
    so=((12,7,3),(25,17,8),(30,23,12),(19,12,5));back=one(so,'b');armtop=one(so,'c');seat=mat(so,'bbbbbb','bccccb','bccccb','bbbbbb','dddddd');seattop=mat(so,'bbbbbb','bccccb','bccccb','bccccb','bccccb','bbbbbb')
    tb=((8,4,2),(21,13,6),(27,19,10));leg=one(tb,'a');edge=one(tb,'b');top=mat(tb,'aaaaaaaa','abbbbbba','abccccba','abbbbbba','abccccba','abbbbbba','abbbbbba','aaaaaaaa')
    return {
      'FRIDGE':(box(1,1,7,7,0,16,ff,fs,fs,fs,ft),),
      'BED':(box(0,0,8,1,0,10,*allfaces(wood)),box(0,1,8,8,0,3,*allfaces(wood)),box(1,1,7,8,3,5,side,side,side,side,bl),box(2,1,6,3,5,7,ps,ps,ps,ps,pil)),
      'BATH':(box(0,0,8,8,0,2,*allfaces(tray)),box(0,0,8,1,2,16,wall,wall,wall,wall,frame),box(3,1,5,3,12,14,*allfaces(head)),box(0,7,8,8,2,16,glass,frame,glass,frame,frame)),
      'SOFA':(box(0,0,8,2,0,10,back,back,back,back,armtop),box(1,2,7,8,0,5,seat,back,back,back,seattop),box(0,2,1,8,0,7,back,back,back,back,armtop),box(7,2,8,8,0,7,back,back,back,back,armtop)),
      'TABLE':tuple(box(a,b,a+1,b+1,0,6,*allfaces(leg)) for a,b in ((0,1),(7,1),(0,6),(7,6)))+(box(0,1,8,7,6,8,edge,edge,edge,edge,top),)
    }
ITEMS=items()

def rot(r,a,b):return ((a,b),(b,8-a),(8-a,8-b),(8-b,a))[r]
def tex(m,col,row,n):
    pal,rows=m;row=max(0,min(len(rows)-1,row));col=max(0,min(len(rows[row])-1,col));ch=rows[row][col]
    return KEY if ch=='.' else shade(pal[ord(ch)-97],n)

@lru_cache(None)
def source_sprite(kind,r):
    """Same pixel-space face loops and painter/outline as GBA host baker."""
    canvas=[[KEY]*IW for _ in range(IH)];q=[]
    for bx in ITEMS[kind]:
        a,b,A,B,z,Z,m=bx;ua,va=rot(r,a,b);ub,vb=rot(r,A,B)
        q.append((min(ua,ub),min(va,vb),max(ua,ub),max(va,vb),z,Z,bx))
    def behind(a,b):return a[2]<=b[0] or a[3]<=b[1] or a[5]<=b[4]
    def put(x,y,c):
        if c!=KEY and 0<=x<IW and 0<=y<IH:canvas[y][x]=c
    while q:
        k=next((i for i,a in enumerate(q) if not any(i!=j and behind(b,a) and not behind(a,b) for j,b in enumerate(q))),0)
        u0,v0,u1,v1,z0,z1,bx=q.pop(k);a,b,A,B,_,_,m=bx
        ml,mr,mt=m[(-r)&3],m[(1-r)&3],m[4];ht=z1-z0
        for u in range(u0,u1):
            X=IOX+u-v1;yh=IOY-4+((u+v1)>>1)-z1
            for j in range(ht):put(X,yh+1+j,tex(ml,u-u0,j,12))
        for v in range(v1,v0-1,-1):
            X=IOX+u1-v;yh=IOY-4+((u1+v)>>1)-z1
            for j in range(ht):put(X,yh+1+j,tex(mr,v1-v,j,9))
        for X in range(u0-v1,u1-v0+1):
            vlo=max(v0,u0-X);vhi=min(v1,u1-X);ylo=(2*vlo+X+1)>>1;yhi=(2*vhi+X)>>1
            for Y in range(ylo,yhi+1):
                v2=2*Y-X;cv=max(v0,min(v1-1,v2>>1));cu=max(u0,min(u1-1,(v2+2*X)>>1))
                la,lb=((cu,cv),(7-cv,cu),(7-cu,7-cv),(cv,7-cu))[r]
                put(IOX+X,IOY-4+Y-z1,tex(mt,la-a,lb-b,16))
    src=[row[:] for row in canvas]
    for y in range(IH):
        for x in range(IW):
            if src[y][x]==KEY:continue
            if any(not(0<=a<IW and 0<=b<IH) or src[b][a]==KEY for a,b in ((x-1,y),(x+1,y),(x,y-1),(x,y+1))):canvas[y][x]=shade(src[y][x],11)
    return tuple(tuple(row) for row in canvas)

# The SNES camera rotates the world opposite to the GBA item's local facing.
# The shower is at the front wall and faces into the room; other items +y.
# Anchor the source's front floor corner at the OAM foot row, without cropping.
@lru_cache(None)
def scaled(kind,view):
    r=((2 if kind=='BATH' else 0)-view)&3
    s=source_sprite(kind,r);size=16 if kind in ('SOFA','TABLE') else 32
    def nearest(n):return (n*4+1)//3
    out=[]
    for y in range(size):
        sy=IOY+4+nearest(y-(size-1))
        for x in range(size):
            sx=IOX+nearest(x-size//2)
            out.append(s[sy][sx] if 0<=sx<IW and 0<=sy<IH else KEY)
    assert any(x!=KEY for x in out)
    return tuple(out)

def error(a,b):return sum(w*(x-y)**2 for w,x,y in zip((2,3,1),rgb3(a),rgb3(b)))

def make_palette(kinds):
    h=Counter(c for k in kinds for v in range(4) for c in scaled(k,v) if c!=KEY)
    # Greedy minimization of total weighted RGB555 error; existing source
    # colors, not synthetic averages. Deterministic stable tie-breaking.
    selected=[];cost={c:1<<30 for c in h}
    for _ in range(min(15,len(h))):
        choices=[c for c in sorted(h) if c not in selected]
        pick=min(choices,key=lambda p:(sum(n*min(cost[c],error(c,p)) for c,n in h.items()),p))
        selected.append(pick);cost={c:min(cost[c],error(c,pick)) for c in h}
    return (0,)+tuple(selected)+(0,)*(15-len(selected))

GROUPS=(('FRIDGE',),('BATH',),('BED',),('SOFA','TABLE'))
PALETTES=tuple(make_palette(g) for g in GROUPS)
PICK={k:i for i,g in enumerate(GROUPS) for k in g}
PHASES=tuple(tuple(c for pal in PALETTES for c in tint(pal,p)) for p in range(4))
# Selected couch/table uses the same indexes with a warm highlight.
HIGHLIGHT=(0,)+tuple(rgb(*(min(31,v+add) for v,add in zip(rgb3(c),(6,5,2)))) for c in PALETTES[3][1:])
LEGACY_PHASES=tuple(p[:3]+(tint(HIGHLIGHT,i),) for i,p in enumerate(OLD_PHASES))
TABLE_IDS=(110,72,74,76)
SLOTS={'FRIDGE':(192,196,200,204),'BATH':(128,132,136,140),'BED':(0,4,8,12),'SOFA':(102,104,106,108),'TABLE':TABLE_IDS}

def indexed(kind,v):
    pal=PALETTES[PICK[kind]];size=16 if kind in ('SOFA','TABLE') else 32
    im=Image.new('P',(size,size));im.putdata([0 if c==KEY else min(range(1,16),key=lambda i:(error(c,pal[i]),i)) for c in scaled(kind,v)]);return im

@lru_cache(maxsize=1)
def object_tiles():
    data=bytearray(m18_tiles());used=set()
    for kind,ids in SLOTS.items():
        for v,tile in enumerate(ids):
            im=indexed(kind,v);size=im.width//8
            for y in range(size):
                for x in range(size):
                    t=tile+y*16+x;assert t not in used and 0<=t<256 and t not in set(range(96,102))|set(range(112,118))|set(range(64,72))|set(range(80,88));used.add(t)
                    p=list(im.crop((x*8,y*8,x*8+8,y*8+8)).getdata());data[t*32:(t+1)*32]=planar([p[j:j+8] for j in range(0,64,8)])
    return bytes(data)

def art_stats():
    old=new=exact=total=0
    for k in SLOTS:
        for v in range(4):
            pal=PALETTES[PICK[k]]
            for c in scaled(k,v):
                if c==KEY:continue
                total+=1;old+=min(error(c,p) for p in PAL[1:]);e=min(error(c,p) for p in pal[1:]);new+=e;exact+=not e
    return dict(opaque_pixels=total,exact_rgb555_pixels=exact,old_palette_weighted_error=old,new_palette_weighted_error=new,object_page_bytes=len(object_tiles()))
