"""Pose-aware native 4bpp character layers for Arcade, the editor and cards."""
from pathlib import Path
from struct import pack,unpack_from
import subprocess,tempfile
from . import ep5

FIRST=0x19a8000
NIGHT=0x19b8000
STAMP=0x19d2b14
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

class Ink(dict):
    """Tiny indexed sprite pen. Dots preserve the original, 0 cuts a pixel."""
    def put(self,x,y,rows):
        for v,row in enumerate(rows.split('/')):
            for u,k in enumerate(row):
                if k!='.':self[x+u,y+v]=int(k,16)
        return self

    def ball(self,x,y,w,h,hi=12,lo=11):
        for j in range(-h,h+1):
            for i in range(-w,w+1):
                d=(i/(w+.25))**2+(j/(h+.25))**2
                if d<=1:self[x+i,y+j]=1 if d>.69 else (hi if j<=0 and i>=-w//2 else lo)
        return self

    def line(self,x,y,X,Y,c):
        n=max(abs(x-X),abs(y-Y),1)
        for i in range(n+1):self[round(x+(X-x)*i/n),round(y+(Y-y)*i/n)]=c
        return self

    def stream(self):
        out=bytearray()
        for y in sorted({y for x,y in self}):
            a=sorted(x for x,j in self if j==y)
            while a:
                n=1
                while n<len(a) and a[n]==a[0]+n:n+=1
                out+=pack('<bbB',a[0],y,n)
                out+=bytes(self[x,y] for x in a[:n])
                del a[:n]
        return bytes(out)+b'\0\0\0'

def head(kind):
    a=Ink()
    wide=kind in (3,4,8)
    a.put(-6,-8,'....111111.../..1123334311./.122334444431/1222334444431/1223333344431/1223333333331/1223333333331/1223333333331/1223333333331/1223333333431/.122333334331/..12233332331/..12233333321/...122233321./....1222221../.....11111...')
    a.put(-6,0,'1221/1332/1232/.111')
    if wide:a.put(-6,2,'.1222/.1222/.12222/..12222222221/...111111111')
    if kind in (1,6):a.put(-3,4,'1233333321/.12223321/..112221/...1111')
    return a

def hair(k):
    a=Ink()
    if k==3:return a
    if k==12:
        a.put(-5,-15,'....11..11/...1ba11c1/..1bccbcc1./.1bcccfcc1/1bbcccccbb1/1bcccccbbb1/1bccccbbb1/1bccbbbb1/1bbbbbb1/11bbb11')
        return a
    a.ball(-1,-5,7,5)
    a.put(-7,-6,'1bbbbbccccccc1/1bbbbbbbbbbcc1/1bbbbb11111111/1bbbb1/1bbb1/.1bb1')
    if k==0:a.put(-5,-7,'bbcccccccb/bbcccccccb/bbbbbbcccb')
    if k==1:a.put(-7,-6,'1bbcccccccccc1/1bbcccccccccc1/1bbbbbbbbbbbb1/11111111111111')
    if k in (2,7,9,10,11):
        a.put(-7,-7,'1bbccccccc1cc1/1bbccccccb1cc1/1bbbccccb113b1/1bbbcccb123321/1bbbccb133333/1bbbcb1/1bbbb1')
    if k in (2,9):
        a.put(-8,-4,'1bbbcc1/1bbbcc1/1bbbcc1/1bbbcc1/1bbbbb1/1bbbbb1/1bbbbbb1/1bbccbb1/1bbbbbb1/11111111')
        if k==2:a.put(-9,4,'.1bbccbb1/.1bbcccb1/.1bbbccbb1/1bbbbccbb1/1bbbcbcb1/1bbbbbb1/1b111b1/11..11')
    if k in (4,13):
        a.put(-9,-13,'......1...1/..1..1b1.1c1..1/..1b11cb1cc111c1/1.1cccbbcccccbb1/1b1cccccccfccb1/1bcccccccccccbb1/.1bbccccccccbbbb1/..1bbbbbbbbbb111')
        if k==13:a.put(0,-7,'ccc1ccc1/bb1ccc1/1bcc11/1cb1/1b1')
    if k in (5,14):
        for x,y in [(-6,-5),(-5,-8),(-2,-10),(2,-10),(5,-8),(5,-6)]:
            a.ball(x,y,4 if k==5 else 2,4 if k==5 else 2)
    if k==6:a.put(-8,-12,'111111111111111/1bcccccccccfcc1/1bcccccccccccc1/1bbccccccccccc1/1bbccccccccccc1/1bbbbbbbbbbbbb1/1bbbbbbbbbbbbb1')
    if k in (7,10,11):
        yy=-4 if k==7 else -9
        a.ball(-8,yy,3,3,14,5)
        a.put(-13,yy-1,'..1111/.1cccb1/1bcccbb1/1bccbb1/1bccb1/1bcb1/1bcb1/1bcb1/1bbcb1/1bbcb1/.1bbb1/..1bbb1/...1bb1/....11')
        if k==11:a.ball(6,-6,3,3).put(7,-5,'1bb1/1cc1/1bc1/1bc1/1bb1/1bb1/.1b1/.11')
    if k==8:a.ball(-4,-11,4,4).put(-6,-9,'1eee1')
    return a

def facebits():
    eyes=['1111..11/2f1123f1','1ff1..f1/1f11..11','..11..1./11....11','1fff1.f1/1f1f1.11/1111..11',
          '1111..11/.ff1..f1','1ff1..f1/1f11..11/1111..11','1111..11/.1f1..1f','..11...1/..11...1',
          '11111.11/1ff1..f1/..11...1','1f11..1f/ff1f..ff/1f11..11','1111..11/..11...1/2222..22','.111..11/111....1',
          '1f11..1f/f11f..f1/1111..11','11111.11/1f11..f1/11cf..1f','1111..11/11ff..1f','1ff1..f1/11f1..11/1111..1f']
    mouths=['1111','1..1/.11','111/1e1/111','11111/1fff1/.111','...1/111.','.11./1..1','1111/1ee1/.11','11111/1f1f1/11111',
            '.1.1./1.1.1','11111/1fff1/1ee1/.11','1.1.1/.1.1','11/..1/11','11111/.fff./.111','..111/11','1111/1ff1/1ee1/1111']
    brows=['','111...11','1111..11/1111..11','11.....1/..11..1','..11..1/11.....1','11111111','..11..11/11','..1...1','1b11..b1/1111..11']
    glasses=['','.111...11/1f3b111f1/13b31.1b1/.111...11','11111.111/1f3311131/13331.131/11111.111',
             '111111111/1fc1111c1/.1111.111','11.....11/1f1111111/.1fc1.1c1/..11...1','ddddddddd/1faa111f1/1a9a1.191/11111.111','111111111/1ffccccb1/1ccbbbbb1/111111111']
    hats=['','..1111111111/.166777777661/16667777777661/16666666666661/15555555555551111/111111166666666661/.......1111111111',
          '.....1111/....1ffff1/....1ffff1/..111111111/..166676661/.16667776661/1666666666661/17777777777771/15555555555551/11111111111111',
          '1eeeeeeeeeeee1/1ffffffffffff1/11111111111111',
          '...11111111/..1eeeeeef1/..1e1eeeee1/..1e1eeeee1/..1e1eeeee1/.1ee1eeeeee1/.1ee1eeeeee1/.11111111111',
          '...11111111/..1aaaffaaa1/.1aaaffa99991/1a9aaffa999991/1999affa999991/18888888888881/1aaafffffffff1/1aa11111111111/1aa1/1991/1111']
    return dict(eye=[Ink().put(-2,-1,x) for x in eyes],mouth=[Ink().put(1,3,x) for x in mouths],
                brow=[Ink().put(-2,-3,x) for x in brows],glass=[Ink().put(-3,-2,x) for x in glasses],
                hat=[Ink().put(-7,y,x) for x,y in zip(hats,[0,-11,-14,-5,-12,-11])],
                beard=[Ink(),Ink().put(-4,1,'1b1..111111/1bb11bbbbbb/1bbb11bbb11/1bbbbb11bb1/.1bbbccbbb1/..1bbbbbb1/...111111'),
                       Ink().put(-4,1,'1b1...11111/1bb11bbbbbb1/1bbc11111bb1/1bbccbbbcb1/.1bbccbbcb1/..1bccbcb1/...1bcbbb1/....1bcb1/.....1bb1/......11')],
                mark=[Ink(),Ink().put(-4,1,'ee/eefe/..ee'),Ink().put(-4,1,'.e./efe/.e.'),Ink().put(-6,1,'111/.e./111'),Ink().put(-3,-2,'.eee./ef33e/e331e/.eee./.e/.e')],
                pin=[Ink(),Ink().put(-2,-2,'11111/1fff1/1e1e1/1eee1/11111'),Ink().put(-2,-2,'e.e.e/efffe/.eee./.111.'),Ink().put(-2,-2,'.e.e./eefee/eeeee/.eee./..e..'),Ink().put(-2,-2,'.eee./ef1fe/ef11e/efffe/.eee.')])

def rival(i,face):
    a=head(i)
    a.update(hair([4,0,3,12,14,3,10,0,3][i]))
    for key,sel in [('eye',[4,8,0,11,4,6,6,1,0]),('brow',[3,1,8,2,3,3,6,1,0]),('mouth',[0,1,5,7,3,0,4,4,0])]:
        a.update(face[key][sel[i]])
    if i==0:a.put(-8,-6,'1eeeeeeeeeeeee1/1efffffffffffe1/1eeeeeeeeeeeee1').put(-15,-8,'11/1e1111/.1eeef111/..111eeee1/.11eee111/1eee11/1111')
    if i==1:
        a.ball(-8,-7,4,4).ball(5,-10,3,3).put(-8,-6,'1ee1/.1e1/..e/..f').put(-6,2,'e/f/e')
    if i==2:
        a.update(face['beard'][2])
        a.ball(-4,-11,4,4).put(-6,-8,'1eeeee1').put(-6,-5,'1cc1/1bc1/1bc1/1bb1').put(-3,1,'..11ccccc/11ccbbbbcc1/cc11.11..1cc1/b1........11')
    if i==3:a.put(-6,-4,'1bbbc1/1bbbb1/1bb1/1bb1/.1cb1/.1bb1/..1bb1/...11')
    if i==4:a.update(face['beard'][1])
    if i==5:
        a.ball(-1,-2,8,9,6,5).put(-4,-3,'11111111111/13222222331/13ff1333f11/12222223221/11111111111/15566677771/15556666661/1555555551/111111111')
        a.put(-12,0,'11111/1666511/.1155551/...11111')
    if i==6:a.put(-6,2,'e/f/e').put(-3,-7,'cccccccc1/bbccbccc1/1bb1.1bc1/b1....11')
    if i==7:a.put(-9,-14,'.....111...11/..111ccc111c1/11bcffcccccc11/1bccccccfcccfc1/.1bbcccccfcffc1/.1bcccfcccccccc1/..1bcccccbbbbbb1/..1bbbccbb11111/...1bbbcc1/....1bbb1')
    if i==8:
        a.put(-7,-8,'...111111111../..1bcffffffc1./.1bcfffffcccb1/1bccfcccccccb1/1bbbbbbbbbbbb1/1b111111111111/1b1eeeeeeeeee1/1b1fff1111eee1/1b111111111111/1bcbbcccbbbcb1/.1f1bbccb1bcb1/..1bb111111111/...1bfcbcbcb1/....1bccccc1/.....111111')
    return a

def kit(i):
    # Index from the centre of the torso. Clipping is against shirt pixels.
    a=Ink()
    def stripe(x,y,u,v,c):
        a.line(x-1,y,u-1,v,1).line(x,y,u,v,c)
    if i==0:
        stripe(-3,-10,7,6,8);stripe(10,-10,0,10,9)
        a.put(-6,-5,'1111/1ee1/1fe1/1111')
    elif i==1:
        stripe(4,-10,4,10,8)
        for y in (-7,-3,1,5):a.put(1,y,'1eee1/..f')
    elif i==2:
        stripe(-5,-11,8,6,9);stripe(-4,-11,9,6,10)
        for y in range(8,11):a.line(-9,y,9,y-3,8 if y==10 else 14)
    elif i in (3,4):
        for u in range(-1,2):
            a.line(1+u,-9,3+u,-1,2+u+1)
            a.line(4+u,-9,4+u,-3,3)
        stripe(-4,-10,-2,0,8);stripe(10,-10,7,0,8)
        if i==3:
            for y in (0,3):stripe(-6,y,4,y+5,15);stripe(9,y+1,4,y+5,15)
        else:a.put(0,0,'..111../.1fff1./1f111f1/1f1e1f1/1f111f1/.1fff1./..111..')
    elif i==5:
        for j,c in enumerate((8,10,8)):
            a.line(-6+j,-9,8+j,8,c).line(9-j,-9,-6-j,8,c)
        a.put(0,-3,'1eee1/1fff1/1eee1')
    elif i==6:
        stripe(4,-8,3,11,15);a.put(3,-6,'11/ef/ee/11')
        stripe(-6,-10,0,-4,8)
    elif i==7:
        stripe(-5,-8,6,7,15);stripe(8,-9,2,-4,8)
        for y in (-6,-3):a.line(-12,y,-4,y-2,14)
    elif i==8:
        for y in (-6,0,5):stripe(-9,y,3,y+4,11);stripe(9,y,3,y+4,11)
        a.put(0,-4,'..111../.1eee1./1efffe1/1efefe1/1efffe1/.1eee1./..111..')
    elif i==9:
        a.line(-4,-9,3,-5,5).line(3,-5,8,-9,5)
    elif i==10:
        stripe(-8,-6,3,0,15);stripe(3,0,9,-5,15)
    elif i==11:
        for j in range(4):a.line(-1+j,-9,2+j,-5,3)
        stripe(-3,-10,2,-4,8);stripe(7,-10,2,-4,8)
    elif i==12:
        for j in (-1,6):stripe(j,-10,j+1,2,15)
        a.put(-3,4,'5555555555/57......75/55......55/.55555555.')
    return a

def tables(rom):
    import make_bortua as mk
    import numpy as np
    frames=[pose for _,group in mk.ANIMS for pose in group]
    out=[]
    def array(name,data):
        out.append('static const B '+name+'[]={'+','.join(map(str,data))+'};')
    def layers(name,sets):
        for i,t in enumerate(sets):array(name+str(i),t.stream())
        out.append('static const B*const '+name+'[]={'+','.join(name+str(i) for i in range(len(sets)))+'};')
    table=facebits()
    profiles=[rival(i,table) for i in range(9)]+[head(9)]
    layers('profile',profiles)
    layers('hair',[hair(i) for i in range(15)])
    layers('jersey',[kit(i) for i in range(13)])
    for name,sets in table.items():layers(name,sets)
    coords=[]
    for b,build in enumerate(mk.BODIES):
        for f,p in enumerate(frames):
            anchor=rom[0x18e3fa8+b*279+f]
            def xy(v):
                return (round(np.dot(mk.RT,v)*50-.5)+anchor,round(124-np.dot(mk.UP,v)*50-.5))
            parts=mk.model(p,build)
            def tag(k):
                return next((xy(a[0]) for kind,a,m,t in parts if t==k),(0,0))
            # Neck, left elbow/wrist, right elbow/wrist. Keep the original
            # crop offset to align the other two widths of the same build.
            data=(*tag('face'),*tag('chest'),*tag('delt'),*tag('belt'),*tag('fist'),anchor)
            coords.extend(v&255 for v in data)
    array('pose',coords)
    raw=(ROOT/'source/art/bortua_fighters.bin').read_bytes()
    idle=b''.join(raw[4096*i:4096*(i+1)] for i in (0,279,558))
    out.append('static const U idle[]={'+','.join(map(str,unpack_from('<6144H',idle)))+'};')
    return '\n'.join(out)

def apply(rom):
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)
        (d/'stamps.h').write_text(tables(rom))
        (d/'a.ld').write_text('''SECTIONS {
 . = 0x099a8000; .code : { *(.text*) *(.rodata*) }
 .vars : { *(.data*) *(.bss*) *(COMMON) }
 ASSERT(SIZEOF(.vars)==0,"no state")
 . = 0x099d2b14; .entry : { KEEP(*(.entry)) }
}''')
        cmd=['arm-none-eabi-gcc','-O2','-mcpu=arm7tdmi','-mthumb','-ffreestanding','-fno-ipa-ra','-fno-strict-aliasing','-ffunction-sections','-fno-unwind-tables','-nostdlib','-I.',str(HERE/'atelier.c'),'-Wl,-T,a.ld','-o','a.elf','-lgcc']
        subprocess.run(cmd,cwd=d,check=True)
        sizes=[]
        for section,addr,end in (('.code',FIRST,NIGHT),('.entry',STAMP,0x19d3578)):
            subprocess.run(['arm-none-eabi-objcopy','-O','binary','-j',section,'a.elf','a.bin'],cwd=d,check=True)
            block=(d/'a.bin').read_bytes()
            assert block and addr+len(block)<=end and rom[addr:addr+len(block)]==b'\xff'*len(block),(section,len(block))
            rom[addr:addr+len(block)]=block
            sizes.append(len(block))
    game=ep5.compile_game(False,rom,NIGHT)
    assert len(game)<=0x5000 and rom[NIGHT:NIGHT+len(game)]==b'\xff'*len(game)
    rom[NIGHT:NIGHT+len(game)]=game
    return dict(arcade_layers=sum(sizes),rival_profiles=9,hairstyles=15,eyes=16,mouths=15,
                inside_ep4_night_shift_bytes=len(game))
