#!/usr/bin/env python3
"""Build isolated BORE updates from an extracted Dec 9 release. Never edit an input."""
from pathlib import Path
import argparse
import base64
import hashlib
import json
import sys
import zlib
from pack_updates import ep4,ep5,ep6,ep7,ep8,test_ep6,arcade_view,ballz_view,test_ballz_native,practice,watch,atelier
from pack_updates import shelf_install, ep5_shelf
from make_packs import bps_make,bps_apply,cancel,check_pack_header,FILES,SLOTS,TITLES,ROM0

HERE=Path(__file__).resolve().parent
RELEASE='f5f84638c1bb99205d2cbb5703d7a1089afe533d'
BASE='9792cf2ecb0ddf7585e0e8c8af82c5e411ab11a91b92ca353f95f313b172baee'
FULL='91f08f5d87fb09f145754b7e79e381f5c6d01a23476bb5696b75d8796a1dc6e3'
ORIGINALS={
    'BORE-EP1-BORE-OUT-MAN.bps': '5ea6d9fe538b9e7611dff027111eeeb6bc28073fac9bf104733d5bdb8203fd93',
    'BORE-EP2-BOREZIES.bps': '6971c1ea98572ba7ce94726cdbfc8bc4a50c29cf9cabfd18cec676aa482ae267',
    'BORE-EP3-WORLD-WAR-BORE.bps': 'd22f4f1c8ae1026771e9d7b6891301d0cf4574b3782a1846f9c67e0a64d55672',
    'BORE-EP4-BORTUA-FIGHTER.bps': '1b0f8734a924d1fb8dba7faf212bddccac864502193dbc42849ac122e76569e7',
    'BORE-EP6-BOREFORE-TIME.bps': 'e664ea8b7c5f281e8d76451abdeb1c26a444a89e01a3e868045a37fe9cd61dc2',
    'BORE-EP7-BOREAGOTCHI.bps': '7902fe850994cc7cfff53e781cfd95eb886f9876c58700e90e42a8d503b78a48',
    'BORE-EP8-BOREPILOGUE.bps': '5a85855f6eaaa16fef587393d7e31f706b86fb7927802bb19e95cfe176855cc9',
}
IDS=(1,2,3,4,7,8,6)
UPDATES={4:ep4,5:ep5,6:ep6,7:ep7,8:ep8}
BOUNDS={i:(a-ROM0,a-ROM0+n) for i,(a,n) in zip(IDS,SLOTS)}
BOUNDS[4]=(ep4.START,ep5.OFFSET)
BOUNDS[5]=(ep5.OFFSET,ep5.END)
TITLES=dict(zip(IDS,TITLES))
TITLES[5]="Doin' BorverTime"
NAMES=dict(zip(IDS,FILES))
NAMES[5]='BORE-EP5-Doin-BorverTime.bps'
SITE='BORE-EP4-8-Updater.html'
PREVIOUS_EP4='05be6916d8e1d9307c9882f72bcbf6887efaefa9fe02d3fe729595f7cc03c69f'
PREVIOUS_FULL='49fa1d07f6dacc13ade00bcfe400a313bb9e58c993c1cde590c8e95480c385b3'
PERSPECTIVE_FULL='e516696fee84c48667b6b6d58ea9b2bce2dd6955ba8b792af84a248e53d41575'
PERSPECTIVE='6c28a62cbd7d244726b23a15b5b24a1036172763009d68e95e4969151681643a'
PLUS_FULL='e721db0a7b47f9c8b2aaf64cd41a07e380c1b80662d90c816688ec37fdd87a26'
PLUS={
    4:'29d98965b1566c932ec5e4f44bcfe3b8523dae98d9dfe11cca300547d60dd39c',
    5:'9c136235bdd8caacb2c3821cfb1566dc3183100c9e5b82d79f87d43e607db0b9',
    6:'12bef5a653e43851678885043daea669b3c54913eee4a1a8db2b0dc88fcd441a',
    7:'923617cb16a7639fcbc92a3ccbb7941a3e8ff8bdf3860098cdc6773fc2ddd900',
    8:'a3c78657b6df21c7aa3d18a90e8c29fad761cfffddd89ebb026f68548d968070',
}
# Final pre-Overtime revisions at 52c1299 (built-in Night Shift).
CREW_FULL='67642d7c3d28e11d00d94d4649c77a4fbdfddcc0789ad0853ce58b8ae942d540'
CREW={
    4: '6e916635ddb1282ed64eca10e24e440e2d3fdf83d1c62b605ad9aac246cda312',
    5: 'fb8554435812ffcfdab145c27a22b6ae5dab9d5bec19dfd54684478159d35130',
    6: 'ae76af1a056651d0eb463e23f08156073d9f6c0d409712a88ee6d68e40074fd5',
    7: 'fb772fa68a1d27b101ea7e627cf2b385a1734a8d637aa3ae5167b4316c91776f',
    8: '17eb8cb4455763238bc1984cdd617013a089cd0029e0dbafdf09742144fc8ef1',
}
OVERTIME_FULL='7e05304aa18f323e6ba93e320eadc1b87ceb8372d7024163581112478f500d8d'
OVERTIME={
    4:'dc31a436bb48630cda80eb14bd3f3ccad959084d5cd1b13a9fbece823c1426e1',
    5:'910e9989c3e64764e1c3afbaf94c734d4334339da3b1c035cb80347d42debcd3',
    6:'1ac69641e880f304db6b617df37dceda0ce5f5543baa8d027fa5cc42a86a9f68',
    7:'8adb918fc6084a42ba710b6e9f4aa650a5f74588d9c29d1c31c7bd0b118e2c27',
    8:'ebc6a473c1937858bac7e2d3d450b44679ec110734edfabbc8abb7dcb34bc50e',
}
# Last six numbered patches at a406485, before the circuit and waterfront run.
NUMBERED_FULL='0f18757a13151fd8adbcebc9e7c244b81c1775dd07f9d8d0fb2d282055152b2c'
NUMBERED={**OVERTIME,
          4:'863cf8378e272c3ac8d651dcc8a49e572c47c3eb5e806d06c0b354081a890a80',
          5:'651ff60c2f3db18441c15bc287a8781b574649f56651a56b45f2fc8ee72e4f39'}
# Rival Circuit and Waterfront Run at 3227167.
CIRCUIT_FULL='0795e859cbc9e726f2428ed968c98ebfe4fdc1413cae8ad1c0c3e80d50fabafa'
CIRCUIT={
    4: '4f483b9aef1569c2b602457aaa6c9625f322630d8789b3ed25f9039b996e4f56',
    5: '9934cc31c2078f2b58eeb3d0a2bd2d1c7bf7963d6371af40666922ca944449a7',
    6: 'db16119c7f5d08f9697ebe1439cdde05b0092f34b7af4f0b6eb22cb3ee176e06',
    7: '96e8c7371cda842ba487e52e13f490f59599194f614d48ccef3cd59546709349',
    8: 'a7cff342872b027989404f2808f6e7c5a47bde3b086418b8531fa048c35b2d4e',
}
# Last six-patch release before integrating the resident versions (05ec154).
TUNED_FULL='09b3db2a2b1c1dbdde40afd41657692a0faad46be42b0c00ecf751af8b981675'
TUNED={
    4: 'e9fdc023d586a838b33eae8ddfb823ffd09880996b47d901897e9045d6af4e7c',
    5: 'd306a8e0b1ec3549bf5270b950afda81fde6da2e694de0bd5c17ef428e15bb32',
    6: '4e042e0a8e8a4fe0fe8138efea1992db849d2350f69945d9e34cb847004aac09',
    7: 'dcd082fe044a1239c8592a1ba3185861f4e4c477205d478148adb7217c4cdca8',
    8: '08c493211db7d02457bdd5247b9e1579070b1858262c524363dc9c93539a0a30',
}
# Previous combined set before applying the size-changing EP9 patch.
ENCORE_FULL='9c342af654d5b035b53d466b433d13e03647de788153a30cd9a05ca28df79db2'
ENCORE={
    4: '9031f9b6fb405160bdb4c3f34d61f58eb28d03b91dd020cba2ed3f6b83c24a56',
    5: '8acd1d9b2d287148b4c0a85f0fe7b72c77f7d849f64623cdac69f36d408144bf',
    6: '317af8b6e9012d3dff1637ec35dfbcc1b1580f89fa2debd8f6ddc8c192dd1f6b',
    7: 'f85b0afd6f2d8c812fbd3396f96205d47cc76b7a5d407bb9a662b7bbb3b41666',
    8: 'f2e3e3eb444d89e04879c8fc3c5c6ec2b6eab5716e30c9c1d8d5f427d8a4226b',
}
# Survival and Last Call at 42ae7e4, before adding EP9.
CLOSING_FULL='64d485f09938e5a509c0444e3150c83fe3e19363ddff629a947d26be81512cd4'
CLOSING={
    4: 'c19a1dd2146280039a2113c53e6776ffbd795c82d738d66a6810a8a7f5bf56f3',
    5: 'b44d18922222b1a2cbbf81ff5712888fe9222a3b27cab590196bdd25a16ef1da',
    6: 'ab86f51ef75b454cb126384216ba7a14f3f56de1d5dbc60678245bf90559df2e',
    7: '182ceb1f95fb3d1960694dc52f9143988348f6d8ed426e2ee5b0c5b5504b0192',
    8: '6b118e8a82b3a4327bb512959c991d26a7ca56968c6a8af6c739e93677886e7d',
}
DEC10={
    4:PREVIOUS_EP4,
    5:'ff59b54c3315ed36c0b0750750665c4c0fa47af6d67bf85c4f165d232c01a524',
    6:'cc582fc7254c168e6211f8b49681dd8c731733c93724216c03f8276dd6e22999',
    7:'6a000a597d8948e1b910c22be9cb6b6c1de2b93f822401a92fc948cadf50d179',
    8:'90a2a362e9dce4077053d9820be3baa3c87929c0ca643b1862fbbc92c04f482c',
}

def sha(b):
    return hashlib.sha256(b).hexdigest()

def read(path,expected):
    data=path.read_bytes()
    if sha(data)!=expected:raise ValueError(f'Unexpected Dec 9 source hash for {path.name}.')
    return data

def compensate(slot):
    # XOR compensation can be calculated just on this span. Equal local CRCs
    # remain equal when any identical prefix or suffix is attached.
    assert slot[-4:]==b'\xff'*4
    delta=slot.translate(bytes(reversed(range(256))))
    x=cancel(len(slot),len(slot)-4,0,delta)
    slot[-4:]=bytes(i^255 for i in x)
    assert zlib.crc32(slot)==zlib.crc32(b'\xff'*len(slot))
    return slot

def audit(bp,lo,hi,total,expected):
    """Independently decode every BPS operation. No literal, copy source or
    destination may straddle a boundary. Only SourceRead may touch neighbors."""
    pos=4
    def num():
        nonlocal pos
        val=0;shift=1
        while True:
            b=bp[pos];pos+=1
            val+=(b&127)*shift
            if b&128:return val
            shift<<=7;val+=shift
    assert bp[:4]==b'BPS1' and num()==total and num()==total
    meta=num();pos+=meta
    t=tr=0
    raw=bytearray()
    while pos<len(bp)-12:
        w=num();cmd=w&3;n=1+(w>>2)
        if cmd==0:
            assert t+n<=lo or t>=hi
        else:
            assert lo<=t and t+n<=hi and t==lo+len(raw)
            if cmd==1:
                raw+=bp[pos:pos+n];pos+=n
            else:
                assert cmd==3
                d=num();tr+=-(d>>1) if d&1 else d>>1
                assert lo<=tr<t and tr+n<=hi
                segment=raw[tr-lo:]
                raw+=(segment*((n+len(segment)-1)//len(segment)))[:n]
                tr+=n
        t+=n
    assert pos==len(bp)-12 and t==total and expected==raw

def verify(base,old,new,oldbp,patch,prev4,installed):
    crc=zlib.crc32(base)
    variants={}
    for n,(lo,hi) in BOUNDS.items():
        variants[n]=list(dict.fromkeys((base[lo:hi],old[lo:hi],new[lo:hi])))
        if n==4:variants[n].append(prev4)
        assert len(set(variants[n]))==(2 if n in (1,2,3,5) else 4 if n==4 else 3)
    lo,hi=BOUNDS[4]
    previous=new[:lo]+prev4+new[hi:]
    release_regions = {
        PREVIOUS_FULL: DEC10,
        PERSPECTIVE_FULL: {**DEC10, 4: PERSPECTIVE},
        PLUS_FULL: PLUS,
        CREW_FULL: CREW,
        OVERTIME_FULL: OVERTIME,
        NUMBERED_FULL: NUMBERED,
        CIRCUIT_FULL: CIRCUIT,
        TUNED_FULL: TUNED,
        ENCORE_FULL: ENCORE,
        CLOSING_FULL: CLOSING,
    }
    for image in installed:
        digest=sha(image)
        assert digest in release_regions, 'Unknown prior installation'
        expected_regions = release_regions[digest]
        assert image[shelf_install.PREFIX_END:ep4.START]==old[shelf_install.PREFIX_END:ep4.START]
        upgraded=image
        for n in UPDATES:
            a,b=BOUNDS[n]
            region=image[a:b]
            assert sha(region)==expected_regions[n]
            if region not in variants[n]:
                variants[n].append(region)
            assert bps_apply(patch[n],image)==image[:a]+new[a:b]+image[b:]
            upgraded=bps_apply(patch[n],upgraded)
        assert upgraded==image[:shelf_install.PREFIX_END]+new[shelf_install.PREFIX_END:]
    assert bps_apply(patch[4],previous)==new
    # Decode all twelve published and replacement BPS files with full CRC checks.
    for sets,ref in [(oldbp,old),(patch,new)]:
        for n,bp in sets.items():
            lo,hi=BOUNDS[n]
            if n==4 and sets is oldbp:hi=ep5.END
            audit(bp,lo,hi,len(base),ref[lo:hi])
            r=bps_apply(bp,base)
            assert r==base[:lo]+ref[lo:hi]+base[hi:]
            if n!=5:check_pack_header(r,IDS.index(n))
    for order in [(1,2,3,4,5,6,7,8),(8,7,6,5,4,3,2,1),(6,2,5,1,4,8,3,7)]:
        r=base
        for n in order:
            r=bps_apply((oldbp|patch)[n],r)
            assert bps_apply((oldbp|patch)[n],r)==r
        assert r==new
    # Upgrade all 128 original configurations in memory, verifying every result.
    source=bytearray(base)
    for mask in range(128):
        for j,n in enumerate(IDS):
            lo,hi=BOUNDS[n]
            source[lo:hi]=(old if mask&(1<<j) else base)[lo:hi]
        assert zlib.crc32(source)==crc
        r=bytes(source)
        for n in UPDATES:r=bps_apply(patch[n],r)
        assert r==source[:ep4.START]+new[ep4.START:]
    # All region combinations, including old/new/blank, and EP5 before EP4.
    # audit() proves these are the literal spans emitted by actual BPS commands.
    # Carry the prefix CRC across each level, reusing equal-length/equal-CRC spans.
    prefix=zlib.crc32(base[:0x1800000])
    count=1
    cursor=0x1800000
    for n in sorted(BOUNDS,key=BOUNDS.get):
        a,b=BOUNDS[n]
        assert cursor==a
        checks={zlib.crc32(data,prefix) for data in variants[n]}
        assert len(checks)==1 and all(len(data)==b-a for data in variants[n])
        prefix=checks.pop()
        cursor=b
        count*=len(variants[n])
    assert cursor==len(base) and prefix==crc
    if {sha(r) for r in installed}=={PREVIOUS_FULL,PERSPECTIVE_FULL}:
        assert count==7680
    if {sha(r) for r in installed}=={PREVIOUS_FULL,PERSPECTIVE_FULL,PLUS_FULL}:
        assert count==24000
    for n in UPDATES:
        lo,hi=BOUNDS[n]
        alternate=old[:lo]+new[lo:hi]+old[hi:]
        assert bps_apply(patch[n],old)==alternate and bps_apply(patch[n],new)==new
    return dict(original_installations_upgraded=128,mixed_layout_crc_checks=count,
                independently_audited_bps=len(oldbp)+len(patch),orders=3,repeat_application=True,
                base_and_first_three_unchanged=True,previous_ep4_only_upgrade=True,installed_upgrades=[sha(r) for r in installed])

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('gba',type=Path,help='Extracted December 9 GBA directory')
    a.add_argument('out',type=Path,help='New output directory')
    a.add_argument('--test-rom',type=Path,help='Optional new combined test ROM, never packaged')
    a.add_argument('--no-installer',action='store_true',help='Skip the legacy HTML export')
    a.add_argument('--installed',type=Path,action='append',default=[],
                   help='Also verify a December 10 all-packs or Perspective ROM (repeatable)')
    args=a.parse_args()
    if not __debug__:raise RuntimeError('Run without -O for mandatory verifications')
    base=read(args.gba/'bore-base.gba',BASE)
    old=read(args.gba/'bore.gba',FULL)
    oldbp={n:read(args.gba/'packs'/s,ORIGINALS[s]) for n,s in zip(IDS,FILES)}
    assert len(old)==len(base)==28704768
    crc=zlib.crc32(base)
    assert zlib.crc32(old)==crc==0xf38ed581
    assert base[:0x1800000]==old[:0x1800000]
    assert all(x==255 for x in base[0x1800000:])
    assert tuple(sorted(BOUNDS.values()))==tuple(zip([0x1800000]+sorted(b for _,b in BOUNDS.values())[:-1],sorted(b for _,b in BOUNDS.values())))
    assert max(b for _,b in BOUNDS.values())==len(old)
    new=bytearray(old)
    changes={}
    patch={}
    ballz_reference=None
    for n,mod in UPDATES.items():
        lo,hi=BOUNDS[n]
        single=bytearray(old)
        changes[n]=mod.apply(single)
        if n==4:
            prev4=bytes(compensate(single[lo:hi]))
            assert sha(prev4)==PREVIOUS_EP4
            arcade=arcade_view.apply(single)
            # Reconstruct the exact classic renderer in a scratch cartridge.
            # Its pixel hash remains mandatory; only the new silhouette is
            # allowed to differ in the native candidate comparison.
            reference=bytearray(single)
            ballz_view.apply(reference,classic=True)
            practice.apply(reference)
            atelier.apply(reference)
            ballz_reference=test_ballz_native.verify(reference)
            del reference
            changes[n].update(arcade=arcade,ballz=ballz_view.apply(single),
                              practice=practice.apply(single),atelier=atelier.apply(single),
                              optional_ep5_menu=False)
        if n==8:changes[n].update(watch.apply(single))
        assert len(single)==len(old) and single[:lo]==old[:lo] and single[hi:]==old[hi:]
        if n!=5:assert single[lo:lo+16]==old[lo:lo+16]
        # Cover hints describe only these updated challenges. Leave all
        # original headers, including the Fighter gate, intact.
        assert single[hi-8:hi-4] == b'\xff' * 4
        single[hi-8:hi-4] = b'TIP2'
        new[lo:hi]=compensate(single[lo:hi])
        meta=f'BORE EP{n} {TITLES[n]} for Dec 9 2026, f5f8463.'
        if n==5:meta+=' Open EP5 from the updated Expansion Packs menu with EP4 installed.'
        patch[n]=bps_make(len(base),lo,hi,new,crc,meta.encode())
    new=bytes(new)
    assert new[:ep4.START]==old[:ep4.START] and zlib.crc32(new)==crc
    for k in range(7):check_pack_header(new,k)
    print('Checking actual game paths',flush=True)
    gameplay={n:(test_ep6 if n==6 else m).verify_gameplay(new) for n,m in UPDATES.items()}
    gameplay[4].update(practice.verify(new))
    gameplay[8].update(watch.verify(new))
    gameplay[4].update(arcade=arcade_view.verify(new),ballz=ballz_view.verify(new))
    assert ballz_reference is not None
    gameplay[4]['ballz_classic_reference']=ballz_reference
    gameplay[4]['ballz_native']=test_ballz_native.verify(new,reference=ballz_reference)
    print('Checking BPS and compatibility',flush=True)
    matrix=verify(base,old,new,oldbp,patch,prev4,[p.read_bytes() for p in args.installed])
    print(matrix,flush=True)
    regions=[];files={'packs/'+NAMES[n]:patch[n] for n in patch}
    slot_only_sha=sha(new)
    new,shelf=shelf_install.install(new)
    gameplay[5].update(ep5_shelf.verify(new))
    gameplay[6].update(test_ep6.verify_shared(new))
    menu_patch=shelf_install.write_bps(len(base),crc,new,shelf_install.SPANS,
                                       'BORE Expansion Packs menu / before EP9')
    files[shelf_install.PRE_PATCH]=menu_patch
    for source in (base,old,new):
        assert bps_apply(menu_patch,source)==new[:shelf_install.PREFIX_END]+source[shelf_install.PREFIX_END:]
    assert bps_apply(menu_patch,new)==new
    for n in sorted(BOUNDS):
        lo,hi=BOUNDS[n]
        regions.append(dict(id=n,title=TITLES[n],lo=lo,hi=hi,blank=sha(base[lo:hi]),original=sha(old[lo:hi]),
                       revised=sha(new[lo:hi]) if n in UPDATES else None))
        if n in UPDATES:regions[-1].update(previous=DEC10[n],plus=PLUS[n],crew=CREW[n],overtime=OVERTIME[n],numbered=NUMBERED[n])
        if n==4:regions[-1]['perspective']=PERSPECTIVE
    manifest=dict(source=RELEASE,base_sha256=BASE,original_full_sha256=FULL,
                  updated_full_sha256=sha(new),slot_only_full_sha256=slot_only_sha,shelf=shelf,crc32=f'{crc:08x}',size=len(base),
                  prefix=sha(base[:0x1800000]),regions=regions,
                  changes=changes,gameplay=gameplay,compatibility=matrix)
    output=args.out
    output.mkdir(parents=True,exist_ok=False)
    (output/'packs').mkdir()
    for name,data in files.items():(output/name).write_bytes(data)
    (output/'verification.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    if args.test_rom:
        with args.test_rom.open('xb') as f:f.write(new)
    template=HERE/'pack_updates/updater.html'
    if not args.no_installer and template.exists():make_site(manifest,new,output)

def make_site(manifest,new,output):
    data={k:manifest[k] for k in ('size','prefix','regions','shelf')}
    for r in data['regions']:
        r['bytes']=base64.b64encode(new[r['lo']:r['hi']]).decode() if r['revised'] else None
    assert sha(new)==manifest['updated_full_sha256']
    write_installer(HERE/'pack_updates/updater.html',output/SITE,json.dumps(data,separators=(',',':')))

def write_installer(template_path,destination,catalog):
    template=template_path.read_text()
    assert template.count('__CATALOG__')==template.count('__SHELF_IMAGE__')==1
    screenshot=(HERE.parent/'docs/ep5-borvertime-shelf.png').read_bytes()
    image=base64.b64encode(screenshot).decode('ascii')
    destination.write_text(template.replace('__SHELF_IMAGE__',image).replace('__CATALOG__',catalog))

if __name__=='__main__':main()
