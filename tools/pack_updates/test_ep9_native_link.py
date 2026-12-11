"""Test the source-linked EP9 ARM entry using symbols from its own ELF.

The GBA bus fixture executes the compiled episode, not an imitation of its
renderer or trip loop. It intercepts the native VBlank/input interfaces and
DMA3 only; the actual game must resume, hop, checkpoint and restore mode 3.
This is not a substitute for power-cycle or whole-game emulator QA.
"""
import argparse
from pathlib import Path
import struct
import subprocess

ALPHABET = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"


def encode(value, stop):
    digits = [0] * 7
    check = 9
    for i in range(6, -1, -1):
        d = value & 31
        if i == 0:
            d |= stop << 2
        digits[i] = d
        value >>= 5
        check = (check * 13 + d) & 31
    return ("".join(ALPHABET[d] for d in digits) + ALPHABET[check] + "\0").encode()


def decode(card):
    digits = [ALPHABET.index(chr(c)) for c in card[:8]]
    check = 9
    for digit in digits[6::-1]:
        check = (check * 13 + digit) & 31
    assert digits[7] == check and digits[0] < 28 and card[8] == 0
    value = digits[0] & 3
    for digit in digits[1:7]:
        value = value * 32 + digit
    return value, digits[0] >> 2


def verify(rom, elf):
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
    from unicorn.arm_const import (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2,
                                   UC_ARM_REG_PC, UC_ARM_REG_LR, UC_ARM_REG_SP)
    symbols = {}
    for row in subprocess.check_output(["arm-none-eabi-nm", "--defined-only", str(elf)], text=True).splitlines():
        parts = row.split()
        if len(parts) == 3:
            symbols[parts[2]] = int(parts[0], 16)
    entry, wait, keys = [symbols[n] & ~1 for n in ("ep9NativeVisit", "ep9NativeWait", "ep9NativeKeys")]
    assert all(0x08000000 <= a < 0x09800000 for a in (entry, wait, keys))

    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    for addr, length in ((0x08000000,0x02000000),(0x02000000,0x40000),
                         (0x03000000,0x8000),(0x04000000,0x1000),
                         (0x05000000,0x1000),(0x06000000,0x18000)):
        cpu.mem_map(addr, length)
    cpu.mem_write(0x08000000, rom)
    iw = symbols["__iwram_start__"]
    lma = symbols["__iwram_lma"] - 0x08000000
    n = symbols["__iwram_end__"] - iw
    cpu.mem_write(iw, rom[lma:lma+n])
    for a in (wait, keys):
        cpu.mem_write(a, bytes.fromhex("7047"))
    sp, stop = 0x0203fa00, 0x08000100
    resident, card, frame = 0x02001000, 0x02001100, 0x02008000
    palette, vram, reg = 0x05000000, 0x06000000, 0x04000000
    appearance = bytes((i * 13 + 7) & 255 for i in range(25))
    colors = b"".join(struct.pack("<H", i * 113 & 0x7fff) for i in range(256))
    pixels = bytes((i * 17 + 9) & 255 for i in range(76800))
    sprites = bytes((i * 3 + 17) & 255 for i in range(0x4000))
    value = 9 | 2<<5 | 34<<7 | 3<<13 | 1<<15 | 2<<16 | 1<<21 | 2<<23 | 3<<25
    original = encode(value,5)
    polls = []
    mode_waits = 0
    current = 0
    script = []
    transfers = 0

    def vblank(uc, addr, size, context):
        nonlocal mode_waits, current
        display = struct.unpack("<H",uc.mem_read(reg,2))[0]
        polls.append(display)
        if display & 7 == 4 and not display & 0x80:
            mode_waits += 1
            current = script[mode_waits-1] if mode_waits <= len(script) else 0
        else:
            current = 0

    def key(uc, addr, size, context):
        uc.reg_write(UC_ARM_REG_R0, current)

    def dma(uc, access, addr, size, value, context):
        nonlocal transfers
        assert addr == 0x040000dc and size == 4
        ctrl = value & 0xffffffff
        if not ctrl & 0x80000000:
            return
        src,dst = struct.unpack("<II", uc.mem_read(0x040000d4,8))
        width = 4 if ctrl & 0x04000000 else 2
        count = ctrl & 0xffff
        assert count and not ((src|dst) % width)
        assert vram <= dst and dst+width*count <= vram+0x18000
        assert ctrl & 0x00600000 == 0
        mode = (ctrl >> 23) & 3
        if mode == 2:
            data = bytes(uc.mem_read(src,width))*count
        else:
            assert mode == 0
            data = bytes(uc.mem_read(src,width*count))
        uc.mem_write(dst,data)
        transfers += 1

    cpu.hook_add(UC_HOOK_CODE,vblank,begin=wait,end=wait)
    cpu.hook_add(UC_HOOK_CODE,key,begin=keys,end=keys)
    cpu.hook_add(UC_HOOK_MEM_WRITE,dma,begin=0x040000dc,end=0x040000df)

    def call(display, actions):
        nonlocal mode_waits, current, script, transfers
        polls.clear()
        mode_waits = current = transfers = 0
        script = actions
        cpu.mem_write(resident,appearance)
        cpu.mem_write(card,original)
        cpu.mem_write(frame,pixels)
        cpu.mem_write(palette,colors)
        cpu.mem_write(vram+0x14000,sprites)
        cpu.mem_write(reg,struct.pack("<H",display))
        for r,v in ((UC_ARM_REG_R0,resident),(UC_ARM_REG_R1,card),(UC_ARM_REG_R2,frame),
                    (UC_ARM_REG_SP,sp),(UC_ARM_REG_LR,stop+1)):
            cpu.reg_write(r,v)
        cpu.emu_start(entry+1,stop,count=12_000_000)
        assert cpu.reg_read(UC_ARM_REG_PC)==stop and cpu.reg_read(UC_ARM_REG_SP)==sp
        assert bytes(cpu.mem_read(reg,2))==struct.pack("<H",display)
        assert bytes(cpu.mem_read(resident,25))==appearance
        assert bytes(cpu.mem_read(frame,len(pixels)))==pixels
        assert bytes(cpu.mem_read(palette,len(colors)))==colors
        assert bytes(cpu.mem_read(vram+0x14000,len(sprites)))==sprites
        if display&7==3:
            assert bytes(cpu.mem_read(vram,len(pixels)))==pixels
        return bytes(cpu.mem_read(card,9))

    assert call(0x404,[])==original and not transfers
    assert call(0x403,[2,0])==original
    # Saved trip starts at Dispatch. A continues, R goes one stop to
    # the tram, and START opens notes. SELECT commits the checkpoint.
    after = call(0x403,[1,0,256,0,8,4,0])
    bits, destination = decode(after)
    assert bits & 0x0fe3ffff == value & 0x0fe3ffff
    assert destination == 6 and after != original
    return {"native_cancel_preserves_card": True, "native_resume_stop": destination,
            "frame_bytes_restored":len(pixels),"sprite_bytes_preserved":len(sprites),
            "dma_transfers":transfers}


def verify_night(rom, elf):
    """Drive the actual compiled Night Shift through title, bay and exit."""
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
    from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_PC, UC_ARM_REG_LR, UC_ARM_REG_SP
    import hashlib

    symbols = {}
    for row in subprocess.check_output(["arm-none-eabi-nm","--defined-only",str(elf)],text=True).splitlines():
        p=row.split()
        if len(p)==3:
            symbols[p[2]]=int(p[0],16)&~1
    names=("nightNativeVisit","nightNativeFrame","nightNativeLook","nightNativeShow",
           "nightNativeSound","ep9NativeKeys","ep9NativeWait")
    entry,framefn,lookfn,showfn,soundfn,keyfn,waitfn=(symbols[n] for n in names)
    cpu=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
    for addr,n in ((0x08000000,0x02000000),(0x02000000,0x40000),(0x03000000,0x8000)):
        cpu.mem_map(addr,n)
    cpu.mem_write(0x08000000,rom)
    iw=symbols["__iwram_start__"]
    n=symbols["__iwram_end__"]-iw
    lma=symbols["__iwram_lma"]-0x08000000
    cpu.mem_write(iw,rom[lma:lma+n])
    for a in (framefn,lookfn,showfn,soundfn,keyfn,waitfn):
        cpu.mem_write(a,b"\x70\x47")
    frame,look,stop,sp=0x02008000,0x02001000,0x08000100,0x0203fa00
    data=bytes((i*13+7)&255 for i in range(25))
    guard=b"\xa5"*64
    frame_size=76800
    cpu.mem_write(look,data)
    cpu.mem_write(frame-64,guard)
    cpu.mem_write(frame+frame_size,guard)
    images=[]
    sounds=[]
    progress=0x02001200
    prior=struct.pack("<30HII",0,4,*([0]*28),2,2)
    cpu.mem_write(progress,prior)
    # Complete the first bay using the actual four-push solution.
    script=[1,0,16,0,16,0,16,0,16,0,2,0,2]
    step=0
    current=0

    def handle(uc,address,size,context):
        nonlocal step,current
        if address==framefn:uc.reg_write(UC_ARM_REG_R0,frame)
        elif address==lookfn:uc.reg_write(UC_ARM_REG_R0,look)
        elif address==keyfn:uc.reg_write(UC_ARM_REG_R0,current)
        elif address==soundfn:sounds.append(uc.reg_read(UC_ARM_REG_R0))
        else:
            if address==showfn:
                images.append(hashlib.sha256(uc.mem_read(frame,frame_size)).hexdigest())
            current=script[step] if step<len(script) else 0
            step+=1
    for a in (framefn,lookfn,showfn,soundfn,keyfn,waitfn):
        cpu.hook_add(UC_HOOK_CODE,handle,begin=a,end=a)

    cpu.reg_write(UC_ARM_REG_SP,sp)
    cpu.reg_write(UC_ARM_REG_LR,stop+1)
    cpu.reg_write(UC_ARM_REG_R0,progress)
    cpu.emu_start(entry+1,stop,count=12_000_000)
    assert cpu.reg_read(UC_ARM_REG_PC)==stop and cpu.reg_read(UC_ARM_REG_SP)==sp
    assert len(images)>=7 and images[0]!=images[-1],images
    assert 10 in sounds and 12 in sounds,sounds
    expected=struct.pack("<30HII",4,4,*([0]*28),3,3)
    assert bytes(cpu.mem_read(progress,len(expected)))==expected
    assert bytes(cpu.mem_read(look,25))==data
    assert bytes(cpu.mem_read(frame-64,64))==guard
    assert bytes(cpu.mem_read(frame+frame_size,64))==guard
    return dict(night_native_frames=len(images),night_resident_unchanged=True,frame_guards=True,
                saved_best_preserved=True,new_bay_best=4,gold=3,clean=3)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom",type=Path)
    p.add_argument("elf",type=Path)
    a=p.parse_args()
    rom=a.rom.read_bytes()
    print(verify(rom,a.elf))
    print(verify_night(rom,a.elf))
