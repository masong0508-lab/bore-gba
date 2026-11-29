"""Release gate: rebuild both native ROMs, verify headers, immutable bank/audio
bytes, and exact GBA payload preservation against the M33 release."""
import hashlib,json,struct,zipfile,sys
from pathlib import Path
import build_milestone34 as m
ROOT=Path(__file__).resolve().parent; PKG=ROOT.parent.parent

def verify(oldpath):
 out={};old=zipfile.ZipFile(oldpath)
 for n,cls,desc in [('stock',m.Stock,'Stock_32Mbit'),('sa1',m.Enhanced,'SA1_64Mbit_Experimental')]:
  rom,labels=cls.build();data=bytes(rom);prior=old.read('SNES/BORE1_SNES_M33_'+desc+'.sfc')
  assert data==(ROOT/('bore1-m34-'+n+'.sfc')).read_bytes()
  assert len(prior)==len(rom)
  changed=[i for i in range(len(rom)//32768) if prior[i*32768:(i+1)*32768]!=rom[i*32768:(i+1)*32768]]
  assert set(changed)=={0,5,8,28,29},changed
  for i in (5,8,28,29):assert not any(prior[i*32768:(i+1)*32768]),i
  assert rom[0x7fd5:0x7fdc]==prior[0x7fd5:0x7fdc]
  comp,cs=struct.unpack_from('<HH',rom,0x7fdc);assert comp^cs==65535 and sum(rom)&65535==cs
  out[n]=dict(sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),changed_banks=changed,unchanged_banks=len(rom)//32768-len(changed),audio_banks_unchanged=True,save_header_unchanged=True,reproducible=True,bank0_free=0xffc0-labels['chapter_limits']-8)
  print(n,out[n],flush=True)
 gba=[x for x in old.namelist() if x.startswith(('GBA_V15/','GBA_Native_PR102/')) and not x.endswith('/')]
 for p in gba:assert old.read(p)==(PKG/p).read_bytes(),p
 assert len(gba)==21;out['gba_files_byte_identical']=len(gba);print('GBA unchanged:',len(gba),flush=True)
 return out
if __name__=='__main__':
 p=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/mnt/data/BORE1_M33_GBA_SNES_Full_Package.zip');out=verify(p);Path('m34_release_integrity.json').write_text(json.dumps(out,indent=2)+'\n')
