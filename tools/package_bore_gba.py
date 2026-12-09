#!/usr/bin/env python3
"""Package exact tested GBA ROMs, matching seven patches and cover assets."""
import argparse,hashlib,json,shutil,zipfile,zlib
from pathlib import Path
from make_packs import FILES,TITLES,SLOTS,ROM0,PACK_IDS,bps_apply,check_pack_header
ROOT=Path(__file__).resolve().parents[1]
def digest(data):return hashlib.sha256(data).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--rom-dir',type=Path,required=True);p.add_argument('--creator-dir',type=Path,required=True)
    p.add_argument('--covers',type=Path,required=True);p.add_argument('--commit',required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();assert len(a.commit)==40
    full=(a.rom_dir/'bore.gba').read_bytes();base=(a.rom_dir/'bore-base.gba').read_bytes()
    assert len(full)==len(base) and full!=base
    assert len(FILES)==7 and set(p.name for p in (a.rom_dir/'packs').glob('*.bps'))==set(FILES)
    patches=[(a.rom_dir/'packs'/name).read_bytes() for name in FILES]
    # Reapply individual and all patches from the exact build, not a different
    # ROM sharing the deliberately invariant CRC32.
    individual=[]
    for i,(name,patch,(addr,size)) in enumerate(zip(FILES,patches,SLOTS)):
        rebuilt=bps_apply(patch,base);lo=addr-ROM0;hi=lo+size
        assert base[lo:hi]==b'\xff'*size and rebuilt[:lo]==base[:lo] and rebuilt[hi:]==base[hi:] and rebuilt[lo:hi]==full[lo:hi],name
        check_pack_header(full,i);check_pack_header(rebuilt,i)
        assert bps_apply(patch,rebuilt)==rebuilt,name
        individual.append({'filename':name,'title':TITLES[i],'pack_id':PACK_IDS[i],'slot':f'{addr:#010x}','sha256':digest(patch),'single_pack_rom_sha256':digest(rebuilt)})
    for order in (range(7),range(6,-1,-1)):
        r=base
        for i in order:r=bps_apply(patches[i],r)
        assert r==full,'all seven patches must reconstruct the full ROM'
    files={'GBA/bore.gba':full,'GBA/bore-base.gba':base,'GBA/bore-creator.gba':(a.creator_dir/'bore-creator.gba').read_bytes()}
    for name,data in zip(FILES,patches):files['GBA/packs/'+name]=data
    for item in sorted(a.covers.iterdir()):
        if item.is_file():files['Covers/'+item.name]=item.read_bytes()
    assert files['Covers/BORE-original-GBA-cover.jpg']==(ROOT/'tools/cover_bore_gba.jpg').read_bytes()
    assert 'Covers/BORE-EP1-BORE-OUT-MAN-scene-proof.png' in files
    files['Covers/expansion-cover-plan.md']=(ROOT/'docs/expansion-covers/README.md').read_bytes()
    files['Covers/front-layout.pdf']=(ROOT/'docs/expansion-covers/front-layout.pdf').read_bytes()
    files['RELEASE-NOTES.md']=(ROOT/'docs/GBA_BOREZIES_WAR_PASS_2026-12-09.md').read_bytes()
    files['BATTLE-SCENARIOS.md']=(ROOT/'docs/BATTLE_SCENARIOS.md').read_bytes()
    files['PREVIOUS-REMAINING-EXPANSIONS-PASS.md']=(ROOT/'docs/GBA_REMAINING_EXPANSIONS_2026-12-07.md').read_bytes()
    files['PREVIOUS-SIDEGAME-PASS.md']=(ROOT/'docs/GBA_EXPANSION_PASS_2026-12-06.md').read_bytes()
    files['PREVIOUS-CONTENT-PASS.md']=(ROOT/'docs/GBA_CONTENT_PASS_2026-12-06.md').read_bytes()
    files['EXPANSION-SONGS.md']=(ROOT/'docs/EXPANSION_SONG_REWARDS.md').read_bytes()
    files['HORDE-CONTRACTS.md']=(ROOT/'docs/EP2_HORDE_CONTRACTS.md').read_bytes()
    files['README.txt']=('BORE ORIGINAL GBA COMPLETE SET\nSource '+a.commit+'\n\n'
        'Play GBA/bore.gba for all seven expansions, or patch only the wanted packs onto bore-base.gba.\n'
        'Do NOT patch a different release or use older mismatched BPS files.\n'
        'The full ROM already includes every expansion. Creator is a separate demo.\n'
        'RELEASE-NOTES.md lists the new BOREZIES and WORLD WAR BORE content and improvements.\n'
        'BATTLE-SCENARIOS.md lists twelve new short runs, six new maps, controls and result grades.\n'
        'PREVIOUS-REMAINING-EXPANSIONS-PASS.md retains the space, Front Line, fighting and epilogue changes.\n'
        'PREVIOUS-SIDEGAME-PASS.md retains the pet, kingdom, Borezies and completion-music changes.\n'
        'EXPANSION-SONGS.md lists each pack, its song rewards and the exact completion requirements.\n'
        'PREVIOUS-CONTENT-PASS.md retains the preceding activity, music and HUD notes.\n'
        'HORDE-CONTRACTS.md lists all six finite Horde Contracts and how to enter them.\n'
        'Original game cover and EP1 scene proof are in Covers. Other six covers are concepts.\n'
        'Keep a backup of saves. Hardware performance has not been certified.\n').encode()
    files['SOURCE_COMMIT.txt']=(a.commit+'\n').encode()
    manifest={'source_commit':a.commit,'base_crc32':f'{zlib.crc32(base):08x}','full_rom_bytes':len(full),'packs':individual,'patch_roundtrip':'each separate, duplicate application of each, all forward and reverse, exact runtime headers passed',
        'files':{k:{'bytes':len(v),'sha256':digest(v)} for k,v in files.items()}}
    files['MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode()
    files['SHA256SUMS.txt']=''.join(f'{digest(v)}  {k}\n' for k,v in sorted(files.items())).encode()
    a.out.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(a.out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for k,v in sorted(files.items()):z.writestr(k,v)
    with zipfile.ZipFile(a.out) as z:
        assert z.testzip() is None and set(z.namelist())==set(files)
        for k,v in files.items():assert digest(z.read(k))==digest(v)
    print('Complete GBA set verified:',a.out,'bytes',a.out.stat().st_size)
if __name__=='__main__':main()
