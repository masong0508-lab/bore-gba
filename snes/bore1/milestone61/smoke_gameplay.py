#!/usr/bin/env python3
"""Play the household grocery and Logic routes from an authentic M42 battery."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'milestone59'))
import smoke_services as services

system = services.m41
CASH, FOOD, REST = services.CASH, services.FOOD, services.REST
FAMILY, SHIFTS, STUDY, ROSTER = 8, 0x1a3, 0x1a4, 0x1ad
FLOW = 0x120


def purchase(core, original, args, report):
    system.boot(core, original)
    assert core.byte(FAMILY) == 1 and core.byte(REST) == 8
    core.tap('START')
    core.tap('Y')  # My Sim
    for _ in range(3):
        core.tap('A')  # Call a friend
    core.tap('Y')      # Invite the bonded friend
    assert core.byte(FAMILY) == 2
    core.tap('B')
    core.tap('B')
    core.run(1200)
    assert core.byte(ROSTER) < 8

    system.atlas(core)
    core.tap('X')
    for _ in range(4):
        core.tap('DOWN')
    core.tap('A')
    assert core.byte(0x132) == 5
    for _ in range(180):
        if core.byte(2) == 11:
            break
        core.run(1, 'UP')
    assert core.byte(2) == 11
    core.run(12)
    core.tap('A')
    assert core.byte(FLOW) == 16
    services.select(core, 3)
    assert 'GROCERIES FOR HOME / 40' in system.text(core, 15)
    initial = core.byte(CASH), core.byte(ROSTER)
    core.tap('A')
    assert (core.byte(CASH), core.byte(ROSTER)) == initial
    assert 'NOT ENOUGH MONEY' in system.text(core, 24)
    services.select(core, 2)
    for _ in range(4):
        core.tap('A')  # Fund the shop by stocking shelves
    assert core.byte(CASH) == 46 and core.byte(SHIFTS) == 4
    # Let the normal life clock lower the player's Food enough to observe
    # both points. The counter menu pauses the clock.
    core.tap('B')
    for _ in range(100):
        if core.byte(FOOD) <= 6:
            break
        core.run(240)
    player_food = core.byte(FOOD)
    assert player_food <= 6
    core.tap('A')
    assert core.byte(FLOW) == 16
    services.select(core, 3)
    food = core.byte(ROSTER)
    other_needs = bytes(core.byte(ROSTER + i) for i in range(1, 35))
    core.tap('A')
    assert core.byte(CASH) == 6 and core.byte(ROSTER) == min(8, food + 3)
    assert core.byte(FOOD) == player_food + 2
    assert bytes(core.byte(ROSTER + i) for i in range(1, 35)) == other_needs
    assert 'STOCKED UP FOR THE HOUSE' in system.text(core, 24)
    core.checkpoint('stocked-the-house', 16, report, args.output)
    report['groceries'] = {'before_food': food, 'after_food': core.byte(ROSTER), 'paid': 40,
                           'player_food_before': player_food, 'player_food_after': core.byte(FOOD)}


def train(core, original, args, report):
    services.enter_counter(core, original, 16)
    services.select(core, 2)  # Flight simulator
    assert core.byte(STUDY) == 0
    cash = core.byte(CASH)
    core.tap('A')
    assert core.byte(STUDY) == 2 and core.byte(CASH) == cash
    assert 'LOGIC PRACTICE / STUDY UP' in system.text(core, 24)
    core.checkpoint('simulator-training', 16, report, args.output)
    services.select(core, 3)  # Paid mission control shift
    core.tap('A')
    assert (core.byte(STUDY), core.byte(SHIFTS), core.byte(CASH)) == (3, 1, cash + 8)
    core.checkpoint('mission-control-shift', 16, report, args.output)
    report['training'] = {'simulator_points': 2, 'shift_points': 1, 'shift_pay': 8}


def career_household(core):
    return [core.byte(addr) for addr in (CASH, FOOD, FAMILY, SHIFTS, STUDY, *range(ROSTER, ROSTER + 35))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('core', 'rom', 'output', 'battery'):
        parser.add_argument('--' + arg, type=Path, required=True)
    parser.add_argument('--region', choices=('ntsc', 'pal'), required=True)
    parser.add_argument('--resume', choices=('groceries', 'logic'))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    original = args.battery.read_bytes()
    if args.resume:
        core = system.old.legacy.Snes9x(args)
        try:
            system.boot(core, original)
            expected = json.loads((args.output / (args.resume + '.json')).read_text())
            assert career_household(core) == expected, ('cold Continue', args.resume, career_household(core), expected)
        finally:
            core.close()
        return

    report = {'passed': False, 'screens': {}, 'region': args.region,
              'rom_sha256': system.sha(args.rom.read_bytes()), 'source_battery_sha256': system.sha(original)}
    try:
        for tag, play in [('groceries', purchase), ('logic', train)]:
            core = system.old.legacy.Snes9x(args)
            try:
                play(core, original, args, report)
                assert core.save_ram() == original
                core.tap('B')
                core.tap('START')
                core.tap('DOWN')
                core.tap('A')
                assert core.save_ram() != original
                saved = args.output / (tag + '.srm')
                saved.write_bytes(core.save_ram())
                (args.output / (tag + '.json')).write_text(json.dumps(career_household(core)) + '\n')
            finally:
                core.close()
            subprocess.run([sys.executable, __file__, '--core', str(args.core), '--rom', str(args.rom),
                            '--output', str(args.output), '--battery', str(saved),
                            '--region', args.region, '--resume', tag], check=True)
        report['passed'] = True
    finally:
        (args.output / 'career-household-system.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
