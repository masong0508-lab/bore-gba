#!/usr/bin/env python3
"""BORE 1 SNES M7: native household routines and NTSC/PAL life clock.

Build on the byte-identical M6 baseline. Seven housemates get independent
need bars, a bounded round-robin task scheduler, movement to home objects
and visible hardware sprites. Player/mission/save behavior remains M6.
Housemate transient state is rebuilt on load; the original SRAM format
remains readable by M5 and M6. No full GBA gameplay parity claimed.
"""
from pathlib import Path
import hashlib,json,sys
import build_milestone6 as m6
ROOT=Path(__file__).resolve().parent
HZ,HH_TICK,HH_NEXT,HH_DIRTY,HH_AGE,HH_NEED_INDEX=88,89,90,91,92,93
HX,HY,HF,HR,HW,HU,HA=96,104,112,120,128,136,144
TARGET_X,TARGET_Y=152,153
HH_TILE,HH_IDLE_TILE=160,168       # Seven current poses and their standing poses
NEEDS=(HF,HR,HW,HU)
OBJECTS=((7,10),(24,10),(7,19),(23,19))
HOME_X=(11,13,17,19,12,16,20)
HOME_Y=(12,12,12,12,16,16,16)

def upgrade(s):
    def rep(old,new):
        nonlocal s
        assert s.count(old)==1,(old,s.count(old))
        s=s.replace(old,new)
    # 50/60 Hz from PPU STAT78 bit 4. Keep a 12-minute day in both regions.
    rep("for p in range(96):E(0x64,p)","for p in range(160):E(0x64,p)")
    rep("setdp(85,3);call('draw_scene');call('sprite');call('hud');reg(0x4200,1)",
        "setdp(85,3);setdp(88,60);W(0xad,0x213f);E(0x29,0x10);R(0xf0,'region_ready');setdp(88,50);L('region_ready');call('house_init');call('draw_scene');call('sprite');call('house_draw');call('hud');reg(0x4200,1)")
    rep("L('clock');E(0xe6,CLOCK);ld(CLOCK);cmp(60);",
        "L('clock');E(0xe6,CLOCK);ld(CLOCK);E(0xc5,88);")
    rep("E(0x64,CLOCK)\n    for i,(p,timer,period)",
        "E(0x64,CLOCK);call('house_second')\n    for i,(p,timer,period)")
    # Restore timers with restored need levels; avoid a bar dropping just
    # after a successful interaction because of a stale fractional timer.
    rep("setdp(p,8);status(stat);setdp(TASK+task,1)",
        "setdp(p,8);E(0x64,81+i);status(stat);setdp(TASK+task,1)")
    rep("setdp(FOOD,8);nz(TASK);status(9)",
        "setdp(FOOD,8);E(0x64,81);nz(TASK);status(9)")
    rep("L('park');setdp(FUN,8);","L('park');setdp(FUN,8);E(0x64,84);")
    # Seven companion OBJ slots: 2..8. OBJ1 remains the arena rival.
    rep("reg(0x2103,1);reg(0x2104,2);reg(0x2104,0)",
        "reg(0x2103,1);reg(0x2104,0xa2);reg(0x2104,0xaa);reg(0x2104,2);reg(0x2104,0)")
    rep("call('avatar_tick');ld(MOVED);",
        "call('avatar_tick');call('house_tick');ld(MOVED);")
    rep("call('sprite');L('no_sprite');ld(DIRTY)",
        "call('sprite');L('no_sprite');call('house_draw');ld(DIRTY)")
    # A map DMA can extend beyond vblank. Keep forced blank through the
    # matching OBJ and HUD writes on both reset and controller-driven travel.
    # Reset already enables the screen after hud. Every scene DMA dirties it.
    rep("reg(0x420b,1);nz(MOVED);dirty();reg(0x2100,15)",
        "reg(0x420b,1);nz(MOVED);nz(91);dirty()")
    rep("call('hud');L('no_hud')", "call('hud');reg(0x2100,15);L('no_hud')")
    # Additional members are initialized individually; removing one never
    # changes other household state. Keep the player count and save layout.
    rep("E(0xe6,FAMILY);dirty();L('no_add')","E(0xe6,FAMILY);call('house_add');dirty();L('no_add')")
    rep("E(0xc6,FAMILY);dirty();L('no_remove')","E(0xc6,FAMILY);nz(91);dirty();L('no_remove')")
    rep("b'BORE 1 NATIVE M6'","b'BORE 1 NATIVE M7'")
    # All data fits in direct page, no allocation or per-frame tile upload.
    code=r"""
    from build_milestone7 import HH_DIRTY, HH_NEXT, HH_TILE, HH_IDLE_TILE, HX, HY, TARGET_X, TARGET_Y
    from build_milestone6 import AVATAR_TILES
    L('house_init');W(0xa2,0);L('hh_init_loop');call('hh_reset');E(0xe8);W(0xe0,7);R(0xd0,'hh_init_loop');nz(91);E(0x60)
    L('house_add');ld(FAMILY);E(0x38,0xe9,2,0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);call('hh_reset');nz(91);E(0x60)
    L('hh_reset');W(0xbd,'hh_home_x');E(0x95,96);W(0xbd,'hh_home_y');E(0x95,104);imm(8)
    for h in (112,120,128,136):E(0x95,h)
    imm(4);E(0x95,144)
    W(0xbd,'hh_initial_pose');E(0x95,HH_TILE,0x95,HH_IDLE_TILE,0x60)
    # Stagger need decay: a different need every 15 seconds. Each bar
    # decays every 60 s (unless a housemate already restores it). Zero
    # saturates. The active family count is checked, never all unused slots.
    L('house_second');E(0xe6,92);ld(92);cmp(15);R(0x90,'hh_second_end');E(0x64,92)
    W(0xa2,0);L('hh_decay_loop');E(0x8a,0x18,0x69,1,0xc5,FAMILY);R(0xb0,'hh_decay_done')
    for n,h in enumerate((112,120,128,136)):
        ld(93);cmp(n);R(0xd0,'hh_decay_skip'+str(n));E(0xb5,h);R(0xf0,'hh_decay_skip'+str(n));E(0x38,0xe9,1,0x95,h);L('hh_decay_skip'+str(n))
    E(0xe8);W(0xe0,7);R(0xd0,'hh_decay_loop');L('hh_decay_done');E(0xe6,93);ld(93);E(0x29,3);st(93);L('hh_second_end');E(0x60)
    # One member per five frames. No unbounded route search, no per-frame
    # simulation of all seven. Need priority is deterministic and individual.
    L('house_tick');ld(SCENE);R(0xf0,'hh_at_home');E(0x60);L('hh_at_home');ld(FAMILY);cmp(2);R(0xb0,'hh_has_family');E(0x60);L('hh_has_family')
    E(0xe6,89);ld(89);cmp(5);R(0xb0,'hh_update');E(0x60);L('hh_update');E(0x64,89)
    ld(90);E(0x18,0x69,1,0xc5,FAMILY);R(0x90,'hh_index_ok');E(0x64,90);L('hh_index_ok');ld(90);E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20,0xe6,90)
    # Keep the current task until arrival. Idle residents choose the first
    # need <= 3, otherwise walk toward their own preferred home cell.
    E(0xb5,144);cmp(4);R(0x90,'hh_target')
    for n,h in enumerate((112,120,128,136)):
        E(0xb5,h);cmp(4);R(0xb0,'hh_choose_next'+str(n));imm(n);E(0x95,144);R(0x80,'hh_target');L('hh_choose_next'+str(n))
    W(0xbd,'hh_home_x');st(152);W(0xbd,'hh_home_y');st(153);R(0x80,'hh_move')
    L('hh_target');E(0xb5,144,0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'hh_object_x');st(152);W(0xbd,'hh_object_y');st(153)
    ld(90);E(0x38,0xe9,1,0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20)
    L('hh_move')
    for pos,target,negative,positive,aligned in (
        (HX,TARGET_X,0,1,'hh_move_y'), (HY,TARGET_Y,2,3,'hh_arrived')
    ):
        E(0xb5,pos,0xc5,target)
        R(0xf0,aligned)
        R(0x90,'hh_positive'+str(pos))
        E(0x38,0xe9,1,0x95,pos)              # Decrement coordinate.
        jmp('hh_face'+str(negative))
        L('hh_positive'+str(pos))
        E(0x18,0x69,1,0x95,pos)              # Increment coordinate.
        jmp('hh_face'+str(positive))
        L(aligned)
    for n,h in enumerate((112,120,128,136)):
        E(0xb5,144);cmp(n);R(0xd0,'hh_care_next'+str(n));imm(8);E(0x95,h);imm(4);E(0x95,144);R(0x80,'hh_stand');L('hh_care_next'+str(n))
    L('hh_stand')
    E(0xb5,HH_IDLE_TILE);W(0xdd,HH_TILE)     # Already standing in this direction?
    R(0xd0,'hh_set_pose')
    E(0x60)
    for direction in range(4):
        idle,first,second = AVATAR_TILES[direction*3:direction*3+3]
        L('hh_face'+str(direction))
        imm(idle);E(0x95,HH_IDLE_TILE)
        E(0xb5,HH_TILE);cmp(first)
        R(0xd0,'hh_first'+str(direction))
        imm(second);R(0x80,'hh_set_pose')
        L('hh_first'+str(direction));imm(first);R(0x80,'hh_set_pose')
    L('hh_set_pose');E(0x95,HH_TILE)
    ld(HH_DIRTY);R(0xd0,'hh_pose_done')      # A full refresh takes precedence.
    setdp(HH_DIRTY,2)
    L('hh_pose_done');E(0x60)

    # 1 refreshes visibility for all slots; 2 redraws just the scheduled resident.
    L('house_draw');ld(HH_DIRTY);R(0xd0,'hh_draw_dirty');E(0x60)
    L('hh_draw_dirty');E(0x64,HH_DIRTY);cmp(1);R(0xd0,'hh_draw_one')
    reg(0x2102,4);reg(0x2103,0);W(0xa2,0)
    L('hh_draw_loop');call('hh_draw_member');E(0xe8);W(0xe0,7);R(0xd0,'hh_draw_loop');E(0x60)
    L('hh_draw_one')
    ld(HH_NEXT);E(0x38,0xe9,1,0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20)
    E(0x0a,0x18,0x69,4);sta(0x2102);reg(0x2103,0)  # OBJ2 + X, in words
    L('hh_draw_member');ld(SCENE);R(0xd0,'hh_hide');E(0x8a,0x18,0x69,1,0xc5,FAMILY);R(0xb0,'hh_hide')
    E(0xb5,96,0x0a,0x0a,0x0a,0x38,0xe9,4);sta(0x2104);E(0xb5,104,0x0a,0x0a,0x0a,0x38,0xe9,8);sta(0x2104)
    E(0xb5,HH_TILE);sta(0x2104);reg(0x2104,0x30);E(0x60)
    L('hh_hide');reg(0x2104,0);reg(0x2104,240);reg(0x2104,0);reg(0x2104,0);E(0x60)
    L('hh_home_x');a.b.extend(bytes((11,13,17,19,12,16,20)))
    L('hh_home_y');a.b.extend(bytes((12,12,12,12,16,16,16)))
    L('hh_object_x');a.b.extend(bytes((7,24,7,23)))
    L('hh_object_y');a.b.extend(bytes((10,10,19,19)))
    L('hh_initial_pose');a.b.extend(AVATAR_TILES[d*3] for d in (3,2,1,0,3,2,1))
"""
    rep("    L('irq');E(0x40)",code+"    L('irq');E(0x40)")
    return s

def build():return m6.build(transform=upgrade)

if __name__=="__main__":
    rom,labels=build()
    out=Path(sys.argv[1] if len(sys.argv)>1 else ROOT/"bore1-m7.sfc")
    out.write_bytes(rom)
    print(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),housemates=7,
        life_clock="50/60 Hz detected",tracks=m6.TITLES,hidden_tracks=m6.HIDDEN_TITLES,
        scope="native household and life-clock milestone, not full GBA parity"),indent=2))
