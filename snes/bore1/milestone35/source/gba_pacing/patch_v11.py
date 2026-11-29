#!/usr/bin/env python3
"""Version-locked local ROM integration. Does not re-encode any sound."""
from pathlib import Path
import hashlib,struct,json,sys
B=0x08000000
V10='40a582cb73bb83180bb4efa7fdb885d6452243e9b5c499a8b0732084486fe3d2'
BASE='e56ef227379d76bba2a895d24b6a5b14a04aa5ed41c4a7c13e42f925f930bda2'
S=0x1eae8c4; TOTAL=22807; MOVED=7600; CUT=TOTAL-MOVED
TRAMP=0xe8a280; SLOT=0xe8a2c0; END=0xefc000; HOOK=0x1eae89c
sha=lambda x:hashlib.sha256(x).hexdigest()
u16=lambda b,p:struct.unpack_from('<H',b,p)[0]
u32=lambda b,p:struct.unpack_from('<I',b,p)[0]
def branch(src,dst):
    d=dst-src-8; assert d%4==0 and -0x2000000<=d<0x2000000
    return 0xea000000|((d>>2)&0xffffff)
def branch_dst(src,word):
    assert word>>24==0xea
    v=word&0xffffff
    if v&0x800000:v-=1<<24
    return src+8+v*4

def active_audit(b):
    """Walk active song table and its actual XM events, then all used PCM pointers."""
    regions=[]; events=0; tracks=[]
    def region(p,n,desc):
        assert 0<=p<len(b) and 0<n and p+n<=len(b),(hex(p),n,desc)
        assert p+n<=TRAMP or p>=END,(hex(p),n,desc)
        regions.append((p,p+n,desc))
    for j in range(44):
        name,adp,xm=struct.unpack_from('<3I',b,0xe8a06c+j*12)
        q=name-B; z=b.index(0,q,q+128); title=b[q:z].decode('utf8','replace'); tracks.append(title);region(q,z-q+1,'title:'+title)
        if adp:
            p=adp-B; hdr=u32(b,p); n=hdr&0x3fffffff; length=4+(4 if hdr&0x40000000 else 0)+(n+1)//2
            region(p,length,'stream:'+title)
        if not xm: continue
        p=xm-B;region(p,60,'descriptor:'+title)
        order,rows,po,ev,vt,anc,fx,ln,data,bl,br,nord,loop,rowN,rfr=struct.unpack_from('<15I',b,p)
        assert 1<=nord<=256 and loop<nord
        order=b[order-B:order-B+nord]; npat=max(order)+1
        for a,n in [(rows,2*npat),(po,4*npat),(bl,7),(br,7)]:region(a-B,n,title)
        used=set(); maxvt=-1
        for pat in sorted(set(order)):
            nr=u16(b,rows-B+2*pat); assert 1<=nr<=256
            at=ev-B+u32(b,po-B+4*pat); start=at;r=0
            while r<nr:
                k=b[at];at+=1
                if k&128:r+=k&127;assert k&127
                else:
                    assert 1<=k<=16
                    for i in range(k):
                        w=int.from_bytes(b[at:at+3],'little');at+=3
                        vi=(w&255)|((w>>22)<<8);maxvt=max(maxvt,vi)
                        inst=(u16(b,vt-B+vi*2)>>4)&31
                        note=(w>>8)&127;vol=(w>>15)&127
                        if note<96 and vol:used.add(inst)
                        events+=1
                    r+=1
            assert r==nr
            region(start,at-start,'events:'+title)
        for i in used:
            n=u32(b,ln-B+i*4);q=u32(b,data-B+i*4)-B
            assert n>0
            region(q,n+1,'PCM:'+title)
        if maxvt>=0:region(vt-B,2*(maxvt+1),'voice table:'+title)
        if used:
            for a in (anc,ln,data):region(a-B,4*(max(used)+1),'instrument table:'+title)
    return {'song_count':len(tracks),'tracks':tracks,'active_regions_checked':len(regions),'tracker_events_checked':events}

def main(v10,base,output,kit):
    kit=Path(kit);old=Path(v10).read_bytes();original=Path(base).read_bytes()
    assert sha(old)==V10 and sha(original)==BASE
    assert len(old)==S+TOTAL*60
    assert u32(original,0xbd92d0)==0x64dd50
    assert 0xbd92d0+4+(u32(original,0xbd92d0)+1)//2==0xf0017c
    assert old[TRAMP:END]==original[TRAMP:END]
    assert u32(old,0xbd92d0)==0x80479fd4 or (0xbd92d0+4+((u32(old,0xbd92d0)&0x3fffffff)+1)//2)==0xe16296
    audit=active_audit(old)
    # Read all literal loads conservatively in the identified code sections.
    hits=[]
    for l,h in ((0,0xd1000),(0x10550c0,0x105b1ec),(0x1eae538,S)):
        for p in range(l,h-2,2):
            ins=u16(old,p)
            if ins&0xf800==0x4800:
                a=((p+4)&~3)+4*(ins&255);v=u32(old,a)
                if B+TRAMP<=v<B+END:hits.append((p,a,v))
        for p in range(l,h-4,4):
            ins=u32(old,p)
            if ins&0x0f7f0000==0x051f0000:
                a=p+8+(1 if ins&0x00800000 else -1)*(ins&0xfff)
                if 0<=a<len(old)-4 and B+TRAMP<=u32(old,a)<B+END:hits.append((p,a,u32(old,a)))
    assert not hits,hits
    ana=(kit/'analyzer.bin').read_bytes();paint=(kit/'paint.bin').read_bytes()
    assert len(ana)<=0x164 and len(paint)<=0x420
    assert old[0x1056b40:0x1056b50]==bytes.fromhex('f04f2de90060a0e33ce19fe54cd04de2')
    assert old[0x5e68:0x5e78]==bytes.fromhex('f0b55746de4645464e468246e0b5be4b')
    assert u32(old,HOOK)==0xe59f201c and u32(old,0x1eae8c0)==B+S
    moved=old[S+(CUT-1)*60:]
    assert len(moved)==(MOVED+1)*60 and SLOT+len(moved)<=END
    base2=B+SLOT-(CUT-1)*60
    # r3 is the original block index. Choose an adjusted base pointer so the
    # existing decoder computes exactly the same 60-byte block and previous
    # target. No changes to per-sample decoding or clipping.
    tramp=struct.pack('<9I',0xe59f2010,0xe1530002,0x359f200c,0x259f200c,
                      branch(TRAMP+16,HOOK+4),0xe1a00000,CUT,B+S,base2)
    rom=bytearray(old[:S+CUT*60]);changes=[]
    def put(p,data,desc):
        rom[p:p+len(data)]=data;changes.append((p,p+len(data),desc))
    put(0x1056b40,ana,'analyzer');put(0x5e68,paint,'renderer');put(TRAMP,tramp,'relocation selector')
    put(SLOT,moved,'relocated stereo blocks including predecessor')
    put(HOOK,struct.pack('<I',branch(HOOK,TRAMP)),'one branch in side-stream setup')
    assert branch_dst(HOOK,u32(rom,HOOK))==TRAMP and branch_dst(TRAMP+16,u32(rom,TRAMP+16))==HOOK+4
    # Prove every individual block and both history bytes used by decoder match.
    for i in range(TOTAL):
        p=S+i*60;q=(S+i*60) if i<CUT else (base2-B+i*60)
        assert rom[q:q+60]==old[p:p+60],i
        if i:assert rom[q-1]==old[p-1] and rom[q-58]==old[p-58],i
    assert active_audit(rom)==audit
    # Every byte outside the explicit edits and truncated suffix must be unchanged.
    last=0
    for a,z,d in sorted(changes):
        assert a>=last and rom[last:a]==old[last:a],d;last=z
    assert rom[last:]==old[last:len(rom)]
    assert rom[:0xc0]==old[:0xc0] and rom[0xbd]==((-sum(rom[0xa0:0xbd])-0x19)&255)
    out=Path(output);out.write_bytes(rom)
    report={'input_sha256':V10,'output_sha256':sha(rom),'old_bytes':len(old),'new_bytes':len(rom),
      'physical_bytes_saved':len(old)-len(rom),'new_32MiB_headroom_bytes':32*1024*1024-len(rom),
      'reused_retired_region':[hex(TRAMP),hex(SLOT+len(moved))], 'relocated_blocks':MOVED,'verified_blocks':TOTAL,
      'verified_previous_block_history':TOTAL-1,'audio_stream_bytes_identical':True,'active_song_audit':audit,
      'code_literal_loads_into_reused_range':hits,'filter_updates_old_per_buffer':152*7,'filter_updates_new_per_buffer':76*5,
      'rect_calls_old_per_paint_minimum':337,'rect_calls_new_per_paint':0,'analyzer_code_bytes':len(ana),'paint_code_bytes':len(paint),
      'header_checksum':'pass','emulator_tested':False,'source_rebuilt':False,
      'changes':[{'start':hex(a),'end':hex(z),'description':d} for a,z,d in changes],
      'limitations':['Exact V10-only binary patch. Old stream allocation verified against exact earlier ROM; audited active tracker and stream pointers and code literal loads, but no full emulator or physical cartridge validation.','Storage relocation adds a single block-level address choice, not per-sample decoding. Audio content is bit-identical, not proof of crackle-free real-time playback.','Display uses broad approximate spectral bands, not an FFT. Host model tests not hardware timing measurements.']}
    (kit/'v11_report.json').write_text(json.dumps(report,indent=2)); print(json.dumps({k:v for k,v in report.items() if k!='active_song_audit' and k!='changes'},indent=2));print('active song audit',audit['active_regions_checked'],audit['tracker_events_checked'])
if __name__=='__main__':main(*sys.argv[1:5])
