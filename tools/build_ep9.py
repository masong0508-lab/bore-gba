"""Append EP9 and apply the shared engine fixes without replacing a single pack."""
from pathlib import Path
from struct import pack
import os,argparse,base64,json,subprocess,tempfile,zlib
from build_pack_updates import sha,BASE,FULL,BOUNDS,read,IDS,NAMES,audit,write_installer
from pack_updates.ep9_installs import generate
from pack_updates.test_ep6 import verify_shared as verify_dispatch
from pack_updates.test_ep9_bridge import verify as verify_bridge
from make_packs import bps_apply
from pack_updates import danny,test_danny,ep9_engine as engine,ep9_save as save,ep9_city,shelf_install,ep5_shelf,player_patches

HERE=Path(__file__).resolve().parent/'pack_updates'
END=0x1b60000
HOOK=0xd2ba4
BASE_END=0x1800000
ENGINE_SPANS=[(HOOK,HOOK+8),(save.START,save.END)]+[(engine.IMAGE+a,engine.IMAGE+b) for a,b,_ in (engine.RECT,engine.TEXT)]
SPANS=sorted(ENGINE_SPANS+shelf_install.SPANS+[danny.SPAN])
# Hashes of the December 10 Last Tram build at 52c1299. Slots are CRC neutral.
PRIOR_SIZE=28901376
PRIOR_CRC=0xcb345a48
PRIOR_TAIL='eccef92076cbabadb04dd014bbd9e95191d31148389c47f7427e416f5c4e8e06'
PRIOR_PREFIX='4fbe603676146b19dc38f26aea9385fe919a8bae95ccb2d38e3e272d27e810ad'
OVERTIME_CRC=0x9a4f72f2
OVERTIME_TAIL='9eb726fb8c12bccdaab37caf43c10925d9c80ad629191ebe051969e1917df569'
NUMBERED_PREFIX='8c8df475b054524b1ded84006648dc1d75add63e2bec20242597faceebb0fd7f'
NUMBERED_CRC=0x483d80ba
NUMBERED_TAIL='60bd7a74238e47fb807060bf79d898f029fcdbddccd98a9b42ac788bb1b86a51'
EP9_TAIL='acf1ab6de9780d9644a71484c1dc0871eca86e51cf327595d6c07c11217e5bbb'
PATCH='BORE-EP9-1-5.bps'
REFRESH='BORE-EP9-Overtime-from-Last-Tram.bps'
SITE='BORE-1-5-Updater.html'

def program(resident_candidate=False,with_danny=False):
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        ep9_city.write(d/'coast.h',perspective=resident_candidate)
        (d/'visit.ld').write_text('''SECTIONS {
         . = 0x09b60000; .code : { KEEP(*(.entry)) *(.text*) *(.rodata*) }
         .vars : { *(.data*) *(.bss*) *(COMMON) }
         ASSERT(SIZEOF(.vars)==0,"must not have mutable global data")
        }''')
        # A Thumb-1 return can pop the link address into r1. GCC IPA-RA
        # reused that register as the Dispatch label's Y coordinate after
        # courierPlan. Keep the normal caller-saved ABI for this episode.
        subprocess.run(['arm-none-eabi-gcc','-mcpu=arm7tdmi','-mthumb','-O2','-fno-unwind-tables',
                        '-ffreestanding','-fno-builtin','-nostdlib','-fno-strict-aliasing','-I.',
                        *(['-DBORE_RESIDENT_TRIP','-fno-ipa-ra'] if resident_candidate else []),
                        *(['-DBORE_DANNY'] if with_danny else []),
                        '-Wl,-T,visit.ld','-o','visit.elf',str(HERE/'ep9.c'),'-lgcc'],cwd=d,check=True)
        subprocess.run(['arm-none-eabi-objcopy','-O','binary','visit.elf','visit.bin'],cwd=d,check=True)
        return (d/'visit.bin').read_bytes()

def enhance(base,shelf,resident_candidate=False,danny_source=None):
    assert not danny_source or resident_candidate
    assert len(base)==END and base[HOOK:HOOK+8]==bytes.fromhex('55f730f90c9ba34a')
    assert base[0xd2e38:0xd2e3c]==pack('<I',0xa9f0)
    rom=bytearray(base)
    results=dict(renderer=engine.apply(rom),saves=save.apply(rom))
    rom[HOOK:HOOK+8]=pack('<HHI',0x4b00,0x4718,0x09b60001)
    assert sha(rom[:BASE_END])==PRIOR_PREFIX
    for offset,payload in shelf['spans']:
        patch=base64.b64decode(payload,validate=True)
        rom[offset:offset+len(patch)]=patch
    game=program(resident_candidate,bool(danny_source))
    if resident_candidate:
        # The new entry is separate from the original title detour. Check
        # its version, Thumb address, ROM bounds and deterministic payload.
        from struct import unpack_from
        for start,signature,label in ((40,0x32525442,'resident'),(56,0x31544742,'guest')):
            magic,entry=unpack_from('<II',game,start-8)
            assert magic==signature and entry==0x09b60001+start
            opcode,branch=unpack_from('<HH',game,start)
            assert opcode&0xff00==0x4b00 and branch==0x4718
            literal=start+4+(opcode&255)*4
            target=unpack_from('<I',game,literal)[0]
            assert target&1 and 0x09b60040<=target<0x08000000+END+len(game)
            results[label+'_bridge']=dict(version=(magic>>24)-ord('0'),entry=hex(entry),target=hex(target),read_only=True)
        assert game==program(True,bool(danny_source))
        results['waterfront_art']=ep9_city.verify_perspective()
    assert len(game)+END<=0x2000000
    rom.extend(game)
    if danny_source:results.update(danny.install(rom,danny_source))
    rom.extend(b'\xff'*(-len(rom)%0x10000))
    results['ep9_bytes']=len(game)
    return bytes(rom),results

def catalog(meta,current,new):
    encode=lambda d:base64.b64encode(d).decode()
    assert sha(current)==meta['slot_only_full_sha256']
    data={k:meta[k] for k in ('size','prefix','regions','shelf')}
    for r in data['regions']:
        r['bytes']=encode(current[r['lo']:r['hi']]) if r['revised'] else None
    data['priorOvertime']=dict(size=PRIOR_SIZE,crc=f'{OVERTIME_CRC:08x}',tail=OVERTIME_TAIL)
    data['priorNumbered']=dict(size=PRIOR_SIZE,crc=f'{NUMBERED_CRC:08x}',tail=NUMBERED_TAIL,prefix=NUMBERED_PREFIX)
    data['priorNine']=dict(size=PRIOR_SIZE,crc=f'{PRIOR_CRC:08x}',tail=PRIOR_TAIL)
    data['nine']=dict(size=len(new),prefix=sha(new[:BASE_END]),legacyPrefix=PRIOR_PREFIX,crc=f'{zlib.crc32(new):08x}',
        spans=[[a,encode(new[a:b])] for a,b in SPANS],tail=encode(new[END:]))
    return json.dumps(data,separators=(',',':'))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('gba','packs','out'):p.add_argument(arg,type=Path)
    p.add_argument('--installed',type=Path,action='append',default=[])
    p.add_argument('--test-rom',type=Path)
    p.add_argument('--player-patches',type=Path,help='Output the six individual EP4–EP9 patches')
    p.add_argument('--prior-ep9',type=Path,help='Verify migration from an existing Last Tram ROM')
    p.add_argument('--overtime-ep9',type=Path,help='Verify the previous Overtime cartridge')
    p.add_argument('--resident-candidate',action='store_true',help='Build the new resident bridge; do not claim the historical release hash')
    p.add_argument('--danny-source',type=Path,help='Pinned Danny Steel game checkout for the Last Tram connection')
    a=p.parse_args()
    base=read(a.gba/'bore-base.gba',BASE)
    full=read(a.gba/'bore.gba',FULL)
    packs=sorted((a.packs/'packs').glob('*.bps'))
    assert len(packs)==5
    current=full
    for path in packs:current=bps_apply(path.read_bytes(),current)
    meta=json.loads((a.packs/'verification.json').read_text())
    assert sha(current)==meta['slot_only_full_sha256'] and sha(base[:BASE_END])==meta['prefix']
    revised,results=enhance(base,meta['shelf'],a.resident_candidate,a.danny_source)
    if not a.resident_candidate:
        assert sha(revised[END:])==EP9_TAIL
    results.update(resident_candidate=a.resident_candidate,episode_sha256=sha(revised[END:]))
    shared=sorted(shelf_install.SPANS+([danny.SPAN] if a.danny_source else []))
    patch=shelf_install.write_bps(len(base),zlib.crc32(base),revised,sorted(ENGINE_SPANS+shared)+[(END,len(revised))],
                                  'BORE / Expansion Pack 9: Bore 1.5')
    menu=(a.packs/shelf_install.PRE_PATCH).read_bytes()
    with_menu=bps_apply(menu,current)
    assert sha(with_menu)==meta['updated_full_sha256']
    results.update(sha256=sha(patch),target_size=len(revised),base_input=sha(base),
                   base_output=sha(revised),tested=[],pack_bytes_unchanged=True)
    cases=[base,full,current,with_menu,bps_apply(packs[0].read_bytes(),base),bps_apply(packs[0].read_bytes(),full)]
    cases.extend(path.read_bytes() for path in a.installed)
    for src in cases:
        result=bps_apply(patch,src)
        assert result==revised[:BASE_END]+src[BASE_END:END]+revised[END:]
        results['tested'].append(dict(source=sha(src),target=sha(result)))
    merged=bps_apply(patch,current)
    if a.danny_source:results.update(test_danny.verify(merged,full))
    if a.test_rom:
        with a.test_rom.open('xb') as f:f.write(merged)
    refresh=shelf_install.write_bps(PRIOR_SIZE,PRIOR_CRC,revised,shared+[(END,len(revised))],
                                    'BORE Overtime and Expansion Packs menu / original Last Tram')
    menu_after=shelf_install.write_bps(PRIOR_SIZE,OVERTIME_CRC,revised,shared+[(END,len(revised))],
                                       'BORE Expansion Packs menu / after EP9 Overtime')
    if a.overtime_ep9:
        previous=a.overtime_ep9.read_bytes()
        assert sha(previous[:BASE_END])==PRIOR_PREFIX and sha(previous[END:])==OVERTIME_TAIL
        assert bps_apply(menu_after,previous)==revised[:BASE_END]+previous[BASE_END:END]+revised[END:]
        results['overtime_menu_upgrade']=sha(previous)
    if a.prior_ep9:
        prior=a.prior_ep9.read_bytes()
        assert len(prior)==PRIOR_SIZE and sha(prior[END:])==PRIOR_TAIL
        assert sha(prior[:BASE_END])==PRIOR_PREFIX and zlib.crc32(prior)==PRIOR_CRC
        assert bps_apply(refresh,prior)==revised[:BASE_END]+prior[BASE_END:END]+revised[END:]
        results['prior_ep9_upgrade']=sha(prior)
    dest=a.out
    dest.mkdir(parents=True,exist_ok=False)
    (dest/shelf_install.POST_PATCH).write_bytes(menu_after)
    (dest/PATCH).write_bytes(patch)
    (dest/REFRESH).write_bytes(refresh)
    if not a.player_patches:
        write_installer(HERE/'ep9_updater.html',dest/SITE,catalog(meta,current,revised))
    with tempfile.TemporaryDirectory() as tmp:
        for name in ('games','travel'):
            exe=Path(tmp)/name
            subprocess.run(['cc','-O2','-fsanitize=address,undefined','-fno-sanitize-recover=all','-fno-pie','-no-pie',
                            *(['-DBORE_RESIDENT_TRIP'] if a.resident_candidate else []),
                            str(HERE/('test_ep9_'+name+'.c')),'-o',exe],check=True)
            results[name]=subprocess.check_output([exe],text=True,env=dict(os.environ,ASAN_OPTIONS="detect_leaks=0")).strip()
    if a.resident_candidate:
        results['resident_bridge_bus_checks']=verify_bridge(merged)
    results.update(shelf_checks=ep5_shelf.verify(merged),dispatch_checks=verify_dispatch(merged),combined_rom_sha256=sha(merged))
    results.update(engine_checks=engine.verify(current,merged),save_checks=save.verify(merged[:END]))
    results["post_ep9"]=generate(revised,merged,full,dest/"after-ep9",IDS,BOUNDS,NAMES,audit)
    (dest/'verification.json').write_text(json.dumps(results,indent=2)+'\n')
    if a.player_patches:
        player_patches.write(a.player_patches,a.packs,base,full,merged,patch,BOUNDS,NAMES)
    print('EP9 checks passed',sha(merged))
if __name__=='__main__':main()
