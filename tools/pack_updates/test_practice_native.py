"""Exercise the installed practice hooks at the original match controller call sites."""
import struct


def verify(rom):
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
    from unicorn.arm_const import (UC_ARM_REG_R0, UC_ARM_REG_R4, UC_ARM_REG_R5,
                                   UC_ARM_REG_R9, UC_ARM_REG_SP, UC_ARM_REG_PC,
                                   UC_ARM_REG_LR)

    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    for address, size in ((0x08000000, 0x2000000), (0x02000000, 0x40000), (0x03000000, 0x8000)):
        cpu.mem_map(address, size)
    cpu.mem_write(0x08000000, bytes(rom))
    marker = 0x02001840
    sp = 0x03007800
    armor = bytes(range(16))

    def run(start, end):
        cpu.reg_write(UC_ARM_REG_SP, sp)
        cpu.emu_start(start + 1, end, count=500)
        assert cpu.reg_read(UC_ARM_REG_PC) == end and cpu.reg_read(UC_ARM_REG_SP) == sp
        assert bytes(cpu.mem_read(marker-16, 16)) == armor
        assert bytes(cpu.mem_read(marker+1, 16)) == armor

    # Capture what the native HUD sees on its first paint, immediately after
    # both native fighter resets. No save or mission hardware is mapped.
    def display(uc, addr, size, ctx):
        hud_calls.append((addr, uc.reg_read(UC_ARM_REG_R0)))
        uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))

    for hud in (0x098e0b08, 0x098e70bc):
        cpu.hook_add(UC_HOOK_CODE, display, begin=hud, end=hud)
    cpu.mem_write(marker-16, armor)
    cpu.mem_write(marker+1, armor)
    checks = 0
    for ballz in (False, True):
        if ballz:
            choose, slot, multiple = 0x098e751c, 84, 128
            start, hud, actor, stride, health = 0x098e76a4, 0x098e70bc, 0x0203c340, 144, 40
            leave, cleanup, wins, actor_reg = 0x098e7a2e, 0x098e7e20, 68, UC_ARM_REG_R5
            next_round, victory, defeat = 0x098e7a40, 0x098e7fe4, 0x098e80c4
        else:
            choose, slot, multiple = 0x098e238a, 100, 172
            start, hud, actor, stride, health = 0x098e28b2, 0x098e0b08, 0x02001e4c, 168, 20
            leave, cleanup, wins, actor_reg = 0x098e303e, 0x098e3212, 48, UC_ARM_REG_R9
            next_round, victory, defeat = 0x098e3054, 0x098e355c, 0x098e36c0
        for practice, stage, hp in [(0,0,100), (1,0,100), (9,8,100), (17,0,25), (25,8,25)]:
            cpu.mem_write(marker, bytes([practice]))
            cpu.mem_write(sp, bytes(220))
            run(choose, choose+4)
            assert struct.unpack('<I', cpu.mem_read(sp+slot,4))[0] == stage, 'wrong starting rival'
            assert struct.unpack('<I', cpu.mem_read(sp+multiple,4))[0] == stage*4, 'wrong rival table offset'

            fighters = bytearray(b'\xa5' * (2*stride))
            for offset in (health, stride+health):
                struct.pack_into('<2i', fighters, offset, 100, 100)
            cpu.mem_write(actor, bytes(fighters))
            cpu.reg_write(UC_ARM_REG_R0, 30)
            cpu.reg_write(UC_ARM_REG_R4, 987654)
            hud_calls = []
            run(start, start+4)
            assert hud_calls == [(hud, 30)] and cpu.reg_read(UC_ARM_REG_R4) == 987654
            struct.pack_into('<2i', fighters, health, hp, hp)
            assert bytes(cpu.mem_read(actor, len(fighters))) == fighters, 'incorrect initial health or damage trail'

            for p, o, ladder_target in [(1,0,next_round), (0,1,next_round), (2,0,victory), (0,2,defeat)]:
                cpu.mem_write(marker, bytes([practice]))
                cpu.mem_write(actor+wins, struct.pack('<I', p))
                cpu.mem_write(actor+stride+wins, struct.pack('<I', o))
                cpu.reg_write(actor_reg, actor)
                run(leave, cleanup if practice else ladder_target)
                assert cpu.mem_read(marker,1)[0] == (32+p if practice>=16 else practice)
                checks += 1
    return checks


def verify_labels(rom):
    """Read the actual Face/Mark and Gear/Pin captions from a rendered editor."""
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
    from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_PC, UC_ARM_REG_SP, UC_ARM_REG_LR
    from . import ep4, fitting

    title="EP5 Doin' BorverTime"
    columns={'E':[127,73,73,73,65], 'P':[127,9,9,9,6], '5':[39,69,69,69,49],
             'D':[127,65,65,34,28], 'o':[56,68,68,56], 'i':[125], 'n':[124,8,4,120],
             "'":[4,3], 'B':[127,73,73,73,54], 'r':[124,8,4], 'v':[28,32,64,32,28],
             'e':[56,84,84,24], 'T':[1,1,127,1,1], 'm':[124,4,120,4,120]}
    expected=set()
    x=0
    for ch in title:
        if ch==' ':
            x+=3
            continue
        for dx,col in enumerate(columns[ch]):
            expected.update((x+dx,y) for y in range(7) if col&(1<<y))
        x+=len(columns[ch])+1
    left=165-x//2
    assert 95<=left and left+x<=236
    expected={(left+dx,118+y) for dx,y in expected}
    cpu=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
    for addr,size in [(ep4.GBA,0x2000000),(0x02000000,0x40000),(0x03000000,0x8000),(0x06000000,0x18000)]:
        cpu.mem_map(addr,size)
    cpu.mem_write(ep4.GBA,bytes(rom))

    def hook(cpu,addr,size,ctx):
        if addr==0x080279c4:
            k=next(inputs)
            if k==2:
                pixels=struct.unpack('<3120H',cpu.mem_read(0x06000000+114*480,3120*2))
                actual={(i%240,114+i//240) for i,c in enumerate(pixels) if c==31+24*32+9*1024}
                assert actual==expected
            cpu.reg_write(UC_ARM_REG_R0,k)
        cpu.reg_write(UC_ARM_REG_PC,cpu.reg_read(UC_ARM_REG_LR))
    for addr in [0x098e1e80,0x099d2b18,0x08027e08,0x0802f1f8,0x080279c4]:
        cpu.hook_add(UC_HOOK_CODE,hook,begin=addr,end=addr)
    for tab in [256,512]:  # R reaches FACE from STYLE; L wraps to GEAR.
        inputs=iter([0,tab,0,128,0,128,0,128,0,16,0,2,0])
        stop=0x08010000
        cpu.reg_write(UC_ARM_REG_SP,0x03007800)
        cpu.reg_write(UC_ARM_REG_LR,stop+1)
        cpu.emu_start(ep4.GBA+fitting.START+1,stop,count=2500000)
        assert cpu.reg_read(UC_ARM_REG_PC)==stop and next(inputs,None) is None
    return 2
