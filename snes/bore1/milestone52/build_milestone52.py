#!/usr/bin/env python3
"""M52: refined native GBA-inspired Options; M51 settings and saves retained."""
import argparse, functools, hashlib, importlib.util, struct, sys
from pathlib import Path
from PIL import Image, ImageDraw
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'milestone51'))
spec=importlib.util.spec_from_file_location('m52_m51',HERE.parent/'milestone51/build_milestone51.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
base=prior.base; m35=prior.prior.m35; original=prior.transform
PAGE=prior.PAGE; FONT_BYTES=prior.FONT_BYTES
# All four palettes share the outer surface shades. Opaque glyph paper
# matches the surfaces beneath it, so text doesn't cut up the artwork.
PANEL=[(0,0,0),(3,8,15),(3,6,13),(24,28,31),(10,16,23),(30,31,31),(18,23,28),(13,19,27),(24,28,31),(27,30,31),(21,28,17),(13,22,10),(29,31,24),(26,20,8),(31,31,31),(5,10,19)]
FOCUS=PANEL.copy();FOCUS[1]=(3,10,5);FOCUS[8]=FOCUS[10]
VALUE=PANEL.copy();VALUE[8]=PANEL[8]
HELP=PANEL.copy();HELP[1]=(29,31,31);HELP[8]=PANEL[15]
# A middle coverage shade gives the compact glyphs softer diagonal edges.
for p in (PANEL,FOCUS,VALUE,HELP):
    p[13]=tuple((a+b)//2 for a,b in zip(p[1],p[8]))
PAL=struct.pack('<64H',*(prior.rgb(*c) for p in (PANEL,FOCUS,VALUE,HELP) for c in p))

def glyph(c):
    m=Image.new('L',(5,7));m.putdata([255 if y<len(prior.fonts.get(c,b'')) and prior.fonts[c][y]&(16>>x) else 0 for y in range(7) for x in range(5)])
    m=m.resize((6,7),Image.Resampling.LANCZOS)
    return prior.planar([[1 if 1<=x<=6 and y<7 and m.getpixel((x-1,y))>=168 else 13 if 1<=x<=6 and y<7 and m.getpixel((x-1,y))>=68 else 8 for x in range(8)] for y in range(8)])
FONT=b''.join(glyph(c) for c in prior.chars)
assert len(FONT)==FONT_BYTES

def icon(d,x,y,idx):
    mask=Image.new('L',(7,7));mask.putdata([255 if ch=='#' else 0 for line in prior.ICONS[prior.ORDER[idx]] for ch in line])
    mask=mask.resize((12,12),Image.Resampling.LANCZOS)
    for j in range(12):
        for i in range(12):
            a=mask.getpixel((i,j))
            if a>175:d.point((x+i,y+j),fill=1)
            elif a>62:d.point((x+i,y+j),fill=6)

@functools.lru_cache(maxsize=1)
def assets():
    tiles=[];lookup={}
    def add(im,x,y,p):
        b=prior.planar([[im.getpixel((x*8+i,y*8+j)) for i in range(8)] for j in range(8)])
        if b not in lookup:lookup[b]=128+len(tiles);tiles.append(b)
        return lookup[b]|p<<10
    def raster(im,p=4):return [add(im,x,y,p) for y in range(im.height//8) for x in range(im.width//8)]
    def row(item,active):
        im=Image.new('P',(256,16),3);d=ImageDraw.Draw(im)
        for x,col in ((0,2),(1,2),(2,15),(3,7),(4,6),(5,5),(250,5),(251,6),(252,7),(253,15),(254,2),(255,2)):
            d.line((x,0,x,15),fill=col)
        # Continuous row surfaces instead of large boxed labels. Leave the
        # runtime's 13 label and 14 value glyph positions intact.
        if active:
            d.rounded_rectangle((9,0,126,13),5,fill=10)
            d.rectangle((16,0,127,7),fill=10)
            d.line((15,13,120,13),fill=11)
        else:d.line((12,13,121,13),fill=6)
        p=5 if active else 4
        if active and len(base.OPTIONS[item][1])>1:d.line((242,2,244,4,242,6),fill=4)
        a=[add(im,x,y,4 if x in (0,31) else 6 if 16<=x<=30 else p) for y in range(2) for x in range(32)]
        a[3:16]=prior.words(base.OPTIONS[item][0],13,p)
        a[16:30]=prior.words('',14,6)
        if active:
            im2=Image.new('P',(8,8),8);dd=ImageDraw.Draw(im2);dd.rounded_rectangle((1,1,3,6),1,fill=11);a[2]=add(im2,0,0,p)
        return a
    maps=[];rows=[[],[]]
    for page,(title,items) in enumerate(base.PAGES):
        im=Image.new('P',(256,224),2);d=ImageDraw.Draw(im)
        d.rectangle((0,112,255,223),fill=15)
        d.rounded_rectangle((2,8,253,209),12,fill=7)
        d.rounded_rectangle((3,9,252,206),11,fill=6)
        d.rounded_rectangle((5,10,250,204),10,fill=3,outline=5)
        d.rounded_rectangle((86,1,169,20),9,fill=7)
        d.rounded_rectangle((87,1,168,18),8,fill=15,outline=6)
        prior.center(d,128,6,'OPTIONS',14)
        for i,name in enumerate(prior.TAB_NAMES):
            x=8+30*i;active=i==page
            d.rounded_rectangle((x,25,x+27,52),7,fill=6)
            d.rounded_rectangle((x,24,x+27,50),7,fill=10 if active else 9,outline=11 if active else 6)
            d.line((x+7,25,x+20,25),fill=12 if active else 14)
            icon(d,x+8,27,i);prior.center(d,x+14,42,name,1)
            if active:d.rounded_rectangle((x+10,49,x+17,51),1,fill=11)
        d.line((12,61,243,61),fill=6)
        d.rounded_rectangle((8,139,247,165),7,fill=6)
        d.rounded_rectangle((9,140,246,164),6,fill=15)
        d.rounded_rectangle((3,191,252,223),8,fill=6)
        d.rounded_rectangle((5,192,250,223),7,fill=15)
        a=raster(im)
        def put(x,y,s,n,p=4):a[y*32+x:y*32+x+n]=prior.words(s,n,p)
        put(1,8,f' {page+1}/8  {title} OPTIONS',30)
        for r,item in enumerate(items):a[(9+2*r)*32:(11+2*r)*32]=row(item,False)
        for sel in (0,1):
            for r in range(4):rows[sel].extend(row(items[r],bool(sel)) if r<len(items) else [prior.word(' ',4)]*64)
        put(2,18,'ABOUT THIS SETTING',28,7);put(2,19,'',28,7)
        if page==3:info=('6 SONGS / 30 VOICE CLIPS','X PREVIEWS VOICES','TRACK CHOICE IS SESSION ONLY')
        elif page==7:info=('A SAVES LIFE FROM PAUSE','RESET PREFS KEEPS YOUR LIFE','TITLE SETTINGS ARE TEMPORARY')
        else:info=('', 'CHANGES APPLY AS YOU PLAY','SAVE GAME KEEPS YOUR CHANGES')
        for y,s in zip((21,22,23),info):put(2,y,s,28)
        put(2,24,'',28,7);put(2,25,'L R PAGE / UP DOWN ROW',28,7);put(2,26,'LEFT RIGHT A CHANGE',28,7);put(2,27,'SELECT RESET / B BACK',28,7)
        a.extend([0]*128);assert len(a)==1024;maps.extend(a)
    bars=[]
    for label,values,_,_ in base.OPTIONS:
        n=len(values)
        for v in range(8):
            im=Image.new('P',(112,8),8);d=ImageDraw.Draw(im)
            if n>1:
                left,right=12,99;d.rounded_rectangle((left,3,right,5),1,fill=6)
                for i in range(n):d.point((left+i*(right-left)//(n-1),6),fill=6)
                k=left+min(v,n-1)*(right-left)//(n-1)
                if k>left:d.rounded_rectangle((left,3,k,5),1,fill=11)
                d.rounded_rectangle((k-4,0,k+4,7),3,fill=4)
                d.rounded_rectangle((k-3,1,k+3,6),2,fill=10)
                d.line((k-1,1,k+1,1),fill=14)
            else:
                d.rounded_rectangle((50,0,61,7),4,fill=10,outline=11)
                prior.center(d,56,1,'A',1)
            bars.extend(raster(im,6)+[0,0])
    art=b''.join(tiles)
    assert len(art)<=prior.ROW_OFF-prior.ART_OFF and len(art)<=len(base.m29.ARTDATA)
    return struct.pack('<%dH'%len(maps),*maps),art,struct.pack('<4096H',*(rows[0]+rows[1])),struct.pack('<%dH'%len(bars),*bars)

def transform(s,enhanced):
    s=original(s,enhanced)
    title='BORE 1 SA1' if enhanced else 'BORE 1 ISO'
    old=f"b'{title} M51'";assert s.count(old)==1
    return s.replace(old,f"b'{title} M52'")

@functools.lru_cache(maxsize=2)
def build(enhanced):
    saved=(prior.assets,prior.PAL,prior.FONT,prior.transform)
    prior.assets,prior.PAL,prior.FONT,prior.transform=assets,PAL,FONT,transform
    try:r,l=prior.build(enhanced)
    finally:prior.assets,prior.PAL,prior.FONT,prior.transform=saved
    return bytearray(r),dict(l)

class Stock:
    @staticmethod
    def build():return build(False)
class Enhanced:
    @staticmethod
    def build():return build(True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out-dir',type=Path,required=True);a=p.parse_args();a.out_dir.mkdir(parents=True,exist_ok=True)
    for n,c in [('stock',Stock),('sa1',Enhanced)]:
        r,l=c.build();(a.out_dir/f'bore1-m52-{n}.sfc').write_bytes(r);print(n,len(r),hashlib.sha256(r).hexdigest(),0xffc0-l['chapter_limits']-8,flush=True)
