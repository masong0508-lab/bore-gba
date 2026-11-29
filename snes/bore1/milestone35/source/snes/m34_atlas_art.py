"""Live 2:1 isometric atlas: disjoint planar fragments, no runtime pixel division."""
import struct,functools
from PIL import Image,ImageDraw
from build_prototype import planar,tile
import m31_world as w
W,H=24,12
N=W*H;OX,OY=128,56;X0,Y0=4,7;TILE=128
PAL=w.PAL4

def cell(px,py):
 u,v=px-OX,py-OY
 return ((4*v+2*u+3)//16,(4*v-2*u+1)//16)
FRAGS=tuple(sorted(set(cell(OX+x,OY+y) for y in range(8) for x in range(8))))
assert len(FRAGS)==7
POINTS=tuple(tuple((x,y) for y in range(8) for x in range(8) if cell(OX+x,OY+y)==f) for f in FRAGS)

def pixel(code,px,py,cx,cy):
 if code>=112:return 1
 u=px-(OX+4*(cx-cy));v=py-(OY+2*(cx+cy))
 if 80<=code<112:return (9 if code<96 else 4) if v==0 or (u+v)%7==0 else (10 if code<96 else 5)
 t=code&7;d=code>>3
 if t>=7:return 1
 c=(4,6,6,8,9,7,7)[t]
 if t==0:c=5 if (u*3+v*5)%9==0 else 4
 elif t==1:c=10 if (u+2*v)%7==0 else 6
 elif t==2:c=10 if (u+v)%5==0 else 6
 elif t==3:c=3 if v==1 and -1<=u<=1 else 8
 elif t==4:c=10 if (u+v)%4==0 else 9
 elif t in (5,6):c=15 if t==6 and u==0 else 9 if t==5 and u==0 and v==1 else 7
 if d in (1,2,3) and abs(u)<=1 and v in (1,2):c=13 if v==1 else 5
 elif d==4 and v==1 and u==0:c=12
 elif d==5 and v==2 and abs(u)<=1:c=7
 elif d==6 and u==0 and v in (1,2):c=15
 elif d==7 and v==2 and abs(u)<=1:c=12
 elif d==8 and abs(u)<=1 and v in (1,2):c=3
 return c
@functools.lru_cache(None)
def fragment(i,code):
 cx,cy=FRAGS[i];p=[[0]*8 for _ in range(8)]
 for x,y in POINTS[i]:p[y][x]=pixel(code,OX+x,OY+y,cx,cy)
 return planar(p)
def lookup():return b''.join(fragment(i,c) for i in range(7) for c in range(128))
def records():
 out=[]
 for ty in range(H):
  for tx in range(W):
   dx=tx-12+2*ty;dy=12-tx+2*ty
   out.append(tuple((dy+y)*24+dx+x if 0<=dx+x<24 and 0<=dy+y<24 else 768 for x,y in FRAGS))
 return tuple(out)
RECORDS=records()
def raster(cells):
 assert len(cells)==576
 return b''.join(bytes(a^b^c^d^e^f^g for a,b,c,d,e,f,g in zip(*(fragment(i,cells[k] if k<576 else 112) for i,k in enumerate(rec)))) for rec in RECORDS)
def panel():
 im=w.page('NEIGHBORHOOD',(),'UP DOWN LOT   A VISIT   Y BUILD');d=ImageDraw.Draw(im);d.rectangle((16,48,239,174),fill=1,outline=3)
 tiles=[];lookup={};words=[]
 for y in range(28):
  for x in range(32):
   if Y0<=y<Y0+H and X0<=x<X0+W:words.append((TILE+(y-Y0)*W+x-X0)|0x1000);continue
   p=[[im.getpixel((x*8+u,y*8+v)) for u in range(8)] for v in range(8)];b=planar(p)
   if b not in lookup:lookup[b]=TILE+N+len(tiles);tiles.append(b)
   words.append(lookup[b]|0x1000)
 assert TILE+N+len(tiles)<896
 return struct.pack('<896H',*words),b''.join(tiles)
def icons():
 buf=bytearray(32*32)
 for i in range(7):
  im=Image.new('P',(16,16),0);d=ImageDraw.Draw(im)
  if i in (0,4,5):
   d.polygon(((2,8),(8,4),(14,8),(14,13),(8,15),(2,11)),fill=9);d.polygon(((8,9),(14,8),(14,13),(8,15)),fill=7);d.polygon(((1,8),(8,1),(15,7),(8,11)),fill=12 if i==0 else 11,outline=13);d.line((8,2,8,10),fill=15);d.line((5,10,5,12),fill=3,width=2);d.line((11,10,11,13),fill=1,width=2)
  elif i==1:
   d.rectangle((7,8,8,14),fill=6);d.polygon(((1,9),(5,1),(9,9)),fill=13);d.polygon(((6,11),(11,2),(15,11)),fill=5);d.line((1,14,6,14),fill=10,width=2)
  elif i==2:
   d.polygon(((1,4),(8,8),(15,4),(15,10),(8,14),(1,10)),fill=7,outline=9);d.line((1,4,8,8,15,4),fill=12,width=2)
  elif i==3:
   d.ellipse((1,7,14,14),fill=8,outline=9);d.line((7,2,7,10),fill=14,width=2);d.line((4,6,10,6),fill=3,width=2)
  else:
   for points in ((0,4,0,0,4,0),(11,0,15,0,15,4),(0,11,0,15,4,15),(11,15,15,15,15,11)):d.line(points,fill=15,width=2)
  for yy in range(2):
   for xx in range(2):
    t=i*2+yy*16+xx;p=[[im.getpixel((xx*8+x,yy*8+y)) for x in range(8)] for y in range(8)];buf[t*32:t*32+32]=planar(p)
 return bytes(buf)
