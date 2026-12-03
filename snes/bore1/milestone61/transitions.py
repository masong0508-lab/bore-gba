"""Queue one explicit Jukebox request while the SPC IPL is transferring."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "milestone60"))
import build_milestone60 as m60

QUEUED = 0x01FB    # Transient; cleared on every full menu transition.
TRACK, TMP, STATE = 21, 19, 72
STATUS_LOW = 0xF600
STATUS_WIDTH = 26


def apply(rom, labels, name, speed):
    start = labels["m61_code_end"] - 0x8000
    asm = m60.ASM()
    asm.b = bytearray(start)
    asm.labels.update(labels)
    emit, word, branch, label = asm.emit, asm.word, asm.rel, asm.label

    label("m61_music_enter")
    word(0x9C, QUEUED)                     # STZ does not clobber incoming A.
    word(0x8D, 0x0153)                     # displaced destination screen store
    word(0x4C, labels["flow_show"] + 3)

    label("m61_music_pick")
    word(0x9C, QUEUED)                     # newest explicit request wins
    emit(0x85, TMP, 0xA5, STATE)
    branch(0xD0, "m61_music_busy")
    word(0x4C, "m58_retry_pick")           # original ready/no-op and timeout retry
    label("m61_music_busy")
    word(0xAD, m60.FLOW)
    emit(0xC9, 6)
    branch(0xD0, "m61_music_show")
    emit(0xA5, TMP, 0xC5, TRACK)
    branch(0xF0, "m61_music_show")
    word(0x8D, QUEUED)
    label("m61_music_show")
    word(0x4C, "flow_music_busy")

    label("m61_music_tick")
    word(0x20, "m58_tick")                 # input (including Back) has priority
    word(0xAD, QUEUED)
    branch(0xF0, "m61_music_done")
    emit(0xA5, STATE)
    branch(0xD0, "m61_music_done")         # never interrupt or splice an IPL block
    word(0xAD, QUEUED)
    word(0x4C, "flow_play_track")          # consumes the queue, including on failure
    label("m61_music_done")
    emit(0x60)

    label("m61_music_loading")
    word(0xAD, QUEUED)
    branch(0xF0, "m61_music_loading_only")
    emit(0xA9, 4, 0x60)
    label("m61_music_loading_only")
    emit(0xA9, 1, 0x60)

    label("m61_music_ipl_started")
    emit(0xA9, 2, 0x85, STATE)             # IPL handshake succeeded
    word(0xAD, m60.FLOW)
    emit(0xC9, 6)
    branch(0xD0, "m61_music_done")
    # Spend one normal bounded chunk on this frame, within its usual cap.
    # States waiting for IPL/driver-ready still run just one timed poll.
    word(0x4C, "native_transfer")

    code = asm.finish()[start:]
    assert start + len(code) < 0x7FC0
    m60.place(rom, start, code)
    labels.update(asm.labels)
    labels["m61_code_end"] = 0x8000 + start + len(code)
    changes = [(start, start + len(code))]

    def replace(address, old, new):
        pos = address - 0x8000
        assert len(old) == len(new) and rom[pos:pos + len(old)] == old, hex(address)
        rom[pos:pos + len(old)] = new
        changes.append((pos, pos + len(new)))

    def jump(old_label, old, new_label):
        replace(labels[old_label], old, b"\x4c" + m60.word(labels[new_label]) + b"\xea" * (len(old) - 3))

    jump("flow_show", bytes.fromhex("8d 53 01"), "m61_music_enter")
    jump("flow_play_track", bytes.fromhex("85 13 a5 48 d0 15"), "m61_music_pick")
    jump("native_started", bytes.fromhex("a9 02 85 48 60"), "m61_music_ipl_started")
    jump("m58_loading", bytes.fromhex("a9 01 60"), "m61_music_loading")
    lo, hi = labels["frame"] - 0x8000, labels["flow_game_frame"] - 0x8000
    old = b"\x20" + m60.word(labels["m58_tick"])
    offset = rom.index(old, lo, hi)
    assert rom.count(old, lo, hi) == 1
    replace(offset + 0x8000, old, b"\x20" + m60.word(labels["m61_music_tick"]))

    # Keep the old status strings. Append QUEUED to the right of the existing
    # 18-character field. All five rows use a 64-byte stride for a short index.
    old_rows = m60.m59.m58.STATUS_TEXT
    rows = (*old_rows, old_rows[1].ljust(18) + "QUEUED")
    data = b"".join(m60.m29.words(row, 32, 6) for row in rows)
    pos = m60.m29.TEXTBANK * 0x8000 + STATUS_LOW - 0x8000
    m60.place(rom, pos, data)
    changes.append((pos, pos + len(data)))
    draw = labels["m58_status_draw"]
    old = bytes.fromhex("0a 0a 8d 2a 01 0a 0a 0a 18 6d 2a 01 18 69 00 ea")
    new = b"\x0a" * 6 + b"\x80\x04" + bytes(4) + b"\x18\x69" + m60.word(STATUS_LOW)
    replace(draw + 8, old, new)
    replace(draw + 33, bytes.fromhex("a9 24 00"), b"\xa9" + m60.word(STATUS_WIDTH * 2))
    return changes
