"""Run the six-patch cartridge from BORE's title in libretro-mGBA 0.10.5.

python tools/pack_updates/test_danny_trip.py new-tram.gba /path/to/mgba_libretro.so
Only keypad input is sent to the core. No external save or BIOS is used.
"""
import ctypes as c
import struct
import sys
from pathlib import Path


class Game(c.Structure):
    _fields_ = [('path', c.c_char_p), ('data', c.c_void_p),
                ('size', c.c_size_t), ('meta', c.c_char_p)]


class Region(c.Structure):
    _fields_ = [('flags', c.c_uint64), ('ptr', c.c_void_p),
                *((name, c.c_size_t) for name in ('offset', 'start', 'select', 'disconnect', 'length')),
                ('name', c.c_char_p)]


class MemoryMap(c.Structure):
    _fields_ = [('regions', c.POINTER(Region)), ('count', c.c_uint)]


def replay(rom, library):
    core = c.CDLL(library)
    regions = {}
    callbacks = []
    button = -1

    def environment(cmd, data):
        if cmd == 10:  # RGB565
            return c.cast(data, c.POINTER(c.c_uint))[0] == 2
        if cmd & 0xffff == 36:
            m = c.cast(data, c.POINTER(MemoryMap)).contents
            for r in m.regions[:m.count]:
                regions[r.start] = r.ptr
            return True
        return False

    def register(name, result, args, fn):
        cb = c.CFUNCTYPE(result, *args)(fn)
        callbacks.append(cb)
        getattr(core, 'retro_set_' + name)(cb)

    register('environment', c.c_bool, [c.c_uint, c.c_void_p], environment)
    register('video_refresh', None, [c.c_void_p, c.c_uint, c.c_uint, c.c_size_t], lambda *_: None)
    register('audio_sample', None, [c.c_short] * 2, lambda *_: None)
    register('audio_sample_batch', c.c_size_t, [c.c_void_p, c.c_size_t], lambda _, n: n)
    register('input_poll', None, [], lambda: None)
    register('input_state', c.c_short, [c.c_uint] * 4,
             lambda p, d, i, b: int(not p and d == 1 and not i and b == button))
    core.retro_init()
    image = c.create_string_buffer(Path(rom).read_bytes())
    info = Game(str(rom).encode(), c.cast(image, c.c_void_p), len(image)-1, None)
    assert core.retro_load_game(c.byref(info))
    core.retro_set_controller_port_device(0, 1)
    core.retro_get_memory_data.restype = c.c_void_p
    core.retro_get_memory_size.restype = c.c_size_t

    def battery():
        return c.string_at(core.retro_get_memory_data(0), core.retro_get_memory_size(0))

    def ticket():
        return struct.unpack('<III8s', c.string_at(regions[0x02000000] + 0x3ff00, 20))

    def keys(actions):
        nonlocal button
        for key in actions.split():
            if not key.isdecimal():
                button = 'B Y SELECT START UP DOWN LEFT RIGHT A X L R'.split().index(key)
                for _ in range(10):
                    core.retro_run()
            button = -1
            for _ in range(int(key) if key.isdecimal() else 40):
                core.retro_run()

    try:
        keys('1100 START 40')
        original = battery()
        assert len(original) == 131072
        # Board in the street. A session trip reaches the in-world T stop
        # and returns from it without passing through either title menu.
        keys('UP UP A LEFT A A A L START SELECT A 360')
        assert ticket()[1:] == (131072, 18, b'S2222S3Q'), ticket()
        keys('SELECT 180')
        assert ticket()[0] == 0x534c3931 and battery() == original, ticket()
        keys('A B SELECT 1100 START 40')
        board = 'UP UP A LEFT A A A L A START '
        keys(board + 'SELECT R A 1750 START 150 A 100 A 260 B 160')
        _, capacity, flags, code = ticket()
        assert capacity == 131072 and flags == 3 and code == b'S2222S3Q'
        keys('START 60 B 140 SELECT 180')
        assert ticket()[0] == 0x534c3931 and battery() == original
        # Step out of the arrival dialog, reboard and make a persistent file.
        keys('A A START L A 420 START 150 A 100 A 260 B 160')
        assert ticket()[2:] == (0, code)
        keys('RIGHT LEFT DOWN UP START 70 B 150')
        written = battery()
        changed = [i for i in range(0, len(written), 2048)
                   if written[i:i+2048] != original[i:i+2048]]
        assert len(changed) == 2, changed
        assert {written[i+16:i+23] for i in changed} == {b'DANNY A', b'DANNY B'}
        assert all(original[i:i+4096] == b'\xff'*4096 and i % 4096 == 0 for i in changed)
        keys('SELECT 180 A B SELECT 1100 START 40')
        assert battery() == written
        keys(board + 'L A 420 START 150 DOWN A 110 A 170')
        # Continue must reach a playable story, not a blank file or slot menu.
        assert ticket()[2:] == (0, code) and battery() == written
        keys('B 90 LEFT RIGHT DOWN START 70 B 150 SELECT 180')
        assert ticket()[0] == 0x534c3931 and battery() != written
        print('mGBA passed: direct street trip, full intro, session isolation, return code, new file, reset, Continue and return.')
    finally:
        core.retro_unload_game()
        core.retro_deinit()


if __name__ == '__main__':
    replay(*sys.argv[1:])
