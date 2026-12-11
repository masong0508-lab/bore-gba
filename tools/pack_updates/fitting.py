"""Bortua Fighter's session-only avatar workshop. The original save format is untouched."""
from pathlib import Path
import re
import subprocess
import tempfile
from . import ep4

START=0x199f000
END=0x19a8000

def font():
    """Keep the wardrobe labels and the EP5 title in their native 5x7 type."""
    text=Path(__file__).with_name('night_shift.c').read_text()
    data=text.split('static const B glyph[][5]={',1)[1].split('};',1)[0]
    chars='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/-<>!:'
    masks=re.findall(r'\{([\d,]+)\}',data)
    alphabet=dict(zip(chars,masks,strict=True))
    lower=text.split('static const B borver_lower[26][5]={',1)[1].split('};',1)[0]
    alphabet.update(re.findall(r"\['([a-z])'-'a'\]=\{([\d,]+)\}",lower))
    alphabet["'"]=re.search(r'apostrophe\[5\]=\{([\d,]+)\}',text)[1]
    assert set("EP5 Doin' BorverTime")-{' '}<=alphabet.keys()
    output=['static const B glyph[128][8]={ [32]={3},']
    for c,mask in alphabet.items():
        columns=list(map(int,mask.split(',')))
        assert len(columns)==5
        rows=[sum(((k>>y)&1)<<x for x,k in enumerate(columns)) for y in range(7)]
        advance=6 if c in chars else max(i for i,k in enumerate(columns) if k)+2
        output.append('[%d]={%d,%s},'%(ord(c),advance,','.join(map(str,rows))))
    return '\n'.join(output)+'\n};\n'

def apply(rom):
    src=Path(__file__).with_suffix('.c').resolve()
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)
        (d/'fitting_font.h').write_text(font())
        (d/'fit.ld').write_text('SECTIONS { . = 0x0999f000; .code : { KEEP(*(.entry)) *(.text*) *(.rodata*) } .vars : { *(.bss*) *(.data*) *(COMMON) } ASSERT(SIZEOF(.vars)==0,"no globals") }')
        subprocess.run(['arm-none-eabi-gcc','-mcpu=arm7tdmi','-mthumb','-fno-unwind-tables','-Os','-ffreestanding','-fno-builtin','-fno-strict-aliasing','-nostdlib','-Wall','-Werror','-I.','-Wl,-T,fit.ld',str(src),'-o','fit.elf','-lgcc'],check=True,cwd=d)
        subprocess.run(['arm-none-eabi-objcopy','-O','binary','fit.elf','fit.bin'],check=True,cwd=d)
        nm=subprocess.check_output(['arm-none-eabi-nm','fit.elf'],text=True,cwd=d)
        entry={s:int(a,16)-ep4.GBA for a,s in re.findall(r'^(\w+) T (\w+)$',nm,re.M)}
        buf=(d/'fit.bin').read_bytes()
    assert entry['edit']==START and START+len(buf)<=END and rom[START:START+len(buf)]==b'\xff'*len(buf)
    rom[START:START+len(buf)]=buf
    for addr,old,name in [(0x18e835a,0x18e226c,'enter_2d'),(0x18e8360,0x18e7420,'enter_3d'),
                          (0x18e2358,0x18e1e80,'init_fighter'),(0x18e7504,0x18e1e80,'init_fighter')]:
        assert rom[addr:addr+4]==ep4._bl(addr,old)
        rom[addr:addr+4]=ep4._bl(addr,entry[name])
    return dict(editor_bytes=len(buf),editor_pages=['Style','Face','Gear'],session_only=True,
                pack_marks=4,pack_pins=4,editor_rows=12)
