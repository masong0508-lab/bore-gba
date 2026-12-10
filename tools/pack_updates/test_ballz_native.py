"""Step the installed EP4 render hooks with emulated DMA at the GBA addresses."""
import struct

def verify(rom):
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_MEM_WRITE
    from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_SP, UC_ARM_REG_R0, UC_ARM_REG_R1
    uc=Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    for base,size in ((0x02000000,0x40000),(0x03000000,0x8000),
                      (0x04000000,0x1000),(0x05000000,0x1000),
                      (0x06000000,0x18000),(0x07000000,0x1000),
                      (0x098e0000,0x110000)):
        uc.mem_map(base,size)
    uc.mem_write(0x098e0000,bytes(rom[0x18e0000:0x19f0000]))
    # Stub the external fast-rectangle routine and vertical wait. All EP4
    # projection, sort, shade, sprite, cache and transfer code executes.
    uc.mem_write(0x03000420,bytes.fromhex('1eff2fe1'))
    uc.mem_write(0x098e8400,bytes.fromhex('7047'))
    sp=0x0203fa00
    state=0x0203c2ec
    transfers=[]
    def dma(cpu,access,addr,size,value,extra):
        src,dst=struct.unpack('<II',cpu.mem_read(0x040000d4,8))
        assert value>>16==0x8400
        n=(value&65535)*4
        assert n and not (src|dst)&3
        transfers.append((src,dst,n))
        cpu.mem_write(dst,bytes(cpu.mem_read(src,n)))
    uc.hook_add(UC_HOOK_MEM_WRITE,dma,begin=0x040000dc,end=0x040000df)
    def call(start,end,r0=0,r1=0):
        uc.reg_write(UC_ARM_REG_SP,sp)
        uc.reg_write(UC_ARM_REG_R0,r0)
        uc.reg_write(UC_ARM_REG_R1,r1)
        uc.emu_start(start+1,end,count=800000)
        assert uc.reg_read(UC_ARM_REG_SP)==sp and uc.reg_read(UC_ARM_REG_PC)==end
    uc.mem_write(0x04000000,struct.pack('<H',0x403))
    uc.mem_write(state,struct.pack('<30H',*[0x3512+i*91 for i in range(30)]))
    sentinel=bytes(range(1,21))
    uc.mem_write(0x02001890,sentinel)
    nframes=0
    maximum=0
    warnings=[0,0]
    for mode in range(3):
        # Replay both fighters on either side of the exact warning boundary
        # as well as off axis. Moving the pair preserves the ordinary gap.
        cases=[(h,0,0) for h in range(0,256,32)]
        cases.extend([(0,1199,0),(0,1200,0),(0,-1200,0),(0,0,1900)])
        for heading,dx,dz in cases:
            for i in (0,1):
                f=[0]*35
                f[0],f[1]=((1 if i else -1)*900+dx,dz)
                f[8]=(heading+128*i)&255
                f[10]=f[11]=100
                f[18]=30
                uc.mem_write(0x0203c340+i*144,struct.pack('<35i4B',*f,90,90,90,(heading//32+i)%3))
            uc.mem_write(0x0203c0f8,struct.pack('<8i',-500,0,900,4,500,0,900,4))
            uc.mem_write(0x04000000,struct.pack('<H',0x403))
            transfers.clear()
            call(0x098e79c0,0x098e79c4,mode,1)
            if nframes==0:
                src,dst,num=transfers.pop()
                assert 0x099bd000<=src<src+num<=0x099cc000 and dst==0x03006008 and num<=0x1c80
            assert not transfers
            before=uc.mem_read(state,0x54+288)
            uc.mem_write(sp+40,struct.pack('<I',1))
            for repeat in (False,True):
                transfers.clear()
                uc.mem_write(0x07000000,b'\xaa'*1024)
                call(0x098e79ea,0x098e79ee)
                call(0x098e7a10,0x098e7a28)
                assert uc.mem_read(state,len(before))==before
                assert uc.mem_read(0x04000000,2)==bytes.fromhex('4314')
                if not repeat:
                    src,dst,num=transfers.pop(0)
                    assert 0x099bd000<=src<src+num<=0x099cc000 and dst==0x06014000 and num<=10240
                    tiles=num//32
                badges=bytes(uc.mem_read(0x02001890,20))
                assert badges==sentinel
                updates=[t for t in transfers if t[0]==0x020018b0]
                assert sorted(updates)==([] if repeat else [
                    (0x020018b0,0x06014000+tiles*32+512*(2*i+1),512) for i in range(4)])
                transfers[:]=[t for t in transfers if t[0]!=0x020018b0]
                cache=(0x06016800,0x02027270+26*480,12*480)
                assert transfers==[cache if repeat else (cache[1],cache[0],cache[2]),
                                  (0x0203c11c,0x07000000,52*8),
                                  (0x0200165c,0x05000200,13*32),
                                  (0x02027270,0x06000000,(38 if repeat else 160)*480)]
                oam=uc.mem_read(0x07000000,1024)
                assert oam[52*8:]==b'\xaa'*(1024-52*8)
                active=shadows=0
                for index in range(52):
                    a,b,c=struct.unpack_from('<3H',oam,index*8)
                    if a==512:continue
                    tile=c&1023
                    length=1<<(2*(b>>14))
                    assert 512<=tile<tile+length<=512+tiles+128 and (c>>12)<=12
                    active+=1
                    if a&256 and ((b>>9)&31)>=2:
                        assert 2<=((b>>9)&31)<=9 and a&512
                    elif a&256:
                        shadows+=1
                        owner=(b>>9)&31
                        bank=c>>12
                        assert owner<2 and bank==5+owner*6 and length==16
                        assert tile==512+tiles-16
                        if nframes==0:
                            sheet=uc.mem_read(0x06014000,tiles*32)
                            indices=lambda data:{(v>>k)&15 for v in data for k in (0,4)}
                            assert indices(sheet[:-512])<=set(range(9))
                            assert indices(sheet[-512:])=={0,9,10,11}
                        patch=uc.mem_read(0x05000200+bank*32+18,6)
                        def rgb(r,g,b):return r|(g<<5)|(b<<10)
                        edge=((2*owner-1)*900+dx)**2+dz**2>=2100**2
                        warnings[owner]+=edge
                        band=(rgb(1,11,19),rgb(18,3,7))[owner]
                        rim=rgb(31,24,4) if edge else (rgb(5,26,31),rgb(31,9,10))[owner]
                        assert struct.unpack('<3H',patch)==(rgb(2,2,6),band,rim)
                assert 44<=active<=52 and shadows==2
                maximum=max(maximum,active)
                nframes+=1
    assert warnings==[12,12]
    return dict(live_frames=nframes,cache_reuses=nframes//2,max_visible_sprites=maximum,
                edge_warnings=warnings)
