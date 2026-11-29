#!/usr/bin/env python3
"""Independent residence state and exact venue-back navigation; stock and SA-1.
Each starter town has 16 working layout records, of which only actual residential
lots are selectable. All five fields per residence persist in the alternating
save snapshot. Fixed walls/fixtures still use the existing compact room geometry.
"""
import functools,hashlib,struct
from pathlib import Path
import build_milestone31 as m31
from m31_world import LOTS
LOT=0x139;BACKVEN=0x13a;BACKX=0x13b;BACKY=0x13c;LOADLOT=0x13d
RAM=0x600;THEME=0x106;DEFAULTBANK=31;DEFAULTADDR=0x9000
FIELDS=(THEME,112,113,114,115)
TOWN,HOME,VEN,ROUTE=m31.TOWN,m31.HOME,m31.VEN,m31.ROUTE
FLOW,SEL=m31.FLOW,m31.SEL

def layouts():
 data=bytearray()
 for style,lots in enumerate(LOTS):
  for i in range(16):
   if i and i<len(lots) and lots[i][5]==0:
    _,x,y,w,h,_=lots[i];v=((style+i)%3+1,10+(x+i)%4,11+(y+w)%3,18+(y+h)%4,15+(x+w)%3)
   else:v=(0,12,12,19,17)
   data.extend(bytes(v)+bytes(3))
 return data

def transform(s,enhanced=False):
 def rep(a,b):
  nonlocal s
  assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
 rep("b'BORE 1 SA1 M31'" if enhanced else "b'BORE 1 ISO M31'", "b'BORE 1 SA1 M32'" if enhanced else "b'BORE 1 ISO M32'")
 rep(f"reg({TOWN},0);reg({HOME},0);reg({VEN},0);reg({ROUTE},0);reg({m31.GROUP},0);",f"reg({TOWN},0);reg({HOME},0);reg({VEN},0);reg({ROUTE},0);reg({m31.GROUP},0);reg({LOT},0);reg({BACKVEN},0);call('lots_defaults');")
 rep(f"L('flow_fresh');reg({TOWN},0);reg({HOME},0);reg({VEN},0);reg({ROUTE},0);",f"L('flow_fresh');reg({TOWN},0);reg({HOME},0);reg({VEN},0);reg({ROUTE},0);reg({LOT},0);reg({BACKVEN},0);call('lots_defaults');")
 rep(f"W(0xad,{SEL});sta({TOWN});reg({HOME},0);imm(14)",f"W(0xad,{SEL});sta({TOWN});reg({HOME},0);reg({LOT},0);call('lots_defaults');call('lot_restore');imm(14)")
 rep("L('atlas_residential');setdp(SCENE,0);reg("+str(VEN)+",0);",f"L('atlas_residential');setdp(SCENE,0);reg({VEN},0);W(0xad,{SEL});sta({LOT});call('lot_restore');")
 # Capture on leaving a residence; keep the precise prior venue while the atlas
 # is open. World travel does not write SRAM, so exit-without-save stays true.
 rep(f"call('near_action');R(0xb0,'world_check_venue');reg({VEN},0);reg({ROUTE},2);",f"call('near_action');R(0xb0,'world_check_venue');W(0xad,{VEN});sta({BACKVEN});ld(PX);sta({BACKX});ld(PY);sta({BACKY});ld(SCENE);R(0xd0,'lot_leave_away');call('lot_capture');L('lot_leave_away');reg({VEN},0);reg({ROUTE},2);")
 rep("L('atlas_back_visit');cmp(2);R(0xd0,'atlas_back_main');jmp('flow_resume')",f"L('atlas_back_visit');cmp(2);R(0xd0,'atlas_back_main');W(0xad,{BACKVEN});sta({VEN});W(0xad,{BACKX});st(PX);W(0xad,{BACKY});st(PY);jmp('flow_resume')")
 rep("call('save_neighborhood');imm(0xb4)","call('save_neighborhood');call('save_residences');call('slot_x');imm(0xb4)")
 rep("call('load_neighborhood');call('load_location');", "call('load_neighborhood');call('load_residences');call('slot_x');call('load_location');")
 # Keep index X 16-bit and use Y for WRAM-side copies. The 65816 long indexed
 # access is always X, so this has no assumptions about the data bank register.
 q=f'''    L('lots_defaults');W(0xad,{TOWN});E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0xaa,0xe2,0x20);W(0xa0,0);L('lots_init_loop');a.long(0xbf,{DEFAULTBANK*65536+DEFAULTADDR});W(0x99,{RAM});E(0xe8,0xc8);W(0xc0,128);R(0xd0,'lots_init_loop');E(0x60)
    L('lot_offset');W(0xad,{LOT});E(0xc2,0x20);W(0x29,15);E(0x0a,0x0a,0x0a,0xaa,0xe2,0x20,0x60)
    L('lot_capture');call('lot_offset')
'''
 for i,f in enumerate(FIELDS):q+=(f"    W(0xad,{f});" if f>255 else f"    ld({f});")+f"W(0x9d,{RAM+i})\n"
 q+="    E(0x60)\n    L('lot_restore');call('lot_offset')\n"
 for i,f in enumerate(FIELDS):q+=f"    W(0xbd,{RAM+i});"+(f"sta({f})\n" if f>255 else f"st({f})\n")
 q+=f'''    E(0x60)
    L('res_slot');ld(SLOT);R(0xf0,'res_slot_zero');W(0xa2,256);E(0x60);L('res_slot_zero');W(0xa2,0);E(0x60)
    L('save_residences');call('lot_capture');call('res_slot');imm(0);a.long(0x9f,base+768);W(0xad,{LOT});a.long(0x9f,base+769);st(SUM);E(0x49,0x6d);st(XOR);W(0xa0,0)
    L('res_save_loop');W(0xb9,{RAM});a.long(0x9f,base+770);E(0x18,0x65,SUM);st(SUM);W(0xb9,{RAM});E(0x45,XOR);st(XOR);E(0xe8,0xc8);W(0xc0,128);R(0xd0,'res_save_loop');ld(SUM);a.long(0x9f,base+770);ld(XOR);a.long(0x9f,base+771);call('res_slot');imm(0xc7);a.long(0x9f,base+768);E(0x60)
    L('load_residences');call('lots_defaults');W(0xad,{HOME});sta({LOT});call('lot_capture');call('res_slot');a.long(0xbf,base+768);cmp(0xc7);R(0xf0,'res_magic_ok');E(0x60);L('res_magic_ok');a.long(0xbf,base+769);cmp(16);R(0x90,'res_lot_range');E(0x60);L('res_lot_range');sta({LOADLOT});st(TMP);W(0xad,{TOWN});E(0x0a,0x0a,0x0a,0x0a,0x18,0x65,TMP,0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);a.long(0xbf,{38*65536+m31.TABLE['lotkinds']});R(0xf0,'res_lot_valid');E(0x60);L('res_lot_valid');call('res_slot');a.long(0xbf,base+769);st(SUM);E(0x49,0x6d);st(XOR);W(0xa0,0)
    L('res_check_loop');a.long(0xbf,base+770);E(0x18,0x65,SUM);st(SUM);a.long(0xbf,base+770);E(0x45,XOR);st(XOR);E(0xe8,0xc8);W(0xc0,128);R(0xd0,'res_check_loop');a.long(0xbf,base+770);E(0xc5,SUM);R(0xf0,'res_sum_valid');E(0x60);L('res_sum_valid');a.long(0xbf,base+771);E(0xc5,XOR);R(0xf0,'res_xor_valid');E(0x60);L('res_xor_valid');call('res_slot');W(0xa0,0)
    L('res_load_loop');a.long(0xbf,base+770);W(0x99,{RAM});E(0xe8,0xc8);W(0xc0,128);R(0xd0,'res_load_loop');W(0xad,{LOADLOT});sta({LOT});jmp('lot_restore')
'''
 # Correct native camera and room name on arrival; use existing lot name row
 # from bank 38. No per-frame transfer; only when the scene is uploaded.
 # (header names on residential views, retaining normal life time/HUD layout.)
 rep("    L('irq');E(0x40)",q+"    L('irq');E(0x40)")
 return s

def build(enhanced):
 cls=m31.Enhanced if enhanced else m31.Stock
 old=m31.transform;cls.build.cache_clear();m31.transform=lambda s,e=False:transform(old(s,e),e)
 try:r,l=cls.build()
 finally:m31.transform=old;cls.build.cache_clear()
 p=DEFAULTBANK*0x8000+DEFAULTADDR-0x8000;d=layouts();assert not any(r[p:p+len(d)]);r[p:p+len(d)]=d
 struct.pack_into('<HH',r,0x7fdc,0xffff,0);cs=sum(r)&65535;struct.pack_into('<HH',r,0x7fdc,cs^65535,cs);assert sum(r)&65535==cs
 return r,l
class Stock:
 @staticmethod
 @functools.lru_cache(maxsize=1)
 def build():return build(False)
class Enhanced:
 @staticmethod
 @functools.lru_cache(maxsize=1)
 def build():return build(True)
if __name__=='__main__':
 for cls,n in ((Stock,'stock'),(Enhanced,'sa1')):
  r,l=cls.build();Path('bore1-m32-'+n+'.sfc').write_bytes(r);print(n,len(r),hashlib.sha256(r).hexdigest(),hex(0xffc0-l['chapter_limits']-8),flush=True)
