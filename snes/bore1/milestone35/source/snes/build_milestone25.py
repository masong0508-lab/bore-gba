#!/usr/bin/env python3
"""4 MiB stock LoROM, M24 cached graphics and untouched four music payloads.
Optional VOICES ONLY mode: 30 native BRR gameplay sounds in one SPC RAM image.
No enhancement-chip requirement. Simultaneous music+voice paging is future work.
"""
import functools,hashlib,json,struct,sys
from pathlib import Path
import build_milestone24 as m24
from build_voice_bank import KEEP,NAMES
from native_audio import ASM,ENTRY,DIR,SAMPLES,make_spc
from build_prototype import tile
ROOT=Path(__file__).resolve().parent
BANK=0x3f0000; PAYLOAD_START=BANK+0x200

def driver(auto=None):
 a=ASM();E=a.e;L=a.l;R=a.rel;A=a.abs
 def mov(p,v):E(0x8f,v,p)
 def dsp(r,v):mov(0xf2,r);mov(0xf3,v)
 E(0x20,0xcd,0xef,0xbd);mov(0xf1,0);dsp(0x6c,0x60);dsp(0x5c,255);dsp(0x4c,0)
 for r,v in [(0x0c,112),(0x1c,112),(0x2c,0),(0x3c,0),(0x4d,0),(0x5d,DIR>>8),(0x2d,0),(0x3d,0),(0,110),(1,110),(2,0x80),(3,1),(5,0),(6,0),(7,127)]:dsp(r,v)
 dsp(0x5c,0);dsp(0x6c,0x20);mov(0xfa,8);mov(0xf1,1)
 if auto is not None:E(0xe8,auto);A(0x3f,'play')
 E(0xe4,0xf7,0xc4,0x27);mov(0xf4,0x42)
 L('loop');E(0xe4,0xf5,0x68,0x80);R(0xd0,'check');dsp(0x6c,0x60);dsp(0x5c,255);mov(0xf1,0x80);E(0x5f,0xc0,0xff)
 L('check');E(0xe4,0xf7,0x64,0x27);R(0xf0,'loop');E(0xc4,0x27,0xe4,0xf6,0x68,1);R(0x90,'loop');E(0x68,31);R(0xb0,'loop');E(0x80,0xa8,1);A(0x3f,'play');R(0x2f,'loop')
 L('play');E(0xc4,0x29);dsp(0x5c,1);E(0xe4,0xfd);L('wait');E(0xe4,0xfd);R(0xf0,'wait');dsp(0x5c,0);mov(0xf2,4);E(0xe4,0x29,0xc4,0xf3);dsp(0x4c,1);E(0x6f)
 code=a.finish();assert ENTRY+len(code)<DIR;return code

def voice_ram(auto=None):
 data=(ROOT/'gameplay_voices.brrbank').read_bytes();n,rate,speed=struct.unpack_from('<HHH',data,8);assert n==30 and rate==3000 and speed==122
 ram=bytearray(65536);code=driver(auto);ram[ENTRY:ENTRY+len(code)]=code;p=SAMPLES;entries=[]
 for i in range(n):
  pos,size,frames=struct.unpack_from('<III',data,16+i*12);raw=data[pos:pos+size];assert len(raw)==size and raw[-9]&3==1
  struct.pack_into('<HH',ram,DIR+4*i,p,p);ram[p:p+size]=raw;entries.append((p,size,frames));p+=size
 assert p<0xffc0,(p,len(data));return ram,p,entries

def voice_payload():
 ram,end,entries=voice_ram();return bytes(ram[ENTRY:end]),entries

# Gameplay status -> sample ID. IDs remain stable, no new dialogue text.
REACTIONS={1:3,2:49,3:53,4:28,5:3,6:3,7:13,8:24,9:3,10:38,11:28,12:0,13:53,14:51,15:51,18:31,19:4,20:53,21:51,22:34,23:34,24:38,25:13,26:38,27:12,33:49,34:3,35:38,36:3,37:38,38:44,39:53,40:24}

# All 30 sounds can be previewed from the music row in the pause menu with X.
def transform(s):
 def rep(x,y):
  nonlocal s
  assert s.count(x)==1,(x,s.count(x));s=s.replace(x,y)
 payload,_=voice_payload();segs=list(m24.segments(PAYLOAD_START,len(payload)))
 rep("b'BORE 1 ISO M24'","b'BORE 1 ISO M25'")
 rep("'TREE-AGE FAST / ORIGINAL'))]","'TREE-AGE FAST / ORIGINAL', 'GAMEPLAY VOICES / MUSIC OFF'))]")
 rep('reg(0x0100,255);reg(0x0101,0)','reg(0x0100,255);reg(0x0101,0);reg(0x0102,2);reg(0x0103,0);reg(0x0104,0)')
 rep('def status(v):setdp(STATUS,v);nz(DIRTY)','def status(v):setdp(STATUS,v);nz(DIRTY);reg(0x0103,v+1)')
 rep("L('menu_frame_done');call('native_step');jmp('frame')","L('menu_frame_done');call('native_step');call('voice_tick');jmp('frame')")
 rep("L('native_transfer');E(0xa6,74);setdp(77,128);ld(TRACK)","L('native_transfer');E(0xa6,74);setdp(77,128);ld(TRACK);cmp(5);R(0xd0,'native_music_dispatch');jmp('voice_upload');L('native_music_dispatch')")
 code="    L('voice_upload')\n"
 for j,(lo,hi,base) in enumerate(segs):
  if j<len(segs)-1:code+=f"    W(0xe0,{hi});R(0xb0,'voice_skip{j}');jmp('voice_seg{j}');L('voice_skip{j}')\n"
  else:code+=f"    jmp('voice_seg{j}')\n"
 for j,(lo,hi,base) in enumerate(segs):
  code+=f"    L('voice_seg{j}');a.long(0xbf,{base+0x800000});sta(0x2141);E(0x8a);st(34);sta(0x2140);call('apu_ack');R(0xb0,'voice_ack{j}');jmp('native_fail');L('voice_ack{j}');E(0xe8);W(0xe0,{hi});R(0xd0,'voice_cont{j}')\n"
  if j==len(segs)-1:code+="    jmp('native_done_bytes')\n"
  else:code+=f"    E(0xc6,77);R(0xd0,'voice_boundary{j}');jmp('native_yield_chunk');L('voice_boundary{j}');jmp('voice_seg{j+1}')\n"
  code+=f"    L('voice_cont{j}');E(0xc6,77);R(0xd0,'voice_seg{j}');jmp('native_yield_chunk')\n"
 code+="""    L('voice_tick');ld(TRACK);cmp(5);R(0xd0,'voice_discard');ld(72);R(0xd0,'voice_discard');ld(33);R(0xf0,'voice_discard');ld(255);R(0xd0,'voice_discard');W(0xad,0x0103);R(0xf0,'voice_no');E(0x3a);cmp(47);R(0xb0,'voice_discard');E(0xc2,0x20);W(0x29,255);E(0xaa,0xe2,0x20);W(0xbd,'voice_status');R(0xf0,'voice_discard');call('voice_send');L('voice_discard');reg(0x0103,0);L('voice_no');E(0x60)
    L('voice_send');sta(0x2142);W(0xad,0x0102);E(0x1a);sta(0x0102);sta(0x2143);E(0x60)
    L('voice_preview');ld(TRACK);cmp(5);R(0xd0,'voice_preview_done');ld(72);R(0xd0,'voice_preview_done');ld(33);R(0xf0,'voice_preview_done');W(0xad,0x0104);E(0x1a);cmp(31);R(0x90,'voice_preview_ok');imm(1);L('voice_preview_ok');sta(0x0104);call('voice_send');L('voice_preview_done');E(0x60)
"""
 code+=f"    L('voice_status');a.b.extend(bytes({tuple(KEEP.index(REACTIONS[i])+1 if i in REACTIONS else 0 for i in range(47))!r}))\n"
 rep("    L('native_done_bytes');",code+"    L('native_done_bytes');")
 rep("L('native_success');nz(33);E(0x64,72);ld(78);sta(0x2141);dirty();E(0x60)","L('native_success');nz(33);E(0x64,72);ld(78);sta(0x2141);reg(0x0102,2);reg(0x0103,0);dirty();E(0x60)")
 rep("L('menu_do_music');ld(TRACK);cmp(3);R(0x90,'menu_song_inc');imm(1);R(0x80,'menu_song_set');L('menu_song_inc');E(0x1a);L('menu_song_set');st(TRACK);call('native_request');ld(MSU);R(0xf0,'menu_song_done');call('music');L('menu_song_done')","L('menu_do_music');ld(TRACK);cmp(3);R(0x90,'menu_song_inc');R(0xd0,'menu_song_first');imm(5);R(0x80,'menu_song_set');L('menu_song_first');imm(1);R(0x80,'menu_song_set');L('menu_song_inc');E(0x1a);L('menu_song_set');st(TRACK);call('native_request');ld(TRACK);cmp(5);R(0xd0,'menu_song_msu');reg(0x2007,0);E(0x64,PENDING);R(0x80,'menu_song_done');L('menu_song_msu');ld(MSU);R(0xf0,'menu_song_done');call('music');L('menu_song_done')")
 rep("L('track_prev');ld(TRACK);cmp(1);R(0xd0,'track_dec');imm(3);R(0x80,'track_select')","L('track_prev');ld(TRACK);cmp(5);R(0xf0,'track_prev_public');cmp(1);R(0xd0,'track_dec');L('track_prev_public');imm(3);R(0x80,'track_select')")
 rep("ld(EL);E(0x29,128);R(0xd0,'menu_choose');E(0x60)","ld(EL);E(0x29,128);R(0xd0,'menu_choose_jump');ld(EL);E(0x29,64);R(0xf0,'menu_no_preview');ld(255);cmp(6);R(0xd0,'menu_no_preview');call('voice_preview');L('menu_no_preview');E(0x60);L('menu_choose_jump');jmp('menu_choose')")
 # Use separate free ROM text so the existing menu data is not relocated.
 rep("L('menu_music');addr(465);reg(0x4304,15);ld(TRACK);E(0xc2,0x20)","L('menu_music');addr(465);ld(TRACK);cmp(5);R(0xd0,'menu_music_original');reg(0x4304,15);E(0xc2,0x20);W(0xa9,0xf2a0);sta(0x4302);W(0xa9,28);sta(0x4305);E(0xe2,0x20);reg(0x420b,1);reg(0x4304,0);E(0x60);L('menu_music_original');reg(0x4304,15);ld(TRACK);E(0xc2,0x20)")
 return s

@functools.lru_cache(maxsize=1)
def build():
 old=m24.transform;m24.transform=lambda s:transform(old(s));m24.build.cache_clear()
 try:rom,l=m24.build()
 finally:m24.transform=old;m24.build.cache_clear()
 rom.extend(bytes(0x400000-len(rom)))
 payload,entries=voice_payload();rom[PAYLOAD_START:PAYLOAD_START+len(payload)]=payload
 data=(ROOT/'gameplay_voices.brrbank').read_bytes();head=bytearray(data[:376]);
 for i,(p,n,frames) in enumerate(entries):struct.pack_into('<III',head,16+i*12,PAYLOAD_START-BANK+p-ENTRY,n,frames)
 rom[BANK:BANK+len(head)]=head
 # Add option help and its value in existing bank-15 menu region.
 pos=15*0x8000+0xf2a0-0x8000;rom[pos:pos+32]=struct.pack('<16H',*(tile(c) for c in 'VOICES ONLY'.ljust(16)))
 pos=15*0x8000+0xe600-0x8000+(26*32+2)*2;rom[pos:pos+58]=struct.pack('<29H',*(tile(c) for c in 'MUSIC ROW X: VOICE TEST'.ljust(29)))
 rom[0x7fd7]=12;struct.pack_into('<HH',rom,0x7fdc,0xffff,0);cs=sum(rom)&65535;struct.pack_into('<HH',rom,0x7fdc,cs^65535,cs);assert sum(rom)&65535==cs
 return rom,l
if __name__=='__main__':
 rom,l=build();Path(sys.argv[1]).write_bytes(rom);print(json.dumps(dict(rom_bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),voice_aram_end=voice_ram()[1],voice_payload_bytes=len(voice_payload()[0]),bank0_free=0xffc0-l['chapter_limits']-8,voice_physical_offset=hex(BANK),map='stock LoROM, 4 MiB'),indent=2))
