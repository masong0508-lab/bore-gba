/* EP9 guest battery. The launcher passes the host's already established chip
 * size (or zero). Never probe, migrate, recover the host journal, or commit
 * the low page from this guest. It runs with exclusive access to the chip. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define EWRAM_BSS __attribute__((section(".ewram"),aligned(4)))
#define IWRAM_THUMB __attribute__((section(".iwram"),long_call,noinline))
#define REG_VCOUNT (*(volatile u16*)0x04000006)
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wunused-function"
#include "../../source/save.h"
#pragma GCC diagnostic pop

extern u8 danny_ram[800];

/* slots.h layout 2. Don't touch the old migration area or either SRAM probe
 * byte. On flash stop below even the largest possible bkInit household bank
 * (households.h) and scratch sector. Use whole aligned sectors so an erase
 * can NEVER require temporarily displacing someone else's data. */
enum { FIRST=8, BASE=8192, SLOT=2048, HDR=32, DATA=47, SIZE=800, END=DATA+SIZE+1 };
static u32 limit(void){
    return svSize==131072 ? 42 : svSize==65536 ? 18 : svSize==32768 ? 12 : 0;
}
static u32 span(void){ return svType==SV_FLASH ? 2 : 1; }
static u32 offset(u32 s){ return BASE+s*SLOT; }
/* Slot bytes always live on the chip. No need to map the host's 4 KiB
 * svLow shadow in the guest's working RAM. */
static volatile u8 *window(u32 addr){
    svBankTo((int)(addr>>16));
    return SVB+(addr&65535);
}
static int erased(volatile const u8 *p,u32 n){
    /* svEraseAll clears SRAM to 00. Flash sectors must be entirely FF.
       Keep the same padding when overwriting a validated SRAM record. */
    u8 fill=svType==SV_SRAM && !p[0]?0:255;
    for(u32 i=0;i<n;i++) if(p[i]!=fill) return 0;
    return 1;
}

/* An ordinary SV v1 record containing one skippable 'D' chunk. Check both
 * the native Fletcher sum and a CRC of the snapshot. Reconstruct the full
 * record on read, including its physical slot, generation and reserved bytes,
 * so a renamed, moved, partial or foreign record is never reused. */
static u8 image[END] EWRAM_BSS;
static void put32(int i,u32 n){
    for(int k=0;k<4;k++){ image[i+k]=(u8)n; n>>=8; }
}
static void encode(u32 slot,u32 generation,volatile const u8 *data){
    for(int i=0;i<DATA;i++) image[i]=0;
    image[0]='S'; image[1]='V'; image[2]=1; image[4]=(u8)span();
    image[6]=(u8)(END-HDR); image[7]=(END-HDR)>>8;
    image[12]=(u8)generation; image[13]=(u8)(generation>>8);
    for(int i=0;i<10;i++) image[16+i]="DANNY A   "[i];
    if(!(generation&1)) image[22]='B';
    image[32]='D'; image[33]=(u8)(END-HDR-4); image[34]=(END-HDR-4)>>8;
    image[35]='D'; image[36]='S'; image[37]=1; image[38]=(u8)slot;
    put32(39,generation);
    u32 crc=~0u;
    for(int i=0;i<SIZE;i++){
        u8 v=data[i]; image[DATA+i]=v; crc^=v;
        for(int b=0;b<8;b++) crc=(crc>>1)^((0u-(crc&1u))&0xedb88320u);
    }
    put32(43,~crc);
    image[END-1]=0;
    u32 a=0,b=0;
    for(int i=HDR;i<END;i++){
        a+=image[i]; if(a>=255) a-=255;
        b+=a; if(b>=255) b-=255;
    }
    image[8]=(u8)a; image[9]=(u8)b;
    u8 sum=0x5b;
    for(int i=0;i<31;i++) sum+=image[i];
    image[31]=sum;
}
static int matches(volatile const u8 *p){
    for(int i=0;i<END;i++) if(p[i]!=image[i]) return 0;
    return erased(p+END,span()*SLOT-END);
}
static u32 owned(u32 slot,volatile const u8 *p){
    if(p[0]!='S'||p[1]!='V'||p[32]!='D'||p[35]!='D'||p[36]!='S') return 0;
    u32 gen=0;
    for(int i=42;i>=39;i--) gen=(gen<<8)|p[i];
    encode(slot,gen,p+DATA);
    return matches(p) ? gen : 0;
}

typedef struct { u32 latest, next, generation; } Pair;
static Pair current EWRAM_BSS;

/* Walk preceding heads even when rechecking just the two selected records.
 * Treat plausible spans as occupied even with no checksum or no final magic.
 * A blank-looking sector can be the continuation of an earlier save. */
static void scan(Pair *f,int recheck){
    f->latest=f->next=f->generation=0;
    if(!limit()||svChip(4808)!='L'||svChip(4809)!='Y'||svChip(4810)!=2) return;
    if(svType==SV_SRAM && (svChip(SV_BK)!='S'||svChip(SV_BK+1)!='K')) return;
    u32 active=svChip(4994);
    if(svChip(4992)!='S'||svChip(4993)!='D'||svChip(4995)!=(u8)(0x5d+active)) active=255;
    u32 blank=0,second=0,width=span(),covered=0;
    for(u32 s=0;s<limit();s++){
        volatile u8 *p=window(offset(s));
        if(s>=FIRST && s>=covered && (width==1||!(s&1)) && active-s>=width &&
           (!recheck||s==current.latest||s==current.next)){
            u32 gen=owned(s,p);
            if(gen){
                if(f->next){ f->next=0; return; } /* ambiguous third record */
                if(!f->latest||(int)(gen-f->generation)>0){
                    f->next=f->latest; f->latest=s; f->generation=gen;
                } else f->next=s;
            } else if(erased(p,width*SLOT)){
                second=blank; blank=s;
            }
        }
        if(p[0]=='S'||p[1]=='V'||(p[2]==1&&p[3]<=5)){
            /* A damaged claim may overlap a real head. Check every slot,
             * then protect the union of both spans, never skip ahead. */
            u32 after=s+p[4];
            if(after>covered) covered=after;
        }
    }
    if(!f->next) f->next=blank;
    if(!f->latest) f->latest=second;
}

void danny_load(unsigned bytes){
    for(int i=0;i<SIZE;i++) danny_ram[i]=255;
    current.latest=current.next=current.generation=0;
    svSize=bytes;
    if(!limit()) return; /* session only, no chip access */
    svType=bytes==32768 ? SV_SRAM : SV_FLASH;
    svErr=0; svBank=-1;
    scan(&current,0);
    if(current.generation){
        volatile u8 *p=window(offset(current.latest)+DATA);
        for(int i=0;i<SIZE;i++) danny_ram[i]=p[i];
    }
    svBankTo(0);
}
int danny_available(void){ return current.latest && current.next; }

static int program(u32 addr,u8 value){
    if(addr<offset(FIRST) || addr>=offset(limit())) return 0;
    if(!svWr(addr,value)) return 0;
    /* save.h already settles 5F. Match EP9's additional 00 guard before
     * the next chip operation, including the final verification read. */
    if(svType==SV_FLASH&&!value)
        for(int i=0;i<128;i++) (void)svChip(addr);
    return 1;
}

static int commit(void){
    Pair check;
    scan(&check,1);
    if(check.latest!=current.latest||check.next!=current.next||
       check.generation!=current.generation) return 0;
    if(current.generation){
        volatile u8 *p=window(offset(current.latest)+DATA);
        int i=0;
        while(i<SIZE&&p[i]==danny_ram[i]) i++;
        if(i==SIZE) return 1; /* no wear for an identical autosave */
    }
    u32 s=current.next, addr=offset(s), gen=current.generation+1;
    if(!gen) gen=1;
    encode(s,gen,danny_ram);
    volatile u8 *p=window(addr);
    if(svType==SV_FLASH){
        if(!erased(p,SV_SEC) && (!svEraseSec(addr)||!erased(p,SV_SEC))) return 0;
    } else if(!program(addr,255)||!program(addr+1,255)) return 0;
    /* Span before version. Otherwise a cut while byte 4 is still FF could
     * make this partial header appear to cover the other, intact record. */
    for(int i=4;i<END;i++) if(!program(addr+i,image[i])) return 0;
    if(!program(addr+2,image[2])||!program(addr+3,image[3])) return 0;
    if(!program(addr,'S')||!program(addr+1,'V')||svErr||!matches(p)) return 0;
    current.next=current.latest; current.latest=s; current.generation=gen;
    return 1;
}
int danny_store(void){
    if(!danny_available()) return 0;
    int ok=commit();
    svBankTo(0);
    if(!ok) current.next=0;
    return ok;
}
