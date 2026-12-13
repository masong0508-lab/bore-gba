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
                                   UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC,
                                   UC_ARM_REG_R4, UC_ARM_REG_R5, UC_ARM_REG_R6, UC_ARM_REG_R7,
                                   UC_ARM_REG_R8, UC_ARM_REG_R9, UC_ARM_REG_R10, UC_ARM_REG_R11)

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

    selection, notes, confirmations = [], [], []
    visit_wants = None
    keys, frames, labels = [], [], []
    preview_available = live
    report_frames = 0
    expire_quote = 0
    expire_at = 1

    def interact(uc, addr, size, _):
        nonlocal report_frames
        if addr == menu:
            title = string(uc.reg_read(UC_ARM_REG_R0))
            if title.startswith('FILL ORDER +'):
                table = uc.reg_read(UC_ARM_REG_R1)
                options = [string(word(table+i*4)) for i in range(uc.reg_read(UC_ARM_REG_R2))]
                assert options[0] == 'CANCEL' and len(options) == 2
                confirmations.append((title, options[1]))
                if expire_quote and len(confirmations) == expire_at:
                    # Lower the supply ledger during the confirmation menu.
                    uc.mem_write(sim + 36 + 4*4, struct.pack('<i', expire_quote))
                uc.reg_write(UC_ARM_REG_R0, selection.pop(0) & 0xffffffff)
                uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))
                return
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
            report_frames += 1
            frames.append(labels.copy())
            labels.clear()
        uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))

    # Keys in these tests are merchant menu choices. The cartridge's menu()
    # returns a row for A and -1 for B. Each hook fires only at its entry.
    for addr in (menu, toast, 0x0802c134, 0x0806d26c, 0x0802f1f8, 0x0806de6c):
        cpu.hook_add(UC_HOOK_CODE, interact, begin=addr, end=addr)
    if live:
        # Inline the same no-op return for the high-volume ARM rectangle
        # primitive so pixel art does not need a Python callback per span.
        cpu.mem_write(0x03000420, struct.pack('<I', 0xe12fff1e))  # bx lr
        for addr in (0x080279c4, 0x08027e08, 0x0300072c, 0x08027fa8):
            cpu.hook_add(UC_HOOK_CODE, interact, begin=addr, end=addr)

    def trade(day, wanted, inventory, lines, hand=(0, 0, 0), cash=100, fill=False):
        nonlocal visit_wants
        selection[:] = list(lines)
        if not hand[0] and not fill:
            selection.append(-1)
        notes.clear()
        confirmations.clear()
        frames.clear()
        labels.clear()
        visit_wants = wanted
        cpu.mem_write(mem, struct.pack('<II', sim, realm))
        cpu.mem_write(sim, struct.pack('<I', realm))
        cpu.mem_write(realm + 12, struct.pack('<I', day))
        cpu.mem_write(realm + 20, struct.pack('<8H', *inventory))
        ledger = inventory.copy()
        if hand[0] == 1:
            ledger[hand[1]] += hand[2]
        cpu.mem_write(sim + 36, struct.pack('<8i', *ledger))
        cpu.mem_write(sim + 0x760, bytes(hand))
        cpu.mem_write(wallet, struct.pack('<Q', cash))
        cpu.reg_write(UC_ARM_REG_R0, mem)
        cpu.reg_write(UC_ARM_REG_R1, 0x0201c000)
        cpu.reg_write(UC_ARM_REG_R2, reply)
        cpu.reg_write(UC_ARM_REG_SP, 0x03007800)
        cpu.reg_write(UC_ARM_REG_LR, stop + 1)
        saved = (UC_ARM_REG_R4, UC_ARM_REG_R5, UC_ARM_REG_R6, UC_ARM_REG_R7,
                 UC_ARM_REG_R8, UC_ARM_REG_R9, UC_ARM_REG_R10, UC_ARM_REG_R11)
        for reg in saved:
            cpu.reg_write(reg, 0x34567800 + reg)
        cpu.emu_start(0x0806d6b9, stop, count=300000)
        assert cpu.reg_read(UC_ARM_REG_PC) == stop and not selection
        assert cpu.reg_read(UC_ARM_REG_SP) == 0x03007800
        assert all(cpu.reg_read(reg) == 0x34567800 + reg for reg in saved)
        after = struct.unpack('<8H', cpu.mem_read(realm + 20, 16))
        expected_ledger = list(after)
        if expire_quote:
            expected_ledger[4] = expire_quote
        assert tuple(expected_ledger) == struct.unpack('<8i', cpu.mem_read(sim + 36, 32))
        paid = struct.unpack('<Q', cpu.mem_read(wallet, 8))[0] - cash
        return string(word(reply)), paid, sum(inventory) - sum(after)

    # Independently hand-checked market days and receipts. Read both the order
    # and its target directly from the same story pointer the player opens.
    commissions = [(1, 2, 'STONE', 575), (4, 58, 'CLOTH', 2400),
                   (8, 10, 'PLANKS', 1650), (14, 18, 'POLISHED', 4200),
                   (2, 42, 'WOOD', 900), (6, 26, 'WOOL', 875),
                   (10, 50, 'CRYSTAL', 1600), (12, 34, 'CUT STONE', 1375)]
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
        window = re.search(r'([A-Z]+(?: STONE)?) FETCH(?:ES)? EXTRA ON DAYS (\d+) TO (\d+), THEN EVERY (\d+) DAYS', hint)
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
        # eight orders, wrap both ends, jump to the due order, then sell ten stone.
        keys[:] = [1, 0] + [16, 0] * 8 + [512, 0, 4, 0, 2]
        stock = [14, 60000, 0, 10, 9, 11, 10, 4]
        assert trade(5, 'STONE', stock, [0, 8, 1]) == ('SOLD 20 GOODS  +575 SIMOLEONS', 575, 20)
        expected = [
            ('ROAD MARKERS', 'WOOD  SOLD 10/10  HAVE 4', 'STONE  SOLD 0/10  HAVE 60000',
             'STONE PREMIUM TODAY', 'NEXT SALE  10 STONE'),
            ('STORM SAILS', 'WOOL  SOLD 0/10  HAVE 0', 'CLOTH  SOLD 0/10  HAVE 10',
             'CLOTH PREMIUM IN 53 DAYS', 'EXTRA CARGO  /  REOPEN WAGON TO RESET'),
            ('LOOSE MOORINGS', 'PLANKS  SOLD 0/10  HAVE 9', 'CUT STONE  SOLD 0/10  HAVE 11',
             'PLANKS PREMIUM IN 5 DAYS', 'EXTRA CARGO  /  REOPEN WAGON TO RESET'),
            ('WINTER LANTERNS', 'CRYSTAL  SOLD 0/10  HAVE 10', 'POLISHED  SOLD 0/10  HAVE 4',
             'POLISHED PREMIUM IN 13 DAYS', 'EXTRA CARGO  /  REOPEN WAGON TO RESET'),
        ]
        order_names = ['ROAD MARKERS','STORM SAILS','LOOSE MOORINGS','WINTER LANTERNS',
                       'FERRY REPAIRS','CAMP SUPPLIES','BEACON GLASS','BRIDGE STONES']
        assert len(frames) == 11 and not keys
        for frame, index in zip(frames, [*range(8), 0, 7, 0], strict=True):
            assert order_names[index] in frame and f'{index+1} / 8' in frame
        for frame, index in zip(frames[:4], range(4), strict=True):
            assert all(line in frame for line in expected[index]), frame
            assert 'THIS RECEIPT  10 GOODS  +200' in frame
        # Re-entering a caravan begins a fresh receipt. A different wanted
        # good opens its own order. Leaving the preview does not sell anything.
        keys[:] = [0, 2]
        assert trade(82, 'POLISHED', stock, [8]) == ('THE TRADER SHRUGS', 0, 0)
        assert len(frames) == 1 and 'WINTER LANTERNS' in frames[0]
        assert 'POLISHED PREMIUM TODAY' in frames[0] and 'THIS RECEIPT  0 GOODS  +0' in frames[0]
        assert 'CRYSTAL  SOLD 0/10  HAVE 10' in frames[0] and 'SHORT 6 POLISHED' in frames[0]
        for (_, day, wanted, target), pair in zip(commissions, [(0,1),(6,2),(4,5),(7,3),(0,4),(2,0),(3,1),(5,1)], strict=True):
            keys[:] = [0, 2]
            assert trade(day, wanted, [10]*8, [*pair,8]) == (
                f'SOLD 20 GOODS  +{target} SIMOLEONS', target, 20)
            assert 'ORDER MATCHED  /  B AT WAGON TO CLOSE' in frames[0]
            assert f'10 EACH  QUOTE +{target}  TARGET +{target}' in frames[0]
            # Open the report and approve exactly one outstanding two-good delivery.
            keys[:] = [0, 1, 0, 2]
            assert trade(day, wanted, [12]*8, [8,1],fill=True) == (
                f'SOLD 20 GOODS  +{target} SIMOLEONS', target, 20)
            assert len(confirmations) == 1 and confirmations[0][0] == f'FILL ORDER +{target}'
            assert all(f'10 {goods[item]}' in confirmations[0][1] for item in pair)
            assert all(f'{goods[item]}  SOLD 10/10  HAVE 2' in frames[-1] for item in pair)
            assert 'ORDER MATCHED  /  B CLOSES THIS RECEIPT' in frames[-1]
        keys[:] = [0, 1, 0, 2]
        assert trade(2,'STONE',[12]*8,[0,8,1],fill=True) == ('SOLD 20 GOODS  +575 SIMOLEONS',575,20)
        assert confirmations == [('FILL ORDER +375', 'SELL 10 STONE')]
        for pick in (0, -1):
            keys[:] = [0, 1, 0, 2]
            assert trade(2,'STONE',[12]*8,[8,pick]) == ('THE TRADER SHRUGS',0,0)
        keys[:] = [0, 1, 0, 2]
        assert trade(2,'STONE',[12]*8,[8],cash=999999999999-574) == ('THE TRADER SHRUGS',0,0)
        assert not confirmations and 'PURSE NEEDS ROOM FOR +575' in frames[0]
        # With exactly sufficient room the native purse may reach its cap.
        keys[:] = [0, 1, 0, 2]
        assert trade(2,'STONE',[12]*8,[8,1],cash=999999999999-575,fill=True) == (
            'SOLD 20 GOODS  +575 SIMOLEONS',575,20)
        for stockpile, picks, expected in (
            ([9,12,0,0,0,0,0,0],[8],'SHORT 1 WOOD'),
            ([12]*8,[2,8],'EXTRA CARGO  /  REOPEN WAGON TO RESET'),
        ):
            keys[:] = [0, 1, 0, 2]
            trade(2,'STONE',stockpile,picks)
            assert not confirmations and expected in frames[-1]
        # Right goods at ordinary prices. Visit the Stone day order's page
        # on a Planks day, using both directions from Loose Moorings.
        keys[:] = [0, 32, 0, 32, 0, 2]
        assert trade(10,'PLANKS',[10]*8,[0,1,8]) == ('SOLD 20 GOODS  +450 SIMOLEONS',450,20)
        assert 'ROAD MARKERS' in frames[-1] and 'PAYOUT MISSED  /  RETRY ON PREMIUM DAYS' in frames[-1]
        assert '10 EACH  QUOTE +450  TARGET +575' in frames[-1]
        # Reproduce exactly the same unit count and price as Road Markers
        # with 13 wood and 7 wool. A matching total alone cannot certify it.
        keys[:] = [0, 2]
        assert trade(2,'STONE',[13,0,7,0,0,0,0,0],[0,0,2,8]) == ('SOLD 20 GOODS  +575 SIMOLEONS',575,20)
        assert 'WOOD  SOLD 13/10  HAVE 0' in frames[0]
        assert 'EXTRA CARGO  /  REOPEN WAGON TO RESET' in frames[0]
        # Partial and empty attempted sales leave a precise shortage. The
        # next visit starts over even when the previous report was cancelled.
        keys[:] = [0,2]
        assert trade(2,'STONE',[9,10,0,0,0,0,0,0],[0,0,1,8]) == ('SOLD 19 GOODS  +555 SIMOLEONS',555,19)
        assert 'WOOD  SOLD 9/10  HAVE 0' in frames[0] and 'SHORT 1 WOOD' in frames[0]
        keys[:] = [0,2]
        assert trade(2,'STONE',[10]*8,[8]) == ('THE TRADER SHRUGS',0,0)
        assert 'WOOD  SOLD 0/10  HAVE 10' in frames[0] and 'NEXT SALE  10 WOOD' in frames[0]
        assert '10 EACH  QUOTE +575  TARGET +575' in frames[0]
        # START only changes the preview. Check the exact inventory, ledger,
        # quote and native receipts for all sixteen optional deliveries.
        variants = [(1,0,4,190,1175), (6,2,0,870,2600), (4,5,2,510,2100),
                    (7,3,6,1500,5500), (0,4,5,240,1650), (2,0,1,310,1125),
                    (3,1,7,590,3800), (5,1,3,500,2275)]
        for (chapter,day,wanted,_), (premium,other,extra,small,large) in zip(commissions,variants,strict=True):
            ptr = word(cart + 0x1aa3610 + (chapter - 1) * 404 + 396)
            page = string(ptr, 1600).split('|')[-2]
            assert f'START FOR EXPRESS. SEND 4 {goods[premium]} AND 2 {goods[other]}.' in page
            assert f'AND 10 {goods[extra]}.' in page and 'START RETURNS TO STANDARD.' in page
            for mode,loads,pay in (
                ('EXPRESS', {premium:4, other:2}, small),
                ('GUILD', {premium:10, other:10, extra:10}, large),
            ):
                keys[:] = [0,8,8,0] + ([8,0] if mode == 'GUILD' else []) + [1,0,2]
                count = sum(loads.values())
                assert trade(day+67,wanted,[15]*8,[8,1],fill=True) == (
                    f'SOLD {count} GOODS  +{pay} SIMOLEONS',pay,count)
                assert not keys and mode in frames[-2]
                assert any(f'QUOTE +{pay}  TARGET +{pay}' in line for line in frames[-2])
                assert len(confirmations) == 1 and confirmations[0][0] == f'FILL ORDER +{pay}'
                remaining = [15]*8
                for item,n in loads.items():
                    remaining[item] -= n
                    assert f'{n} {goods[item]}' in confirmations[0][1]
                    assert f'{goods[item]}  SOLD {n}/{n}  HAVE {15-n}' in frames[-1]
                assert list(struct.unpack('<8H', cpu.mem_read(realm + 20,16))) == remaining
                assert 'ORDER MATCHED  /  B CLOSES THIS RECEIPT' in frames[-1]
        # Guild accepts either original ten-unit sale and fills only the
        # missing lines. An empty third store must block the entire order.
        keys[:] = [0,8,0,8,0,1,0,2]
        assert trade(2,'STONE',[10]*8,[0,1,8,1],fill=True) == ('SOLD 30 GOODS  +1175 SIMOLEONS',1175,30)
        assert confirmations == [('FILL ORDER +600', 'SELL 10 PLANKS')]
        for pile,cash,reason in (([10,10,0,0,9,0,0,0],100,'SHORT 1 PLANKS'),
                                 ([10]*8,999999999999-1174,'PURSE NEEDS ROOM FOR +1175')):
            keys[:] = [0,8,0,8,0,1,0,2]
            assert trade(2,'STONE',pile,[8],cash=cash) == ('THE TRADER SHRUGS',0,0)
            assert not confirmations and reason in frames[-1]
        expire_quote = 9
        keys[:] = [0,8,0,8,0,1,0,2]
        assert trade(2,'STONE',[10]*8,[8,1]) == ('THE TRADER SHRUGS',0,0)
        assert len(confirmations) == 1 and 'SHORT 1 PLANKS' in frames[-1]
        expire_quote = 0
        keys[:] = [0,8,0,1,0,2]
        assert trade(2,'STONE',[2,4,0,0,0,0,0,0],[8,0]) == ('THE TRADER SHRUGS',0,0)
        assert confirmations == [('FILL ORDER +190','SELL 2 WOOD + 4 STONE')]
        keys[:] = [0,8,0,16,0,1,0,4,0,8,0,8,0,2]
        assert trade(2,'STONE',[10]*8,[8]) == ('THE TRADER SHRUGS',0,0)
        assert not confirmations and 'WAIT FOR THE PREMIUM VISIT' in frames[2]
        assert 'EXPRESS' in frames[4] and 'ROAD MARKERS' in frames[4]
        assert '10 EACH  QUOTE +575  TARGET +575' in frames[-1]
        # Crown Run. Each commission has one exact three-stop solution.
        # Use retail prices and independent fixtures for each of the 216 plans.
        from itertools import product
        solutions = [(605,'111'), (1610,'313'), (1140,'221'), (3380,'213'),
                     (810,'133'), (580,'312'), (2720,'123'), (1670,'122')]
        prices = (20,25,45,90,60,75,130,220)
        recipes = (((6,0,0),(0,0,6),(0,4,2)), ((2,4,0),(0,2,4),(0,6,0)),
                   ((6,0,0),(2,0,4),(4,0,2)))
        def plan_keys(code):
            # The wagon starts on the middle choice at each stop.
            press = [128]
            for i, digit in enumerate(code):
                if i: press.append(128)
                if digit != '2': press.append(32 if digit == '1' else 16)
            return [0] + [b for p in press for b in (p,0)]

        finales = set()
        for (chapter,day,wanted,_), (p,o,x,_,_), (target,answer) in zip(
                commissions,variants,solutions,strict=True):
            ptr = word(cart + 0x1aa3610 + (chapter - 1) * 404 + 396)
            page = string(ptr, 1600).split('|')[-1]
            assert 'CROWN RUN' in page and f'{target} SIMOLEONS' in page
            solutions_seen = []
            for code in map(''.join, product('123',repeat=3)):
                items = (p,o,x)
                loads = [recipes[i][int(d)-1] for i,d in enumerate(code)]
                pays = [sum(n*prices[g]*(3 if g==p else 2)//2
                            for n,g in zip(row,items)) for row in loads]
                total = sum(pays)
                keys[:] = plan_keys(code)
                if total != target:
                    keys += [1,0,2,0,2]
                    assert trade(day,wanted,[20]*8,[8]) == ('THE TRADER SHRUGS',0,0)
                    assert not confirmations and not keys
                    assert f'PLAN +{total}  TARGET +{target}' in frames[-2]
                    continue
                solutions_seen.append(code)
                stock = [0]*8
                for i,g in enumerate(items): stock[g] = sum(row[i] for row in loads)
                keys += [4,0,1,0,1,0,1,0,2]
                assert trade(day+67,wanted,stock,[8,1,1,1],fill=True) == (
                    f'SOLD 18 GOODS  +{target} SIMOLEONS',target,18)
                assert not keys and 'CROWN RUN COMPLETE' in frames[-1]
                finales.add(frames[-1][-2])
                clue = ' + '.join(f'{stock[g]} {goods[g]}' for g in items if stock[g])
                assert f'KIT NEEDS {clue}' in frames[-4]
                assert confirmations == [(f'FILL ORDER +{pay}', 'SELL '+' + '.join(
                    f'{n} {goods[g]}' for n,g in zip(row,items) if n))
                    for row,pay in zip(loads,pays)]
                for j,frame in enumerate(frames[-3:],1):
                    assert f'{j}/3 SENT  +{sum(pays[:j])}' in frame
            assert solutions_seen == [answer]
        assert len(finales) == 8
        # The very first route works with the starting island's raw stock.
        stock = [4,20,10,10,0,0,0,0]
        keys[:] = [0,128,128,0,64,0,4,0,2,0,2]
        assert trade(2,'STONE',stock,[8]) == ('THE TRADER SHRUGS',0,0)
        assert 'KIT NEEDS 14 STONE + 4 WOOD' in frames[-2] and not keys
        for button in (0,-1):
            keys[:] = plan_keys('111') + [1,0,2,0,2]
            assert trade(2,'STONE',stock,[8,button]) == ('THE TRADER SHRUGS',0,0)
            assert len(confirmations)==1 and not keys
        keys[:] = plan_keys('111') + [1,0,1,0,2]
        assert trade(2,'STONE',stock,[8,1,0],fill=True) == (
            'SOLD 6 GOODS  +225 SIMOLEONS',225,6)
        assert '1/3 SENT  +225' in frames[-1] and not keys
        for pile,cash,reason in (([3,20,0,0,0,0,0,0],100,'SHORT 1 WOOD'),
                                 (stock,999999999999-604,'PURSE NEEDS ROOM FOR +605')):
            keys[:] = plan_keys('111') + [1,0,2,0,2]
            assert trade(2,'STONE',pile,[8],cash=cash) == ('THE TRADER SHRUGS',0,0)
            assert not confirmations and reason in frames[-2] and not keys
        keys[:] = plan_keys('111') + [1,0,1,0,1,0,2]
        assert trade(2,'STONE',stock,[8,1,1,1],cash=999999999999-605,fill=True) == (
            'SOLD 18 GOODS  +605 SIMOLEONS',605,18)
        keys[:] = plan_keys('111') + [1,0,2,0,2]
        assert trade(2,'STONE',stock,[0,8]) == ('SOLD 4 GOODS  +80 SIMOLEONS',80,4)
        assert not confirmations and 'REOPEN WAGON FOR A FRESH RECEIPT' in frames[-2]
        keys[:] = [0,32,0,32] + plan_keys('111') + [1,0,2,0,2]
        assert trade(10,'PLANKS',[20]*8,[8]) == ('THE TRADER SHRUGS',0,0)
        assert not confirmations and 'STONE PREMIUM IN 56 DAYS' in frames[-2]
        # Loose Moorings needs six planks. Expire the supply ledger after
        # preview but before SELL. Its first load alone would still fit.
        expire_quote = 5
        keys[:] = plan_keys('221') + [1,0,2,0,2]
        assert trade(10,'PLANKS',[20]*8,[8,1]) == ('THE TRADER SHRUGS',0,0)
        assert len(confirmations)==1 and 'SHORT 1 PLANKS' in frames[-2]
        # The same fault during the second sale must preserve the first.
        expire_at = 2
        keys[:] = plan_keys('221') + [1,0,1,0,2]
        assert trade(10,'PLANKS',[20]*8,[8,1,1],fill=True) == (
            'SOLD 6 GOODS  +270 SIMOLEONS',270,6)
        assert len(confirmations)==2 and 'SHORT 1 PLANKS' in frames[-1]
        expire_quote = 0
        # Lock the route after departure. Direction changes and START must
        # neither replan a sold load nor affect the next confirmation.
        keys[:] = plan_keys('111') + [1,0,16,0,8,0,1,0,1,0,2]
        assert trade(2,'STONE',stock,[8,1,1,-1],fill=True) == (
            'SOLD 12 GOODS  +380 SIMOLEONS',380,12)
        assert '2/3 SENT  +380' in frames[-1] and not keys
        results.update(crown_runs=8, crown_plans=216, crown_stops=24)
        # The initial report follows the next premium window even on
        # ordinary days. Compare the actual native card against a calendar
        # search independent of the report's modular arithmetic.
        order_days = [row[1] for row in commissions]
        for day in range(2, 130):
            expected_order = next(i for offset in range(64)
                                  for i, start in enumerate(order_days)
                                  if (day+offset) % 64 in range(start, start+4))
            keys[:] = [0, 2]
            wanted = goods[(((day >> 3) * 3 + 1) & 7)]
            assert trade(day, wanted, [10]*8, [8]) == ('THE TRADER SHRUGS',0,0)
            assert order_names[expected_order] in frames[0], (day, frames[0])
            assert len(frames)==1 and not keys
        # All exits share the enlarged frame's epilogue. A carried load is
        # paid directly and a carried building refuses trading altogether.
        assert trade(2,'STONE',[10]*8,[],(1,1,3)) == ('SOLD 3 STONE  +112 SIMOLEONS',112,0)
        assert trade(2,'STONE',[10]*8,[],(2,0,0)) == ('PUT THAT DOWN FIRST',0,0)
        # Historical/absent payloads and any single damaged marker byte must
        # still route the eight original goods directly to the retail trader.
        preview_available = False
        for address, size in [(0x09aa0000, 16), (0x09ab8000, 8)]:
            original = bytes(cpu.mem_read(address, size))
            for i in range(size):
                cpu.mem_write(address + i, bytes([original[i] ^ 1]))
                assert trade(5, 'STONE', stock, [1]) == ('SOLD 10 GOODS  +375 SIMOLEONS', 375, 10)
                cpu.mem_write(address, original)
        # A new slot can still be used with the original Dispatch bridge
        # installed by the preceding release. Its 516-byte frame has no
        # opening inventory. The view remains stock-only in that pairing.
        preview_available = True
        cpu.mem_write(0x0806d87c, struct.pack('<i',-516))
        cpu.mem_write(0x0806dc82, bytes.fromhex('8123'))
        cpu.ctl_remove_cache(0x0806dc82,0x0806dc98)
        keys[:] = [0,128,0,2]
        assert trade(2,'STONE',[18]*8,[0,8,1]) == ('SOLD 20 GOODS  +575 SIMOLEONS',575,20)
        assert not keys and all('CROWN RUN' not in frame for frame in frames)
        assert 'WOOD  HAVE 8  NEED 2' in frames[0] and 'THIS RECEIPT  10 GOODS  +200' in frames[0]
        results.update(stock_report_frames=report_frames, guard_mutations=24, old_report_abi=True,
                       express_orders=8, guild_orders=8, stale_quote_blocked=True,
                       matched_checklists=8, confirmed_commissions=8, held_hand_returns=2, premium_calendar_days=128)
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
