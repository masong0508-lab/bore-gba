"""Recreate exactly the four new M28 resident native SPC tracks.
Usage: python rebuild_m28_music.py path/to/GBA_V15/bore.gba [output-directory]
Requires gcc, NumPy, SciPy. Source GBA ROM is read-only; no changes to it.
"""
from pathlib import Path
import sys,tempfile,subprocess,json,hashlib
from native_audio_m28 import encode_samples,make_spc,ENTRY
root=Path(__file__).resolve().parent
rom=Path(sys.argv[1]).read_bytes()
expected='bd42c952b939e311da9d9f454d640a7b096c0eb41217e55ec254aa0b212f4545'
assert hashlib.sha256(rom).hexdigest()==expected,'Use the unchanged GBA V15 ROM included in the release.'
out=Path(sys.argv[2]) if len(sys.argv)>2 else root;out.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    enc=Path(tmp)/'brr.so';subprocess.run(['cc','-O3','-shared','-fPIC',str(root/'brr.c'),'-o',str(enc)],check=True)
    for i in (14,9,11,5):
        ram,end,report=encode_samples(rom,enc,i,echo=0xf800,spectral_reduce=True)
        payload=ram[ENTRY:end];ref=(root/f'new_track_{i}.bin').read_bytes();assert payload==ref,(i,'native payload differs')
        (out/f'new_track_{i}.bin').write_bytes(payload);(out/f'new_track_{i}.spc').write_bytes(make_spc(ram,report['title'],report['duration_seconds']));(out/f'new_track_{i}.json').write_text(json.dumps(report,indent=2));print(i,'byte-exact',flush=True)
