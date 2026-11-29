"""Run emitted S-CPU and SA-1 code against a shared-memory, banked-bus model.
This does not model electrical timings, bus contention, PPU or real IRQ latency.
"""
import random,struct,sys,json,hashlib
from pathlib import Path
import build_milestone26_sa1 as sa,build_milestone25 as stock,build_milestone24 as m24
from render_m14_preview import Machine as Base
from test_milestone4 import Machine as Core,PX,PY,SCENE,CASH
import test_milestone5 as apu
from test_m26_sa1 import header_test

class Worker(Core):
    def __init__(self,iram,entry):
        super().__init__(bytearray(32768),{});self.iram=iram;self.pc=entry;self.dp=0;self.jobs=0;self.io={}
    def byte(self):
        assert 0x3000<=self.pc<0x3400,hex(self.pc)
        b=self.iram[self.pc-0x3000];self.pc+=1;return b
    def ra(self,p):
        if p<0x100:return self.iram[self.dp+p]
        raise AssertionError(('unexpected worker read',hex(p)))
    def wa(self,p,v):
        if p<0x100:
            assert self.io.get(0x222a)==255
            if self.dp+p==0x401 and self.iram[0x401]==1 and (v&255)==0:self.jobs+=1
            self.iram[self.dp+p]=v&255
        elif p==0x222a:self.io[p]=v&255
        else:raise AssertionError(('unexpected worker write',hex(p)))
    def step(self):
        if self.iram[self.pc-0x3000]==0x5b:
            self.byte();self.dp=self.a;self.instructions+=1
        else:super().step()

class SA1Machine(Base):
    def __init__(self,*a,worker_enabled=True,**kw):
        self.iram=bytearray(2048);self.worker_enabled=worker_enabled;self.worker=None;self.halt=False;self.hi_reads=set();self.submissions=0;self.fallbacks=0
        super().__init__(*a,**kw)
    def ra(self,p):
        if 0x3000<=p<0x3800:return self.iram[p-0x3000]
        return super().ra(p)
    def wa(self,p,v):
        if 0x3000<=p<0x3800:
            assert self.io.get(0x2229)==255, 'S-CPU I-RAM write permission'
            self.iram[p-0x3000]=v&255
            if p==sa.CMD and v==1:self.submissions+=1
            return
        if p==0x2200:
            old=self.io.get(p,0x20);self.io[p]=v&255
            if old&0x20 and not v&0x20 and self.worker_enabled:
                self.worker=Worker(self.iram,self.io[0x2203]|self.io[0x2204]<<8)
            return
        return super().wa(p,v)
    def ra_long(self,p):
        if 0x006000<=p<0x006000+len(self.sram):
            assert self.io.get(0x2224)==0
            return self.sram[p-0x6000]
        if p>=0xc00000:
            n=(p>>20)-12;bank=self.io[0x2220+n]&7;self.hi_reads.add(bank)
            return self.rom[(bank<<20)|(p&0xfffff)]
        bank=p>>16;off=p&65535
        if bank<0x40 and off>=0x8000:
            return self.rom[bank*0x8000+off-0x8000]
        if 0x80<=bank<0xc0 and off>=0x8000:
            return self.rom[0x200000+(bank-0x80)*0x8000+off-0x8000]
        raise AssertionError(('unmapped enhanced read',hex(p),hex(self.ip)))
    def wa_long(self,p,v):
        assert 0x006000<=p<0x006000+len(self.sram),hex(p)
        assert self.io.get(0x2226)==0x80 and self.io.get(0x2224)==0
        self.sram[p-0x6000]=v&255
    def step(self):
        if self.pc==self.labels.get('queue_software'):self.fallbacks+=1
        if self.rom[self.pc-0x8000]==0x9d:
            self.ip=self.pc;self.byte();self.instructions+=1;self.wr((self.word()+self.x)&65535,self.a)
        else:super().step()
        if self.worker and not self.halt:
            # Cooperative scheduling is NOT a cycle measurement. Three worker
            # instructions per main instruction is a convenient interleaving.
            for _ in range(3):self.worker.step()

def call(c,n):
    c.stack.append(c.labels['frame']);c.pc=c.labels[n];c.run_to_frame()

def order_network(keys):
    keys=list(keys);order=list(range(0,35,5))
    for x,y in sa.NETWORK:
        if keys[x]<keys[y]:keys[x],keys[y]=keys[y],keys[x];order[x],order[y]=order[y],order[x]
    return order

def test_worker(c):
    assert c.worker and c.iram[0x400]==0xa5
    rnd=random.Random(26)
    cases=[[0]*7,[255]*7,list(range(7)),list(range(6,-1,-1))]+[[rnd.randrange(256) for _ in range(7)] for _ in range(1024)]
    for keys in cases:
        c.mem[190:197]=bytes(keys);call(c,'sa1_dispatch')
        assert c.c and list(c.mem[197:204])==order_network(keys),(keys,list(c.mem[197:204]))
    return len(cases)

def verify(rom,l):
    header_test(rom,l);srom,sl=stock.build()
    for p,a in zip(sa.TRACK_POS,m24.AUDIO):assert rom[p:p+len(a)]==a
    assert rom[sa.VOICE_POS+0x200:sa.VOICE_POS+0x200+len(stock.voice_payload()[0])]==stock.voice_payload()[0]
    c=SA1Machine(rom,l,apu=False);c.run_to_frame();orig=Base(srom,sl,apu=False);orig.run_to_frame()
    n=test_worker(c); count=0
    for scene in (0,1):
        for view in range(4):
            for m in (c,orig):m.mem[SCENE]=scene;m.mem[98]=view;call(m,'draw_scene')
            for x,y in ((4,9),(15,15),(24,10),(27,19),(12,14),(19,17)):
                for m in (c,orig):m.mem[PX]=x;m.mem[PY]=y;call(m,'sprite')
                assert c.oam==orig.oam and c.vram==orig.vram and c.cgram==orig.cgram,(scene,view,x,y)
                count+=1
    # Force an in-flight worker stall and prove the exact stock sorter takes over.
    c.halt=True;c.mem[PX]=19;c.mem[PY]=14;orig.mem[PX]=19;orig.mem[PY]=14
    call(c,'sprite');call(orig,'sprite');assert c.mem[0x105]==1 and c.oam==orig.oam and c.fallbacks
    c.mem[CASH]=47;c.taps(0x1000);saved=bytes(c.sram)
    d=SA1Machine(rom,l,saved,apu=False,worker_enabled=False);d.run_to_frame();assert d.mem[CASH]==47 and d.fallbacks>0
    # Stock byte layout can be imported into the enhanced BW-RAM window.
    d.mem[CASH]=54;d.taps(0x1000);stockload=Base(srom,sl,bytes(d.sram),apu=False);stockload.run_to_frame();assert stockload.mem[CASH]==54
    # All music plus voice asset delivered from the actual high-ROM bus.
    apu.PAYLOADS=list(m24.AUDIO)+[stock.voice_payload()[0]]
    e=SA1Machine(rom,l,worker_enabled=False);e.run_to_frame();e.ready(1)
    for track in (2,3,5,4,1):
        e.mem[21]=track;call(e,'native_request');e.ready(track)
        assert e.apu_upload==apu.PAYLOADS[track-1]
    assert e.hi_reads=={4,5,6,7} and max(e.upload_frame_sizes)<=128
    # Audio request/selection path: use pause-menu to choose Voices Only, then test pad.
    e.taps(0x3000);e.taps(0x0400,5);assert e.mem[255]==6
    for track in (2,3,5):e.taps(0x80);e.ready(track)
    e.taps(0x40);assert e.apu_ports[2]==1
    return dict(worker_cases=n,worker_completed=c.worker.jobs,render_equivalence_cases=count,forced_timeout_fallback=True,sram_roundtrip=True,stock_save_layout=True,high_rom_windows=sorted(e.hi_reads),native_uploads=e.completed,upload_limit=max(e.upload_frame_sizes),frames=sum(m.frames for m in (c,orig,d,e)),instructions=sum(m.instructions for m in (c,orig,d,e)),limits='cooperative CPU/peripheral model; not a full-system emulator or hardware timing measurement')

if __name__=='__main__':
    rom,l=sa.build();r=verify(rom,l);print(json.dumps(r,indent=2));Path('m26_sa1_verification.json').write_text(json.dumps(r,indent=2))
