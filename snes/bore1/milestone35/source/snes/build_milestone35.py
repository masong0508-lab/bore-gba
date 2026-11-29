#!/usr/bin/env python3
"""M35 atlas overview + lossless 2x scrolling close-up, both SNES mappings."""
import functools,hashlib,struct
from pathlib import Path
import build_milestone34 as m
import m35_zoom_art as a
ZOOM,ZX,ZY,NX,NY,ZROW,ZCOL,ZIDX,ZRP,ZTMP,ZN=0x15a,0x15b,0x15c,0x15d,0x15e,0x15f,0x160,0x161,0x162,0x164,0x166
SEL,FLOW,LAND,LOTS,COUNT,TOWN=m.SEL,m.FLOW,m.LAND,m.LOTS,m.COUNT,m.TOWN
PTR,DST,CODES,BUF,DIRTY,PATCHES,SX,SY,LOOP=m.PTR,m.DST,m.CODES,m.BUF,m.DIRTY,m.PATCHES,m.SX,m.SY,m.LOOP
BANK=m.PANELBANK
COMPACT,VISIBLE=0x167,0x168

def transform(s,e=False):
 def rep(x,y):
  nonlocal s
  assert s.count(x)==1,(x,s.count(x));s=s.replace(x,y)
 rep("b'BORE 1 SA1 M34'" if e else "b'BORE 1 ISO M34'", "b'BORE 1 SA1 M35'" if e else "b'BORE 1 ISO M35'")
 rep(f"L('atlas_live_show');reg({FLOW},14);W(0xad,{m.HOME});sta({SEL});reg(0x2100,128);",f"L('atlas_live_show');reg({FLOW},14);reg({ZOOM},0);W(0xad,{m.HOME});sta({SEL});L('atlas_draw');reg(0x2100,128);")
 rep(f"reg(0x4304,{BANK});addr(0);E(0xc2,0x20);W(0xa9,{m.PANEL});sta(0x4302)",f"reg(0x4304,{BANK});addr(0);E(0xc2,0x20);W(0xad,{ZOOM});W(0x29,255);R(0xf0,'atlas_map_overview');W(0xa9,{a.MAP});R(0x80,'atlas_map_select');L('atlas_map_overview');W(0xa9,{a.OVERVIEW});L('atlas_map_select');sta(0x4302)")
 # The old panel's art remains unchanged; the zoom-only large OBJ art is loaded
 # from a separate ROM region into the high name page, not over the room art.
 rep("    reg(0x2121,64);W(0xa2,0);L('atlas_pal_bg');",f"    W(0xad,{ZOOM});R(0xf0,'zoom_no_obj');addr(0x7400);E(0xc2,0x20);W(0xa9,{a.ICONS});sta(0x4302);W(0xa9,4096);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);L('zoom_no_obj');reg(0x2121,64);W(0xa2,0);L('atlas_pal_bg');")
 rep(f"    W(0xad,{TOWN});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'atlas_seed_banks')",f"    W(0xad,{ZOOM});R(0xf0,'atlas_overview_seed');call('zoom_render');jmp('atlas_finish_draw');L('atlas_overview_seed');W(0xad,{TOWN});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'atlas_seed_banks')")
 rep("reg(0x4304,0);call('atlas_delta');call('atlas_icons');", "reg(0x4304,0);call('atlas_delta');L('atlas_finish_draw');call('atlas_icons');")
 rep("L('atlas_label');call('atlas_cursor');", "L('atlas_label');call('zoom_follow');call('atlas_cursor');")
 # Visible navigation uses L/R, preserves selection when switching scale.
 rep("L('atlas_no_dir');ld(EL);E(0x29,128)",f"L('atlas_no_dir');ld(EL);E(0x29,16);R(0xf0,'atlas_zoom_out_check');W(0xad,{ZOOM});R(0xd0,'atlas_zoom_out_check');reg({ZOOM},1);call('zoom_focus');call('zoom_commit');jmp('atlas_draw');L('atlas_zoom_out_check');ld(EL);E(0x29,32);R(0xf0,'atlas_zoom_keys_done');W(0xad,{ZOOM});R(0xf0,'atlas_zoom_keys_done');reg({ZOOM},0);jmp('atlas_draw');L('atlas_zoom_keys_done');W(0xad,{ZOOM});R(0xf0,'atlas_no_pan');ld(JH);E(0x29,32);R(0xf0,'atlas_no_pan');jmp('zoom_pan');L('atlas_no_pan');ld(EL);E(0x29,128)")
 # Both render scales use the same mutable terrain and disjoint composition.
 rep("L('atlas_scan_init');E(0xc2,0x20)",f"L('atlas_scan_init');W(0xad,{ZOOM});R(0xf0,'atlas_scan_overview');jmp('zoom_delta');L('atlas_scan_overview');E(0xc2,0x20)")
 rep(f"L('atlas_scan');reg({DIRTY},0);W(0xa0,0)","L('atlas_scan');call('atlas_gather_tile');"+f"W(0xad,{DIRTY});R(0xf0,'atlas_skip_tile');call('atlas_patch');L('atlas_skip_tile');E(0xc2,0x20);W(0xad,{DST});E(0x18);W(0x69,16);sta({DST});W(0xc9,{0x2800+m.art.N*16});E(0xe2,0x20);R(0xf0,'atlas_delta_done');jmp('atlas_scan');L('atlas_delta_done');E(0x60)\n    L('atlas_gather_tile');reg({DIRTY},0);W(0xa0,0)")
 old=f"W(0xc0,7);R(0xd0,'atlas_gather');W(0xad,{DIRTY});R(0xf0,'atlas_skip_tile');call('atlas_patch');L('atlas_skip_tile');E(0xc2,0x20);W(0xad,{DST});E(0x18);W(0x69,16);sta({DST});W(0xc9,{0x2800+m.art.N*16});E(0xe2,0x20);R(0xf0,'atlas_delta_done');jmp('atlas_scan');L('atlas_delta_done');E(0x60)"
 rep(old,"W(0xc0,7);R(0xd0,'atlas_gather');E(0x60)")
 rep("L('atlas_patch');E(0xc2,0x20)",f"L('atlas_patch');call('atlas_compose');jmp('atlas_write_normal');L('atlas_compose');E(0xc2,0x20)")
 rep(f"    E(0xc2,0x20);W(0xad,{DST});sta(0x2116);W(0xa2,0);L('atlas_write_frag')",f"    E(0x60)\n    L('atlas_write_normal');E(0xc2,0x20);W(0xad,{DST});sta(0x2116);W(0xa2,0);L('atlas_write_frag')")
 rep("L('atlas_icons');reg(0x2102,2)","L('atlas_icons');call('zoom_density');reg(0x2102,2)")
 # The atlas marker size and art depend on zoom. Raw coordinates are retained
 # as a separate routine for camera centering; offscreen OBJ entries are hidden.
 rep(f"W(0xbd,{LOTS+4});E(0x0a);sta(0x2104)",f"W(0xbd,{LOTS+4});call('zoom_icon_tile');sta(0x2104)")
 rep("L('atlas_icons_end');reg(0x2102,0);reg(0x2103,1);W(0xa2,5);L('atlas_icon_sizes');reg(0x2104,0);E(0xca);R(0xd0,'atlas_icon_sizes');E(0x60)",f"L('atlas_icons_end');L('atlas_unused_icons');W(0xad,{LOOP});cmp(16);R(0xb0,'atlas_sizes_begin');reg(0x2104,0);W(0xad,{ZOOM});R(0xf0,'atlas_hide_small');imm(224);R(0x80,'atlas_hide_unused');L('atlas_hide_small');imm(240);L('atlas_hide_unused');sta(0x2104);reg(0x2104,0);reg(0x2104,0);W(0xad,{LOOP});E(0x1a);sta({LOOP});R(0x80,'atlas_unused_icons');L('atlas_sizes_begin');reg(0x2102,0);reg(0x2103,1);W(0xa2,4);L('atlas_icon_sizes');W(0xad,{ZOOM});R(0xf0,'atlas_small_sizes');W(0xad,{COMPACT});R(0xd0,'atlas_small_sizes');imm(0xaa);R(0x80,'atlas_set_sizes');L('atlas_small_sizes');imm(0);L('atlas_set_sizes');sta(0x2104);E(0xca);R(0xd0,'atlas_icon_sizes');W(0xad,{ZOOM});R(0xf0,'atlas_last_small');W(0xad,{COMPACT});R(0xd0,'atlas_last_small');imm(2);R(0x80,'atlas_last_size');L('atlas_last_small');imm(0);L('atlas_last_size');sta(0x2104);E(0x60)")

 rep("L('atlas_icon_position');E(0xc2,0x20)","L('atlas_icon_position');call('atlas_raw_icon_position');jmp('zoom_adjust_icon');L('atlas_raw_icon_position');E(0xc2,0x20)")
 rep("reg(0x2104,12);reg(0x2104,0x3f);E(0x60)","imm(6);call('zoom_icon_tile');sta(0x2104);reg(0x2104,0x3f);E(0x60)")
 # Clear large size bits when leaving the atlas; later gameplay draws only its
 # own active sprites, so this prevents hidden zoom entries resurfacing.
 rep("R(0xd0,'atlas_hide_loop');E(0x60)","R(0xd0,'atlas_hide_loop');reg(0x2102,0);reg(0x2103,1);W(0xa2,5);L('zoom_cleanup_sizes');reg(0x2104,0);E(0xca);R(0xd0,'zoom_cleanup_sizes');E(0x60)")
 # Code below executes once per viewport change, not per frame. 6 ROM DMA
 # operations copy 12 native 16x16 terrain blocks per row; only changed live
 # fragments are expanded with nibble bit-doubling lookup tables.
 q=f'''    L('zoom_focus');W(0xad,{SEL});call('atlas_raw_icon_position');W(0xad,{SX});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);a.long(0xbf,{BANK*65536+a.FOCUSX});sta({NX});W(0xad,{SY});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);a.long(0xbf,{BANK*65536+a.FOCUSY});sta({NY});E(0x60)
    L('zoom_commit');W(0xad,{NX});sta({ZX});W(0xad,{NY});sta({ZY});E(0x60)
    L('zoom_follow');W(0xad,{ZOOM});R(0xd0,'zoom_follow_active');E(0x60);L('zoom_follow_active');call('zoom_focus');W(0xad,{NX});st(TMP);W(0xad,{ZX});E(0xc5,TMP);R(0xd0,'zoom_follow_change');W(0xad,{NY});st(TMP);W(0xad,{ZY});E(0xc5,TMP);R(0xd0,'zoom_follow_change');E(0x60);L('zoom_follow_change');call('zoom_commit');reg(0x2100,128);call('zoom_render');call('atlas_icons');call('unblank');E(0x60)
    L('zoom_density');reg({COMPACT},0);W(0xad,{ZOOM});R(0xd0,'zoom_density_active');E(0x60);L('zoom_density_active');reg({VISIBLE},0);reg({LOOP},0);L('zoom_density_loop');W(0xad,{LOOP});st(TMP);W(0xad,{COUNT});E(0xc5,TMP);R(0xf0,'zoom_density_done');ld(TMP);call('atlas_icon_position');W(0xad,{SY});cmp(224);R(0xb0,'zoom_density_next');W(0xad,{VISIBLE});E(0x1a);sta({VISIBLE});cmp(8);R(0x90,'zoom_density_next');reg({COMPACT},1);E(0x60);L('zoom_density_next');W(0xad,{LOOP});E(0x1a);sta({LOOP});R(0x80,'zoom_density_loop');L('zoom_density_done');E(0x60)
    L('zoom_icon_tile');st(TMP);W(0xad,{ZOOM});R(0xf0,'zoom_small_tile');W(0xad,{COMPACT});R(0xd0,'zoom_small_tile');ld(TMP);E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'zoom_icon_ids');E(0x60);L('zoom_small_tile');ld(TMP);E(0x0a,0x60)
    L('zoom_adjust_icon');W(0xad,{ZOOM});R(0xd0,'zoom_icon_active');E(0x60);L('zoom_icon_active');E(0xc2,0x20);W(0xad,{ZX});W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,32);sta({ZTMP});W(0xad,{SX});W(0x29,255);E(0x0a,0x38);W(0xed,{ZTMP});W(0xc9,32);R(0x90,'zoom_hide_icon');W(0xc9,193);R(0xb0,'zoom_hide_icon');E(0xe2,0x20);sta({SX});E(0xc2,0x20);W(0xad,{ZY});W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,56);sta({ZTMP});W(0xad,{SY});W(0x29,255);E(0x0a,0x38);W(0xed,{ZTMP});W(0xc9,56);R(0x90,'zoom_hide_icon');W(0xc9,121);R(0xb0,'zoom_hide_icon');E(0xe2,0x20);sta({SY});W(0xad,{COMPACT});R(0xf0,'zoom_icon_done');W(0xad,{SX});E(0x18,0x69,8);sta({SX});W(0xad,{SY});E(0x18,0x69,8);sta({SY});L('zoom_icon_done');E(0x60);L('zoom_hide_icon');E(0xe2,0x20);reg({SX},0);reg({SY},224);E(0x60)
    L('zoom_pan');ld(EH);E(0x29,15);R(0xd0,'zoom_pan_direction');ld(EH);E(0x29,32);R(0xf0,'zoom_pan_idle');call('zoom_follow');jmp('atlas_cursor');L('zoom_pan_direction');cmp(1);R(0xd0,'zoom_pan_left');W(0xad,{ZX});cmp(12);R(0xb0,'zoom_pan_idle');E(0x1a);sta({ZX});R(0x80,'zoom_pan_draw');L('zoom_pan_left');cmp(2);R(0xd0,'zoom_pan_down');W(0xad,{ZX});R(0xf0,'zoom_pan_idle');E(0x3a);sta({ZX});R(0x80,'zoom_pan_draw');L('zoom_pan_down');cmp(4);R(0xd0,'zoom_pan_up');W(0xad,{ZY});cmp(6);R(0xb0,'zoom_pan_idle');E(0x1a);sta({ZY});R(0x80,'zoom_pan_draw');L('zoom_pan_up');cmp(8);R(0xd0,'zoom_pan_idle');W(0xad,{ZY});R(0xf0,'zoom_pan_idle');E(0x3a);sta({ZY});L('zoom_pan_draw');reg(0x2100,128);call('zoom_render');call('atlas_icons');call('atlas_cursor');jmp('unblank');L('zoom_pan_idle');E(0x60)
    L('zoom_render');reg({ZROW},0);E(0xc2,0x20);W(0xa9,0x2800);sta({DST});E(0xe2,0x20)
    L('zoom_seed_row');W(0xad,{TOWN});E(0x0a,0x0a);sta({ZIDX});E(0x0a,0x18);W(0x6d,{ZIDX});E(0x18);W(0x6d,{ZY});E(0x18);W(0x6d,{ZROW});sta({ZIDX});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'zoom_banks');sta(0x4304);W(0xad,{ZX});E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a);sta({ZTMP});W(0xad,{ZIDX});W(0x29,255);E(0x0a,0xaa);W(0xbd,'zoom_ptrs');E(0x18);W(0x6d,{ZTMP});sta(0x4302);W(0xad,{DST});sta(0x2116);W(0xa9,1536);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);E(0xc2,0x20);W(0xad,{DST});E(0x18);W(0x69,768);sta({DST});E(0xe2,0x20);W(0xad,{ZROW});E(0x1a);sta({ZROW});cmp(6);R(0xf0,'zoom_seed_done');jmp('zoom_seed_row');L('zoom_seed_done');reg(0x4304,0);jmp('atlas_delta')
    L('zoom_delta');reg({ZROW},0);E(0xc2,0x20);W(0xa9,0x2800);sta({DST});E(0xe2,0x20)
    L('zoom_delta_row');W(0xad,{ZY});E(0x18);W(0x6d,{ZROW});E(0xc2,0x20);W(0x29,255);E(0x0a,0xaa);W(0xbd,'zoom_record_rows');sta({ZRP});W(0xad,{ZX});W(0x29,255);E(0x0a);sta({ZTMP});E(0x0a,0x0a,0x0a,0x38);W(0xed,{ZTMP});E(0x18);W(0x6d,{ZRP});sta({PTR});E(0xe2,0x20);reg({ZCOL},0)
    L('zoom_delta_col');call('atlas_gather_tile');W(0xad,{DIRTY});R(0xf0,'zoom_delta_next');call('atlas_compose');call('zoom_write_tile');L('zoom_delta_next');E(0xc2,0x20);W(0xad,{DST});E(0x18);W(0x69,64);sta({DST});E(0xe2,0x20);W(0xad,{ZCOL});E(0x1a);sta({ZCOL});cmp(12);R(0xd0,'zoom_delta_col');W(0xad,{ZROW});E(0x1a);sta({ZROW});cmp(6);R(0xd0,'zoom_delta_row');E(0x60)
    L('zoom_write_tile');E(0xc2,0x20);W(0xad,{DST});sta(0x2116);E(0xe2,0x20)
'''
 for y in (0,8):
  for side in ('left','right'):
   for plane in (0,16):q+=f"    W(0xa0,{y+plane});call('zoom_{side}_rows')\n"
 q+='    E(0x60)\n'
 for side,addr0 in [('left',a.LEFT),('right',a.RIGHT)]:
  q+=f'''    L('zoom_{side}_rows');reg({ZN},4);L('zoom_{side}_loop');W(0xb9,{BUF});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);a.long(0xbf,{BANK*65536+addr0});sta({ZTMP});sta(0x2118);E(0xc8);W(0xb9,{BUF});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);a.long(0xbf,{BANK*65536+addr0});sta({ZTMP+1});sta(0x2119);W(0xad,{ZTMP});sta(0x2118);W(0xad,{ZTMP+1});sta(0x2119);E(0xc8);W(0xad,{ZN});E(0x3a);sta({ZN});R(0xd0,'zoom_{side}_loop');E(0x60)
'''
 q+=f'''    L('zoom_icon_ids');a.b.extend(bytes({tuple(a.icon_tile(i) for i in range(7))!r}))
    L('zoom_banks');a.b.extend(bytes({tuple(40+i//4 for i in range(60))!r}))
    L('zoom_ptrs');a.b.extend(struct.pack('<60H',*{tuple(0xd000+i%4*3072 for i in range(60))!r}))
    L('zoom_record_rows');a.b.extend(struct.pack('<12H',*{tuple(i*24*14 for i in range(12))!r}))
'''
 rep("    L('irq');E(0x40)",q+"    L('irq');E(0x40)")
 return s

def build(enhanced):
 cls=m.Enhanced if enhanced else m.Stock;old=m.transform;cls.build.cache_clear();m.transform=lambda s,e=False:transform(old(s,e),e)
 try:r,l=cls.build()
 finally:m.transform=old;cls.build.cache_clear()
 def put(b,addr,d):
  p=b*32768+addr-0x8000;assert addr+len(d)<=0x10000 and not any(r[p:p+len(d)]),(b,hex(addr),len(d));r[p:p+len(d)]=d
 put(BANK,a.MAP,a.mapdata());put(BANK,a.OVERVIEW,a.mapdata(False));put(BANK,a.LEFT,bytes(a.double(i,0) for i in range(256)));put(BANK,a.RIGHT,bytes(a.double(i,1) for i in range(256)));put(BANK,a.FOCUSX,bytes(a.focus_x(i) for i in range(256)));put(BANK,a.FOCUSY,bytes(a.focus_y(i) for i in range(256)));put(BANK,a.ICONS,a.icons())
 for k,seed in enumerate(a.zoom_seeds()):
  for j in range(3):
   assert len(m.m31.ROOMS[k*3+j])<=0x5000
   put(40+k*3+j,0xd000,seed[j*12288:(j+1)*12288])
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
 for n,b in [('stock',Stock),('sa1',Enhanced)]:
  r,l=b.build();Path('bore1-m35-'+n+'.sfc').write_bytes(r);print(n,len(r),hashlib.sha256(r).hexdigest(),hex(0xffc0-l['chapter_limits']-8),flush=True)
