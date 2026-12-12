"""Bortua Fighter, for the published 9 Dec GBA build only.

Offsets are file offsets of data in the EP4 linker section. All gameplay code,
frame indices, save offsets, mission IDs and task bits stay intact. The only
branch change is the optional EP5 mode picker, gated on its signature.
The two pause menus and five stories originally pointed to shared strings.
Give them local copies, so the corresponding base bytes can stay frozen.
"""
from ast import literal_eval
from hashlib import sha256
from pathlib import Path
import re
import struct
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
START, END, FREE = 0x18E0000, 0x1A20000, 0x19E9220
ORIGINAL = '0147ffcbe772a35df7922ded014f09cd4b01f5ca89b2a48650eb5be68b3f6170'
GBA = 0x8000000
LADDER, ARCADE, REACH, BALLZ, WINDUP = 0x18E3D58, 0x18E3E0C, 0x18E42F0, 0x18E5310, 0x18E5370
MISSIONS = 0x19E8A38

# BfWho, 20 bytes. Name, power %, speed, AI level, top + bottom RGB555.
# Defensive rolls repeat *each step* of windup. At d=9 the old boss got a
# 95% Arcade guard roll on each step. Ease the late wall, vary movement and
# give the two heavyweights separate identities as a fast brawler and a slow bruiser.
RIVALS = (
    ('AKIRA YAWNKI',    90, 15, 0, (29,29,28), ( 7,12,19)),
    ('PAI CHAN-MEH',    88, 20, 1, ( 4,21,26), ( 3, 7,18)),
    ('LAU SNOOZE',     105, 16, 2, (30,24,10), (10, 7,13)),
    ('WOLF HAWKYAWN',  114, 15, 3, (25, 6, 8), ( 5, 7,14)),
    ('JEFFRY MCSNORE', 128, 12, 2, (31,16, 3), ( 5, 8, 9)),
    ('KAGE-MARU-ZZZ',   96, 22, 4, (16, 9,26), ( 6, 5,12)),
    ('SARAH BORYANT',  106, 20, 5, (27, 6,14), ( 8, 4,12)),
    ('JACKY BORYANT',  118, 17, 5, ( 3,10,14), ( 6,22,17)),
    ('BORAL',          125, 19, 6, None, None),  # chrome comes from bfPalMake
)
# BfMv / BzMv. Windup, active, recovery, damage, stun, push. Keep hit level
# and 2D sprite selection. 3D adds reach and angular half width (256/turn).
# Keep the throw entry radius, throw arc duration and fixed air timing in
# sync with the compiler's constant-folded paths.
MOVES = {
    'JAB':       ( 3,3, 7, 6,12, 2),
    'KICK':      ( 6,4,11,10,17, 4),
    'LOW JAB':   ( 4,3, 8, 5,11, 2),
    'SWEEP':     ( 7,4,13, 9,19, 5),
    'BORE PALM': ( 8,4,14,14,23,13),
    'SPIN KICK': (11,5,17,16,25,10),
    'THROW':     ( 4,2,20,17,40,14),
    'JUMP KICK': ( 4,8, 6,10,16, 5),
}
SPATIAL = {'JAB': (950,23), 'KICK': (1200,35), 'BORE PALM': (1070,30),
           'SPIN KICK': (1250,82), 'THROW': (700,45), 'JUMP KICK': (1090,42)}

# Additional journal pages, one coaching beat and one scene after each win.
CHAPTERS = (
    ('THE VIRAL VIDEO',
     'Face the challenger and hold L as the swing starts. The white flash is your parry window. Let go and try again if you raised your guard too soon.',
     'Skeeter uploads the slow motion replay. He misses the parry completely. You can see his thumb in perfect detail.'),
    ('TRAINING MONTAGE',
     'Use R at the GYM counter to LIFT WEIGHTS. SWIM LAPS at the POOL. Either workout builds Body, so do both once and swim the rest for less cash.',
     'Your locker has a note in it. WHEN YOU GET YOUR BREATH BACK, TRY THE MACHINE BY THE EXIT. It is signed NAN.'),
    ('THE CABINET',
     'Pick BORTUA FIGHTER at the arcade. Beat THREE RIVALS in either mode. Win TWO ROUNDS per match. Press START during a fight for the move list.',
     'Three names down. A note drops from the coin slot. On it is a drawing of Master Ume and the worst directions to the dojo you have ever seen.'),
    ('SPECIAL MOVES',
     'Visit the DOJO, then find a challenger. With SPECIAL charged, hold L, tap DOWN twice and press R close by for a spin kick. It has to connect.',
     'The biscuit snaps in half. A note tumbles out. BORAL IS CHROME, it says. Below that, in smaller letters, PLEASE BUY MORE BISCUITS.'),
    ('BORTUA CHAMPION',
     'BORAL is on her card. Clear all nine stages in ARCADE or BALLZ. Press A + B up close to beat her guard. A on the countdown retries the same rival. Win three street fights too.',
     'NAN sends you a photo. Ume has the rest of your biscuit. His mum just set a new record. NAN.'),
)
# Two columns on the pause cards. Keep all twelve original controls per mode.
HELP = (
    (0x18E3AF8, 0xFA17F4, {
        0:'A|JAB HIGH / FAST', 1:'FWD + A|BORE PALM / PUSH', 2:'B|KICK MID',
        3:'BACK + B|SPIN KICK HIGH', 4:'DOWN + A|LOW JAB / DUCK',
        5:'DOWN + B|SWEEP LOW', 6:'A + B|THROW VS GUARD',
        7:'UP|JUMP OVER LOWS', 9:'L OR R|GUARD HIGH / MID',
        11:'>FWD FACES RIVAL   BACK MOVES AWAY'}),
    (0x18E7FB0, 0xFA1824, {
        0:'A|JAB STRAIGHT', 1:'TOWARD + A|BORE PALM / PUSH',
        2:'B|LONG KICK', 3:'AWAY + B|WIDE SPIN KICK',
        4:'A + B|THROW VS GUARD', 7:'R|GUARD THE FRONT',
        11:'>CIRCLE A JAB   GUARD A SPIN'}),
)


def _word(buf, at):
    return struct.unpack_from('<I', buf, at)[0] - GBA


def _name(buf, at):
    p = _word(buf, at)
    return buf[p:buf.index(0, p)].decode('ascii')


def _need(condition, detail):
    if not condition:
        raise ValueError('EP4 ' + detail)


def _widths():
    f = (ROOT / 'source/fontdata.h').read_text()
    chars = literal_eval(re.search(r'^#define FNT_CHARS (.*)$', f, re.M)[1])
    widths = re.findall(r'\d+', re.search(r'fa_s\[\d+\]=\{([^}]+)', f)[1])
    return {**dict(zip(chars, map(int, widths))), ' ': 3}


# EP5 is an optional payload in an otherwise blank part of EP4. An EP4-only
# build still calls the same two-choice menu with the very same arguments.
GATE, BONUS = 0x19EAF00, 0x19EB000
MENU_CALL, MENU = 0x18E8348, 0x18E8468


def _bl(at, target):
    # ARM7TDMI Thumb-1 BL uses PC+4 and a signed 22-bit halfword displacement.
    d = target - (at + 4)
    _need(not (d & 1) and -(1 << 22) <= d < 1 << 22, 'branch range')
    return struct.pack('<HH', 0xf000 | ((d >> 12) & 2047), 0xf800 | ((d >> 1) & 2047))


def _bonus_menu(rom):
    _need(rom[MENU_CALL:MENU_CALL+4] == _bl(MENU_CALL, MENU), 'menu call')
    opts = _word(rom, 0x18E8368)
    _need([_name(rom, opts+4*i) for i in range(2)] ==
          ['ARCADE MODE   2D', 'BALLZ MODE   3D'], 'mode choices')

    # Thumb wrapper for the call to menu() inside bfModePick. r0, r1, r2
    # arrive as title, original items, count=2. Keep the caller's r4 and
    # stack alignment. Only a full eight-byte marker enables the third row.
    buf = bytearray(struct.pack('<13H',
        0xb510,                   # 00 push {r4,lr}
        0x4b0b,                   # 02 ldr r3,[pc,#44]  -> 30
        0x681b, 0x4c0b, 0x42a3,   # 04 ldr r3,[r3] / ldr r4,=BORE / cmp r3,r4
        0xd10d,                   # 0a bne original (28)
        0x4b08, 0x685b, 0x4c09,   # 0c reload ptr / second word / ldr r4,=5GBA
        0x42a3, 0xd108,           # 12 cmp r3,r4 / bne original (28)
        0x4909, 0x2203))          # 16 ldr r1,=three_items / movs r2,#3
    buf += _bl(GATE+0x1a, MENU)
    buf += struct.pack('<HH', 0x2802, 0xd104)  # 1e cmp r0,#2 / bne return (2c)
    buf += _bl(GATE+0x22, BONUS+8)             # Thumb entry at 099EB009
    buf += struct.pack('<H', 0xe013)           # 26 branch to bonus exit (50)
    # Return directly after the bonus. Absent path calls the original menu.
    buf += _bl(GATE+0x28, MENU)
    buf += struct.pack('<HH', 0xbd10, 0x46c0)  # 2c pop {r4,pc} / aligned pool
    buf += struct.pack('<I8sI', GBA+BONUS, b'BORE5GBA', GBA+GATE+0x40)
    buf += rom[opts:opts+8] + struct.pack('<I', GBA+GATE+0x58)
    buf += struct.pack('<6H', 0x46c0, 0x46c0, 0x2000, 0x43c0, 0xbd10, 0x46c0)
    buf += b'EP5 NIGHT SHIFT\x00'
    _need(len(buf) < BONUS-4-GATE, 'bonus gate space')
    rom[GATE:GATE+len(buf)] = buf
    rom[MENU_CALL:MENU_CALL+4] = _bl(MENU_CALL, GATE)


def apply(rom):
    _need(sha256(rom[START:END]).hexdigest() == ORIGINAL, 'requires December 9 slot')
    widths = _widths()
    used = FREE

    def fit(line, limit):
        return sum(widths[c] for c in line) <= limit

    def store(data):
        nonlocal used
        pos = (used + 3) & ~3
        used = pos + len(data)
        _need(used <= GATE and rom[pos:used] == b'\xff'*len(data), 'allocation')
        rom[pos:used] = data
        return GBA + pos

    def string(s):
        return store(s.encode('ascii') + b'\0')

    for i, (name, power, speed, ai, top, bottom) in enumerate(RIVALS):
        p = LADDER + i * 20
        _need(_name(rom, p) == name, 'ladder order')
        for j, color in enumerate((top, bottom)):
            if color:
                r, g, b = color
                struct.pack_into('<H', rom, p + 6 + j*2, r | g << 5 | b << 10)
        rom[p+16:p+19] = bytes((power, speed, ai))

    for base, names in ((ARCADE, list(MOVES)[:-1]), (BALLZ, list(SPATIAL))):
        for i, name in enumerate(names):
            p = base + 16*i
            _need(_name(rom, p) == name, 'move order')
            rom[p+4:p+10] = bytes(MOVES[name])
            if base == BALLZ:
                struct.pack_into('<HB', rom, p+12, *SPATIAL[name])

    # bfStep selects a close throw out to BF_SEP+8=42. Previously bfLand
    # rejected 41 and 42 because the single active frame reached only 32+8.
    _need(rom[REACH+40] == 32, 'throw frame')
    rom[REACH+40] = 34
    # Previously the 3D special windups jumped straight to the contact pose.
    # Reuse guard, chambered kick and guard as the three anticipation keys.
    _need(rom[WINDUP:WINDUP+6] == bytes((2,4,6,7,8,4)), 'pose indices')
    rom[WINDUP+2:WINDUP+5] = bytes((1,4,1))

    for hook, old, replacements in HELP:
        _need(_word(rom, hook) == old, 'move list')
        entries = list(struct.unpack_from('<12I', rom, old))
        for i, row in replacements.items():
            if row.startswith('>'):
                _need(fit(row[1:], 218), row)
            else:
                k, v = row.split('|')
                _need(fit(k, 82) and fit(v, 128), row)
            entries[i] = string(row)
        struct.pack_into('<I', rom, hook, store(struct.pack('<12I', *entries)))
    for hook, old, new in (
        (0x18E26BC, 'A FIGHT   B QUIT', 'A FIGHT   B QUIT   START MOVES IN FIGHT'),
        (0x18E77D0, 'A FIGHT   B QUIT', 'A FIGHT   B QUIT   SELECT CAMERA IN FIGHT'),
        (0x18E3ABC, 'A CONTINUE   B GIVE UP', 'A RETRY THIS RIVAL   B GIVE UP'),
        (0x18E830C, 'A CONTINUE   B GIVE UP', 'A RETRY THIS RIVAL   B GIVE UP'),
    ):
        _need(_name(rom, hook) == old and fit(new, 234), 'card ' + new)
        struct.pack_into('<I', rom, hook, string(new))

    for i, (name, intro, outro) in enumerate(CHAPTERS):
        p = MISSIONS + 404*i
        _need(rom[p:p+28].split(b'\0')[0].decode() == name, 'mission order')
        for off, page in ((396, intro), (400, outro)):
            # exWrap uses at most 8 lines of 54 glyphs each, 204 px wide.
            whole = _name(rom, p+off) + '|' + page
            for part in page.split('|'):
                lines, line = 1, ''
                for word in part.split():
                    trial = (line + ' ' + word).strip()
                    _need(len(trial) <= 54 or not fit(trial[:54], 204), 'story buffer ' + trial)
                    if fit(trial, 204):
                        line = trial
                    else:
                        line = word
                        lines += 1
                _need(lines <= 8, 'story height')
            struct.pack_into('<I', rom, p+off, string(whole))

    _bonus_menu(rom)
    return dict(optional_ep5_menu=True, rivals=len(RIVALS), two_d_moves=7, three_d_moves=6,
                arcade_throw_max_px=42, special_windups=3, new_story_pages=10,
                move_lists=2, card_prompts=4, added_bytes=used-FREE)


def verify_gate(rom):
    """Optional Thumb-level dispatch test using Unicorn. Stub only callees."""
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
    from unicorn.arm_const import (UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC,
                                   UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2,
                                   UC_ARM_REG_R4)

    destinations = {0: 0x098E226C, 1: 0x098E7420, 2: GBA + BONUS + 8}
    stop = 0x08010000
    cases = 0
    sig = b'BORE5GBA'
    for mark in [b'\xff'*8, sig] + [sig[:i]+b'?'+sig[i+1:] for i in range(8)]:
        n = 3 if mark == sig else 2
        for choice in range(-1, n):
            uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
            uc.mem_map(GBA, 0x2000000)
            uc.mem_write(GBA + START, bytes(rom[START:BONUS]))
            uc.mem_write(GBA + BONUS, mark)
            uc.mem_map(0x03000000, 0x8000)
            uc.reg_write(UC_ARM_REG_SP, 0x03007800)
            uc.reg_write(UC_ARM_REG_LR, stop+1)
            uc.reg_write(UC_ARM_REG_R4, 123456)
            seen = []

            def monitor(cpu, address, size, _):
                if address == GBA + MENU:
                    _need(cpu.reg_read(UC_ARM_REG_R2) == n, 'option count')
                    _need(cpu.reg_read(UC_ARM_REG_R0) == 0x08F7F47C, 'title')
                    table = cpu.reg_read(UC_ARM_REG_R1)
                    names = [_name(rom, table - GBA + 4*i) for i in range(n)]
                    _need(names == ['ARCADE MODE   2D', 'BALLZ MODE   3D',
                                    'EP5 NIGHT SHIFT'][:n], 'options')
                    result = choice
                elif address in destinations.values():
                    result = 0  # bonus void return must never launch Arcade
                else:
                    return
                seen.append(address)
                cpu.reg_write(UC_ARM_REG_R0, result & 0xffffffff)
                cpu.reg_write(UC_ARM_REG_PC, cpu.reg_read(UC_ARM_REG_LR))

            uc.hook_add(UC_HOOK_CODE, monitor)
            uc.emu_start(0x098E8341, stop, count=100)
            _need(uc.reg_read(UC_ARM_REG_PC) == stop, 'menu return')
            _need(uc.reg_read(UC_ARM_REG_SP) == 0x03007800, 'menu stack')
            _need(uc.reg_read(UC_ARM_REG_R4) == 123456, 'saved r4')
            _need(seen == [GBA+MENU] + ([] if choice == -1 else [destinations[choice]]),
                  'menu route')
            cases += 1
    return {'thumb_menu_routes': cases}


def verify_gameplay(rom):
    """Compile actual combat routines on the host with tables from the target."""
    source = ROOT / 'source'
    core = (source / 'bortua3dcore.h').read_text()
    arcade = (source / 'bortua.h').read_text()
    art = (source / 'bortuaart.h').read_text()
    test = (ROOT / 'tools/test_bortua3d.c').read_text()

    def rows(table, n, stride, layout):
        items = []
        for i in range(n):
            p = table + i*stride
            # Keep generated C free of unvalidated identifiers or names.
            vals = struct.unpack_from(layout, rom, p+4)
            items.append('{"move",' + ','.join(map(str, vals)) + '}')
        return ','.join(items)

    def replace(text, name, body):
        a = text.index('{', text.index(' ' + name + '[')) + 1
        return text[:a] + body + text[text.index('};', a):]

    def region(text, start, end):
        a = text.index(start)
        return text[a:text.index(end, a)]

    core = replace(core, 'bzMv', rows(BALLZ, 6, 16, '<7BxHB'))
    core = replace(core, 'bzMvA', ','.join(map(str, rom[WINDUP:WINDUP+6])))
    arcade = replace(arcade, 'bfMv', rows(ARCADE, 7, 16, '<11B'))
    arcade = replace(arcade, 'bfLadder', rows(LADDER, 9, 20, '<5H5B'))
    art = replace(art, 'bfaReach', ','.join(map(str, struct.unpack_from('<93b', rom, REACH))))
    test = test.replace('#include "../source/bortua3dcore.h"', core)
    # The retained renderer tests now include the immutable visual helpers.
    # Embed the real header alongside the core in the temporary fixture.
    visual_include = '#include "../source/bortua3dvisual.h"'
    if visual_include in test:
        test = test.replace(visual_include, (source / 'bortua3dvisual.h').read_text())
    test = test.replace('int main(void){', 'int core_tests(void){')
    # The stock ring-out test assumes a 15 HP palm. Require 14 here, and
    # keep its fall, velocity, pose and frame checks completely intact.
    _need(test.count('b.hp==85') == 1, 'palm HP assertion')
    test = test.replace('b.hp==85', 'b.hp==86')
    test += r"""
#include <assert.h>
typedef signed char s8;
#define EWRAM_BSS
enum {K_A=1, K_B=2, K_RIGHT=16, K_LEFT=32, K_UP=64, K_DOWN=128, K_R=256, K_L=512};
#define sfxPlay(x) ((void)0)
#define voxSay(a,b) ((void)0)
#define slCat(x,y) ((void)0)
#define bfTauntStep(a,b) abort()
#define bfPickFr(a) ((void)0)
"""
    test += art.split('__asm__')[0]
    test += region(arcade, '#define BF_SLOT0', '#define R_BG2X')
    test += region(arcade, 'enum { MV_PUNCH', '// ---- colours')
    test += region(arcade, 'static int bfDist(', '// ---- THE MOON')
    test += region(arcade, 'static void bfStep(', 'static u16 bfAi(')
    test += r"""
int main(void) {
    if (core_tests()) return 1;
    int arc=0, ko=0;
    for (int s=0;s<9;s++) {
        const BfWho *r=&bfLadder[s];
        for (int mv=0;mv<MV_N;mv++) {
            const BfMv *m=&bfMv[mv];
            for (int t=0;t<m->start+m->act+m->rec;t++) {
                int fr=bfAtkFr(m,t);
                assert(fr>=m->an && fr<m->an+m->n && fr<BFA_NFR);
            }
            for (int d=34;d<=50;d++) {
                Bf a={.x=80*256,.face=1,.pw=r->pw}, b={.x=(80+d)*256,.face=-1,.hp=100};
                bfF[0]=a; bfF[1]=b;
                if (mv==MV_THROW) {
                    bfStep(bfF,bfF+1,K_A|K_B,K_A|K_B);
                    assert((bfF->mv==MV_THROW)==(d<=42));
                    if (d>42) continue;
                } else bfStart(bfF,mv);
                for (int t=0;t<m->start;t++) bfStep(bfF,bfF+1,0,0);
                assert(bfF[1].hp==100);
                bfStep(bfF,bfF+1,0,0);
                int connects=d<=(mv==MV_THROW?42:bfReach(mv)+BF_BODY);
                assert(bfF[1].hp==100-(connects?m->dmg*r->pw/100:0));
                arc++;
            }
        }
        for (int seed=1;seed<=8;seed++) {
            lr=7919u*seed+37*s;
            Bz a,b; mk(&a,-900,0,64,seed%4);mk(&b,900,0,192,r->d);
            b.pw=r->pw; b.sp=r->sp; b.body=r->body;
            for(int t=0;t<1800;t++) {
                BzIn ia,ib; bzAi(&a,&b,&ia); bzAi(&b,&a,&ib);
                bzStep(&a,&b,&ia); bzStep(&b,&a,&ib);
                assert(a.hp>=0 && a.hp<=100 && b.hp>=0 && b.hp<=100);
                if(a.st==BS_KO || b.st==BS_KO) {ko++; break;}
            }
        }
    }
    assert(ko>0);
    printf("%d Arcade timing and range cases, %d of 72 ladder rounds ended early\n",arc,ko);
    return 0;
}
"""
    with tempfile.TemporaryDirectory(prefix='bortua-') as td:
        d = Path(td)
        feel = (source / 'feel.h').read_text()
        first = feel.index('static const short sinQ')
        last = feel.index('\n', feel.index('static inline int fcos', first))
        (d/'fsin.h').write_text(feel[first:last]+'\n')
        (d/'test.c').write_text(test)
        subprocess.run(['cc','-std=c11','-O1','-fsanitize=undefined',
                        '-fno-sanitize-recover=undefined','test.c','-o','test'], cwd=d, check=True)
        result = subprocess.run([str(d/'test')], check=False, capture_output=True, text=True)
        _need(result.returncode == 0, result.stdout + result.stderr)
        return {'combat_host_tests': result.stdout.strip().splitlines()}
