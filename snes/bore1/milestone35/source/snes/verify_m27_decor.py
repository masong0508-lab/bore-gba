"""Check all 12 new views against their compiled native tile data in both targets."""
import json,struct,hashlib
from pathlib import Path
import build_milestone27 as m
import build_milestone25 as old
import build_milestone26_sa1 as sa
from m27_decor import assets,NAMES,BANKS
from render_m14_preview import Machine,draw
from test_m26_runtime import SA1Machine,call
from test_milestone4 import SCENE,PX,PY,CASH

def test(module,cls,target):
    rom,l=module.build();c=cls(rom,l,apu=False);c.run_to_frame();data,ad,ln,dst=assets();count=0;warm=[]
    for theme in range(1,4):
        c.mem[0x106]=theme
        for v in range(4):
            c.mem[98]=v;c.mem[SCENE]=0;c.dma_lengths=[];call(c,'draw_scene');call(c,'sprite')
            j=(theme-1)*4+v;pos=BANKS[theme-1]*0x8000+ad[j]-0x8000
            assert list(struct.unpack('<480H',rom[pos:pos+960]))==c.vram[224:704]
            art=rom[pos+960:pos+960+ln[j]];assert art==struct.pack('<%dH'%(ln[j]//2),*c.vram[dst[j]:dst[j]+ln[j]//2])
            assert c.mem[0x101]&(1<<v);count+=1
            if target=='stock' and v==0:draw(c,Path('/mnt/data')/('BORE1_M27_'+NAMES[theme].replace(' ','_')+'_PPU_Preview.png'))
        for v in (0,3,1,2):
            c.mem[98]=v;c.dma_lengths=[];call(c,'draw_scene');call(c,'sprite');assert 960 in c.dma_lengths and all(n in (960,32,192) for n in c.dma_lengths),c.dma_lengths;warm.append(sum(c.dma_lengths))
    c.mem[CASH]=51;c.taps(0x1000);d=cls(rom,l,bytes(c.sram),apu=False);d.run_to_frame();assert d.mem[0x106]==3 and d.mem[CASH]==51
    # Missing/corrupt extension does not invalidate legacy save data.
    s=bytearray(c.sram);idx=s[0x100]&1;s[0x110+idx*64+59]^=1
    e=cls(rom,l,s,apu=False);e.run_to_frame();assert e.mem[0x106]==0 and e.mem[CASH]==51
    # Old stock M25 save is readable by both M27 targets.
    r,ll=old.build();o=Machine(r,ll,apu=False);o.run_to_frame();o.mem[CASH]=67;o.taps(0x1000)
    q=cls(rom,l,bytes(o.sram),apu=False);q.run_to_frame();assert q.mem[CASH]==67 and q.mem[0x106]==0
    assert bytes(rom)==Path('bore1-m27-'+target+'.sfc').read_bytes()
    return dict(new_views=count,warm_camera_switches=len(warm),max_warm_transfer_bytes=max(warm),saved_theme=True,corrupt_extension_fallback=True,legacy_save=True,sha256=hashlib.sha256(rom).hexdigest())
if __name__=='__main__':
    a={'stock':test(m.Stock,Machine,'stock'),'sa1':test(m.Enhanced,SA1Machine,'sa1')}
    print(json.dumps(a,indent=2));Path('m27_decor_verification.json').write_text(json.dumps(a,indent=2))
