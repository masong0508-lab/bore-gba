#!/usr/bin/env python3
"""M8: adjacent interactions, native 16x16 OBJ art, and distinct map detail.
Preserves the M7 cartridge size, native tracks, goal table and SRAM layout.
"""
import hashlib,json,sys
from pathlib import Path
import build_milestone7 as m7
from build_prototype import planar,picture
ROOT=Path(__file__).resolve().parent
# 16x16 character sprites are stored in the SNES OBJ tile grid (stride 16).
BODY=(
'0000000000000000','0000066666600000','0000665555660000','0000655555570000',
'0000677777760000','000067F77F760000','0000677777760000','0000067777600000',
'0000666666660000','0006BBBBBBBB6000','0067BBBBBBBB7600','0067BBBBBBBB7600',
'0006BBBBBBBB6000','0000666666660000','0000660066000000','0000550055000000')
ART={
81:'55555555 5AAAAAA5 5A1111A5 5AAAAAA5 5A9999A5 5AAAAAA5 55555555 44444444',
82:'AAAAAAAA A111111A A111111A AAAAAAAA ABBBBBBA ABBBBBBA AAAAAAAA 55555555',
83:'CCCCCCCC C111111C C1BBBB1C C1BBBB1C C1BBBB1C C111111C CCCCCCCC 55555555',
84:'33333333 34444443 34333343 34333343 34333343 34333343 34444443 33333333',
85:'22222222 22222222 22666622 26777762 26777762 22666622 22222222 22222222',
86:'44444444 45555554 45999954 45999954 45555554 45444454 45444454 44444444',
87:'55555555 5BBBBBB5 5B1111B5 5B1111B5 5BBBBBB5 5B5555B5 55555555 44444444',
88:'55555555 5CCCCCC5 5C1111C5 5CC11CC5 5CCCCCC5 5C1111C5 55555555 44444444',
89:'33333333 33333333 33333333 55555555 44444444 44444444 44444444 44444444',
90:'44444444 44444444 44444444 55555555 33333333 33333333 33333333 33333333',
91:'EEEEEEEE EEEDEEEE EE7D7EEE EED7DEEE EE7D7EEE EEED EEEE EEEEEEEE EEEEEEEE'.replace('EEED EEEE','EEEDEEEE'),
92:'EEEEEEEE EEDDDDEE EDDDDDDE DDDDDDDD EDDDDDDE EEDDDDEE EEE99EEE EEE99EEE',
93:'33333333 34444443 34444443 34444443 34444443 34444443 34444443 33333333',
94:'44444444 4CCCCCC4 4C1111C4 4CCCCCC4 4C1111C4 4CCCCCC4 44444444 55555555',
95:'55555555 55555555 54444445 54444445 54444445 54444445 55555555 55555555',
}
def extra_art(data):
    data=bytearray(data);data.extend(bytes(118*32-len(data)))
    def put(index,px):
        assert len(px)==8 and all(len(r)==8 for r in px);data[index*32:(index+1)*32]=planar(px)
    for i,p in ART.items():put(i,picture(p))
    for index,style in [(96,0),(98,1),(100,2)]:
        rows=list(BODY)
        if style==1:rows[-2:]=['0000066066000000','0000055055000000']
        if style==2:rows=[r.translate(str.maketrans({'B':'8','7':'9','5':'E'})) for r in rows]
        pixels=picture(' '.join(rows));assert len(pixels)==16 and all(len(r)==16 for r in pixels)
        for dy in (0,1):
            for dx in (0,1):put(index+dy*16+dx,[r[dx*8:(dx+1)*8] for r in pixels[dy*8:(dy+1)*8]])
    return bytes(data)

def decorate(a,scene):
    def place(x,y,n):a[y*32+x]=n
    if scene==0:
        # Furnishings flank each existing use tile; open aisles remain clear.
        for x,y,n in ((6,10,81),(8,10,81),(23,10,82),(25,10,82),(6,19,83),(8,19,83),(22,19,85),(24,19,85),(12,12,86),(13,12,86),(18,12,86),(19,12,86)):
            place(x,y,n)
        for y in range(13,17):
            for x in range(12,20):place(x,y,84 if x in (12,19) or y in (13,16) else 93)
    elif scene==1:
        for y in (12,16):
            for x in range(4,28):place(x,y,89 if y==12 else 90)
        for y in range(13,16):
            for x in range(4,28):place(x,y,93)
        for x,y,n in ((6,10,87),(8,10,87),(23,10,81),(25,10,81),(6,19,92),(8,19,91),(22,19,88),(24,19,88),(11,10,92),(18,10,92),(11,19,91),(18,19,91)):
            place(x,y,n)
    else:
        for x in range(4,28):
            if x%3==scene%3:place(x,9,94);place(x,19,95)

def transform(s):
    def rep(old,new):
        nonlocal s
        assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
    rep("b'BORE 1 NATIVE M7'","b'BORE 1 NATIVE M8'")
    rep('from build_prototype import ASM, tile, tileset as old_tileset, planar, picture, PACKS, MISSIONS','from build_prototype import ASM, tile, tileset as old_tileset, planar, picture, PACKS, MISSIONS\nfrom build_milestone8 import extra_art, decorate')
    rep('return bytes(data)\n\ndef screen(scene):','return extra_art(data)\n\ndef screen(scene):')
    rep("    put(1,22,'MOVE / A STRIKE / B EXIT'", "    decorate(a,scene)\n    put(1,22,'MOVE / A STRIKE / B EXIT'")
    rep('(0x2101,1)','(0x2101,0x61)') # 16x16 small / 32x32 large; OBJ base remains $2000 words.
    for p in ('PX','ENX'):
        rep(f'ld({p});E(0x0a,0x0a,0x0a);sta(0x2104)',f'ld({p});E(0x0a,0x0a,0x0a,0x38,0xe9,4);sta(0x2104)')
    for p in ('PY','ENY'):
        rep(f'ld({p});E(0x0a,0x0a,0x0a);sta(0x2104)',f'ld({p});E(0x0a,0x0a,0x0a,0x38,0xe9,8);sta(0x2104)')
    rep('ld(PX);E(0x29,1,0x18,0x69,74);sta(0x2104)','ld(PX);E(0x18,0x65,PY,0x29,1,0x0a,0x18,0x69,96);sta(0x2104)')
    rep('reg(0x2104,80);reg(0x2104,0x30)','reg(0x2104,100);reg(0x2104,0x30)')
    # Same single-tile cardinal reach for all action locations. Carry set
    # means Manhattan distance >=2. Neither index register is modified.
    rep("ld(PX);cmp(15);R(0xd0,'not_door');ld(PY);cmp(19);R(0xd0,'not_door')","setdp(84,15);setdp(85,19);call('near_action');R(0xb0,'not_door')")
    rep("L('travel');setdp(PY,15)","L('travel');setdp(PX,15);setdp(PY,15)")
    for tag in ('obj','tobj'):
        rep(f"ld(PX);cmp(x);R(0xd0,'{tag}'+str(i));ld(PY);cmp(y);R(0xd0,'{tag}'+str(i))",f"setdp(84,x);setdp(85,y);call('near_action');R(0xb0,'{tag}'+str(i))")
    rep("    L('irq');E(0x40)","    L('near_action');ld(PX);E(0x38,0xe5,84);R(0xb0,'near_dx');E(0x49,255,0x1a);L('near_dx');cmp(2);R(0xb0,'near_return');st(86);ld(PY);E(0x38,0xe5,85);R(0xb0,'near_dy');E(0x49,255,0x1a);L('near_dy');E(0x18,0x65,86);cmp(2);L('near_return');E(0x60)\n    L('irq');E(0x40)")
    return s

def build():return m7.build(extra_transform=transform)
if __name__=='__main__':
    rom,labels=build();out=Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'bore1-m8.sfc');out.write_bytes(rom)
    print(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),reset=hex(labels['reset']),track_ids=m7.IDS),indent=2))
