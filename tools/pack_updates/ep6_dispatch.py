"""Install the guarded Royal Dispatch bridge on the pinned December 9 engine."""

import json
from pathlib import Path
import struct
import subprocess
import tempfile

HOOK = 0x6d964
BRIDGE = 0x1102100
FRAME_ALLOC = 0x6d87c
FRAME_RETURN = 0x6dc82
SPANS = [(FRAME_ALLOC, FRAME_ALLOC + 4), (HOOK, HOOK + 10),
         (FRAME_RETURN, FRAME_RETURN + 2), (BRIDGE, BRIDGE + 0x100)]
SLOT = 0x1aa0000
REPORT = 0x18000
MARKER = b'RDSPLV01'
GOODS = ('wood', 'stone', 'wool', 'crystal', 'planks', 'cut stone', 'cloth', 'polished')

# The retail kpTrade frame is live across this replacement of its one menu
# call. It stores KmMem* at +28, sold and total at +52 and +56, the menu
# items at +120 and the title at +152. Return the selected good (or -1)
# directly to the original stock deduction, price, money and receipt code.
STUB = """
.syntax unified
.cpu arm7tdmi
.thumb
.section .entry, "ax"
    ldr r2, =0x09aa0000
    ldmia r2!, {r0,r1}
    ldr r3, =0x4b505842
    cmp r0,r3
    bne old
    cmp r1,#7
    bne old
    ldmia r2!, {r0,r1}
    cmp r0,#1
    bne old
    ldr r3, =0x09aa0000
    cmp r1,r3
    bne old
    ldr r2, =0x09ab8000
    ldmia r2!, {r0,r1}
    ldr r3, =0x50534452
    cmp r0,r3
    bne old
    ldr r3, =0x3130564c
    cmp r1,r3
    bne old
    adds r2,#1
    mov ip,r2
    ldr r2,[sp,#28]
    ldr r2,[r2,#4]
    add r3,sp,#52
    b invoke
old:
    ldr r2,=0x0804870d
    mov ip,r2
    movs r2,#8
invoke:
    add r0,sp,#152
    add r1,sp,#120
    bl jump
    ldr r3,=0x0806d96f
    bx r3
jump:
    bx ip
.ltorg
"""


def _program(address, source, directory):
    directory.joinpath('link.ld').write_text(
        f'SECTIONS {{ . = {address:#x}; .code : {{ KEEP(*(.entry)) *(.text*) *(.rodata*) }} '
        '.vars : { *(.bss*) *(.data*) *(COMMON) } ASSERT(SIZEOF(.vars)==0,"stack only") }')
    subprocess.run(['arm-none-eabi-gcc', '-mcpu=arm7tdmi', '-mthumb', '-Os', '-Wall', '-Wextra',
                    '-Werror', '-ffreestanding', '-fno-builtin', '-fno-unwind-tables',
                    '-nostdlib', '-I.', '-Wl,-T,link.ld', str(source), '-o', 'linked.elf'],
                   cwd=directory, check=True)
    subprocess.run(['arm-none-eabi-objcopy', '-O', 'binary', 'linked.elf', 'code.bin'],
                   cwd=directory, check=True)
    return directory.joinpath('code.bin').read_bytes()


def install_report(slot, dispatches, guild, crown):
    rows = []
    for chapter, (name, _, first, second, pay, _, wanted, day) in dispatches.items():
        extra, _ = guild[chapter]
        assert wanted in (first, second) and len({first, second, extra}) == 3
        target, p, o, x, ending = crown[chapter]
        assert p+o+x == 18 and min(p,o,x) >= 0 and len(ending) <= 40
        rows.append('{%s,%d,%d,%d,%d,%d,%d,%d,{%d,%d,%d},%s}' % (json.dumps(name.upper()), GOODS.index(first),
                    GOODS.index(second), GOODS.index(wanted), day, pay, GOODS.index(extra),
                    target, p, o, x, json.dumps(ending.upper())))
    with tempfile.TemporaryDirectory() as folder:
        directory = Path(folder)
        directory.joinpath('dispatches.h').write_text(
            'static const Order orders[] = {\n' + ',\n'.join(rows) + '\n};\n')
        address = 0x08000000 + SLOT + REPORT + len(MARKER)
        code = _program(address, Path(__file__).with_suffix('.c').resolve(), directory)
    block = MARKER + code
    assert 0 < len(code) < 0x4000 and slot[REPORT:REPORT + len(block)] == b'\xff' * len(block)
    slot[REPORT:REPORT + len(block)] = block
    return len(block)


def apply(rom):
    # The trade frame has no stack arguments. Keep every existing slot at
    # its original SP-relative offset and reserve 8 u16s immediately above
    # them. The held-load, blocked-hand and full-menu paths share one return.
    assert struct.unpack_from('<i', rom, FRAME_ALLOC) == (-516,)
    assert rom[FRAME_RETURN:FRAME_RETURN+6] == bytes.fromhex('81239b009d44')
    assert rom[HOOK:HOOK + 10] == bytes.fromhex('08221ea926a8daf7cffe')
    assert rom[BRIDGE:BRIDGE + 0x100] == b'\xff' * 0x100
    with tempfile.TemporaryDirectory() as folder:
        directory = Path(folder)
        asm = directory / 'bridge.S'
        asm.write_text(STUB)
        code = _program(0x08000000 + BRIDGE, asm, directory)
    assert len(code) <= 0x100
    rom[BRIDGE:BRIDGE + len(code)] = code
    rom[HOOK:HOOK + 10] = struct.pack('<HHIH', 0x4b00, 0x4718, 0x08000001 + BRIDGE, 0x46c0)
    struct.pack_into('<i', rom, FRAME_ALLOC, -532)
    struct.pack_into('<H', rom, FRAME_RETURN, 0x2385)  # movs r3,#133, then existing lsl #2
    return dict(dispatch_bridge_bytes=len(code), dispatch_stack_extension=16)
