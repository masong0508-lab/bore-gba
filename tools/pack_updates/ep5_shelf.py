"""Add EP5 to both callers of the pinned cartridge's native expansion shelf."""

from pathlib import Path
import struct
import subprocess
import tempfile
from .test_ep5_shelf import verify

HOOK, START, END = 0xB6938, 0x1100000, 0x1102000
SPANS = [(HOOK, HOOK + 8), (START, END)]


def apply(rom):
    assert rom[HOOK : HOOK + 8] == bytes.fromhex("f0b5de4657464e46")
    assert rom[START:END] == b"\xff" * (END - START)
    assert struct.unpack_from("<I", rom, 0xB6CA8)[0] == 0x08FA80E8
    assert rom[0xFA80D8:0xFA80DF] == bytes((0, 1, 2, 3, 7, 4, 5))
    src = Path(__file__).with_suffix(".c").resolve()
    addr = 0x08000000 + START
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        (d / "s.ld").write_text(
            f'SECTIONS {{ . = {addr:#x}; .code : {{ KEEP(*(.entry)) *(.text*) *(.rodata*) }} .vars : {{ *(.data*) *(.bss*) *(COMMON) }} ASSERT(SIZEOF(.vars)==0,"no mutable globals") }}'
        )
        subprocess.run(
            [
                "arm-none-eabi-gcc",
                "-mcpu=arm7tdmi",
                "-mthumb",
                "-Os",
                "-ffreestanding",
                "-fno-builtin",
                "-fno-unwind-tables",
                "-nostdlib",
                "-Wall",
                "-Werror",
                "-Wl,-T,s.ld",
                src,
                "-o",
                "s.elf",
                "-lgcc",
            ],
            cwd=d,
            check=True,
        )
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "s.elf", "s.bin"], cwd=d, check=True
        )
        blob = (d / "s.bin").read_bytes()
    assert 0 < len(blob) <= END - START
    rom[START : START + len(blob)] = blob
    rom[HOOK : HOOK + 8] = struct.pack("<HHI", 0x4B00, 0x4718, addr + 1)
    return dict(
        shelf_tiles=8, with_tram=9,
        shelf_bytes=len(blob),
        entry="Doin' BorverTime",
        requires=["EP4", "external EP5"],
    )
