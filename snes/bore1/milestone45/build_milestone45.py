#!/usr/bin/env python3
"""M45: native life progression and abstract justice, without a prison map."""
import argparse, functools, hashlib, importlib.util, re, struct, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'milestone44'))
spec=importlib.util.spec_from_file_location('bore_m45_m44',HERE.parent/'milestone44/build_milestone44.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
base=prior.base;m35=base.m35
from build_prototype import tile
import m31_world as world
import build_milestone31 as m31
SHIFTS,SKILL,BOND,ARRESTS,SERVED,RNG=range(0x1a3,0x1a9)
RESULT,ACTOR,ACTOR_COUNT,ACTOR_LAST=range(0x1a9,0x1ad)
FIELDS=(SHIFTS,SKILL,BOND,ARRESTS,SERVED,RNG)
SAVE_OFFSET=272
MAX_VISIBLE_PEOPLE=10
MAX_HOUSEHOLD=min(8,MAX_VISIBLE_PEOPLE)  # original backward-compatible core save limit
SIM_FLOW,JUSTICE_FLOW=18,19
PAGE=0x208000
CLOCK_OFF=0;HINT_OFF=0x800;MAP_OFF=0x1000;NOTICE_OFF=0x3000;ACTOR_OFF=0x3200
NOTICES=('','CALLED A FRIEND','NEED REST TO SOCIALIZE','INVITE NEEDS 3 BOND','HOUSEHOLD FULL','HOUSEMATE JOINED','VISIT YOUR OWN HOME FIRST')
relocated={}
original=base.transform


def transform(s,e):
    s=original(s,e)
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
    bank=base.m40.table_bank(e)+1
    title='BORE 1 SA1' if e else 'BORE 1 ISO'
    rep(f"b'{title} M44'",f"b'{title} M45'")
    # Move exact original immutable text out of the scarce code bank.
    for name,off in [('clock_tiles',CLOCK_OFF),('hint_tiles',HINT_OFF)]:
        m=re.search(r"L\('"+name+r"'\);a\.b\.extend\((b''\.join\(.*?\))\)(?=;L\('|\n)",s)
        assert m is not None,name
        relocated[name]=eval(m.group(1),{'struct':struct,'tile':tile})
        rep(m.group(0),'')
        rep(f"W(0x69,'{name}')",f"W(0x69,{0x8000+off})")
    rep("L('opt_clock_normal');addr(5*32+26)",f"L('opt_clock_normal');reg(0x4304,{bank});addr(5*32+26)")
    rep("W(0xa9,10);sta(0x4305);E(0xe2,0x20);reg(0x420b,1)\n    L('clock_cached')","W(0xa9,10);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0)\n    L('clock_cached')")
    rep("L('hint_new');st(232);addr(22*32+1)",f"L('hint_new');st(232);reg(0x4304,{bank});addr(22*32+1)")
    rep("W(0xa9,32);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);E(0x60)\n    L('actor_view_upload')","W(0xa9,32);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);E(0x60)\n    L('actor_view_upload')")
    # Pause shortcut avoids changing existing menu row numbers/wrap.
    rep("L('flow_show');sta(339);call('atlas_cleanup');W(0xad,339);cmp(13)","L('flow_show');sta(339);call('atlas_cleanup');W(0xad,339);cmp(18);R(0xb0,'old_flow_show');cmp(13)")
    rep("L('flow_art_ready');W(0xad,288);cmp(7)","L('flow_art_ready');W(0xad,288);cmp(18);R(0x90,'life_old_page');jmp('life_draw');L('life_old_page');cmp(7)")
    rep("L('flow_tick');W(0xad,288);cmp(17)","L('flow_tick');W(0xad,288);cmp(18);R(0x90,'life_old_tick');jmp('life_tick');L('life_old_tick');cmp(10);R(0xd0,'life_other_tick');ld(EH);E(0x29,0x40);R(0xf0,'life_other_tick');imm(18);jmp('flow_show');L('life_other_tick');W(0xad,288);cmp(17)")
    # Career progression uses real completed paid shifts. The base rate stays
    # eight; promotions reward repeat successful work instead of a menu toggle.
    rep("ld(CASH);E(0x18,0x69,8);cmp(100);R(0x90,'work_cash')","call('career_wage');E(0x18,0x65,CASH);cmp(100);R(0x90,'work_cash')")
    rep("ld(CASH);E(0x18,0x69,8);cmp(100);R(0x90,'venue_wage')","call('career_wage');E(0x18,0x65,CASH);cmp(100);R(0x90,'venue_wage')")
    rep("L('venue_apply');W(0xad,306);", "L('venue_apply');W(0xad,306);cmp(6);R(0xd0,'life_venue_normal');W(0xad,289);cmp(1);R(0xd0,'life_venue_normal');jmp('justice_roll');L('life_venue_normal');W(0xad,306);")
    rep("L('venue_paid');call('venue_cash');imm(4);jmp('world_message')","L('venue_paid');call('life_venue_credit');call('venue_cash');imm(4);jmp('world_message')")
    counts=(0,)+tuple(len(v[4]) for v in world.V)
    rep(f"L('venue_counts');a.b.extend(bytes({counts!r}))",f"L('venue_counts');a.b.extend(bytes({(counts[:6]+(2,)+counts[7:])!r}))")
    rep("call('load_game');R(0x90,'boot_no_save')",f"reg({ACTOR_LAST},0);call('life_defaults');call('load_game');R(0x90,'boot_no_save')")
    rep("L('flow_fresh');reg(304,0)","L('flow_fresh');call('life_defaults');reg(304,0)")
    rep("call('slot_x');call('opt_save');imm(0xb4)","call('slot_x');call('opt_save');call('life_save');imm(0xb4)")
    rep("call('slot_x');call('opt_load');call('load_location')","call('slot_x');call('opt_load');call('life_load');call('load_location')")
    # New household OAM uses only slots 7..13; all previous scene logic and
    # its at-most-two people remain intact. Hide those slots on travel.
    rep("L('sprite');","L('sprite');call('life_original_sprite');jmp('life_people');L('life_original_sprite');")
    rep("L('advance_done');call('light_tick');E(0x60)","L('advance_done');call('light_tick');ld(FAMILY);cmp(2);R(0x90,'life_no_motion');ld(88);E(0x29,31);R(0xd0,'life_no_motion');nz(MOVED);L('life_no_motion');E(0x60)")
    code=f'''
    L('life_defaults');{''.join(f'reg({p},0);' for p in FIELDS)}reg({RNG},0x75);reg({RESULT},0);E(0x60)
    L('career_wage');W(0xad,{SHIFTS});cmp(99);R(0xb0,'career_full');E(0x1a);sta({SHIFTS});L('career_full');jmp('career_pay')
    L('career_pay');W(0xad,{SHIFTS});cmp(20);R(0x90,'career_mid');W(0xad,{SKILL});cmp(4);R(0x90,'career_mid');imm(16);E(0x60);L('career_mid');W(0xad,{SHIFTS});cmp(10);R(0x90,'career_junior');W(0xad,{SKILL});cmp(2);R(0x90,'career_junior');imm(12);E(0x60);L('career_junior');W(0xad,{SHIFTS});cmp(4);R(0x90,'career_entry');imm(10);E(0x60);L('career_entry');imm(8);E(0x60)
    L('life_venue_credit');W(0xad,306);cmp(12);R(0xd0,'life_friend_venue');W(0xad,289);R(0xd0,'life_credit_done');W(0xad,{SKILL});cmp(99);R(0xb0,'life_credit_done');E(0x1a);sta({SKILL});E(0x60);L('life_friend_venue');cmp(22);R(0xd0,'life_credit_done');W(0xad,289);cmp(1);R(0xd0,'life_credit_done');call('bond_add');L('life_credit_done');E(0x60)
    L('bond_add');W(0xad,{BOND});cmp(99);R(0xb0,'bond_done');E(0x1a);sta({BOND});L('bond_done');E(0x60)
    L('justice_roll');W(0xad,{RNG});E(0x0a,0x0a,0x18);W(0x6d,{RNG});E(0x18,0x69,17);sta({RNG});E(0x45,DAY);W(0x4d,0x0128);cmp(96);R(0xb0,'justice_caught');ld(CASH);E(0x18,0x69,12);cmp(100);R(0x90,'justice_reward');imm(99);L('justice_reward');st(CASH);reg({RESULT},0);jmp('justice_result')
    L('justice_caught');cmp(192);R(0xb0,'justice_prison');imm(6);st(TMP);reg({RESULT},1);R(0x80,'justice_fine');L('justice_prison');reg({RESULT},2);imm(12);st(TMP);ld(DAY);E(0x18,0x69,3);cmp(100);R(0x90,'justice_day');E(0x38,0xe9,99);L('justice_day');st(DAY);setdp(REST,2);setdp(WASH,2);setdp(FUN,1);W(0xad,{SERVED});E(0x18,0x69,3);cmp(100);R(0x90,'justice_days');imm(99);L('justice_days');sta({SERVED})
    L('justice_fine');ld(CASH);E(0x38,0xe5,TMP);R(0xb0,'justice_cash');imm(0);L('justice_cash');st(CASH);W(0xad,{ARRESTS});cmp(99);R(0xb0,'justice_result');E(0x1a);sta({ARRESTS});L('justice_result');dirty();imm(19);jmp('flow_show')
    L('life_draw');reg(0x2100,128);reg(0x4304,{bank});addr(0);W(0xad,288);cmp(18);R(0xf0,'life_draw_sim');W(0xad,{RESULT});E(0x1a);R(0x80,'life_draw_map');L('life_draw_sim');imm(0);L('life_draw_map');E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,{0x8000+MAP_OFF});sta(0x4302);W(0xa9,1792);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);W(0xad,288);cmp(18);R(0xd0,'life_draw_done');call('life_numbers');L('life_draw_done');jmp('unblank')
    L('life_numbers');{''.join(f'addr({row}*32+24);W(0xad,{p});call("number");' for row,p in [(9,SHIFTS),(10,SKILL),(11,BOND),(12,ARRESTS),(13,SERVED),(14,8)])}addr(15*32+24);call('career_pay');jmp('number')
    L('life_tick');W(0xad,288);cmp(19);R(0xf0,'justice_tick');ld(EH);E(0x29,0x90);R(0xf0,'life_social');imm(10);jmp('flow_show');L('justice_tick');ld(EH);E(0x29,0x90);R(0xd0,'justice_back');ld(EL);E(0x29,128);R(0xf0,'life_idle');L('justice_back');imm(16);jmp('flow_show');L('life_idle');E(0x60)
    L('life_social');ld(EL);E(0x29,128);R(0xf0,'life_invite');call('life_home_check');R(0xb0,'life_home_error');ld(REST);R(0xd0,'life_spend');imm(2);jmp('life_notice');L('life_spend');E(0xc6,REST);ld(FUN);cmp(8);R(0xb0,'life_fun_full');E(0xe6,FUN);L('life_fun_full');call('bond_add');imm(1);jmp('life_changed')
    L('life_invite');ld(EH);E(0x29,64);R(0xf0,'life_idle');call('life_home_check');R(0xb0,'life_home_error');ld(FAMILY);cmp({MAX_HOUSEHOLD});R(0x90,'life_invite_bond');imm(4);jmp('life_notice');L('life_invite_bond');W(0xad,{BOND});cmp(3);R(0xb0,'life_join');imm(3);jmp('life_notice');L('life_join');E(0x38,0xe9,3);sta({BOND});E(0xe6,FAMILY);imm(5);L('life_changed');sta({RESULT});call('life_numbers');dirty();W(0xad,{RESULT});jmp('life_notice');L('life_home_error');imm(6);jmp('life_notice')
    L('life_home_check');ld(SCENE);R(0xd0,'life_home_no');W(0xad,313);st(TMP);W(0xad,305);E(0xc5,TMP);R(0xd0,'life_home_no');E(0x18,0x60);L('life_home_no');E(0x38,0x60)
    L('life_notice');st(TMP);addr(24*32+2);reg(0x4304,{bank});ld(TMP);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,{0x8000+NOTICE_OFF});sta(0x4302);W(0xa9,56);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);E(0x60)
    L('life_people');ld(FAMILY);cmp(2);R(0x90,'life_no_people');call('life_home_check');R(0xb0,'life_no_people');ld(FAMILY);cmp({MAX_HOUSEHOLD+1});R(0x90,'life_people_count');imm({MAX_HOUSEHOLD});L('life_people_count');E(0x3a);sta({ACTOR_COUNT});R(0x80,'life_people_begin');L('life_no_people');reg({ACTOR_COUNT},0);W(0xad,{ACTOR_LAST});R(0xd0,'life_people_begin');E(0x60)
    L('life_people_begin');reg(0x2102,14);reg(0x2103,0);reg({ACTOR},0);ld(88);E(0x29,32);R(0xf0,'life_actor_day');imm(4);L('life_actor_day');E(0x18,0x65,98,0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0xaa,0xe2,0x20);L('life_people_loop');W(0xad,{ACTOR_COUNT});st(TMP);W(0xad,{ACTOR});E(0xc5,TMP);R(0xb0,'life_actor_hide');{''.join(f'a.long(0xbf,{bank*65536+0x8000+ACTOR_OFF});sta(0x2104);E(0xe8);' for _ in range(4))}R(0x80,'life_actor_next');L('life_actor_hide');reg(0x2104,0);reg(0x2104,240);reg(0x2104,0);reg(0x2104,0);L('life_actor_next');W(0xad,{ACTOR});E(0x1a);sta({ACTOR});cmp({MAX_HOUSEHOLD-1});R(0xd0,'life_people_loop');W(0xad,{ACTOR_COUNT});sta({ACTOR_LAST});E(0x60)
'''
    # Bind the optional extension to the selected core's checksums.
    code+=f"    L('life_save');imm(0);a.long(0x9f,base+{SAVE_OFFSET});a.long(0xbf,base+1+len(SAVE));E(0x49,0x39);st(SUM);a.long(0xbf,base+2+len(SAVE));E(0x49,0x93);st(XOR)\n"
    for i,p in enumerate(FIELDS,1):code+=f"    W(0xad,{p});a.long(0x9f,base+{SAVE_OFFSET+i});E(0x18,0x65,SUM);st(SUM);W(0xad,{p});E(0x45,XOR);st(XOR)\n"
    code+=f"    ld(SUM);a.long(0x9f,base+{SAVE_OFFSET+7});ld(XOR);a.long(0x9f,base+{SAVE_OFFSET+8});imm(0xe6);a.long(0x9f,base+{SAVE_OFFSET});E(0x60)\n"
    code+=f"    L('life_load');call('life_defaults');a.long(0xbf,base+{SAVE_OFFSET});cmp(0xe6);R(0xf0,'life_load_check');E(0x60);L('life_load_check');a.long(0xbf,base+1+len(SAVE));E(0x49,0x39);st(SUM);a.long(0xbf,base+2+len(SAVE));E(0x49,0x93);st(XOR)\n"
    for i,p in enumerate(FIELDS,1):
        code+=f"    a.long(0xbf,base+{SAVE_OFFSET+i});"+(f"cmp(100);R(0x90,'life_load_ok{i}');E(0x60);L('life_load_ok{i}');" if p!=RNG else '')+f"E(0x18,0x65,SUM);st(SUM);a.long(0xbf,base+{SAVE_OFFSET+i});E(0x45,XOR);st(XOR)\n"
    for i,k in ((7,'SUM'),(8,'XOR')):code+=f"    a.long(0xbf,base+{SAVE_OFFSET+i});E(0xc5,{k});R(0xf0,'life_check{i}');E(0x60);L('life_check{i}')\n"
    for i,p in enumerate(FIELDS,1):code+=f"    a.long(0xbf,base+{SAVE_OFFSET+i});sta({p})\n"
    code+="    E(0x60)\n"
    rep("    L('irq');E(0x40)",code+"    L('irq');E(0x40)")
    return s

base.transform=transform


def maps(rom):
    p=base.m29.MAPBANK*0x8000+8*2048
    template=bytearray(rom[p:p+2048])
    def screen(title,rows):
        a=bytearray(template)
        for y in range(7,27):a[(y*32+2)*2:(y*32+30)*2]=base.m29.words('',28,6)
        for y,t,pal in [(7,title,7),*rows]:
            assert len(t)<=28,(y,t)
            a[(y*32+2)*2:(y*32+30)*2]=base.m29.words(t,28,pal)
        return a
    sim=screen('MY SIM / LIFE RECORD',[(9,'COMPLETED SHIFTS',6),(10,'STUDY SKILL',6),(11,'SOCIAL BOND',6),(12,'ARRESTS',6),(13,'DAYS SERVED',6),(14,'HOUSEHOLD SIZE',6),(15,'SHIFT PAY / JENES',6),(16,'RANKS: 4 / 10 / 20 SHIFTS',6),(17,'STUDY: 0 / 2 / 4 FOR RANKS',6),(18,'A CALL FRIEND / REST -1',7),(19,'Y INVITE / 3 BOND',7),(20,'AT YOUR OWN HOME ONLY',6),(21,'8 HOUSEHOLD / 10 SCREEN MAX',6),(23,'B BACK / SAVE IN PAUSE',6)])
    results=[]
    for title,rows in [('RISK RESULT / SUCCESS',('UP TO 12 JENES RECEIVED','NO ARREST THIS TIME')),('RISK RESULT / CAUGHT',('FINED UP TO 6 JENES','ONE ARREST ON YOUR RECORD')),('RISK RESULT / PRISON',('SENTENCE SERVED / 3 DAYS','FINED UP TO 12 JENES','REST WASH AND FUN REDUCED','NO PLAYABLE PRISON MAP'))]:
        results.append(screen(title,[(10+i*2,t,6) for i,t in enumerate(rows)]+[(22,'A OR B / RETURN TO BANK',7)]))
    return sim+b''.join(results)

@functools.lru_cache(maxsize=2)
def build(e):
    rom,l=base.build(e);rom=bytearray(rom);l=dict(l)
    assert not any(rom[PAGE:PAGE+0x8000]);assert len(relocated['clock_tiles'])==1800
    for k,o in [('clock_tiles',CLOCK_OFF),('hint_tiles',HINT_OFF)]:
        d=relocated[k];rom[PAGE+o:PAGE+o+len(d)]=d;l[k]=((base.m40.table_bank(e)+1)<<16)|(0x8000+o)
    d=maps(rom);rom[PAGE+MAP_OFF:PAGE+MAP_OFF+len(d)]=d
    d=b''.join(base.m29.words(n,32,7) for n in NOTICES);rom[PAGE+NOTICE_OFF:PAGE+NOTICE_OFF+len(d)]=d
    # Preproject native 16x16 resident poses for four camera views and two
    # time phases. No extra per-actor geometry calls or actor AI frame loops.
    stations=(((13,11),(24,11),(24,18),(13,18),(7,11),(8,18),(18,18)),
              ((14,11),(24,12),(24,17),(12,18),(8,11),(8,17),(17,18)))
    poses=bytearray()
    for phase,coords in enumerate(stations):
        for view in range(4):
            for i,(x,y) in enumerate(coords):
                a=x-y;b=x+y
                px,py=((6*a+102,3*b+18),(-6*b+32,3*a+102),(-6*a+120,-3*b+195),(6*b+190,-3*a+111))[view]
                poses.extend((px&255,py&255,96+4*(i%2),0x30))
            poses.extend((0,240,0,0))
    rom[PAGE+ACTOR_OFF:PAGE+ACTOR_OFF+len(poses)]=poses
    p=base.m29.MAPBANK*0x8000+9*2048+(23*32+2)*2
    rom[p:p+56]=base.m29.words('Y MY SIM / LIFE RECORD',28,7)
    i=6+8;p=m31.MBANKS[i]*0x8000+m31.MADDRS[i]-0x8000+(11*32+3)*2
    rom[p:p+52]=base.m29.words('RISKY JOB / CHANCE',26,7)
    struct.pack_into('<HH',rom,0x7fdc,0xffff,0);cs=sum(rom)&65535;struct.pack_into('<HH',rom,0x7fdc,cs^65535,cs)
    assert sum(rom)&65535==cs
    return rom,l
class Stock:
    @staticmethod
    def build():return build(False)
class Enhanced:
    @staticmethod
    def build():return build(True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out-dir',type=Path,required=True);a=p.parse_args();a.out_dir.mkdir(parents=True,exist_ok=True)
    for n,c in [('stock',Stock),('sa1',Enhanced)]:
        r,l=c.build();(a.out_dir/f'bore1-m45-{n}.sfc').write_bytes(r);print(n,len(r),hashlib.sha256(r).hexdigest(),0xffc0-l['chapter_limits']-8,flush=True)
