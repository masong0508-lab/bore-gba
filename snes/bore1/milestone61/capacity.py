"""Recover contiguous bank-zero space in the four exact M60 cartridges."""
import hashlib
import struct


TABLE_PAGE = 0x220000
TABLES = ("venue_addresses", "venue_lengths", "venue_dest")
TABLE_SIZE = 23 * 4 * 2  # one word per venue and camera angle
TABLE_SHA256 = "fcbd88da7b96fcaf45587f6499205adb8d435568b1a16c7d754574a066b85f15"

# M31 venue_upload contains four absolute indexed loads. Each becomes a
# same-width JSR; its tiny helper does LDA.l table,X / RTS. This preserves
# accumulator width, index, carry, N/Z and the live DMA source bank.
VENUE_READERS = {
    "venue_addresses": (35, 107),
    "venue_lengths": (117,),
    "venue_dest": (101,),
}

# Absolute references into the moved block from the M57, M58 and M60
# emitters. Relative branches are wholly internal to their original routine.
# Calls out of the moved block keep their original bank-zero destinations.
FIXUPS = (
    ("m57_next1", 4, 0x4c, "m57_track2"),
    ("m57_next2", 4, 0x4c, "m57_track3"),
    ("m57_next3", 4, 0x4c, "m57_track4"),
    ("m57_next4", 4, 0x4c, "m57_track5"),
    ("opt_track_default", 0, 0x4c, "m57_opt_track"),
    ("flow_music_pick", 11, 0xbd, "m57_playlist"),
    ("m58_current", 0, 0x20, "m58_status_code"),
    ("m58_current", 3, 0x20, "m58_status_draw"),
    ("m58_tick", 7, 0x20, "m58_status_code"),
    ("m58_tick", 15, 0x20, "m58_status_code"),
    ("m58_tick", 18, 0x20, "m58_status_draw"),
    ("flow_current_song", 0, 0x4c, "m58_current"),
    ("frame", 63, 0x20, "m58_tick"),
    ("flow_play_track", 6, 0x4c, "m58_retry_pick"),
    ("m59_action_read", 0, 0x4c, "m60_night_gate"),
)
FAST_FIXUPS = (
    ("native_transfer", 0, 0x4c, "m57_budget"),
    ("menu_frame_done", 0, 0x20, "m58_step"),
)


def apply(rom, labels, name, speed):
    """Move venue data out of bank zero and repack the M60 executable tail."""
    assert speed in ("standard", "safe") and name in ("stock", "sa1")
    old = labels.copy()
    first_table = old[TABLES[0]]
    table_end = old["lots_defaults"]
    start, end = old["m57_track2"], old["m60_code_end"]
    assert [old[k] for k in TABLES] == [first_table + i * TABLE_SIZE for i in range(3)]
    assert table_end == first_table + 3 * TABLE_SIZE < start < end <= 0xffc0
    assert {k for k, address in old.items() if first_table <= address < table_end} == set(TABLES)
    assert rom[start-0x8003:start-0x8000] == struct.pack("<BH", 0x4c, old["native_yield_chunk"])
    assert not any(rom[end-0x8000:0x7fc0])

    data = bytes(rom[first_table-0x8000:table_end-0x8000])
    assert hashlib.sha256(data).hexdigest() == TABLE_SHA256
    assert not any(rom[TABLE_PAGE:TABLE_PAGE+len(data)])
    rom[TABLE_PAGE:TABLE_PAGE+len(data)] = data
    changes = [(TABLE_PAGE, TABLE_PAGE + len(data))]

    # Use the same stock/SA-1 upper-ROM mapping as the earlier M40 tables.
    far_base = 0x848000 if name == "sa1" else 0x448000
    code = bytearray()
    for table in TABLES:
        far = far_base + old[table] - first_table
        reader = first_table + len(code)
        code.extend(b"\xbf" + far.to_bytes(3, "little") + b"\x60")
        for offset in VENUE_READERS[table]:
            p = old["venue_cache"] + offset - 0x8000
            assert rom[p:p+3] == struct.pack("<BH", 0xbd, old[table])
            rom[p:p+3] = struct.pack("<BH", 0x20, reader)
            changes.append((p, p + 3))
        labels[table] = far

    address = first_table + len(code)
    delta = address - start
    assert address + end - start <= table_end
    for owner, offset, opcode, symbol in FIXUPS + (FAST_FIXUPS if speed == "standard" else ()):
        p = old[owner] + offset - 0x8000
        target = old[symbol]
        assert start <= target < end
        assert rom[p:p+3] == struct.pack("<BH", opcode, target), (owner, offset, symbol)
        rom[p:p+3] = struct.pack("<BH", opcode, target + delta)
        changes.append((p, p + 3))

    code.extend(rom[start-0x8000:end-0x8000])
    rom[first_table-0x8000:table_end-0x8000] = code.ljust(len(data), b"\0")
    rom[start-0x8000:end-0x8000] = bytes(end-start)
    for symbol, value in old.items():
        if start <= value <= end:
            labels[symbol] = value + delta
    labels["m61_code_end"] = start
    assert 0xffc0 - start >= 550
    changes.extend(((first_table-0x8000, table_end-0x8000), (start-0x8000, end-0x8000)))
    return changes
