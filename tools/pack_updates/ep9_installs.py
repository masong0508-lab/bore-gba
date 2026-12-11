"""Generate matching slot-only BPS files for a game already expanded to EP9."""
import hashlib,zlib
from make_packs import bps_make,bps_apply,check_pack_header
from verify_bore1_current_gba import original_clips

def generate(base,merged,original,folder,ids,bounds,names,audit):
    folder.mkdir()
    assert len(base)==len(merged) and zlib.crc32(base)==zlib.crc32(merged)
    crc=zlib.crc32(base)
    patches={}
    hashes={}
    for i in sorted(bounds):
        lo,hi=bounds[i]
        bp=bps_make(len(base),lo,hi,merged,crc,f'BORE 1.5 only / expansion {i}'.encode())
        audit(bp,lo,hi,len(base),merged[lo:hi])
        assert bps_apply(bp,base)==base[:lo]+merged[lo:hi]+base[hi:]
        assert bps_apply(bp,merged)==merged
        if i<4:assert merged[lo:hi]==original[lo:hi]
        patches[i]=bp
        fn='1.5-'+names[i]
        (folder/fn).write_bytes(bp)
        hashes[fn]=hashlib.sha256(bp).hexdigest()
    for order in (range(1,9),range(8,0,-1),(5,3,4,7,2,1,8,6)):
        image=base
        for n in order:image=bps_apply(patches[n],image)
        assert image==merged
    # EP5 has a separate installation region and requires the native EP4 pack
    # for play. Check every native layout with EP5 both present and absent.
    src=bytearray(base)
    for mask in range(256):
        for i in bounds:
            lo,hi=bounds[i]
            src[lo:hi]=(merged if mask&(1<<(i-1)) else base)[lo:hi]
        assert zlib.crc32(src)==crc
        for index,i in enumerate(ids):
            if mask&(1<<(i-1)):check_pack_header(src,index)
            else:assert src[bounds[i][0]:bounds[i][0]+16]==b'\xff'*16
    clips=original_clips()
    for data in clips.values():
        at=original.index(data)
        assert at+len(data)<=0x1800000
        assert base[at:at+len(data)]==merged[at:at+len(data)]==data
    return dict(hashes=hashes,layout_checks=256,order_checks=3,repeated=8,original_voice_offsets=len(clips))
