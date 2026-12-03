#!/usr/bin/env python3
"""Build the next recovered SNES cartridges on the verified M60 images."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'milestone60'))
import build_milestone60 as m60

# ROM and canonical linker label map from the same M60 artifact. The
# inherited emitter reads M59 ROMs and labels; check both of its outputs
# before using any label as a patch address.
M60 = {
    ('standard', 'stock'): ('4036c6b6eac3d902bdae3060745ea3b0fe5d04747d3ee6cd0ab270f7f2ca92bb',
                            '44a10f69e5d51acac1f063a43ad87869f2131b5d58b386b45c378eba4f4e56e6'),
    ('standard', 'sa1'): ('eb624018777ee82123433ab6937337a2d8614cc0a52d222962c3f0e0ffe0292d',
                          'ad64cb2497c67b4248cb47944c0682bcf089b9144b00ea939cfe7235c80d925c'),
    ('safe', 'stock'): ('f51ddeb48845b049814dd1ed0efcf938886e8fc2788138d000c4c07033eae145',
                        '78c3866ef08cfe02efc83f9a2ffb651c5a65d9c92bffe86b89be3f43191947fa'),
    ('safe', 'sa1'): ('609100ef0a8c53cbd77781f68adbb5eb3456348a2c91375159cffcba57cdf01c',
                      'd7993e66446bd3c3ebd7111f8a8db80b60111d4aa77f88decddee0a77b1e91a1'),
}


def label_bytes(labels):
    return (json.dumps(labels, sort_keys=True) + '\n').encode()


def build(baseline, name, speed='standard'):
    import capacity
    import gameplay
    import transitions

    reference, labels = m60.build(baseline, name, speed)
    hashes = sha256(reference).hexdigest(), sha256(label_bytes(labels)).hexdigest()
    assert hashes == M60[speed, name], ('repaired M60 baseline mismatch', name, speed, hashes)

    rom = bytearray(reference)
    for module in (capacity, transitions, gameplay):
        previous = bytes(rom)
        ranges = module.apply(rom, labels, name, speed)
        assert len(previous) == len(rom)
        masked = bytearray(rom)
        for start, end in ranges:
            assert 0 <= start < end <= len(rom), (module.__name__, start, end)
            masked[start:end] = previous[start:end]
        assert masked == previous, f'{module.__name__} changed bytes outside its declared ranges'

    assert rom[0x230000:0x2c0000] == reference[0x230000:0x2c0000]
    assert rom[0x7fc0:0x8000] == reference[0x7fc0:0x8000]
    title = bytes(rom[0x7fc0:0x7fd5])
    assert title.count(b'M60') == 1
    rom[0x7fc0:0x7fd5] = title.replace(b'M60', b'M61')
    m60.m53.rechecksum(rom)
    end = labels['m61_code_end']
    assert 0x8000 <= end <= 0xffc0 and not any(rom[end - 0x8000:0x7fc0])
    print(f'{name} {speed} M61 bank-zero free: {0xffc0 - end}', flush=True)
    return rom, labels


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', required=True, type=Path,
                        help='M59 fast (standard/) and conservative (safe/) ROM and label directories')
    parser.add_argument('--speed', choices=m60.CAPS, default='standard')
    parser.add_argument('--out-dir', required=True, type=Path)
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for name in ('stock', 'sa1'):
        rom, labels = build(args.baseline, name, args.speed)
        path = args.out_dir / f'bore1-m61-{name}.sfc'
        path.write_bytes(rom)
        path.with_suffix('.labels.json').write_bytes(label_bytes(labels))
        print(sha256(rom).hexdigest(), path, flush=True)


if __name__ == '__main__':
    main()
