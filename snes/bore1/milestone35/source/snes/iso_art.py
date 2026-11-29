"""SNES native indexed isometric scene art. 2:1 projection; all geometry in world coordinates.
Static geometry is painter-sorted and compiled into deduplicated 4bpp PPU tiles.
Only movable actors need OAM writes in ordinary play. No framebuffer streaming.
"""
from PIL import Image,ImageDraw
from build_prototype import planar,fonts
import struct,functools
# CGRAM palette 1 (HUD and OBJ keep palette 0). 0 is reserved for transparency.
RGB=[(20,27,35),(28,38,49),(46,61,67),(72,89,90),(95,112,109),(145,161,151),(207,218,201),(244,239,211),(122,88,65),(175,131,91),(211,173,121),(81,119,78),(124,164,100),(71,120,153),(168,74,65),(230,188,82)]
PAL=tuple((r>>3)|((g>>3)<<5)|((b>>3)<<10) for r,g,b in RGB)
X0,Y0=110,33
FIRST=128; WORD_BASE=0x2000+FIRST*16
BANK_BASE=9; CAP=480*32; CHUNK=CAP//2
VIEW=0
# Per-view visible world faces: the positive depth directions.
FACE=((1,1),(1,-1),(-1,-1),(-1,1))

def project(x,y,z=0):
    if VIEW==0:return (round(110+6*(x-y)),round(33+3*(x+y)-z))
    if VIEW==1:return (round(296-6*(x+y)),round(117+3*(x-y)-z))
    if VIEW==2:return (round(128-6*(x-y)),round(210-3*(x+y)-z))
    return (round(-58+6*(x+y)),round(126-3*(x-y)-z))

def depth(x,y):return FACE[VIEW][0]*x+FACE[VIEW][1]*y

def anchor(x,y):sx,sy=project(x,y);return sx-8,sy-15

def poly(d,coords,c):d.polygon([project(*p) for p in coords],fill=c)

def line(d,coords,c,w=1):d.line([project(*p) for p in coords],fill=c,width=w)

def slab(d,x,y,w,h,z,colors):elevated(d,x,y,w,h,0,z,colors)

def elevated(d,x,y,w,h,z0,z1,colors):
    a,b,c=colors; fx,fy=FACE[VIEW]; xface=x+w if fx>0 else x; yface=y+h if fy>0 else y
    poly(d,[(xface,y,z0),(xface,y+h,z0),(xface,y+h,z1),(xface,y,z1)],b)
    poly(d,[(x,yface,z0),(x+w,yface,z0),(x+w,yface,z1),(x,yface,z1)],c)
    poly(d,[(x,y,z1),(x+w,y,z1),(x+w,y+h,z1),(x,y+h,z1)],a)

def floor_rect(d,x,y,w,h,c):poly(d,[(x,y,0),(x+w,y,0),(x+w,y+h,0),(x,y+h,0)],c)

def tiny(d,x,y,text,c=7):
    # 5x7 glyphs from the existing cartridge font. Place with centered signs.
    for i,ch in enumerate(text):
        for j,b in enumerate(fonts.get(ch,b'')):
            for k in range(5):
                if b&(16>>k):d.point((x+i*6+k,y+j),fill=c)

def sign(d,x,y,text,dy=-22):
    a,b=project(x,y);w=len(text)*6-1; a=max(2,min(254-w,a-w//2));b=max(57,min(166,b+dy));d.rectangle((a-1,b-1,a+w,b+7),fill=1);tiny(d,a,b,text)

def marker(d,x,y):
    a,b=project(x,y);d.line([(a-4,b),(a,b+2),(a+4,b),(a,b-2),(a-4,b)],fill=15)

def wall(d,x,y,w,h):
    slab(d,x,y,w,h,16,(6,3,4))
    # Inset baseboard and upper edge, both in world space.
    if h<1:
        line(d,[(x,y+h,3),(x+w,y+h,3)],8)
        line(d,[(x,y+h,15),(x+w,y+h,15)],7)
    else:
        line(d,[(x+w,y,3),(x+w,y+h,3)],8)
        line(d,[(x+w,y,15),(x+w,y+h,15)],7)

def building(d,x,y,w,h,z,colors):
    slab(d,x,y,w,h,z,colors)
    # Windows on both visible walls, all aligned to the same world projection.
    fx,fy=FACE[VIEW]; xf=x+w if fx>0 else x; yf=y+h if fy>0 else y
    for i in range(int(w)):
        for level in range(4,z-3,7):
            poly(d,[(x+i+.2,yf,level),(x+i+.75,yf,level),(x+i+.75,yf,level+3),(x+i+.2,yf,level+3)],13)
    for i in range(int(h)):
        for level in range(4,z-3,7):
            poly(d,[(xf,y+i+.2,level),(xf,y+i+.75,level),(xf,y+i+.75,level+3),(xf,y+i+.2,level+3)],6)
    line(d,[(x,y,z),(x+w,y,z),(x+w,y+h,z),(x,y+h,z),(x,y,z)],7)

def tree(d,x,y):
    slab(d,x-.16,y-.16,.32,.32,9,(9,8,8));a,b=project(x,y,11)
    d.ellipse((a-6,b-6,a+6,b+5),fill=11);d.ellipse((a-5,b-7,a+3,b+1),fill=12);d.point((a-3,b-4),fill=6)

def furniture(d,kind,x,y):
    # Front of a furnishing ends near its action diamond; no invisible offset.
    if kind=='FRIDGE':
        slab(d,x-1.2,y-1.2,1.1,1.1,15,(7,4,6));line(d,[(x-1.2,y-.1,7),(x-.1,y-.1,7)],3);line(d,[(x-.9,y-.1,9),(x-.9,y-.1,12)],3)
    elif kind=='BED':
        slab(d,x-1.8,y-1.7,1.75,1.5,4,(13,8,9));elevated(d,x-1.75,y-1.65,.55,1.4,4,7,(7,5,6));slab(d,x-1.95,y-1.8,.14,1.7,8,(9,8,9))
    elif kind=='BATH':
        slab(d,x-1.8,y-1.3,1.6,1.2,5,(7,4,6));poly(d,[(x-1.6,y-1.1,5),(x-.4,y-1.1,5),(x-.4,y-.3,5),(x-1.6,y-.3,5)],13);line(d,[(x-1.7,y-.3,7),(x-1.5,y-.3,7),(x-1.5,y-.3,5)],5)
    elif kind=='PET':
        slab(d,x-1.4,y-1.1,1.2,.95,3,(9,8,8));a,b=project(x-.8,y-.65,5);d.ellipse((a-3,b-3,a+3,b+2),fill=10);d.polygon([(a-3,b-1),(a-4,b-5),(a-1,b-3)],fill=10);d.polygon([(a+1,b-3),(a+4,b-5),(a+3,b-1)],fill=10);d.point((a+1,b),fill=1)
    elif kind=='SOFA':
        slab(d,x-1.7,y-1,1.5,.9,4,(13,3,13));elevated(d,x-1.7,y-1,1.5,.18,4,9,(13,3,4));slab(d,x-1.7,y-1,.2,.9,7,(13,3,4));slab(d,x-.4,y-1,.2,.9,7,(13,3,4))
    elif kind=='TABLE':
        for dx,dy in ((0,0),(.9,0),(0,.9),(.9,.9)):slab(d,x-1+dx,y-1+dy,.12,.12,4,(9,8,8))
        elevated(d,x-1.15,y-1.15,1.2,1.2,4,6,(10,8,9))
    elif kind=='DOOR':
        floor_rect(d,x-.5,y-.5,1,1,9);line(d,[(x-.5,y+.5,0),(x+.5,y+.5,0)],15)

def scene_image(scene,view=0,live=False):
    global VIEW
    VIEW=view
    im=Image.new('P',(256,224),1); im.putpalette([v for c in RGB for v in c]+[0]*(768-48));d=ImageDraw.Draw(im)
    # Base depth and drop-shadow are in the world plane, not a flat tile rectangle.
    poly(d,[(3.5,8.5,-5),(27.5,8.5,-5),(27.5,19.5,-5),(3.5,19.5,-5)],2)
    fx,fy=FACE[VIEW]; xf=27.5 if fx>0 else 3.5; yf=19.5 if fy>0 else 8.5
    poly(d,[(xf,8.5,0),(xf,19.5,0),(xf,19.5,-4),(xf,8.5,-4)],3)
    poly(d,[(3.5,yf,0),(27.5,yf,0),(27.5,yf,-4),(3.5,yf,-4)],3)
    for x,y in sorted(((x,y) for x in range(4,28) for y in range(9,20)),key=lambda xy:depth(*xy)):
        if scene==0:
            # Different room materials, plus a central rug; all cells project identically.
            c=(9,10)[(x+y)%2] if x<13 else (4,5)[(x+y)%2] if x>19 else (8,9)[(x+y)%2]
            if 13<=x<=18 and 13<=y<=17:c=13 if x in (13,18) or y in (13,17) else 3
            if live>=2:
                if x<=10 and y>=16:c=5 if (x+y)%3 else 4
                elif x>=21:c=5 if y%3 else 4
                elif not (13<=x<=18 and 13<=y<=17):c=10 if y%3==0 else 9
        elif scene==1:
            c=3 if 13<=y<=15 else (4,5)[(x+y)%2] if y in (12,16) else (11,12)[(x//2+y//2)%2]
        elif scene==2:c=(4,5)[(x//3+y//2)%2] if 12<=y<=16 else (11,12)[(x+y)%2]
        elif scene==3:c=(8,9)[(x+y)%2] if (x+y)%5 else 3
        elif scene==4:c=(11,12)[(x//3+y//2)%2] if (x+y)%4 else 9
        else:c=13 if 7<x<24 and 10<y<18 else 3 if (x+y)%2 else 4
        floor_rect(d,x-.5,y-.5,1,1,c)
        if scene==0 and live>=2:
            if c in (9,10):
                line(d,[(x-.5,y-.5,0),(x+.5,y-.5,0)],8)
                if (x+(y%2)*2)%4==0:line(d,[(x-.5,y-.5,0),(x-.5,y+.5,0)],8)
            elif c in (4,5):
                line(d,[(x-.5,y-.5,0),(x+.5,y-.5,0),(x+.5,y+.5,0)],3)
            elif c==3 and (x+y)%3==0:line(d,[(x-.22,y-.15,0),(x+.22,y+.15,0)],13)
        if scene==1 and y==14 and x%3==0:line(d,[(x-.3,y,0),(x+.3,y,0)],15)
    if scene==0:
        # Cutaway perimeter: the two rear walls, with simple framed windows.
        fx,fy=FACE[VIEW]; wy=8.5 if fy>0 else 19.15; wx=3.5 if fx>0 else 27.15
        wall(d,3.5,wy,24,.35);wall(d,wx,8.5,.35,11)
        face=wy+.35 if fy>0 else wy
        for x in (8,16,24):
            poly(d,[(x-1,face,5),(x+1,face,5),(x+1,face,12),(x-1,face,12)],13);line(d,[(x,face,5),(x,face,12)],7)
        objs=[('FRIDGE',7,10),('BED',24,10),('BATH',7,19),('PET',23,19),('DOOR',15,19),('SOFA',12,13),('TABLE',19,15)]
        if live:objs=objs[:5]
        for kind,x,y in sorted(objs,key=lambda a:depth(a[1],a[2])):
            if live<2 or kind=='DOOR':furniture(d,kind,x,y)
        for kind,x,y in objs[:5]:
            marker(d,x,y)
            if live<2 or kind=='DOOR':sign(d,x,y,'TOWN' if kind=='DOOR' else kind,-18 if kind=='DOOR' else -20)
    elif scene==1:
        objs=[('WORK',7,10,19,(6,3,5)),('CLINIC',15,10,15,(7,4,6)),('SHOP',24,10,19,(10,8,9)),('MISSION',23,19,14,(6,3,4))]
        if live<3:
            for name,x,y,z,cs in sorted(objs,key=lambda a:depth(a[1],a[2])):building(d,x-2.2,y-2.1,2.0,1.9,z,cs)
        for x,y in [(5,17),(9,17),(6,19),(9,19),(19,10),(27,17)]:
            if live<3 or (x,y) not in ((5,17),(27,17)):tree(d,x,y)
        # In M16 the cross belongs to the actual foreground building sprite.
        if live<3:
            a,b=project(14,9.9,9);d.rectangle((a-1,b-3,a+1,b+3),fill=14);d.rectangle((a-3,b-1,a+3,b+1),fill=14)
        for name,x,y,_,_ in objs:
            marker(d,x,y);sign(d,x,y,name,2 if live>=3 else -24)
        for name,x,y in [('PARK',7,19),('HOME',15,19)]:marker(d,x,y);sign(d,x,y,name,-10)
    else:
        # Deliberately place scenic props beyond combat cells; no new collision geometry.
        for x in range(5,27,5):
            if scene==2:tree(d,x,8.2)
            elif scene==3:slab(d,x,8,1.5,.8,8,(9,3,8));slab(d,x+.15,8.1,1.2,.65,12,(4,2,3))
            elif scene==4:slab(d,x,8.2,1.6,.7,5,(9,8,8))
            else:slab(d,x,8.1,1.4,.8,6,(14,3,8));line(d,[(x,8.1,8),(x+1.4,8.1,8)],15)
        if scene==5:
            for x,y in ((7,10),(24,10),(7,18),(24,18)):
                # Ring boundary is painted on the ground, not a blocking wall.
                marker(d,x,y)
            line(d,[(7,10,0),(24,10,0),(24,18,0),(7,18,0),(7,10,0)],15)
    return im

@functools.lru_cache(maxsize=48)
def encode(scene,view=0,live=False):
    im=scene_image(scene,view,live); tiles=[]; ids={}; mapwords=[]
    for y in range(7,22):
        for x in range(32):
            p=list(im.crop((x*8,y*8,x*8+8,y*8+8)).getdata());data=planar([p[i:i+8] for i in range(0,64,8)])
            if data not in ids:ids[data]=FIRST+len(tiles);tiles.append(data)
            mapwords.append(0x400|ids[data])
    data=b''.join(tiles);assert len(data)<=CAP,(scene,len(tiles));return tuple(mapwords),data,len(tiles)

def iso_map(a,scene):a[7*32:22*32]=[0]*480

@functools.lru_cache(maxsize=2)
def banks(live=False):
    payloads=[];addresses=[];lengths=[]
    for scene in range(6):
        bank=bytearray()
        for view in range(4):
            words,data,n=encode(scene,view,live);addresses.append(0x8000+len(bank));lengths.append(len(data));bank.extend(struct.pack('<480H',*words));bank.extend(data)
        assert len(bank)<=0x8000,(scene,len(bank));payloads.append(bytes(bank))
    return tuple(payloads),tuple(addresses),tuple(lengths)

# 16x16 native OBJ sprites: colored voxel-style head, lit face and side,
# directional body, alternating foot poses. 0 remains transparent.
ACTOR_PALETTE=[(20,27,35),(240,239,216),(38,43,52),(64,71,83),(86,98,114),(117,127,142),(66,43,32),(238,190,139),(179,125,86),(133,82,56),(91,152,183),(50,96,147),(32,60,104),(74,120,75),(149,76,58),(248,222,178)]
ACTOR_PAL=tuple((r>>3)|((g>>3)<<5)|((b>>3)<<10) for r,g,b in ACTOR_PALETTE)

def actor_art(data):
    data=bytearray(data)
    for index,style in [(96,0),(98,1),(100,2)]:
        im=Image.new('P',(16,16),0);d=ImageDraw.Draw(im)
        # A small shadow, two feet, shaded trousers, angular coat and arms.
        d.ellipse((3,13,13,15),fill=2)
        d.polygon([(5,10),(8,11),(8,14 if style!=1 else 13),(5,14),(4,13)],fill=3)
        d.polygon([(8,11),(11,10),(12,13),(10,15 if style==1 else 14),(8,14)],fill=4)
        d.line([(4,14),(7,14)],fill=2);d.line([(9,14 if style!=1 else 15),(12,14 if style!=1 else 15)],fill=2)
        coat=(10,11,12) if style<2 else (14,9,6)
        d.polygon([(7,7),(12,9),(11,12),(7,13),(4,11),(4,9)],fill=coat[1]);d.polygon([(7,7),(12,9),(9,10),(4,9)],fill=coat[0]);d.polygon([(9,10),(12,9),(11,12),(9,13)],fill=coat[2]);d.line([(4,9),(3,11)],fill=8);d.line([(12,9),(13,11)],fill=7)
        # Block head uses three individually lit planes, not a flat face-on icon.
        d.polygon([(4,2),(8,0),(13,3),(9,5)],fill=9)
        d.polygon([(4,2),(9,5),(9,10),(4,7)],fill=7)
        d.polygon([(9,5),(13,3),(13,7),(9,10)],fill=8)
        d.polygon([(4,2),(8,0),(13,3),(13,4),(9,6),(4,4)],fill=6)
        d.line([(5,4),(8,5)],fill=9);d.point((6,6),fill=2);d.point((8,7),fill=2);d.point((10,6),fill=2);d.line([(6,8),(8,9)],fill=9)
        for dy in range(2):
            for dx in range(2):
                p=list(im.crop((8*dx,8*dy,8*dx+8,8*dy+8)).getdata());t=index+16*dy+dx
                data[t*32:(t+1)*32]=planar([p[i:i+8] for i in range(0,64,8)])
    return bytes(data)

