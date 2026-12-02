#!/usr/bin/env python3
"""M46: independent companion needs and relationships in ordinary life."""
import argparse, functools, hashlib, importlib.util, struct, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'milestone45'))
spec=importlib.util.spec_from_file_location('m46_m45',HERE.parent/'milestone45/build_milestone45.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
base=prior.base
m35=prior.m35
ROSTER=0x1ad; N=7; WIDTH=5; SIZE=N*WIDTH
TURN,TIMER,SELECTED,LIMIT=range(ROSTER+SIZE,ROSTER+SIZE+4)
LAST_CARE=LIMIT+1; CARE=0x4200
CARE_NAMES=('NONE','MEAL','REST','WASH','PLAY')
OFFSET=281; MAGIC=0xe7
FLOW=20; MAP=0x3800; NOTICE=0x4000
DEFAULT=(8,8,8,8,1)
NOTICES=('', 'CHATTED / FRIENDSHIP UP', 'SHARED A MEAL / 1 JENE', 'NEED REST TO CHAT', 'NEED 1 JENE', 'ALREADY FULL', 'VISIT YOUR OWN HOME FIRST', 'FRIENDSHIP FULL')
original=base.transform

def transform(s,e):
    s=original(s,e)
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
    bank=base.m40.table_bank(e)+1
    title='BORE 1 SA1' if e else 'BORE 1 ISO'
    rep(f"b'{title} M45'",f"b'{title} M46'")
    rep("L('life_defaults');","L('life_defaults');call('hh_defaults');")
    rep("L('life_load');call('life_defaults');","L('life_load');call('life_defaults');call('slot_x');")
    rep("call('life_save');imm(0xb4)","call('life_save');call('slot_x');call('hh_save');imm(0xb4)")
    rep("call('life_load');call('load_location')","call('life_load');call('slot_x');call('hh_load');call('slot_x');call('load_location')")
    rep("L('opt_need_run')","L('opt_need_run');call('hh_quantum')")
    rep(f"sta({prior.BOND});E(0xe6,FAMILY);imm(5)",f"sta({prior.BOND});ld(FAMILY);E(0x3a);call('hh_index');call('hh_init_one');ld(FAMILY);E(0x3a,0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);imm(0);W(0x9d,{LAST_CARE});E(0xe6,FAMILY);imm(5)")
    rep("L('life_draw');reg(0x2100,128)","L('life_draw');W(0xad,288);cmp(20);R(0xd0,'hh_old_draw');jmp('hh_draw');L('hh_old_draw');reg(0x2100,128)")
    rep("L('life_tick');W(0xad,288);cmp(19)","L('life_tick');W(0xad,288);cmp(20);R(0xd0,'hh_old_tick');jmp('hh_tick');L('hh_old_tick');cmp(19)")
    rep("L('life_social');ld(EL);E(0x29,128)",f"L('life_social');ld(EL);E(0x29,64);R(0xf0,'hh_old_social');call('hh_limit');R(0xd0,'hh_open');imm(7);jmp('life_notice');L('hh_open');reg({SELECTED},0);imm(20);jmp('flow_show');L('hh_old_social');ld(EL);E(0x29,128)")
    # Cap, index conversion, initialization and one bounded companion turn.
    code=f'''
    L('hh_limit');ld(FAMILY);cmp(2);R(0xb0,'hh_nonzero');imm(0);R(0x80,'hh_limit_store');L('hh_nonzero');cmp(9);R(0x90,'hh_limit_dec');imm(8);L('hh_limit_dec');E(0x3a);L('hh_limit_store');sta({LIMIT});E(0x60)
    L('hh_index');st(TMP);E(0x0a,0x0a,0x18,0x65,TMP,0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20,0x60)
    L('hh_init_one');{''.join(f'imm({v});W(0x9d,{ROSTER+i});' for i,v in enumerate(DEFAULT))}E(0x60)
    L('hh_defaults');reg({TURN},0);reg({TIMER},0);reg({SELECTED},0);W(0xa2,0);L('hh_default_loop');call('hh_init_one');E(0xe8,0xe8,0xe8,0xe8,0xe8);W(0xe0,{SIZE});R(0xd0,'hh_default_loop');W(0xa2,0);imm(0);L('hh_clear_care');W(0x9d,{LAST_CARE});E(0xe8);W(0xe0,{N});R(0xd0,'hh_clear_care');E(0x60)
    L('hh_quantum');ld(SCENE);cmp(2);R(0xb0,'hh_quantum_done');call('hh_limit');R(0xf0,'hh_quantum_done');W(0xad,{base.NEED});cmp(2);R(0xf0,'hh_quantum_step');W(0xad,{TIMER});E(0x49,1);sta({TIMER});R(0xd0,'hh_quantum_done');L('hh_quantum_step');W(0xad,{LIMIT});st(TMP);W(0xad,{TURN});E(0xc5,TMP);R(0x90,'hh_turn_valid');imm(0);L('hh_turn_valid');sta({TURN});call('hh_index');call('hh_needs');st(TMP);W(0xad,{TURN});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);ld(TMP);W(0x9d,{LAST_CARE});W(0xad,{LIMIT});st(TMP);W(0xad,{TURN});E(0x1a,0xc5,TMP);R(0x90,'hh_turn_next');imm(0);L('hh_turn_next');sta({TURN});L('hh_quantum_done');E(0x60)
    L('hh_needs');
'''
    for i in range(4):
        code+=f"    W(0xbd,{ROSTER+i});R(0xf0,'hh_depleted{i}');E(0x3a);W(0x9d,{ROSTER+i});L('hh_depleted{i}')\n"
    # One urgent need is restored per turn, priority food/rest/wash/fun.
    for i in range(4):
        code+=f"    W(0xbd,{ROSTER+i});cmp(3);R(0xb0,'hh_next_need{i}');imm(6);W(0x9d,{ROSTER+i});imm({i+1});E(0x60);L('hh_next_need{i}')\n"
    code+=f'''
    imm(0);E(0x60)
    L('hh_draw');reg(0x2100,128);reg(0x4304,{bank});addr(0);E(0xc2,0x20);W(0xa9,{0x8000+MAP});sta(0x4302);W(0xa9,1792);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);call('hh_numbers');jmp('unblank')
    L('hh_numbers');addr(9*32+24);W(0xad,{SELECTED});E(0x18,0x69,2);call('number');addr(10*32+24);ld(FAMILY);cmp(9);R(0x90,'hh_number_count');imm(8);L('hh_number_count');call('number');
'''
    for i in range(5):code+=f"    addr({12+i}*32+24);W(0xad,{SELECTED});call('hh_index');W(0xbd,{ROSTER+i});call('number')\n"
    code+=f'''
    addr(17*32+20);reg(0x4304,{bank});W(0xad,{SELECTED});E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,{LAST_CARE});E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,{0x8000+CARE});sta(0x4302);W(0xa9,16);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);E(0x60)
    L('hh_tick');ld(EH);E(0x29,0x90);R(0xf0,'hh_select');imm(18);jmp('flow_show');L('hh_select');call('hh_limit');R(0xd0,'hh_nav');imm(18);jmp('flow_show');L('hh_nav');ld(EH);E(0x29,12);cmp(8);R(0xd0,'hh_down');W(0xad,{SELECTED});R(0xd0,'hh_up_dec');W(0xad,{LIMIT});L('hh_up_dec');E(0x3a);R(0x80,'hh_nav_set');L('hh_down');cmp(4);R(0xd0,'hh_action');W(0xad,{LIMIT});st(TMP);W(0xad,{SELECTED});E(0x1a,0xc5,TMP);R(0x90,'hh_nav_set');imm(0);L('hh_nav_set');sta({SELECTED});call('hh_numbers');imm(0);jmp('hh_notice')
    L('hh_action');ld(EL);E(0x29,192);R(0xd0,'hh_action_pressed');E(0x60);L('hh_action_pressed');call('life_home_check');R(0x90,'hh_own');imm(6);jmp('hh_notice');L('hh_own');W(0xad,{SELECTED});call('hh_index');ld(EL);E(0x29,128);R(0xf0,'hh_meal');W(0xbd,{ROSTER+4});cmp(8);R(0x90,'hh_chat_rest');imm(7);jmp('hh_notice');L('hh_chat_rest');ld(REST);R(0xd0,'hh_chat');imm(3);jmp('hh_notice');L('hh_chat');E(0xc6,REST);W(0xbd,{ROSTER+4});E(0x1a);W(0x9d,{ROSTER+4});W(0xbd,{ROSTER+3});cmp(8);R(0xb0,'hh_chat_done');E(0x1a);W(0x9d,{ROSTER+3});L('hh_chat_done');imm(1);R(0x80,'hh_changed')
    L('hh_meal');W(0xbd,{ROSTER});cmp(8);R(0x90,'hh_meal_money');imm(5);jmp('hh_notice');L('hh_meal_money');ld(CASH);R(0xd0,'hh_feed');imm(4);jmp('hh_notice');L('hh_feed');E(0xc6,CASH);imm(8);W(0x9d,{ROSTER});imm(2);L('hh_changed');sta({prior.RESULT});call('hh_numbers');dirty();W(0xad,{prior.RESULT});jmp('hh_notice')
    L('hh_notice');st(TMP);addr(24*32+2);reg(0x4304,{bank});ld(TMP);E(0xc2,0x20);W(0x29,255);E(0x0a,0x0a,0x0a,0x0a,0x0a,0x0a,0x18);W(0x69,{0x8000+NOTICE});sta(0x4302);W(0xa9,56);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);E(0x60)
    L('hh_save');imm(0);a.long(0x9f,base+{OFFSET});a.long(0xbf,base+1+len(SAVE));E(0x49,0x67);st(SUM);a.long(0xbf,base+2+len(SAVE));E(0x49,0xd2);st(XOR);W(0xa0,0)
    L('hh_save_loop');W(0xb9,{ROSTER});a.long(0x9f,base+{OFFSET+1});E(0x18,0x65,SUM);st(SUM);W(0xb9,{ROSTER});E(0x45,XOR);st(XOR);E(0xe8,0xc8);W(0xc0,{SIZE});R(0xd0,'hh_save_loop');ld(SUM);a.long(0x9f,base+{OFFSET+1});ld(XOR);a.long(0x9f,base+{OFFSET+2});call('slot_x');imm({MAGIC});a.long(0x9f,base+{OFFSET});E(0x60)
    L('hh_load');a.long(0xbf,base+{OFFSET});cmp({MAGIC});R(0xf0,'hh_load_start');E(0x60);L('hh_load_start');a.long(0xbf,base+1+len(SAVE));E(0x49,0x67);st(SUM);a.long(0xbf,base+2+len(SAVE));E(0x49,0xd2);st(XOR);W(0xa0,0)
    L('hh_check_loop');a.long(0xbf,base+{OFFSET+1});cmp(9);R(0x90,'hh_check_byte');E(0x60);L('hh_check_byte');E(0x18,0x65,SUM);st(SUM);a.long(0xbf,base+{OFFSET+1});E(0x45,XOR);st(XOR);E(0xe8,0xc8);W(0xc0,{SIZE});R(0xd0,'hh_check_loop');a.long(0xbf,base+{OFFSET+1});E(0xc5,SUM);R(0xd0,'hh_load_done');a.long(0xbf,base+{OFFSET+2});E(0xc5,XOR);R(0xd0,'hh_load_done');call('slot_x');W(0xa0,0);L('hh_copy_loop');a.long(0xbf,base+{OFFSET+1});W(0x99,{ROSTER});E(0xe8,0xc8);W(0xc0,{SIZE});R(0xd0,'hh_copy_loop');L('hh_load_done');E(0x60)
'''
    rep("    L('irq');E(0x40)",code+"    L('irq');E(0x40)")
    return s

@functools.lru_cache(maxsize=2)
def build(e):
    base.transform=transform
    try:r,l=prior.build(e)
    finally:base.transform=original
    r=bytearray(r);l=dict(l)
    page=prior.PAGE
    assert not any(r[page+MAP:page+CARE+16*len(CARE_NAMES)])
    a=bytearray(r[page+prior.MAP_OFF:page+prior.MAP_OFF+2048])
    def put(y,t,pal=6):
        assert len(t)<=28
        a[(y*32+2)*2:(y*32+30)*2]=base.m29.words(t,28,pal)
    for y in range(7,27):put(y,'')
    for y,t in ((7,'HOUSEHOLD / INDIVIDUAL NEEDS'),(9,'HOUSEMATE NUMBER'),(10,'HOUSEHOLD SIZE'),(12,'FOOD'),(13,'REST'),(14,'CLEAN'),(15,'FUN'),(16,'FRIENDSHIP'),(17,'LAST SELF CARE'),(18,'NEEDS 0-8 / SELF CARE'),(19,'A CHAT / REST -1'),(20,'X SHARE MEAL / 1 JENE'),(21,'UP DOWN CHOOSE HOUSEMATE'),(22,'AT YOUR OWN HOME TO HELP'),(23,'B BACK / SAVE IN PAUSE')):put(y,t,7 if y in (7,19,20,21) else 6)
    r[page+MAP:page+MAP+2048]=a
    r[page+NOTICE:page+NOTICE+512]=b''.join(base.m29.words(n,32,7) for n in NOTICES)
    r[page+CARE:page+CARE+16*len(CARE_NAMES)]=b''.join(base.m29.words(n,8,7) for n in CARE_NAMES)
    p=page+prior.NOTICE_OFF+7*64;assert not any(r[p:p+64]);r[p:p+64]=base.m29.words('NO HOUSEMATES YET',32,7)
    p=page+prior.MAP_OFF+(22*32+2)*2;r[p:p+56]=base.m29.words('X HOUSEMATES / NEEDS',28,7)
    struct.pack_into('<HH',r,0x7fdc,0xffff,0);cs=sum(r)&65535;struct.pack_into('<HH',r,0x7fdc,cs^65535,cs)
    assert sum(r)&65535==cs and l['chapter_limits']+8<0xffc0
    return r,l
class Stock:
    @staticmethod
    def build():return build(False)
class Enhanced:
    @staticmethod
    def build():return build(True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out-dir',type=Path,required=True);a=p.parse_args();a.out_dir.mkdir(parents=True,exist_ok=True)
    for n,c in [('stock',Stock),('sa1',Enhanced)]:
        r,l=c.build();(a.out_dir/f'bore1-m46-{n}.sfc').write_bytes(r);print(n,len(r),hashlib.sha256(r).hexdigest(),0xffc0-l['chapter_limits']-8,flush=True)
