#!/usr/bin/env python3
"""Version-locked V14 -> V15 GBA data-only pacing change; no instruction edits.
Check actual Thumb lookup sequences, whole soundtrack and expansion content lock,
all 128 subset CRCs, individual patch applications and both complete orders.
"""
import hashlib,struct,sys,json,zipfile
from pathlib import Path
from bps import apply_bps,crc,SLOTS
from regression_guard import snapshot
SHA='adc952e998e08ec112164d68fc454d207d3b40a0083e52fe64fae54db1406493'
B=0x08000000; XO=0x03005998
sha=lambda b:hashlib.sha256(b).hexdigest()
# Keep slow needs at the already-supported 50%; don't introduce new
# low-rate truncation in the legacy binary. The source PR has a separate
# rounded fixed-point implementation that enables an even gentler 25%.
TABLES=[(0xf2a300,bytes([7,15,30,60,0]),bytes([15,30,60,120,0]),'day steps'),(0xf2a308,bytes([0,50,100,150,200]),bytes([0,50,60,90,120]),'need percent'),(0xf2a280,struct.pack('<4H',0,240,120,60),struct.pack('<4H',0,720,360,180),'food steps'),(0xf2a278,struct.pack('<4H',0,200,100,50),struct.pack('<4H',0,600,300,150),'WC steps')]
TEXT=[(0xf1e63c,b'3 MIN\0\0\0',b'6 MIN\0\0\0','short label'),(0xf1e644,b'6 MIN\0\0\0',b'12 MIN\0\0','normal label'),(0xf1e64c,b'12 MIN\0\0',b'24 MIN\0\0','long label'),(0xf1e654,b'24 MIN\0\0',b'48 MIN\0\0','epic label'),(0xf1fbbc,b'A day lasts six real minutes. On the phone, pick a\0',b'A normal day lasts 12 real minutes. Pick a\0'.ljust(51,b'\0'),'help')]
# These are real Thumb lookup instruction sequences from V14, not guessed
# offsets. Simulate the subset of instructions used by them; test all option
# values at the actual IWRAM option address and verify that code is unchanged.
def lookup(b,start,end,idx,kind):
 r=[0]*16;r[13]=0x03007c00;mem={XO:idx,XO+1:idx,XO+9:idx,r[13]+0x18:XO,r[13]+0x20:XO}
 r[2]=XO;r[3]=idx
 def read(p,n):
  if B<=p<B+len(b):return int.from_bytes(b[p-B:p-B+n],'little')
  assert p in mem,(hex(p),n)
  return mem[p] & ((1<<(n*8))-1)
 for pc in range(start,end,2):
  op=struct.unpack_from('<H',b,pc)[0]
  if op&0xf800==0x4800:r[(op>>8)&7]=read(B+((pc+4)&~3)+4*(op&255),4)
  elif op&0xf800==0x9000:mem[r[13]+4*(op&255)]=r[(op>>8)&7]
  elif op&0xf800==0x9800:r[(op>>8)&7]=read(r[13]+4*(op&255),4)
  elif op&0xf800==0x7800:r[op&7]=read(r[(op>>3)&7]+((op>>6)&31),1)
  elif op&0xfe00==0x5c00:r[op&7]=read(r[(op>>3)&7]+r[(op>>6)&7],1)
  elif op&0xfe00==0x5a00:r[op&7]=read(r[(op>>3)&7]+r[(op>>6)&7],2)
  elif op&0xf800==0:r[op&7]=(r[(op>>3)&7]<<((op>>6)&31))&0xffffffff
  else:raise AssertionError(('unexpected Thumb instruction',hex(pc),hex(op)))
 return tuple(r[i] for i in kind)
def check(b):
 for i,d in enumerate([15,30,60,120,0]):
  assert lookup(b,0xabec4,0xabecc,i,[5])==(d,),'day lookup'
  assert lookup(b,0xac2ce,0xac2d6,i,[5])==(d,),'sleep/day lookup'
  assert lookup(b,0xac2f6,0xac2fe,i,[5])==(d,),'day alternate lookup'
 for i,p in enumerate([0,50,60,90,120]):assert lookup(b,0xabc30,0xabc3c,i,[0])==(p,),'needs lookup'
 for i,(f,w) in enumerate(zip([0,720,360,180],[0,600,300,150])):
  assert lookup(b,0xb726c,0xb727a,i,[1,3])==(f,w),'household food/WC lookup'
  assert lookup(b,0xba39e,0xba3ae,i,[4,7])==(f,w),'player food/WC lookup'
 for off,old,new,label in TEXT:assert b[off:off+len(new)]==new,label

def main(root,out):
 root,out=Path(root),Path(out);out.mkdir(parents=True,exist_ok=True);full=(root/'bore.gba').read_bytes();base=(root/'bore-base.gba').read_bytes()
 assert sha(full)==SHA and full[:0x1800000]==base[:0x1800000]
 try:check(full)
 except AssertionError as e:print('RED baseline:',e)
 else:raise AssertionError('baseline already passed')
 changes=TABLES+TEXT
 def patch(old):
  b=bytearray(old)
  for p,was,now,label in changes:
   assert len(was)==len(now),(label,len(was),len(now));assert old[p:p+len(was)]==was,label;b[p:p+len(was)]=now
  p=0
  for a,was,now,label in sorted(changes):assert b[p:a]==old[p:a];p=a+len(was)
  assert b[p:]==old[p:];assert b[0xbd]==((-sum(b[0xa0:0xbd])-0x19)&255)
  check(b);return bytes(b)
 newfull,newbase=patch(full),patch(base);assert len(newfull)==len(full)==len(newbase)
 before,after=snapshot(full),snapshot(newfull);assert all(before[k]==after[k] for k in before if k!='rom_sha256')
 newcrc=crc(newbase);assert crc(newfull)==newcrc
 patches={};checks=[]
 for ep,lo,hi in SLOTS:
  path=next((root/'packs').glob('BORE-'+ep+'-*.bps'));p=path.read_bytes();assert apply_bps(base,p)==base[:lo]+full[lo:hi]+base[hi:]
  q=p[:-12]+struct.pack('<II',newcrc,newcrc);q+=struct.pack('<I',crc(q));assert apply_bps(newbase,q)==newbase[:lo]+newfull[lo:hi]+newbase[hi:]
  patches[path.name]=q;checks.append(dict(expansion=ep,sha256=sha(q),individual_patch_passed=True))
 for subset in range(128):
  x=bytearray(newbase)
  for i,(_,lo,hi) in enumerate(SLOTS):
   if subset>>i&1:x[lo:hi]=newfull[lo:hi]
  assert crc(x)==newcrc
 for order in (list(patches),list(reversed(patches))):
  x=newbase
  for name in order:x=apply_bps(x,patches[name])
  assert x==newfull
 (out/'bore.gba').write_bytes(newfull);(out/'bore-base.gba').write_bytes(newbase);(out/'packs').mkdir(exist_ok=True)
 for n,p in patches.items():(out/'packs'/n).write_bytes(p)
 report=dict(full_sha256=sha(newfull),base_sha256=sha(newbase),rom_bytes=len(newfull),day_minutes=[6,12,24,48,'stopped'],needs_pct=[0,50,60,90,120],food_steps=[0,720,360,180],wc_steps=[0,600,300,150],actual_thumb_lookup_cases=28,all_44_tracks_and_live_regions_unchanged=True,all_seven_pack_payloads_unchanged=True,all_128_subset_crcs_valid=True,forward_and_reverse_application_byte_exact=True,individual_patch_checks=checks,changes=[{'offset':hex(p),'bytes':len(w),'description':label} for p,w,n,label in changes],limits='Exact V14 data-only patch; not the newer source-PR build. Household non-food decay, mood, wishes and rounded rates from PR #102 require native rebuild. No full-system emulator or hardware test.')
 (out/'pack_verification.json').write_text(json.dumps(report,indent=2));(out/'content_lock.json').write_text(json.dumps(after,indent=1));print('GREEN',json.dumps(report,indent=2),flush=True)
if __name__=='__main__':main(*sys.argv[1:])
