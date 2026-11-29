"""Lossless zoomed atlas tiles, and more detailed 32px lot models.
Each original 8px terrain tile expands to four 8px SNES tiles, in quadrant
order. Exactly the same live terrain is used for overview and close-up.
"""
import struct,functools
from PIL import Image,ImageDraw
from build_prototype import planar
import m34_atlas_art as a
import m33_land_art as land
BANK=29;MAP=0xb800;LEFT=0xc000;RIGHT=0xc100;FOCUSX=0xc200;FOCUSY=0xc300;ICONS=0xc400;OVERVIEW=0xd800
@functools.lru_cache(None)
def expand(t):
 # Expand the bitplanes directly; no color quantization or filtering.
 out=bytearray()
 for y in (0,8):
  for lut in (0,1):
   for plane in (0,16):
    for i in range(y,y+8,2):
     row=bytes((double(t[plane+i],lut),double(t[plane+i+1],lut)))
     out+=row*2
 return bytes(out)
def double(v,right):
 n=(v&15) if right else v>>4
 return sum(3<<(2*i) for i in range(4) if n>>i&1)
def mapdata(zoom=True):
 # Preserve all panel tiles and native text; change only the atlas tile order.
 m=list(struct.unpack('<896H',a.panel()[0]))
 if zoom:
  for y in range(12):
   for x in range(24):m[(a.Y0+y)*32+a.X0+x]=0x1000+a.TILE+(y//2*12+x//2)*4+(y%2)*2+x%2
 hint='L OUT / SEL D-PAD PAN' if zoom else 'R CLOSE UP  /  Y BUILD'
 from build_prototype import tile
 m[20*32+2:20*32+30]=[tile(c) for c in hint.ljust(28)]
 return struct.pack('<896H',*m)
def focus_x(v):return min(12,max(0,(v+8-32)//8-6))
def focus_y(v):return min(6,max(0,(v+8-56)//8-3))
@functools.lru_cache(None)
def zoom_seeds():
 return tuple(b''.join(expand(d[i:i+32]) for i in range(0,len(d),32)) for d in (a.raster(land.starter(k)[:576]) for k in range(5)))

def icon_tile(i):return 64+4*(i%4)+64*(i//4)
def icons():
 # 32px native OBJ models. Each model has front/side/roof faces, details
 # distinct from the overview icons. Pixel art stays in the original palette.
 out=bytearray(4096)
 for i in range(7):
  im=Image.new('P',(32,32),0);d=ImageDraw.Draw(im)
  def poly(points,c):d.polygon(points,fill=c)
  def line(points,c,w=1):d.line(points,fill=c,width=w)
  if i==6:
   for p in [(0,8,0,0,8,0),(23,0,31,0,31,8),(0,23,0,31,8,31),(23,31,31,31,31,23)]:line(p,15,2)
  elif i in (0,4,5):
   # Foundation, broad windowed faces, pitched roof and doorway.
   poly(((2,19),(16,12),(30,19),(16,28)),6)
   poly(((4,14),(16,20),(16,27),(4,21)),10);poly(((16,20),(28,14),(28,21),(16,27)),9)
   if i==0:
    poly(((2,14),(15,3),(30,14),(16,21)),12);poly(((15,3),(30,14),(16,21)),7);line((15,3,16,20),15);line((3,14,16,21,29,14),13)
   else:
    poly(((3,13),(16,6),(29,13),(16,20)),11 if i==4 else 12);line((3,13,16,20,29,13),15)
    if i==5:poly(((9,11),(16,2),(23,11),(16,15)),12);line((16,2,16,15),15)
   for x,y in ((7,18),(12,20),(19,20),(24,17)):
    poly(((x,y),(x+2,y+1),(x+2,y+4),(x,y+3)),8);line((x,y,x+2,y+1),14)
   poly(((18,23),(21,21),(21,26),(18,28)),1)
   line((14,29,21,25),9,2)
  elif i==1:
   poly(((2,21),(15,14),(29,21),(16,29)),5)
   for x,y in ((8,13),(21,10),(16,20)):
    d.rectangle((x-1,y,x+1,y+6),fill=6);poly(((x-6,y+2),(x,y-9),(x+5,y+2),(x,y+4)),13);poly(((x,y-9),(x+5,y+2),(x,y+4)),5)
   line((3,22,10,26),10,2);line((5,21,12,25),9)
  elif i==2:
   poly(((2,15),(16,22),(30,15),(30,23),(16,30),(2,23)),7);poly(((2,15),(16,22),(30,15),(30,12),(16,19),(2,12)),9);line((2,12,16,19,30,12),12,2);line((4,23,16,29,28,23),3)
   for x,y in ((4,15),(27,15)):line((x,y,x,y-7),14);line((x-3,y-7,x+2,y-7),14)
  elif i==3:
   poly(((1,20),(16,12),(31,20),(16,29)),9);d.ellipse((5,14,26,25),fill=8,outline=3,width=2);d.ellipse((11,17,21,22),fill=14);line((16,18,16,6),14,2);line((11,10,16,6,21,10),8,2)
  t=icon_tile(i)-64
  for yy in range(4):
   for xx in range(4):
    tile=planar([[im.getpixel((xx*8+x,yy*8+y)) for x in range(8)] for y in range(8)])
    p=(t+yy*16+xx)*32;out[p:p+32]=tile
 return bytes(out)
