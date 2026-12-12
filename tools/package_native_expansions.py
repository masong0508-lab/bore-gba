#!/usr/bin/env python3
"""Validate the exact nine-episode native cartridge family for delivery.

The linked EP5/EP9 episodes live in the base. Only the seven ordinary
slot packs have independent BPS files. Do not combine them with patches
for the pinned December 9 overlay or the regular seven-pack build.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
from make_packs import FILES,TITLES,SLOTS,ROM0,SLOTS_END,PACK_IDS,bps_apply,check_pack_header

ROOT=Path(__file__).resolve().parents[1]
def sha(data):
    return hashlib.sha256(data).hexdigest()
def verify_family(full,base,patches):
    if len(full)!=SLOTS_END-ROM0 or len(base)!=len(full):
        raise ValueError("Native ROM size mismatch")
    if base[:SLOTS[0][0]-ROM0]!=full[:SLOTS[0][0]-ROM0]:
        raise ValueError("Native base prefix does not match the full ROM")
    if set(patches)!=set(FILES):
        raise ValueError("Missing or unexpected native slot patches")
    records=[]
    for i,(addr,size) in enumerate(SLOTS):
        lo=addr-ROM0;hi=lo+size;patch=patches[FILES[i]]
        if base[lo:hi]!=b'\xff'*size:
            raise ValueError("Native base slot is not empty")
        check_pack_header(full,i)
        rebuilt=bps_apply(patch,base)
        if rebuilt[:lo]!=base[:lo] or rebuilt[hi:]!=base[hi:] or rebuilt[lo:hi]!=full[lo:hi]:
            raise ValueError(f"{FILES[i]} does not reconstruct its exact slot")
        if bps_apply(patch,rebuilt)!=rebuilt:
            raise ValueError("Repeated patch changed the ROM")
        records.append({"episode":int(FILES[i].split("-")[1][2:]),"file":"packs/"+FILES[i],
                        "title":TITLES[i],"slot_id":PACK_IDS[i],"sha256":sha(patch)})
    for order in (range(7),range(6,-1,-1)):
        result=base
        for i in order:
            result=bps_apply(patches[FILES[i]],result)
        if result!=full:
            raise ValueError("Native patch chain does not reproduce full cartridge")
    return records

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--full",type=Path,required=True)
    ap.add_argument("--base",type=Path,required=True)
    ap.add_argument("--packs",type=Path,required=True)
    ap.add_argument("--commit",required=True)
    ap.add_argument("--out",type=Path,required=True)
    a=ap.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}",a.commit):
        raise ValueError("Invalid source revision")
    full=a.full.read_bytes();base=a.base.read_bytes()
    patches={p.name:p.read_bytes() for p in a.packs.glob("*.bps")}
    records=verify_family(full,base,patches)
    files={"bore-native-ep9.gba":full,"bore-native-ep9-base.gba":base}
    files.update({"packs/"+k:v for k,v in patches.items()})
    files["START-HERE.md"]=(ROOT/"docs/NATIVE_EP9.md").read_bytes()
    files["LEGACY-TRANSFER.md"]=(ROOT/"docs/LEGACY_TRANSFER.md").read_bytes()
    files["DEVELOPMENT-CHECKPOINT.md"]=(ROOT/"CURRENT_BUILD.md").read_bytes()
    manifest={"source_commit":a.commit,"family":"BORE original source-linked EP1-9",
              "full_episode_numbers":list(range(1,10)),
              "linked_episodes":[{"episode":5,"requires_slot_episode":4},{"episode":9,"requires_saved_life":True}],
              "slot_patches":sorted(records,key=lambda r:r["episode"]),
              "patch_compatibility":"Only the exact SHA256-matched native base in this package; never mix patch families.",
              "files":{k:{"bytes":len(v),"sha256":sha(v)} for k,v in files.items()}}
    files["MANIFEST.json"]=(json.dumps(manifest,indent=2)+"\n").encode()
    files["SHA256SUMS"]=''.join(f"{sha(v)}  {k}\n" for k,v in sorted(files.items())).encode()
    a.out.mkdir(parents=True,exist_ok=True)
    for name,data in files.items():
        dest=a.out/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
    for name,data in files.items():
        if sha((a.out/name).read_bytes())!=sha(data):raise IOError("Delivery copy mismatch")
    print("Native nine-episode family verified:",a.commit,"seven independent slots, two linked episodes; all patches and manifests written")

if __name__=="__main__":main()
