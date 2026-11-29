#!/usr/bin/env python3
"""Instruction-subset smoke harness for the emitted 65816 machine code.
No cycle-accurate PPU, APU or bus simulation. Validates actual ROM control flow,
WRAM state and tilemap stores under synthetic input/vblank, not hardware timing.
"""
from build_prototype import *
class Machine:
 def __init__(self,rom,labels,msu=False):
  self.rom=rom;self.labels=labels;self.pc=struct.unpack_from('<H',rom,0x7ffc)[0];self.mem=bytearray(0x8000);self.vram=[0]*32768;self.io={};self.stack=[];self.a=self.x=self.y=0;self.m=8;self.z=self.c=self.n=0;self.va=0;self.pad=0;self.msu=msu;self.status=0;self.frames=0;self.instructions=0
 def byte(self):
  assert 0x8000<=self.pc<=0xffff,hex(self.pc)
  v=self.rom[self.pc-0x8000];self.pc+=1;return v
 def word(self):return self.byte()|self.byte()<<8
 def val(self):return self.byte() if self.m==8 else self.word()
 def nz(self,v,bits=0):
  bits=bits or self.m;v&=(1<<bits)-1;self.z=int(v==0);self.n=v>>(bits-1);return v
 def ra(self,p):
  if p>=0x8000:return self.rom[p-0x8000]
  if p==0x4212:
   if self.ip==self.labels['leave_blank']:return 0
   return 0x80
  if p==0x4218:return self.pad&255
  if p==0x4219:return self.pad>>8
  if self.msu and 0x2002<=p<=0x2007:return b'S-MSU1'[p-0x2002]
  if self.msu and p==0x2000:return self.status
  if p in self.io:return self.io[p]
  return self.mem[p]
 def rd(self,p):return self.ra(p) if self.m==8 else self.ra(p)|(self.ra((p+1)&0xffff)<<8)
 def wa(self,p,v):
  v&=255
  if 0x2000<=p<=0x43ff:
   self.io[p]=v
   if p==0x2116:self.va=(self.va&0x7f00)|v
   elif p==0x2117:self.va=(self.va&255)|((v&127)<<8)
   elif p==0x2118:self.vram[self.va]=(self.vram[self.va]&0xff00)|v
   elif p==0x2119:self.vram[self.va]=(self.vram[self.va]&255)|(v<<8);self.va=(self.va+1)&32767
   elif p==0x2007 and self.msu:self.status=0x10 if v&1 else 0
  elif p<0x2000:self.mem[p]=v
  else:raise AssertionError(('write',hex(p)))
 def wr(self,p,v):
  self.wa(p,v)
  if self.m==16:self.wa((p+1)&0xffff,v>>8)
 def step(self):
  self.ip=self.pc;op=self.byte();self.instructions+=1
  if op in (0x78,0xfb,0xd8,0x9a,0x5b,0x4b,0xab):return
  if op==0x18:self.c=0
  elif op==0xc2:
   if self.byte()&32:self.m=16
  elif op==0xe2:
   if self.byte()&32:self.m=8;self.a&=255
  elif op==0xa9:self.a=self.nz(self.val())
  elif op==0xa2:self.x=self.nz(self.word(),16)
  elif op==0xa0:self.y=self.nz(self.word(),16)
  elif op==0xa5:self.a=self.nz(self.rd(self.byte()))
  elif op==0xad:self.a=self.nz(self.rd(self.word()))
  elif op==0xbd:self.a=self.nz(self.rd((self.word()+self.x)&65535))
  elif op==0x85:self.wr(self.byte(),self.a)
  elif op==0x8d:self.wr(self.word(),self.a)
  elif op==0x64:self.wr(self.byte(),0)
  elif op==0x9c:self.wr(self.word(),0)
  elif op in (0xe6,0xc6):
   p=self.byte();self.wr(p,self.nz(self.rd(p)+(1 if op==0xe6 else -1)))
  elif op in (0xe8,0x88):
   if op==0xe8:self.x=self.nz(self.x+1,16)
   else:self.y=self.nz(self.y-1,16)
  elif op==0x8a:self.a=self.nz(self.x)
  elif op==0xaa:self.x=self.nz(self.a,16)
  elif op==0x0a:self.c=self.a>>(self.m-1);self.a=self.nz(self.a*2)
  elif op in (0x29,0x25,0x49,0x45):
   v=self.val() if op in (0x29,0x49) else self.rd(self.byte());self.a=self.nz(self.a&v if op in (0x29,0x25) else self.a^v)
  elif op in (0x65,0x69):
   v=self.rd(self.byte()) if op==0x65 else self.val();v+=self.a+self.c;self.c=int(v>=(1<<self.m));self.a=self.nz(v)
  elif op in (0xc9,0xc5,0xe0):
   v=self.val() if op==0xc9 else self.rd(self.byte()) if op==0xc5 else self.word();r=self.x if op==0xe0 else self.a;self.c=int(r>=v);self.nz(r-v,16 if op==0xe0 else self.m)
  elif op in (0xf0,0xd0,0x90,0xb0,0x80):
   d=self.byte();d=d if d<128 else d-256
   if {0xf0:self.z,0xd0:not self.z,0x90:not self.c,0xb0:self.c,0x80:True}[op]:self.pc+=d
  elif op==0x20:
   q=self.word();self.stack.append(self.pc);self.pc=q
  elif op==0x60:self.pc=self.stack.pop()
  elif op==0x4c:self.pc=self.word()
  else:raise AssertionError(('unsupported',hex(op),hex(self.ip)))
 def run_to_frame(self):
  for i in range(300000):
   self.step()
   if self.pc==self.labels['frame']:
    self.frames+=1;assert not self.stack;return
  raise AssertionError('frame not reached')
 def frame(self,pad=0):self.pad=pad;self.run_to_frame()
 def taps(self,pad,n):
  for _ in range(n):self.frame(pad);self.frame(0)

def main():
 rom,labels=build();c=Machine(rom,labels);c.run_to_frame();assert c.io[0x2100]==15 and c.io[0x2105]==1
 assert c.mem[PX]==15 and c.mem[PY]==15 and c.vram[15*32+15]==66
 for _ in range(200):c.frame(0x0200)
 assert c.mem[PX]==4
 for _ in range(200):c.frame(0x0800)
 assert c.mem[PY]==9
 for _ in range(15):c.frame(0x0100)
 for _ in range(5):c.frame(0x0400)
 assert (c.mem[PX],c.mem[PY])==(7,10)
 assert c.mem[FOOD]<8;c.taps(0x0080,1);assert c.mem[FOOD]==8
 c.taps(0x4000,15);assert c.mem[FAMILY]==8
 c.taps(0x8000,15);assert c.mem[FAMILY]==1
 c.taps(0x2000,4);assert c.mem[PACK]==4
 c.taps(0x2000,1);assert c.mem[PACK]==0
 assert c.vram[10*32+7]==66 and c.vram[15*32+15]==64
 for _ in range(250):c.frame(0x0100)
 assert c.mem[PX]==27 and c.vram[10*32+7]==67
 m=Machine(rom,labels,True);m.run_to_frame();m.frame();assert m.mem[MSU]==1 and m.io[0x2007]==3 and m.io[0x2004]==1
 m.taps(0x0010,1);assert m.mem[TRACK]==2 and m.io[0x2004]==2
 assert sum(rom)&65535==struct.unpack_from('<H',rom,0x7fde)[0]
 report={'rom_sha256':hashlib.sha256(rom).hexdigest(),'rom_bytes':len(rom),'instruction_model_frames':c.frames+m.frames,'instruction_model_steps':c.instructions+m.instructions,'passed':['reset vector','PPU initialization and tilemap upload','directional input and movement bounds','food meter refill at refrigerator','needs decay','8-member family cap and 1-member minimum','all four pack selections and wrap','avatar tile restoration','MSU-1 detect and track switch','header checksum'],'real_emulator_tested':False,'spc700_driver_implemented':False,'full_game_ported':False}
 Path(__file__).with_name('test_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__':main()
