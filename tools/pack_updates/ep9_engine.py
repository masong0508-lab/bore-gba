"""BORE 1.5. Replace two hot paths in the Dec 9 shared IWRAM image.

Keep the entry points, colour and clip format, font data, UTF-8 decoder,
startup copies and every expansion hook. No new persistent state.
"""
import hashlib
from pathlib import Path
import struct
import subprocess
import tempfile

IMAGE = 0x10D16C0
RECT = (0x420, 0x518, 'c41ed9c1f32f56ef2aab1d8666fab67f3b99c0457ffb3dfbdc63b1631f3b297c')
TEXT = (0x72C, 0xA70, '5055d68d4d68a9ee4f383434f6b65c0b4a6451dc453bb7cda79bf9bccf0c4255')

# Preserve the original ARM calling convention including r3. EWRAM is on
# a 16-bit bus. Align each row, then use 32-bit multiple stores. Clip,
# compute the row span and replicate the colour only once per rectangle.
FILL = r"""
.arm
    push {r3-r11}
    ldr ip, =0x03005a9c
    ldmia ip, {r4,r5}
    ldr ip, =0x03005fdc
    ldmia ip, {r6,r7}
    add r2,r0,r2
    add r3,r1,r3
    cmp r0,r5
    movlt r0,r5
    cmp r1,r4
    movlt r1,r4
    add r6,r6,r4
    add r7,r7,r5
    cmp r2,r7
    movgt r2,r7
    cmp r3,r6
    movgt r3,r6
    subs r2,r2,r0
    subsgt r3,r3,r1
    ble done
    rsb r1,r1,r1,lsl #4
    add r0,r0,r1,lsl #4
    ldr ip, =0x02027270
    add r0,ip,r0,lsl #1
    mov r1,r3
    ldrh r3,[sp,#36]
    orr r3,r3,r3,lsl #16
    tst r0,#2
    subne r2,r2,#1
    mov r4,r3
    mov r5,r3
    mov r6,r3
    mov r7,r3
    mov r8,r3
    mov r10,r3
    mov r11,r3
row:
    mov ip,r0
    tst r0,#2
    strhne r3,[ip],#2
    mov r9,r2
block:
    subs r9,r9,#16
    stmiage ip!,{r3-r8,r10,r11}
    bgt block
    tst r2,#8
    stmiane ip!,{r3-r6}
    tst r2,#4
    stmiane ip!,{r3-r4}
    tst r2,#2
    strne r3,[ip],#4
    tst r2,#1
    strhne r3,[ip]
    add r0,r0,#480
    subs r1,r1,#1
    bgt row
done:
    pop {r3-r11}
    bx lr
    .ltorg
"""

# Font descriptors retain the ROM tables in this order:
# row offset, width, advance, coverage, accent, cap offset, height, space.
# Stack slots are cursor, clip X endpoints, two first rows (with/without
# accents), end row, framebuffer base, crisp LUT and source stride.
LETTERS = r"""
.thumb
    bx pc
    nop
.arm
    push {r4-r11,lr}
    sub sp,sp,#36
    mov r4,r0
    str r2,[sp]
    mov r10,r3
    ldr r12,=0x03e07c1f
    orr r11,r3,r3,lsl #16
    and r11,r11,r12
    ldr r0,[sp,#72]
    adr r5,small
    adr r2,crisp
    cmp r0,#1
    addgt r5,r5,#32
    movgt r2,#0
    cmp r0,#2
    addgt r5,r5,#32
    str r2,[sp,#28]
    ldr r0,=0x03005a9c
    ldmia r0,{r2,r3}
    ldr r0,=0x03005fdc
    ldmia r0,{r6,r7}
    str r3,[sp,#4]
    add r7,r7,r3
    str r7,[sp,#8]
    ldr r8,[r5,#20]
    sub r1,r1,r8
    sub r2,r2,r1
    add r6,r6,r2
    cmp r2,#0
    movlt r2,#0
    str r2,[sp,#12]
    cmp r2,r8
    movlt r2,r8
    str r2,[sp,#16]
    ldr r0,[r5,#24]
    cmp r6,r0
    movgt r6,r0
    str r6,[sp,#20]
    ldr r0,=0x02027270
    rsb r1,r1,r1,lsl #4
    add r0,r0,r1,lsl #5
    str r0,[sp,#24]
next:
    ldr r1,[sp]
    ldrb r0,[r1]
    cmp r0,#0
    beq end
    cmp r0,#128
    bhs decode
    ldr r2,=0x0203d290
    ldrb r3,[r2]
    cmp r3,#0
    beq decode
    add r1,r1,#1
    str r1,[sp]
    add r2,r2,#4
    ldrsb r0,[r2,r0]
    b glyph
decode:
    @ Keep the original lazy ASCII initialisation and Unicode fallback.
    mov r0,sp
    ldr ip,=0x080003d9
    mov lr,pc
    bx ip
    ldr ip,=0x03e07c1f
glyph:
    cmp r0,#0
    ldrlt r1,[r5,#28]
    addlt r4,r4,r1
    blt next
    @ Width and advance are different in the proportional font.
    ldr r1,[r5,#4]
    ldrb r1,[r1,r0]
    ldr r2,[r5,#8]
    ldrb r2,[r2,r0]
    mov r3,r4
    add r4,r4,r2
    ldr r6,[sp,#4]
    ldr r7,[sp,#8]
    cmp r3,r6
    movgt r6,r3
    add r8,r3,r1
    cmp r8,r7
    movlt r7,r8
    subs r9,r7,r6
    ble next
    ldr r2,[r5,#16]
    ldrb r2,[r2,r0]
    cmp r2,#0
    ldreq r2,[sp,#16]
    ldrne r2,[sp,#12]
    ldr r8,[sp,#20]
    subs r8,r8,r2
    ble next
    @ r6 = source, r7 = screen, r8 = rows, r9 = columns
    ldr r7,[sp,#24]
    add r7,r7,r6,lsl #1
    sub r6,r6,r3
    rsb r3,r2,r2,lsl #4
    add r7,r7,r3,lsl #5
    ldr r3,[r5]
    ldr r3,[r3,r0,lsl #2]
    add r6,r6,r3
    ldr r0,[r5,#12]
    add r6,r6,r0
    mla r6,r1,r2,r6
    sub r1,r1,r9
    str r1,[sp,#32]
    ldr lr,[sp,#28]
scan:
    mov r3,r9
pixel:
    ldrb r0,[r6],#1
    cmp lr,#0
    ldrbne r0,[lr,r0]
    cmp r0,#8
    strhhs r10,[r7]
    bhs step
    cmp r0,#0
    beq step
    @ Expand channels into lanes 0,10,21 and blend in parallel. Each
    @ weighted channel fits eight bits. Mask after the final shift so
    @ the result rounds down exactly as the three old multiplies did.
    ldrh r1,[r7]
    orr r1,r1,r1,lsl #16
    and r1,r1,ip
    sub r2,r11,r1
    mul r0,r2,r0
    add r2,r1,r0,lsr #3
    and r2,r2,ip
    orr r2,r2,r2,lsr #16
    strh r2,[r7]
step:
    add r7,r7,#2
    subs r3,r3,#1
    bne pixel
    ldr r1,[sp,#32]
    add r6,r6,r1
    add r7,r7,#480
    sub r7,r7,r9,lsl #1
    subs r8,r8,#1
    bne scan
    b next
end:
    mov r0,r4
    add sp,sp,#36
    pop {r4-r11,lr}
    bx lr
    .ltorg
    .align 2
small:
    .word 0x090b981c,0x090b9720,0x090b9624,0x090b75b0,0x090b9528,2,9,3
    .word 0x090b71cc,0x090b70d0,0x090b6fd4,0x090aebe4,0x090b6ed8,4,17,5
    .word 0x090ae800,0x090ae704,0x090ae608,0x09080ef4,0x090ae50c,8,40,9
crisp:
    .byte 0,0,2,4,6,8,8,8,8
    .align 2
"""


def _assemble(source):
    with tempfile.TemporaryDirectory() as folder:
        d=Path(folder)
        subprocess.run(['arm-none-eabi-as','-mcpu=arm7tdmi','-o','chunk.o','-'],
                       input='.syntax unified\n'+source, text=True,cwd=d,check=True)
        subprocess.run(['arm-none-eabi-objcopy','-O','binary','chunk.o','chunk.bin'],
                       cwd=d,check=True)
        return (d/'chunk.bin').read_bytes()


def apply(rom):
    assert struct.unpack_from('<III',rom,0x1dc)==(0x090d16c0,0x03000000,0x03004458)
    assert struct.unpack_from('<II',rom,0x3cc)==(0x0203d290,0x0203d294)
    assert struct.unpack_from('<I',rom,IMAGE+0x4404)[0]==0x080003d9
    sizes={}
    for name,(a,b,sha),source in [('rect',RECT,FILL),('text',TEXT,LETTERS)]:
        start,end=IMAGE+a,IMAGE+b
        assert hashlib.sha256(rom[start:end]).hexdigest()==sha
        data=_assemble(source)
        assert len(data)<=end-start,(name,len(data),end-start)
        rom[start:end]=data.ljust(end-start,b'\x00')
        sizes[name]=len(data)
    return dict(iwram_native_bytes=sizes,additional_ram=0,extra_rom_bytes=0)


def verify(old,rom):
    """Execute old and new paths at the game's addresses, checking the
    entire framebuffer plus guards, pen, clip, ASCII cache and ABI. Count
    retired instructions in the two entry points, not hardware cycles."""
    import random
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_BLOCK
    from unicorn.arm_const import (UC_ARM_REG_R0,UC_ARM_REG_PC,UC_ARM_REG_LR,
                                   UC_ARM_REG_SP,UC_ARM_REG_CPSR)
    ram=0x02000000
    iw=0x03000000
    fb=0x02027270
    sp=iw+0x7c00
    end=iw+0x7d00
    rng=random.Random(4509)
    image=rng.randbytes(240*160*2+256)
    saved=tuple(rng.randrange(2**32) for _ in range(8))

    def runner(cart,patched):
        uc=Uc(UC_ARCH_ARM,UC_MODE_ARM)
        for base,size in [(ram,0x40000),(iw,0x8000),(0x08000000,0x1100000)]:
            uc.mem_map(base,size)
        uc.mem_write(0x08000000,bytes(cart[:0x1100000]))
        uc.mem_write(iw,bytes(cart[IMAGE:IMAGE+0x4458]))
        def count(cpu,address,size,_):
            nonlocal ops
            if address<iw+0x72c:ops+=size//4
            elif patched:ops+=size//4+(address==iw+0x72c)
            else:ops+=size//2
        uc.hook_add(UC_HOOK_BLOCK,count,begin=iw+0x3d8,end=iw+0xa6f)
        def call(a,b,c,d,e,clip):
            nonlocal ops
            ops=0
            istext=isinstance(c,str)
            if istext:
                uc.mem_write(ram,c.encode()+b'\0')
                c=ram
            x,y,w,h=clip
            uc.mem_write(iw+0x5a9c,struct.pack('<ii',y,x))
            uc.mem_write(iw+0x5fdc,struct.pack('<ii',h,w))
            uc.mem_write(fb-128,image)
            uc.mem_write(sp,struct.pack('<i',e))
            for i,val in enumerate((a,b,c,d)+saved):
                uc.reg_write(UC_ARM_REG_R0+i,val)
            uc.reg_write(UC_ARM_REG_SP,sp)
            uc.reg_write(UC_ARM_REG_LR,end)
            uc.emu_start(iw+(0x72d if istext else 0x420),end,count=900000)
            assert uc.reg_read(UC_ARM_REG_PC)==end and uc.reg_read(UC_ARM_REG_SP)==sp
            assert not uc.reg_read(UC_ARM_REG_CPSR)&32
            assert tuple(uc.reg_read(UC_ARM_REG_R0+i+4) for i in range(8))==saved
            pixels=uc.mem_read(fb-128,len(image))
            assert pixels[:128]==image[:128] and pixels[-128:]==image[-128:]
            pen=uc.reg_read(UC_ARM_REG_R0) if istext else 0
            return (pixels,pen,uc.mem_read(0x0203d290,132),
                    uc.mem_read(iw+0x5a9c,8),uc.mem_read(iw+0x5fdc,8)),ops
        ops=0
        return call
    compare=[runner(old,False),runner(rom,True)]
    totals={k:[0,0,0] for k in ('text','rect')}
    def check(args):
        (expect,before),(actual,after)=(fn(*args) for fn in compare)
        assert expect==actual,args
        record=totals['text' if isinstance(args[2],str) else 'rect']
        record[0]+=1
        record[1]+=before
        record[2]+=after

    full=(0,0,240,160)
    for sc in (1,2,3,0,4):
        for s in ('BORTUA FIGHTER 1.5','Café à Noël! ¿Qué? É','Ł → 🤔','', 'A / 15   B / 27'):
            for x,y,clip in [(8,40,full),(-7,-1,full),(101,142,(104,143,128,4)),
                             (270,40,full),(17,41,(25,39,17,24))]:
                check((x,y,s,rng.randrange(65536),sc,clip))
    for i in range(80):
        s=''.join(chr(rng.randrange(32,127)) for _ in range(11))
        check((rng.randrange(-20,100),rng.randrange(-10,160),s,
               rng.randrange(65536),rng.randrange(1,4),full))
    for w in range(242):
        for x in (0,1):
            check((x,10,w,3,rng.randrange(65536),full))
    for _ in range(120):
        clip=(rng.randrange(80),rng.randrange(50),rng.randrange(160),rng.randrange(110))
        check((rng.randrange(-75,225),rng.randrange(-60,155),rng.randrange(-4,275),
               rng.randrange(-4,128),rng.randrange(65536),clip))
    check((0,0,240,160,65535,full))
    assert all(after<before for _,before,after in totals.values())
    return {name:dict(matching_cases=n,original_instructions=before,updated_instructions=after)
            for name,(n,before,after) in totals.items()}
