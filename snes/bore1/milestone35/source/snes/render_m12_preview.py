from pathlib import Path
import sys,struct

from PIL import Image
import build_milestone12 as b
from test_iso_camera import Machine
from iso_art import PAL,ACTOR_PAL
from test_milestone4 import SCENE, PX,PY
rom,labels=b.build()
def decode(tile):
    return [[sum(((tile[(bit//2)*16+row*2+bit%2]>>(7-x))&1)<<bit for bit in range(4)) for x in range(8)] for row in range(8)]
def rgb(v):return tuple(((v>>s)&31)*255//31 for s in (0,5,10))
base=labels['palette']-0x8000;hud=list(map(rgb,struct.unpack_from('<16H',rom,base)));iso=list(map(rgb,PAL));obj=list(map(rgb,ACTOR_PAL))
c=Machine(rom,labels,apu=False);c.run_to_frame()
def draw(c,out):
    im=Image.new('RGB',(256,224),hud[0]);vr=struct.pack('<32768H',*c.vram);px=im.load()
    for y in range(28):
        for x in range(32):
            word=c.vram[y*32+x];idx=word&1023;pal=iso if word&0x1c00==0x400 else hud
            t=decode(vr[0x4000+idx*32:0x4000+(idx+1)*32]);
            for i in range(8):
                for j in range(8):
                    val=t[i][j];px[x*8+j,y*8+i]=pal[val] if val else hud[0]
    for i in reversed(range(2)):
        x,y,t,attr=c.oam[i*4:i*4+4]
        if y>=224:continue
        for yy in range(2):
            for xx in range(2):
                idx=t+yy*16+xx;data=decode(vr[0x4000+idx*32:0x4000+(idx+1)*32])
                for j in range(8):
                    for k in range(8):
                        v=data[j][k];a=x+8*xx+k;bb=y+8*yy+j
                        if v and a<256 and bb<224:px[a,bb]=obj[v]
    im.resize((768,672),Image.Resampling.NEAREST).save(out)
if __name__=='__main__':
    out=Path(sys.argv[1] if len(sys.argv)>1 else '.');out.mkdir(parents=True,exist_ok=True)
    draw(c,out/'BORE1_M12_Home_PPU_Preview.png')
    c.taps(0x2040);draw(c,out/'BORE1_M12_Home_Camera2_PPU_Preview.png')
    c.taps(0x2040);c.taps(0x2040);c.taps(0x2040);c.use_at(15,19);draw(c,out/'BORE1_M12_Town_PPU_Preview.png')
    c.taps(0x2040);draw(c,out/'BORE1_M12_Town_Camera2_PPU_Preview.png')
