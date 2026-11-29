"""Rebuild both candidates and prove every non-modified ROM bank is identical.
Generate previews from the final stock ROM's modeled PPU output."""
import json,hashlib,struct,zipfile
from pathlib import Path
import build_milestone33 as m
from verify_m28 import Machine
from test_m32 import test as residences
from test_m33 import test as land
ROOT=Path(__file__).resolve().parent
OLD=Path('/mnt/data/BORE1_M31_GBA_SNES_Full_Package.zip')

def verify(oldpath=OLD):
 out={}
 with zipfile.ZipFile(oldpath) as z:
  for n,b,filename in [('stock',m.Stock,'BORE1_SNES_M31_Stock_32Mbit.sfc'),('sa1',m.Enhanced,'BORE1_SNES_M31_SA1_64Mbit_Experimental.sfc')]:
   r,l=b.build();p=ROOT/('bore1-m33-'+n+'.sfc');assert r==p.read_bytes()
   prior=z.read('SNES/'+filename);assert len(prior)==len(r)
   changed=[i for i in range(len(r)//32768) if prior[i*32768:(i+1)*32768]!=r[i*32768:(i+1)*32768]]
   assert set(changed)=={0,31,38,63},changed
   assert sum(r)&65535==struct.unpack_from('<H',r,0x7fde)[0]
   out[n]=dict(sha256=hashlib.sha256(r).hexdigest(),bytes=len(r),reproducible=True,changed_banks=changed,unchanged_banks=len(r)//32768-len(changed),bank0_free=0xffc0-l['chapter_limits']-8,sram_code=r[0x7fd8])
   print(n,out[n],flush=True)
  gba=[x for x in z.namelist() if x.startswith(('GBA_V15/','GBA_Native_PR102/')) and not x.endswith('/')]
  for path in gba:assert z.read(path)==(ROOT.parent.parent/path).read_bytes(),path
  out['gba_files_byte_identical']=len(gba);assert len(gba)==21
 print('GBA all preserved',out['gba_files_byte_identical'],flush=True)
 return out
if __name__=='__main__':
 import sys
 out=verify(Path(sys.argv[1]) if len(sys.argv)>1 else OLD);residences(Machine,m.Stock,True);land(Machine,m.Stock,True)
 Path('m33_release_integrity.json').write_text(json.dumps(out,indent=2));print('M33 release integrity PASS',flush=True)
