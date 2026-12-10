"""Five fixed choices, including EP4's own copy of Night Shift."""
from pathlib import Path
import tempfile
import re
import subprocess
import struct
from . import ep4,fitting

AT=0x19cc900
MARK=0x02001840
def apply(rom):
    src=Path(__file__).with_suffix('.c').resolve()
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)
        (d/'p.ld').write_text('SECTIONS { . = 0x099cc900; .code : { KEEP(*(.entry)) *(.text*) *(.rodata*) } .vars : { *(.bss*) *(.data*) *(COMMON) } ASSERT(SIZEOF(.vars)==0,"no persistent state") }')
        subprocess.run(['arm-none-eabi-gcc','-mcpu=arm7tdmi','-mthumb','-fno-unwind-tables','-Os','-ffreestanding','-fno-builtin','-nostdlib','-Wall','-Werror','-Wl,-T,p.ld',str(src),'-o','p.elf','-lgcc'],check=True,cwd=d)
        subprocess.run(['arm-none-eabi-objcopy','-O','binary','p.elf','p.bin'],check=True,cwd=d)
        nm=subprocess.check_output(['arm-none-eabi-nm','p.elf'],text=True,cwd=d)
        entry={s:int(a,16)-ep4.GBA for a,s in re.findall(r'^(\w+) T (\w+)$',nm,re.M)}
        buf=(d/'p.bin').read_bytes()
    assert len(buf)<=0x700 and rom[AT:AT+len(buf)]==b'\xff'*len(buf)
    rom[AT:AT+len(buf)]=buf
    for addr,exp,s in [(ep4.MENU_CALL,ep4._bl(ep4.MENU_CALL,ep4.GATE),'choose_mode'),
                        (0x18e238a,bytes.fromhex('00232b93'),'pick_arcade'),
                        (0x18e751c,bytes.fromhex('00232093'),'pick_ballz'),
                        (0x18e303e,bytes.fromhex('4b461b6b'),'leave_arcade'),
                        (0x18e7a2e,bytes.fromhex('6b6c012b'),'leave_ballz')]:
        assert rom[addr:addr+4]==exp,hex(addr)
        rom[addr:addr+4]=ep4._bl(addr,entry[s])
    return dict(practice_rivals=9,practice_modes=2,practice_bytes=len(buf),**fitting.apply(rom))


def verify(rom):
    """Run the actual Thumb menu with blank, old and damaged external EP5 slots."""
    from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_HOOK_CODE
    from unicorn.arm_const import (UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_PC,
                                   UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R4)
    base=ep4.GBA
    stop=0x08010000
    modes=base+ep4.MENU
    routes=[0x098e226c,0x098e7420,0x099b8008]
    uc=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
    for start,size in [(base,0x2000000),(0x02000000,0x40000),(0x03000000,0x8000)]:
        uc.mem_map(start,size)
    uc.mem_write(base,bytes(rom))

    def label(p):
        return bytes(uc.mem_read(p,40)).split(b'\0')[0].decode()

    def monitor(cpu,addr,size,ctx):
        if addr==modes:
            table=cpu.reg_read(UC_ARM_REG_R1)
            n=cpu.reg_read(UC_ARM_REG_R2)
            assert 2<=n<=9
            labels=[label(p) for p in struct.unpack('<%dI'%n,cpu.mem_read(table,n*4))]
            title=label(cpu.reg_read(UC_ARM_REG_R0))
            if title=='PICK A RIVAL':
                assert len(set(labels))==9 and labels[-1]=='BORAL'
            elif title=='PRACTICE / NO RECORDS':
                assert labels==expected[:2]
            else:
                assert title=='BORTUA FIGHTER' and labels==expected,(title,labels)
            value=inputs.pop(0)
        elif addr==base+fitting.START:
            seen.append('editor')
            value=0
        elif addr in routes:
            seen.append(routes.index(addr))
            value=0
        else:
            return
        cpu.reg_write(UC_ARM_REG_R0,value & 0xffffffff)
        cpu.reg_write(UC_ARM_REG_PC,cpu.reg_read(UC_ARM_REG_LR))

    uc.hook_add(UC_HOOK_CODE,monitor)
    sig=b'BORE5GBA'
    count=0
    for mark in [b'\xff'*8,sig]+[sig[:i]+b'?'+sig[i+1:] for i in range(8)]:
        uc.mem_write(base+ep4.BONUS,mark)
        expected=['ARCADE MODE   2D','BALLZ MODE   3D','EP5 NIGHT SHIFT','FIGHTER CREATOR']
        key=len(expected)
        expected.append('RIVAL PRACTICE')
        tests=[([i],[] if i<0 else [i],0) for i in range(-1,key-1)]
        tests.extend([([key-1,-1],["editor"],0),([key-1,1],["editor",1],0)])
        tests.extend([([key,-1,-1],[],0),([key,1,-1,0],[0],0)])
        tests.extend(([key,m,i],[m],i+1) for m in range(2) for i in range(9))
        for inputs,want,stage in tests:
            seen=[]
            uc.mem_write(MARK,b'\x09')
            uc.reg_write(UC_ARM_REG_SP,0x03007800)
            uc.reg_write(UC_ARM_REG_LR,stop+1)
            uc.reg_write(UC_ARM_REG_R4,123456)
            uc.emu_start(0x098e8341,stop,count=10000)
            assert uc.reg_read(UC_ARM_REG_PC)==stop and uc.reg_read(UC_ARM_REG_SP)==0x03007800
            assert uc.reg_read(UC_ARM_REG_R4)==123456
            assert not inputs and seen==want and uc.mem_read(MARK,1)[0]==stage
            count+=1
    return dict(thumb_menu_routes=count)
