"""Native Bortua Fighter Arcade art and animation for the isolated EP4 update."""
from pathlib import Path
from struct import pack, unpack_from

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'source' / 'art'
FIGHTERS = 0x18E8490
ARENA = 0x19D3578
FX = 0x19E6178
RESERVED_3D = (0x19C2000, 0x19CC000)
FRAME_COUNT = 837


def dedup(rom):
    """Reuse identical compressed frame streams. bfTiles reads absolute
    offsets indexed by pose and needs no next-offset length. Each BIOS
    stream has its own output size and four-byte alignment. Never merge
    different animations, crop anchors, frame numbers or palette entries.
    """
    data = (ART / 'bortua_fighters.lz').read_bytes()
    assert data == rom[FIGHTERS:ARENA]
    fmt = f'<{FRAME_COUNT+1}I'
    offsets = unpack_from(fmt, data)
    assert offsets[0] == 4*len(offsets) and offsets[-1] == len(data)
    shared = {}
    frames, stream = [], bytearray()
    for start, end in zip(offsets, offsets[1:]):
        raw = data[start:end]
        assert (start | end) % 4 == 0 and raw[:4] == b'\x10\x00\x10\x00'
        if raw not in shared:
            shared[raw] = offsets[0] + len(stream)
            stream += raw
        frames.append(shared[raw])
    used = offsets[0] + len(stream)
    assert FIGHTERS + used <= RESERVED_3D[0]
    rom[FIGHTERS:ARENA] = (pack(fmt, *frames, used) + stream).ljust(len(data), b'\xff')
    return {'unique_lz_frames':len(shared), 'bytes_recovered':len(data)-used}


def apply(rom):
    return {**dedup(rom),**layer(rom)}


def verify(rom):
    data = (ART / 'bortua_fighters.lz').read_bytes()
    fmt = f'<{FRAME_COUNT+1}I'
    offsets = unpack_from(fmt, data)
    frames = unpack_from(fmt, rom, FIGHTERS)
    for start,end,off in zip(offsets, offsets[1:], frames):
        assert off % 4 == 0 and offsets[0] <= off < off+(end-start) <= frames[-1]
        assert rom[FIGHTERS+off:FIGHTERS+off+(end-start)] == data[start:end]
    assert FIGHTERS + frames[-1] <= RESERVED_3D[0]
    return {'matched_original_frames':FRAME_COUNT, **verify_native(rom)}

# Match the standing plane to the simulation. At row 137 a free fighter
# stops at 29/210 and momentum takes them off the slab beyond 17/222.
GROUND = 137
HORIZON = 78
FOCAL = 231
DECK_HALF = 103
SAFE_HALF = 91


def arena():
    """Inverse projection of a copper-inlaid basalt pier at sunset."""
    import numpy as np
    from numpy import sin, cos, hypot, exp, floor
    ss = 3
    y, x = (np.mgrid[:160*ss, :240*ss] + .5) / ss

    def clip(x):
        return np.clip(x, 0, 1)

    def mix(a, b, f):
        a, b = np.asarray(a), np.asarray(b)
        return a + (b-a)*clip(f)[..., None]

    def tint(a, f):
        return f[..., None] * np.asarray(a)

    def put(at, c):
        nonlocal img
        img = np.where(at[..., None], c, img)

    # Two cloud decks, broken rim light and a brighter band of mist.
    h = HORIZON
    img = mix((9,13,48), (91,54,114), y/44)
    img = mix(img, (243,98,94), (y-39)/25)
    img = mix(img, (252,183,98), (y-61)/16)
    sx, sy = 167, 63
    ds = hypot(x-sx, y-sy)
    img += tint((140,96,15), exp(-ds**2/1400))
    put(ds<15.5, mix((255,255,235), (255,226,100), (y-54)/24))
    for k in range(2):
        a = x*(.037+.02*k)
        b = y*(.21+.14*k)
        n = (sin(a+b*.2 + cos(b))*.61 + cos(a*2 - b*1.13)*.28 +
             sin(2.8*a + b*2.2 + sin(a))*.19 + sin(a*9+b*4.73)*.11)
        w = n + .37*sin(b*.6+a*.23) - .08
        m = clip(1-abs(y-46-5*k)/28) * clip((ds-13)/27) * clip(w*2.8)
        img = mix(img, mix((54,34,99),(209,67,103),(y-29)/39), m*.8)
        img += tint((94,69,41), m*clip(1-abs(w-.14)*5) * clip((y-24)/35))
    for j in range(3):
        u = x*.037 + j*5
        high = (sin(u)*3.3 + sin(1.5*u)*2.1 + cos(4*u)*1.5 +
                cos(u*11)*.54 + sin(u*23)*.32 + abs(x-148)*.051)
        put(y >= h-8+j*4-high, mix((70-j*12,45-j*6,100-j*7),
            (255,143-j*32,102), clip(1-abs(x-sx)/98)*(.9-j*.24)))
    d = np.maximum(.4, y-h)
    z = FOCAL*(GROUND-h)/d
    u = (x-120)*z/FOCAL
    # Reflected glints lengthen with perspective. Avoid floor tiles in
    # the reflection by projecting the water from its own lower plane.
    wz, wx = z*1.26, u*1.26
    r = (.47*sin(wx*.12+wz*.51)+.28*cos(wx*.32-wz*.37)+.19*sin(wz*.73+wx*.61))
    glow = clip(1-(abs(x-sx-r*10)/(20+d*.34)))
    sea = mix((171,80,122),(33,28,74),d/42)
    sea += tint((34,27,51),r)
    sea += tint((216,138,66),glow*clip(1.1+r)*clip(1.3-d/56))
    sea += tint((190,180,125),clip(glow*1.3+r-.96)*2.1)
    put(y >= h, sea)

    # Keep the deck lines converging on one horizon, including all narrow
    # warning inlays. A brass compass rose marks the centre of the lane.
    t = z-FOCAL
    radial = hypot(u,t)
    theta = np.arctan2(t,u)
    across = abs(u)
    light = clip(.94-.42*(across/DECK_HALF)**2-.36*(t/270)**2)
    grain = sin(u*.91+t*.13)*cos(t*.36)*sin(u*.18+t*.52)
    base = mix((43,33,65),(101,102,151),light)
    base += tint((9,8,11),sin(floor((u+21)/42)*71+floor((t+21)/42)*5)+grain*.47)
    seam = np.minimum((u+21)%42,(t+21)%42)
    base = mix(base,(36,21,50),clip((1.35-seam)*1.8))
    base += tint((37,33,37),clip(1-abs(seam-1.85)*2))
    base += tint((123,63,26),exp(-((u-54)/28)**2)*clip(.36+t/170))
    base += tint((70,27,22),clip((t-42)/187))
    gold = mix((193,110,53),(255,223,128),.51+.42*sin(u*.15+t*.053))
    base = mix(base, (23,28,68), (radial<=49)*.63)
    engraved = ((abs(radial-49)<1.0)|(abs(radial-44)<.8)|
                ((radial>42)&(radial<51)&(abs(sin(16*theta))<.20))|
                ((radial < 11/(.3+abs(sin(4*theta)))) & (radial>=9)))
    base = mix(base,gold,engraved*.77)
    base = mix(base, (255,189,76), abs(radial-8)<1.5)
    base = mix(base,(83,31,58),across>SAFE_HALF)
    base = mix(base,(218,64,34),(across>SAFE_HALF+3) & (across<101) &
               (((z+across*1.7)%24)<12))
    base = mix(base,gold,(abs(across-SAFE_HALF)<1.65)|(across>100)|(z>577))
    base = mix(base,(252,235,149), (across>102)|(z>593))
    put((y>h)&(z<=600)&(across<=DECK_HALF),base)
    wall = (across>DECK_HALF)&(across<DECK_HALF*1.26)&(abs(x-120)>FOCAL*DECK_HALF/600)
    put(wall,mix((68,42,65),(21,17,45),(across-DECK_HALF)/22))
    put(wall&(across<108), (137,57,56))
    img = img.reshape(160,ss,240,ss,3).mean((1,3))
    q = np.clip(np.rint(img/8),0,31).astype(np.uint16)
    return (q[:,:,0] | (q[:,:,1]<<5) | (q[:,:,2]<<10)).astype('<u2').tobytes()


def tiles(p):
    """4-bit, 1D OBJ tile order."""
    h,w = p.shape
    rows = p.reshape(h//8,8,w//8,8).transpose(0,2,1,3)
    return (rows[...,::2] | rows[...,1::2] << 4).tobytes()


# Side islands are independent 64 x 32 layers, two per opponent. OAM
# palettes 7..15 already use entries 0..3. Use only entries 4..15 here.
def island(theme, right, seed):
    import numpy as np
    from math import sin
    rng = np.random.default_rng(seed)
    a = np.zeros((32,64),dtype=np.uint8)

    def dot(x,y,c):
        if 0<=x<64 and 0<=y<32:
            a[y,x] = c

    def box(x,y,w,h,c):
        a[max(0,y):max(0,y+h),max(0,x):max(0,x+w)] = c

    def line(x,y,X,Y,c):
        n = max(1,abs(X-x),abs(Y-y))
        for i in range(n+1):
            dot(x+round(i*(X-x)/n),y+round(i*(Y-y)/n),c)

    def pagoda(x,b,levels):
        for k in range(levels):
            y=b-5*k
            w=levels-k+3
            box(x-w+1,y-5,2*w-1,6,5)
            box(x,y-4,w-1,4,7)
            for j in range(-w+2,w-1,3):
                box(x+j,y-4,1,2,10)
            for j in range(-w-2,w+3):
                e = abs(j)
                wy = y-7+min(3,e)-max(e-w,0)
                box(x+j,wy,1,2+(e<w),4)
                if j>0:
                    dot(x+j,wy,9)
        line(x,y-10,x,y-5,4)
        dot(x,y-10,10)

    def pine(x,b,h):
        line(x,b,x,b-h,4)
        for j in range(2,h,3):
            d=max(1,round(j*.37))
            line(x-d,b-h+j+1,x,b-h+j-1,4)
            line(x+d,b-h+j+1,x,b-h+j-1,4)
            box(x-d,b-h+j+1,d*2,1,5)

    def tower(x,b):
        for i in range(16):
            w=3-i//7
            box(x-w,b-i,2*w+1,1,6 if (i//4)%2 else 4)
            dot(x+w,b-i,9 if (i//4)%2 else 7)
        box(x-3,b-15,7,2,4)
        box(x-2,b-18,5,3,5)
        box(x-1,b-18,3,3,11)
        box(x-3,b-19,7,1,4)
        box(x-1,b-20,3,1,4)
        dot(x,b-21,4)

    def bridge(x,b):
        for i in range(62):
            y=b-4-round(16*((i-(x+17))/34)**2)
            if i<x:
                y=b-4-round(16*((i-(x-17))/34)**2)
            if i%4==0:
                line(i,b,i,y,6)
            dot(i,y,5)
            if i%7==0:
                dot(i,y-1,9)
        for j in (x,x+34):
            box(j-1,b-17,3,24,4)
            line(j+1,b-17,j+1,b,7)
            dot(j,b-18,10)
        line(0,b,61,b,4)
        line(0,b-1,61,b-1,8)

    def skyline(x,b,count):
        for i in range(count):
            h=int(rng.integers(5,19))
            w=int(rng.integers(4,8))
            box(x,b-h,w,h,5)
            box(x+w-2,b-h,2,h,7)
            if i%2:
                box(x+1,b-h-2,2,2,4)
                line(x+2,b-h-5,x+2,b-h,4)
                dot(x+2,b-h-5,10)
            for r in range(b-h+2,b-1,3):
                for j in range(x+1,x+w-1,2):
                    if rng.integers(3):
                        dot(j,r,10 if rng.integers(3) else 14)
            x+=w+1

    # A rocky breakwater, the landmark and the last few rows of reflection.
    for x in range(62):
        top=21+round(x*.095 + 1.1*sin(.16*x+seed) + rng.random())
        box(x,top,1,28-top,5)
        line(x,top+3,x,27,4)
    if theme==0:
        pagoda(30,23,3)
        pagoda(47,25,1)
        for x in [10,15,20,41,55]:
            pine(x,25,8+x%5)
    elif theme==1:
        tower(34,22)
        box(16,17,11,6,4)
        for x in range(17,26,3):
            dot(x,19,10)
        for x in [12,22,43,49,53]:
            pine(x,25,4+x%6)
    elif theme==2:
        skyline(7,24,8)
    elif theme==3:
        for x in range(1,59,3):
            pine(x,26,int(rng.integers(6,21)))
        pagoda(39,24,2)
    elif theme==4:
        bridge(17,20)
        pine(8,24,9)
    else:
        # Torii gate at the top of the breakwater.
        for x in [8,14,18,46,52,58]:
            pine(x,26,6+x%7)
        for x in (26,39):
            box(x,9,3,15,4)
            line(x+2,10,x+2,22,8)
        box(22,8,24,3,4)
        box(21,13,26,2,4)
        for x in range(18,50):
            y=7-max(0,abs(x-34)-11)//2
            box(x,y,1,2,4)
            dot(x,y,8)
        for x in [24,43]:
            box(x,15,2,3,9)
            dot(x,16,11)
    for x in range(61):
        if (x+seed)%5==0:
            dot(x,26,9)
        for y in range(28,32):
            if rng.random()<.7-.16*(y-28):
                dot(x,y,7 if (x+seed)%5 else 10)
    return tiles(a[:,::-1] if right else a)


VIEWS = [(0,1),(5,3),(2,4),(1,2),(4,1),(3,0),(2,5),(4,3),(5,0)]


def extra_tiles():
    import numpy as np
    data = bytearray()
    for phase in range(4):
        # A pennant's fly edge travels a larger arc than its pinned hoist.
        a=np.zeros((32,16),dtype=np.uint8)
        a[1:,14]=4
        a[1:,15]=8
        a[0:2,13:16]=10
        for x in range(14):
            y=4+round(1.6*np.sin(phase*1.571+x*.43)*(14-x)/14)
            a[y:y+11,x]=7 if x<3 else 8
            a[y,x]=10
            a[y+10,x]=9
            if abs(x-8)<=3:
                a[y+5-abs(x-8),x]=11
                a[y+5+abs(x-8),x]=11
        a[23:31,12:16]=5
        a[24:28,13:15]=10
        data += tiles(a)
    for heights in [(1,1,2,2,3),(3,3,3,3,3),(6,5,5,4,3),(3,2,2,3,3)]:
        a=np.zeros((8,16),dtype=np.uint8)
        for x,y in enumerate(heights):
            a[y,3+x]=a[y,12-x]=5
        a[4,7:9]=5
        data+=tiles(a)
    a=np.zeros((16,16),dtype=np.uint8)
    a[2:14,7]=5
    for y in range(4,12):
        a[y,8:8+(y-3)*3//4]=9
        a[y,7-(y-3)//2:7]=10
    a[12,1:15]=5
    a[13,3:13]=4
    a[15,4:11]=7
    data+=tiles(a)
    for f in range(2):
        a=np.zeros((8,16),dtype=np.uint8)
        for x,y in ((3,4),(7,1),(10,6)):
            a[y,x-1-f:x+2+f]=10 if f==0 else 9
        data+=tiles(a)
    return bytes(data)


def contact_points(rom):
    """Track the lowest two foot clusters per pose in unmirrored coordinates."""
    import numpy as np
    packed = np.fromfile(ART/'bortua_fighters.bin',dtype=np.uint8)
    pixels = np.stack((packed&15,packed>>4),axis=1).reshape(
        FRAME_COUNT,16,8,8,8).transpose(0,1,3,2,4).reshape(FRAME_COUNT,128,64)
    raw=bytearray()
    for i,p in enumerate(pixels):
        anchor = rom[0x18E3FA8+i]
        footprint = np.where(p[120:].any(axis=0))[0]
        blobs=[a for a in np.split(footprint,np.where(np.diff(footprint)>1)[0]+1) if a.size>=2]
        if len(blobs)==1 and blobs[0].size>13:
            blobs=np.array_split(blobs[0],2)
        pts=[]
        for g in sorted(blobs,key=len,reverse=True)[:2]:
            pts.extend((int(g.mean())-anchor,int(np.max(np.where(p[:,g])[0]))-124))
        raw+=pack('<4b',*(pts+[127,0]*2)[:4])
    return bytes(raw)


def assemble():
    import subprocess
    import tempfile
    src=Path(__file__).with_suffix('.c').resolve()
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)
        (p/'view.ld').write_text('SECTIONS { . = 0x099cc000; .code : { KEEP(*(.entry)) *(.text*) *(.rodata*) } .vars : { *(.data*) *(.bss*) *(COMMON) } ASSERT(SIZEOF(.vars)==0, "No writable globals") }')
        subprocess.run(['arm-none-eabi-gcc','-mcpu=arm7tdmi','-mthumb','-Os','-fno-unwind-tables',
                        '-ffreestanding','-fno-builtin','-nostdlib','-Wall','-Werror','-Wl,-T,view.ld',
                        '-o','view.elf',str(src),'-lgcc'],cwd=d,check=True)
        subprocess.run(['arm-none-eabi-objcopy','-O','binary','view.elf','view.bin'],cwd=d,check=True)
        return (p/'view.bin').read_bytes()


def layer(rom):
    from .ep4 import _bl
    data=assemble()
    assert len(data) <= 0x900  # the practice menu follows at 099CC900
    assert rom[ARENA:FX]==(ART/'bortua_arena.bin').read_bytes()
    rom[ARENA:FX]=arena()
    frames=b''.join(island(theme,side,j*2+side) for j,pair in enumerate(VIEWS)
                    for side,theme in enumerate(pair))
    misc=extra_tiles()
    feet=contact_points(rom)
    assert len(frames)==18432 and len(misc)==1536 and len(feet)==FRAME_COUNT*4
    for pos,payload in ((0x19CC000,data),(0x19CD000,frames),(0x19D1800,misc),(0x19D1E00,feet)):
        assert rom[pos:pos+len(payload)]==b'\xff'*len(payload)
        rom[pos:pos+len(payload)]=payload
    # bfShow: r10 = shake x, [sp+4] = shake y. Replace only the final
    # shadow pass, branch to the original register and stack restore.
    hook=0x18E0550
    assert rom[hook:hook+10]==bytes.fromhex('8026049b51481d68514b')
    rom[hook:hook+10]=pack('<HH',0x4650,0x9901)+_bl(hook+4,0x19CC000)+pack('<H',0xe05b)
    for off in (0x18E06B0,0x18E2264):
        assert unpack_from('<I',rom,off)[0]==0x07000000+35*8
        rom[off:off+4]=pack('<I',0x07000000+47*8)
    return {'arcade_layer_bytes':len(data),'parallax_pairs':len(VIEWS),
            'foot_anchors':FRAME_COUNT,'pennant_frames':4,'gull_frames':4}


def verify_native(rom):
    """Step the installed Thumb code from the live bfShow hook to its
    epilogue. Check transfer bounds, both facing directions, every pose,
    each sky pair, ring-outs and the send-off path which reuses OBJ VRAM.
    """
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_MEM_WRITE
    from unicorn.arm_const import UC_ARM_REG_SP, UC_ARM_REG_R10, UC_ARM_REG_PC

    base=0x08000000
    p=0x02001E4C
    o=p+168
    sendoff=0x0203C494
    sp=0x03007800
    start=0x098E0550
    stop=0x098E0612
    obj=0x07000000
    uc=Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    for addr,size in ((0x02000000,0x40000),(0x03000000,0x8000),
                      (0x04000000,0x1000),(0x05000000,0x1000),
                      (obj,0x1000),(0x098E0000,0x110000)):
        uc.mem_map(addr,size)
    assert unpack_from('<I',rom,0x18E2A54)[0]==p-4
    uc.mem_write(0x098E0000,bytes(rom[0x18E0000:0x19F0000]))
    transfers=[]

    def dma(cpu,access,addr,size,value,extra):
        src,dst=unpack_from('<II',cpu.mem_read(0x040000D4,8))
        assert (value>>16)==0x8400
        transfers.append((src,dst,(value&65535)*4))

    uc.hook_add(UC_HOOK_MEM_WRITE,dma,begin=0x040000DC,end=0x040000DF)

    def draw(clock=32,stage=0,pose=0,x=80,y=0,face=1,dx=0,dy=0,hide=0,hit=False):
        transfers.clear()
        uc.mem_write(0x05000200+44,pack('<H',0x1234))
        uc.mem_write(obj,b'\xaa'*1024)
        uc.mem_write(p-4,pack('<I',clock))
        uc.mem_write(sendoff,pack('<i',hide))
        uc.mem_write(sp+4,pack('<i',dy))
        for j,a in enumerate((p,o)):
            name=unpack_from('<I',rom,0x18E3D58+stage*20)[0]
            vals=[0]*42
            vals[0]=(x+j*40)*256
            vals[2]=y
            vals[4]=-face if j else face
            vals[11]=clock+j*13
            if hit and not j:
                vals[8],vals[11]=6,0
            vals[15]=pose%93
            vals[17]=pose//279
            vals[18]=pose//93%3
            vals[25]=name
            uc.mem_write(a,pack('<42i',*vals))
        uc.reg_write(UC_ARM_REG_SP,sp)
        uc.reg_write(UC_ARM_REG_R10,dx)
        uc.emu_start(start+1,stop,count=1200)
        assert uc.reg_read(UC_ARM_REG_SP)==sp and uc.reg_read(UC_ARM_REG_PC)==stop
        assert uc.reg_read(UC_ARM_REG_R10)&0xffffffff==dx&0xffffffff
        oam=uc.mem_read(obj,1024)
        assert oam[:33*8]==b'\xaa'*(33*8) and oam[47*8:]==b'\xaa'*(1024-47*8)
        if not clock and not hide:
            src,dst,size=transfers.pop()
            assert 0x099CC000<=src<0x099CC900 and dst==0x06010000+998*32 and size==32
        assert transfers==([] if clock or hide else [
            (0x099CD000+2048*stage,0x06010000+886*32,2048),
            (0x099D1800,0x06010000+950*32,1536)])
        rows=[unpack_from('<HHH',oam,k*8) for k in range(47)]
        if hide:
            assert all(r[0]==512 for r in rows[33:])
            return
        offset=min(8,max(-8,(x-100)>>3))
        assert rows[42][1]&511==((((clock+208)>>3)&255)-16-dx-offset)&511
        assert rows[45][1]&511==(-8-dx-offset)&511
        assert rows[46][1]&511==(184-dx-offset)&511
        assert all(886<=r[2]&1023<=998 for r in rows[37:])
        assert (rows[43][2]&1023==998)==(x<44 and y<=0)
        assert (rows[44][2]&1023==998)==(x+40>195 and y<=0)
        kit=unpack_from('<H',uc.mem_read(0x05000200+44,2))[0]
        assert (kit!=0x1234)==(stage!=8 and pose%93<53)
        for j in range(2):
            a=rows[33+2*j:35+2*j]
            feet=unpack_from('<4b',rom,0x19D1E00+pose*4)
            if y>0:
                assert all(r[0]==512 for r in a)
            elif y<0 or feet[0]==127:
                assert a[0][2]==(0x4344 if y<-20 else 0x4340) and a[1][0]==512
            else:
                for k,(fx,fy) in enumerate(zip(feet[::2],feet[1::2])):
                    root=x+40*j-dx+fx*(face if not j else -face)
                    if fx==127 or not 17<=root<=222:
                        assert a[k][0]==512
                    else:
                        assert a[k]==(0x4400+134-dy+fy,(root-9)&511,0x4344)

    for stage in range(9):
        draw(clock=0,stage=stage)
    for pose in range(FRAME_COUNT):
        draw(pose+1,pose%9,pose,80,0,1,2,-1)
    for x in (17,29,80,120,170,182):
        for y in (-52,-1,0,1,40):
            draw(x=x,y=y,dx=-2,dy=1,face=-1)
    draw(hide=1)
    draw(clock=487,hit=True)
    return {'thumb_pose_pairs':FRAME_COUNT,'thumb_platform_edges':30,
            'thumb_backdrop_transfers':9,'thumb_sendoff_hidden':True,'thumb_continuous_clock':True}
