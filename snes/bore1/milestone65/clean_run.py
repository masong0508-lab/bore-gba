"""Boardwalk Jam. Count no-bail laps with a landed flip and a grind."""

from boardwalk import POS, WAIT, LAP, FLIP, JUMP, BAIL, RAIL, NEWS, OVER
from native import REST, EH, EL, TAB, lo

# Transient, outside the M62 save block and the M65 editor undo slot.
TRICKS, CLEAN, LAST_CUE, LAST_CLEAN = range(0x1CA0, 0x1CA4)
CUES = (
    "FLIP AND GRIND",
    "A JUMP NOW",
    "X FLIP NOW",
    "HOLD Y FOR RAIL",
    "KEEP HOLDING Y",
    "FLIP LANDED",
    "STAY ON BOARD",
    "TRY NEXT LAP",
    "X RETRY  1 REST",
    "NO REST  A BACK",
    "A THEN X TO FLIP",
)


def emit(b, prior, patch):
    L, E, W = b.label, b.raw, b.op

    def hook(key, src, target, off=0):
        before = bytes.fromhex(src)
        patch(
            "m62_bank_" + key,
            off,
            before,
            b"\x20" + lo(b.labels[target]) + b"\xea" * (len(before) - 3),
        )

    L("fresh_run")
    b.store(TRICKS, 0)
    b.store(CLEAN, 0)
    b.store(LAST_CUE, 255)
    b.store(LAST_CLEAN, 255)
    b.store(TAB, 5)
    E(0x60)
    hook("skate_start", "a9058d201c", "fresh_run")

    # A successful landing is registered even when it reaches the rail
    # on this very step and the next event immediately replaces the news.
    L("landed")
    b.ld(TRICKS)
    E(0x09, 1)
    b.st(TRICKS)
    b.store(NEWS, 10)
    E(0x60)
    hook("simple", "a90a8d3d1c", "landed", -28)

    L("lap_award")
    b.ld(TRICKS)
    b.cmp(3)
    b.ne("no_award")
    b.mutate(CLEAN, 1)
    L("no_award")
    b.store(TRICKS, 0)
    b.ld(LAP)
    b.cmp(3)
    E(0x60)
    hook("next_lap", "ad361cc903", "lap_award")

    # Keep B, Start and A return behavior, and start another paid run
    # through the same Rest gate used by the Skate tab.
    L("replay")
    E(0xA5, EH, 0x29, 0x90)
    b.ne("run_exit")
    b.ld(OVER)
    b.eq("normal_tick")
    E(0xA5, EL, 0x29, 64)
    b.eq("normal_tick")
    b.ld(REST)
    b.eq("normal_tick")
    W(0x4C, prior("m62_bank_go"))
    L("run_exit")
    W(0x4C, prior("m62_bank_skate_out"))
    L("normal_tick")
    W(0x4C, prior("m62_bank_skate_tick") + 9)
    patch(
        "m62_bank_skate_tick",
        0,
        bytes.fromhex("a5102990"),
        b"\x4c" + lo(b.labels["replay"]) + b"\xea",
    )

    L("coach")
    b.ld(OVER)
    b.ne("result")
    b.ld(BAIL)
    b.eq("rail_check")
    b.ld(TRICKS)
    E(0x09, 4)
    b.st(TRICKS)
    L("rail_check")
    b.ld(RAIL)
    b.eq("cue")
    b.ld(TRICKS)
    E(0x09, 2)
    b.st(TRICKS)
    b.jump("cue4")
    L("cue")
    b.ld(JUMP)
    b.cmp(3)
    b.lt("grounded")
    b.ld(FLIP)
    b.eq("cue2")
    b.jump("progress")
    L("grounded")
    b.ld(POS)
    # Positions are half-tiles. Both jumps clear the cone even on the
    # fastest lap. Start holding Y before the first rail step at 26.
    b.pick([1 if 6 <= x <= 12 or 38 <= x <= 44 else 3 if 20 <= x <= 32 else 0 for x in range(60)])
    b.ne("write_cue")
    L("progress")
    b.ld(TRICKS)
    b.pick([0, 5, 10, 6, 7, 7, 7, 7])
    b.jump("write_cue")
    L("result")
    b.ld(REST)
    b.eq("cue9")
    b.jump("cue8")
    for i in (2, 4, 8, 9):
        L("cue" + str(i))
        b.lit(i)
        b.jump("write_cue")
    L("write_cue")
    # Only touch tiles when the prompt or the clean count changes.
    W(0xCD, LAST_CUE)
    b.eq("counter")
    b.st(LAST_CUE)
    b.text(14, 3, CUES, 6, 16)
    L("counter")
    b.ld(CLEAN)
    W(0xCD, LAST_CLEAN)
    b.eq("resume_view")
    b.st(LAST_CLEAN)
    b.text(2, 3, ["CLEAN 0/3", "CLEAN 1/3", "CLEAN 2/3", "PERFECT 3/3"], 7, 12)
    L("resume_view")
    E(0xC2, 32)
    W(0xA9, 0x180)
    E(0x60)
    hook("skate_view", "c220a98001", "coach")
