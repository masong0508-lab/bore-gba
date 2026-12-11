"""Compile the GBA BALLZ perspective renderer into the deduplicated EP4 slot."""
from pathlib import Path
import struct
import tempfile
import subprocess
import math
import os
import re
from . import ep4

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BEGIN, LIMIT = 0x19bd000, 0x19cc000

def headers(d,rom):
    # Compile the shipped pose interpolator using the expansion timing tables.
    core=(ROOT/'source/bortua3dcore.h').read_text()
    src=(ROOT/'source/feel.h').read_text()
    src=src[src.index('static const short sinQ'):src.index('static inline int fabsi')]
    def table(name,body):
        nonlocal core
        start=core.index('{',core.index(' '+name+'['))+1
        core=core[:start]+body+core[core.index('};',start):]
    table('bzMv',','.join('{0,'+','.join(map(str,struct.unpack_from('<7BxHB',rom,ep4.BALLZ+4+i*16)))+'}' for i in range(6)))
    table('bzMvA',','.join(map(str,rom[ep4.WINDUP:ep4.WINDUP+6])))
    defs="""typedef unsigned char u8;
typedef unsigned short u16;
typedef signed short s16;
typedef unsigned int u32;
typedef signed int s32;
static inline int rnd8(void){return 0;}
"""
    (d/'view_core.h').write_text(defs+src+core[:core.index('static inline int bzProj(')]+'\n#endif\n')
    # Quantized slopes for the mat and shaded, antialiased-looking orb materials.
    def array(ty,name,values):
        return f'static const {ty} {name}[]={{'+','.join(map(str,values))+'};\n'
    (d/'depth_scales.h').write_text(array('u16','depth_scales',
        [202*65536//depth for depth in range(2048,10240)]))
    out=array('u16','roots',[math.isqrt(i*4096) for i in range(2049)])
    start=[0]; span=[]; lit=[];offset=[]
    for r in range(1,20):
        start.append(len(span))
        for y in range(-r,r+1):
            dx=math.isqrt(r*r+r-y*y)
            span.append(dx)
            offset.append(len(lit))
            for x in range(-dx,dx+1):
                nx,ny=x/(r+.35),y/(r+.35)
                nz=math.sqrt(max(0,1-nx*nx-ny*ny))
                light=-.47*nx-.63*ny+.60*nz
                val=round(2.1+light*3.3)
                if nx>.66 and nz<.58:val=6
                if (nx+.30)**2+(ny+.39)**2<.042:val=7
                if nz<.31 and val!=6:val=0
                lit.append(max(0,min(7,val))*2)
    # OBJ tiles share the exact same shade ramps as the software renderer.
    # Indices 1..8 are opaque, 0 is transparent. No more than 16 KiB in mode 3.
    obj=[];tiles=[0]
    def tile(width,sample):
        assert len(obj)%32==0
        for ty in range(0,width,8):
            for tx in range(0,width,8):
                for y in range(ty,ty+8):
                    for x in range(tx,tx+8,2):
                        obj.append(sample(x,y)|(sample(x+1,y)<<4))
    for r in range(1,16):
        w=8 if r<4 else 16 if r<8 else 32
        tiles.append(512+len(obj)//32)
        def sample(x,y):
            x-=w//2;y-=w//2
            if abs(y)>r:return 0
            row=start[r]+y+r
            dx=span[row]
            if abs(x)>dx:return 0
            return lit[offset[row]+x+dx]//2+1
        tile(w,sample)
    tiles.append(0) # retain spark's original index 17
    tiles.append(512+len(obj)//32)
    tile(16,lambda x,y: 8 if x==8 or y==8 or (abs(x-8)==abs(y-8)<5) else 0)
    out+=array('u8','roster',[row[1] for row in ep4.RIVALS])
    # A shadow with its own palette range in each fighter's glove bank.
    # Keep the contact patch dark and the ID band readable at high angles.
    tiles.append(512+len(obj)//32)
    def ring(x,y):
        rr=(x-16)**2+(y-16)**2
        return 0 if rr>240 else 11 if rr>173 else 10 if rr>132 else 9
    tile(32,ring)
    assert len(tiles)==19 and len(obj)+4096<=10240
    out+=array('u16','tiles',tiles)+array('u8 __attribute__((aligned(4)))','obj',obj)
    (d/'view_tables.h').write_text(out+array('u16','starts',start)+array('u16','offsets',offset)+array('u8','halfspan',span)+array('u8','lightmap',lit))

def build(d,rom,classic=False):
    headers(d,rom)
    addr=ep4.GBA+BEGIN
    (d/'view.ld').write_text('SECTIONS { . = '+hex(addr)+''';
    .code : { *(EXCLUDE_FILE (*libgcc.a:*) .text*) *(.rodata*) . = ALIGN(4); }
    fast_source = .;
    .fast 0x03006008 : AT(fast_source) { *(.fast*) *libgcc.a:*(.text*) . = ALIGN(4); }
    fast_bytes = SIZEOF(.fast);
    ASSERT(fast_bytes <= 0x1c80,"EP4 overlay too large")
    .vars : { *(.bss*) *(.data*) *(COMMON) }
    ASSERT(SIZEOF(.vars)==0,"no persistent data allowed")
    }''')
    # Thumb helpers may use r1 to return via bx. Do not reuse that register
    # across calls even when the compiler sees both sides of the call.
    cmd=['arm-none-eabi-gcc','-mcpu=arm7tdmi','-mthumb','-O2','-fno-ipa-ra','-fomit-frame-pointer','-ffreestanding','-fno-builtin','-fno-strict-aliasing','-fno-unwind-tables','-fstack-usage','-nostdlib','-I.',str(HERE/'ballz_view.c'),'-Wl,-T,view.ld','-o','view.elf','-lgcc']
    if classic:cmd.append('-DBALLZ_CLASSIC_PROPORTIONS')
    subprocess.run(cmd,cwd=d,check=True)
    subprocess.run(['arm-none-eabi-objcopy','-O','binary','view.elf','view.bin'],cwd=d,check=True)
    nm=subprocess.check_output(['arm-none-eabi-nm','view.elf'],cwd=d,text=True)
    syms={k:int(a,16)-ep4.GBA for a,k in re.findall(r'^(\w+) T (\w+)$',nm,re.M)}
    image=(d/'view.bin').read_bytes()
    assert BEGIN+len(image)<=LIMIT,(len(image),LIMIT-BEGIN)
    return image,syms

HOOKS=((0x18e573a,0x18e4478,'camera'),(0x18e79c0,0x18e4478,'camera'),
       (0x18e76a8,0x18e6a00,'scene'),(0x18e79ea,0x18e6a00,'phase_draw'),
       (0x18e7a10,0x18e8400,'display'),(0x18e7e14,0x18e8468,'pause_menu'))
def apply(rom,folder=None,classic=False):
    with tempfile.TemporaryDirectory() as td:
        image,syms=build(Path(folder or td),rom,classic)
    assert rom[BEGIN:LIMIT]==b'\xff'*(LIMIT-BEGIN)
    assert struct.unpack_from('<7I',rom,0x2b0)==(0x090d5d8c,0x090d7a0c,0x040000d4,0x040000d8,0x03006008,0x040000dc,0x03005d88)
    rom[BEGIN:BEGIN+len(image)]=image
    for call,old,new in HOOKS:
        assert rom[call:call+4]==ep4._bl(call,old)
        rom[call:call+4]=ep4._bl(call,syms[new])
    # display() handles the framebuffer transfer, including HUD-only frames.
    assert rom[0x18e7a14:0x18e7a18]==bytes.fromhex('169a794b')
    assert struct.unpack_from('<I',rom,0x18e7c08)[0]==0x84004b00
    rom[0x18e7a14:0x18e7a16]=struct.pack('<H',0xe008)
    # Retain 1097 timer ticks per game step. Allow catch-up after 4..7
    # display intervals instead of silently slowing combat after three.
    assert struct.unpack_from('<I',rom,0x18e7810)[0]==4*1097-1
    assert struct.unpack_from('<H',rom,0x18e7d64)[0]==0x2303
    struct.pack_into('<I',rom,0x18e7810,8*1097-1)
    struct.pack_into('<H',rom,0x18e7d64,0x2307)
    # Keep move messages above the actors in the live 3D scene.
    assert rom[0x18e7f56:0x18e7f5a]==bytes.fromhex('02233420')
    rom[0x18e7f56:0x18e7f5a]=bytes.fromhex('01231c20')
    # Original card has both flag at sp+52. Return to the same text code
    # as the original one-fighter path. Do not discard the card's key polling.
    p=0x18e7206
    assert rom[p:p+4]==ep4._bl(p,0x18e5768)
    assert rom[0x18e7222:0x18e7226]==ep4._bl(0x18e7222,0x18e5cc0)
    rom[p:p+8]=struct.pack('<H',0x980d)+ep4._bl(p+2,syms['card'])+struct.pack('<H',0xe00b)
    return dict(renderer_bytes=len(image),cameras=['Side','Chase','High'],lighting=4,angles='pitched camera, dynamic framing, orbiting stage card',ground_rings=2,edge_warning_mm=500,
                fighter_profiles=len(ep4.RIVALS),creator_hairstyles=15,session_marks=4,session_pins=4,
                geometry='classic reference' if classic else 'tapered torso and limbs; unchanged physics')

def verify(rom):
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)
        headers(d,rom)
        subprocess.run(['cc','-std=c11','-fno-strict-aliasing','-O2','-I.','-no-pie','-fsanitize=address,undefined','-fno-sanitize-recover=all',str(HERE/'test_ballz_view.c'),'-o','test'],cwd=d,check=True)
        # Match the other host tests. The container disallows LSan's ptrace.
        env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0')
        return subprocess.check_output([str(d/'test')],cwd=d,text=True,env=env).strip().splitlines()
