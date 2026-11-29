#!/usr/bin/env python3
"""M34 live neighborhood travel map, ROM-baked starter tiles + exact dirty fragments.
Stock and SA-1 use identical S-CPU rendering, no changes to audio or save format.
"""
import functools,hashlib,struct
from pathlib import Path
import build_milestone33 as m33
import m34_atlas_art as art
m31=m33.m31;FLOW,SEL,ART,TOWN,HOME,LAND,LOTS,COUNT=m33.FLOW,m33.SEL,m33.ART,m33.TOWN,m33.HOME,m33.LAND,m33.LOTS,m33.COUNT
PANELBANK=29;FRAGBANK=28;PANEL=0x8000;ARTADDR=0x8800;RECORDS=0xa000;ICONS=0xb000;PALETTE=0xb400;NAMES=0xb440
BASE=0x1000;VOID=0x300;CODES=0xb10;BUF=0xb20;PTR=0x14c;DST=0x14e;DIRTY=0x150;ANY=0x151;LOOP=0x152;SAV=0x153;SX=0x154;SY=0x155;CX2=0x156;CY2=0x157;PATCHES=0x158
MAP,GRAPH=art.panel();assert len(GRAPH)<=0x1800

# Unrolled fragment composition skips words that are always zero. Because
# ownership of each pixel is disjoint, XOR = OR, independent of order.
def fragment_code():
 q=''
 for i in range(7):
  q+=f'    W(0xad,{CODES+i});E(0xc2,0x20);W(0x29,127);E(0x0a,0x0a,0x0a,0x0a,0x0a,0xaa)\n'
  for j in range(0,32,2):
   if not any(art.fragment(i,k)[j:j+2]!=b'\0\0' for k in range(128)):continue
   q+=f'    a.long(0xbf,{FRAGBANK*65536+0x8000+i*4096+j});W(0x4d,{BUF+j});sta({BUF+j})\n'
  q+='    E(0xe2,0x20)\n'
 return q

def transform(s,e=False):
 def rep(a,b):
  nonlocal s
  assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
 rep("b'BORE 1 SA1 M33'" if e else "b'BORE 1 ISO M33'", "b'BORE 1 SA1 M34'" if e else "b'BORE 1 ISO M34'")
 rep("L('flow_show');cmp(13);",f"L('flow_show');sta({SAV});call('atlas_cleanup');W(0xad,{SAV});cmp(13);")
 rep(f"L('newflow_show');sta({FLOW});",f"L('newflow_show');cmp(14);R(0xd0,'atlas_other_page');jmp('atlas_live_show');L('atlas_other_page');sta({FLOW});")
 rep(f"L('flow_resume');reg({FLOW},0);",f"L('flow_resume');call('atlas_cleanup');reg({FLOW},0);")
 rep(f"L('land_show');reg({FLOW},17);reg({m33.CX},0);reg({m33.CY},0);reg({m33.BRUSH},0);",f"L('land_show');call('atlas_cleanup');reg({FLOW},17);reg({m33.CX},0);reg({m33.CY},0);reg({m33.BRUSH},0);")
 rep(f"L('atlas_label');W(0xad,{TOWN});",f"L('atlas_label');call('atlas_cursor');W(0xad,{TOWN});")
 # Fixed palette #4 for map, #7 for atlas-only OBJ. The actor palette is
 # restored by existing flow_resume/light_tick. Atlas icons occupy the second
 # OBJ name page (0x7000) so the room's 0x6000 art remains untouched.
 q=f'''    L('atlas_live_show');reg({FLOW},14);W(0xad,{HOME});sta({SEL});reg(0x2100,128);reg(0x212c,1);reg({ART},0);reg(0x0100,255);reg(0x0101,0)
    reg(0x4304,{PANELBANK});addr(0);E(0xc2,0x20);W(0xa9,{PANEL});sta(0x4302);W(0xa9,{len(MAP)});sta(0x4305);E(0xe2,0x20);reg(0x420b,1)
    addr({0x2800+art.N*16});E(0xc2,0x20);W(0xa9,{ARTADDR});sta(0x4302);W(0xa9,{len(GRAPH)});sta(0x4305);E(0xe2,0x20);reg(0x420b,1)
    addr(0x7000);E(0xc2,0x20);W(0xa9,{ICONS});sta(0x4302);W(0xa9,{len(art.icons())});sta(0x4305);E(0xe2,0x20);reg(0x420b,1)
    reg(0x2121,64);W(0xa2,0);L('atlas_pal_bg');a.long(0xbf,{PANELBANK*65536+PALETTE});sta(0x2122);E(0xe8);W(0xe0,32);R(0xd0,'atlas_pal_bg');reg(0x2121,240);W(0xa2,0);L('atlas_pal_obj');a.long(0xbf,{PANELBANK*65536+PALETTE});sta(0x2122);E(0xe8);W(0xe0,32);R(0xd0,'atlas_pal_obj')
    addr(5*32+6);W(0xad,{TOWN});E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,{NAMES});sta(0x4302);W(0xa9,32);sta(0x4305);E(0xe2,0x20);reg(0x420b,1)
    W(0xad,{TOWN});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'atlas_seed_banks');sta(0x4304);W(0xad,{TOWN});E(0xc2,0x20);W(0x29,255);E(0x0a,0xaa);W(0xbd,'atlas_seed_ptrs');sta({PTR})
    W(0xa9,0x2800);sta({DST});E(0xe2,0x20)
'''
 for i in range(3):
  q+=f'''    E(0xc2,0x20);W(0xad,{DST});sta(0x2116);W(0xad,{PTR});sta(0x4302);W(0xa9,3072);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);E(0xc2,0x20);W(0xad,{PTR});E(0x18);W(0x69,3072);sta({PTR});W(0xad,{DST});E(0x18);W(0x69,1536);sta({DST});E(0xe2,0x20)
'''
 q+=f'''    reg(0x4304,0);call('atlas_delta');call('atlas_icons');reg(0x212c,17);call('atlas_label');jmp('unblank')
    L('atlas_delta');reg({ANY},0);reg({LAND+VOID},112);reg({BASE+VOID},112);E(0xc2,0x20);W(0x9c,{PATCHES});W(0xad,{TOWN});W(0x29,255);E(0x0a,0xaa);W(0xbd,'land_seed_offsets');E(0xaa,0xe2,0x20);W(0xa0,0)
    L('atlas_compare');a.long(0xbf,{63*65536+m33.a33.DATA_ADDR});W(0x99,{BASE});W(0xd9,{LAND});R(0xf0,'atlas_same_cell');reg({ANY},1);L('atlas_same_cell');E(0xe8,0xc8);W(0xc0,576);R(0xd0,'atlas_compare');W(0xad,{ANY});R(0xd0,'atlas_scan_init');E(0x60)
    L('atlas_scan_init');E(0xc2,0x20);W(0x9c,{PTR});W(0xa9,0x2800);sta({DST});E(0xe2,0x20)
    L('atlas_scan');reg({DIRTY},0);W(0xa0,0)
    L('atlas_gather');E(0xc2,0x20);W(0xad,{PTR});E(0xaa);a.long(0xbf,{PANELBANK*65536+RECORDS});E(0xaa);W(0xad,{PTR});E(0x1a,0x1a);sta({PTR});E(0xe2,0x20);W(0xbd,{LAND});W(0x99,{CODES});W(0xdd,{BASE});R(0xf0,'atlas_frag_same');reg({DIRTY},1);L('atlas_frag_same');E(0xc8);W(0xc0,7);R(0xd0,'atlas_gather');W(0xad,{DIRTY});R(0xf0,'atlas_skip_tile');call('atlas_patch');L('atlas_skip_tile');E(0xc2,0x20);W(0xad,{DST});E(0x18);W(0x69,16);sta({DST});W(0xc9,{0x2800+art.N*16});E(0xe2,0x20);R(0xf0,'atlas_delta_done');jmp('atlas_scan');L('atlas_delta_done');E(0x60)
    L('atlas_patch');E(0xc2,0x20);W(0xad,{PATCHES});E(0x1a);sta({PATCHES});W(0xa2,0);W(0xa9,0);L('atlas_clear_frag');W(0x9d,{BUF});E(0xe8,0xe8);W(0xe0,32);R(0xd0,'atlas_clear_frag');E(0xe2,0x20)
'''+fragment_code()+f'''    E(0xc2,0x20);W(0xad,{DST});sta(0x2116);W(0xa2,0);L('atlas_write_frag');W(0xbd,{BUF});sta(0x2118);E(0xe8,0xe8);W(0xe0,32);R(0xd0,'atlas_write_frag');E(0xe2,0x20,0x60)
    L('atlas_icons');reg(0x2102,2);reg(0x2103,0);reg({LOOP},0);L('atlas_icon_loop');W(0xad,{LOOP});st(TMP);W(0xad,{COUNT});E(0xc5,TMP);R(0xf0,'atlas_icons_end');ld(TMP);call('atlas_icon_position');W(0xad,{SX});sta(0x2104);W(0xad,{SY});sta(0x2104);W(0xbd,{LOTS+4});E(0x0a);sta(0x2104);reg(0x2104,0x3f);W(0xad,{LOOP});E(0x1a);sta({LOOP});R(0x80,'atlas_icon_loop');L('atlas_icons_end');reg(0x2102,0);reg(0x2103,1);W(0xa2,5);L('atlas_icon_sizes');reg(0x2104,0);E(0xca);R(0xd0,'atlas_icon_sizes');E(0x60)
    L('atlas_icon_position');E(0xc2,0x20);W(0x29,15);E(0x0a,0x0a,0x0a,0xaa,0xe2,0x20);W(0xbd,{LOTS});E(0x0a,0x18);W(0x7d,{LOTS+2});sta({CX2});W(0xbd,{LOTS+1});E(0x0a,0x18);W(0x7d,{LOTS+3});sta({CY2});W(0xad,{CX2});E(0x38);W(0xed,{CY2});E(0x0a,0x18,0x69,120);sta({SX});W(0xad,{CX2});E(0x18);W(0x6d,{CY2});E(0x18,0x69,46);sta({SY});E(0x60)
    L('atlas_cursor');W(0xad,{SEL});call('atlas_icon_position');reg(0x2102,0);reg(0x2103,0);W(0xad,{SX});sta(0x2104);W(0xad,{SY});sta(0x2104);reg(0x2104,12);reg(0x2104,0x3f);E(0x60)
    L('atlas_cleanup');W(0xad,{FLOW});cmp(14);R(0xf0,'atlas_hide_active');E(0x60);L('atlas_hide_active');reg(0x2100,128);reg(0x212c,1);reg(0x2102,0);reg(0x2103,0);W(0xa2,17);L('atlas_hide_loop');reg(0x2104,0);reg(0x2104,240);reg(0x2104,0);reg(0x2104,0);E(0xca);R(0xd0,'atlas_hide_loop');E(0x60)
    L('atlas_seed_banks');a.b.extend(bytes((5,5,5,8,8)));L('atlas_seed_ptrs');a.b.extend(struct.pack('<5H',0x8000,0xa400,0xc800,0x8000,0xa400))
'''
 rep("    L('irq');E(0x40)",q+"    L('irq');E(0x40)")
 return s

def build(enhanced):
 cls=m33.Enhanced if enhanced else m33.Stock;old=m33.transform;cls.build.cache_clear();m33.transform=lambda s,e=False:transform(old(s,e),e)
 try:r,l=cls.build()
 finally:m33.transform=old;cls.build.cache_clear()
 def put(b,addr,d):
  p=b*32768+addr-0x8000;assert not any(r[p:p+len(d)]),(b,hex(addr),len(d));r[p:p+len(d)]=d
 put(FRAGBANK,0x8000,art.lookup());put(PANELBANK,PANEL,MAP);put(PANELBANK,ARTADDR,GRAPH);put(PANELBANK,RECORDS,struct.pack('<%dH'%(art.N*7),*(k for rec in art.RECORDS for k in rec)));put(PANELBANK,ICONS,art.icons());put(PANELBANK,PALETTE,struct.pack('<16H',*art.PAL));put(PANELBANK,NAMES,b''.join(m33.a33.words(x,16) for x in m31.world.TOWNS))
 for i in range(5):put(5 if i<3 else 8,0x8000+(i if i<3 else i-3)*9216,art.raster(m33.a33.starter(i)[:576]))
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
  r,l=b.build();Path('bore1-m34-'+n+'.sfc').write_bytes(r);print(n,len(r),hashlib.sha256(r).hexdigest(),hex(0xffc0-l['chapter_limits']-8),flush=True)
