"""Append EP9 and apply the shared engine fixes without replacing a single pack."""
from pathlib import Path
from struct import pack
import os,argparse,base64,json,subprocess,tempfile,zlib
from build_pack_updates import sha,BASE,FULL,BOUNDS,read,IDS,NAMES,audit
from pack_updates.ep9_installs import generate
from make_packs import num,bps_apply
from pack_updates import ep9_engine as engine,ep9_save as save,ep9_city

HERE=Path(__file__).resolve().parent/'pack_updates'
END=0x1b60000
HOOK=0xd2ba4
STORY_HOOK=0xc377c
BASE_END=0x1800000
SPANS=[(STORY_HOOK,STORY_HOOK+8),(HOOK,HOOK+8),(save.START,save.END)]+[(engine.IMAGE+a,engine.IMAGE+b) for a,b,_ in (engine.RECT,engine.TEXT)]
PATCH='BORE-EP9-1-5.bps'
SITE='BORE-1-5-Updater.html'

def program():
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        ep9_city.write(d/'coast.h')
        (d/'visit.ld').write_text('''SECTIONS {
         . = 0x09b60000; .code : { KEEP(*(.entry)) *(.text*) *(.rodata*) }
         .vars : { *(.data*) *(.bss*) *(COMMON) }
         ASSERT(SIZEOF(.vars)==0,"must not have mutable global data")
        }''')
        subprocess.run(['arm-none-eabi-gcc','-mcpu=arm7tdmi','-mthumb','-O2','-fno-unwind-tables',
                        '-ffreestanding','-fno-builtin','-nostdlib','-fno-strict-aliasing','-I.',
                        '-Wl,-T,visit.ld','-o','visit.elf',str(HERE/'ep9.c'),'-lgcc'],cwd=d,check=True)
        syms=subprocess.check_output(['arm-none-eabi-nm','visit.elf'],cwd=d,text=True)
        entry=[int(line.split()[0],16)&~1 for line in syms.splitlines() if line.endswith(' ep9_story_entry')]
        assert entry==[0x09b60020],entry
        subprocess.run(['arm-none-eabi-objcopy','-O','binary','visit.elf','visit.bin'],cwd=d,check=True)
        return (d/'visit.bin').read_bytes()

def enhance(base):
    assert len(base)==END and base[HOOK:HOOK+8]==bytes.fromhex('55f730f90c9ba34a')
    assert base[0xd2e38:0xd2e3c]==pack('<I',0xa9f0)
    # Exact menu call, compare, branch, and following dispatch from the
    # December 9 release. Reject a different binary before touching it.
    assert base[STORY_HOOK:STORY_HOOK+12]==bytes.fromhex('84f7c6ff002801dafff7c6f8')
    assert base[0xc3a10:0xc3a14]==pack('<I',0x08f80288)
    # Pinned wallet and save ownership: exact original debit and credit
    # instructions, their literal pool, sgPid and sgDirty references.
    assert base[0x3c086:0x3c0a8]==bytes.fromhex('264cd91722686368121a8b41002b01da00220023e82b26dc22d00cc40122214b1a70')
    assert base[0x3c120:0x3c124]==pack('<I',0x0203d068)
    assert base[0x90ca0:0x90cc6]==bytes.fromhex('5346002517495b441c7b0a684b6812196b41002b01da00220023e82b00dceae2e823114a0cc1')
    assert base[0x90d04:0x90d08]==pack('<I',0x0203d068)
    assert base[0x561e8:0x561f8]==bytes.fromhex('4cb40102385b0003c48ff70860360202')
    assert base[0x561bc:0x561c4]==bytes.fromhex('231e0cd10c4b1c70')
    assert base[0x561ca:0x561d8]==bytes.fromhex('0a4b1b78002bf8d00020fff768ff')
    rom=bytearray(base)
    results=dict(renderer=engine.apply(rom),saves=save.apply(rom))
    rom[HOOK:HOOK+8]=pack('<HHI',0x4b00,0x4718,0x09b60001)
    rom[STORY_HOOK:STORY_HOOK+8]=pack('<HHI',0x4b00,0x4718,0x09b60021)
    game=program()
    assert len(game)+END<=0x2000000
    rom.extend(game)
    rom.extend(b'\xff'*(-len(rom)%0x10000))
    results['ep9_bytes']=len(game)
    return bytes(rom),results

def bps(base,new):
    meta=b'BORE 1.5 / EP9 - The Last Tram. Apply after any optional pack patches.'
    out=bytearray(b'BPS1'+num(len(base))+num(len(new))+num(len(meta))+meta)
    cursor=0
    for lo,hi in SPANS+[(END,len(new))]:
        assert base[cursor:lo]==new[cursor:lo]
        out.extend(num((lo-cursor-1)*4))
        out.extend(num((hi-lo-1)*4+1))
        out.extend(new[lo:hi])
        cursor=hi
    out.extend(pack('<II',zlib.crc32(base),zlib.crc32(new)))
    out.extend(pack('<I',zlib.crc32(out)))
    return bytes(out)

def catalog(meta,current,new):
    encode=lambda d:base64.b64encode(d).decode()
    assert sha(current)==meta['updated_full_sha256']
    data={k:meta[k] for k in ('size','prefix','regions')}
    for r in data['regions']:
        r['bytes']=encode(current[r['lo']:r['hi']]) if r['revised'] else None
    data['nine']=dict(size=len(new),prefix=sha(new[:BASE_END]),crc=f'{zlib.crc32(new):08x}',
        spans=[[a,encode(new[a:b])] for a,b in SPANS],tail=encode(new[END:]))
    data['priorNine']=dict(size=28901376,prefix='4fbe603676146b19dc38f26aea9385fe919a8bae95ccb2d38e3e272d27e810ad',
        crc='cb345a48',tail='eccef92076cbabadb04dd014bbd9e95191d31148389c47f7427e416f5c4e8e06')
    return json.dumps(data,separators=(',',':'))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('gba','packs','out'):p.add_argument(arg,type=Path)
    p.add_argument('--installed',type=Path,action='append',default=[])
    p.add_argument('--test-rom',type=Path)
    p.add_argument('--prior-ep9-patch',type=Path,help='Original December 10 EP9 patch, for a matching optional upgrade BPS')
    a=p.parse_args()
    base=read(a.gba/'bore-base.gba',BASE)
    full=read(a.gba/'bore.gba',FULL)
    packs=sorted((a.packs/'packs').glob('*.bps'))
    assert len(packs)==5
    current=full
    for path in packs:current=bps_apply(path.read_bytes(),current)
    meta=json.loads((a.packs/'verification.json').read_text())
    assert sha(current)==meta['updated_full_sha256'] and sha(base[:BASE_END])==meta['prefix']
    revised,results=enhance(base)
    patch=bps(base,revised)
    results.update(sha256=sha(patch),target_size=len(revised),base_input=sha(base),
                   base_output=sha(revised),tested=[],pack_bytes_unchanged=True)
    cases=[base,full,current,bps_apply(packs[0].read_bytes(),base),bps_apply(packs[0].read_bytes(),full)]
    cases.extend(path.read_bytes() for path in a.installed)
    for src in cases:
        result=bps_apply(patch,src)
        assert result==revised[:BASE_END]+src[BASE_END:END]+revised[END:]
        results['tested'].append(dict(source=sha(src),target=sha(result)))
    merged=bps_apply(patch,current)
    if a.test_rom:
        with a.test_rom.open('xb') as f:f.write(merged)
    dest=a.out
    dest.mkdir(parents=True,exist_ok=False)
    (dest/PATCH).write_bytes(patch)
    if a.prior_ep9_patch:
        oldpatch=read(a.prior_ep9_patch,'11b2acd2ff64318ff2aa59a9e7926693f245efd2127d2130585cbee543b193e2')
        earlier=bps_apply(oldpatch,base)
        assert sha(earlier)=='3a135eef7e2cfb26e172a559b405c927e08d4e521b2b9a0eba013cd92ba08d36'
        upgrade=bps(earlier,revised)
        for src in cases:
            previous=bps_apply(oldpatch,src)
            assert bps_apply(upgrade,previous)==revised[:BASE_END]+src[BASE_END:END]+revised[END:]
        (dest/'BORE-EP9-Active-Resident-Upgrade.bps').write_bytes(upgrade)
    template=(HERE/'ep9_updater.html').read_text()
    assert template.count('__CATALOG__')==1
    (dest/SITE).write_text(template.replace('__CATALOG__',catalog(meta,current,revised)))
    with tempfile.TemporaryDirectory() as tmp:
        for name in ('games','travel','depth','life_link'):
            exe=Path(tmp)/name
            subprocess.run(['cc','-O2','-fsanitize=address,undefined','-fno-sanitize-recover=all','-fno-pie','-no-pie',
                            str(HERE/('test_depth_models.c' if name=='depth' else 'test_ep9_'+name+'.c')),'-o',exe],check=True)
            results[name]=subprocess.check_output([exe],text=True,env=dict(os.environ,ASAN_OPTIONS="detect_leaks=0")).strip()
    results.update(engine_checks=engine.verify(current,merged),save_checks=save.verify(merged[:END]))
    results["post_ep9"]=generate(revised,merged,full,dest/"after-ep9",IDS,BOUNDS,NAMES,audit)
    (dest/'verification.json').write_text(json.dumps(results,indent=2)+'\n')
    print('EP9 checks passed',sha(merged))
if __name__=='__main__':main()
