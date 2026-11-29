"""Native overhead construction atlas. The GBA's starter terrain and footprints
initialize a mutable map. Each tile is an 8x8 native 4bpp tile, with a separate
cursor palette; no runtime art generation or per-frame full-screen copies."""
import struct
from PIL import Image,ImageDraw
from build_prototype import planar,tile,fonts
from m31_world import terrain,LOTS
BRUSHES=('GRASS','DIRT','SAND','WATER','PLAZA','ROAD','AVENUE','TREE','PINE','BUSH','FLOWERS','ROCK','LAMP','BENCH','FOUNTAIN','CLEAR DECOR','BUILD HOME','BUILD PARK')
LAND=0x800; LOT_RAM=0xa40; COUNT=0xac0; RECORD_SIZE=705
BANK=63; MAP_ADDR=0x9800; TILE_ADDR=0xa000; PAL_ADDR=0xb000; BRUSH_ADDR=0xb040; NEWLOT_ADDR=0xb500; DATA_ADDR=0xc000

def starter(style):
 a=terrain(style);n=len(a);cells=bytearray([112]*576);ls=bytearray([255]*128)
 for y,row in enumerate(a):cells[y*24:y*24+n]=bytes(row)
 for i,(_,x,y,w,h,k) in enumerate(LOTS[style]):
  ls[8*i:8*i+8]=bytes((x,y,w,h,k,0,0,0))
  for yy in range(y,y+h):
   for xx in range(x,x+w):cells[yy*24+xx]=80+i+(16 if k else 0)
 return bytes(cells+ls+bytes((len(LOTS[style]),)))

def color(r,g,b):return r|g<<5|b<<10
P=(color(3,5,9),color(6,9,13),color(7,16,7),color(12,23,11),color(17,10,5),color(24,20,10),color(7,16,28),color(10,12,15),color(17,19,21),color(24,25,25),color(28,25,17),color(20,8,5),color(24,26,31),color(4,10,5),color(31,25,6),color(31,31,31))
# Color index 1 is the border; selected cell uses a high contrast gold border.
SEL_P=(P[0],P[14],*P[2:])

def art():
 out=bytearray()
 for v in range(128):
  im=Image.new('P',(8,8),1);d=ImageDraw.Draw(im)
  if v<72 and v&7<7:
   t=v&7;dec=v>>3;fill=(3,4,5,6,9,7,8)[t]
   d.rectangle((1,1,6,6),fill=fill)
   if t==0:d.point((2,3),fill=2);d.point((5,5),fill=2)
   if t==3:d.line((2,3,4,3),fill=12);d.line((4,5,6,5),fill=12)
   if t==4:d.line((1,4,6,4),fill=8);d.line((4,1,4,6),fill=8)
   if t in (5,6):d.line((1,3,6,3),fill=10 if t==5 else 14)
   if dec in (1,2,3):
    d.rectangle((3,4,4,6),fill=4);d.polygon(((1,4),(3,1),(6,4)),fill=13 if dec!=3 else 2);d.point((3,2),fill=3)
   elif dec==4:d.point((2,2),fill=14);d.point((5,5),fill=11);d.point((4,2),fill=15)
   elif dec==5:d.ellipse((2,2,5,5),fill=8,outline=7)
   elif dec==6:d.line((4,1,4,6),fill=7);d.rectangle((3,1,5,2),fill=14)
   elif dec==7:d.rectangle((1,2,6,4),fill=4);d.point((2,5),fill=7);d.point((5,5),fill=7)
   elif dec==8:d.ellipse((1,2,6,6),fill=6,outline=9);d.point((3,3),fill=15)
  elif 80<=v<112:
   community=v>=96;d.rectangle((1,1,6,6),fill=5 if community else 10)
   if community:d.ellipse((2,1,5,5),fill=3,outline=13);d.point((3,6),fill=4)
   else:d.polygon(((1,3),(4,1),(6,3)),fill=11);d.rectangle((2,3,5,6),fill=12);d.point((4,5),fill=7)
  else:d.rectangle((1,1,6,6),fill=0)
  p=list(im.getdata());out.extend(planar([p[i:i+8] for i in range(0,64,8)]))
 return bytes(out)

def words(text,n=32):return struct.pack('<%dH'%n,*(tile(c) for c in text[:n].ljust(n)))
def panel():
 rows=['BORE / NEIGHBORHOOD BUILD','BRUSH: GRASS']+[' '*32 for _ in range(24)]+['A PAINT  X ENTER LOT','L/R BRUSH   B BACK']
 labels={2:'LAND',4:'GRASS',6:'ROADS',8:'TREES',10:'WATER',12:'LOTS',14:'HOME',16:'PARK',19:'D-PAD',20:'MOVE',22:'Y MAP',24:'3X3'}
 for y,s in labels.items():rows[y]=rows[y][:26]+s.ljust(6)
 return b''.join(words(r) for r in rows)
def texts():return b''.join(words('BRUSH: '+s) for s in BRUSHES)
def newnames():return b''.join(words(f'{i+1:02d} / NEW {"PARK" if k else "HOME"} / {"COMMUNITY" if k else "HOME"}') for k in range(2) for i in range(16))
