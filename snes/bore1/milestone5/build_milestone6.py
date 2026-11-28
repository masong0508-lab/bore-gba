#!/usr/bin/env python3
"""Native BORE 1 SNES M6 candidate, built on the byte-identical M5 baseline.

Keeps the 65816 simulation and resident SPC700 player. No GBA executable,
external media, or per-frame software framebuffer is required.
"""
from pathlib import Path
import collections, hashlib, json, math, struct, sys
import build_milestone5 as m5
from build_prototype import planar

ROOT=Path(__file__).resolve().parent
DAY_SECONDS,DAY_MINUTES=79,80
NEED_TIMERS=(81,82,83,84)
NEED_PERIODS=(75,60,90,60)
FLOOR=81
PROP_BASE=82
from toukebox_to_spc import IDS, TITLES as PORTED_TITLES
TITLES=("THE DIPPER MAN","THE TICKING BOMB")+PORTED_TITLES
HIDDEN_TITLES=("PORCH LIGHTS","PARK AFTER DARK")
PUBLIC_COUNT=len(TITLES)
TRACK_COUNT=PUBLIC_COUNT+len(HIDDEN_TITLES)
# Fixed native 16-colour tiles; the logical grid and interaction anchors
# are unchanged. Art is baked once at build time, not drawn by the CPU.
def prop(k):
    p=[[2]*16 for _ in range(16)]
    def box(x0,y0,x1,y1,c):
        for y in range(y0,y1):
            for x in range(x0,x1):p[y][x]=c
    def poly(points,c):
        for y in range(16):
            for x in range(16):
                hits=False
                for i,(a,b) in enumerate(points):
                    d,e=points[i-1]
                    if (b>y)!=(e>y) and x<(d-a)*(y-b)/(e-b)+a:hits=not hits
                if hits:p[y][x]=c
    poly([(1,11),(8,8),(15,11),(8,15)],3)
    if k in (0,2,5,6,8):
        top,front,side=((11,9,4),(12,11,5),(10,9,5),(11,12,4),(9,10,5))[(0,2,5,6,8).index(k)]
        poly([(2,4),(8,1),(14,4),(8,7)],top)
        poly([(2,4),(8,7),(8,14),(2,11)],front)
        poly([(8,7),(14,4),(14,11),(8,14)],side)
        box(3,6,6,8,1);box(6,9,7,12,5)
        if k==2:box(9,7,13,9,1)
        if k==6:box(10,7,13,10,12)
        if k==8:box(3,8,6,10,12)
    elif k==1: # bed and pillow
        poly([(1,7),(6,3),(15,7),(9,12)],12)
        poly([(1,7),(9,12),(9,15),(1,10)],5)
        poly([(9,12),(15,7),(15,10),(9,15)],10)
        poly([(2,7),(6,4),(9,6),(5,9)],1)
        poly([(6,9),(10,6),(14,8),(9,11)],11)
    elif k==3: # pet, ears and legs
        box(4,7,12,12,13);box(5,5,11,10,13)
        box(4,3,6,7,10);box(10,3,12,7,10)
        box(6,7,7,8,5);box(9,7,10,8,5)
        box(5,12,7,14,10);box(10,12,12,14,10);box(12,6,14,9,13)
    elif k==4: # doorway with visible depth
        poly([(3,3),(10,1),(14,3),(7,5)],11)
        poly([(3,3),(7,5),(7,15),(3,12)],9)
        poly([(7,5),(14,3),(14,13),(7,15)],4)
        box(9,6,13,12,5);box(10,9,11,10,1)
    else: # park tree
        box(7,8,9,14,10)
        poly([(2,7),(5,2),(10,1),(14,6),(11,10),(5,10)],13)
        poly([(5,2),(10,1),(13,4),(9,7),(4,6)],12)
    return p

# Directional 16x16 voxel-style avatar frames. Each pose is a single
# large hardware OBJ, so walking still costs just four low-table OAM bytes.
AVATAR_BASE=128
AVATAR_FACING,AVATAR_POSE,AVATAR_IDLE=85,86,87
AVATAR_TILES=tuple(AVATAR_BASE+(i//8)*32+(i%8)*2 for i in range(12))

def avatar_frame(direction,pose):
    p=[[0]*16 for _ in range(16)]
    def box(x0,y0,x1,y1,c):
        for y in range(y0,y1):
            for x in range(x0,x1):p[y][x]=c
    def poly(points,c):
        for y in range(16):
            for x in range(16):
                inside=False
                for i,(a,b) in enumerate(points):
                    d,e=points[i-1]
                    if (b>y)!=(e>y) and x<(d-a)*(y-b)/(e-b)+a:inside=not inside
                if inside:p[y][x]=c
    # Dark feet and an actual two-phase gait, independent of position parity.
    left,right=((0,0),(1,-1),(-1,1))[pose]
    box(4,12+left,7,15+left,6);box(9,12+right,12,15+right,6)
    box(3,14+left,7,15+left,5);box(9,14+right,13,15+right,5)
    poly([(3,8),(8,6),(13,8),(8,11)],12)
    poly([(3,8),(8,11),(8,13),(3,11)],7)
    poly([(8,11),(13,8),(13,11),(8,13)],4)
    box(2,9,4,12,10);box(12,9,14,12,10)
    # Top, front and side of the head, with a face only on the facing side.
    poly([(2,3),(7,0),(14,3),(8,6)],13)
    poly([(2,3),(8,6),(8,9),(2,6)],11)
    poly([(8,6),(14,3),(14,6),(8,9)],10)
    if direction in (0,3):
        box(3,5,4,6,6);box(6,6,7,7,6);box(5,7,6,8,8)
    if direction in (1,3):
        box(10,5,11,6,6);box(12,4,13,5,6);box(10,7,11,8,8)
    if direction==2: # rear hair/collar, no eyes drawn through the head
        box(4,4,8,6,9);box(8,4,12,6,9)
    if direction==0:p=[row[::-1] for row in p]
    return p

def extend_avatar_tiles(data):
    data=bytearray(data)
    data.extend(bytes((max(AVATAR_TILES)+18)*32-len(data)))
    for i,base in enumerate(AVATAR_TILES):
        p=avatar_frame(i//3,i%3)
        for dy in (0,8):
            for dx in (0,8):
                tile_id=base+(dy//8)*16+dx//8
                data[tile_id*32:(tile_id+1)*32]=planar([row[dx:dx+8] for row in p[dy:dy+8]])
    assert len(data)<8192
    return bytes(data)

def extend_tiles(data):
    assert len(data)==81*32
    floor=[[3 if ((x+2*y)%8==0 or (x-2*y)%8==0) else 2 for x in range(8)] for y in range(8)]
    data.extend(planar(floor))
    for k in range(9):
        p=prop(k)
        for dy in (0,8):
            for dx in (0,8):data.extend(planar([r[dx:dx+8] for r in p[dy:dy+8]]))
    return extend_avatar_tiles(data)

def decorate_scene(a,scene):
    if scene>=2:return
    for y in range(9,21):
        for x in range(4,28):
            if a[y*32+x] in (64,73):a[y*32+x]=FLOOR
    anchors=((7,10,0),(24,10,1),(7,19,2),(23,19,3),(15,19,4)) if scene==0 else ((7,10,5),(24,10,6),(7,19,7),(23,19,8),(15,19,4))
    for x,y,k in anchors:
        for dy in range(2):
            for dx in range(2):a[(y-1+dy)*32+x-1+dx]=PROP_BASE+k*4+dy*2+dx

def original_cue(which):
    """Two new original 16-bar loops, with three stereo SPC voices.

    Filter-0 looped BRR waveforms, explicit note-offs, 100 Hz score timer.
    Reuses the existing resident driver; no PCM stream or host synthesizer.
    """
    from native_audio import driver,ENTRY,DIR,SAMPLES,ECHO
    ram=bytearray(65536)
    pos=SAMPLES
    for ins in range(3):
        struct.pack_into("<HH",ram,DIR+4*ins,pos,pos)
        wave=[]
        for i in range(32):
            t=2*math.pi*i/32
            v=(math.sin(t) if ins==0 else .72*math.sin(t)+.23*math.sin(2*t) if ins==1 else .75*math.sin(t)+.18*math.sin(3*t))
            wave.append(max(-7,min(7,round(v*7))))
        for off in (0,16):
            ram[pos]=(11<<4)|(3 if off==16 else 0)
            for j in range(8):ram[pos+1+j]=((wave[off+2*j]&15)<<4)|(wave[off+2*j+1]&15)
            pos+=9
    beat=52 if which==0 else 38
    roots=(48,45,41,43) if which==0 else (45,48,43,40)
    thirds=(4,3,4,4) if which==0 else (3,4,4,3)
    motifs=((0,7,12,7,4,7,9,7),(0,3,7,10,12,10,7,3))
    events=collections.defaultdict(lambda:[0,[]])
    def note(t,d,voice,ins,midi,l,r):
        pitch=max(1,min(16383,round(440*2**((midi-69)/12)*32/32000*4096)))
        events[t][1].append(bytes((16*voice,ins,pitch&255,pitch>>8,l,r)))
        events[t+d][0]|=1<<voice
    for bar in range(16):
        root=roots[bar%4];third=thirds[bar%4];start=bar*4*beat
        for j in range(4):
            note(start+j*beat,beat-7,0,0,root-12+(7 if j==3 else 0),50,50)
            note(start+j*beat,beat-10,1,1,root+(0,third,7,third)[j],42,23)
        for j,interval in enumerate(motifs[which]):
            if j==7 and bar%4==3:continue
            # Resolve the minor/major third to the current chord.
            if interval in (3,4):interval=third
            note(start+j*(beat//2),beat//2-5,2,2,root+12+interval,25,48)
    end=16*4*beat
    events[end][0]=255
    stream=bytearray();prev=0
    for tick,(off,starts) in sorted(events.items()):
        delay=tick-prev
        while delay>254:stream.extend((254,0,0));delay-=254
        for n in starts:off&=~(1<<(n[0]//16))
        stream.extend((delay,off,len(starts)))
        stream.extend(b"".join(starts));prev=tick
    stream.extend((255,255))
    seq=pos
    ram[seq:seq+len(stream)]=stream
    code=driver(seq);ram[ENTRY:ENTRY+len(code)]=code
    end=seq+len(stream)
    assert end<=ECHO
    return bytes(ram[ENTRY:end])

def payloads():
    from toukebox_to_spc import convert_all
    native=ROOT/"toukebox_native"
    files=[native/(sid+".bin") for sid in IDS]
    converted=[p.read_bytes() for p in files] if all(p.is_file() for p in files) else convert_all()[0]
    return [(ROOT/"track_0.bin").read_bytes(),(ROOT/"track_31.bin").read_bytes(),*converted,original_cue(0),original_cue(1)]

def upgrade(s,tracks):
    def rep(old,new):
        nonlocal s
        assert s.count(old)==1,(old,s.count(old))
        s=s.replace(old,new)
    rep("from build_prototype import ASM, tile, tileset as old_tileset, planar, picture, PACKS, MISSIONS",
        "from build_prototype import ASM, tile, tileset as old_tileset, planar, picture, PACKS, MISSIONS\nfrom build_milestone6 import extend_tiles, decorate_scene")
    rep("return bytes(data)\n\ndef screen(scene):","return extend_tiles(data)\n\ndef screen(scene):")
    rep("    return struct.pack('<1024H',*a)","    decorate_scene(a,scene)\n    return struct.pack('<1024H',*a)")
    # Keep the logical grid/collision unchanged. Large OBJ0 is anchored
    # around the original foot position; the arena rival is still small.
    rep("W(0xa2,32);L('oam_high');reg(0x2104,0);E(0xca);R(0xd0,'oam_high')",
        "W(0xa2,32);L('oam_high');reg(0x2104,0);E(0xca);R(0xd0,'oam_high');reg(0x2102,0);reg(0x2103,1);reg(0x2104,2);reg(0x2104,0)")
    rep("call('draw_scene');call('sprite');call('hud');reg(0x4200,1)",
        "setdp(85,3);call('draw_scene');call('sprite');call('hud');reg(0x4200,1)")
    rep("ld(MOVED);R(0xf0,'no_sprite');call('sprite')",
        "call('avatar_tick');ld(MOVED);R(0xf0,'no_sprite');call('sprite')")
    rep("ld(PX);E(0x0a,0x0a,0x0a);sta(0x2104);ld(PY);E(0x0a,0x0a,0x0a);sta(0x2104);ld(PX);E(0x29,1,0x18,0x69,74);sta(0x2104)",
        "ld(PX);E(0x0a,0x0a,0x0a,0x38,0xe9,4);sta(0x2104);ld(PY);E(0x0a,0x0a,0x0a,0x38,0xe9,8);sta(0x2104);ld(85);E(0x0a,0x18,0x65,85,0x18,0x65,86,0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'avatar_tiles');sta(0x2104)")
    rep("E(op,pos);nz(MOVED);E(0x60);L('dir'+str(i))",
        "E(op,pos);setdp(85,i);jmp('avatar_step');L('dir'+str(i))")
    rep("    L('move_done');E(0x60)",
        "    L('move_done');E(0x60)\n    L('avatar_step');ld(86);cmp(1);R(0xd0,'pose_a');setdp(86,2);R(0x80,'pose_done');L('pose_a');setdp(86,1);L('pose_done');setdp(87,7);nz(MOVED);E(0x60)\n    L('avatar_tick');ld(87);R(0xf0,'avatar_idle_done');E(0xc6,87);R(0xd0,'avatar_idle_done');E(0x64,86);nz(MOVED);L('avatar_idle_done');E(0x60)")
    rep("    L('tiles');a.b.extend(tileset());",
        f"    L('avatar_tiles');a.b.extend(bytes({AVATAR_TILES!r}))\n    L('tiles');a.b.extend(tileset());")
    # 60 frames -> one second. Independent needs timers, nominal 12-minute
    # day. Time remains 8-bit counters, no division in the game loop.
    a=s.index("    L('clock');E(0xe6,CLOCK);")
    z=s.index("    # Write all HUD fields",a)
    s=s[:a]+'''    L('clock');E(0xe6,CLOCK);ld(CLOCK);cmp(60);longif(0x90,'advance_done','second_elapsed');E(0x64,CLOCK)
    for i,(p,timer,period) in enumerate(zip((FOOD,REST,WASH,FUN),(81,82,83,84),(75,60,90,60))):
        E(0xe6,timer);ld(timer);cmp(period);R(0x90,'need'+str(i));E(0x64,timer);ld(p);R(0xf0,'need'+str(i));E(0xc6,p);dirty();L('need'+str(i))
    E(0xe6,79);ld(79);cmp(60);R(0x90,'advance_done');E(0x64,79,0xe6,80);ld(80);cmp(12);R(0x90,'advance_done');E(0x64,80)
    E(0xe6,DAY);ld(DAY);cmp(100);R(0x90,'day_ok');setdp(DAY,1);L('day_ok');dirty();L('advance_done');E(0x60)
'''+s[z:]
    rep("ld(TRACK);E(0x49,3);st(TRACK);call('native_request')",
        f"ld(JL);E(0x29,0x30);cmp(0x30);R(0xd0,'public_track');ld(TRACK);cmp({PUBLIC_COUNT+1});R(0xd0,'hidden_first');imm({PUBLIC_COUNT+2});R(0x80,'track_set');L('hidden_first');imm({PUBLIC_COUNT+1});R(0x80,'track_set');L('public_track');ld(TRACK);cmp({PUBLIC_COUNT+1});R(0x90,'public_direction');imm(1);R(0x80,'track_set');L('public_direction');ld(EL);E(0x29,0x20);R(0xf0,'track_next');ld(TRACK);cmp(1);R(0xd0,'track_prev');imm({PUBLIC_COUNT+1});L('track_prev');E(0x38,0xe9,1);R(0x80,'track_set');L('track_next');ld(TRACK);E(0x18,0x69,1);cmp({PUBLIC_COUNT+1});R(0x90,'track_set');imm(1);L('track_set');st(TRACK);call('native_request')")
    # Resident 64 KiB slots, two LoROM banks each. Dispatch stays bounded
    # and the old 128-byte/frame transfer cap is retained.
    rep("call('native_request');ld(MSU);R(0xf0,'no_track');call('music')",
        "call('native_request');ld(TRACK);cmp(3);R(0xb0,'native_only_track');ld(MSU);R(0xf0,'no_track');call('music');R(0x80,'no_track');L('native_only_track');reg(0x2007,0);E(0x64,PENDING,0x64,78)")
    a=s.index("    L('native_transfer');")
    z=s.index("    L('native_done_bytes');",a)
    lines=["    L('native_transfer');E(0xa6,74);setdp(77,128);L('native_byte');ld(TRACK)"]
    for i in range(1,len(tracks)+1):
        bank=2*i-1
        code=(f"cmp({i});R(0xd0,'track_read{i+1}');" if i<len(tracks) else "")
        code+=f"W(0xe0,0x8000);R(0xb0,'track_high{i}');a.long(0xbf,0x{bank:02x}8000);jmp('native_send');L('track_high{i}');a.long(0xbf,0x{bank+1:02x}0000);jmp('native_send')"
        if i<len(tracks):code+=f";L('track_read{i+1}')"
        lines.append("    "+code)
    lines.append("    L('native_send');sta(0x2141);E(0x8a);st(34);sta(0x2140);call('apu_ack');R(0xb0,'native_next');jmp('native_fail');L('native_next');E(0xe8);ld(TRACK)")
    for i,track in enumerate(tracks,1):
        code=(f"cmp({i});R(0xd0,'track_len{i+1}');" if i<len(tracks) else "")
        code+=f"W(0xe0,{len(track)});R(0x80,'native_check_end')" if i<len(tracks) else f"W(0xe0,{len(track)})"
        if i<len(tracks):code+=f";L('track_len{i+1}')"
        lines.append("    "+code)
    lines.append("    L('native_check_end');R(0xf0,'native_done_bytes');E(0xc6,77);R(0xf0,'native_chunk_done');jmp('native_byte');L('native_chunk_done');E(0x86,74,0x60)")
    s=s[:a]+"\n".join(lines)+"\n"+s[z:]
    # Public and hidden native track slots; original SRAM records untouched.
    rep("b'BORE 1 NATIVE M5'","b'BORE 1 NATIVE M6'")
    rep("rom=bytearray(0x40000);","rom=bytearray(0x80000);")
    for i,track in enumerate(tracks[2:],3):
        off=(2*i-1)*0x8000
        # Payloads are embedded by the host builder before checksum creation.
        anchor="    rom[0x7fc0:0x7fd5]"
        rep(anchor,f"    rom[{off}:{off+len(track)}]=bytes.fromhex({track.hex()!r})\n"+anchor)
    rep("bytes([0x20,2,8,1,1,0x33,1])","bytes([0x20,2,9,1,1,0x33,1])")
    return s

def build(*, transform=None):
    tracks=payloads()
    def compose(s):
        s=upgrade(s,tracks)
        return transform(s) if transform is not None else s
    rom,labels=m5.build(tracks[0],tracks[1],transform=compose)
    for i,track in enumerate(tracks,1):
        off=(2*i-1)*0x8000
        assert rom[off:off+len(track)]==track
    return rom,labels

if __name__=="__main__":
    rom,labels=build()
    out=Path(sys.argv[1] if len(sys.argv)>1 else ROOT/"bore1-m6.sfc")
    out.write_bytes(rom)
    print(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),tracks=TITLES,hidden_tracks=HIDDEN_TITLES,scope="native SNES prototype; isometric-style scenery, not full GBA renderer"),indent=2))
