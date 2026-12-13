"""Install EP4's native Arcade, BALLZ, wardrobe, Rival Practice, Rival Circuit, Survival and Crossover Cup choices."""
from hashlib import sha256
from pathlib import Path
import tempfile
import re
import subprocess
import struct
from . import ep4,fitting,test_practice_native

AT=0x19cc900
SCOUT=0x199d000  # reclaimed Arcade pose data, before the independent wardrobe
MARK=0x02001840
def apply(rom):
    src=Path(__file__).with_suffix('.c').resolve()
    wardrobe=fitting.apply(rom)
    # Reuse the actual installed wardrobe entry points for quick rematches.
    # Both Thumb BL targets are forward, inside the reserved wardrobe block.
    runners=[]
    for name,call in [('ARCADE',0x18e835a),('BALLZ',0x18e8360)]:
        hi,lo=struct.unpack_from('<HH',rom,call)
        target=call+4+((hi&0x7ff)<<12)+((lo&0x7ff)<<1)
        assert fitting.START<=target<fitting.END and rom[call:call+4]==ep4._bl(call,target)
        runners.append(f'-D{name}_ENTRY={ep4.GBA+target+1:#x}')
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)
        (d/'p.ld').write_text('SECTIONS { . = 0x099cc900; .code : { KEEP(*(.entry)) *(.text*) } .scout 0x0999d000 : { *(.scout_code) *(.scout_data) *(.rodata*) } .vars : { *(.bss*) *(.data*) *(COMMON) } ASSERT(SIZEOF(.vars)==0,"no persistent state") }')
        subprocess.run(['arm-none-eabi-gcc','-mcpu=arm7tdmi','-mthumb','-fno-unwind-tables','-Os','-ffreestanding','-fno-builtin','-nostdlib','-Wall','-Werror','-Wl,-T,p.ld',*runners,str(src),'-o','p.elf','-lgcc'],check=True,cwd=d)
        subprocess.run(['arm-none-eabi-objcopy','-O','binary','-j','.code','p.elf','p.bin'],check=True,cwd=d)
        subprocess.run(['arm-none-eabi-objcopy','-O','binary','-j','.scout','p.elf','scout.bin'],check=True,cwd=d)
        scout=(d/'scout.bin').read_bytes()
        nm=subprocess.check_output(['arm-none-eabi-nm','p.elf'],text=True,cwd=d)
        entry={s:int(a,16)-ep4.GBA for a,s in re.findall(r'^(\w+) T (\w+)$',nm,re.M)}
        buf=(d/'p.bin').read_bytes()
    assert len(buf)<=0x700 and rom[AT:AT+len(buf)]==b'\xff'*len(buf)
    assert 0<len(scout)<=fitting.START-SCOUT and rom[SCOUT:SCOUT+len(scout)]==b'\xff'*len(scout)
    rom[SCOUT:SCOUT+len(scout)]=scout
    rom[AT:AT+len(buf)]=buf
    for addr,exp,s in [(ep4.MENU_CALL,ep4._bl(ep4.MENU_CALL,ep4.GATE),'choose_mode'),
                        (0x18e238a,bytes.fromhex('00232b93'),'pick_arcade'),
                        (0x18e751c,bytes.fromhex('00232093'),'pick_ballz'),
                        (0x18e28b2,ep4._bl(0x18e28b2,0x18e0b08),'arcade_hud'),
                        (0x18e76a4,ep4._bl(0x18e76a4,0x18e70bc),'ballz_hud'),
                        (0x18e303e,bytes.fromhex('4b461b6b'),'leave_arcade'),
                        (0x18e7a2e,bytes.fromhex('6b6c012b'),'leave_ballz')]:
        assert rom[addr:addr+4]==exp,hex(addr)
        rom[addr:addr+4]=ep4._bl(addr,entry[s])
    # ep4.apply reproduces the first release and its hash before this pass.
    # The current menu replaces its last caller, so retire that external EP5
    # launch shim and label, too. Verify the exact 104 historical bytes first.
    old_gate=rom[ep4.GATE:ep4.GATE+104]
    assert sha256(old_gate).hexdigest()=='68a42304ebe37b8f1409cf146b8051c85cdcb567d39878962dd7fd9562bfd48e'
    rom[ep4.GATE:ep4.GATE+len(old_gate)]=b'\xff'*len(old_gate)
    return dict(practice_rivals=9,practice_modes=2,comeback_start_hp=25,practice_bytes=len(buf),
                circuit_cards=5,circuit_bouts=[3,3,3,5,9],circuit_modes=2,
                survival_rivals=9,survival_modes=2,survival_kits=3,
                crossover_bouts=6,crossover_goal=7,crossover_max=10,scouting_bytes=len(scout),**wardrobe)


def verify(rom):
    """Run the actual Thumb menu with blank, old and damaged external EP5 slots."""
    from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_HOOK_CODE
    from unicorn.arm_const import (UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_PC,
                                   UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R4)
    base=ep4.GBA
    stop=0x08010000
    modes=base+ep4.MENU
    routes=[0x098e226c,0x098e7420]
    uc=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
    for start,size in [(base,0x2000000),(0x02000000,0x40000),(0x03000000,0x8000)]:
        uc.mem_map(start,size)
    uc.mem_write(base,bytes(rom))

    def label(p):
        return bytes(uc.mem_read(p,40)).split(b'\0')[0].decode()

    def monitor(cpu,addr,size,ctx):
        if addr in (base+ep4.GATE,base+ep4.BONUS+8,0x099b8008):
            raise AssertionError("Fighter reached an EP5 entry")
        if addr==modes:
            table=cpu.reg_read(UC_ARM_REG_R1)
            n=cpu.reg_read(UC_ARM_REG_R2)
            assert 2<=n<=9
            labels=[label(p) for p in struct.unpack('<%dI'%n,cpu.mem_read(table,n*4))]
            title=label(cpu.reg_read(UC_ARM_REG_R0))
            if title in ('PICK A RIVAL','25 VS 100 HP / L OR R GUARDS','25 VS 100 HP / R GUARDS'):
                assert len(set(labels))==9 and labels[-1]=='BORAL'
            elif title=='PRACTICE / NO RECORDS':
                assert labels==expected[:2]+['ARCADE COMEBACK / 25 HP','BALLZ COMEBACK / 25 HP'],labels
            elif title in ('COMEBACK CLEARED','COMEBACK LOST'):
                assert title==report and labels==['REMATCH','CHANGE RIVAL','LEAVE PRACTICE']
            else:
                assert title=='BORTUA FIGHTER' and labels==expected,(title,labels)
            value=inputs.pop(0)
            if title.endswith('GUARDS'):
                assert title==('25 VS 100 HP / L OR R GUARDS','25 VS 100 HP / R GUARDS')[fight_mode]
        elif addr==base+fitting.START:
            seen.append('editor')
            value=0
        elif addr in routes:
            seen.append(routes.index(addr))
            marker=cpu.mem_read(MARK,1)[0]
            if marker>=16:
                expected_rival,outcome=attempts.pop(0)
                assert marker==16+expected_rival+1 and routes.index(addr)==fight_mode
                if outcome is not None:
                    # The same result produced by the real round-end hooks below.
                    cpu.mem_write(MARK,bytes([32+outcome]))
            value=0
        else:
            return
        cpu.reg_write(UC_ARM_REG_R0,value & 0xffffffff)
        cpu.reg_write(UC_ARM_REG_PC,cpu.reg_read(UC_ARM_REG_LR))

    uc.hook_add(UC_HOOK_CODE,monitor)
    assert rom[0x19b8000:0x19bd000]==b'\xff'*0x5000
    assert rom[ep4.GATE:ep4.GATE+104]==b'\xff'*104
    sig=b'BORE5GBA'
    count=0
    for mark in [b'\xff'*8,sig]+[sig[:i]+b'?'+sig[i+1:] for i in range(8)]:
        uc.mem_write(base+ep4.BONUS,mark)
        expected=['ARCADE MODE   2D','BALLZ MODE   3D','CREATE A BORE']
        key=len(expected)
        expected.extend(('RIVAL PRACTICE','RIVAL CIRCUIT','SURVIVAL','CROSSOVER CUP'))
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
        for fight_mode in range(2):
            for rival in range(9):
                cases=[
                    ([key,2+fight_mode,rival],[(rival,None)],None),
                    ([key,2+fight_mode,rival,2],[(rival,1)],'COMEBACK CLEARED'),
                    ([key,2+fight_mode,rival,0,-1],[(rival,0),(rival,0)],'COMEBACK LOST'),
                    ([key,2+fight_mode,rival,1,8,2],[(rival,1),(8,1)],'COMEBACK CLEARED'),
                ]
                for inputs,attempts,report in cases:
                    seen=[]
                    number=len(attempts)
                    uc.reg_write(UC_ARM_REG_SP,0x03007800)
                    uc.reg_write(UC_ARM_REG_LR,stop+1)
                    uc.reg_write(UC_ARM_REG_R4,123456)
                    uc.emu_start(0x098e8341,stop,count=10000)
                    assert uc.reg_read(UC_ARM_REG_PC)==stop and uc.reg_read(UC_ARM_REG_SP)==0x03007800
                    assert uc.reg_read(UC_ARM_REG_R4)==123456
                    assert not inputs and not attempts and seen==[fight_mode]*number and uc.mem_read(MARK,1)[0]==0
                    count+=1
    return dict(thumb_menu_routes=count,round_hook_cases=test_practice_native.verify(rom),
                rival_circuit_routes=test_practice_native.verify_circuit(rom),
                survival_routes=test_practice_native.verify_circuit(rom,survival=True),
                crossover_routes=test_practice_native.verify_circuit(rom,crossover=True),
                ep5_wardrobe_labels=test_practice_native.verify_labels(rom))
