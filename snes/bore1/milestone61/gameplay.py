"""Port GBA counter Logic training and the household grocery delivery."""
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'milestone60'))
import build_milestone60 as m60

# M45 saves Study as 0..99. The existing Library Study action keeps its
# original one point. Other SK_LOGIC actions use the GBA vAct amounts.
LOGIC = {
    'PLAY A CABINET': 1, 'FIX THE MACHINES': 1, 'WORK THE TELLER': 1,
    'DARTS': 1, 'USE A COMPUTER': 1, 'SHELVE BOOKS': 1,
    'FLIGHT SIMULATOR': 2, 'MISSION CONTROL SHIFT': 1,
}
GROCERY = ('GROCERIES FOR HOME', 40, 20, 0, 0, 0, 0)
GROCERY_VENUE, GROCERY_ROW = 5, 3
STUDY, ROSTER = 0x1a4, 0x1ad  # Existing M45/M46 live and saved fields.
EFFECTS_POS = 0x2d8000
GROCERY_EFFECT = 0xff
NOTICES = ('LOGIC PRACTICE / STUDY UP', 'STUDY ALREADY AT MAX', 'STOCKED UP FOR THE HOUSE')


def apply(rom, labels, name, speed):
    changes = []

    def install(pos, data):
        m60.place(rom, pos, data)
        changes.append((pos, pos + len(data)))

    # Sparse byte-per-action-offset lookup. X already indexes the eight-byte
    # action record. Keep its full width and avoid arithmetic in the hot path.
    venues = m60.world_data.world.V
    effects = bytearray(len(venues) * 64)
    found = set()
    for venue, entry in enumerate(venues, 1):
        for row, action in enumerate(entry[4]):
            title = action[0]
            if title in LOGIC:
                assert title not in found
                effects[(venue - 1) * 64 + row * 8] = LOGIC[title]
                found.add(title)
    assert found == set(LOGIC)
    grocery_index = (GROCERY_VENUE - 1) * 64 + GROCERY_ROW * 8
    effects[grocery_index] = GROCERY_EFFECT
    install(EFFECTS_POS, effects)
    install(m60.ACTION_POS + grocery_index, m60.encode(GROCERY))
    count = labels['venue_counts'] - 0x8000 + GROCERY_VENUE
    assert rom[count] == GROCERY_ROW
    rom[count] += 1
    changes.append((count, count + 1))

    # Only write the unused row of this counter's original tilemap.
    page = GROCERY_VENUE + 8
    bank = rom[labels['newflow_banks'] - 0x8000 + page]
    addr = struct.unpack_from('<H', rom, labels['newflow_addresses'] - 0x8000 + page * 2)[0]
    assert (bank, addr) == (m60.world_data.MBANKS[page], m60.world_data.MADDRS[page])
    row = ((9 + GROCERY_ROW * 2) * 32 + 3) * 2
    offset = addr - 0x8000 + row
    pos = bank * 0x8000 + offset
    original_map = m60.world_data.MAPDATA[bank - 32]
    assert rom[pos:pos + 56] == original_map[offset:offset + 56]
    rom[pos:pos + 56] = m60.m29.words('GROCERIES FOR HOME / 40', 28, 7)
    changes.append((pos, pos + 56))
    install(m60.HINT_POS + 10 * 64, b''.join(m60.m29.words(msg, 32, 7) for msg in NOTICES))

    start = labels['m61_code_end'] - 0x8000
    a = m60.ASM()
    a.b = bytearray(start)
    a.labels.update(labels)
    E, W, R, L = a.emit, a.word, a.rel, a.label

    # M59 already consumed this scratch word when calculating the record
    # index in X. venue_cash uses direct-page TMP, so this byte survives it.
    notice_scratch = m60.world_data.PAGE

    def receipt(number):
        E(0xa9, number)
        R(0x80, 'm61_finish_effect')

    # Entry is the success path only, after the price/rest/night checks and
    # need changes, immediately before career_wage. GBA venueDo awards
    # skGain before it pays a shift. Keep this order for SNES promotions.
    L('m61_venue_effect')
    cpu = (0x5b8000 if name == 'stock' else 0x9b8000)
    E(0xbf, *cpu.to_bytes(3, 'little'))
    R(0xd0, 'm61_has_effect')
    W(0x20, 'life_venue_credit')
    receipt(4)

    L('m61_has_effect')
    E(0xc9, GROCERY_EFFECT)
    R(0xf0, 'm61_groceries')
    E(0x18)                          # CLC
    W(0x6d, STUDY)                   # ADC existing career Study
    E(0xc9, 100)
    R(0x90, 'm61_store_study')
    W(0xad, STUDY)
    E(0xc9, 99)
    R(0xf0, 'm61_max_study')
    E(0xa9, 99)
    L('m61_store_study')
    W(0x8d, STUDY)
    receipt(10)
    L('m61_max_study')
    receipt(11)

    L('m61_groceries')
    W(0x20, 'hh_limit')             # Number of active companions, clamped 0..7
    R(0xf0, 'm61_grocery_done')
    W(0x20, 'hh_index')             # X = 5 * count, one past the active roster
    L('m61_stock_companion')
    E(0xca, 0xca, 0xca, 0xca, 0xca)  # Walk backwards one five-byte record
    W(0xbd, ROSTER)
    E(0x18, 0x69, m60.world_data.gain(40), 0xc9, 9)
    R(0x90, 'm61_store_food')
    E(0xa9, 8)
    L('m61_store_food')
    W(0x9d, ROSTER)
    W(0xe0, 0)
    R(0xd0, 'm61_stock_companion')
    L('m61_grocery_done')
    W(0xa2, grocery_index)          # Restore X after indexing the roster.
    E(0xa9, 12)
    L('m61_finish_effect')
    W(0x8d, notice_scratch)
    E(0xbf, *(m60.ACTION_CPU + 5).to_bytes(3, 'little'))
    W(0x4c, labels['venue_no_delta3'] + 4)

    code = a.finish()[start:]
    assert start + len(code) <= 0x7fc0
    install(start, code)
    labels.update(a.labels)
    labels['m61_code_end'] = 0x8000 + start + len(code)
    work = labels['venue_no_delta3'] - 0x8000
    assert rom[work:work + 4] == b'\xbf' + (m60.ACTION_CPU + 5).to_bytes(3, 'little')
    rom[work:work + 4] = b'\x4c' + m60.word(labels['m61_venue_effect']) + b'\xea'
    changes.append((work, work + 4))
    pos = labels['venue_paid'] - 0x8000
    old_tail = (b'\x20' + m60.word(labels['life_venue_credit']) +
                b'\x20' + m60.word(labels['venue_cash']) +
                b'\xa9\x04\x4c' + m60.word(labels['world_message']))
    assert rom[pos:pos + len(old_tail)] == old_tail
    receipt_tail = (b'\x20' + m60.word(labels['venue_cash']) +
                    b'\xad' + m60.word(notice_scratch) +
                    b'\x4c' + m60.word(labels['world_message']))
    rom[pos:pos + len(old_tail)] = receipt_tail.ljust(len(old_tail), b'\xea')
    changes.append((pos, pos + len(old_tail)))
    return changes
