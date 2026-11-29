#!/usr/bin/env python3
"""Rebase the original seven BPS expansion patches onto V14.
Never modify an existing archive or ROM. Verify every independent slot,
all subsets by CRC, and two complete application orders byte-for-byte.
"""
from pathlib import Path
import hashlib,struct,sys,zipfile,zlib,json,itertools
sha=lambda b:hashlib.sha256(b).hexdigest()
crc=lambda b:zlib.crc32(b)&0xffffffff
FULL='adc952e998e08ec112164d68fc454d207d3b40a0083e52fe64fae54db1406493'
ORIG='8b8f7a6095f5ec232ec5b0d101dd4f93349e89831de8e1b52fadd75ed4bec052'
SLOTS=[('EP1',0x1800000,0x1840000),('EP2',0x1840000,0x18a0000),('EP3',0x18a0000,0x18e0000),('EP4',0x18e0000,0x1a20000),('EP7',0x1a20000,0x1a60000),('EP8',0x1a60000,0x1aa0000),('EP6',0x1aa0000,0x1b60000)]

def apply_bps(source,p):
 assert p[:4]==b'BPS1' and crc(p[:-4])==struct.unpack_from('<I',p,len(p)-4)[0]
 assert crc(source)==struct.unpack_from('<I',p,len(p)-12)[0]
 at=4;end=len(p)-12
 def number():
  nonlocal at
  n=0;s=1
  while 1:
   assert at<end;v=p[at];at+=1;n+=(v&127)*s
   if v&128:return n
   s<<=7;n+=s
 def offset():
  n=number();return -(n>>1) if n&1 else n>>1
 ns,nt,metadata=number(),number(),number();assert ns==len(source);at+=metadata;dst=bytearray();sc=tc=0
 while at<end:
  x=number();mode=x&3;n=(x>>2)+1;assert len(dst)+n<=nt
  if mode==0:dst.extend(source[len(dst):len(dst)+n])
  elif mode==1:assert at+n<=end;dst.extend(p[at:at+n]);at+=n
  elif mode==2:sc+=offset();assert 0<=sc<=len(source)-n;dst.extend(source[sc:sc+n]);sc+=n
  else:
   tc+=offset();assert 0<=tc<len(dst)
   # Efficient overlapping copy, equivalent to forward byte-by-byte copying.
   while n:
    k=min(n,len(dst)-tc);assert k>0;dst.extend(dst[tc:tc+k]);tc+=k;n-=k
 assert at==end and len(dst)==nt and crc(dst)==struct.unpack_from('<I',p,len(p)-8)[0]
 return bytes(dst)

def main(rom,oldzip,out):
 full=Path(rom).read_bytes();assert sha(full)==FULL
 with zipfile.ZipFile(oldzip) as z:
  oldfull=z.read('bore.gba');oldbase=z.read('bore-base.gba');assert sha(oldfull)==ORIG
  assert len(full)==len(oldfull)==len(oldbase)==0x1b60000
  base=full[:0x1800000]+oldbase[0x1800000:];assert oldbase[0x1800000:]==b'\xff'*(len(base)-0x1800000)
  assert full[0x1800000:]==oldfull[0x1800000:]
  newcrc=crc(base);assert crc(full)==newcrc
  patches={};tests=[]
  for ep,lo,hi in SLOTS:
   name=next(n for n in z.namelist() if n.startswith('packs/BORE-'+ep+'-') and n.endswith('.bps'));old=z.read(name)
   expected=oldbase[:lo]+oldfull[lo:hi]+oldbase[hi:];assert apply_bps(oldbase,old)==expected
   p=old[:-12]+struct.pack('<II',newcrc,newcrc);p+=struct.pack('<I',crc(p))
   want=base[:lo]+full[lo:hi]+base[hi:];assert apply_bps(base,p)==want
   patches[name]=p;tests.append(dict(expansion=ep,slot_start=hex(lo),slot_end=hex(hi),patch_bytes=len(p),sha256=sha(p),individually_applied=True))
  # Every subset of packs preserves the CRC expected by the rebased patches.
  for subset in range(128):
   a=bytearray(base)
   for i,(_,lo,hi) in enumerate(SLOTS):
    if subset>>i&1:a[lo:hi]=full[lo:hi]
   assert crc(a)==newcrc
  for order in (list(patches),list(reversed(patches))):
   current=base
   for name in order:current=apply_bps(current,patches[name])
   assert current==full
  report=dict(full_sha256=FULL,base_sha256=sha(base),shared_crc32=f'{newcrc:08x}',pack_slots=len(SLOTS),all_128_subset_crcs_valid=True,forward_and_reverse_application_byte_exact=True,individual_patch_checks=tests,limits='Binary patch and CRC tests only; not emulator-tested. Original pre-V14 patches must not be applied to the V14 base.')
  with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as f:
   f.writestr('bore.gba',full);f.writestr('bore-base.gba',base)
   for n,p in patches.items():f.writestr(n,p)
   f.writestr('pack_verification.json',json.dumps(report,indent=2));f.writestr('README.txt','Play bore.gba for all seven expansions. Or apply the included V14 BPS patches to bore-base.gba in any order. Use only these matching V14 patches. Binary checks passed; emulator and hardware testing remain outstanding.\n')
  print(json.dumps(report,indent=2))
if __name__=='__main__':main(*sys.argv[1:])
