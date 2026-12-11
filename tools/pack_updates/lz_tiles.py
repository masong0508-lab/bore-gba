"""Rebuild each original OBJ pose from a single stream of occupied tiles."""
from pathlib import Path
from struct import unpack_from
import subprocess
import tempfile

HERE=Path(__file__).resolve().parent
LOAD=0x19ea968
CALL=0x18e01fc
STAMP=0x19d2b14
SIZE=4096
BASE=0x08000000


def decode(buf,offset):
    """Simulate SWI 0x12. The last halfword must have committed before
    reading a byte in it. Return both data and aligned stream end."""
    header,=unpack_from('<I',buf,offset)
    assert offset%4==0 and header&255==16 and 0<header>>8<=SIZE
    n=header>>8
    out=bytearray()
    p=offset+4
    while len(out)<n:
        flags=buf[p]
        p+=1
        for i in range(8):
            if len(out)==n:
                break
            if flags & (128>>i):
                length=(buf[p]>>4)+3
                distance=((buf[p]&15)<<8)+buf[p+1]+1
                p+=2
                assert 2<=distance<=len(out) and len(out)+length<=n
                for _ in range(length):
                    assert len(out)-distance<(len(out)&~1)
                    out.append(out[-distance])
            else:
                out.append(buf[p])
                p+=1
    end=(p+3)&~3
    assert buf[p:end]==bytes(end-p)
    return bytes(out),end


def expand(buf, offset):
    size, count = unpack_from('<HH',buf,offset-4)
    pixels, end = decode(buf,offset)
    assert end==offset+size and 0<count<=64
    frame = bytearray(SIZE)
    consumed = last = 0
    for first,after in zip(buf[end:end+2*count:2],buf[end+1:end+2*count:2]):
        assert last<=first<after<=128
        length = 32*(after-first)
        frame[32*first:32*after] = pixels[consumed:consumed+length]
        consumed+=length
        last=after
    assert consumed==len(pixels) and len(frame)==SIZE
    padded=(end+2*count+3)&~3
    assert buf[end+2*count:padded]==bytes(padded-end-2*count)
    return bytes(frame),pixels,padded


def encode(rom,raw):
    from .ep4 import _bl
    assert len(raw)%SIZE==0
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        subprocess.run(['cc','-O3','-std=c11','-Wall','-Werror',HERE/'lz_crop.c',
                        '-o','compress'],check=True,cwd=d)
        payload=subprocess.check_output([d/'compress'],input=raw,cwd=d)
        subprocess.run(['arm-none-eabi-gcc','-mcpu=arm7tdmi','-mthumb','-Os',
                        '-fno-unwind-tables','-ffreestanding','-fno-builtin','-nostdlib',
                        '-Wall','-Werror',f'-Wl,-Ttext={BASE+LOAD:#x},-e,load',
                        HERE/'lz_load.c','-o','hook.elf'],check=True,cwd=d)
        subprocess.run(['arm-none-eabi-objcopy','-O','binary','-j','.text',
                        'hook.elf','hook.bin'],check=True,cwd=d)
        hook=(d/'hook.bin').read_bytes()
    assert 0<len(hook)<=256 and rom[LOAD:LOAD+len(hook)]==b'\xff'*len(hook)
    assert rom[CALL:CALL+4]==bytes.fromhex('181812df')
    rom[CALL:CALL+4]=_bl(CALL,LOAD)
    rom[LOAD:LOAD+len(hook)]=hook
    index=[]
    shared={}
    stream=bytearray()
    size=4*(len(raw)//SIZE+1)
    pos=0
    for i in range(0,len(raw),SIZE):
        frame,_,nextpos=expand(payload,pos+4)
        assert frame==raw[i:i+SIZE]
        if frame not in shared:
            shared[frame]=size+len(stream)+4
            stream+=payload[pos:nextpos]
        index.append(shared[frame])
        pos=nextpos
    assert pos==len(payload)
    return index,stream,len(shared)


def verify(rom,art,at,count):
    """Compare both encodings to source art, then exercise the actual
    installed pose loader for every frame in both OBJ tile banks."""
    from unicorn import (Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_HOOK_INTR,
                         UC_HOOK_MEM_WRITE,UC_HOOK_CODE)
    from unicorn.arm_const import (UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_PC,
                                   UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R4)
    original=(art/'bortua_fighters.lz').read_bytes()
    source=(art/'bortua_fighters.bin').read_bytes()
    fmt=f'<{count+1}I'
    old=unpack_from(fmt,original)
    new=unpack_from(fmt,rom,at)
    bios_bytes=sum(unpack_from('<I',rom,at+s)[0]>>8 for s in new[:-1])
    occupied_bytes=sum(32 for i in range(0,len(source),32) if any(source[i:i+32]))
    assert bios_bytes==occupied_bytes,(bios_bytes,occupied_bytes)
    assert old[0]==4*(count+1) and old[-1]==len(original)
    packed={}
    refs=sorted(set(new[:-1]))+[new[-1]+4]
    assert refs[0]==old[0]+4 and at+new[-1]<=0x19a1000
    for offset,next_offset in zip(refs,refs[1:]):
        frame,data,pos=expand(rom,at+offset)
        assert pos==at+next_offset-4
        packed[BASE+at+offset]=data
    uc=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
    vram=0x06014000
    stage=vram-SIZE
    actor=0x02001e4c
    stack=0x03007800
    stop=0x098e0000
    for addr,size in ((0x02000000,0x40000),(0x03000000,0x8000),
                      (0x04000000,0x1000),(stage,0x3000),(stop,0x110000)):
        uc.mem_map(addr,size)
    uc.mem_write(stop,bytes(rom[0x18e0000:0x19f0000]))
    stamped=rom[STAMP:STAMP+2]!=b'\xff\xff'

    def dma(cpu,access,addr,size,value,ctx):
        src,dst=unpack_from('<II',cpu.mem_read(0x040000d4,8))
        n=(value&65535)*4
        if dst==dest:
            assert value>>16==0x8400
            assert src==stage and dst==dest and n==SIZE
            assert history==(['bios','stamp'] if stamped else ['bios'])
            assert cpu.mem_read(dest,SIZE)==b'\x55'*SIZE
            cpu.mem_write(dst,bytes(cpu.mem_read(src,n)))
            history.append('publish')
            return
        assert history==['bios'] and n>0 and stage<=dst<dst+n<=stage+SIZE
        if value>>16==0x8500:
            assert cpu.mem_read(src,4)==bytes(4)
            cpu.mem_write(dst,bytes(n))
        else:
            assert value>>16==0x8400 and dst<=src and src+n<=stage+SIZE
            cpu.mem_write(dst,bytes(cpu.mem_read(src,n)))

    def swi(cpu,number,ctx):
        assert number==2 and cpu.mem_read(cpu.reg_read(UC_ARM_REG_PC)-2,2)==b'\x12\xdf'
        addr=cpu.reg_read(UC_ARM_REG_R0)
        assert addr==BASE+at+new[j]
        data=packed[addr]
        start=SIZE-len(data)
        assert cpu.reg_read(UC_ARM_REG_R1)==stage+start and not history
        cpu.mem_write(stage+start,data)
        history.append('bios')

    def stamp(cpu,addr,size,ctx):
        # Verify the unaltered base and actor ID before decoration.
        assert cpu.reg_read(UC_ARM_REG_R0)==side and history==['bios']
        assert cpu.reg_read(UC_ARM_REG_R1)==stage and cpu.mem_read(stage,SIZE)==ref
        history.append('stamp')
        cpu.reg_write(UC_ARM_REG_PC,cpu.reg_read(UC_ARM_REG_LR))

    from struct import pack
    uc.hook_add(UC_HOOK_MEM_WRITE,dma,begin=0x040000dc,end=0x040000df)
    uc.hook_add(UC_HOOK_INTR,swi)
    uc.hook_add(UC_HOOK_CODE,stamp,begin=BASE+STAMP,end=BASE+STAMP)
    for j in range(count):
        ref,end=decode(original,old[j])
        assert end==old[j+1] and ref==source[j*SIZE:(j+1)*SIZE]
        for side in (0,1):
            dest=vram+SIZE*side
            history=[]
            uc.mem_write(stage,b'\xaa'*SIZE)
            uc.mem_write(dest,b'\x55'*SIZE)
            slot=actor+side*168+60
            uc.mem_write(slot,pack('<4i',j%93,-1,j//279,j//93%3))
            uc.reg_write(UC_ARM_REG_R0,side)
            uc.reg_write(UC_ARM_REG_SP,stack)
            uc.reg_write(UC_ARM_REG_LR,stop+1)
            uc.reg_write(UC_ARM_REG_R4,0x76543210)
            uc.emu_start(0x098e01c9,stop,count=4500)
            assert uc.reg_read(UC_ARM_REG_PC)==stop and uc.reg_read(UC_ARM_REG_SP)==stack
            assert uc.reg_read(UC_ARM_REG_R4)==0x76543210
            assert uc.mem_read(slot+4,4)==pack('<I',j%93)
            assert history==(['bios','stamp','publish'] if stamped else ['bios','publish'])
            assert uc.mem_read(dest,SIZE)==ref,(side,j)
    return dict(matched_original_frames=count,thumb_frame_loads=count*2,optional_stamp=stamped,occupied_tile_bytes=bios_bytes)
