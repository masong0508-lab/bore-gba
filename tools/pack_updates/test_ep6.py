"""Exercise the patched EP6 rows with the real C realm simulation.

Inputs are an in-memory full GBA or a base with the upgraded EP6 installed.
Compile the existing kingdom test fixtures in a temp directory. The stock
campaign fixture previously issued ksRoadSet directly to cells on the river,
which the player's movement and ROAD controls cannot do.
"""
import os
from pathlib import Path
import re
import struct
import subprocess
import tempfile

TOOLS = Path(__file__).resolve().parents[1]

CONTROLS = r"""
#define main original_giant_test
#include "test_kinggiant.c"
#undef main
int main(void) {
    const int dir[][2]={{1,0},{0,1},{-1,0},{0,-1}};
    for(int a=0;a<4;a++) for(int sp=1;sp<=7;sp++){
        if(fresh(1,13)!=KSE_OK) return 1;
        int d=S.dim, c=d/2, dx=dir[a][0], dy=dir[a][1], ii=(c+dy)*d+c+dx;
        memset(cells,KT_GRASS,d*d);
        cells[ii]=KT_WATER;
        if(ksInit(&S,&R,B,cells)!=KSE_OK) return 2;
        ksGift(&S,G_CUT,12);
        KHand h={KHM_ROAD};
        KGiant g;
        kgSpawn(&g,&S);
        for(int j=0;j<28;j++){
            kgMove(&g,&S,dx,dy,sp);
            int x=kgCx(&g), y=kgCy(&g);
            if(!ksIsRoad(&S,y*d+x)) khAct(&h,&S,x,y);
            if(cells[ii]!=KT_WATER || x!=c || y!=c) return 3;
        }
        // Positive control. Bypassing the cursor can always build a bridge here.
        if(khAct(&h,&S,c+dx,c+dy)!=KHR_ROAD || cells[ii]!=KT_BRIDGE) return 4;
    }
    return 0;
}
"""

# Deserialize the original ARM layout rather than recompiling kingmis.h for
# the host. Pointer fields are cartridge addresses, never host pointers.
LOAD = r"""
int main(void){
    FILE *f=fopen("missions.bin","rb");
    if(!f || fread(xmKing,404,16,f)!=16) return 42;
    fclose(f);
    CHECK(xmKing[7].t[0].k==QK_KGOOD && xmKing[7].t[0].a==G_CUT && xmKing[7].t[0].n==4,"M8 landing");
    CHECK(xmKing[8].t[2].k==QK_KROAD && xmKing[8].t[2].n==36,"M9 castle roads");
    CHECK(xmKing[11].t[1].k==QK_KGOOD && xmKing[11].t[1].a==G_CLOTH && xmKing[11].t[1].n==12,"M12 sails");
    CHECK(xmKing[11].t[2].k==QK_KDELIV && xmKing[11].t[2].n==60,"M12 cargo");
    CHECK(xmKing[8].pay==65 && xmKing[11].pay==75 && xmKing[13].pay==85,"campaign rewards");
    for(int ch=0;ch<16;ch++) for(int t=0;t<3;t++){
        CHECK(xmKing[ch].t[t].k!=QK_KBRIDGE,"no required water placement");
        CHECK(xmKing[ch].t[t].k && xmKing[ch].t[t].n,"missing task");
    }
"""


def _campaign():
    fixture = (TOOLS / 'test_kingmis.c').read_text()
    changes = [
        ('u8 ar; const char*in,*out;', 'u8 ar; uint32_t in,out;'),
        ('#include "../source/kingmis.h"',
         'static XMs xmKing[16];\n_Static_assert(sizeof(XMs)==404, "ROM stride");'),
        ('int main(void){', LOAD),
        # A player returning at chapter 12 cannot count any prior loads.
        # Reset both the counter and this tick's copy before checking goals.
        ('case 11: break;', 'case 11: S.delivered=0; v[EXK_DELIV]=0; break;'),
        ('CHECK(cur==NM,', 'CHECK(v[EXK_BRIDGE]==0,"no bridges placed"); CHECK(cur==NM,'),
    ]
    for old, new in changes:
        if fixture.count(old) != 1:
            raise ValueError("EP6 simulation fixture changed")
        fixture = fixture.replace(old, new)
    # Only disable the impossible direct placement in the campaign. The
    # independent bridge cost and save/restore tests earlier still run.
    fixture, n = re.subn(r'(?m)^ *if\(\(cur==7\|\|cur==11\).*$', '', fixture)
    if n != 1:
        raise ValueError("EP6 bridge placement fixture changed")
    return fixture


def verify_dispatches(rom, live=False):
    """Play the retail cartridge's kpTrade with the loads printed in the survey.

    Only the display, sound and menu driver are intercepted. The actual Thumb
    code builds the menus, checks stock, applies the seasonal price, adjusts
    both ledgers and returns the message that goes on the kingdom map.
    """
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
    from unicorn.arm_const import (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2,
                                   UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC)

    cart = 0x08000000
    menu = 0x0804870c
    toast = 0x0803a8e8
    stop = 0x08010000
    mem, sim, realm, reply = 0x02018000, 0x02019000, 0x0201a000, 0x0201b000
    wallet = 0x0203d068
    goods = ('WOOD', 'STONE', 'WOOL', 'CRYSTAL', 'PLANKS', 'CUT STONE', 'CLOTH', 'POLISHED')
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    cpu.mem_map(cart, 0x2000000)
    cpu.mem_write(cart, bytes(rom))
    cpu.mem_map(0x02000000, 0x40000)
    cpu.mem_map(0x03000000, 0x8000)
    # Bootstrap the same IWRAM image as crt0 (including the division routines).
    source, iwram, end = struct.unpack_from('<III', rom, 0x1dc)
    cpu.mem_write(iwram, bytes(rom[source - cart:source - cart + end - iwram]))

    def word(addr):
        return struct.unpack('<I', cpu.mem_read(addr, 4))[0]

    def string(addr, size=64):
        return bytes(cpu.mem_read(addr, size)).split(b'\0', 1)[0].decode('ascii')

    selection, notes = [], []
    visit_wants = None
    keys, frames, labels = [], [], []
    preview_available = live

    def interact(uc, addr, size, _):
        if addr == menu:
            title = string(uc.reg_read(UC_ARM_REG_R0))
            assert title == 'THE CARAVAN WANTS ' + visit_wants
            table = uc.reg_read(UC_ARM_REG_R1)
            assert uc.reg_read(UC_ARM_REG_R2) == len(goods) + preview_available, 'caravan stock report row'
            if preview_available:
                assert string(word(table + 32)) == 'ROYAL DISPATCH'
            rows = [string(word(table + i * 4), 40) for i in range(8)]
            assert [row.split('  ')[0] for row in rows] == list(goods)
            assert [row.split('  ')[0] for row in rows if 'WANTED' in row] == [visit_wants]
            uc.reg_write(UC_ARM_REG_R0, selection.pop(0) & 0xffffffff)
        elif addr == toast:
            notes.append(string(uc.reg_read(UC_ARM_REG_R0)))
        elif addr == 0x080279c4:
            assert keys, 'report did not return to the merchant'
            uc.reg_write(UC_ARM_REG_R0, keys.pop(0))
        elif addr == 0x0300072c:
            labels.append(string(uc.reg_read(UC_ARM_REG_R2)))
        elif addr == 0x08027fa8:
            frames.append(labels.copy())
            labels.clear()
        uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))

    # Keys in these tests are merchant menu choices. The cartridge's menu()
    # returns a row for A and -1 for B. Each hook fires only at its entry.
    for addr in (menu, toast, 0x0802c134, 0x0806d26c, 0x0802f1f8, 0x0806de6c):
        cpu.hook_add(UC_HOOK_CODE, interact, begin=addr, end=addr)
    if live:
        for addr in (0x080279c4, 0x08027e08, 0x03000420, 0x0300072c, 0x08027fa8):
            cpu.hook_add(UC_HOOK_CODE, interact, begin=addr, end=addr)

    def trade(day, wanted, inventory, lines):
        nonlocal visit_wants
        selection[:] = [*lines, -1]
        notes.clear()
        frames.clear()
        labels.clear()
        visit_wants = wanted
        cpu.mem_write(mem, struct.pack('<II', sim, realm))
        cpu.mem_write(sim, struct.pack('<I', realm))
        cpu.mem_write(realm + 12, struct.pack('<I', day))
        cpu.mem_write(realm + 20, struct.pack('<8H', *inventory))
        cpu.mem_write(sim + 36, struct.pack('<8i', *inventory))
        cpu.mem_write(wallet, struct.pack('<Q', 100))
        cpu.reg_write(UC_ARM_REG_R0, mem)
        cpu.reg_write(UC_ARM_REG_R1, 0x0201c000)
        cpu.reg_write(UC_ARM_REG_R2, reply)
        cpu.reg_write(UC_ARM_REG_SP, 0x03007800)
        cpu.reg_write(UC_ARM_REG_LR, stop + 1)
        cpu.emu_start(0x0806d6b9, stop, count=300000)
        assert cpu.reg_read(UC_ARM_REG_PC) == stop and not selection
        after = struct.unpack('<8H', cpu.mem_read(realm + 20, 16))
        assert after == struct.unpack('<8i', cpu.mem_read(sim + 36, 32))
        paid = struct.unpack('<Q', cpu.mem_read(wallet, 8))[0] - 100
        return string(word(reply)), paid, sum(inventory) - sum(after)

    # Independently hand-checked market days and receipts. Read both the order
    # and its target directly from the same story pointer the player opens.
    commissions = [(1, 2, 'STONE', 575), (4, 58, 'CLOTH', 2400),
                   (8, 10, 'PLANKS', 1650), (14, 18, 'POLISHED', 4200)]
    routes = 0
    for chapter, day, wanted, target in commissions:
        ptr = word(cart + 0x1aa3610 + (chapter - 1) * 404 + 396)
        pages = string(ptr, 1600).split('|')
        order = next((page for page in pages if 'OPTIONAL DISPATCH' in page), '')
        cargo = re.search(r'LOAD 10 ([A-Z ]+) AND 10 ([A-Z ]+)\.', order)
        assert cargo, f'chapter {chapter} has no dispatch cargo'
        goal = re.search(r'(\d+) GOODS AND (\d+) SIMOLEONS', order)
        assert goal and tuple(map(int, goal.groups())) == (20, target)
        hint = pages[pages.index(order) + 1]
        window = re.search(r'([A-Z]+) FETCH(?:ES)? EXTRA ON DAYS (\d+) TO (\d+), THEN EVERY (\d+) DAYS', hint)
        assert window and window.groups() == (wanted, str(day), str(day + 3), '64')
        lines = [goods.index(good) for good in cargo.groups()]
        inventory = [12] * 8
        receipt = f'SOLD 20 GOODS  +{target} SIMOLEONS'
        for visit_day, picks in ((day, lines), (day + 3, lines[::-1]), (day + 64, lines)):
            assert trade(visit_day, wanted, inventory, picks) == (receipt, target, 20)
            assert len(notes) == 2
        # A short second load sells what's there. The wrong visit pays the
        # ordinary price, a different second line and a cancelled sale miss.
        inventory[lines[1]] = 9
        note, paid, count = trade(day, wanted, inventory, lines)
        assert note != receipt and paid < target and count == 19
        inventory[lines[1]] = 12
        other = 'STONE' if day != 2 else 'PLANKS'
        note, paid, count = trade(2 if day != 2 else 10, other, inventory, lines)
        assert note != receipt and paid < target and count == 20
        substitute = next(i for i in range(8) if i not in lines)
        assert trade(day, wanted, inventory, [lines[0], substitute])[0] != receipt
        assert trade(day, wanted, inventory, []) == ('THE TRADER SHRUGS', 0, 0)
        routes += 7
    results = dict(dispatch_chapters=[row[0] for row in commissions],
                   dispatch_receipts=[row[3] for row in commissions], thumb_trade_routes=routes)
    if live:
        # Sell ten wood, check the actual remaining stock, turn through all
        # four orders both ways and then sell ten stone on the same receipt.
        keys[:] = [1, 0, 16, 0, 16, 0, 16, 0, 16, 0, 32, 0, 2]
        stock = [14, 60000, 0, 10, 9, 11, 10, 4]
        assert trade(5, 'STONE', stock, [0, 8, 1]) == ('SOLD 20 GOODS  +575 SIMOLEONS', 575, 20)
        expected = [
            ('ROAD MARKERS', 'WOOD  HAVE 4  NEED 6', 'STONE  HAVE 60000  READY', 'STONE PREMIUM TODAY'),
            ('STORM SAILS', 'WOOL  HAVE 0  NEED 10', 'CLOTH  HAVE 10  READY', 'CLOTH PREMIUM IN 53 DAYS'),
            ('LOOSE MOORINGS', 'PLANKS  HAVE 9  NEED 1', 'CUT STONE  HAVE 11  READY', 'PLANKS PREMIUM IN 5 DAYS'),
            ('WINTER LANTERNS', 'CRYSTAL  HAVE 10  READY', 'POLISHED  HAVE 4  NEED 6', 'POLISHED PREMIUM IN 13 DAYS'),
        ]
        assert len(frames) == 6 and not keys
        for frame, index in zip(frames, [0, 1, 2, 3, 0, 3], strict=True):
            assert all(line in frame for line in expected[index]), frame
            assert 'THIS RECEIPT  10 GOODS  +200' in frame
        # Re-entering a caravan begins a fresh receipt. A different wanted
        # good opens its own order. Leaving the preview does not sell anything.
        keys[:] = [0, 1]
        assert trade(82, 'POLISHED', stock, [8]) == ('THE TRADER SHRUGS', 0, 0)
        assert len(frames) == 1 and 'WINTER LANTERNS' in frames[0]
        assert 'POLISHED PREMIUM TODAY' in frames[0] and 'THIS RECEIPT  0 GOODS  +0' in frames[0]
        # Historical/absent payloads and any single damaged marker byte must
        # still route the eight original goods directly to the retail trader.
        preview_available = False
        for address, size in [(0x09aa0000, 16), (0x09ab8000, 8)]:
            original = bytes(cpu.mem_read(address, size))
            for i in range(size):
                cpu.mem_write(address + i, bytes([original[i] ^ 1]))
                assert trade(5, 'STONE', stock, [1]) == ('SOLD 10 GOODS  +375 SIMOLEONS', 375, 10)
                cpu.mem_write(address, original)
        results.update(stock_report_frames=7, guard_mutations=24)
    return results


def verify_shared(rom):
    return verify_dispatches(rom, live=True)


def verify_gameplay(rom):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        start = 0x1AA3610
        (root / 'missions.bin').write_bytes(rom[start:start+404*16])
        env = dict(os.environ, ASAN_OPTIONS='detect_leaks=0')
        for name, source in [('controls', CONTROLS), ('campaign', _campaign())]:
            (root / (name + '.c')).write_text(source)
            subprocess.run(['cc', '-I', str(TOOLS), '-O1', '-no-pie',
                            '-fsanitize=address,undefined', '-fno-sanitize-recover=all',
                            name + '.c', '-o', name], cwd=root, check=True)
            run = subprocess.run([str(root / name)], cwd=root, env=env, text=True,
                                 stdout=subprocess.PIPE, timeout=90)
            if run.returncode:
                raise ValueError('EP6 ' + name + ' failed ' + run.stdout[-1200:])
        results = re.findall(r'run (\d+): missions done on days ([\d ]+)\(pop (\d+), working (\d+), (\d+) buildings, (\d+) road cells, (\d+) loads\)', run.stdout)
        if len(results) != 3 or any(len(r[1].split()) != 16 for r in results):
            raise ValueError('EP6 incomplete campaign test')
        return dict(host_campaign_runs=3, chapters_per_run=16, tasks_per_run=48,
                    chapter_12_starting_loads=0, bridges_in_campaign=0,
                    finish_days=[int(row[1].split()[-1]) for row in results],
                    final_population=[int(row[2]) for row in results],
                    directional_steps=784, direct_bridge_controls=28, **verify_dispatches(rom))
