from native_audio_m28 import *
from concurrent.futures import ProcessPoolExecutor
r=Path('/tmp/bore26release/GBA_V15/bore.gba').read_bytes()
def run(i):
 try:
  ram,end,report=encode_samples(r,Path('/tmp/bore_brr.so'),i,echo=0xf800,spectral_reduce=True)
  Path(f'new_track_{i}.bin').write_bytes(ram[ENTRY:end]);Path(f'new_track_{i}.spc').write_bytes(make_spc(ram,report['title'],report['duration_seconds']));Path(f'new_track_{i}.json').write_text(json.dumps(report,indent=2));return i,report['title'],end,report['accepted'],report['dropped']
 except Exception as e:return i,str(e)
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=5) as p:
  for result in p.map(run,[1,2,3,5,6,9,11,12,13,14,16,17,19,20,21,25,28,29,32,33,35,38,39,43]):print(result,flush=True)
