"""Build an independent Game Boy Advance game and a BORE-loaded edition."""
import os
import struct
import subprocess
import tempfile
from pathlib import Path
from .test_night_par import verify_annex, verify_stockroom
HERE=Path(__file__).resolve().parent
OFFSET=0x19eb000
END=0x1a20000
HEADER=b'BORE5GBA'

def compile_game(solo,original,placement=OFFSET):
    with tempfile.TemporaryDirectory() as d:
        temp=Path(d)
        # Keep all literals inside this region. Avoid any writable globals in
        # the embedded mode, which shares only the game's existing framebuffer.
        addr=0x080000c0 if solo else 0x8000000+placement+8
        link=temp/'link.ld'
        link.write_text('SECTIONS { . = '+hex(addr)+'; .code : { *(.startup) KEEP(*(.entry)) *(.text*) *(.rodata*) } .vars : { *(.data*) *(.bss*) *(COMMON) } ASSERT(SIZEOF(.vars)==0, "No writable globals") }')
        args=['arm-none-eabi-gcc','-mcpu=arm7tdmi','-mthumb','-Os','-fno-unwind-tables','-ffreestanding','-fno-builtin','-nostdlib','-Wl,-T,link.ld','-o','game.elf',str(HERE/'night_shift.c')]
        if solo:
            (temp/'start.s').write_text('.section .startup,"ax"\n.arm\nldr sp,=0x03007e00\nldr r0,=night\nbx r0\n.ltorg\n')
            args.extend(['-DSOLO','start.s'])
        subprocess.run(args+['-lgcc'],check=True,cwd=temp)
        subprocess.run(['arm-none-eabi-objcopy','-O','binary','game.elf','game.bin'],cwd=temp,check=True)
        game=(temp/'game.bin').read_bytes()
        if not solo:return HEADER+game
        header=bytearray(192)
        struct.pack_into('<I',header,0,0xea00002e)
        header[4:160]=original[4:160]
        header[160:178]=b'BORVERTIME  BN5E00'
        header[178]=0x96
        header[189]=(-0x19-sum(header[160:189]))&255
        assert len(header)==192 and (sum(header[160:190])+0x19)&255==0
        assert len(header)+len(game)<=32768, 'Standalone Night Shift exceeds 32 KiB'
        return bytes(header+game).ljust(32768,b'\xff')

def apply(rom):
    b=compile_game(False,rom)
    assert rom[OFFSET:END]==b'\xff'*(END-OFFSET) and len(b)<END-OFFSET-4
    rom[OFFSET:OFFSET+len(b)]=b
    return dict(resident_appearance_locked=True,title_guest_look=True,
                stockroom_bays=6,stockroom_mirrors=6,stockroom_session_only=True,
                stockroom_key="START then L on bay preview",
                precision_bays=[28,29,30],precision_budget=83,precision_cards=6,precision_selector="LEFT/RIGHT on briefing",precision_session_only=True,standalone_locker_parts=[6,8,6,6,4,5],standalone_locker_key="SELECT on bay preview",bays=30,zones=5,clean_medals=30,session_best_bays=30,push_undo=True,guide=True,blocked_warnings=True,bytes=len(b),requires='EP4 Bortua Fighter',launch='Title or active life: Expansion Packs, tile 5')

def verify_gameplay(rom):
    assert rom[OFFSET:OFFSET+8]==HEADER
    with tempfile.TemporaryDirectory() as d:
        exe=Path(d)/'test'
        cc=['cc','-O2','-fsanitize=address,undefined','-fno-sanitize-recover=all','-fno-pie','-no-pie']
        subprocess.run(cc+[str(HERE/'test_night.c'),'-o',exe],check=True)
        env=dict(os.environ,ASAN_OPTIONS="detect_leaks=0")
        result=subprocess.check_output([exe],text=True,env=env).strip()
        layouts=subprocess.check_output([exe,'--annex'],text=True,env=env)
        stockroom=subprocess.check_output([exe,'--stockroom'],text=True,env=env)
        visit=Path(d)/'precision'
        subprocess.run(cc+[str(HERE/'test_precision_visit.c'),'-o',visit],check=True)
        precision=subprocess.check_output([visit],text=True,env=env).strip()
        return dict(host=result,expert_minimum_pushes=verify_annex(layouts),
                    stockroom_minimum_pushes=verify_stockroom(stockroom),precision_linked=precision)
