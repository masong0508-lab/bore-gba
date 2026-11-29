"""Regression for lossless camera residency and compact native song storage."""
import sys,struct
from render_m14_preview import Machine
from test_milestone4 import SCENE
from m21_art import encode
from iso_art import WORD_BASE
from test_milestone7 import PAYLOADS

def verify_scene(c,scene,view):
    words,art,n,_=encode(scene,view,3)
    for i,(actual,old) in enumerate(zip(c.vram[224:704],words)):
        assert actual&0xfc00==old&0xfc00,(scene,view,i,'palette/flip')
        p=0x2000+(actual&1023)*16
        assert p>=WORD_BASE and p+16<=0x6000
        oldp=((old&1023)-128)*32
        assert struct.pack('<16H',*c.vram[p:p+16])==art[oldp:oldp+32],(scene,view,i,'tile bytes')

def test(b):
    rom,l=b.build();c=Machine(rom,l,apu=False);c.run_to_frame()
    def load(s,v):
        c.mem[SCENE]=s;c.mem[98]=v;c.dma_lengths=[];c.stack.append(l['frame']);c.pc=l['draw_scene'];c.run_to_frame();verify_scene(c,s,v);return list(c.dma_lengths)
    cold=[];warm=[]
    for s in range(6):
        # Invalidate with a different scene, then load all four angles.
        load((s+1)%6,0)
        for v in range(4):cold.append(load(s,v))
        for v in (3,0,2,1,0):
            lens=load(s,v);warm.append(lens)
            # 960 map bytes, plus possible native 4KiB town OBJ page, or two 192B actor uploads.
            assert sum(n for n in lens if n not in (960,4096,192))==0,('warm geometry reuploaded',s,v,lens)
    assert all(rom[0x8000+sum(map(len,PAYLOADS[:i])):0x8000+sum(map(len,PAYLOADS[:i+1]))]==p for i,p in enumerate(PAYLOADS)),'music is not densely packed'
    assert not any(rom[8*0x8000:9*0x8000]),'bank 8 not free'
    return dict(verified_scene_views=54,warm_view_transfers=warm,cold_view_transfers=cold,frames=c.frames,instructions=c.instructions)
if __name__=='__main__':
    if '--baseline' in sys.argv:import build_milestone23 as b
    else:import build_milestone24 as b
    print(test(b))
