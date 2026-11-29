#!/usr/bin/env python3
"""M19: GBA-derived HUD panels and independently dirty needs/text.
Existing glyph tile IDs, palette selectors, map dimensions and save fields stay intact.
"""
from pathlib import Path
import hashlib,struct,sys,json,functools
import build_milestone18 as m18
from build_prototype import chars,fonts,planar

ROOT=Path(__file__).resolve().parent
object_tiles=m18.object_tiles
town_tiles=m18.town_tiles

def rgb(r,g,b):return r|(g<<5)|(b<<10)
PANEL=(5,9,18)
HUD_COLORS=(rgb(3,5,11),rgb(20,25,30),rgb(14,21,30),rgb(1,2,5),rgb(*PANEL),rgb(3,5,9),rgb(31,26,7),rgb(11,14,17))
METER_COLORS=tuple(tuple(map(lambda x:rgb(*x),((3,5,11),fill,tuple(min(v+4,31) for v in fill),(3,5,9),PANEL,(14,21,30))))+(0,)*10 for fill in ((9,27,8),(29,25,5),(30,7,6)))

def hud_art(data):
    data=bytearray(data)
    def put(i,rows):data[i*32:(i+1)*32]=planar(rows)
    for i,c in enumerate(chars):
        rows=[[4]*8 for _ in range(8)]
        for y,b in enumerate(fonts.get(c,b'')):
            for x in range(5):
                if b&(16>>x):rows[y][x+1]=1
        put(i,rows)
    # Continuous fill and dark well, with an inset highlight and bottom edge.
    for i,full in ((71,True),(72,False)):
        put(i,[[4]*8,[4]*8,[2 if full else 3]*8,[1 if full else 3]*8,[1 if full else 3]*8,[1 if full else 3]*8,[3]*8,[4]*8])
    for i,side in ((41,0),(42,7)):
        rows=[[4]*8 for _ in range(8)]
        for row in rows:row[side]=2
        put(i,rows)
    return bytes(data)

def transform(s):
    def rep(old,new):
        nonlocal s
        assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
    rep("b'BORE 1 ISO M18'","b'BORE 1 ISO M19'")
    rep('from iso_art import iso_map, actor_art','from iso_art import iso_map, actor_art\nfrom build_milestone19 import hud_art')
    rep('return add_live_art(actor_art(extra_art(data)))','return hud_art(add_live_art(actor_art(extra_art(data))))')
    rep("    return struct.pack('<416H',*(a[:7*32]+a[22*32:28*32]))","    for row in list(range(7))+list(range(22,28)):\n        a[row*32]=41;a[row*32+31]=42\n    return struct.pack('<416H',*(a[:7*32]+a[22*32:28*32]))")
    rep("    L('palette');a.b.extend(struct.pack('<16H',0x1483,0x7fff,0x2189,0x2dad,0x3dce,0x2528,0x1c09,0x3ddf,0x001f,0x56b5,0x442c,0x7ad6,0x5f16,0x2a9e,0x2a69,0x1e06))",f"    L('palette');a.b.extend(struct.pack('<16H',*{HUD_COLORS+(0,)*8!r}))")
    for i,colors in enumerate(METER_COLORS):
        import re
        label='meter_palette'+str(32+i*16)
        p=re.compile(r"    L\('"+label+r"'\);a\.b\.extend\(struct\.pack\('<16H',\*\([^\n]+\)\)\)")
        m=p.search(s);assert m,(label,)
        rep(m.group(0),f"    L('{label}');a.b.extend(struct.pack('<16H',*{colors!r}))")
    # All direct-page scratch bytes 234..242 are exclusively HUD keys.
    # Scene reload replaces the map, so invalidate even on camera rotation.
    rep('for p in range(234):E(0x64,p)','for p in range(243):E(0x64,p)')
    rep("L('draw_scene');E(0x64,217,0x64,224);setdp(232,255);","L('draw_scene');E(0x64,217,0x64,224);setdp(232,255);\n    for key in range(234,243):setdp(key,255)\n    ")
    rep('for row,col,p in [(2,7,FOOD),(2,23,REST),(3,7,WASH),(3,23,FUN)]:addr(row*32+col);ld(p);call(\'bar\')',"for key,(row,col,p) in enumerate([(2,7,FOOD),(2,23,REST),(3,7,WASH),(3,23,FUN)],234):\n        ld(p);E(0xc5,key);R(0xf0,'need_cached'+str(key));st(key);addr(row*32+col);ld(p);call('bar');L('need_cached'+str(key))")
    # Cache the resolved objective ID rather than the pack, because task credit
    # can change the displayed objective without a campaign change.
    rep("        else:ld(p)\n        E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,label);sta(0x4302);W(0xa9,count*2);sta(0x4305);E(0xe2,0x20);reg(0x420b,1)","        else:ld(p)\n        key={'goals16':238,'campaigns16':239,'messages16':240,'music_names16':241}[label]\n        E(0xc5,key);R(0xf0,'text_cached'+str(key));st(key)\n        E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,label);sta(0x4302);W(0xa9,count*2);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);L('text_cached'+str(key))")
    rep("addr(6*32+1);call('mission_title_index');E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,'mission_titles16');sta(0x4302);W(0xa9,40);sta(0x4305);E(0xe2,0x20);reg(0x420b,1)","addr(6*32+1);call('mission_title_index');E(0xc5,242);R(0xf0,'title_cached');st(242);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,'mission_titles16');sta(0x4302);W(0xa9,40);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);L('title_cached')")
    return s

@functools.lru_cache(maxsize=1)
def build():
    # Reuse the prior exact builder, including its scene/audio layout and palettes.
    old=m18.transform
    m18.transform=lambda s:transform(old(s));m18.build.cache_clear()
    try:return m18.build()
    finally:m18.transform=old;m18.build.cache_clear()

if __name__=='__main__':
    rom,l=build();out=Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'bore1-m19.sfc');out.write_bytes(rom)
    print(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),code_end=hex(l['chapter_limits']+8)),indent=2))
