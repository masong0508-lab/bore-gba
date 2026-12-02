#!/usr/bin/env python3
"""M47: bounded native companion navigation and care-on-arrival."""
import argparse, functools, hashlib, importlib.util, struct, sys
from collections import deque
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'milestone46'))
spec=importlib.util.spec_from_file_location('m47_m46',HERE.parent/'milestone46/build_milestone46.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
base=prior.base; life=prior.prior; m35=prior.m35
original=prior.transform
POS=0x1db; REQUEST=POS+7; PREVIOUS=REQUEST+7
CURSOR,WHO,NODE,CHOICE,TRIAL,CX,CY,PENDING,OFFSET_LO=range(PREVIOUS+7,PREVIOUS+16)
# OFFSET_LO and its high byte are transient; the stack/land/roster are untouched.
PAGE=0x210000; TEXT_OFF=0x0000; ROUTE_OFF=0x0800; X_OFF=0x3800; Y_OFF=0x3900; POSE_OFF=0x3a00; SPAWN_OFF=0x4200
CELLS=tuple((x,y) for y in range(9,19) for x in range(5,27))
FIXED={(6,9),(23,9),(6,18),(22,18)}
INDEX={xy:i for i,xy in enumerate(CELLS) if xy not in FIXED}
IDLE=((13,11),(24,11),(24,18),(13,18),(7,11),(8,18),(18,18))
TARGETS=tuple({INDEX[p] for p in CELLS if p in INDEX and abs(p[0]-fx)+abs(p[1]-fy)==1} for fx,fy in ((6,9),(23,9),(6,18),(22,18)))+tuple({INDEX[p]} for p in IDLE)
EMPTY=255; ARRIVED=254

def neighbors(n):
    x,y=CELLS[n]
    return [INDEX[p] for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)) if p in INDEX]

def tables():
    out=bytearray(0x4300)
    for goal,targets in enumerate(TARGETS):
        d={n:0 for n in targets};q=deque(sorted(targets))
        while q:
            n=q.popleft()
            for k in neighbors(n):
                if k not in d:d[k]=d[n]+1;q.append(k)
        assert len(d)==len(INDEX)
        for n in range(256):
            choices=[] if n not in d else ([ARRIVED] if n in targets else [])+sorted(neighbors(n),key=lambda k:(d[k],k))
            p=ROUTE_OFF+goal*1024+n*4;out[p:p+4]=bytes((choices+[EMPTY]*4)[:4])
    for i,(x,y) in enumerate(CELLS):
        out[X_OFF+i]=x;out[Y_OFF+i]=y
        a=x-y;b=x+y
        for v,(px,py) in enumerate(((6*a+102,3*b+18),(-6*b+32,3*a+102),(-6*a+120,-3*b+195),(6*b+190,-3*a+111))):
            p=POSE_OFF+v*512+i*2;out[p:p+2]=bytes((px&255,py&255))
    for i,p in enumerate(IDLE):
        # Try four cells around each preferred station; all are in the room.
        n=INDEX[p]; choices=[n]+neighbors(n)
        out[SPAWN_OFF+8*i:SPAWN_OFF+8*i+8]=bytes((choices+[EMPTY]*8)[:8])
    return out


def transform(s,e):
    s=original(s,e)
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
    bank=base.m40.table_bank(e)+2; far=bank<<16|0x8000
    title='BORE 1 SA1' if e else 'BORE 1 ISO';rep(f"b'{title} M46'",f"b'{title} M47'")
    rep("else:L(label);a.b.extend(payload)","elif label in ('goals16','campaigns16'):a.labels[label]=0x8000+(0 if label=='goals16' else 640)\n        else:L(label);a.b.extend(payload)")
    rep("if label=='messages16':reg(0x4304,14);ld(p)",f"if label in ('goals16','campaigns16'):reg(0x4304,{bank});ld(key)\n        if label=='messages16':reg(0x4304,14);ld(p)")
    rep("if label in ('messages16','music_names16'):reg(0x4304,0)","if label in ('goals16','campaigns16','messages16','music_names16'):reg(0x4304,0)")
    rep("L('hh_defaults');", "L('hh_defaults');call('walk_defaults');")
    rep(f"W(0x9d,{prior.LAST_CARE});E(0xe6,FAMILY)",f"W(0x9d,{prior.LAST_CARE});W(0x9d,{REQUEST});imm(255);W(0x9d,{POS});W(0x9d,{PREVIOUS});E(0xe6,FAMILY)")
    # Keep outside-home statistical care. At home a need becomes a request;
    # never award care until the actor reaches an adjacent valid cell.
    rep(f"W(0xbd,{prior.ROSTER});cmp(3);R(0xb0,'hh_next_need0')",f"call('life_home_check');R(0xb0,'walk_away');jmp('walk_request');L('walk_away');W(0xbd,{prior.ROSTER});cmp(3);R(0xb0,'hh_next_need0')")
    rep("L('flow_legacy_frame');E(0x64,MOVED)","L('flow_legacy_frame');call('walk_flush');E(0x64,MOVED)")
    rep("L('scene_visible');L('menu_frame_done')","L('scene_visible');call('walk_step');L('menu_frame_done')")
    rep("L('advance_done');call('light_tick');ld(FAMILY);cmp(2);R(0x90,'life_no_motion');ld(88);E(0x29,31);R(0xd0,'life_no_motion');nz(MOVED);L('life_no_motion');E(0x60)","L('advance_done');jmp('light_tick')")
    # Replace old fixed station OAM loop only, keeping count/hide logic.
    start=s.index("L('life_people_begin');");end=s.index("L('life_save');",start)
    rep(s[start:end],f"""L('life_people_begin');call('hh_limit');reg({PENDING},0);reg({WHO},0);L('walk_all');call('walk_render');W(0xad,{WHO});E(0x1a);sta({WHO});cmp(7);R(0xd0,'walk_all');W(0xad,{life.ACTOR_COUNT});sta({life.ACTOR_LAST});E(0x60)
    """)
    rep(f"imm(8);W(0x9d,{prior.ROSTER});imm(2);L('hh_changed')",f"imm(8);W(0x9d,{prior.ROSTER});W(0xad,{prior.SELECTED});call('walk_x');W(0xbd,{REQUEST});cmp(1);R(0xd0,'walk_meal_done');imm(0);W(0x9d,{REQUEST});L('walk_meal_done');imm(2);L('hh_changed')")
    # Share a single DMA routine for the last completed and requested activities.
    start=s.index('    addr(17*32+20);reg(0x4304,')
    end=s.index("    L('hh_tick');",start)
    rep(s[start:end],f"    addr(17*32+20);W(0xad,{prior.SELECTED});call('walk_x');W(0xbd,{prior.LAST_CARE});call('walk_care_text');addr(18*32+20);W(0xad,{prior.SELECTED});call('walk_x');W(0xbd,{REQUEST});jmp('walk_care_text')\n")
    # Runtime scratch is private to the walking system, and no path search or
    # OAM upload is performed inside the needs scheduler.
    code=f'''
    L('walk_defaults');reg({CURSOR},0);reg({PENDING},0);W(0xa2,0);L('walk_clear');imm(255);W(0x9d,{POS});W(0x9d,{PREVIOUS});imm(0);W(0x9d,{REQUEST});E(0xe8);W(0xe0,7);R(0xd0,'walk_clear');E(0x60)
    L('walk_request');imm(0);sta({CHOICE});
'''
    for i in range(4):
        code+=f"    W(0xbd,{prior.ROSTER+i});cmp(3);R(0xb0,'walk_need_next{i}');imm({i+1});sta({CHOICE});jmp('walk_set_request');L('walk_need_next{i}')\n"
    code+=f'''
    L('walk_set_request');W(0xad,{prior.TURN});call('walk_x');W(0xbd,{REQUEST});R(0xd0,'walk_request_done');W(0xad,{CHOICE});W(0x9d,{REQUEST});L('walk_request_done');W(0xbd,{prior.LAST_CARE});E(0x60)
    L('walk_x');E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20,0x60)
    L('walk_flush');call('life_home_check');R(0xb0,'walk_flush_done');call('hh_limit');st(TMP);W(0xad,{life.ACTOR_COUNT});E(0xc5,TMP);R(0xf0,'walk_flush_pending');jmp('life_people');L('walk_flush_pending');W(0xad,{PENDING});R(0xf0,'walk_flush_done');E(0x3a);sta({WHO});reg({PENDING},0);call('walk_render');L('walk_flush_done');E(0x60)
    L('walk_render');reg(0x2103,0);W(0xad,{WHO});E(0x0a,0x18,0x69,14);sta(0x2102);W(0xad,{life.ACTOR_COUNT});st(TMP);W(0xad,{WHO});E(0xc5,TMP);R(0xb0,'walk_hide');call('walk_x');W(0xbd,{POS});cmp(255);R(0xd0,'walk_draw_node');call('walk_spawn');cmp(255);R(0xf0,'walk_hide');L('walk_draw_node');E(0xc2,0x20);W(0x29,255);E(0x0a);st(80);ld(98);E(0xc2,0x20);W(0x29,3);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18,0x65,80,0xaa,0xe2,0x20);a.long(0xbf,{far+POSE_OFF});sta(0x2104);E(0xe8);a.long(0xbf,{far+POSE_OFF});sta(0x2104);W(0xad,{WHO});E(0x29,1,0x0a,0x0a,0x18,0x69,96);sta(0x2104);reg(0x2104,0x30);E(0x60)
    L('walk_care_text');st(TMP);reg(0x4304,{bank-1});ld(TMP);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,{0x8000+prior.CARE});sta(0x4302);W(0xa9,16);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);E(0x60)
    L('walk_hide');reg(0x2104,0);reg(0x2104,240);reg(0x2104,0);reg(0x2104,0);E(0x60)
    L('walk_spawn');W(0xad,{WHO});E(0x0a,0x0a,0x0a);sta({CHOICE});reg({TRIAL},8);L('walk_spawn_loop');W(0xad,{CHOICE});call('walk_x');a.long(0xbf,{far+SPAWN_OFF});call('walk_valid');R(0x90,'walk_spawn_ok');W(0xad,{CHOICE});E(0x1a);sta({CHOICE});W(0xad,{TRIAL});E(0x3a);sta({TRIAL});R(0xd0,'walk_spawn_loop');imm(255);E(0x60);L('walk_spawn_ok');W(0xad,{WHO});call('walk_x');W(0xad,{NODE});W(0x9d,{POS});E(0x60)
    L('walk_step');ld(110);R(0xd0,'walk_step_done');ld(92);cmp(3);R(0xf0,'walk_step_done');W(0xad,{base.NEED});cmp(3);R(0xf0,'walk_step_done');W(0xad,296);E(0x29,1);R(0xd0,'walk_step_done');call('life_home_check');R(0xb0,'walk_step_done');call('hh_limit');R(0xf0,'walk_step_done');W(0xad,{CURSOR});sta({WHO});E(0x1a);cmp(7);R(0x90,'walk_cursor_ok');imm(0);L('walk_cursor_ok');sta({CURSOR});W(0xad,{prior.LIMIT});st(TMP);W(0xad,{WHO});E(0xc5,TMP);R(0x90,'walk_active');L('walk_step_done');E(0x60)
    L('walk_active');call('walk_x');W(0xbd,{POS});cmp(255);R(0xd0,'walk_route');call('walk_spawn');cmp(255);R(0xf0,'walk_step_done');jmp('walk_mark')
    L('walk_route');sta({NODE});W(0xbd,{REQUEST});R(0xd0,'walk_goal_need');W(0xad,{WHO});E(0x18,0x69,4);R(0x80,'walk_goal_ready');L('walk_goal_need');E(0x3a);L('walk_goal_ready');E(0xc2,0x20);W(0x29,255);E({','.join(['0x0a']*10)});sta({OFFSET_LO});W(0xad,{NODE});W(0x29,255);E(0x0a,0x0a,0x18);W(0x6d,{OFFSET_LO});sta({OFFSET_LO});E(0xe2,0x20);reg({TRIAL},4)
    L('walk_try');E(0xc2,0x20);W(0xad,{OFFSET_LO});E(0xaa,0xe2,0x20);a.long(0xbf,{far+ROUTE_OFF});cmp(254);R(0xd0,'walk_try_cell');W(0xad,{WHO});call('walk_x');W(0xbd,{POS});call('walk_valid');R(0xb0,'walk_try_next');jmp('walk_care')
    L('walk_try_cell');call('walk_valid');R(0xb0,'walk_try_next');W(0xad,{WHO});call('walk_x');W(0xad,{NODE});W(0xdd,{PREVIOUS});R(0xf0,'walk_try_next');W(0xbd,{POS});W(0x9d,{PREVIOUS});W(0xad,{NODE});W(0x9d,{POS});jmp('walk_mark')
    L('walk_try_next');E(0xc2,0x20);W(0xad,{OFFSET_LO});E(0x1a);sta({OFFSET_LO});E(0xe2,0x20);W(0xad,{TRIAL});E(0x3a);sta({TRIAL});R(0xd0,'walk_try');W(0xad,{WHO});call('walk_x');imm(255);W(0x9d,{PREVIOUS});E(0x60)
    L('walk_mark');W(0xad,{WHO});E(0x1a);sta({PENDING});E(0x60)
    L('walk_valid');cmp({len(CELLS)});R(0xb0,'walk_bad');sta({NODE});call('walk_x');a.long(0xbf,{far+X_OFF});sta({CX});a.long(0xbf,{far+Y_OFF});sta({CY});
'''
    for i,(x,y) in enumerate(((0,2),(112,113),(114,115))):
        code+=f"    W(0xad,{CX});E(0xc5,{x});R(0xd0,'walk_clear{i}');W(0xad,{CY});E(0xc5,{y});R(0xf0,'walk_bad');L('walk_clear{i}')\n"
    code+=f'''
    W(0xa2,0);L('walk_occupied');E(0x8a);W(0xcd,{WHO});R(0xf0,'walk_occ_next');W(0xad,{NODE});W(0xdd,{POS});R(0xf0,'walk_bad');L('walk_occ_next');E(0xe8);E(0x8a);W(0xcd,{prior.LIMIT});R(0x90,'walk_occupied');E(0x18,0x60);L('walk_bad');E(0x38,0x60)
    L('walk_care');W(0xad,{WHO});call('walk_x');W(0xbd,{REQUEST});R(0xd0,'walk_has_care');E(0x60);L('walk_has_care');sta({CHOICE});W(0x9d,{prior.LAST_CARE});imm(0);W(0x9d,{REQUEST});imm(255);W(0x9d,{PREVIOUS});W(0xad,{WHO});call('hh_index');E(0xc2,0x20,0x8a,0x18);W(0x6d,{CHOICE});W(0x29,255);E(0xaa,0xca,0xe2,0x20);W(0xbd,{prior.ROSTER});cmp(6);R(0xb0,'walk_care_done');imm(6);W(0x9d,{prior.ROSTER});L('walk_care_done');E(0x60)
'''
    # The instruction model supports CMP absolute indexed, but not CMP
    # absolute. Use DP TMP for the two scalar comparisons in the occupancy loop.
    code=code.replace(f"E(0x8a);W(0xcd,{WHO})",f"W(0xad,{WHO});st(TMP);E(0x8a,0xc5,TMP)").replace(f"E(0x8a);W(0xcd,{prior.LIMIT})",f"W(0xad,{prior.LIMIT});st(TMP);E(0x8a,0xc5,TMP)")
    rep("    L('irq');E(0x40)",code+"    L('irq');E(0x40)")
    return s

@functools.lru_cache(maxsize=2)
def build(e):
    prior.transform=transform
    try:r,l=prior.build(e)
    finally:prior.transform=original
    r=bytearray(r);l=dict(l);data=tables()
    # Reproduce original immutable text with the exact original emitter data.
    from build_prototype import tile
    CAMPAIGNS=('BASE GAME','BOREAGOTCHI','LAND BOREFORE TIME','BOREZIES','WORLD WAR BORE','BORTUA FIGHTER','BOREPILOGUE / LEGACY','BORE OUT MAN')
    goals=('EAT AT THE FRIDGE','REST AT THE BED','WASH IN THE BATH','CARE FOR YOUR PET','WORK A TOWN SHIFT','BUY TOWN GROCERIES','VISIT THE TOWN PARK','DEFEAT THREE RIVALS','CAMPAIGN COMPLETE','REPORT TO MISSION DESK')
    for k,o,ss in (('goals16',0,goals),('campaigns16',640,CAMPAIGNS)):
        d=b''.join(struct.pack('<H',tile(c)) for text in ss for c in text.ljust(32));data[o:o+len(d)]=d;l[k]=((base.m40.table_bank(e)+2)<<16)|(0x8000+o)
    assert not any(r[PAGE:PAGE+0x8000]);r[PAGE:PAGE+len(data)]=data
    p=life.PAGE+prior.MAP+(18*32+2)*2;r[p:p+56]=base.m29.words('GOING TO',28,6)
    struct.pack_into('<HH',r,0x7fdc,65535,0);cs=sum(r)&65535;struct.pack_into('<HH',r,0x7fdc,cs^65535,cs)
    assert sum(r)&65535==cs and l['chapter_limits']+8<0xffc0
    return r,l
class Stock:
    @staticmethod
    def build():return build(False)
class Enhanced:
    @staticmethod
    def build():return build(True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out-dir',type=Path,required=True);a=p.parse_args();a.out_dir.mkdir(parents=True,exist_ok=True)
    for n,c in [('stock',Stock),('sa1',Enhanced)]:
        r,l=c.build();(a.out_dir/f'bore1-m47-{n}.sfc').write_bytes(r);print(n,len(r),hashlib.sha256(r).hexdigest(),0xffc0-l['chapter_limits']-8,flush=True)
