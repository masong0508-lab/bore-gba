#!/usr/bin/env python3
"""Adjustable life pacing, clock HUD, and backwards-readable SRAM timing extension."""
import hashlib,json,sys
from pathlib import Path
import build_milestone7 as m7,build_milestone8 as m8,build_milestone9 as m9,build_milestone10 as m10
ROOT=Path(__file__).resolve().parent
# Direct page slots are unused by M10. 0=normal, 1=long, 2=epic, 3=pause.
FIELDS=((92,4),(93,4),(11,240),(88,180),(87,30),(89,45),(90,60),(91,24))
CLOCK_STRINGS=tuple(f'{i*8//60:02}:{i*8%60:02}' for i in range(180))
MODE_STRINGS=('12 MIN','24 MIN','48 MIN','PAUSED')

def transform(s):
    def rep(old,new):
        nonlocal s
        assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
    rep("b'BORE 1 NATIVE M10'","b'BORE 1 NATIVE M11'")
    rep("    put(1,23,'DEFEAT 3 RIVALS' if scene>=2 else 'SELECT PACK / X CAMPAIGN')", "    put(1,23,'DEFEAT 3 RIVALS' if scene>=2 else 'SELECT PACK / X CAMPAIGN')\n    if scene<2:put(26,22,'Y&SEL')")
    # Chord has priority over the individual actions; a held chord repeats neither.
    rep("L('actions');ld(EL);", "L('actions');ld(SCENE);cmp(2);R(0xb0,'normal_actions');ld(JH);E(0x29,0x60);cmp(0x60);R(0xd0,'normal_actions');ld(EH);E(0x29,0x60);R(0xf0,'clock_chord_held');E(0xe6,92);ld(92);E(0x29,3);st(92);nz(94);L('clock_chord_held');E(0x60);L('normal_actions');ld(EL);")
    # 1/4-frame credit carries across speed changes. The pause mode advances
    # neither the day nor the four passive need timers; active costs remain.
    rep("L('clock');E(0xe6,CLOCK);", "L('clock');ld(92);cmp(3);R(0xd0,'life_running');E(0x60);L('life_running');E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'clock_steps');E(0x18,0x65,93);cmp(4);R(0xb0,'clock_credit');st(93);E(0x60);L('clock_credit');E(0x38,0xe9,4);st(93);E(0xe6,CLOCK);")
    rep("L('life_quantum');E(0x64,CLOCK)","L('life_quantum');E(0x64,CLOCK);nz(94)")
    # Only update the small clock on time/mode change, full HUD still redraws
    # it after a scene transition. No added direct CPU VRAM tile writes.
    rep("L('no_hud');ld(82);", "L('no_hud');ld(94);R(0xf0,'clock_hud_clean');call('life_clock_hud');L('clock_hud_clean');ld(82);")
    rep("L('hud');E(0x64,DIRTY)","L('hud');E(0x64,DIRTY);call('life_clock_hud')")
    # Display uses packed 16-bit tiles, 10-byte time and 16-byte mode stride.
    code="""    L('life_clock_hud');E(0x64,94);addr(5*32+26);ld(88);E(0xc2,0x20);W(0x29,255);E(0x0a);st(95);E(0x0a,0x0a,0x18,0x65,95,0x18);W(0x69,'clock_tiles');sta(0x4302);W(0xa9,10);sta(0x4305);E(0xe2,0x20);reg(0x420b,1)
    addr(23*32+25);ld(92);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,'mode_tiles');sta(0x4302);W(0xa9,14);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);E(0x60)
"""
    # The original 32 saved fields plus checksums occupy offsets 0..34.
    # Append a tag and 8 bounded values plus two checksums in unused bytes.
    # The original record is committed only AFTER the extension is written.
    rep("imm(0xb4);a.long(0x9f,base);ld(SLOT)","call('save_life_extension');imm(0xb4);a.long(0x9f,base);ld(SLOT)")
    rep("    E(0x38,0x60)\n    # SPC700 IPL", "    call('load_life_extension');E(0x38,0x60)\n    # SPC700 IPL")
    code+="    L('save_life_extension');imm(0);a.long(0x9f,base+35)\n"
    for j,(p,_) in enumerate(FIELDS):
        code+=f"    ld({p});a.long(0x9f,base+{36+j});E(0x18,0x65,SUM);st(SUM);ld({p});E(0x45,XOR);st(XOR)\n"
    code+="    ld(SUM);a.long(0x9f,base+44);ld(XOR);a.long(0x9f,base+45);imm(0xc1);a.long(0x9f,base+35);E(0x60)\n"
    code+="    L('load_life_extension');a.long(0xbf,base+35);cmp(0xc1);R(0xf0,'life_extension_valid');E(0x60);L('life_extension_valid')\n"
    for j,(p,hi) in enumerate(FIELDS):
        code+=f"    a.long(0xbf,base+{36+j});cmp({hi});R(0x90,'life_field{j}');E(0x60);L('life_field{j}');E(0x18,0x65,SUM);st(SUM);a.long(0xbf,base+{36+j});E(0x45,XOR);st(XOR)\n"
    for j,p in enumerate(('SUM','XOR')):
        code+=f"    a.long(0xbf,base+{44+j});E(0xc5,{p});R(0xf0,'life_check{j}');E(0x60);L('life_check{j}')\n"
    for j,(p,_) in enumerate(FIELDS):code+=f"    a.long(0xbf,base+{36+j});st({p})\n"
    code+="    E(0x60)\n"
    rep("    L('irq');E(0x40)",code+"    L('irq');E(0x40)")
    rep("    L('tiles');",f"    L('clock_steps');a.b.extend(bytes([4,2,1,0]))\n    L('clock_tiles');a.b.extend(b''.join(struct.pack('<H',tile(c)) for text in {CLOCK_STRINGS!r} for c in text))\n    L('mode_tiles');a.b.extend(b''.join(struct.pack('<H',tile(c)) for text in {MODE_STRINGS!r} for c in text.ljust(8)))\n    L('tiles');")
    # Clock HUD 16-bit temporary uses 95..96 (cleared at startup).
    rep('for p in range(96):E(0x64,p)','for p in range(97):E(0x64,p)')
    return s

def build():return m7.build(extra_transform=lambda s:transform(m10.transform(m9.transform(m8.transform(s)))))
if __name__=='__main__':
    rom,labels=build();Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'bore1-m11.sfc').write_bytes(rom)
    print(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),day_minutes=[12,24,48,'paused']),indent=2))
