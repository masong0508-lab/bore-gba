#!/usr/bin/env python3
"""M21: cross-bank mission text, selective numeric HUD and three town services."""
import functools,hashlib,json,struct,sys
from pathlib import Path
import build_milestone20 as m20,build_milestone18 as m18
from m21_art import banks,SERVICES

ROOT=Path(__file__).resolve().parent

def transform(s):
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
    rep("b'BORE 1 ISO M20'","b'BORE 1 ISO M21'")
    # Bank 14, $E000..$EEBF is beyond the arena geometry. All text DMA
    # explicitly selects bank 14 and resets the bank to zero before return.
    a=s.index("    L('mission_titles16');");z=s.index('\n',a)
    line=s[a:z];prefix="    L('mission_titles16');a.b.extend("
    assert line.startswith(prefix) and line.endswith(')')
    s=s[:a]+"    a.labels['mission_titles16']=0xe000;title_payload="+line[len(prefix):-1]+s[z:]
    rep("    rom[0x7fc0:0x7fd5]", "    assert len(title_payload)==59*64\n    rom[14*0x8000+0x6000:14*0x8000+0x6000+len(title_payload)]=title_payload\n    rom[0x7fc0:0x7fd5]")
    rep("st(242);E(0xc2,0x20)","st(242);reg(0x4304,14);ld(242);E(0xc2,0x20)")
    rep("reg(0x420b,1);L('title_cached')","reg(0x420b,1);reg(0x4304,0);L('title_cached')")
    # M19's remaining unconditional numeric and clock updates become dirty keys.
    rep('for p in range(243):E(0x64,p)','for p in range(255):E(0x64,p)')
    rep('for key in range(234,243):setdp(key,255)','for key in range(234,255):setdp(key,255)')
    rep("    ascii_at(FAMILY,5*32+5);num_at(DAY,5*32+12);num_at(CASH,5*32+23)","    for key,p,where,is_num in ((243,FAMILY,5*32+5,False),(244,DAY,5*32+12,True),(245,CASH,5*32+23,True)):\n        ld(p);E(0xc5,key);R(0xf0,'numeric_cached'+str(key));st(key);(num_at if is_num else ascii_at)(p,where);L('numeric_cached'+str(key))")
    rep("    addr(1*32+25);ld(72);", "    ld(72);")
    rep("L('audio_ind');sta(0x2118);W(0x9c,0x2119);ld(TRACK);E(0x18,0x69,tile('0'));sta(0x2118);W(0x9c,0x2119)","L('audio_ind');E(0xc5,246);R(0xf0,'audio_ind_cached');st(246);addr(1*32+25);ld(246);sta(0x2118);W(0x9c,0x2119);L('audio_ind_cached');ld(TRACK);E(0xc5,247);R(0xf0,'audio_track_cached');st(247);addr(1*32+26);ld(TRACK);E(0x18,0x69,tile('0'));sta(0x2118);W(0x9c,0x2119);L('audio_track_cached')")
    rep("    addr(24*32+18);call('campaign_x');", "    ld(PACK);E(0xc5,248);R(0xd0,'campaign_numbers_changed');call('campaign_x');E(0xb5,PROG,0xc5,249);R(0xd0,'campaign_numbers_changed');E(0xb5,CHAP,0xc5,250);R(0xd0,'campaign_numbers_changed');jmp('campaign_numbers_cached');L('campaign_numbers_changed');ld(PACK);st(248);call('campaign_x');E(0xb5,PROG);st(249);E(0xb5,CHAP);st(250)\n    addr(24*32+18);call('campaign_x');")
    rep("    for p,where,label,count in [(None,32+1", "    L('campaign_numbers_cached')\n    for p,where,label,count in [(None,32+1")
    rep("L('life_clock_hud');E(0x64,94);addr(5*32+26);ld(88);", "L('life_clock_hud');E(0x64,94);ld(88);E(0xc5,251);R(0xf0,'clock_cached');st(251);addr(5*32+26);ld(88);")
    rep("    addr(23*32+25);ld(92);", "    L('clock_cached');ld(92);E(0xc5,252);R(0xf0,'clock_mode_cached');st(252);addr(23*32+25);ld(92);")
    rep("W(0xa9,14);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);E(0x60)\n    L('save_life_extension')", "W(0xa9,14);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);L('clock_mode_cached');E(0x60)\n    L('save_life_extension')")
    # All new services are optional; no credit_goal call; saturate need gains.
    rep("L('town_no_action');status(24);E(0x60)","L('town_no_action');jmp('town_services')")
    rep("'TABLE NEEDS FOOD')","'TABLE NEEDS FOOD','CAFE / FOOD AND REST','CAFE COSTS 2 JENES','LIBRARY / READ AND RELAX','FITNESS / FUN AND EXERCISE','TOO TIRED TO EXERCISE')")
    code="    L('town_services')\n"
    for i,(x,y,_,_) in enumerate(SERVICES):
        code+=f"    setdp(84,{x});setdp(85,{y});call('near_action');R(0xb0,'service_skip{i}');jmp('service{i}');L('service_skip{i}')\n"
    code+="    status(24);E(0x60)\n    L('service0');ld(CASH);cmp(2);R(0x90,'cafe_short');E(0x38,0xe9,2);st(CASH)\n"
    for p,g,t,k in [('FOOD',4,87,'cafe_food'),('REST',2,89,'cafe_rest')]:
        code+=f"    ld({p});E(0x18,0x69,{g});cmp(9);R(0x90,'{k}');imm(8);L('{k}');st({p});E(0x64,{t})\n"
    code+="    status(36);E(0x60);L('cafe_short');status(37);E(0x60)\n    L('service1');ld(FUN);E(0x18,0x69,4);cmp(9);R(0x90,'library_fun');imm(8);L('library_fun');st(FUN);E(0x64,91);status(38);E(0x60)\n    L('service2');ld(REST);cmp(3);R(0x90,'fitness_tired');E(0x38,0xe9,2);st(REST);ld(WASH);R(0xf0,'fitness_clean');E(0xc6,WASH);L('fitness_clean');setdp(FUN,8);E(0x64,91);status(39);E(0x60);L('fitness_tired');status(40);E(0x60)\n"
    rep("    L('irq');E(0x40)",code+"    L('irq');E(0x40)")
    code=''
    for i,(x,y,_,_) in enumerate(SERVICES):
        code+=f"    setdp(84,{x});setdp(85,{y});call('near_action');R(0xb0,'hint_service{i}');imm({16+i});jmp('hint_show');L('hint_service{i}')\n"
    rep("    imm(0);L('hint_show');",code+"    imm(0);L('hint_show');")
    rep("'X NEXT A OK B') for c in t.ljust(16)","'X NEXT A OK B','A: CAFE','A: LIBRARY','A: FITNESS') for c in t.ljust(16)")
    return s

@functools.lru_cache(maxsize=1)
def build():
    old=m20.transform;old_banks=m18.banks
    m20.transform=lambda s:transform(old(s));m18.banks=banks;m20.build.cache_clear()
    try:
        rom,l=m20.build()
        # M18's write of scene 5 must not collide with the relocated data.
        assert len(banks(3)[0][5])<=0x6000
        return rom,l
    finally:m20.transform=old;m18.banks=old_banks;m20.build.cache_clear()

if __name__=='__main__':
    rom,l=build();out=Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'bore1-m21.sfc');out.write_bytes(rom)
    print(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),code_end=hex(l['chapter_limits']+8),bank0_free=0x7fc0-(l['chapter_limits']+8-0x8000)),indent=2))
