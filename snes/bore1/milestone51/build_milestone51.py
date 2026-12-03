#!/usr/bin/env python3
"""M51: native graphical Options using BORE GBA's actual icon/panel design."""
import argparse, functools, hashlib, importlib.util, struct, sys
from pathlib import Path
from PIL import Image, ImageDraw
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'milestone50'))
spec=importlib.util.spec_from_file_location('m51_m50',HERE.parent/'milestone50/build_milestone50.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
base=prior.base
original=prior.transform
from build_prototype import chars,fonts,planar,tile

# Original GBA source/optscreen.h opIcon, reordered to the SNES page order.
ICONS=(
 ('#######','#.....#','#.....#','#.....#','#######','..###..','.#####.'),
 ('..###..','.#####.','.#####.','..###..','.#####.','#######','#######'),
 ('.#####.','#..#..#','#..#..#','#..##.#','#.....#','#.....#','.#####.'),
 ('...#...','..##.#.','####..#','####..#','..##.#.','...#...','.......'),
 ('..###..','..###..','#######','#######','#######','..###..','..###..'),
 ('#######','#######','#.....#','#.###.#','#.....#','#.##..#','#######'),
 ('...#...','..###..','.#####.','#######','.##.##.','.##.##.','.#####.'),
 ('#######','#.###.#','#.###.#','#.....#','#.###.#','#.###.#','#######'))
ORDER=(1,2,0,3,4,5,6,7)
TAB_NAMES=('LIFE','TIME','VID','SND','KEYS','HUD','ROOM','DATA')
PAGE=0x218000
FONT_OFF=0x0000; PAL_OFF=0x0600; ART_OFF=0x0800; ROW_OFF=0x4000; BAR_OFF=0x6000
FONT_BYTES=len(chars)*32

def rgb(r,g,b):return r|(g<<5)|(b<<10)
# Opaque glyphs: index 8 is paper, index 1 is ink. Palette 4 blue panel,
# 5 green focus, 6 light value control, 7 dark help and navigation.
PANEL=[(0,0,0),(2,5,11),(2,5,12),(20,26,31),(4,9,18),(29,31,31),(12,20,29),(8,14,23),(20,26,31),(24,29,31),(20,29,9),(8,21,3),(25,31,15),(31,20,2),(31,31,31),(5,11,24)]
FOCUS=PANEL.copy();FOCUS[1]=(1,4,0);FOCUS[4]=(4,10,2);FOCUS[5]=(25,31,15);FOCUS[6]=(15,25,5);FOCUS[7]=(8,18,2);FOCUS[8]=(20,29,9);FOCUS[9]=(22,30,12)
VALUE=PANEL.copy();VALUE[8]=(28,30,31)
HELP=PANEL.copy();HELP[1]=(28,30,31);HELP[8]=(3,8,19);HELP[6]=(14,21,30);HELP[5]=(20,26,31)
PAL=struct.pack('<64H',*(rgb(*c) for p in (PANEL,FOCUS,VALUE,HELP) for c in p))
FONT=b''.join(planar([[1 if y<len(fonts.get(c,b'')) and 1<=x<=5 and fonts[c][y]&(16>>(x-1)) else 8 for x in range(8)] for y in range(8)]) for c in chars)
assert len(FONT)==FONT_BYTES<=PAL_OFF

def word(c,p):return tile(c)|(p<<10)
def words(s,n,p):return [word(c,p) for c in s[:n].ljust(n)]
def text(d,x,y,s,color=1):
    for c in s:
        for j,b in enumerate(fonts.get(c,b'')):
            for i in range(5):
                if b&(16>>i):d.point((x+i,y+j),fill=color)
        x+=6

def center(d,x,y,s,color=1):text(d,x-len(s)*3,y,s,color)

@functools.lru_cache(maxsize=1)
def assets():
    tiles=[]; lookup={}
    def add(im,x,y,p):
        b=planar([[im.getpixel((x*8+i,y*8+j)) for i in range(8)] for j in range(8)])
        if b not in lookup:lookup[b]=128+len(tiles);tiles.append(b)
        return lookup[b]|p<<10
    def raster(im,p=4):return [add(im,x,y,p) for y in range(im.height//8) for x in range(im.width//8)]
    def row(item,active):
        im=Image.new('P',(256,16),3);d=ImageDraw.Draw(im)
        for x,col in ((0,2),(1,2),(2,2),(3,6),(4,6),(5,5),(6,5),(249,5),(250,5),(251,7),(252,6),(253,2),(254,2),(255,2)):
            d.line((x,0,x,15),fill=col)
        d.rounded_rectangle((8,0,247,14),4,fill=7)
        d.rounded_rectangle((8,0,247,12),4,fill=8,outline=4)
        d.line((14,1,116,1),fill=5)
        d.rounded_rectangle((120,0,247,14),4,fill=6,outline=4)
        d.rounded_rectangle((123,1,244,12),3,fill=8,outline=5)
        if active and len(base.OPTIONS[item][1])>1:
            d.polygon([(126,8),(121,11),(126,14)],fill=1)
            d.polygon([(241,8),(246,11),(241,14)],fill=1)
        p=5 if active else 4
        a=[add(im,x,y,4 if x in (0,31) else 6 if 15<=x<=30 else p) for y in range(2) for x in range(32)]
        a[3:16]=words(base.OPTIONS[item][0],13,p)
        a[16:30]=words('',14,6)
        if active:
            im2=Image.new('P',(8,8),8);dd=ImageDraw.Draw(im2);dd.polygon([(2,1),(6,4),(2,7)],fill=1)
            a[2]=add(im2,0,0,p)
        return a
    maps=[]; rows=[[],[]]
    for page,(title,items) in enumerate(base.PAGES):
        im=Image.new('P',(256,224),2);d=ImageDraw.Draw(im)
        for y in range(224):d.line((0,y,255,y),fill=2 if y<112 else 15)
        d.rounded_rectangle((3,9,252,206),9,fill=7,outline=6,width=2)
        d.rounded_rectangle((5,10,250,203),8,fill=3,outline=5,width=2)
        d.rounded_rectangle((79,1,176,20),6,fill=15,outline=6)
        center(d,128,7,'OPTIONS',14)
        for i,name in enumerate(TAB_NAMES):
            x=8+30*i; active=i==page
            d.rounded_rectangle((x,25,x+27,53),5,fill=7)
            d.rounded_rectangle((x,24,x+27,51),5,fill=10 if active else 9,outline=11 if active else 6)
            d.line((x+5,25,x+22,25),fill=12 if active else 5)
            for y,mask in enumerate(ICONS[ORDER[i]]):
                for u,ch in enumerate(mask):
                    if ch=='#':d.rectangle((x+7+2*u,28+2*y,x+8+2*u,29+2*y),fill=1)
            center(d,x+14,44,name,1)
        d.line((9,61,246,61),fill=6);d.line((9,62,246,62),fill=5)
        d.rounded_rectangle((8,139,247,165),5,fill=15,outline=6)
        d.rounded_rectangle((10,141,245,163),4,fill=2)
        d.rounded_rectangle((3,199,252,223),5,fill=15,outline=6)
        a=raster(im)
        def put(x,y,s,n,p=4):a[y*32+x:y*32+x+n]=words(s,n,p)
        put(1,8,f' {page+1}/8  {title} OPTIONS',30)
        for r,item in enumerate(items):a[(9+2*r)*32:(11+2*r)*32]=row(item,False)
        for sel in (0,1):
            for r in range(4):
                rows[sel].extend(row(items[r],bool(sel)) if r<len(items) else [word(' ',4)]*64)
        put(2,18,'ABOUT THIS SETTING',28,7);put(2,19,'',28,7)
        if page==3:info=('6 SONGS / 30 VOICE CLIPS','X PREVIEWS VOICES','TRACK CHOICE IS SESSION ONLY')
        elif page==7:info=('A SAVES LIFE FROM PAUSE','RESET PREFS KEEPS YOUR LIFE','TITLE SETTINGS ARE TEMPORARY')
        else:info=('', 'CHANGES APPLY AS YOU PLAY','SAVE GAME KEEPS YOUR CHANGES')
        for y,s in zip((21,22,23),info):put(2,y,s,28)
        put(2,24,'',28,7);put(2,25,'L R PAGE / UP DOWN ROW',28,7)
        put(2,26,'LEFT RIGHT A CHANGE',28,7);put(2,27,'SELECT RESET / B BACK',28,7)
        a.extend([0]*128);assert len(a)==1024;maps.extend(a)
    bars=[]
    for label,values,_,_ in base.OPTIONS:
        n=len(values)
        for v in range(8):
            im=Image.new('P',(112,8),8);d=ImageDraw.Draw(im)
            if n>1:
                for i in range(n):
                    x=5+i*102//n;right=5+(i+1)*102//n-3
                    d.rounded_rectangle((x,1,right,5),2,fill=10 if i==v else 6,outline=11 if i==v else 4)
                    if i==v:d.line((x+2,2,right-2,2),fill=12)
            else:
                d.rounded_rectangle((38,1,73,5),2,fill=10,outline=11)
            bars.extend(raster(im,6)+[0,0])
    art=b''.join(tiles);assert len(art)<=ROW_OFF-ART_OFF
    assert len(art)<=len(base.m29.ARTDATA),'do not exceed original menu VRAM'
    return struct.pack('<%dH'%len(maps),*maps),art,struct.pack('<4096H',*(rows[0]+rows[1])),struct.pack('<%dH'%len(bars),*bars)


def transform(s,enhanced):
    s=original(s,enhanced)
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
    title='BORE 1 SA1' if enhanced else 'BORE 1 ISO';rep(f"b'{title} M50'",f"b'{title} M51'")
    bank=base.m40.table_bank(enhanced)+3; far=bank<<16|0x8000
    _,art,_,_=assets()
    rep("L('opt_open');","L('opt_open');call('skin_on');")
    a=s.index("L('opt_draw');reg(0x2100,128);"); b=s.index("reg(0x4304,",a)
    s=s[:a]+"L('opt_draw');reg(0x2100,128);"+s[b:]
    a=s.index("L('opt_draw');"); b=s.index("L('opt_help');",a)
    s=s[:a]+s[a:b].replace("call('flow_cursor_show')","call('skin_select')")+s[b:]
    a=s.index("L('opt_value');"); b=s.index("L('opt_tick');",a)
    q=s[a:b];assert q.count("reg(0x4304,0);E(0x60)")==1
    s=s[:a]+q.replace("reg(0x4304,0);E(0x60)","reg(0x4304,0);jmp('skin_bar')")+s[b:]
    a=s.index("R(0xf0,'opt_tabs');",s.index("L('opt_tick');"))+len("R(0xf0,'opt_tabs');"); b=s.index("L('opt_tabs');",a)
    s=s[:a]+"jmp('skin_exit');"+s[b:]
    a=s.index("L('opt_nav_go');");b=s.index("L('opt_changes');",a)
    q=s[a:b];assert q.count("call('flow_cursor_clear');ld(TMP)")==1 and q.count("call('flow_cursor_show')")==1
    s=s[:a]+q.replace("call('flow_cursor_clear');ld(TMP)",f"call('skin_clear');W(0xad,{base.KEY})").replace("call('flow_cursor_show')","call('skin_select')")+s[b:]
    def dma(dest,source,size,b):
        return f"reg(0x4304,{b});addr({dest});E(0xc2,0x20);W(0xa9,{source});sta(0x4302);W(0xa9,{size});sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);"
    code=f'''
    L('skin_on');{dma(0x2000,0x8000+FONT_OFF,FONT_BYTES,bank)}{''.join(dma(0x2800+i//2,0x8000+ART_OFF+i,min(4096,len(art)-i),bank) for i in range(0,len(art),4096))}reg(0x2121,64);W(0xa2,0);L('skin_pal');a.long(0xbf,{far+PAL_OFF});sta(0x2122);E(0xe8);W(0xe0,128);R(0xd0,'skin_pal');E(0x60)
    L('skin_exit');reg(0x2100,128);{dma(0x2000,0x8000,FONT_BYTES,31)}reg(0x124,0);jmp('flow_back')
    L('skin_clear');imm(0);R(0x80,'skin_row');L('skin_select');imm(1);L('skin_row');E(0xc2,0x20);W(0x29,255);E({','.join(['0x0a']*12)});sta(0x012a);W(0xad,{base.PAGE});W(0x29,255);E({','.join(['0x0a']*9)},0x18);W(0x6d,0x012a);sta(0x012a);W(0xad,289);W(0x29,255);E({','.join(['0x0a']*7)},0x18);W(0x6d,0x012a);E(0x18);W(0x69,{0x8000+ROW_OFF});sta(0x012a);sta(0x4302);W(0xad,289);W(0x29,255);E({','.join(['0x0a']*6)},0x18);W(0x69,9*32);sta(0x2116);W(0xa9,64);sta(0x4305);E(0xe2,0x20);reg(0x4304,{bank});reg(0x420b,1);E(0xc2,0x20);W(0xad,0x012a);E(0x18);W(0x69,64);sta(0x4302);W(0xad,289);W(0x29,255);E({','.join(['0x0a']*6)},0x18);W(0x69,10*32);sta(0x2116);W(0xa9,64);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);jmp('opt_value')
    L('skin_bar');W(0xad,289);E(0xc2,0x20);W(0x29,255);E({','.join(['0x0a']*6)},0x18);W(0x69,10*32+16);sta(0x2116);W(0xad,{base.ITEM});W(0x29,255);E({','.join(['0x0a']*8)});sta(0x012a);W(0xad,{base.VALUE});W(0x29,255);E({','.join(['0x0a']*5)},0x18);W(0x6d,0x012a);E(0x18);W(0x69,{0x8000+BAR_OFF});sta(0x4302);W(0xa9,28);sta(0x4305);E(0xe2,0x20);reg(0x4304,{bank});reg(0x420b,1);reg(0x4304,0);E(0x60)
'''
    rep("    L('irq');E(0x40)",code+"    L('irq');E(0x40)")
    return s

@functools.lru_cache(maxsize=2)
def build(enhanced):
    prior.transform=transform
    try:r,l=prior.build(enhanced)
    finally:prior.transform=original
    r=bytearray(r);l=dict(l);maps,art,rows,bars=assets()
    assert not any(r[PAGE:PAGE+0x8000]);assert BAR_OFF+len(bars)<=0x8000
    for off,data in ((FONT_OFF,FONT),(PAL_OFF,PAL),(ART_OFF,art),(ROW_OFF,rows),(BAR_OFF,bars)):r[PAGE+off:PAGE+off+len(data)]=data
    r[base.MAP_OFFSET:base.MAP_OFFSET+len(maps)]=maps
    values=b''.join(struct.pack('<16H',*words(v.center(14),16,6)) for _,vs,_,_ in base.OPTIONS for v in vs+('',)*(8-len(vs)))
    r[base.VALUE_OFFSET:base.VALUE_OFFSET+len(values)]=values
    struct.pack_into('<HH',r,0x7fdc,65535,0);cs=sum(r)&65535;struct.pack_into('<HH',r,0x7fdc,cs^65535,cs)
    assert sum(r)&65535==cs and l['chapter_limits']+8<0xffc0
    return r,l
class Stock:
    @staticmethod
    def build():return build(False)
class Enhanced:
    @staticmethod
    def build():return build(True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out-dir',type=Path,required=True);a=p.parse_args();a.out_dir.mkdir(parents=True,exist_ok=True)
    for n,c in [('stock',Stock),('sa1',Enhanced)]:
        r,l=c.build();(a.out_dir/f'bore1-m51-{n}.sfc').write_bytes(r);print(n,len(r),hashlib.sha256(r).hexdigest(),0xffc0-l['chapter_limits']-8,flush=True)
