"""Verify actual cartridge code against M25/M26, including graphics and saves."""
import sys,struct,json,random
from pathlib import Path
from render_m14_preview import Machine,draw
from test_m26_runtime import SA1Machine,call
from test_milestone4 import SCENE,PX,PY,CASH
import build_milestone25 as oldstock,build_milestone26_sa1 as oldsa
from test_iso_camera import expected

def test(new,old,cls):
    r,l=new.build(); o,ol=old.build(); a=cls(r,l,apu=False); b=cls(o,ol,apu=False);a.run_to_frame();b.run_to_frame()
    results=[];samples=0
    for scene in (0,1):
        for view in range(4):
            for c in (a,b):c.mem[SCENE]=scene;c.mem[98]=view;call(c,'draw_scene')
            start=(a.instructions,b.instructions)
            for x,y in ((4,9),(15,15),(24,10),(27,19),(12,14),(19,17),(19,17),(20,17)):
                for c in (a,b):c.mem[PX]=x;c.mem[PY]=y;call(c,'sprite')
                assert a.oam==b.oam and a.vram==b.vram and a.cgram==b.cgram,(scene,view,x,y)
                samples+=1
            results.append((a.instructions-start[0],b.instructions-start[1]))
    newn=sum(x for x,y in results);oldn=sum(y for x,y in results)
    assert newn<oldn*.8,(newn,oldn,'expected significant instruction reduction')
    if cls is SA1Machine:
        n=a.submissions;call(a,'sprite');assert a.submissions==n,'identical depth keys should not submit'
        a.halt=True;a.mem[PY]=14;b.mem[PY]=14;call(a,'sprite');call(b,'sprite');assert a.oam==b.oam and a.mem[0x105]==1
    # New themes: choose in the real menu and check graphics, saved setting and map identity.
    for c in (a,):c.mem[SCENE]=0;c.mem[98]=0;call(c,'draw_scene');call(c,'sprite')
    c=a; initial=tuple(c.vram[224:704]);c.taps(0x3000);c.taps(0x0800,2);assert c.mem[255]==7
    assert c.text(17,16,14).strip()=='CLASSIC DECOR'
    c.taps(0x40);assert c.text(17,16,14).strip()=='WARM OAK';c.taps(0x8000)
    assert c.mem[0x106]==1 and tuple(c.vram[224:704])!=initial
    maps=[]
    for view in range(4):
        call(c,'sprite');maps.append(tuple(c.vram[224:704]));c.taps(0x2040)
    assert len(set(maps))==4
    c.mem[CASH]=42;c.taps(0x1000);d=cls(r,l,bytes(c.sram),apu=False);d.run_to_frame();assert d.mem[0x106]==1 and d.mem[CASH]==42
    return dict(render_cases=samples,main_instructions_new=newn,main_instructions_old=oldn,percent_reduction=round(100*(1-newn/oldn),2),theme_save=True)

if __name__=='__main__':
    if '--baseline' in sys.argv: print(test(oldstock,oldstock,Machine))
    else:
        import build_milestone27 as new
        out={'stock':test(new.Stock,oldstock,Machine),'sa1':test(new.Enhanced,oldsa,SA1Machine)}
        print(json.dumps(out,indent=2));Path('m27_render_verification.json').write_text(json.dumps(out,indent=2))
