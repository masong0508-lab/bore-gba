"""Exercise the real title/main/play/pause/menu screens on both CPU models."""
from render_m14_preview import Machine,draw
from test_m26_runtime import SA1Machine
from pathlib import Path
import json
FLOW=0x120;SEL=0x121;SAVED=0x123;DEBUG=0x126
A=0x80;B=0x8000;START=0x1000;UP=0x0800;DOWN=0x0400

def verify(cls,rom,l,previews=None):
    c=cls(rom,l,apu=False);c.run_to_frame()
    assert c.mem[FLOW]==1,'must begin at player-facing title'
    assert c.text(8,19,16).strip()=='PRESS START'
    if previews:draw(c,previews/'Title.png')
    before=bytes(c.mem[:12]);c.taps(START);assert c.mem[FLOW]==2
    if previews:draw(c,previews/'Main_Menu.png')
    for _ in range(60):c.frame()
    assert bytes(c.mem[:12])==before,'menus must not simulate life'
    c.taps(A);assert c.mem[FLOW]==3 and c.mem[SAVED]==0
    c.taps(A);assert c.mem[FLOW]==3,'invalid continue must stay on play page'
    c.taps(DOWN);c.taps(A);assert c.mem[FLOW]==4
    if previews:draw(c,previews/'New_Player.png')
    c.taps(A);assert c.mem[FLOW]==5
    if previews:draw(c,previews/'Creator.png')
    c.taps(DOWN,2);c.taps(A);assert c.mem[FLOW]==0 and c.mem[253]==2 and c.mem[22]==0
    c.taps(START);assert c.mem[FLOW]==10,'normal Start pauses'
    if previews:draw(c,previews/'Pause.png')
    # save, then navigate to Options and back without changing gameplay.
    c.taps(DOWN);c.taps(A);assert c.mem[SAVED]==1 and c.mem[FLOW]==10
    c.taps(DOWN,3);c.taps(A);assert c.mem[FLOW]==7
    if previews:draw(c,previews/'Options.png')
    c.taps(A);assert c.mem[92]==1
    c.taps(B);assert c.mem[FLOW]==10
    c.taps(B);assert c.mem[FLOW]==0
    c.taps(START);c.taps(UP);c.taps(A);assert c.mem[FLOW]==11
    c.taps(DOWN,2);c.taps(A);assert c.mem[FLOW]==10
    c.taps(UP);c.taps(A);assert c.mem[FLOW]==11
    c.taps(A);assert c.mem[FLOW]==2
    d=cls(rom,l,bytes(c.sram),apu=False);d.run_to_frame();assert d.mem[FLOW]==1 and d.mem[SAVED]
    d.taps(START);d.taps(A);d.taps(A);assert d.mem[FLOW]==0 and d.mem[92]==1 and d.mem[253]==2
    # Normal mode must not expose old family/pack shortcuts.
    fam,pack=d.mem[8],d.mem[18];d.taps(0x4000);d.taps(0x2000);d.taps(0x40);assert d.mem[8]==fam and d.mem[18]==pack
    # Back to main without a destructive write.
    d.taps(START);d.taps(UP);d.taps(A);d.taps(DOWN);d.taps(A);assert d.mem[FLOW]==2
    d.taps(DOWN,2);d.taps(A);assert d.mem[FLOW]==6
    if previews:draw(d,previews/'Jukebox.png')
    d.taps(B);assert d.mem[FLOW]==2
    d.taps(DOWN,4);d.taps(A);assert d.mem[FLOW]==8
    if previews:draw(d,previews/'Expansions.png')
    d.taps(B);d.taps(UP);d.taps(A);assert d.mem[FLOW]==9
    return dict(frames=c.frames+d.frames,instructions=c.instructions+d.instructions,boot_title=True,valid_save_continue=True,invalid_continue_stays=True,creator=True,normal_start_pause=True,safe_quit=True,options=True,jukebox=True,expansions=True,help=True,debug_shortcuts_hidden=True)
if __name__=='__main__':
    import verify_m25_stock  # DEC A support in historical instruction harness
    import build_milestone28 as m
    for c,b in ((Machine,m.Stock),(SA1Machine,m.Enhanced)):
        print(verify(c,*b.build()))
