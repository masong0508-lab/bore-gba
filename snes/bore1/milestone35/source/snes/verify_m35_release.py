"""Final M35 release gate: deterministic build, cartridge headers and bank isolation."""
import hashlib,json,struct,zipfile,sys
from pathlib import Path
import build_milestone35 as m
ROOT=Path(__file__).resolve().parent;PKG=ROOT.parent.parent

def verify(p):
 out={}
 with zipfile.ZipFile(p) as old:
  for n,b,desc in [('stock',m.Stock,'Stock_32Mbit'),('sa1',m.Enhanced,'SA1_64Mbit_Experimental')]:
   r,l=b.build();d=bytes(r);prior=old.read('SNES/BORE1_SNES_M34_'+desc+'.sfc')
   assert d==(ROOT/('bore1-m35-'+n+'.sfc')).read_bytes();assert len(d)==len(prior)
   changed=[i for i in range(len(r)//32768) if prior[i*32768:(i+1)*32768]!=d[i*32768:(i+1)*32768]]
   assert set(changed)=={0,29,*range(40,55)},changed
   for i in changed[1:]:
    p0=i*32768;reserved=0x3800 if i==29 else 0x5000
    assert d[p0:p0+reserved]==prior[p0:p0+reserved] and not any(prior[p0+reserved:p0+32768]),i
   assert r[0x7fd5:0x7fdc]==prior[0x7fd5:0x7fdc]
   cp,cs=struct.unpack_from('<HH',d,0x7fdc);assert cp^cs==65535 and sum(d)&65535==cs
   out[n]=dict(sha256=hashlib.sha256(d).hexdigest(),bytes=len(d),changed_banks=changed,original_asset_regions_byte_identical=True,reproducible=True,bank0_free=0xffc0-l['chapter_limits']-8)
   print(n,out[n],flush=True)
  gba=[x for x in old.namelist() if x.startswith(('GBA_V15/','GBA_Native_PR102/')) and not x.endswith('/')]
  for path in gba:assert old.read(path)==(PKG/path).read_bytes(),path
  assert len(gba)==21;out['gba_files_byte_identical']=len(gba);print('GBA unchanged',len(gba),flush=True)
 return out
if __name__=='__main__':
 p=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/mnt/data/BORE1_M34_GBA_SNES_Full_Package.zip')
 Path('m35_release_integrity.json').write_text(json.dumps(verify(p),indent=2)+'\n')
