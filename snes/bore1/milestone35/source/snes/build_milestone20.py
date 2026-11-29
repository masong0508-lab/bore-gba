#!/usr/bin/env python3
"""M20: direct GBA item art, 4 material palettes, table turns and solid fixtures."""
import functools,hashlib,json,struct,sys
from pathlib import Path
import build_milestone19 as m19
import build_milestone18 as m18
from gba_furniture_art import object_tiles,PHASES,LEGACY_PHASES,TABLE_IDS,art_stats
from build_milestone18 import town_tiles
ROOT=Path(__file__).resolve().parent

def transform(s):
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
    rep("b'BORE 1 ISO M19'","b'BORE 1 ISO M20'")
    # Home records only; the town reuses the same scratch addresses but not palettes.
    i=s.index("    L('live_home');");j=s.index("    L('move_accept');",i);home=s[i:j]
    for p,v in ((153,0x3c),(158,0x3c),(163,0x36),(168,0x3a),(173,0x38)):
        assert home.count(f'setdp({p},0x32)')==1;home=home.replace(f'setdp({p},0x32)',f'setdp({p},{v})')
    assert home.count('setdp(157,110)')==1
    home=home.replace('setdp(157,110)',"ld(98);E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'table_views');st(157)")
    s=s[:i]+home+s[j:]
    # Palette 3..6 are contiguous in CGRAM. Four 128-byte phase tables,
    # uploaded only when the existing clock phase changes (including boot).
    rep("R(0xd0,'light_material');E(0x60)","R(0xd0,'light_material');ld(222);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0xaa,0xe2,0x20);reg(0x2121,176);W(0xa0,128);L('light_furniture');W(0xbd,'furniture_light_palettes');sta(0x2122);E(0xe8,0x88);R(0xd0,'light_furniture');E(0x60)")
    rep("    L('iso_addresses');",f"    L('table_views');a.b.extend(bytes({TABLE_IDS!r}))\n    L('furniture_light_palettes');a.b.extend(struct.pack('<256H',*{tuple(c for phase in PHASES for c in phase)!r}))\n    L('iso_addresses');")
    rep("L('home_collision');ld(PX)","L('home_collision');call('home_fixed_block');R(0xb0,'blocked_move');ld(PX)")
    code="    L('home_fixed_block');ld(PX);cmp(6);R(0xd0,'home_bed_block');ld(PY);cmp(9);R(0xf0,'home_fixed_yes');cmp(18);R(0xf0,'home_fixed_yes');R(0x80,'home_fixed_no');L('home_bed_block');cmp(23);R(0xd0,'home_pet_block');ld(PY);cmp(9);R(0xf0,'home_fixed_yes');R(0x80,'home_fixed_no');L('home_pet_block');cmp(22);R(0xd0,'home_fixed_no');ld(PY);cmp(18);R(0xf0,'home_fixed_yes');L('home_fixed_no');E(0x18,0x60);L('home_fixed_yes');E(0x38,0x60)\n"
    rep("    L('irq');E(0x40)",code+"    L('irq');E(0x40)")
    return s

@functools.lru_cache(maxsize=1)
def build():
    old=(m19.transform,m18.object_tiles,m18.PHASE_PALETTES)
    m19.transform=lambda s:transform(old[0](s));m18.object_tiles=object_tiles;m18.PHASE_PALETTES=LEGACY_PHASES
    m19.build.cache_clear();m18.build.cache_clear()
    try:return m19.build()
    finally:
        m19.transform,m18.object_tiles,m18.PHASE_PALETTES=old;m19.build.cache_clear();m18.build.cache_clear()

if __name__=='__main__':
    rom,l=build();out=Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'bore1-m20.sfc');out.write_bytes(rom)
    print(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),code_end=hex(l['chapter_limits']+8),**art_stats()),indent=2))
