"""Compare the two native street renderers on mGBA. Pass an EP9 .gba and mgba_libretro.so."""
import argparse
import ctypes as C
import json
import struct
from pathlib import Path
import subprocess
import tempfile

import ep9_city

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGIN = 0x1b60000
FRAMES = 96


def image(rom, directory, ref):
    directory.mkdir()
    for name in ('ep9.c', 'ep9_trip.h', 'ep9_waterfront.h', 'ep9_games.h'):
        source = (subprocess.check_output(['git', 'show', f'{ref}:tools/pack_updates/{name}'], cwd=ROOT)
                  if ref else (HERE/name).read_bytes())
        if name == 'ep9.c':
            needle = b'  trip();'
            assert source.count(needle) == 1
            source = b'static void render_probe(void);\n' + source.replace(needle, b'  render_probe();')
            source += (HERE/'test_ep9_render.inc').read_bytes()
        (directory/name).write_bytes(source)
    ep9_city.write(directory/'coast.h')
    (directory/'draw.ld').write_text('SECTIONS { . = 0x09b60000; .code : { KEEP(*(.entry)) *(.text*) *(.rodata*) } }')
    flags = ['-DOLD_DRAW'] if ref else []
    subprocess.run(['arm-none-eabi-gcc', '-mcpu=arm7tdmi', '-mthumb', '-O2', '-ffreestanding',
                    '-fno-unwind-tables', '-fno-builtin', '-fno-strict-aliasing', '-nostdlib', *flags,
                    '-Wl,-T,draw.ld', '-o', 'draw.elf', 'ep9.c', '-lgcc'], cwd=directory, check=True)
    subprocess.run(['arm-none-eabi-objcopy', '-O', 'binary', 'draw.elf', 'draw.bin'], cwd=directory, check=True)
    assert rom[0xd2ba4:0xd2bac] == bytes.fromhex('004b18470100b609')
    return rom[:ORIGIN] + (directory/'draw.bin').read_bytes()


def run(core_path, data, batches):
    core = C.CDLL(str(core_path))
    callbacks = []
    select = False

    def hook(name, result, args, fn):
        cb = C.CFUNCTYPE(result, *args)(fn)
        callbacks.append(cb)
        getattr(core, 'retro_set_'+name)(cb)

    hook('environment', C.c_bool, [C.c_uint, C.c_void_p],
         lambda cmd,p: cmd==10 and C.cast(p,C.POINTER(C.c_uint))[0]==2)
    result = None

    def video(ptr, width, height, pitch):
        nonlocal result
        if not ptr or width!=240 or height!=160:
            return
        pixels=C.cast(ptr,C.POINTER(C.c_uint16))
        def byte(i):
            value=pixels[(i//width)*(pitch//2)+i%width]
            return (value>>11)|(((value>>6)&7)<<5)
        if bytes(byte(i) for i in range(4))==b'R9PE':
            count=2*batches*FRAMES
            data=bytes(byte(i) for i in range(4,(1+count)*4))
            result=list(struct.unpack('<'+'I'*count,data))
    hook('video_refresh', None, [C.c_void_p,C.c_uint,C.c_uint,C.c_size_t], video)
    hook('audio_sample', None, [C.c_short,C.c_short], lambda *args: None)
    hook('audio_sample_batch', C.c_size_t, [C.c_void_p,C.c_size_t], lambda _,n:n)
    hook('input_poll', None, [], lambda:None)
    hook('input_state', C.c_short, [C.c_uint]*4, lambda port,dev,idx,b:int(select and (port,dev,idx,b)==(0,1,0,2)))

    class Cart(C.Structure):
        _fields_=[('path',C.c_char_p),('data',C.c_void_p),('size',C.c_size_t),('meta',C.c_char_p)]

    core.retro_init()
    buf=C.create_string_buffer(data)
    cart=Cart(b'draw.gba',C.cast(buf,C.c_void_p),len(data),None)
    assert core.retro_load_game(C.byref(cart))
    core.retro_set_controller_port_device(0,1)
    for n in range(12000):
        select = 1100<=n<1150
        core.retro_run()
        if result is not None:
            break
    else:
        raise RuntimeError('native fixture did not finish')
    core.retro_unload_game()
    core.retro_deinit()
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rom',type=Path)
    parser.add_argument('core',type=Path)
    parser.add_argument('--baseline',default='3227167')
    parser.add_argument('--before-only',action='store_true')
    args=parser.parse_args()
    rom=args.rom.read_bytes()
    with tempfile.TemporaryDirectory() as tmp:
        old=run(args.core,image(rom,Path(tmp)/'old',args.baseline),6)
        if args.before_only:
            print([sum(old[k*FRAMES*2:(k+1)*FRAMES*2:2])*64 for k in range(6)])
            return
        new=run(args.core,image(rom,Path(tmp)/'new',None),8)
    report={}
    for k,name in enumerate(('street_idle','street_walk','street_hops','courier_idle','courier_walk','courier_hops')):
        start,end=k*2*FRAMES,(k+1)*2*FRAMES
        for frame,(a,b) in enumerate(zip(old[start+1:end:2],new[start+1:end:2])):
            assert a==b,(name,frame,hex(a),hex(b))
        original=sum(old[start:end:2])*64
        updated=sum(new[start:end:2])*64
        assert updated<original,(name,original,updated)
        report[name]=dict(frames=FRAMES,before_cycles=original,after_cycles=updated)
    cached=new[6*2*FRAMES:7*2*FRAMES]
    full=new[7*2*FRAMES:]
    for frame,(a,b) in enumerate(zip(cached[1::2],full[1::2])):
        assert a==b,('pinned waybill',frame,hex(a),hex(b))
    report['pinned_map']=dict(frames=FRAMES,cached_cycles=sum(cached[::2])*64,
                              full_repaint_cycles=sum(full[::2])*64)
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
