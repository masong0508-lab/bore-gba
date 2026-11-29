#!/usr/bin/env python3
"""M27: fixed-geometry tables, exact depth cache, additional home décor.
SA-1 worker is overlapped with contextual hint work instead of spinning first.
No changes to any source audio, actor artwork, or stock scene layout.
"""
import functools,hashlib,struct,sys,json
from pathlib import Path
import build_milestone25 as stock,build_milestone26_sa1 as sa
from fixture_art import FIXTURES
from town_art import TOWN_OBJECTS
from build_prototype import tile
from m27_decor import NAMES,BANKS,assets
ROOT=Path(__file__).resolve().parent
STATIC_BANK=19;STATIC_ADDR=STATIC_BANK*0x10000+0x8000

def project(v,x,y):
    return ((102+6*(x-y),18+3*(x+y)),(32-6*(x+y),102+3*(x-y)),(120-6*(x-y),195-3*(x+y)),(190+6*(x+y),111-3*(x-y)))[v]

def records():
    out=bytearray()
    for scene in (0,1):
        for v in range(4):
            rec=bytearray();keys=bytearray()
            objs=tuple((x,y,(t+v*stride)&255,size,attr) for (_,x,y,t,size,stride),attr in zip(FIXTURES,(54,58,56,50))) if scene==0 else tuple((x,y,t,size,50) for _,x,y,t,size in TOWN_OBJECTS)
            for x,y,t,size,attr in objs:
                sx,sy=project(v,x,y);keys.append(sy&255);large=size==32
                rec.extend(((sx-8*large)&255,(sy-16*large)&255,t,attr,large))
            out.extend((rec+keys).ljust(64,b'\0'))
    return bytes(out)

def transform(s,enhanced=False):
    def rep(old,new):
        nonlocal s
        assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
    rep("b'BORE 1 SA1 M26'" if enhanced else "b'BORE 1 ISO M25'", "b'BORE 1 SA1 M27'" if enhanced else "b'BORE 1 ISO M27'")
    # Cache state and selected theme in the WRAM low mirror; not aliased with
    # previous M24-26 audio, cache, or SA-1 registers. Save uses spare bytes 57-59.
    rep('reg(0x0104,0)','reg(0x0104,0);reg(0x0106,0);reg(0x0107,0)')
    rep("L('draw_scene');E(0x64,217,0x64,224);", "L('draw_scene');reg(0x0107,0);E(0x64,217,0x64,224);")
    # Static home fixtures and town objects use exactly the prior 5-byte records.
    def load_static(scene):
        start,n,key=(160,20,193) if scene==0 else (150,30,191)
        p=STATIC_ADDR+scene*256
        code="    ld(98);E(0xc2,0x20);W(0x29,3);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0xaa)\n"
        for i in range(0,n,2):code+=f"    a.long(0xbf,{p+i});st({start+i})\n"
        for i in range(0,n//5,2):code+=f"    a.long(0xbf,{p+n+i});st({key+i})\n"
        return code+"    E(0xe2,0x20)\n"
    a=s.index("    setdp(99,6);setdp(100,9);call('iso_project');ld(104);st(193)");z=s.index("    L('queue_sort');",a)
    s=s[:a]+load_static(0)+s[z:]
    a=s.index("    setdp(99,6);setdp(100,9);call('iso_project');ld(104);st(191)");z=s.index("    jmp('queue_sort')",a)
    s=s[:a]+load_static(1)+s[z:]
    # Order depends only on the seven byte depth keys, not art, X or attributes.
    # Retain the exact original network and its tie order on cache misses.
    rep("L('queue_sort');", "L('queue_sort');call('depth_cached');R(0x90,'queue_compute');"+("call('hint_refresh');" if enhanced else "")+"jmp('queue_after_sort');L('queue_compute');")
    if not enhanced:rep("L('queue_order15')\n    E(0x64,214,0x64,215)","L('queue_order15');L('queue_after_sort')\n    E(0x64,214,0x64,215)")
    # Enhanced worker can sort independently during actual contextual HUD work.
    if enhanced:
        rep("L('sprite');call('hint_refresh');", "L('sprite');")
        rep("L('iso_both');ld(ENX)","L('iso_both');call('hint_refresh');ld(ENX)")
        rep("L('sa1_unavailable');E(0x18,0x60)","L('sa1_unavailable');call('hint_refresh');E(0x18,0x60)")
        rep("reg(0x3401,1);W(0xa2,512)","reg(0x3401,1);call('hint_refresh');W(0xa2,512)")
    code="""    L('depth_cached');W(0xad,0x0107);R(0xf0,'depth_miss');E(0xc2,0x20)
    W(0xad,0x0108);E(0xc5,190);R(0xd0,'depth_miss16');W(0xad,0x010a);E(0xc5,192);R(0xd0,'depth_miss16');W(0xad,0x010c);E(0xc5,194);R(0xd0,'depth_miss16');E(0xe2,0x20);W(0xad,0x010e);E(0xc5,196);R(0xd0,'depth_miss');E(0x38,0x60)
    L('depth_miss16');E(0xe2,0x20);L('depth_miss');reg(0x0107,1);E(0xc2,0x20);ld(190);sta(0x0108);ld(192);sta(0x010a);ld(194);sta(0x010c);E(0xe2,0x20);ld(196);sta(0x010e);E(0x18,0x60)
"""
    # Theme-specific resident map/tiles: same exact geometry/OBJ layers,
    # same 4bpp palettes, and independent cache keys 7..9 (scene keys are 0..5).
    rep("L('iso_upload');W(0xad,0x0100)", "L('iso_upload');ld(SCENE);R(0xd0,'iso_original');W(0xad,0x0106);R(0xf0,'iso_original');jmp('decor_upload');L('iso_original');W(0xad,0x0100)")
    data,addrs,lens,dest=assets()
    code+="""    L('decor_upload');W(0xad,0x0106);E(0x18,0x69,6);st(TMP);W(0xad,0x0100);E(0xc5,TMP);R(0xf0,'decor_same');ld(TMP);sta(0x0100);reg(0x0101,0);L('decor_same');W(0xad,0x0106);E(0x18,0x69,15);sta(0x4304);call('decor_index')
    addr(7*32);E(0xc2,0x20);W(0xbd,'decor_addresses');sta(0x4302);W(0xa9,960);sta(0x4305);E(0xe2,0x20);reg(0x420b,1)
    ld(98);E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'iso_cache_bits');st(TMP);W(0xad,0x0101);E(0x25,TMP);R(0xd0,'decor_hit');W(0xad,0x0101);E(0x18,0x65,TMP);sta(0x0101)
    call('decor_index');E(0xc2,0x20);W(0xbd,'decor_dest');sta(0x2116);W(0xbd,'decor_addresses');E(0x18);W(0x69,960);sta(0x4302);W(0xbd,'decor_lengths');sta(0x4305);E(0xe2,0x20);reg(0x420b,1);L('decor_hit');reg(0x4304,0);E(0x60)
    L('decor_index');W(0xad,0x0106);E(0x38,0xe9,1,0x0a,0x0a,0x18,0x65,98,0xc2,0x20);W(0x29,255);E(0x0a,0xaa,0xe2,0x20,0x60)
    L('decor_next');ld(SCENE);R(0xf0,'decor_change');imm(2);jmp('menu_notice');L('decor_change');W(0xad,0x0106);E(0x1a,0x29,3);sta(0x0106);call('menu_edit');jmp('menu_updated')
    L('decor_menu');addr(529);reg(0x4304,19);W(0xad,0x0106);E(0xc2,0x20);W(0x29,3);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,0x8200);sta(0x4302);W(0xa9,28);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);E(0x60)
    L('save_decor');imm(0);a.long(0x9f,base+57);W(0xad,0x0106);a.long(0x9f,base+58);E(0x49,0x6d);a.long(0x9f,base+59);imm(0xe7);a.long(0x9f,base+57);E(0x60)
    L('load_decor');a.long(0xbf,base+57);cmp(0xe7);R(0xd0,'decor_load_done');a.long(0xbf,base+58);cmp(4);R(0xb0,'decor_load_done');st(TMP);E(0x49,0x6d);st(SUM);a.long(0xbf,base+59);E(0xc5,SUM);R(0xd0,'decor_load_done');ld(TMP);sta(0x0106);L('decor_load_done');E(0x60)
"""
    code+=f"    L('decor_addresses');a.b.extend(struct.pack('<12H',*{addrs!r}));L('decor_lengths');a.b.extend(struct.pack('<12H',*{lens!r}));L('decor_dest');a.b.extend(struct.pack('<12H',*{dest!r}))\n"
    rep("L('menu_edit');addr(529)","L('menu_edit');ld(SCENE);R(0xd0,'menu_edit_away');jmp('decor_menu');L('menu_edit_away');addr(529)")
    rep("ld(255);cmp(6);R(0xd0,'menu_no_preview');call('voice_preview')","ld(255);cmp(7);R(0xd0,'decor_not_row');jmp('decor_next');L('decor_not_row');cmp(6);R(0xd0,'menu_no_preview');call('voice_preview')")
    rep("call('save_look');imm(0xb4)","call('save_look');call('save_decor');imm(0xb4)")
    rep("call('load_look');E(0x38,0x60)","call('load_look');call('load_decor');E(0x38,0x60)")
    rep("    L('irq');E(0x40)",code+"    L('irq');E(0x40)")
    return s

def install_assets(rom):
    for bank,data in zip(BANKS,assets()[0]):
        p=bank*0x8000;assert not any(rom[p:p+len(data)]);rom[p:p+len(data)]=data
    p=STATIC_BANK*0x8000
    data=records()+b''.join(struct.pack('<16H',*(tile(c) for c in n.ljust(16))) for n in NAMES)
    assert len(records())==512 and not any(rom[p:p+len(data)]);rom[p:p+len(data)]=data
    # Visible help at row 19, without altering existing menu rows.
    p=15*0x8000+0xe600-0x8000+(19*32+2)*2
    rom[p:p+58]=struct.pack('<29H',*(tile(c) for c in 'FURNITURE ROW X: ROOM STYLE'.ljust(29)))
    struct.pack_into('<HH',rom,0x7fdc,0xffff,0);cs=sum(rom)&65535;struct.pack_into('<HH',rom,0x7fdc,cs^65535,cs);assert sum(rom)&65535==cs

class Stock:
    @staticmethod
    @functools.lru_cache(maxsize=1)
    def build():
        old=stock.transform;stock.transform=lambda s:transform(old(s));stock.build.cache_clear()
        try:rom,l=stock.build()
        finally:stock.transform=old;stock.build.cache_clear()
        install_assets(rom);return rom,l
class Enhanced:
    @staticmethod
    @functools.lru_cache(maxsize=1)
    def build():
        old=sa.transform;sa.transform=lambda s:transform(old(s),True);sa.build.cache_clear()
        try:rom,l=sa.build()
        finally:sa.transform=old;sa.build.cache_clear()
        install_assets(rom);return rom,l

if __name__=='__main__':
    for cls,name in ((Stock,'Stock'),(Enhanced,'SA1')):
        rom,l=cls.build();out=Path(f'bore1-m27-{name.lower()}.sfc');out.write_bytes(rom);print(json.dumps(dict(target=name,bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),bank0_free=0xffc0-l['chapter_limits']-8,decor_bytes=sum(map(len,assets()[0])),static_table_bytes=len(records())),indent=2))
