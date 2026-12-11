typedef unsigned int u32;
typedef unsigned short u16;
typedef unsigned char u8;
#define STAMP 0x099d2b14u
static inline void clear(u8 *dst,u32 n) {
    if(n) {
        volatile u32 zero=0;
        volatile u32 *const dma=(volatile u32*)0x040000d4;
        dma[0]=(u32)&zero;
        dma[1]=(u32)dst;
        dma[2]=0x85000000u|(n>>2);
        (void)dma[2];
    }
}
void load(const u8 *frames,u8 *live,u32 unused,u32 offset) {
    /* One private tile bank in the unused gap between the end of
       mode 3 pixels (06012C00) and the OBJ tiles (06014000).
       A scanline can never see an undecorated intermediate pose. */
    u8 *dest=(u8*)0x06013000u;
    const u16 *block=(const u16*)(frames+offset);
    const u8 *runs=(const u8*)block+block[-2];
    unsigned count=block[-1];
    /* Expand at the end of the private bank. At every step the next output
       run begins at or below the unread input, so forward DMA is safe. */
    u8 *read=dest+4096-(*(const u32*)block>>8);
    register const void *r0 __asm__("r0")=block;
    register void *r1 __asm__("r1")=read;
    __asm__ volatile("swi 0x12" : "+r"(r0), "+r"(r1) :: "r2","r3","memory","cc");
    u8 *written=dest;
    volatile u32 *const dma=(volatile u32*)0x040000d4;
    for(unsigned i=0;i<count;i++,runs+=2){
        u8 *to=dest+runs[0]*32;
        unsigned bytes=(runs[1]-runs[0])*32;
        clear(written,to-written);
        if(to!=read){
            dma[0]=(u32)read;dma[1]=(u32)to;dma[2]=0x84000000u|(bytes>>2);
            (void)dma[2];
        }
        read+=bytes;
        written=to+bytes;
    }
    clear(written,dest+4096-written);
    /* Optional actor-specific detail pass after the original pose is in VRAM. */
    if(*(const volatile u16*)STAMP!=0xffff)
        ((void (*)(int,u16*))(STAMP+1))(((u32)live>>12)&1,(u16*)dest);
    dma[0]=(u32)dest;
    dma[1]=(u32)live;
    dma[2]=0x84000400u;
    (void)dma[2];
}
