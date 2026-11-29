#!/usr/bin/env python3
"""Live neighborhood terrain editing and 3x3 new lot construction, both builds.
The overhead editor is authoritative for edited land; the older isometric
atlas is a starter preview. Saves use two separate checksummed terrain copies.
"""
import functools,hashlib,struct
from pathlib import Path
import build_milestone32 as m32
import m33_land_art as a33
m31=m32.m31;world=m31.world
TOWN,HOME,VEN,ROUTE=m31.TOWN,m31.HOME,m31.VEN,m31.ROUTE
FLOW,SEL,ART=m31.FLOW,m31.SEL,m31.ART
LAND,LOTS,COUNT=a33.LAND,a33.LOT_RAM,a33.COUNT
SIZE=0x143;CX=0x140;CY=0x141;BRUSH=0x142;SCR=0x144;ROW=0x146;CURPAL=0x148;KIND=0x149;CODE=0x14a
BANK=63

def transform(s,enhanced=False):
 def rep(a,b):
  nonlocal s
  assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
 rep("b'BORE 1 SA1 M32'" if enhanced else "b'BORE 1 ISO M32'", "b'BORE 1 SA1 M33'" if enhanced else "b'BORE 1 ISO M33'")
 # Immutable HUD maps moved out of the code bank; original bytes preserved.
 rep("a.labels['tiles']=0x8000;L('home');a.b.extend(screen(0));L('town');a.b.extend(screen(1))\n    for i in range(4):L('arena'+str(i));a.b.extend(screen(i+2))", "a.labels['tiles']=0x8000\n    for i,name in enumerate(('home','town','arena0','arena1','arena2','arena3')):a.labels[name]=0x8000+i*832")
 rep("addr(0);ld(SCENE);E(0xc2,0x20);W(0x29,255);E(0x0a,0xaa);W(0xbd,'maps')", "reg(0x4304,63);addr(0);ld(SCENE);E(0xc2,0x20);W(0x29,255);E(0x0a,0xaa);W(0xbd,'maps')")
 rep("reg(0x420b,1);call('clean_hud_map');L('scene_geometry')", "reg(0x420b,1);reg(0x4304,0);call('clean_hud_map');L('scene_geometry')")
 # Every fresh town gets live terrain. Load after the old neighborhood record
 # and before residences so new lots are valid on continue.
 rep("call('lots_defaults');setdp(254,255)","call('lots_defaults');call('land_defaults');setdp(254,255)")
 rep("call('lots_defaults');setdp(PX,15)","call('lots_defaults');call('land_defaults');setdp(PX,15)")
 rep("call('lots_defaults');call('lot_restore');imm(14)","call('lots_defaults');call('land_defaults');call('lot_restore');imm(14)")
 rep("call('save_residences');call('slot_x');imm(0xb4)","call('save_residences');call('save_land');call('slot_x');imm(0xb4)")
 rep("call('load_neighborhood');call('load_residences')", "call('load_neighborhood');call('load_land');call('load_residences')")
 rep("a.long(0xbf,base+258);cmp(13)","a.long(0xbf,base+258);cmp(16)")
 rep(f"sta({VEN});call('atlas_count');st(TMP);W(0xad,{HOME});E(0xc5,TMP);R(0x90,'load_town_index');reg({HOME},0);L('load_town_index');call('slot_x')",f"sta({VEN});call('slot_x')")
 rep(f"W(0xad,{TOWN});E(0x0a,0x0a,0x0a,0x0a,0x18,0x65,TMP,0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);a.long(0xbf,{38*65536+m31.TABLE['lotkinds']});R(0xf0,'res_lot_valid')",f"W(0xad,{m32.LOADLOT});call('land_kind');R(0xf0,'res_lot_valid')")
 rep(f"L('atlas_count');W(0xad,{TOWN});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'town_counts');E(0x60)",f"L('atlas_count');W(0xad,{COUNT});E(0x60)")
 rep(f"L('atlas_enter');call('atlas_index');a.long(0xbf,{38*65536+m31.TABLE['lotkinds']});st(TMP)",f"L('atlas_enter');W(0xad,{SEL});call('land_kind');cmp(255);R(0xd0,'atlas_real_lot');E(0x60);L('atlas_real_lot');st(TMP)")
 # New lots have a dedicated label even though the old isometric preview
 # is static. The live map displays all new lots and can enter them directly.
 rep("L('atlas_label');addr(22*32+2);call('atlas_index')", f"L('atlas_label');W(0xad,{TOWN});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'town_counts');st(TMP);W(0xad,{SEL});E(0xc5,TMP);R(0x90,'atlas_fixed_label');jmp('land_newlabel');L('atlas_fixed_label');addr(22*32+2);call('atlas_index')")
 rep(f"reg(0x4304,0);W(0xad,{ROUTE});cmp(1);R(0xd0,'atlas_visit_label')",f"reg(0x4304,0);L('atlas_label_route');W(0xad,{ROUTE});cmp(1);R(0xd0,'atlas_visit_label')")
 rep(f"L('flow_tick');W(0xad,{FLOW});cmp(14);",f"L('flow_tick');W(0xad,{FLOW});cmp(17);R(0xd0,'land_not_flow');jmp('land_tick');L('land_not_flow');cmp(14);")
 rep("L('atlas_tick');ld(EH);E(0x29,0x90);", "L('atlas_tick');ld(EH);E(0x29,0x40);R(0xf0,'atlas_not_land');jmp('land_show');L('atlas_not_land');ld(EH);E(0x29,0x90);")
 # Draw a real overhead plan. Land and lot cells share direct tile IDs;
 # walking cursor costs two tile writes per move, not another scene DMA.
 q=f'''    L('land_defaults');W(0xad,{TOWN});cmp(4);R(0xd0,'land_size24');reg({SIZE},16);R(0x80,'land_size_set');L('land_size24');reg({SIZE},24);L('land_size_set');W(0xad,{TOWN});E(0xc2,0x20);W(0x29,255);E(0x0a,0xaa);W(0xbd,'land_seed_offsets');E(0xaa,0xe2,0x20);W(0xa0,0)
    L('land_seed_loop');a.long(0xbf,{BANK*65536+a33.DATA_ADDR});W(0x99,{LAND});E(0xe8,0xc8);W(0xc0,{a33.RECORD_SIZE});R(0xd0,'land_seed_loop');E(0x60)
    L('land_kind');st(TMP);W(0xad,{COUNT});E(0xc5,TMP);R(0xf0,'land_bad_lot');R(0x90,'land_bad_lot');ld(TMP);E(0xc2,0x20);W(0x29,15);E(0x0a,0x0a,0x0a,0xaa,0xe2,0x20);W(0xbd,{LOTS+4});E(0x60);L('land_bad_lot');imm(255);E(0x60)
    L('land_newlabel');W(0xad,{SEL});call('land_kind');R(0xf0,'land_name_home');imm(16);R(0x80,'land_name_code');L('land_name_home');imm(0);L('land_name_code');E(0x18);W(0x6d,{SEL});st(TMP);addr(22*32+2);reg(0x4304,{BANK});ld(TMP);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,{a33.NEWLOT_ADDR});sta(0x4302);W(0xa9,56);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);jmp('atlas_label_route')
    L('land_show');reg({FLOW},17);reg({CX},0);reg({CY},0);reg({BRUSH},0);reg(0x2100,128);reg(0x212c,1);reg({ART},0);reg(0x0100,255);reg(0x0101,0);reg(0x4304,{BANK});addr(0x2800);E(0xc2,0x20);W(0xa9,{a33.TILE_ADDR});sta(0x4302);W(0xa9,4096);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);addr(0);E(0xc2,0x20);W(0xa9,{a33.MAP_ADDR});sta(0x4302);W(0xa9,1792);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0)
    reg(0x2121,64);W(0xa2,0);L('land_pal_loop');a.long(0xbf,{BANK*65536+a33.PAL_ADDR});sta(0x2122);E(0xe8);W(0xe0,64);R(0xd0,'land_pal_loop');call('land_draw_map');call('land_brush_label');jmp('unblank')
    L('land_draw_map');E(0xc2,0x20);W(0xa9,65);sta({ROW});E(0xe2,0x20);W(0xa2,0);W(0xa0,24);L('land_row');E(0xc2,0x20);W(0xad,{ROW});sta(0x2116);E(0x18);W(0x69,32);sta({ROW});E(0xe2,0x20);setdp(TMP,24)
    L('land_col');W(0xbd,{LAND});E(0x18,0x69,128);sta(0x2118);reg(0x2119,16);E(0xe8,0xc6,TMP);R(0xd0,'land_col');E(0x88);R(0xd0,'land_row');imm(20);jmp('land_draw_cell')
    L('land_offset');W(0xad,{CY});E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a);sta({SCR});E(0x0a,0x18);W(0x6d,{SCR});sta({SCR});W(0xad,{CX});W(0x29,255);E(0x18);W(0x6d,{SCR});E(0xaa,0xe2,0x20,0x60)
    L('land_draw_cell');sta({CURPAL});call('land_offset');W(0xad,{CY});E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a);sta({SCR});W(0xad,{CX});W(0x29,255);E(0x18);W(0x6d,{SCR});E(0x18);W(0x69,65);sta(0x2116);E(0xe2,0x20);W(0xbd,{LAND});E(0x18,0x69,128);sta(0x2118);W(0xad,{CURPAL});sta(0x2119);E(0x60)
    L('land_brush_label');reg(0x2100,128);addr(32);reg(0x4304,{BANK});W(0xad,{BRUSH});E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,{a33.BRUSH_ADDR});sta(0x4302);W(0xa9,64);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);jmp('unblank')
    L('land_tick');ld(EH);E(0x29,0xd0);R(0xf0,'land_no_back');imm(14);jmp('flow_show');L('land_no_back');ld(EL);E(0x29,128);R(0xf0,'land_no_paint');jmp('land_paint');L('land_no_paint');ld(EL);E(0x29,64);R(0xf0,'land_no_enter');call('land_offset');W(0xbd,{LAND});cmp(80);R(0x90,'land_empty_enter');cmp(112);R(0xb0,'land_empty_enter');E(0x29,15);sta({SEL});jmp('atlas_enter');L('land_empty_enter');E(0x60);L('land_no_enter')
    ld(EL);E(0x29,32);R(0xf0,'land_brush_right');W(0xad,{BRUSH});R(0xd0,'land_brush_dec');imm(18);L('land_brush_dec');E(0x3a);sta({BRUSH});jmp('land_brush_label');L('land_brush_right');ld(EL);E(0x29,16);R(0xf0,'land_move');W(0xad,{BRUSH});E(0x1a);cmp(18);R(0x90,'land_brush_inc');imm(0);L('land_brush_inc');sta({BRUSH});jmp('land_brush_label')
    L('land_move');ld(EH);E(0x29,15);R(0xd0,'land_has_move');E(0x60);L('land_has_move')
'''
 for i,(mask,pos,inc) in enumerate(((2,CX,False),(1,CX,True),(8,CY,False),(4,CY,True))):
  q+=f"    ld(EH);E(0x29,{3 if i<2 else 12});cmp({mask});R(0xd0,'land_dir{i}');W(0xad,{pos});"
  if inc:q+=f"E(0x1a);st(TMP);W(0xad,{SIZE});E(0xc5,TMP);R(0xf0,'land_edge{i}');R(0x90,'land_edge{i}');"
  else:q+=f"R(0xf0,'land_edge{i}');"
  q+=f"imm(16);call('land_draw_cell');W(0xad,{pos});E({0x1a if inc else 0x3a});sta({pos});imm(20);jmp('land_draw_cell');L('land_edge{i}');E(0x60);L('land_dir{i}')\n"
 q+=f'''    E(0x60)
    L('land_paint');W(0xad,{BRUSH});cmp(16);R(0x90,'land_paint_cell');jmp('land_place');L('land_paint_cell');call('land_offset');W(0xbd,{LAND});cmp(80);R(0xb0,'land_paint_done');E(0x29,7);st(TMP);W(0xad,{BRUSH});cmp(7);R(0x90,'land_paint_store');cmp(15);R(0xf0,'land_clear_decor');E(0x38,0xe9,6,0x0a,0x0a,0x0a,0x18,0x65,TMP);R(0x80,'land_paint_store');L('land_clear_decor');ld(TMP);L('land_paint_store');W(0x9d,{LAND});imm(20);jmp('land_draw_cell');L('land_paint_done');E(0x60)
    L('land_buildable');cmp(80);R(0xb0,'land_not_buildable');E(0x29,7);cmp(3);R(0xf0,'land_not_buildable');cmp(5);R(0xb0,'land_not_buildable');E(0x18,0x60);L('land_not_buildable');E(0x38,0x60)
    L('land_place');W(0xad,{COUNT});cmp(16);R(0x90,'land_space');E(0x60);L('land_space');W(0xad,{CX});E(0x18,0x69,2);st(TMP);W(0xad,{SIZE});E(0xc5,TMP);R(0x90,'land_place_fail');R(0xf0,'land_place_fail');W(0xad,{CY});E(0x18,0x69,2);st(TMP);W(0xad,{SIZE});E(0xc5,TMP);R(0x90,'land_place_fail');R(0xf0,'land_place_fail');call('land_offset')
'''
 for y in range(3):
  for x in range(3):q+=f"    W(0xbd,{LAND+y*24+x});call('land_buildable');R(0xb0,'land_place_fail')\n"
 q+=f'''    R(0x80,'land_place_ok');L('land_place_fail');E(0x60);L('land_place_ok');W(0xad,{BRUSH});E(0x38,0xe9,16);sta({KIND});E(0x0a,0x0a,0x0a,0x0a,0x18,0x69,80,0x18);W(0x6d,{COUNT});sta({CODE})
'''
 for y in range(3):
  for x in range(3):q+=f"    W(0x9d,{LAND+y*24+x})\n"
 q+=f'''    W(0xad,{COUNT});E(0xc2,0x20);W(0x29,15);E(0x0a,0x0a,0x0a,0xaa,0xe2,0x20);W(0xad,{CX});W(0x9d,{LOTS});W(0xad,{CY});W(0x9d,{LOTS+1});imm(3);W(0x9d,{LOTS+2});W(0x9d,{LOTS+3});W(0xad,{KIND});W(0x9d,{LOTS+4});imm(0);W(0x9d,{LOTS+5});W(0x9d,{LOTS+6});W(0x9d,{LOTS+7});W(0xad,{COUNT});E(0x1a);sta({COUNT});reg(0x2100,128);call('land_draw_map');jmp('unblank')
    L('land_slot');ld(SLOT);R(0xf0,'land_slot0');W(0xa2,1024);E(0x60);L('land_slot0');W(0xa2,0);E(0x60)
    L('save_land');call('land_slot');imm(0);a.long(0x9f,base+1536);W(0xad,{TOWN});st(SUM);E(0x49,0xc9);st(XOR);W(0xa0,0);L('land_save_loop');W(0xb9,{LAND});a.long(0x9f,base+1537);E(0x18,0x65,SUM);st(SUM);W(0xb9,{LAND});E(0x45,XOR);st(XOR);E(0xe8,0xc8);W(0xc0,{a33.RECORD_SIZE});R(0xd0,'land_save_loop');ld(SUM);a.long(0x9f,base+1537);ld(XOR);a.long(0x9f,base+1538);call('land_slot');imm(0xda);a.long(0x9f,base+1536);E(0x60)
    L('load_land');call('land_defaults');call('land_slot');a.long(0xbf,base+1536);cmp(0xda);R(0xf0,'land_magic_valid');jmp('land_home_validate');L('land_magic_valid');W(0xad,{TOWN});st(SUM);E(0x49,0xc9);st(XOR);W(0xa0,0)
    L('land_check_loop');a.long(0xbf,base+1537);E(0x18,0x65,SUM);st(SUM);a.long(0xbf,base+1537);E(0x45,XOR);st(XOR);E(0xe8,0xc8);W(0xc0,{a33.RECORD_SIZE});R(0xd0,'land_check_loop');a.long(0xbf,base+1537);E(0xc5,SUM);R(0xd0,'land_home_validate');a.long(0xbf,base+1538);E(0xc5,XOR);R(0xd0,'land_home_validate');call('land_slot');a.long(0xbf,base+1537+{a33.RECORD_SIZE-1});cmp(1);R(0x90,'land_home_validate');cmp(17);R(0xb0,'land_home_validate');W(0xa0,0);L('land_load_loop');a.long(0xbf,base+1537);W(0x99,{LAND});E(0xe8,0xc8);W(0xc0,{a33.RECORD_SIZE});R(0xd0,'land_load_loop');L('land_home_validate');W(0xad,{HOME});call('land_kind');R(0xf0,'land_load_done');reg({HOME},0);L('land_load_done');E(0x60)
    L('land_seed_offsets');a.b.extend(struct.pack('<5H',*{tuple(i*a33.RECORD_SIZE for i in range(5))!r}))
'''
 rep("    L('irq');E(0x40)",q+"    L('irq');E(0x40)")
 return s

def install(r,old,labels,enhanced):
 def put(addr,data):
  p=BANK*32768+addr-0x8000;assert not any(r[p:p+len(data)]),(hex(addr),len(data));r[p:p+len(data)]=data
 maps=b''.join(old[labels[k]-0x8000:labels[k]-0x8000+832] for k in ('home','town','arena0','arena1','arena2','arena3'))
 put(0x8000,maps);put(a33.MAP_ADDR,a33.panel());put(a33.TILE_ADDR,a33.art());put(a33.PAL_ADDR,struct.pack('<32H',*a33.P,*a33.SEL_P));put(a33.BRUSH_ADDR,a33.texts());put(a33.NEWLOT_ADDR,a33.newnames());put(a33.DATA_ADDR,b''.join(a33.starter(i) for i in range(5)))
 # Update the old atlas's dynamic status labels to discover the editor.
 for i,text in ((2,'A VISIT / X VENUES / Y LAND'),(3,'MOVE IN / Y BUILD LAND')):
  p=38*32768+m31.TABLE['venuehint']-0x8000+i*64;r[p:p+64]=m31.m29.words(text,32,7)
 if not enhanced:r[0x7fd8]=2 # 4 KiB battery RAM, backward-compatible expansion
 struct.pack_into('<HH',r,0x7fdc,0xffff,0);cs=sum(r)&65535;struct.pack_into('<HH',r,0x7fdc,cs^65535,cs);assert sum(r)&65535==cs
 return r

def build(enhanced):
 cls=m32.Enhanced if enhanced else m32.Stock;oldrom,oldlabels=cls.build();old=m32.transform;cls.build.cache_clear();m32.transform=lambda s,e=False:transform(old(s,e),e)
 try:r,l=cls.build()
 finally:m32.transform=old;cls.build.cache_clear()
 return install(r,oldrom,oldlabels,enhanced),l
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
  r,l=cls.build();Path('bore1-m33-'+n+'.sfc').write_bytes(r);print(n,len(r),hashlib.sha256(r).hexdigest(),hex(0xffc0-l['chapter_limits']-8),flush=True)
