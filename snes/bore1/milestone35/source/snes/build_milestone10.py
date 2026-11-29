#!/usr/bin/env python3
"""M10: 12-minute day, separately paced needs, recovery grace periods.
No SRAM format changes; elapsed sub-day/need phases restart on load as in M9.
"""
import hashlib,json,sys
from pathlib import Path
import build_milestone7 as m7
import build_milestone8 as m8
import build_milestone9 as m9
ROOT=Path(__file__).resolve().parent
PERIODS=(('FOOD',87,30),('REST',89,45),('WASH',90,60),('FUN',91,24))
DAY_PERIOD=180

def transform(s):
    def rep(old,new):
        nonlocal s
        assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
    rep("b'BORE 1 NATIVE M9'","b'BORE 1 NATIVE M10'")
    start=s.index("    L('clock');E(0xe6,CLOCK)");end=s.index("    # Write all HUD fields",start)
    code="    L('clock');E(0xe6,CLOCK);ld(CLOCK);cmp(240);R(0xb0,'life_quantum');E(0x60);L('life_quantum');E(0x64,CLOCK)\n"
    for p,addr,period in PERIODS:
        code+=f"    E(0xe6,{addr});ld({addr});cmp({period});R(0x90,'life_{p}_done');E(0x64,{addr});ld({p});R(0xf0,'life_{p}_done');E(0xc6,{p});dirty();L('life_{p}_done')\n"
    code+=f"    E(0xe6,88);ld(88);cmp({DAY_PERIOD});R(0x90,'advance_done');E(0x64,88,0xe6,DAY);ld(DAY);cmp(100);R(0x90,'day_ok');setdp(DAY,1);L('day_ok');dirty();L('advance_done');E(0x60)\n"
    s=s[:start]+code+s[end:]
    # Home objects refill through a shared loop with p selected per station.
    rep("setdp(p,8);", "setdp(p,8);E(0x64,{4:87,5:89,6:90,7:91}[p]);")
    for p,addr,_ in PERIODS:
        # Explicit clinic, grocery and park recoveries. Initialization uses
        # a generic loop and already clears all 96 bytes, including phases.
        old=f'setdp({p},8);'
        s=s.replace(old,old+f'E(0x64,{addr});')
    return s

def build():return m7.build(extra_transform=lambda s:transform(m9.transform(m8.transform(s))))
if __name__=='__main__':
    rom,labels=build();out=Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'bore1-m10.sfc');out.write_bytes(rom)
    print(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),day_seconds_ntsc=DAY_PERIOD*4,need_seconds={p:q*4 for p,_,q in PERIODS}),indent=2))
