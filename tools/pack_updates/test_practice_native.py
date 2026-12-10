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
