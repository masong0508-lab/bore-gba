"""New routes use Snes9x controller inputs and read-only WRAM observations."""

import argparse, sys, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "milestone62"))
from native import *
from boardwalk import POS, WAIT, JUMP, LAP, FLIP, OVER, RAIL, BAIL, SCORE

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "milestone59"))
import smoke_services as tests

m = tests.m41


def verify(a):
    report = {"screens": {}, "rom_sha256": m.sha(a.rom.read_bytes()), "passed": False}
    battery = a.battery.read_bytes()

    def shot(name, flow=18):
        c.checkpoint(name, flow, report, a.output)

    def press(sequence):
        for s in sequence.split():
            c.tap(s)

    def block():
        return bytes(c.byte(BASE + i) for i in range(SIZE))

    def boot(battery):
        nonlocal c
        if c:
            c.close()
        c = m.old.legacy.Snes9x(a)
        m.boot(c, battery)

    c = None
    try:
        c = m.old.legacy.Snes9x(a)
        c.run(750)
        shot("title", 1)
        press("START")
        shot("main-menu", 2)
        press("UP UP A")
        shot("campaigns", 8)
        press("LEFT")
        shot("bore-out", 8)
        assert c.byte(SEL) == 7
        press("RIGHT")
        assert c.byte(SEL) == 0
        press("DOWN DOWN A")
        shot("campaign-detail", 12)
        assert "LAND BOREFORE TIME" in m.text(c, 14)
        press("B B A A")
        shot("missing", 3)
        assert "NO SAVED LIFE" in m.text(c, 24)
        press("B DOWN A")
        shot("creator", 5)
        press("DOWN DOWN A")
        shot("choose-town", 13)
        assert c.byte(253) == 2
        press("DOWN A")
        shot("town-preview", 14)
        press("B A A")
        shot("new-home", 0)
        press("START X")
        shot("room")
        press("DOWN R B")
        assert (c.byte(0x106), c.byte(98)) == (0, 0)
        press("X DOWN R Y")
        shot("furnish", 0)
        assert (c.byte(0x106), c.byte(98), c.byte(110)) == (1, 1, 1)
        pos = [c.byte(p) for p in range(112, 116)]
        press("X RIGHT B")
        assert not c.byte(110) and pos == [c.byte(p) for p in range(112, 116)]
        press("START B")
        shot("redesigned", 0)
        boot(battery)
        assert block() == bytes(11) + bytes([255]) + bytes(8), list(block())
        land = c.land_record()
        press("START")
        shot("pause", 10)
        press("DOWN LEFT A")
        assert c.byte(FLOW) == 18
        press("B DOWN DOWN LEFT A")
        assert c.byte(TAB) == 6
        press("B")
        press("Y")
        shot("life")
        press("R UP A")
        assert "SCORE 12" in m.text(c, 24)
        press("DOWN R")
        shot("skills")
        press("A DOWN DOWN DOWN DOWN A")
        assert (c.byte(COOK), c.byte(ARTS), c.byte(CASH)) == (2, 2, 11)
        press("L A")
        shot("promotion")
        assert (c.byte(WORK), c.byte(RANK), c.byte(CASH), c.byte(REST)) == (1, 1, 19, 4)
        press("A")
        assert c.byte(WORK) == 1 and c.byte(CASH) == 19
        press("DOWN A")
        assert c.byte(JOB) == 0
        press("UP A DOWN A A")
        assert c.byte(JOB) == 1
        press("A")
        assert c.byte(WORK) == 0 and c.byte(CASH) == 19
        press("L A A A Y X R A")
        assert (c.byte(FAMILY), c.byte(ROUTINE), c.byte(ROSTER + 4)) == (2, 1, 2)
        shot("routine", 20)
        press("Y")
        assert c.byte(ROSTER + 4) == 2
        press("L L")
        assert c.byte(ROUTINE) == 4 and c.byte(ROUTINE + 1) == 0
        press("R R")
        assert c.byte(ROUTINE) == 1
        press("B B B")
        assert c.save_ram() == battery
        press("START DOWN A")
        shot("save", 10)
        first = block()
        s1 = c.save_ram()
        assert s1 != battery
        ix = 0xE00 + (s1[0x100] & 1) * 64
        assert s1[ix] == 0x62 and s1[ix + 1 : ix + 1 + SIZE] == first
        assert s1[0xE00:ix] == battery[0xE00:ix] and s1[ix + 23 :] == battery[ix + 23 :]
        press("B START Y R R DOWN A B B START DOWN A")
        s2 = c.save_ram()
        other = 0xE00 + (s2[0x100] & 1) * 64
        assert ix != other and s1[ix : ix + 23] == s2[ix : ix + 23]
        boot(s1)
        assert block() == first and c.land_record() == land and c.byte(FAMILY) == 2
        damaged = bytearray(s1)
        damaged[ix + 2] ^= 1
        boot(bytes(damaged))
        assert not c.byte(COOK) and c.byte(FAMILY) == 2 and c.land_record() == land
        assert c.byte(CASH) == 19 and c.byte(ROSTER + 4) == 2
        boot(battery)
        press("START Y L A")
        shot("jam")
        for frame in range(1800):
            if c.byte(OVER):
                break
            buttons = ["Y"]
            if c.byte(POS) in (9, 41) and not c.byte(JUMP):
                buttons.append("A")
            if c.byte(JUMP) == 8:
                buttons.append("X")
            c.run(1, *buttons)
            if c.byte(LAP) == 1 and c.byte(WAIT) == 3:
                if c.byte(POS) == 15:
                    shot("flip")
                if c.byte(POS) == 30:
                    shot("rail")
            assert not c.byte(BAIL), [frame, c.byte(POS), c.byte(JUMP)]
        assert c.byte(OVER)
        c.run(10)
        shot("finish")
        assert c.byte(0x1CA1) == 3 and "PERFECT 3/3" in m.text(c, 3), m.text(c, 3)
        assert "PERFECT 3/3 X RETRY" in m.text(c, 3), repr(m.text(c, 3))
        report["skate"] = {
            k: c.byte(addr)
            for k, addr in [("best", BEST), ("grind", GRIND), ("air", AIR), ("balance", BALANCE)]
        }
        assert (
            c.byte(BEST) == c.byte(SCORE) >= 12
            and c.byte(GRIND) == 3
            and c.byte(AIR) == 6
            and c.byte(BALANCE) == 6
        ), report["skate"]
        press("A L L UP A A")
        shot("pro")
        assert c.byte(JOB) == 8 and c.save_ram() == battery and c.land_record() == land
        press("B DOWN A")
        before = block()
        boot(c.save_ram())
        assert block() == before
        press("START Y L A")
        c.run(140)
        assert not c.byte(SCORE)
        press("B B B")
        assert c.byte(FLOW) == 0
        c.close()
        c = m.old.legacy.Snes9x(a)
        c.restore_battery(battery)
        c.run(750)
        press("START A DOWN A DOWN A A A")
        m.atlas(c)
        for _ in range(8):
            c.tap("DOWN")
        c.tap("A")
        assert c.byte(0x132) == 20
        for _ in range(180):
            if c.byte(2) == 11:
                break
            c.run(1, "UP")
        c.run(12)
        c.tap("A")
        shot("skate-park", 16)
        assert "BOARDWALK JAM" in m.text(c, 20)
        press("X")
        assert c.byte(TAB) == 3
        press("A B B")
        assert c.byte(FLOW) == 16 and c.byte(0x132) == 20
        press("A")
        assert c.byte(BALANCE) == 1
        assert c.save_ram() == battery
        # Validate every visible 4bpp byte, excluding the four unused
        # tiles at the foot of each 128-line GSU column.
        views = (
            "2fb9139e0cc1dbd407c39f11bb31057c88f3ff89fb92c2498dd56d15f9b22beb",
            "2fb15ef3d35c5752676f40eadc249be39c11a9b00033ad154a9d222d18fc6366",
            "c36bd8b8163013f9f9c961ed9eeab09ee5fc9c078d27ae26b057e611c4bb947b",
            "b9043c34c09cb442b2fb9a1051d96fb8b2abee0d176a1aaa8a9e873cee61b951",
            "6ede66ca630a0c97e32a4424b9b6f5d4f0d0e5d722946ce8e25499c0d557c249",
            "1c0ed13846534f9769d10d2d5db922e51b020e946cfbf92b98f813e1f407a2dd",
            "dba584310092d7e96055a76b19e5dd5e8006c394f6add36e9c4a2c4bb62f4c8f",
            "96984bb25368089684250864c9241a7b569b175ec84a1d8d9dcda111aeee8c23",
        )
        c.close()
        c = m.old.legacy.Snes9x(a)
        c.restore_battery(battery)
        c.run(750)
        press("START DOWN A")
        fx = a.rom.read_bytes()[0x7FD6] == 0x15
        for view in range(17):
            if view:
                # Keep the old image on screen while the GSU is busy.
                # A full turn may show only its two complete endpoints.
                previous = m.sha(c.image().tobytes())
                transition = []
                for frame in range(28):
                    c.run(1, *(["Y"] if frame < 4 else []))
                    transition.append(m.sha(c.image().tobytes()))
                assert previous != transition[-1]
                assert set(transition) <= {previous, transition[-1]}, (view, transition[:5])
                assert transition.count(previous) <= 1, (view, transition.count(previous))
            assert c.byte(0x1C83) == (0x65 if fx else 0)
            v = c.vram()
            actual = m.sha(b"".join(v[i : i + 384] for i in range(0xB000, 0xC000, 512)))
            assert actual == views[view % 8], (view, actual)
            assert c.byte(0x1C8C) == (min(view + 1, 8) if fx else 0)
            if view < 8:
                shot("turn" + str(view), 5)
        report["superfx_stop"] = c.byte(0x1C83)

        def draft():
            return bytes(c.byte(i) for i in range(0x1C70, 0x1C7F))

        original = draft()
        press("SELECT")
        assert draft() == original
        press("X")
        mixed = draft()
        press("SELECT")
        assert draft() == original
        press("SELECT")
        assert draft() == mixed
        assert c.byte(0x1C7C) == 1
        press("B")
        assert c.save_ram() == battery
        press("DOWN A R RIGHT DOWN RIGHT RIGHT DOWN LEFT DOWN RIGHT RIGHT RIGHT")
        shot("tint", 5)
        tint = draft()
        press("SELECT")
        assert c.byte(0x1C72) == 2
        press("SELECT")
        assert tint == draft()
        press("R DOWN DOWN")
        shot("first-job", 5)
        assert "10 JENES" in m.text(c, 22) and "BODY" in m.text(c, 25)
        press("SELECT")
        assert "6 JENES" in m.text(c, 22) and "CHARISMA" in m.text(c, 25)
        press("SELECT")
        press("R UP A X UP")
        shot("name", 5)
        named = draft()
        press("SELECT")
        assert c.byte(0x1C74) == 0
        press("SELECT")
        assert draft() == named
        press("START A A START")
        shot("custom-player", 10)
        assert "CARE" in m.text(c, 1), m.text(c, 1)
        press("Y")
        shot("my-player")
        assert "CARE" in m.text(c, 1)
        assert c.save_ram() == battery
        press("B DOWN A")
        saved = c.save_ram()
        ix = 0xE18 + (saved[0x100] & 1) * 64
        expected = bytes([0x64, 1, 2, 3, 3, 1, 18, 5, 0, 0])
        assert saved[ix : ix + 10] == expected, (ix, saved[ix : ix + 11].hex())
        boot(saved)
        assert bytes(c.byte(0x1C64 + j) for j in range(10)) == expected
        assert c.byte(JOB) == 2 and c.byte(253) == 5
        damaged = bytearray(saved)
        damaged[ix + 1] ^= 1
        boot(bytes(damaged))
        assert not c.byte(0x1C64) and c.byte(JOB) == 2
        # A no-input run must never qualify. X pays one rest and
        # cannot start another round after the last rest is spent.
        boot(battery)
        press("START Y L A")
        c.run(1200)
        assert c.byte(OVER) and c.byte(0x1CA1) == 0
        assert "CLEAN 0/3" in m.text(c, 3)
        rest = c.byte(REST)
        assert rest >= 1
        press("X")
        assert c.byte(REST) == rest - 1 and not c.byte(OVER) and c.byte(LAP) == 1
        assert not c.byte(SCORE) and not c.byte(0x1CA1)
        shot("retry")
        # Exit and restart until one last run empties Rest.
        for _ in range(rest - 1):
            press("B A")
        c.run(1200)
        assert c.byte(OVER) and not c.byte(REST)
        press("X")
        assert c.byte(OVER) and not c.byte(REST) and "NO REST" in m.text(c, 3)
        assert c.save_ram() == battery
        report["passed"] = True
        print(
            "Controller, legacy migration, slot isolation, corrupt extension and skating passed",
            a.region,
            report["skate"],
        )
    finally:
        if c:
            c.close()
        (a.output / "m65.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for key in ("core", "rom", "output", "battery"):
        p.add_argument("--" + key, type=Path, required=True)
    p.add_argument("--region", default="ntsc")
    a = p.parse_args()
    a.output.mkdir(exist_ok=True, parents=True)
    verify(a)
