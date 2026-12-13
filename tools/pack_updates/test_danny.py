"""Check the actual two-bank EP9 build, including its handoff table."""
from struct import unpack_from
from hashlib import sha256
from . import danny

def verify(rom, old):
    a,b = danny.SPAN
    assert len(rom) <= 32*1024*1024 and len(rom) > danny.HIGH
    assert rom[a:a+4] == b'DSB1'
    assert old[a:b] == b'\xff' * (b-a)
    assert rom[0x1800000:0x18e0000] == old[0x1800000:0x18e0000]
    assert rom[0x1b60040:0x1b60044] == b'BTR3'
    for pos in (a,0x1b60040):
        entry = unpack_from('<I', rom, pos+4)[0]
        assert entry == 0x08000000+pos+9
        assert rom[pos+8:pos+12] != b'\xff'*4
    for tag in (b'SRAM_V113', b'EEPROM_V', b'FLASH1M_V'):
        assert rom.count(tag) == old.count(tag)
    assert rom[0xD232C:0xD233C] == bytes.fromhex('fc5f0003f85f0003c4d30302c0d30302')
    return dict(danny_source=danny.REVISION, steel_bank_sha256=sha256(rom[danny.HIGH:]).hexdigest())
