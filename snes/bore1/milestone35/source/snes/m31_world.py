"""Starter neighborhood data from GBA neighborhood.h at 899950681bfc4ab324ed4e110522c6a59e3285cc.
Exact named initial lot footprints and terrain generator at 24x24 (blank 16x16).
Venue identity, palette cues, props and representative ordinary actions from venues.h.
The native renderer uses the existing SNES world scale; full GBA special systems are not emulated.
"""
import functools,struct
from PIL import Image,ImageDraw
from build_prototype import planar,tile,fonts
import iso_art as iso
import gba_materials as gm
import m29_flow_art as prior
TOWNS=('BOREVILLE','MESA FLATS','PINE COVE','NEW TOWN','BLANK TOWN')
STYLES=('GREEN SUBURB','DESERT TOWN','LAKESIDE','EMPTY LAND','BLANK 16 X 16')
# name,x,y,w,h,kind (0=residential; community types encoded 1+GBA CT_)
LOTS=(
(('YOUR PLACE',1,1,5,5,0),('MAPLE 2',12,0,4,4,0),('MAPLE 4',17,0,6,6,0),('OAK 1',12,5,5,5,0),('OAK 3',18,7,5,4,0),('TOWN PARK',0,12,6,6,1),('CHILL SPOT',7,12,4,4,4),('MAIN SQUARE',7,17,4,4,3),('SKATE PARK',0,19,7,5,2),('OLD TOWN',13,13,10,10,5),('ELM 1',7,0,3,4,0),('ELM 3',0,7,4,3,0),('ELM 5',5,7,5,3,0)),
(('YOUR PLACE',1,1,6,6,0),('MESA 1',10,1,5,5,0),('MESA 3',16,1,4,4,0),('MESA 5',20,1,4,6,0),('CACTUS 2',10,8,6,5,0),('DRY CREEK',0,8,7,6,2),('OASIS',17,9,5,5,4),('OLD MINE',10,16,10,8,5),('TOWN PLAZA',1,17,6,6,3)),
(('YOUR PLACE',0,0,5,5,0),('SHORE 1',6,0,6,4,0),('SHORE 3',6,6,5,5,0),('BIRCH 2',0,6,4,6,0),('HARBOR PARK',0,15,5,6,1),('BOARDWALK',14,15,6,4,3),('CABIN',20,15,4,4,4),('OLD DOCKS',6,17,8,5,5),('RIDGE SKATE',14,20,6,4,2)),
(('YOUR PLACE',2,3,6,6,0),), (('YOUR PLACE',5,5,6,6,0),))
# name, source props, floor material, decorative accent, actions.
# Each action: name, original price, food/energy/hygiene/comfort deltas in GBA 0..100,
# work flag. A small fun gain on entertainment actions adapts GBA's comfort/mood to SNES's existing four needs.
V=(
('TACO BORE','KhKhpl','CREAM CARPET',14,(('CRUNCHY TACO',3,20,0,0,0,0),('BORE RITO SUPREME',6,40,0,0,0,0),('LOADED NACHOS',5,30,0,-2,0,0),('BAJA BLAST OFF',2,0,12,0,0,0))),
('GYM','mmmHHb','CONCRETE',14,(('LIFT WEIGHTS',5,-5,-15,-15,15,0),('SPIN CLASS',8,-8,-20,-20,20,0),('PROTEIN SHAKE',4,15,5,0,0,0),('SAUNA',3,0,5,10,20,0))),
('ARCADE','QvQvVV','TEAL CARPET',13,(('PLAY A CABINET',1,0,-3,0,15,0),('DANCE MACHINE',2,-3,-8,-6,20,0),('FIX THE MACHINES',0,0,-10,-5,0,1))),
('NIGHTCLUB','AAVVUU','BLUE TILE',13,(('DANCE',0,-4,-10,-8,15,0),)),
('GROCERY','bbFFbb','BLUE TILE',12,(('A SNACK',3,15,0,0,0,0),('MUNCHIES AISLE',8,30,0,0,5,0),('STOCK SHELVES',0,0,-12,-6,0,1))),
('BANK','ddhhpl','CREAM CARPET',10,(('WORK THE TELLER',0,0,-10,0,0,1),)),
('HOSPITAL','SSSHpi','BLUE TILE',14,(('GET PATCHED UP',50,0,0,0,10,0),('A CHECKUP',20,0,0,0,10,0),('VOLUNTEER',0,0,-12,0,0,1))),
('CAFE','KhKhcp','WOOD PLANKS',10,(('ESPRESSO',3,0,25,0,0,0),('OAT LATTE',4,5,18,0,5,0),('A PASTRY',3,15,0,0,0,0),('BARISTA SHIFT',0,0,-12,-4,0,1))),
('BAR','hhhyKA','WOOD PLANKS',10,(('KARAOKE',0,0,-5,0,15,0),('DARTS',2,0,-3,0,8,0),('BAR SNACKS',4,15,0,0,0,0))),
('SALON','hhiipl','CREAM CARPET',14,(('MANI PEDI',20,0,0,10,20,0),('SPA DAY',60,0,20,40,40,0))),
('PET SHOP','qqZZpr','GREEN LINO',12,()),
('LIBRARY','bbbbdh','CREAM CARPET',9,(('STUDY',0,-3,-8,0,10,0),('READ A NOVEL',0,0,0,0,10,0),('USE A COMPUTER',0,0,-3,0,5,0),('SHELVE BOOKS',0,0,-10,0,0,1))),
('CASINO','KKvAVh','TEAL CARPET',15,()),
('CINEMA','vCCCCv','WOOD PLANKS',14,(('POPCORN',4,15,0,0,0,0),('USHER SHIFT',0,0,-10,0,0,1))),
('POOL','HHNNpZ','BLUE TILE',13,(('SWIM LAPS',2,-5,-10,15,0,0),('CANNONBALL',0,0,-3,10,8,0),('SUNBATHE',0,0,5,0,15,0),('LIFEGUARD SHIFT',0,0,-12,0,0,1))),
('SPACEPORT','QvVQpl','TEAL CARPET',6,(('ASTRONAUT ICE CREAM',4,15,0,0,0,0),('RIDE THE CENTRIFUGE',10,-10,-8,-10,15,0),('FLIGHT SIMULATOR',0,0,-6,0,10,0),('MISSION CONTROL SHIFT',0,0,-10,0,0,1))),
('DOJO','mmHHpl','WOOD PLANKS',14,(('KATA',0,-4,-12,-8,10,0),('MEDITATE',0,0,5,0,20,0),('TEACH A CLASS',0,0,-12,-6,0,1))),
('SKATE SHOP','bbVQpl','TEAL CARPET',12,(('WATCH SKATE VIDEOS',0,0,-2,0,5,0),('GRIP TAPE ART',15,0,-3,0,10,0),('WORK THE REGISTER',0,0,-10,0,0,1))))

# Five outdoor/community lot templates from neighborhood.h/venues.h. Actions
# are adapted to the SNES life system; they are not full GBA skate physics.
V += (
('TOWN PARK','pNpNpN','GREEN LINO',12,(('RELAX ON A BENCH',0,0,5,0,25,0),('ENJOY THE PARK',0,0,0,0,20,0))),
('SKATE PARK','NmmNNm','CONCRETE',14,(('PRACTICE BALANCE',0,-3,-8,0,20,0),('WATCH SKATERS',0,0,0,0,15,0))),
('TOWN PLAZA','pNqqNp','CREAM CARPET',14,(('RELAX BY FOUNTAIN',0,0,5,0,20,0),('BUY A SNACK',3,20,0,0,0,0))),
('CHILL SPOT','AARUUA','TEAL CARPET',13,(('LISTEN TO MUSIC',0,0,5,0,25,0),('RELAX WITH FRIENDS',0,0,0,0,20,0))),
('OLD TOWN','bbVQpl','WOOD PLANKS',10,(('EXPLORE OLD TOWN',0,0,-3,0,20,0),('REST AT THE SQUARE',0,0,10,0,5,0))))


def terrain(style):
 n=16 if style==4 else 24;rx,ry=((11,11),(8,15),(5,13),(-1,12),(-1,-1))[style];a=[[5 if x==rx or y==ry else (2 if style==1 else 0) for x in range(n)] for y in range(n)]
 def lot(x,y):return any(xx<=x<xx+w and yy<=y<yy+h for _,xx,yy,w,h,k in LOTS[style])
 if style==0:
  for y in range(21,n):
   for x in range(8,11):
    if x+y>=30:a[y][x]=3
 elif style==1:
  for y in range(17,21):
   for x in range(21,24):a[y][x]=3
  for y in range(n):
   for x in range(n):
    if a[y][x]==2 and (x*7+y*3)%11==0:a[y][x]=1
 elif style==2:
  for y in range(n):
   for x in range(n):
    if not lot(x,y) and a[y][x]!=5 and (x-17)**2+(y-6)**2*3//2<34:a[y][x]=3
 r=0x2f6e2b1+style*7919;dens=(70,45,70,25,0)[style]
 for y in range(n):
  for x in range(n):
   r=(r*1103515245+12345)&0xffffffff;v=(r>>16)&255
   if lot(x,y):continue
   if a[y][x]==5:
    if ((x==rx and y%4==2) or (y==ry and x%4==2)) and not (x==rx and y==ry):a[y][x]=4|(6<<3)
   elif a[y][x]!=3 and v<dens:
    d=(1 if v<12 else 5 if v<30 else 3) if style==1 else (2 if v<38 else 1 if v<52 else 5 if v<62 else 3) if style==2 else (1 if v<30 else 2 if v<45 else 3 if v<58 else 4)
    a[y][x]|=d<<3
 if style==0:a[22][7]=2;a[23][7]=2|(5<<3);a[20][9]=7<<3;a[10][4]=4|(8<<3)
 return a

def rgb(r,g,b):return r|(g<<5)|(b<<10)
PAL4=(0,rgb(3,5,11),rgb(8,14,23),rgb(13,23,31),rgb(7,17,7),rgb(11,21,9),rgb(23,19,10),rgb(10,14,17),rgb(8,18,29),rgb(20,24,24),rgb(28,26,20),rgb(29,21,5),rgb(18,8,6),rgb(4,10,4),rgb(27,31,31),rgb(31,26,7))
def smalltext(d,x,y,s,c=14):
 for ch in s:
  for dy,b in enumerate(fonts.get(ch,b'')):
   for dx in range(5):
    if b&(16>>dx):d.point((x+dx,y+dy),fill=c)
  x+=6

def page(title,rows,footer='UP DOWN SELECT / A OK / B BACK'):
 im=Image.new('P',(256,224),1);d=ImageDraw.Draw(im)
 d.rounded_rectangle((7,5,248,215),radius=10,fill=2,outline=3,width=2)
 d.rounded_rectangle((14,12,241,45),radius=7,fill=3,outline=14,width=1)
 smalltext(d,(256-6*len(title))//2,24,title,14)
 for i,row in enumerate(rows):
  y=70+16*i;d.rounded_rectangle((25,y,232,y+12),radius=5,fill=3,outline=14);smalltext(d,32,y+3,row[:32],1)
 smalltext(d,max(8,(256-len(footer)*6)//2),207,footer,14)
 return im

def atlas(style):
 im=page(TOWNS[style],(), 'UP DOWN LOT / A VISIT / X VENUES');d=ImageDraw.Draw(im)
 a=terrain(style);n=len(a);s=4 if n==24 else 6;ox,oy=128,53
 def pt(x,y):return ox+(x-y)*s,oy+(x+y)*s//2
 for y in range(n):
  for x in range(n):
   t=a[y][x];q=(pt(x,y),pt(x+1,y),pt(x+1,y+1),pt(x,y+1));d.polygon(q,fill=(4,6,6,8,9,7,7)[t&7]);
   if t>>3 and t&7 not in (3,5):
    cx,cy=pt(x+.5,y+.5);d.point((int(cx),int(cy)),fill=13 if t>>3 in (1,2,3) else 10)
 for i,(_,x,y,w,h,k) in enumerate(LOTS[style]):
  q=(pt(x,y),pt(x+w,y),pt(x+w,y+h),pt(x,y+h));d.polygon(q,fill=10 if not k else 11,outline=1)
  cx,cy=pt(x+w/2,y+h/2);cx=int(cx);cy=int(cy)
  if not k or k in (4,5):
   # Separate roof and shaded faces, a door and window: no oversized labels.
   bw=min(2.6,w-1.1);bh=min(2.3,h-1.1);bx=x+(w-bw)/2;by=y+(h-bh)/2
   def up(a,b,z=0):u,v=pt(a,b);return (round(u),round(v-z))
   ht=5 if not k else 7
   d.polygon((up(bx+bw,by),up(bx+bw,by+bh),up(bx+bw,by+bh,ht),up(bx+bw,by,ht)),fill=7)
   d.polygon((up(bx,by+bh),up(bx+bw,by+bh),up(bx+bw,by+bh,ht),up(bx,by+bh,ht)),fill=9)
   d.polygon((up(bx,by,ht),up(bx+bw,by,ht),up(bx+bw,by+bh,ht),up(bx,by+bh,ht)),fill=12)
   d.polygon((up(bx,by,ht),up(bx+bw,by,ht),up(bx+bw,by+bh/2,ht+3),up(bx,by+bh/2,ht+3)),fill=11)
   d.line((up(bx+bw/2,by+bh,0),up(bx+bw/2,by+bh,3)),fill=1,width=2)
  elif k==2:
   d.polygon((pt(x+.7,y+.7),pt(x+w-.7,y+.7),pt(x+w-.7,y+h-.7),pt(x+.7,y+h-.7)),fill=7)
   d.line((pt(x+1,y+1),pt(x+w-1,y+1)),fill=12,width=2)
   d.line((pt(x+1,y+h-1),pt(x+w-1,y+h-1)),fill=9,width=2)
  elif k==3:
   d.ellipse((cx-5,cy-4,cx+5,cy+2),fill=8,outline=7);d.line((cx,cy-2,cx,cy-7),fill=14,width=1)
  elif k==1:
   for fx,fy in ((.25,.25),(.75,.25),(.25,.7),(.75,.7)):
    tx,ty=pt(x+w*fx,y+h*fy);tx,ty=int(tx),int(ty);d.ellipse((tx-3,ty-6,tx+3,ty),fill=13);d.point((tx-1,ty-4),fill=5)
  cy+=max(2,int(h*s/4))
  label=str(i+1);d.rectangle((cx-len(label)*3-1,cy-4,cx+len(label)*3,cy+4),fill=1);smalltext(d,cx-len(label)*3,cy-3,label,14)
 # Selection/status wells are dynamically updated by tile DMA; keep clear.
 d.rectangle((12,165,243,201),fill=1,outline=3)
 return im

@functools.lru_cache(maxsize=1)
def menu_assets():
 ims=[page('CREATE NEIGHBORHOOD',STYLES)]+[atlas(i) for i in range(5)]
 for group in range(3):ims.append(page('COMMUNITY VENUES '+str(group+1)+'/3',[v[0] for v in V[group*6:group*6+6]],'LEFT RIGHT PAGE / A VISIT / B BACK'))
 for name,_,_,_,acts in V:
  rows=[f'{a[0]} / {"WORK" if a[-1] else str(a[1])}' for a in acts] if acts else ['SERVICES NOT YET PORTED']
  ims.append(page(name,rows,'A SELECT / B RETURN TO VENUE'))
 groups=[];banks=[];addresses=[];lens=[]
 for start,end in ((0,3),(3,6),(6,9),(9,15),(15,21),(21,27),(27,32)):
  tiles=[];lookup={};maps=[]
  for im in ims[start:end]:
   words=[]
   for y in range(32):
    for x in range(32):
     p=[[im.getpixel((x*8+u,y*8+v)) if y<28 else 1 for u in range(8)] for v in range(8)]
     b,f=min((planar(p),0),(planar([r[::-1] for r in p]),0x4000),(planar(p[::-1]),0x8000),(planar([r[::-1] for r in p[::-1]]),0xc000))
     if b not in lookup:lookup[b]=128+len(tiles);tiles.append(b)
     words.append(lookup[b]|4<<10|f)
    # end row
   addresses.append(0x8000+len(maps)*2048);maps.append(struct.pack('<1024H',*words));banks.append(32+len(groups)+(1 if len(groups)>=6 else 0))
  art=b''.join(tiles);assert len(art)<=0x5000,(start,len(art));lens.append(len(art));groups.append(b''.join(maps).ljust(0x3000,b'\0')+art)
 pal=struct.pack('<16H',*PAL4)+prior.assets()[2][32:]
 return tuple(groups),tuple(banks),tuple(addresses),tuple(lens),pal

# Scene geometry uses exact existing 2:1 camera coordinates and 4bpp palette 1.
# Real world positions: six fixtures in the back row y=9, counter x14..16/y10,
# door (15,19), all remaining cells navigable. Props' shape follows source type.
def room_image(v,view):
 if v>=18:return community_image(v,view)
 name,props,mat,accent,_=V[v];iso.VIEW=view;im=Image.new('P',(256,224),1);d=ImageDraw.Draw(im)
 iso.poly(d,[(3.5,8.5,-4),(27.5,8.5,-4),(27.5,19.5,-4),(3.5,19.5,-4)],2)
 base={'CREAM CARPET':10,'CONCRETE':4,'TEAL CARPET':3,'BLUE TILE':13,'GREEN LINO':11,'WOOD PLANKS':9}[mat];pat=gm.MATS[mat][1]
 for x,y in sorted(((x,y) for x in range(4,28) for y in range(9,20)),key=lambda p:iso.depth(*p)):
  iso.floor_rect(d,x-.5,y-.5,1,1,base);sx,sy=iso.project(x,y)
  for yy in range(sy-3,sy+4):
   for xx in range(sx-6,sx+7):
    u,vv=(xx-sx+2*(yy-sy))/12,(-xx+sx+2*(yy-sy))/12;a,b=((u,vv),(vv,-u),(-u,-vv),(-vv,u))[view]
    if -.5<=a<.5 and -.5<=b<.5 and pat[int((b+.5)*8)][int((a+.5)*8)]!='0':d.point((xx,yy),fill=8 if base in (9,10) else 2 if base in (3,4) else 6)
 fx,fy=iso.FACE[view]
 # Back-facing walls only (cutaway). No false walkable front walls.
 iso.wall(d,3.5 if fx>0 else 27.3,8.5,.2,11);iso.wall(d,3.5,8.5 if fy>0 else 19.3,24,.2)
 for i,ch in enumerate(props):
  x=(5,8,11,19,22,25)[i];y=9
  if ch in 'bFqVvQAd':
   iso.slab(d,x-.42,y-.4,.84,.8,8,(6,3,4) if ch=='F' else (accent,3,4));iso.line(d,[(x-.4,y+.4,4),(x+.4,y+.4,4)],7)
  elif ch in 'CSHhKmpNl':
   iso.slab(d,x-.42,y-.4,.84,.8,3 if ch in 'SKm' else 5,(accent,8,9));iso.line(d,[(x-.4,y+.4,3),(x+.4,y+.4,3)],6)
  else:iso.slab(d,x-.35,y-.35,.7,.7,5,(accent,3,4))
 iso.floor_rect(d,14,9.6,2.9,.8,accent);iso.slab(d,14,9.6,2.9,.8,4,(accent,8,9));iso.marker(d,15,11);iso.marker(d,15,19)
 if name=='POOL':iso.floor_rect(d,18.5,12.5,5,3,13);iso.line(d,[(19,14,0),(23,14,0)],6)
 if name=='GYM' or name=='DOJO':iso.floor_rect(d,18.5,12.5,5,3,accent)
 return im

# A packed collision table for the community geometry. 1 means solid.
COMM_SOLID=(
 frozenset([(x,9) for x in (5,8,11,19,22,25)]+[(14,10),(15,10),(16,10)]+[(7,13),(23,13),(7,16),(23,16)]),
 frozenset([(x,9) for x in range(5,13)]+[(x,9) for x in range(18,26)]+[(14,10),(15,10),(16,10)]),
 frozenset([(x,9) for x in (5,8,11,19,22,25)]+[(14,10),(15,10),(16,10)]+[(7,13),(23,13)]),
 frozenset([(x,9) for x in range(4,28)]+[(14,10),(15,10),(16,10)]+[(8,13),(22,13)]),
 frozenset([(x,y) for x in (5,6,7,23,24,25) for y in (9,10,11)]+[(14,10),(15,10),(16,10)]))
def blocked(v,x,y):
 if v>=18:return (x,y) in COMM_SOLID[v-18]
 return y==9 or (y==10 and 14<=x<=16)

def community_image(v,view):
 kind=v-18;iso.VIEW=view;im=Image.new('P',(256,224),1);d=ImageDraw.Draw(im)
 iso.poly(d,[(3.5,8.5,-4),(27.5,8.5,-4),(27.5,19.5,-4),(3.5,19.5,-4)],2)
 for x,y in sorted(((x,y) for x in range(4,28) for y in range(9,20)),key=lambda p:iso.depth(*p)):
  if kind==0:base=4 if x==15 or y==14 else (11 if (x+y)%2 else 12)
  elif kind==1:base=3 if (x+y)%3 else 4
  elif kind==2:base=14 if abs(x-15)==4 or abs(y-14)==3 else (6 if (x+y)%2 else 4)
  elif kind==3:base=3
  else:base=8 if x==15 or y==14 else 10 if (x+y)%2 else 9
  iso.floor_rect(d,x-.5,y-.5,1,1,base)
 if kind==3:
  fx,fy=iso.FACE[view];iso.wall(d,3.5 if fx>0 else 27.3,8.5,.2,11);iso.wall(d,3.5,8.5 if fy>0 else 19.3,24,.2)
 # Draw actual props at corresponding solid cells, back-to-front.
 for x,y in sorted(COMM_SOLID[kind],key=lambda p:iso.depth(*p)):
  if (x,y) in ((14,10),(15,10),(16,10)):continue
  if kind==0:
   if y==9:iso.tree(d,x,y)
   else:iso.slab(d,x-.45,y-.25,.9,.5,3,(10,8,9));iso.elevated(d,x-.45,y-.25,.9,.1,3,6,(10,8,9))
  elif kind==1:
   # Raised rails and ramp wedges, kept on the solid edge cells.
   ht=2+abs(x-(9 if x<15 else 22))
   iso.slab(d,x-.5,y-.45,1,.9,ht,(6,4,3));iso.line(d,[(x-.5,y,ht),(x+.5,y,ht)],14)
  elif kind==2:
   if y==9 and x in (5,11,19,25):iso.tree(d,x,y)
   else:iso.slab(d,x-.45,y-.3,.9,.6,3,(9,8,10))
  elif kind==3:
   if y==9:iso.slab(d,x-.46,y-.4,.92,.8,7 if x%3==0 else 4,(13,3,4));iso.line(d,[(x-.4,y+.4,4),(x+.4,y+.4,4)],15)
   else:iso.slab(d,x-.44,y-.44,.88,.88,5,(10,8,9))
  else:
   iso.building(d,x-.5,y-.5,1,1,5+(x%3), (10,8,9))
 if kind==2:
  iso.slab(d,13.5,9.5,3,1,3,(13,6,4));iso.elevated(d,14.6,9.8,.8,.5,3,7,(6,4,5))
 elif kind==0:
  iso.slab(d,13.5,9.5,3,1,3,(10,8,9));iso.elevated(d,13.5,9.5,3,.15,3,6,(10,8,9))
 else:iso.slab(d,13.5,9.5,3,1,4,(14 if kind==1 else 10,8,9))
 iso.marker(d,15,11);iso.marker(d,15,19)
 return im

@functools.lru_cache(maxsize=1)
def room_banks():
 data=[];addrs=[];lengths=[]
 for v in range(len(V)):
  b=bytearray();dest=iso.WORD_BASE
  for angle in range(4):
   im=room_image(v,angle);tiles=[];seen={};words=[]
   for y in range(7,22):
    for x in range(32):
     px=tuple(im.crop((x*8,y*8,x*8+8,y*8+8)).getdata());f,p=min(gm.variants(px),key=lambda t:t[1]);
     if p not in seen:seen[p]=128+len(tiles);tiles.append(p)
     words.append(seen[p]|1<<10|f)
   art=b''.join(tiles);assert len(art)<8192
   shift=(dest-iso.WORD_BASE)//16;words=[(w&0xfc00)|((w&1023)+shift) for w in words];assert all((w&1023)<1024 for w in words);dest+=len(art)//2;assert dest<=0x6000
   addrs.append(0x8000+len(b));lengths.append(len(art));b.extend(struct.pack('<480H',*words));b.extend(art)
  assert len(b)<=32768,(v,len(b));data.append(bytes(b))
 return tuple(data),tuple(addrs),tuple(lengths)
if __name__=='__main__':
 print('menu',list(map(len,menu_assets()[0])),menu_assets()[3]);print('rooms',len(room_banks()[0]),sum(map(len,room_banks()[0])))
