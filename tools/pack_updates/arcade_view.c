/* EP4 native Arcade layer. Called at the old shadow pass in bfShow, after
 * both players. No HBlank interrupt, writable globals or base-game changes.
 * OAM 0..32 and tiles 512..885 (actors and hit effects) stay with the game.
 * Special cutaway letters can reuse FX VRAM, so leave them the whole stage.
 */
typedef unsigned short u16;
typedef unsigned int u32;
typedef unsigned char u8;
typedef signed char s8;
#define PLAYERS ((const int *)0x02001e4c)
#define OAM ((volatile u16 *)0x07000000)
#define PAL ((volatile u16 *)0x05000200)
#define SENDOFF (*(const int *)0x0203c494)
#define LADDER ((const u32 *)0x098e3d58)
#define REAR 0x099cd000
#define EXTRAS 0x099d1800
#define FEET ((const s8 *)0x099d1e00)
#define RGB(r,g,b) ((r) | ((g)<<5) | ((b)<<10))

static inline void dma(u32 tile,u32 from,u32 bytes) {
    volatile u32 *const d=(volatile u32 *)0x040000d4;
    d[0]=from;
    d[1]=0x06010000+32*tile;
    d[2]=0x84000000|(bytes>>2);
}
static inline void obj(unsigned n,int x,int y,unsigned shape,unsigned size,unsigned tile) {
    volatile u16 *const q=OAM+4*n;
    q[0]=(u16)((y&255)|shape);
    q[1]=(u16)((x&511)|size);
    q[2]=(u16)tile;
}
static inline void clear(unsigned n) { OAM[n*4]=512; }

static const u16 colors[12]={
    RGB(4,3,8), RGB(7,5,12), RGB(11,7,14), RGB(16,7,14),
    RGB(23,6,7), RGB(31,15,5), RGB(31,24,9), RGB(31,30,21),
    RGB(3,6,9), RGB(10,10,16), RGB(11,25,29), RGB(23,21,24)
};
static const u16 trim[9]={
    RGB(25,6,8),RGB(4,18,22),RGB(16,10,22),RGB(23,6,9),RGB(31,13,3),
    RGB(11,6,21),RGB(27,5,14),RGB(4,15,15),RGB(16,20,28)
};
static const s8 rise[16]={0,1,1,2,2,2,1,1,0,-1,-1,-2,-2,-2,-1,-1};
/* Inward chevrons at the two ends of the pier. Palette 7, tile 998. */
static const u32 edge[8]={0x00004440,0x0004ba40,0x004ba400,0x04ba4000,
                         0x04ba4000,0x004ba400,0x0004ba40,0x00004440};

static inline int alike(unsigned a,unsigned b) {
    for(int i=0;i<3;i++,a>>=5,b>>=5)
        if((a&31)+7<(b&31) || (b&31)+7<(a&31)) return 0;
    return 1;
}

__attribute__((section(".entry")))
void arcade_view(int dx,int dy) {
    unsigned n;
    if(SENDOFF>0) {
        for(n=33;n<47;n++) clear(n);
        return;
    }
    const int *const p=PLAYERS;
    const int *const o=p+42;
    /* bfPics advances on each picture. The pose counter restarts on
       hit, so use it only to identify a freshly reset pair of actors. */
    const unsigned clock=*(const u32 *)0x02001e48;
    if(!p[11] && o[11]==13 && !p[8]) {
        unsigned st=0;
        while(st<8 && LADDER[5*st]!=(unsigned)o[25]) st++;
        dma(886,REAR+(st<<11),2048);
        dma(950,EXTRAS,1536);
        dma(998,(u32)edge,32);
        for(n=0;n<12;n++) PAL[7*16+4+n]=colors[n];
        PAL[7*16+8]=trim[st];
    }

    /* Compare original tops so a flash on P1 never changes P2's kit.
       Keep the chrome final rival and the cutaway palettes intact. */
    unsigned a=((const u16 *)(p+26))[6], b=((const u16 *)(o+26))[6];
    if(!o[19] && o[15]<53 && (unsigned)o[25]!=LADDER[40] && alike(a,b)) {
        int warm=(a&31)>(a>>10);
        PAL[21]=warm?RGB(2,8,14):RGB(14,3,4);
        PAL[22]=warm?RGB(3,20,26):RGB(29,8,4);
        PAL[23]=warm?RGB(15,30,31):RGB(31,20,9);
    }

    /* The stance roots are not the soles. Follow both contacts even
       during a step, spin or lunge. Project onto the deck when airborne. */
    for(n=0;n<2;n++) {
        const int *f=n?o:p;
        unsigned slot=33+2*n;
        int x=(f[0]>>8)-dx, y=f[2], floor=137-dy;
        clear(slot);
        clear(slot+1);
        if(y>0) continue;
        int pose=(f[17]*3+f[18])*93+f[15];
        const s8 *feet=FEET+pose*4;
        if(y<0 || feet[0]==127) {
            if(y<-20) obj(slot,x-8,floor-4,0x4400,0,0x4344);
            else obj(slot,x-16,floor-4,0x4400,0x4000,0x4340);
        } else {
            for(unsigned j=0;j<2;j++,feet+=2) if(feet[0]!=127) {
                int cx=x+feet[0]*f[4];
                if(cx>=17 && cx<=222)
                    obj(slot+j,cx-9,floor+feet[1]-3,0x4400,0,0x4344);
            }
        }
        /* Warm edge light and a cool bounce on the shaded side.
           Hit flashes and alternate costumes keep their authored palette. */
        if(f[19]==0 && f[15]<53) {
            volatile u16 *base=PAL+n*16;
            for(int j=2;j<=8;j+=3) {
                u16 shade=base[j], light=base[j+2];
                if((shade>>10)<29) base[j]=shade+(2<<10);
                if((light&31)<29) base[j+2]=light+2;
            }
        }
    }

    /* The rear islands follow the fight midpoint at 1/8 speed. Anchored
       pennants, a crossing skiff and a flock of gulls sit on closer planes. */
    int pan=(((p[0]+o[0])>>9)-120)>>3;
    if(pan<-8) pan=-8;
    if(pan>8) pan=8;
    unsigned phase=(clock>>3)&3;
    obj(37,66-dx,69-dy,0x8000,0x8000,0x7000+950+phase*8);
    obj(38,158-dx,69-dy,0x8000,0x9000,0x7000+950+((phase+1)&3)*8);
    for(n=0;n<3;n++) {
        int x=(int)(((clock+512)>>2)&511)-32-19*(int)n;
        int y=36+(int)n*5+rise[((clock>>3)+2*n)&15];
        obj(39+n,x-dx-pan/2,y-dy,0x4000,0,0x7000+982+(((clock>>3)+n)&3)*2);
    }
    obj(42,(int)(((clock+208)>>3)&255)-16-dx-pan,
        80-dy+(int)((clock>>5)&1),0,0x4000,0x7000+990);
    /* Borrow reflection slots for the warning, keeping OAM cost flat. */
    if((p[2]<=0 && p[0]<44*256) || (o[2]<=0 && o[0]<44*256))
        obj(43,10-dx+rise[(clock>>2)&15],129-dy,0,0,0x7000+998);
    else obj(43,161-dx,92-dy,0x4000,0,0x7000+994+2*(phase&1));
    if((p[2]<=0 && p[0]>195*256) || (o[2]<=0 && o[0]>195*256))
        obj(44,222-dx-rise[(clock>>2)&15],129-dy,0,0x1000,0x7000+998);
    else obj(44,174-dx,98-dy,0x4000,0,0x7000+994+2*(1-(phase&1)));
    obj(45,-8-dx-pan,59-dy,0x4000,0xc000,0x7000+886);
    obj(46,184-dx-pan,59-dy,0x4000,0xc000,0x7000+918);
}
