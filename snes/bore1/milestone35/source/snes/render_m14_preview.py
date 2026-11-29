"""Reconstruct the modeled PPU's main-screen BG1 and native OBJ layers.
Uses actual register state, VRAM, CGRAM writes, OAM size/priority and transparency.
Not a full SNES emulator or a hardware screenshot.
"""
import sys,struct
from pathlib import Path
from PIL import Image
import build_milestone14 as b
from test_iso_camera import Machine as Base
from test_milestone4 import PX,PY,SCENE,FOOD,REST,WASH,FUN

class Machine(Base):
    def __init__(self,*a,**kw):
        self.cgram=bytearray(512);self.cgp=0;super().__init__(*a,**kw)
    def wa(self,p,v):
        if p==0x2121:self.cgp=(v&255)*2
        elif p==0x2122:self.cgram[self.cgp]=v&255;self.cgp=(self.cgp+1)&511
        super().wa(p,v)

def decode(tile):
    return [[sum(((tile[(bit//2)*16+row*2+bit%2]>>(7-x))&1)<<bit for bit in range(4)) for x in range(8)] for row in range(8)]
def rgb(v):return tuple(((v>>s)&31)*255//31 for s in (0,5,10))

def draw(c,out):
    pal=list(map(rgb,struct.unpack('<256H',c.cgram)));vr=struct.pack('<32768H',*c.vram)
    im=Image.new('RGB',(256,224),pal[0]);px=im.load();bg1=(c.io[0x210b]&15)*0x2000
    for y in range(28):
        for x in range(32):
            word=c.vram[y*32+x];idx=word&1023;palette=((word>>10)&7)*16
            p=decode(vr[bg1+idx*32:bg1+(idx+1)*32]);hf=bool(word&0x4000);vf=bool(word&0x8000)
            for i in range(8):
                for j in range(8):
                    v=p[7-i if vf else i][7-j if hf else j];px[x*8+j,y*8+i]=pal[palette+v] if v else pal[0]
    objbase=(c.io[0x2101]&7)*0x4000
    # All our OBJ priorities are 3, above BG1; smaller OAM index wins ties.
    for i in reversed(range((17 if c.mem[0x120]==14 else 7) if c.io.get(0x212c,17)&16 else 0)):
        x,y,t,attr=c.oam[i*4:i*4+4];hi=(c.oam[512+i//4]>>(2*(i%4)))&3
        x+=256*(hi&1)
        if x>=256:x-=512
        size=32 if hi&2 else 16
        if y>=224 and y+size<=256:continue
        palette=128+((attr>>1)&7)*16
        for yy in range(size//8):
            for xx in range(size//8):
                tx=(size//8-1-xx) if attr&0x40 else xx;ty=(size//8-1-yy) if attr&0x80 else yy
                idx=(t+ty*16+tx)&255;start=objbase+idx*32+(0x2000*(1+((c.io[0x2101]>>3)&3)) if attr&1 else 0);data=decode(vr[start:start+32])
                for j in range(8):
                    for k in range(8):
                        v=data[7-j if attr&0x80 else j][7-k if attr&0x40 else k];a=x+8*xx+k;bb=(y+8*yy+j)&255
                        if v and 0<=a<256 and 0<=bb<224:px[a,bb]=pal[palette+v]
    im.resize((768,672),Image.Resampling.NEAREST).save(out)

if __name__=='__main__':
    out=Path(sys.argv[1] if len(sys.argv)>1 else '.');out.mkdir(parents=True,exist_ok=True)
    rom,l=b.build();c=Machine(rom,l,apu=False);c.run_to_frame()
    c.mem[FOOD]=6;c.mem[REST]=4;c.mem[WASH]=2;c.mem[FUN]=7;c.mem[24]=1;c.frame()
    draw(c,out/'BORE1_M14_Home_PPU_Preview.png')
    c.taps(0x2040);draw(c,out/'BORE1_M14_Home_Camera2_PPU_Preview.png')
    c.taps(0x2040);c.taps(0x2040);c.taps(0x2040)
    c.taps(0xa000);c.taps(0x100,3);c.taps(0x400,2);draw(c,out/'BORE1_M14_Furniture_Editor_PPU_Preview.png')
    c.taps(0x80);c.use_at(15,19);draw(c,out/'BORE1_M14_Town_PPU_Preview.png')
