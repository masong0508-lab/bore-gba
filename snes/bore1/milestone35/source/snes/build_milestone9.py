#!/usr/bin/env python3
"""M9: named mission arcs, human-readable progress, and calmer life pacing.
M8 audio banks, maps, input, objective rules and SRAM layout are preserved.
"""
import hashlib,json,sys
from pathlib import Path
import build_milestone7 as m7
import build_milestone8 as m8
from build_milestone4 import LIMITS
ROOT=Path(__file__).resolve().parent
# Draft titles for existing mission slots, not claims of newly scripted stories.
TITLES=(
 ('A NEW MORNING','THE DAILY GRIND','NEIGHBORHOOD DAYS','EARNING YOUR KEEP','TIME TO UNWIND','A PLACE OF YOUR OWN','TOWN CONNECTIONS','A BETTER ROUTINE','SMALL VICTORIES','A FRESH START','HOME AT LAST'),
 ('A NEW COMPANION','LITTLE PAW PRINTS','FEEDING TIME','A CLEAN NEST','PARK PLAYDATE','GROWING TOGETHER','FAMILY DUTIES','FOREVER HOME'),
 ('THE LOST TRAIL','A PRIMITIVE CAMP','GATHERING SUPPLIES','REST BY THE FIRE','FINDING SHELTER','THE LONG RETURN'),
 ('FIRST ENCOUNTER','HOLD THE STREET','THE LAST STAND','AFTER THE SIEGE'),
 ('FRONTIER PATROL','THE BROKEN LINE','DEFEND THE OUTPOST','BATTLE FOR THE HILL','TURNING THE TIDE','THE FINAL FRONT'),
 ('ENTER THE RING','THE CHALLENGER','RIVAL SHOWDOWN','THE TITLE MATCH'),
 ('BACK IN TOWN','OLD FRIENDS','A NEW ROUTINE','SECOND CHANCES','A QUIET AFTERNOON','MENDING FENCES','THE FAMILY TABLE','KEEPING THE PEACE','LIVING WITH LEGACY','A HARD DAYS WORK','SHARING THE LOAD','WALK DOWN MEMORY LN','A NEW CHAPTER','PASSING THE TORCH','THE LAST GOODBYE'),
 ('ON THE ROAD','A SHIFT IN FORTUNE','ONE MORE MILE','BACK TO THE START'))
FLAT=tuple(n for group in TITLES for n in group)+('ALL MISSIONS CLEARED',)
OFFSETS=tuple(sum(LIMITS[:i]) for i in range(len(LIMITS)))
assert tuple(map(len,TITLES))==LIMITS and len(set(FLAT))==59 and max(map(len,FLAT))<=20

def transform(s):
    def rep(old,new):
        nonlocal s
        assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
    rep("b'BORE 1 NATIVE M8'","b'BORE 1 NATIVE M9'")
    # Every four-second quantum increments a subclock. Needs fall every
    # three quanta; five needs intervals make one minute/day at NTSC 60Hz.
    rep("L('clock');E(0xe6,CLOCK);ld(CLOCK);cmp(240);R(0x90,'advance_done');E(0x64,CLOCK)","L('clock');E(0xe6,CLOCK);ld(CLOCK);cmp(240);R(0x90,'advance_done');E(0x64,CLOCK,0xe6,87);ld(87);cmp(3);R(0x90,'advance_done');E(0x64,87)")
    rep("E(0xe6,DAY);ld(DAY);cmp(100);R(0x90,'day_ok');setdp(DAY,1);L('day_ok');dirty();L('advance_done');E(0x60)","E(0xe6,88);ld(88);cmp(5);R(0x90,'day_ok');E(0x64,88,0xe6,DAY);ld(DAY);cmp(100);R(0x90,'day_ok');setdp(DAY,1);L('day_ok');dirty();L('advance_done');E(0x60)")
    # Display progress as current 1-based mission/chapter. The completed
    # state is capped at total, and explicitly named in the title row.
    rep("addr(25*32+9);ld(PACK);E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20,0xb5,PROG);call('number')","addr(25*32+9);call('campaign_x');E(0xb5,PROG);W(0xdd,'mission_limits');R(0xb0,'mission_number');E(0x1a);L('mission_number');call('number')")
    rep("addr(25*32+26);call('campaign_x');E(0xb5,CHAP);call('number')","addr(25*32+26);call('campaign_x');E(0xb5,PROG);W(0xdd,'mission_limits');R(0x90,'active_chapter_number');W(0xbd,'chapter_limits');R(0x80,'chapter_number');L('active_chapter_number');E(0xb5,CHAP,0x1a);L('chapter_number');call('number')")
    # One additional 40-byte DMA for the title. Row 6 col 22+ is the arena
    # HP label and number; do not touch it. 64-byte title stride.
    rep("    ld(SCENE);cmp(2);R(0x90,'hud_done')","    addr(6*32+1);call('mission_title_index');E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,'mission_titles16');sta(0x4302);W(0xa9,40);sta(0x4305);E(0xe2,0x20);reg(0x420b,1)\n    ld(SCENE);cmp(2);R(0x90,'hud_done')")
    rep("    L('irq');E(0x40)","    L('mission_title_index');call('campaign_x');E(0xb5,PROG);W(0xdd,'mission_limits');R(0x90,'active_mission_title');imm(58);E(0x60);L('active_mission_title');W(0xbd,'mission_title_offsets');E(0x18,0x75,PROG,0x60)\n    L('irq');E(0x40)")
    rep("    L('mission_limits');a.b.extend(bytes(MISSIONS))",f"    L('mission_title_offsets');a.b.extend(bytes({OFFSETS!r}))\n    L('mission_titles16');a.b.extend(b''.join(struct.pack('<H',tile(c)) for text in {FLAT!r} for c in text.ljust(32)))\n    L('mission_limits');a.b.extend(bytes(MISSIONS))")
    # In-town clinic: a convenient recovery station, not a shortcut to
    # completing a home-rest or wash objective. Clear feedback on no action.
    rep("'ARENA EXITED')","'ARENA EXITED','NO ACTION IN REACH','CLINIC / REST AND WASH REFILL','CLINIC COSTS 5 JENES','MOVE CLOSER TO THE RIVAL')")
    rep("    decorate(a,scene)","    decorate(a,scene)\n    if scene==1:\n        put(13,8,'CLINIC');a[10*32+15]=86")
    rep("    E(0x60)\n    L('town_use')","    status(24);E(0x60)\n    L('town_use')")
    rep("    E(0x60)\n    L('work');","    setdp(84,15);setdp(85,10);call('near_action');R(0xb0,'town_no_action');jmp('clinic');L('town_no_action');status(24);E(0x60)\n    L('clinic');ld(CASH);cmp(5);R(0x90,'clinic_short');E(0x38,0xe9,5);st(CASH);setdp(REST,8);setdp(WASH,8);status(25);E(0x60);L('clinic_short');status(26);E(0x60)\n    L('work');")
    rep("call('distance');cmp(3);R(0xb0,'strike_done');setdp(COOLDOWN,12)","call('distance');cmp(3);R(0x90,'strike_in_reach');status(27);E(0x60);L('strike_in_reach');setdp(COOLDOWN,12)")
    return s

def build():return m7.build(extra_transform=lambda s:transform(m8.transform(s)))
if __name__=='__main__':
    rom,labels=build();out=Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'bore1-m9.sfc');out.write_bytes(rom)
    print(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),mission_titles=len(FLAT)-1,needs_seconds_ntsc=12,day_seconds_ntsc=60,reset=hex(labels['reset'])),indent=2))
