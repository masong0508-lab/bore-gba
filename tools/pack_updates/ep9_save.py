"""EP9 optional flash timing fix for the pinned December 9 main game.

mGBA could leave the first byte of a new realm (the 'K' at slot+32)
erased after the scratch journal was invalidated with 00. Its verification
correctly rejected that save. Extending the existing 5F settling loop to
00 fixes the transition without changing checksums, slot selection, error
handling, chip detection, or the RAM and battery formats.

The replacement fits exactly in the IWRAM copy of flProgRaw. Only the
branch and loop layout changes. All other values keep direct polling.
"""
import hashlib
import struct

IWRAM_IMAGE = 0x10D16C0
START = 0x10D19A4
END = 0x10D19C4
ORIGINAL = bytes.fromhex('5f2c07d028002100054afff7dbff70bc02bc08478023013b1178002bfbd1f1e7')
DRIVER_SHA256 = 'bfbbe374c688858f5f6fc8144f9e23ad86bbf07396b8177786ccc94fa9ec376c'
REVISED = struct.pack('<16H',
    0x2c00, 0xd001,        # cmp r4,0       ; beq settle
    0x2c5f, 0xd103,        # cmp r4,0x5f    ; bne poll
    0x2380, 0x7811,        # settle: movs r3,128 ; loop: ldrb r1,[r2]
    0x3b01, 0xd1fc,        # subs r3,1      ; bne loop
    0x0028, 0x0021,        # poll: movs r0,r5 ; movs r1,r4
    0x4a02,                # ldr r2,[pc,8]  (unchanged timeout of 60000)
    0xf7ff, 0xffd5,        # bl flWait (IWRAM 030002a8)
    0xbc70, 0xbc02, 0x4708 # pop {r4,r5,r6} ; pop {r1} ; bx r1
)


def _check(rom, expected):
    if len(rom) != 0x1B60000 or rom[0x1dc:0x1e8] != struct.pack(
            '<3I',0x08000000+IWRAM_IMAGE,0x03000000,0x03004458):
        raise ValueError('EP9 requires the December 9 main-game IWRAM layout')
    if rom[START:END] != expected:
        raise ValueError('Unexpected flash program routine')
    driver = rom[0x10D1950:START] + ORIGINAL + rom[END:0x10D1A04]
    if hashlib.sha256(driver).hexdigest() != DRIVER_SHA256:
        raise ValueError('Flash command, wait or sector routine differs from December 9')


def apply(rom):
    """Patch the supplied bytearray in place. The EP9 builder handles ROM CRC."""
    _check(rom, ORIGINAL)
    rom[START:END] = REVISED
    _check(rom, REVISED)
    return dict(offset=START, bytes=len(REVISED), settle_values=[0,95],
                settle_reads=128, program_timeout=60000, save_format_changed=False)


def verify(rom):
    """Run the actual relocated program and wait routines with a byte bus fixture.

    The fixture measures reads, not device-specific flash timings. An immediate
    completion tests the two minimum waits. A delayed read tests normal polling.
    A permanently mismatching byte must still trigger the reset/error path.
    """
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
    from unicorn.arm_const import (UC_ARM_REG_R0 as R0, UC_ARM_REG_R1 as R1,
        UC_ARM_REG_R4 as R4, UC_ARM_REG_R5 as R5, UC_ARM_REG_R6 as R6,
        UC_ARM_REG_LR as LR, UC_ARM_REG_PC as PC, UC_ARM_REG_SP as SP)

    _check(rom, REVISED)
    ram, bus = 0x03000000, 0x0e000000
    stop, sp = ram + 0x5000, ram + 0x7000
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    cpu.mem_map(ram, 0x8000)
    cpu.mem_map(bus, 0x10000)
    cpu.mem_write(ram,bytes(rom[IWRAM_IMAGE:IWRAM_IMAGE + 0x4458]))

    def read(uc, access, address, size, data, context):
        nonlocal reads
        assert address == bus + offset and size == 1
        reads += 1
        # Return a different byte for the first 'delay' samples.
        if delay and reads in (1, delay + 1):
            uc.mem_write(address,bytes([byte ^ (128 if reads == 1 else 0)]))

    def write(uc, access, address, size, data, context):
        assert size == 1
        commands.append((address-bus,data))

    cpu.hook_add(UC_HOOK_MEM_READ,read,None,bus,bus+0xffff)
    cpu.hook_add(UC_HOOK_MEM_WRITE,write,None,bus,bus+0xffff)
    for delay, values in ((0,range(256)),(161,range(256)),(99999,(0,0x5f,0x4b))):
        for byte in values:
            offset = 0xf000 if byte == 0 else 0x2020 + byte
            commands,reads = [],0
            for r,x in ((R0,offset),(R1,byte),(R4,44),(R5,55),(R6,66),
                        (LR,stop|1),(SP,sp)):
                cpu.reg_write(r,x)
            cpu.emu_start(ram+0x2d1,stop,count=410000)
            assert cpu.reg_read(PC)==stop and cpu.reg_read(SP)==sp
            assert [cpu.reg_read(r) for r in (R4,R5,R6)]==[44,55,66]
            settle = 128 if byte in (0,0x5f) else 0
            ok = delay < 60000
            assert cpu.reg_read(R0)==int(ok)
            assert reads == (max(settle,delay)+1 if ok else settle+60000)
            expected = [(0x5555,0xaa),(0x2aaa,0x55),(0x5555,0xa0),(offset,byte)]
            if not ok:
                expected.append((0x5555,0xf0))
            assert commands == expected
    return dict(immediate_values=256, delayed_values=256, timeout_resets=3)
