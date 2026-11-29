"""Alternative home décor, composed from the GBA-derived world-aligned materials.
No changes to collision, furniture positions, gameplay or sound. Each of the
three themes has all four camera views in one newly allocated LoROM bank.
"""
import functools,struct
import m21_art as art
import gba_materials as gm
from iso_art import WORD_BASE
NAMES=('CLASSIC DECOR','WARM OAK','COOL TEAL','BRIGHT BIRCH')
BANKS=(16,17,18)
FLOORS=(
 {'CREAM CARPET':'WOOD PLANKS','TEAL CARPET':'PALE BIRCH','PALE BIRCH':'WOOD PLANKS'},
 {'WOOD PLANKS':'TEAL CARPET','CREAM CARPET':'PALE BIRCH','PALE BIRCH':'CREAM CARPET'},
 {'WOOD PLANKS':'PALE BIRCH','TEAL CARPET':'CREAM CARPET','CREAM CARPET':'PALE BIRCH'},
)
WALLS=(
 {'TEAL PAINT':'WOOD PANEL','PEACH STRIPE':'WOOD PANEL'},
 {'PEACH STRIPE':'TEAL PAINT','WOOD PANEL':'TEAL PAINT'},
 {'TEAL PAINT':'PEACH STRIPE','WOOD PANEL':'PEACH STRIPE'},
)
@functools.lru_cache(maxsize=1)
def assets():
    data=[];addresses=[];lengths=[];dest=[]
    old_mat=gm.material;old_paper=art.WALLPAPERS;old_idx=art.wall_idx
    for floors,walls in zip(FLOORS,WALLS):
        bank=bytearray();vp=WORD_BASE
        gm.material=lambda s,x,y: floors.get(old_mat(s,x,y),old_mat(s,x,y)) if s==0 else old_mat(s,x,y)
        art.WALLPAPERS={k:old_paper[walls.get(k,k)] for k in old_paper}
        art.wall_idx={(k,shade):old_idx[walls.get(k,k),shade] for k in old_paper for shade in (9,12)}
        try:
            for view in range(4):
                words,tiles,_,_=art.encode.__wrapped__(0,view,3)
                shift=(vp-WORD_BASE)//16
                words=tuple((w&0xfc00)|((w&1023)+shift) for w in words)
                assert all((w&1023)<1024 for w in words)
                addresses.append(0x8000+len(bank));lengths.append(len(tiles));dest.append(vp)
                bank.extend(struct.pack('<480H',*words));bank.extend(tiles);vp+=len(tiles)//2
        finally:gm.material=old_mat;art.WALLPAPERS=old_paper;art.wall_idx=old_idx
        assert vp<=0x6000 and len(bank)<=0x8000,(vp,len(bank));data.append(bytes(bank))
    assert len(set(data))==3
    return tuple(data),tuple(addresses),tuple(lengths),tuple(dest)
