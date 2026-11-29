"""Render screenshots reconstructed from the cartridge's modeled PPU state."""
import sys
from pathlib import Path
import build_milestone23 as b
from render_m14_preview import Machine,draw
from test_milestone4 import FOOD,REST,WASH,FUN,CLOCK
out=Path(sys.argv[1] if len(sys.argv)>1 else '.');out.mkdir(parents=True,exist_ok=True)
rom,l=b.build();c=Machine(rom,l,apu=False);c.run_to_frame()
def light(q):
    c.mem[88]=q;c.mem[CLOCK]=239;c.frame()
def snap(name):draw(c,out/f'BORE1_M23_{name}_PPU_Preview.png')
light(59);c.mem[FOOD]=6;c.mem[REST]=4;c.mem[WASH]=2;c.mem[FUN]=7;c.mem[24]=1;c.frame()
snap('Home');c.taps(0x2040);snap('Home_Camera2')
for _ in range(3):c.taps(0x2040)
c.taps(0xa000);c.taps(0x100,3);c.taps(0x400,2);snap('Furniture_Editor');c.taps(0x80)
c.use_at(15,19);snap('Town');c.taps(0x2040);snap('Town_Camera2');light(134);snap('Town_Dusk');light(149);snap('Town_Night')
c.taps(0x3000);snap('Pause_Menu');c.taps(0x0400,2);c.taps(0x0080);snap('Day_Length_Menu');c.taps(0x8000)
