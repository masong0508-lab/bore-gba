import hashlib,json,sys,struct
from pathlib import Path
import build_milestone11 as b,build_milestone10 as old
import test_milestone11 as m11,test_milestone10 as m10,test_milestone9 as m9,test_m9_clinic as clinic,test_milestone6 as m6,test_milestone8 as m8,test_milestone7 as m7
from test_milestone4 import CASH,PACK,FAMILY
from test_milestone6 import Machine

def main():
    results=[]
    def run(name,fn):
        r=fn();results.append(dict(name=name,result=r));print(name,'PASS',flush=True)
    def titles():
        c=m9.test_titles(b);return dict(modeled_frames=c.frames,cpu_instructions=c.instructions)
    def saves():
        rom,labels=b.build();c=Machine(rom,labels,apu=False);c.run_to_frame()
        c.taps(0x4000,12);assert c.mem[FAMILY]==8;c.taps(0x8000,12);assert c.mem[FAMILY]==1
        seen=[]
        for _ in range(5):
            seen.append(c.mem[PACK]);c.taps(0x40);seen.append(c.mem[PACK]);c.taps(0x40);c.taps(0x2000)
        assert set(seen)==set(range(8)) and c.mem[PACK]==0
        c.mem[CASH]=34;c.taps(0x1000);c.mem[CASH]=51;c.taps(0x1000);s=bytes(c.sram)
        d=Machine(rom,labels,s,apu=False);d.run_to_frame();assert d.mem[CASH]==51
        bad=bytearray(s);idx=bad[0x100]&1;bad[0x110+idx*64+1]^=0x80
        e=Machine(rom,labels,bad,apu=False);e.run_to_frame();assert e.mem[CASH]==34
        assert rom[0x8000:]==old.build()[0][0x8000:]
        return dict(modeled_frames=sum(x.frames for x in (c,d,e)),cpu_instructions=sum(x.instructions for x in (c,d,e)))
    run('M11 timing modes, HUD, save extension',lambda:m11.test(b));run('M10 independent needs and midnight',lambda:m10.test(b));run('58 mission titles',titles);run('clinic',lambda:clinic.test(b));run('gameplay and HUD',lambda:m6.test(b));run('M8 movement and sprites',lambda:m8.test(b));run('save fallback and family',saves)
    run('native audio and combat',lambda:m7.test(b))
    rom,labels=b.build();assert rom==Path('/mnt/data/BORE1_SNES_Milestone11.sfc').read_bytes();assert sum(rom)&65535==struct.unpack_from('<H',rom,0x7fde)[0]
    report=dict(sha256=hashlib.sha256(rom).hexdigest(),suites=results,modeled_frames=sum(r['result']['modeled_frames'] for r in results),cpu_instructions=sum(r['result']['cpu_instructions'] for r in results),limitations='Instruction-level model; no integrated system emulator or hardware testing.')
    Path('m11_verification.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='suites'},indent=2))
if __name__=='__main__':main()
