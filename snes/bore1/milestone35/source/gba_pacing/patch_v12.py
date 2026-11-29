#!/usr/bin/env python3
"""V11-only, lossless side-stream relocation + responsive visualizer patch."""
from pathlib import Path
import struct,hashlib,json,sys
from patch_v11 import active_audit, branch, branch_dst, u16,u32,B,S,TOTAL,CUT,SLOT,TRAMP,HOOK
V11='a30bc70656cc1c8a1cdd7fd264e491a65b1991a059a247769ae2d13ce941c08d'
BASE='e56ef227379d76bba2a895d24b6a5b14a04aa5ed41c4a7c13e42f925f930bda2'
BANK=0x961658; BANK_END=0xa2529c
sha=lambda b:hashlib.sha256(b).hexdigest()
def thumb_bl(src,dst):
    d=dst-src-4;assert d%2==0 and -0x400000<=d<0x400000
    return struct.pack('<HH',0xf000|((d>>12)&0x7ff),0xf800|((d>>1)&0x7ff))
def thumb_b(src,dst):
    d=dst-src-4;assert d%2==0 and -2048<=d<2048
    return struct.pack('<H',0xe000|((d>>1)&0x7ff))
def lit_refs(b,lo,hi):
    hits=[]
    for l,h in ((0,0xd1000),(0x10550c0,0x105b1ec),(0x1eae538,S)):
        for p in range(l,h-2,2):
            w=u16(b,p)
            if w&0xf800==0x4800:
                a=((p+4)&~3)+4*(w&255)
                if lo<=u32(b,a)-B<hi:hits.append((p,a,u32(b,a)))
        for p in range(l,h-4,4):
            w=u32(b,p)
            if w&0x0f7f0000==0x051f0000:
                a=p+8+(1 if w&0x00800000 else -1)*(w&0xfff)
                if 0<=a<len(b)-4 and lo<=u32(b,a)-B<hi:hits.append((p,a,u32(b,a)))
    return hits

def audit_regions(b):
    """Digest every live jukebox region, including tracker sample guard bytes."""
    out=[]; events=0
    def reg(p,n,t):
        assert 0<=p<len(b) and n>0 and p+n<=len(b),(hex(p),n,t)
        assert p+n<=BANK or p>=BANK_END,(hex(p),n,t)
        out.append((p,n,t,sha(b[p:p+n])))
    reg(0xe8a06c,44*12,'active song table')
    for j in range(44):
        t,a,x=struct.unpack_from('<III',b,0xe8a06c+j*12);t-=B;z=b.index(0,t,t+128);title=b[t:z].decode('utf8','replace');reg(t,z-t+1,title+' name')
        if a:
            a-=B;n=u32(b,a);reg(a,4+(4 if n&0x40000000 else 0)+((n&0x3fffffff)+1)//2,title+' stream')
        if not x:continue
        x-=B;reg(x,60,title+' descriptor');o,r,po,ev,vt,anc,fx,ln,data,bl,br,nord,loop,rn,rf=struct.unpack_from('<15I',b,x)
        order=b[o-B:o-B+nord];np=max(order)+1
        for a,n in ((o,nord),(r,np*2),(po,np*4),(bl,7),(br,7)):reg(a-B,n,title+' table')
        used=set();mvi=0
        for pat in sorted(set(order)):
            n=u16(b,r-B+2*pat);at=ev-B+u32(b,po-B+4*pat);start=at;rr=0
            while rr<n:
                h=b[at];at+=1
                if h&128:rr+=h&127;assert h&127
                else:
                    assert 1<=h<=16
                    for i in range(h):
                        w=int.from_bytes(b[at:at+3],'little');at+=3;vi=(w&255)|((w>>22)<<8);mvi=max(vi,mvi);inst=(u16(b,vt-B+2*vi)>>4)&31;used.add(inst);events+=1
                    rr+=1
            assert rr==n;reg(start,at-start,title+' events')
        for i in sorted(used):
            n=u32(b,ln-B+i*4);p=u32(b,data-B+i*4)-B
            if n and p>=0:reg(p,n+1,title+' PCM')
        for a,n in ((vt,2*(mvi+1)),(anc,4*(max(used,default=0)+1)),(ln,4*(max(used,default=0)+1)),(data,4*(max(used,default=0)+1))):reg(a-B,n,title+' table')
        p=fx-B;q=p
        while b[q]!=255:q+=3;assert q-p<=1024
        reg(p,q-p+1,title+' fixup')
    return out,events

def main(src,base,dst):
    root=Path(__file__).resolve().parent; old=Path(src).read_bytes();orig=Path(base).read_bytes()
    assert sha(old)==V11 and sha(orig)==BASE
    assert len(old)==S+CUT*60 and CUT==15207
    # The retired Koala XM event and PCM bank is unchanged from the exact original ROM.
    assert old[BANK:BANK_END]==orig[BANK:BANK_END]
    oldtab=orig.find(old[0xe8a06c:0xe8a06c+40*12]);assert oldtab==0xfeb9c8
    assert u32(orig,oldtab+40*12+8)==0x08fec1e0
    assert u32(old,oldtab+40*12+8)==0 and u32(old,0xe8a06c+40*12+8)==0
    _,_,_,ev,_,_,_,ln,ptr,*_=struct.unpack_from('<15I',orig,0xfec1e0);assert ev-B==BANK-1
    ss=sorted(set((u32(orig,ptr-B+i*4)-B,u32(orig,ln-B+i*4)) for i in range(23)))
    assert ss[-1][0]+ss[-1][1]+1==BANK_END+1
    assert all(a+n+1==b for (a,n),(b,_) in zip(ss,ss[1:]))
    live,events=audit_regions(old);assert not lit_refs(old,BANK,BANK_END)
    assert active_audit(old)['song_count']==44
    # Retain one preceding block so the decoder's existing two history-byte reads stay valid.
    blocks=(BANK_END-BANK)//60-1; newcut=CUT-blocks
    assert newcut>1
    moved=old[S+(newcut-1)*60:S+CUT*60]; assert len(moved)==(blocks+1)*60 and BANK+len(moved)<=BANK_END
    b0=B+S; b1=B+BANK-(newcut-1)*60; b2=B+SLOT-(CUT-1)*60
    # ARM selector uses only r2, r3 and condition codes, exactly as the V11 selector did.
    # 0 ldr cutoff2; 4 cmp; 8 ldrhs base2; 12 bhs resume; 16 ldr cutoff1;
    # 20 cmp; 24 ldrlo base0; 28 ldrhs base1; 32 b resume; literals start 36.
    def ldr_at(pc,lit,cond=14):
        return (cond<<28)|0x059f2000|(lit-pc-8)
    def bcc(src,dst,cond=14):return (branch(src,dst)&0x0fffffff)|(cond<<28)
    words=[ldr_at(0,36),0xe1530002,ldr_at(8,40,2),bcc(TRAMP+12,HOOK+4,2),ldr_at(16,44),0xe1530002,ldr_at(24,48,3),ldr_at(28,52,2),branch(TRAMP+32,HOOK+4),CUT,b2,newcut,b0,b1]
    tramp=struct.pack('<14I',*words);assert len(tramp)<=SLOT-TRAMP
    rom=bytearray(old[:S+newcut*60]);changes=[]
    def put(p,d,label):assert p+len(d)<=len(rom);rom[p:p+len(d)]=d;changes.append((p,p+len(d),label))
    put(BANK,moved,'retired bank: relocated intact stereo blocks')
    put(TRAMP,tramp,'three-range stereo address selector')
    paint=(root/'paint.bin').read_bytes();assert len(paint)<=0x420
    put(0x5e68,paint,'60 Hz meter envelope and compact DMA helpers')
    # Only the odd-frame path and the meter-only transfer branch are replaced.
    assert old[0xcc538:0xcc53c].hex()=='002778e5'
    assert old[0xcc1f8:0xcc202].hex()=='0b9b392205931c3439e7'
    put(0xcc538,thumb_bl(0xcc538,0x6108),'odd-frame meter refresh, no forced header redraw')
    put(0xcc1f8,bytes.fromhex('0b9b0593')+thumb_bl(0xcc1fc,0x6120)+thumb_b(0xcc200,0xcc0b0),'meter-only narrow DMA and normal loop continuation')
    # Whole-block and previous-history-byte equality for the entire stereo stream.
    def oldp(i):return S+i*60 if i<CUT else SLOT+(i-CUT+1)*60
    def newp(i):return S+i*60 if i<newcut else BANK+(i-newcut+1)*60 if i<CUT else SLOT+(i-CUT+1)*60
    for i in range(TOTAL):
        a,z=oldp(i),newp(i)
        assert old[a:a+60]==rom[z:z+60],i
        if i:assert old[a-1]==rom[z-1] and old[a-58]==rom[z-58],i
    live2,events2=audit_regions(rom);assert live2==live and events2==events
    assert active_audit(rom)==active_audit(old)
    pos=0
    for a,z,label in sorted(changes):assert pos<=a and rom[pos:a]==old[pos:a],label;pos=z
    assert rom[pos:]==old[pos:len(rom)]
    assert rom[:0xc0]==old[:0xc0] and rom[0xbd]==((-sum(rom[0xa0:0xbd])-0x19)&255)
    Path(dst).write_bytes(rom)
    report=dict(input_sha256=V11,output_sha256=sha(rom),old_bytes=len(old),new_bytes=len(rom),physical_bytes_saved=len(old)-len(rom),headroom_bytes=2**25-len(rom),live_song_count=44,live_regions_byte_identical=len(live),tracker_events_checked=events,stereo_blocks_byte_identical=TOTAL,stereo_history_pairs_verified=TOTAL-1,relocated_blocks=blocks,newcut=newcut,retired_bank_range=[hex(BANK),hex(BANK+len(moved))],meter_target_refresh_hz=59.73,old_meter_copy_bytes=29*480,new_meter_copy_bytes=29*116,source_rebuilt=False,emulator_tested=False,changes=[dict(start=hex(a),end=hex(z),label=l) for a,z,l in changes],limits=['Version-locked binary patch; old Koala data had already been removed from the playable song table. Live audio and identified direct code-literal references checked. No full hardware or emulator validation.','Narrow DMA only on meter-only frames; full header/list updates retain original behavior. Target cadence, not measured emulator FPS.'])
    (root/'verification.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__': main(*sys.argv[1:])
