#!/usr/bin/env python3
"""Version-locked GBA content baseline. Generate or compare an audit manifest.
Intentionally fail rather than silently accept a relocated or rebuilt layout.
For a fresh source build, port the semantic extraction to its actual symbols.
"""
from pathlib import Path
import hashlib,json,struct,sys
from patch_v12 import audit_regions
from patch_v11 import S,TOTAL,CUT,SLOT,TRAMP,HOOK,B
sha=lambda b:hashlib.sha256(b).hexdigest()
def snapshot(b):
    assert len(b)<=2**25 and b[0xbd]==((-sum(b[0xa0:0xbd])-0x19)&255)
    regs,nevents=audit_regions(b)
    names=[]
    for i in range(44):
        p,a,x=struct.unpack_from('<III',b,0xe8a06c+i*12);p-=B
        names.append(b[p:b.index(0,p,p+128)].decode('utf8'))
    slots=[0x1800000,0x1840000,0x18a0000,0x18e0000,0x1a20000,0x1a60000,0x1aa0000,0x1b60000]
    # Hash stereo blocks with their history bytes in logical play order.
    d=0x1060000-0x1b60000;h=hashlib.sha256()
    for i in range(TOTAL):
        p=S+i*60+d if i<1844 else 0x961658+(i-1844+1)*60 if i<CUT else SLOT+(i-CUT+1)*60
        assert p+60<=len(b);h.update(b[p:p+60])
        if i:h.update(bytes((b[p-1],b[p-58])))
    return dict(rom_sha256=sha(b),rom_bytes=len(b),track_names=names,tracker_events=nevents,live_regions=[{'description':t,'size':n,'sha256':h} for p,n,t,h in regs],pack_hashes=[sha(b[a:z]) for a,z in zip(slots,slots[1:])],winner_stereo_sha256=h.hexdigest(),meter_60hz_code_sha256=sha(b[0x5e68:0x5e68+880]),meter_update_hook_sha256=sha(b[0xcc538:0xcc53c]),meter_narrow_dma_hook_sha256=sha(b[0xcc1f8:0xcc202]))
if __name__=='__main__':
    mode,rom,manifest=sys.argv[1:];s=snapshot(Path(rom).read_bytes());p=Path(manifest)
    if mode=='create':p.write_text(json.dumps(s,indent=1));print('Created V13 content lock.')
    elif mode=='check':
        expected=json.loads(p.read_text());changes=[k for k in expected if s.get(k)!=expected[k]]
        if changes:raise SystemExit('REGRESSION GUARD: differences require explicit approval: '+', '.join(changes))
        print('PASS: V13 ROM, audio, pack and visualizer content lock matches')
    else:raise SystemExit('Use create or check')
