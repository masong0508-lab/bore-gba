"""First regression: M25 cannot address the SA-1 upper bank or run the worker."""
import struct,sys
from pathlib import Path

def header_test(rom,labels):
    assert len(rom)==0x800000, '8 MiB SA-1 address space is not present'
    assert rom[0x7fd5:0x7fd9]==bytes((0x23,0x35,13,8)), 'SA-1 mapper, battery and 256 KiB BW-RAM'
    assert 'sa1_worker_data' in labels and 'sa1_init' in labels and 'sa1_dispatch' in labels, 'missing actual coprocessor code'
    assert rom[0x7f0000:0x7f0008]==b'BOREVO30', 'upper-bank voice directory missing'
    assert sum(rom)&65535==struct.unpack_from('<H',rom,0x7fde)[0]
if __name__=='__main__':
    if '--baseline' in sys.argv:import build_milestone25 as b
    else:import build_milestone26_sa1 as b
    header_test(*b.build());print('SA-1 header, high bank and executable worker PASS')
