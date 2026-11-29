#!/usr/bin/env python3
"""30 gameplay voices from the user's BORE cartridge. Strong dynamic compression,
22% baked speed-up, then native BRR for SNES only. The GBA ROM is read-only.
No soundtrack or non-voice assets touched. The SNES bank is an asset input for
future streaming, not a claim of simultaneous voice + music support.
"""
import ctypes,struct,hashlib,json,subprocess,sys
from pathlib import Path
from math import gcd
import numpy as np
from scipy import signal,ndimage
ROOT=Path(__file__).resolve().parent
NAMES='needs_something after_smoke_cough after_smoke_cough_2 agree amgry angered burst_crying cry cry_after_bad_advent_2 cry_after_bad_event death_of_hunger die_of_shock disagree finished flirt flirt_2 ghost_scared_female_1 ghost_scared_female_2 ghost_scared_female_3 ghost_scared_female_4 ghost_scared_male_1 ghost_scared_male_2 ghost_scared_male_3 ghost_scared_male_4 hey_i_need_something_h im_hungryrururyry joke_good joke_not_land laughing laughing_2 laughing_small_or_not lets_fight lighter_spark losing_the_fight lost_the_fight move_in_rejecting move_in_welcome_asked move_in_welcome_asker nah naughty_joke naughty_jokw_2 need_to_pee not_agree peed_self reading_or_thinking serenade_bad serenade_good shriek sniiize_2 snoore spark_inhale win_the_fight yahoo yeha'.split()
KEEP=(0,1,3,4,6,7,10,12,13,15,17,24,25,27,28,30,31,32,34,35,36,38,41,43,44,47,48,49,51,53)
ALIAS={2:1,5:4,8:7,9:7,11:47,14:15,16:17,18:17,19:17,20:17,21:17,22:17,23:17,26:28,29:30,33:34,37:36,39:28,40:28,42:12,45:27,46:15,50:1,52:53}
RATE=3277; SNES_RATE=3000; SPEED=122; SRC_RATE=6554*10//16
STEP=(7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767)
IDX=(-1,-1,-1,-1,2,4,6,8)
def delta(c,step):
 return (step>>3)+(step if c&4 else 0)+(step>>1 if c&2 else 0)+(step>>2 if c&1 else 0)
def decode(raw):
 h=struct.unpack_from('<I',raw)[0];n=h&0xffffff;rc=h>>24;assert rc==10
 out=np.empty(n,np.int16);p=i=0
 for k in range(n):
  c=(raw[4+k//2]>>(4*(k%2)))&15;d=delta(c,STEP[i]);p=max(-32768,min(32767,p-d if c&8 else p+d));i=max(0,min(88,i+IDX[c&7]));out[k]=p
 return out.astype(np.float64)/32768

def encode(pcm):
 q=np.clip(np.rint(pcm*32768),-32768,32767).astype(np.int32);out=bytearray(struct.pack('<I',len(q)|(8<<24)));p=i=0
 for k,x in enumerate(q):
  s=STEP[i];d=int(x)-p;c=8 if d<0 else 0;d=abs(d)
  if d>=s:c|=4;d-=s
  if d>=s>>1:c|=2;d-=s>>1
  if d>=s>>2:c|=1
  a=delta(c,s);p=max(-32768,min(32767,p-a if c&8 else p+a));i=max(0,min(88,i+IDX[c&7]))
  if k&1:out[-1]|=c<<4
  else:out.append(c)
 return bytes(out)

def get_table(rom):
 # Pin both known variants, validate all headers and contiguous data before editing.
 for off in (0xff51b8,0x10690a0):
  ptr=struct.unpack_from('<54I',rom,off);a=[p-0x8000000 for p in ptr]
  if not all(0<=p<len(rom)-4 for p in a):continue
  h=[struct.unpack_from('<I',rom,p)[0] for p in a]
  if any(x>>24!=10 for x in h):continue
  n=[4+((x&0xffffff)+1)//2 for x in h]
  if all(a[i]+((n[i]+3)&~3)==a[i+1] for i in range(53)):
   return off,a,n
 raise ValueError('Original voice table not found or format changed')

def process(raw):
 x=decode(raw)
 # Trim only silence, retaining 45 ms of boundary room, then remove DC/rumble.
 env=ndimage.maximum_filter1d(abs(x),size=63);active=np.flatnonzero(env>max(.004,np.max(env)*.028))
 if len(active):x=x[max(0,active[0]-184):min(len(x),active[-1]+185)]
 x=signal.sosfiltfilt(signal.butter(2,85,'highpass',fs=SRC_RATE,output='sos'),x)
 peak=np.max(abs(x));x=x*(.9/max(peak,.02))
 # Heavy 8:1 dynamics above -23 dB, smoothed gain, makeup and soft limiter.
 e=ndimage.maximum_filter1d(abs(x),size=65);e=ndimage.gaussian_filter1d(e,16);threshold=10**(-23/20);gain=np.minimum(1.,(threshold/np.maximum(e,threshold))**(7/8));x=x*gain
 x=.89*np.tanh(2.8*x/max(np.percentile(abs(x),98),.012))/np.tanh(2.8)
 # Resample once with anti-alias filtering: storage rate AND 1.22x speed.
 # This is equivalent to encoding the shortened waveform, then playing at rate 3277.
 up=RATE*100;down=SRC_RATE*SPEED;g=gcd(up,down);x=signal.resample_poly(x,up//g,down//g)
 f=min(32,len(x)//5);x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f)
 return np.clip(x,-.94,.94)

def make(rom):
 off,a,n=get_table(rom);assert len(KEEP)==30 and set(KEEP)|set(ALIAS)==set(range(54)) and set(KEEP)&set(ALIAS)==set()
 so=ROOT/'voice_brr_encoder.so';subprocess.run(['cc','-O3','-shared','-fPIC',str(ROOT/'brr.c'),'-o',str(so)],check=True)
 enc=ctypes.CDLL(str(so)).encode_brr;enc.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p];enc.restype=None
 brr=[];frames=[];report=[]
 for i in KEEP:
  src=rom[a[i]:a[i]+n[i]];x=process(src);x=signal.resample_poly(x,3000,3277);x=np.clip(x,-.94,.94);frames.append(len(x))
  q=np.ascontiguousarray(np.rint(np.pad(x,(0,-len(x)%16))*16384).astype(np.int16));out=np.zeros(len(q)//16*9,np.uint8);enc(q.ctypes.data,len(q),out.ctypes.data);brr.append(out.tobytes())
  report.append(dict(id=i,name=NAMES[i],original_bytes=n[i],brr_bytes=len(out),frames=len(x),seconds=round(len(x)/SNES_RATE,4),sha256=hashlib.sha256(brr[-1]).hexdigest()))
 so.unlink()
 p=16+30*12;bank=bytearray(b'BOREVO30'+struct.pack('<HHHH',30,SNES_RATE,SPEED,0));assert len(bank)==16
 for data,count in zip(brr,frames):bank+=struct.pack('<III',p,len(data),count);p+=len(data)
 bank+=b''.join(brr)
 (ROOT/'gameplay_voices.brrbank').write_bytes(bank)
 r=dict(original_count=54,physical_count=30,original_bytes=sum(n),snes_brr_bytes=sum(map(len,brr)),storage_rate=RATE,snes_storage_rate=SNES_RATE,speed_percent=SPEED,compressor_ratio='8:1 above -23 dB',alias={NAMES[i]:NAMES[j] for i,j in ALIAS.items()},clips=report)
 (ROOT/'gameplay_voices.json').write_text(json.dumps(r,indent=2)+'\n');return r
if __name__=='__main__':
 r=make(Path(sys.argv[1]).read_bytes());print({k:v for k,v in r.items() if k not in ('alias','clips')})
