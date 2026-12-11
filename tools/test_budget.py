#!/usr/bin/env python3
"""Exercise the actual budget script with synthetic section/tool fixtures."""
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]

with tempfile.TemporaryDirectory() as d:
    p = Path(d)
    (p / "source").mkdir()
    (p / "source/packslots.h").write_text("#define XP_AT0 0x09800000u\n")
    for name, data in (
        ("arm-none-eabi-size", '#!/bin/sh\n[ "${FAIL_SIZE:-0}" = 0 ] || exit 3\nprintf "%s\\n" "$TEST_SIZES"\n'.replace("\\${","$"+"{")),
        ("arm-none-eabi-objdump", '#!/bin/sh\n[ "${FAIL_DUMP:-0}" = 0 ] || exit 3\nprintf "%s\\n" "$TEST_SECTIONS"\n'.replace("\\${","$"+"{")),
    ):
        tool = p / name
        tool.write_text(data)
        tool.chmod(0o755)

    def run(sizes, sections, ok, **extra):
        env = dict(os.environ, PATH=str(p) + os.pathsep + os.environ["PATH"],
                   TEST_SIZES=sizes, TEST_SECTIONS=sections, IWRAM_MAX="32512",
                   **extra)
        result = subprocess.run(["sh", str(ROOT / "tools/budget.sh"), "fixture.elf"],
                                cwd=p, env=env, text=True, capture_output=True)
        assert (result.returncode == 0) == ok, (sizes, sections, result)
        return result.stdout

    sizes = ".sbss 1000 0\n.ewram 252952 0\n.bss 1000 0\n.data 1000 0\n.iwram 20000 0\n.iwram0 10512 0\n.iwram1 9000 0"
    sections = "  0 .text 01700000 08000000 08000000 00001000 2**2\n  1 .data 00100000 02000000 09700000 00001000 2**2\n  2 .xp0 00040000 09800000 09800000 00001000 2**2"
    assert "0 B free" in run(sizes, sections, True)
    run(sizes.replace("252952","252953"), sections, False)
    run(sizes.replace("10512","10513"), sections, False)
    run(sizes, sections.replace("00100000","00100001"), False)
    run(".text 10 0", sections, False)
    run(sizes, "", False)
    run(sizes, sections, False, FAIL_SIZE="1")
    run(sizes, sections, False, FAIL_DUMP="1")
    print("Budget: exact limits, both RAM overflows, ROM load overlap, missing sections and tool failures passed")
