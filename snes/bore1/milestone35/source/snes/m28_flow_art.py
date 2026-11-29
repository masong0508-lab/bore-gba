"""GBA logo and native tile-based player menu. Original titlelogo.h at 89995068.
No gameplay tiles or source game audio modified. All text is normal SNES glyphs.
"""
import base64,struct,functools
from build_prototype import planar,tile,fonts
from PIL import Image,ImageDraw
import m21_art
LOGO_RLE='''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'''
LOGO_PAL=(2082,7271,1295,1496,2750,5983,16319,32767,28543,6331,5703,16306,4450,2431,30619)
def rgb(r,g,b):return r|(g<<5)|(b<<10)
# BG palette5: original art, with 0 transparent. Palette6: text cards.
PANEL=(rgb(3,5,11),rgb(27,29,31),rgb(10,15,23),rgb(5,9,18),rgb(14,21,30),rgb(18,24,31),rgb(21,26,31),rgb(7,11,19),rgb(5,9,18),rgb(14,21,30),rgb(16,25,31),rgb(31,26,7),rgb(9,27,8),rgb(28,24,5),rgb(31,8,8),rgb(31,31,31))
HEADER=(rgb(3,5,11),rgb(31,26,7),*PANEL[2:8],rgb(3,5,11),*PANEL[9:])
COUNTS=(0,0,6,3,4,6,7,4,8,0,7,3)
PAGES={2:('MAIN MENU', [('PLAY','YOUR LIFE'),('CREATE A BORE','DESIGN A SIM'),('JUKEBOX','MUSIC LIBRARY'),('OPTIONS','SET YOUR GAME'),('EXPANSIONS','STORIES'),('HOW TO PLAY','CONTROLS')]),3:('PLAY',[('CONTINUE','SAVED LIFE'),('NEW PLAYER','BEGIN A LIFE'),('VISIT TOWN','EXPLORE')]),4:('HOW DO YOU START',[('CREATE A BORE','CHOOSE LOOK'),('PRE-MADE BORE','CLASSIC'),('RANDOM BORE','SURPRISE ME'),('STORY MODE','PICK STORY')]),5:('CREATE A BORE',[('CLASSIC','TEAL TOP'),('RED','RED TOP'),('GOLD','GOLD TOP'),('GREEN','GREEN TOP'),('BLUE','BLUE TOP'),('VIOLET','VIOLET TOP')]),6:('JUKEBOX',[('THE DIPPER MAN',''),('THE TICKING BOMB',''),('WHISTLER MAN',''),('GOTTCHO BARRACHO',''),('AN ODE TO SPANISH FLEXICODE',''),('TREE-AGE IN ACTION',''),('GAMEPLAY VOICES','')]),7:('OPTIONS',[('DAY LENGTH',''),('CAMERA VIEW',''),('APPEARANCE',''),('ROOM STYLE','')]),8:('EXPANSIONS',[('BASE GAME',''),('BOREAGOTCHI',''),('LAND BOREFORE TIME',''),('BOREZIES',''),('WORLD WAR BORE',''),('BORTUA FIGHTER',''),('BOREPILOGUE / LEGACY',''),('BORE OUT MAN','')]),10:('PAUSED',[('RESUME LIFE',''),('SAVE GAME',''),('BUILD / BUY',''),('STORY / EXPANSIONS',''),('OPTIONS',''),('JUKEBOX',''),('MAIN MENU','')]),11:('LEAVE THIS LIFE',[('SAVE AND EXIT',''),('EXIT WITHOUT SAVE',''),('BACK','')])}
@functools.lru_cache(maxsize=1)
def assets():
    tiles=[];lookup={}
    def add(pal,p):
        opts=[(planar(p),0),(planar([r[::-1] for r in p]),0x4000),(planar(p[::-1]),0x8000),(planar([r[::-1] for r in p[::-1]]),0xc000)]
        b,f=min(opts)
        if b not in lookup:lookup[b]=128+len(tiles);tiles.append(b)
        return lookup[b]|pal<<10|f
    # Material-preserving isometric town backdrop, darkened to keep the
    # navigation panel legible. Exact original GBA logo in its own palette.
    town=m21_art.scene_image(1,0,live=0).convert('RGB').crop((0,44,256,184)).resize((384,224),Image.Resampling.NEAREST).crop((64,0,320,224))
    town=town.resize((128,112),Image.Resampling.NEAREST).resize((256,224),Image.Resampling.NEAREST).point(lambda x:int(x*.69)).quantize(colors=8,dither=Image.Dither.NONE)
    tpal=town.getpalette();scenic=(0,)+tuple(rgb(*(round(tpal[i*3+j]*31/255) for j in range(3))) for i in range(8))+(0,)*7
    backdrop=[]
    for y in range(28):
        for x in range(32):backdrop.append([[town.getpixel((x*8+u,y*8+v))+1 for u in range(8)] for v in range(8)])
    backdrop.extend([0]*128)
    raw=[]
    for b in base64.b64decode(LOGO_RLE):raw.extend([b>>4]*((b&15)+1))
    raw.extend([0]*(140*56-len(raw)))
    h=2166136261
    for v in raw:h=((h^v)*16777619)&0xffffffff
    assert len(raw)==140*56 and h==0x0d4b5a0d
    logo=[]
    for y in range(7):
        row=[]
        for x in range(18):row.append(add(5,[[raw[(y*8+v)*140+x*8+u] if x*8+u<140 else 0 for u in range(8)] for v in range(8)]))
        logo.append(row)
    # GBA-like beveled light blue controls, dark text, green/gold accent.
    panel=(0,rgb(30,31,31),rgb(2,7,15),rgb(4,9,17),rgb(8,14,23),rgb(11,20,29),rgb(16,24,31),rgb(23,29,31),rgb(9,18,27),rgb(18,26,31),rgb(29,31,31),rgb(7,11,18),rgb(10,25,10),rgb(21,29,9),rgb(30,23,5),rgb(5,13,20))
    header=list(panel);header[1]=rgb(31,26,7);header[8]=panel[3];header[11]=rgb(21,31,8);header=tuple(header)
    def put(a,x,y,s,pal=6):
        assert x>=0 and x+len(s)<=32,(x,y,s)
        a[y*32+x:y*32+x+len(s)]=[tile(c)|(pal<<10) for c in s]
    def center(a,y,s,pal=6):put(a,(32-len(s))//2,y,s,pal)
    def logo_at(a,x,y):
        for r,row in enumerate(logo):a[(y+r)*32+x:(y+r)*32+x+18]=row
    def text(d,x,y,s,c=2):
        for ch in s:
            for dy,b in enumerate(fonts.get(ch,b'')):
                for dx in range(5):
                    if b&(16>>dx):d.point((x+dx,y+dy),fill=c)
            x+=6
    def middle(d,y,s,c=2):text(d,(256-6*len(s))//2,y,s,c)
    def raster(a,im,box,pal=6):
        x0,y0,x1,y1=box
        for y in range(y0//8,y1//8):
            for x in range(x0//8,x1//8):a[y*32+x]=add(pal,[[im.getpixel((x*8+u,y*8+v)) for u in range(8)] for v in range(8)])
    def pill(d,x0,y,x1,label,desc='',main=False):
        d.rounded_rectangle((x0,y,x1,y+13),radius=5,fill=11)
        d.rounded_rectangle((x0,y,x1,y+11),radius=5,fill=6,outline=10)
        d.line((x0+5,y+1,x1-5,y+1),fill=7)
        if main:
            text(d,x0+10,y+3,label,2)
            text(d,x1-6*len(desc)-8,y+3,desc,15)
        else:text(d,x0+5,y+3,label,2)
    data=bytearray()
    for state in range(1,12):
        a=list(backdrop);im=Image.new('P',(256,224),3);d=ImageDraw.Draw(im)
        if state==1:
            # Retain ordinary glyphs for the Start prompt; logo has exact pixels.
            d.rounded_rectangle((32,24,223,112),radius=9,fill=3,outline=6,width=2)
            d.rounded_rectangle((32,136,223,184),radius=8,fill=4,outline=9,width=2)
            raster(a,im,(32,24,224,112));raster(a,im,(32,136,224,184))
            logo_at(a,7,4);center(a,12,'LIFE IS WHAT YOU MAKE IT',7);put(a,8,19,'PRESS START'.center(16));center(a,24,'DIPPINN PRODUCTIONS',7);center(a,26,'BORE 1 / SNES EDITION',7)
        elif state==9:
            d.rounded_rectangle((8,55,247,213),radius=7,fill=4,outline=9,width=2)
            raster(a,im,(8,56,248,216));logo_at(a,7,0);center(a,7,'HOW TO PLAY',7)
            for y,txt in enumerate(('D-PAD   MOVE YOUR BORE','A       USE NEARBY OBJECTS','X       ROTATE THE CAMERA','START   PAUSE AND OPTIONS','','EAT / SLEEP / WASH TO RECOVER','VISIT TOWN FOR WORK AND SHOPS','COMPLETE YOUR STORY GOALS','','SAVE FROM THE PAUSE MENU','KEEP AN EYE ON YOUR NEEDS'),9):put(a,3,y,txt)
            center(a,27,'B BACK',7)
        else:
            head,rows=PAGES[state];logo_at(a,7,0)
            d.rounded_rectangle((8,55,247,212),radius=7,fill=4,outline=9,width=2)
            d.rounded_rectangle((12,59,243,208),radius=5,fill=3,outline=5)
            d.rounded_rectangle((24,56,231,69),radius=5,fill=8,outline=9)
            middle(d,59,head,1)
            for i,(name,desc) in enumerate(rows):
                y=(9+2*i)*8-2
                # All rows are individually drawn with proportional pixel text.
                # Dynamic settings keep their right half in a dark value well.
                pill(d,24,y,231,name,desc,main=bool(desc))
                if state==7:d.rounded_rectangle((143,y+1,233,y+10),radius=4,fill=3,outline=9)
                # Cursor is a separate native tile at x2.
                d.rectangle((16,y+2,23,y+9),fill=3)
            raster(a,im,(8,56,248,216))
            # Dynamic text always uses regular glyphs on a dedicated dark well.
            if state==3:put(a,3,17,'NO SAVED LIFE',7)
            if state==4:put(a,3,19,'NEW LIFE WILL NOT ERASE SAVE',7)
            if state==5:put(a,3,22,'A CHOOSE LOOK AND MOVE IN',7)
            if state==6:put(a,3,23,'A PLAY  /  X VOICE PREVIEW',7);put(a,3,24,'MUSIC PLAYS IN THE WORLD',7)
            if state==10:put(a,3,24,'YOUR LIFE IS PAUSED',7)
            if state==11:put(a,3,17,'UNSAVED CHANGES WILL BE LOST',7)
            center(a,27,'UP DOWN SELECT   A OK   B BACK',7)
        a=[add(4,v) if isinstance(v,list) else v for v in a]
        data.extend(struct.pack('<1024H',*a))
    print('tiles',len(tiles))
    assert len(tiles)<768,len(tiles)
    return bytes(data),b''.join(tiles),struct.pack('<64H',*scenic,0,*LOGO_PAL,*panel,*header)
if __name__=='__main__':print([len(x) for x in assets()])
