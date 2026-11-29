"""Rerun current gameplay gates with explicit M25 relocation/size expectations.
No claim of cycle accurate hardware. Historical suite sources remain unchanged.
"""
import json,hashlib,struct,sys,inspect
from pathlib import Path
import build_milestone25 as b,build_milestone24 as m24
import verify_m23 as v
import test_m24_capacity as capacity
import test_milestone5 as apu
from render_m14_preview import Machine
from test_milestone4 import Machine as Core

# Historical subset harness lacked DEC A, used by M25 voice event routing.
orig=Core.step
def step(self):
    if self.rom[self.pc-0x8000]==0x3a:
        self.ip=self.pc;self.byte();self.instructions+=1;self.a=self.nz(self.a-1)
    else:orig(self)
Core.step=step

def adapted(fn,changes):
    source=inspect.getsource(fn)
    for old,new in changes:
        assert source.count(old)==1,(old,source.count(old));source=source.replace(old,new)
    ns=dict(fn.__globals__);ns.update(m24=m24,expected_size=0x400000)
    exec(source,ns);return ns[fn.__name__]

def voice_test():
    rom,l=b.build();c=Machine(rom,l);c.run_to_frame();c.ready(1)
    c.taps(0x3000);c.taps(0x0400,5);assert c.mem[255]==6
    for t in (2,3,5):c.taps(0x80);c.ready(t)
    assert c.apu_upload==b.voice_payload()[0]
    assert c.text(17,14,14).strip()=='VOICES ONLY'
    for i in range(30):c.taps(0x40);assert c.apu_ports[2]==i+1
    c.taps(0x40);assert c.apu_ports[2]==1
    c.taps(0x8000);c.use_at(7,10);assert c.apu_ports[2]==b.KEEP.index(3)+1
    c.taps(0x10);c.ready(1);assert c.apu_upload==m24.AUDIO[0]
    p=b.BANK;assert rom[p:p+8]==b'BOREVO30';assert struct.unpack_from('<HHH',rom,p+8)==(30,3000,122)
    for i in range(30):
        off,size,frames=struct.unpack_from('<III',rom,p+16+i*12);data=rom[p+off:p+off+size];assert size==((frames+15)//16)*9 and data[-9]&3==1
    assert rom[0x7fd5:0x7fd9]==bytes((0x20,2,12,1))
    return dict(clips=30,frames=c.frames,instructions=c.instructions,voice_preview_all=True,voice_gameplay_trigger=True,original_music_return=True)

def main():
    rom,l=b.build();assert len(rom)==0x400000 and sum(rom)&65535==struct.unpack_from('<H',rom,0x7fde)[0]
    assert bytes(rom)==Path(sys.argv[1] if len(sys.argv)>1 else 'bore1-m25.sfc').read_bytes()
    apu.PAYLOADS=list(m24.AUDIO)+[b.voice_payload()[0]]
    from test_milestone7 import test as audio_test
    audio=adapted(audio_test,[("len(rom)==0x80000", "len(rom)==expected_size"),("rom[(2*idx+1)*0x8000:(2*idx+1)*0x8000+len(p)]==p","rom[m24.AUDIO_OFFSETS[idx]:m24.AUDIO_OFFSETS[idx]+len(p)]==p")])
    # Existing audio test changes apu.PAYLOADS back to 4; voice test explicitly restores 5.
    furniture=adapted(v.furniture.test,[("len(rom)==524288","len(rom)==expected_size")])
    clock=adapted(v.m11.test,[("rom[0x8000:0x48000]==oldrom[0x8000:0x48000]","all(rom[pos:pos+len(data)]==data for pos,data in zip(m24.AUDIO_OFFSETS,m24.AUDIO))")])
    # Validate new resident tile addresses by resolving each index back to its exact original pixel data.
    def geom():
        return capacity.test(b)
    suites=[('Pause menu and settings',lambda:v.interface.test(b)),('Venue art',v.venue_art.test),('Town activities and HUD',lambda:v.community.test(b)),('Appearance and saves',lambda:v.appearance.test(b)),('Furniture accuracy',lambda:furniture(b)),('HUD cache',lambda:v.hud.test(b)),('All 54 camera scene loads with tile-byte equality',geom),('Voxel art',lambda:v.voxel.test(b)),('Town collision bounds',lambda:v.bounds.test(b)),('Town interactive objects',lambda:v.town.test(b)),('Actor motion and light',lambda:v.motion.test(b)),('Editor',lambda:v.editor.test(b)),('Native projection and camera',lambda:v.cam.test(b)),('Six-scene travel',lambda:v.iso.test(b)),('Clock and save extension',lambda:clock(b)),('Needs timing',lambda:v.m10.test(b)),('All 58 titles',lambda:dict(frames=v.m9.test_titles(b).frames)),('Gameplay and HUD',lambda:v.m6.test(b)),('Four resident song transfers and combat',lambda:audio(b)),('30 BRR voice previews and gameplay',voice_test)]
    results=[];failed=[]
    for name,fn in suites:
        try:
            if name.startswith('30 BRR'):apu.PAYLOADS=list(m24.AUDIO)+[b.voice_payload()[0]]
            out=fn();results.append(dict(name=name,result=out));print(name,'PASS',flush=True)
        except Exception as exc:
            import traceback;traceback.print_exc();failed.append(dict(name=name,error=str(exc)));print(name,'FAIL',flush=True)
    report=dict(sha256=hashlib.sha256(rom).hexdigest(),suites=results,failed=failed,passed=len(results),total=len(suites),limitations='modeled CPU/PPU/WRAM/APU handshake only')
    Path('m25_stock_verification.json').write_text(json.dumps(report,indent=2));print('Stock',len(results),'/',len(suites),'passed',flush=True)
    if failed:sys.exit(1)
if __name__=='__main__':main()
