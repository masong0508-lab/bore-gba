#!/usr/bin/env python3
"""M6: campaign-specific rotating chapter goals, native DMA HUD text,
responsive controls, and atomic screen transitions. Keeps M5 SRAM/audio.
"""
import hashlib,json,sys
from pathlib import Path
import build_milestone5 as m5
import build_milestone4 as m4
ROOT=Path(__file__).resolve().parent
GOALS=('EAT AT THE FRIDGE','REST AT THE BED','WASH IN THE BATH','CARE FOR YOUR PET','WORK A TOWN SHIFT','BUY TOWN GROCERIES','VISIT THE TOWN PARK','DEFEAT THREE RIVALS','CAMPAIGN COMPLETE','REPORT TO MISSION DESK')
# Mission and chapter choose the goal from a campaign-specific itinerary.
# Combat campaigns retain the existing 4 shared maps and 3-rival battles.
PATTERNS=((0,1,2,4,5,6,3),(3,0,1,2,6,5),(6,0,4,1,5,2),(7,),(7,),(7,),(4,5,6,0,1,2,3),(4,1,5,6,0,3,2))
TABLE=bytes((PATTERNS[c][(m+h)%len(PATTERNS[c])] if m<m4.LIMITS[c] and h<m4.CHAPTERS[c] else 8) for c in range(8) for m in range(16) for h in range(8))

def transform(s):
    def rep(old,new):
        nonlocal s
        assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
    rep("b'BORE 1 NATIVE M5'","b'BORE 1 NATIVE M6'")
    # Keep forced blank through map DMA, all OAM and HUD writes. Unblank
    # at VBlank, never partway down an active frame.
    rep("dirty();reg(0x2100,15);E(0x60)","dirty();nz(82);E(0x60)")
    rep("call('draw_scene');call('sprite');call('hud');reg(0x4200,1);reg(0x2100,15)","call('draw_scene');call('sprite');call('hud');reg(0x4200,1);call('unblank')")
    rep("L('no_hud');call('native_step');jmp('frame')","L('no_hud');ld(82);R(0xf0,'scene_visible');call('unblank');L('scene_visible');call('native_step');jmp('frame')")
    # A fresh direction is acted on immediately. Holding repeats on the old
    # five-frame cadence; opposite axes cancel without changing position.
    rep("L('move');E(0xe6,TICK);ld(TICK);cmp(5);R(0x90,'move_done');E(0x64,TICK)","L('move');ld(EH);E(0x29,15);R(0xd0,'move_now');E(0xe6,TICK);ld(TICK);cmp(5);R(0x90,'move_done');L('move_now');E(0x64,TICK)")
    rep("ld(JH);E(0x29,mask);R(0xf0,'dir'+str(i));ld(pos)","ld(JH);E(0x29,3 if i<2 else 12);cmp(mask);R(0xd0,'dir'+str(i));ld(pos)")
    # Activities credit only the active campaign and its current goal;
    # the previous cross-campaign activity flags no longer advance silently.
    rep("setdp(TASK+task,1);E(0x60)","imm(i);call('credit_goal');E(0x60)")
    rep("nz(TASK+6);nz(TASK+7)","imm(4);call('credit_goal')")
    rep("setdp(FOOD,8);nz(TASK);status(9)","setdp(FOOD,8);imm(5);call('credit_goal');status(9)")
    rep("nz(TASK+2);status(11)","imm(6);call('credit_goal');status(11)")
    rep("ld(PACK);cmp(3);R(0x90,'need_task');cmp(6);R(0xb0,'need_task');jmp('start_arena')","call('chapter_goal');cmp(7);R(0xd0,'need_task');jmp('start_arena')")
    # Dynamic text: ROM contains pre-expanded 16-bit glyphs; 3 small DMA
    # transactions replace 166 individual VRAM port writes on a dirty HUD.
    begin=s.index("    for p,where,label,tag,count in [(PACK,32+1,'tasks'")
    end=s.index("    ld(SCENE);cmp(2);R(0x90,'hud_done')",begin)
    s=s[:begin]+'''    for p,where,label,count in [(None,32+1,'goals16',23),(PACK,26*32+1,'campaigns16',30),(STATUS,27*32+1,'messages16',30)]:
        addr(where)
        if p is None:
            call('chapter_goal');cmp(8);R(0xf0,'goal_text');st(83);call('campaign_x');E(0xb5,TASK);R(0xf0,'goal_not_ready');imm(9);R(0x80,'goal_text');L('goal_not_ready');ld(83);L('goal_text')
        else:ld(p)
        E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,label);sta(0x4302);W(0xa9,count*2);sta(0x4305);E(0xe2,0x20);reg(0x420b,1)
'''+s[end:]
    # Separate helper, preserving the working campaign index for its caller.
    code='''    L('unblank');L('wait_visible_blank');W(0xad,0x4212);E(0x29,0x80);R(0xf0,'wait_visible_blank');reg(0x2100,15);E(0x64,82,0x60)
    L('chapter_goal');call('campaign_x');ld(PACK);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a);st(80);E(0xe2,0x20,0xb5,PROG);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x18,0x65,80);st(80);E(0xe2,0x20,0xb5,CHAP);E(0xc2,0x20);W(0x29,255);E(0x18,0x65,80,0xaa,0xe2,0x20);W(0xbd,'goal_table');E(0x60)
    L('credit_goal');st(79);call('chapter_goal');E(0xc5,79);R(0xd0,'credit_done');call('campaign_x');imm(1);E(0x95,TASK);dirty();L('credit_done');E(0x60)
'''
    rep("    L('irq');E(0x40)",code+"    L('irq');E(0x40)")
    rep("L('tasks');a.b.extend(bytes(tile(c) for s in TASK_NAMES for c in s.ljust(32)));L('campaigns');a.b.extend(bytes(tile(c) for s in CAMPAIGNS for c in s.ljust(32)))",f"L('goal_table');a.b.extend({TABLE!r})\n    for label,strings in [('goals16',{GOALS!r}),('campaigns16',CAMPAIGNS),('messages16',STATUSES)]:\n        L(label);a.b.extend(b''.join(struct.pack('<H',tile(c)) for text in strings for c in text.ljust(32)))")
    # Drop the old 8-bit message table (all M6 text reads use ROM DMA).
    rep("L('messages');a.b.extend(bytes(tile(c) for s in STATUSES for c in s.ljust(32)))", "pass")
    return s

def build():return m5.build(transform=transform)
if __name__=='__main__':
    rom,labels=build();out=Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'bore1-m6.sfc');out.write_bytes(rom)
    print(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),campaigns=dict(zip(m4.CAMPAIGNS,m4.LIMITS)),chapter_slots=sum(a*b for a,b in zip(m4.LIMITS,m4.CHAPTERS)),goals=GOALS,reset=hex(labels['reset'])),indent=2))
