#!/usr/bin/env python3
"""Run the venue career and household services on the packaged cartridges."""
import argparse
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'milestone60'))
import build_milestone60 as m60
from verify_m28 import FastSA1, Machine, call
from test_milestone4 import CASH, FAMILY, FOOD, FUN, REST, WASH

STUDY, SHIFTS, ROSTER = 0x1a4, 0x1a3, 0x1ad
TELLER, SIMULATOR = (6, 0), (16, 2)


def exercise(rom, labels, model):
    c = model(rom, labels, apu=False)
    c.run_to_frame()
    battery = bytes(c.sram)

    def use(venue, row, cash=80, rest=6):
        c.mem[m60.FLOW] = 16
        c.mem[m60.VEN], c.mem[m60.SEL] = venue, row
        c.mem[CASH], c.mem[REST] = cash, rest
        call(c, 'venue_apply')

    # Derive expectations from the GBA counter actions independently of the
    # M61 emitter. STUDY retains the original SNES one-point reward.
    gba = (HERE.parents[2] / 'source/venues.h').read_text()
    points = dict((name, int(n)) for name, n in re.findall(
        r'\{"([^"]+)",[^\n]*?,SK_LOGIC,(\d+),', gba))
    curriculum = []
    for venue, entry in enumerate(m60.world_data.world.V, 1):
        for row, action in enumerate(entry[4]):
            title = action[0]
            if title not in points:
                continue
            amount = 1 if title == 'STUDY' else points[title]
            curriculum.append(title)
            for start in (0, 97, 98, 99):
                c.mem[STUDY] = start
                use(venue, row)
                assert c.mem[STUDY] == min(99, start + amount), (title, start, c.mem[STUDY], amount)
                if title != 'STUDY':
                    notice = c.text(2, 24, 28).strip()
                    assert notice == ('STUDY ALREADY AT MAX' if start == 99 else 'LOGIC PRACTICE / STUDY UP'), (title, notice)
            if action[1] or action[-1]:
                c.mem[STUDY] = 1
                use(venue, row, cash=0, rest=0)
                assert c.mem[STUDY] == 1, ('rejected action awarded credit', title)
    assert len(curriculum) == 9, curriculum
    # The existing second promotion needs ten shifts and two Study points.
    c.mem[SHIFTS], c.mem[STUDY] = 9, 0
    use(*SIMULATOR)
    use(*TELLER)
    assert (c.mem[SHIFTS], c.mem[STUDY], c.mem[CASH]) == (10, 3, 92)
    use(12, 1)  # READ A NOVEL is Creativity on GBA
    assert c.mem[STUDY] == 3

    # This shift alone earns the missing Study point. Like GBA venueDo, the
    # award must happen before the same shift calculates its actual payout.
    for shifts, study, pay in ((9, 1, 12), (19, 3, 16)):
        c.mem[SHIFTS], c.mem[STUDY] = shifts, study
        use(*TELLER, cash=40, rest=1)
        assert (c.mem[SHIFTS], c.mem[STUDY], c.mem[CASH]) == (shifts, study, 40)
        use(*TELLER, cash=40, rest=2)
        observed = c.mem[SHIFTS], c.mem[STUDY], c.mem[CASH]
        assert observed == (shifts + 1, study + 1, 40 + pay), ('promotion shift', shifts, study, pay, observed)

    assert rom[labels['venue_counts'] - 0x8000 + 5] == 4, 'missing grocery service'
    assert '{"GROCERIES FOR HOME",40, 20,0,0,0,0,' in gba and 'case VS_GROCER:' in gba
    for family in (1, 2, 5, 8, 255):
        for cash in (39, 40):
            for food in range(9):
                c.mem[FAMILY], c.mem[FOOD] = family, food
                original = bytes((food if i % 5 == 0 else i % 9) for i in range(35))
                c.mem[ROSTER:ROSTER + 35] = original
                c.mem[WASH], c.mem[FUN] = 5, 4
                use(5, 3, cash=cash)
                expected = bytearray(original)
                if cash == 40:
                    for member in range(min(family, 8) - 1):
                        expected[member * 5] = min(8, food + 3)
                assert c.mem[ROSTER:ROSTER + 35] == expected, (family, cash, food)
                assert c.mem[CASH] == (0 if cash == 40 else cash)
                assert c.mem[FOOD] == (min(8, food + 2) if cash == 40 else food)
                assert (c.mem[REST], c.mem[WASH], c.mem[FUN]) == (6, 5, 4)
                assert c.text(2, 24, 28).strip() == ('STOCKED UP FOR THE HOUSE' if cash == 40 else 'NOT ENOUGH MONEY')
    assert bytes(c.sram) == battery
    return {'trained_actions': curriculum, 'household_cases': 90, 'promotion_shift_wages': [12, 16]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rom-dir', required=True, type=Path)
    parser.add_argument('--out-dir', required=True, type=Path)
    args = parser.parse_args()
    result = {}
    for name, model in [('stock', Machine), ('sa1', FastSA1)]:
        path = args.rom_dir / f'bore1-m61-{name}'
        result[name] = exercise(path.with_suffix('.sfc').read_bytes(),
                                json.loads(path.with_suffix('.labels.json').read_text()), model)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / 'career-household.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
