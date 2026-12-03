#!/usr/bin/env python3
"""Create a square BORE-OUT MAN cover proof from the game's actual native art.

The original main-game JPEG is copied unchanged. This is an illustrated
composition of the actual spacewalk renderer and astronaut sprite, not a
claim of a captured emulator screenshot or a replacement for supplied art.
"""
from pathlib import Path
import argparse,os,re,shutil,subprocess,tempfile
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[1]
def function(s,name):
    m=re.search(r'^static [^()\n]*\b'+name+r'\([^()\n]*\)\{',s,re.M)
    assert m,name
    depth=1
    for i in range(m.end(),len(s)):
        depth+=(s[i]=='{')-(s[i]=='}')
        if not depth:return s[m.start():i+1]
    raise AssertionError(name)

def native_art():
    src=(ROOT/'source/space.h').read_text()
    c=r'''
#include <stdint.h>
#include <stdio.h>
typedef uint32_t u32;typedef uint16_t u16;
#define RGB(r,g,b) ((r)|((g)<<5)|((b)<<10))
static u16 buf[160][240];static void px(int x,int y,u16 c){if(x>=0&&x<240&&y>=0&&y<160)buf[y][x]=c;}
'''
    c+='\n'.join(function(src,n) for n in ('swHash','swNoise','swBg','swGuy'))
    c+=r'''
static void rgb(u16 p){putchar((p&31)*255/31);putchar(((p>>5)&31)*255/31);putchar(((p>>10)&31)*255/31);}
int main(void){for(int y=0;y<160;y++)for(int x=0;x<240;x++)rgb(swBg(x,y));
for(int y=0;y<160;y++)for(int x=0;x<240;x++)buf[y][x]=0xffff;
swGuy(0,0,0);for(int y=0;y<14;y++)for(int x=0;x<11;x++){u16 p=buf[y][x];rgb(p);putchar(p==0xffff?0:255);}return 0;}
'''
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'art.c';p.write_text(c);exe=Path(tmp)/'art'
        subprocess.run([os.environ.get('CC','cc'),'-std=c11','-O2',str(p),'-o',str(exe)],check=True)
        data=subprocess.check_output([str(exe)])
    n=240*160*3;assert len(data)==n+11*14*4
    return Image.frombytes('RGB',(240,160),data[:n]),Image.frombytes('RGBA',(11,14),data[n:])

def font(size,heavy=True):
    names=['DejaVuSansCondensed-Bold.ttf','DejaVuSans-Bold.ttf'] if heavy else ['DejaVuSans.ttf']
    for n in names:
        for root in (Path('/usr/share/fonts/truetype/dejavu'),Path('/usr/share/fonts/dejavu')):
            p=root/n
            if p.exists():return ImageFont.truetype(str(p),size)
        try:return ImageFont.truetype(n,size)
        except OSError:pass
    raise RuntimeError('DejaVu font unavailable')

def centered(d,xy,s,size,color,stroke=0,outline=None):
    f=font(size)
    d.text(xy,s,font=f,fill=color,anchor='mm',stroke_width=stroke,stroke_fill=outline or color)

def make(out):
    out.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(ROOT/'tools/cover_bore_gba.jpg',out/'BORE-original-GBA-cover.jpg')
    backdrop,hero=native_art()
    # The art is composed on a 300x300 logical canvas, so every native
    # sprite pixel remains crisp and the astronaut reads at thumbnail scale.
    scene=Image.new('RGB',(258,220),(2,4,15))
    scene.paste(backdrop.resize((258,172),Image.Resampling.NEAREST),(0,16))
    sd=ImageDraw.Draw(scene)
    # Extend the orbital scene below the original renderer with a dark
    # stepped shadow; this gives the title clear separation.
    for y in range(180,220):
        f=(y-180)/40
        sd.line((0,y,258,y),fill=(int(6*(1-f)),int(12*(1-f)),int(28*(1-f))+10))
    # Three repair objectives in the original station's positions.
    for i,(x,y) in enumerate(((62,47),(178,47),(118,15))):
        px=round(x*258/240);py=round(y*172/160)+16
        col=(63,233,125) if i==0 else (255,93,57)
        sd.rectangle((px-3,py-3,px+3,py+3),fill=col,outline=(245,244,215))
        if i==2:
            sd.line((px-7,py,px-4,py),fill=(255,225,121),width=1)
            sd.line((px+4,py,px+7,py),fill=(255,225,121),width=1)
            sd.line((px,py-7,px,py-4),fill=(255,225,121),width=1)
    # Use the unmodified game sprite as the foreground astronaut. This is a
    # staged action composition: a tether, a thruster trail, a broken panel.
    astronaut=hero.resize((44,56),Image.Resampling.NEAREST)
    ax,ay=148,70
    sd.line([(128,69),(133,86),(142,105),(158,112),(170,108)],fill=(105,136,173),width=2)
    for i in range(4):
        sd.rectangle((ax-4-i*2,ay+27+i,ax-2-i*2,ay+29+i),fill=(255,197-i*28,60))
    scene.paste(astronaut,(ax,ay),astronaut)
    sd.rectangle((ax-2,ay-8,ax+46,ay-3),fill=(5,12,24),outline=(117,155,183))
    sd.rectangle((ax,ay-6,ax+28,ay-5),fill=(60,233,132))
    canvas=Image.new('RGB',(1500,1500),(3,7,20));d=ImageDraw.Draw(canvas)
    # Silver expansion-series rail follows the repository's square box plan.
    for x in range(210):
        g=int(155+68*(1-abs(x-95)/115));d.line((x,0,x,1499),fill=(g,g,min(255,g+8)))
    d.rectangle((0,0,209,166),fill=(28,35,84))
    centered(d,(104,55),'EP',44,(241,247,255));centered(d,(104,116),'01',68,(255,220,100))
    rail=Image.new('RGBA',(1100,145),(0,0,0,0));rd=ImageDraw.Draw(rail)
    centered(rd,(550,72),'BORE EXPANSIONS',75,(18,23,38),1,(237,239,244))
    rr=rail.rotate(90,expand=True)
    canvas.paste(rr,(32,210),rr)
    d.rectangle((207,0,215,1499),fill=(13,20,38))
    canvas.paste(scene.resize((1290,1100),Image.Resampling.NEAREST),(210,0))
    d=ImageDraw.Draw(canvas)
    d.rectangle((250,42,1460,118),fill=(5,13,31))
    centered(d,(855,80),'A SPACE ODDITY',39,(160,231,249))
    d.rectangle((250,924,1460,1000),fill=(5,13,31))
    centered(d,(855,960),'REPAIR THE ANTENNA  /  GET HOME',33,(197,225,239))
    # The exact expansion title, not the earlier incorrect BORE OUT! name.
    d.rectangle((210,1000,1499,1499),fill=(9,13,31))
    d.line((255,1010,1455,1010),fill=(78,143,180),width=4)
    centered(d,(855,1136),'BORE',231,(255,201,43),9,(49,27,16))
    centered(d,(855,1320),'-OUT MAN!',132,(247,244,225),7,(38,42,65))
    centered(d,(855,1448),'EXPANSION PACK  /  ORIGINAL GBA',35,(136,198,229))
    d.rectangle((2,2,1497,1497),outline=(44,48,63),width=4)
    canvas.save(out/'BORE-EP1-BORE-OUT-MAN-scene-proof.png',dpi=(300,300))
    backdrop.save(out/'EP1-native-orbit-background.png')
    (out/'COVER-NOTES.txt').write_text(
        'The original BORE cover is copied byte-for-byte from the repository.\n'
        'EP1 scene-proof uses actual space.h swBg/swGuy art and staged repair composition.\n'
        'It is a square 1500 x 1500 digital cover proof, not a photographed portrait or an emulator capture.\n'
        'Other six expansion covers are concept plans, not claimed finished.\n')
    print('Original cover preserved; native EP1 action-scene proof generated.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();make(a.out)
