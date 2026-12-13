#include "link.h"
#include "gba.h"
#include "hd_canvas.h"

unsigned char danny_ram[800] __attribute__((section(".ewram")));
extern void danny_load(unsigned capacity);
extern int danny_available(void);
extern int danny_store(void);
extern int main(void);
extern unsigned __source[],__ram[],__loaded[],__zero_end[],__work[],__work_end[];
static int write_failed;

void *memcpy(void *to,const void *from,unsigned n){
    unsigned char *a=to;
    const unsigned char *b=from;
    if(!(((unsigned)a|(unsigned)b)&3u)){
        while(n>=4){
            *(unsigned *)a=*(const unsigned *)b;
            a+=4;b+=4;n-=4;
        }
    }
    while(n--)*a++=*b++;
    return to;
}
void *memset(void *to,int value,unsigned n){
    unsigned char *a=to;
    while(n&&((unsigned)a&3u)){*a++=value;n--;}
    unsigned word=(value&255u)*0x01010101u;
    while(n>=4){*(unsigned *)a=word;a+=4;n-=4;}
    while(n--)*a++=value;
    return to;
}
unsigned strlen(const char *s){
    const char *p=s;
    while(*p)p++;
    return p-s;
}

__asm__(".section .board,\"ax\"\n.thumb\n.balign 4\n"
        ".ascii \"DSB1\"\n.word 0x09113009\n"
        "ldr r3,=danny_join\n bx r3\n .ltorg\n.text\n");

static void stop_host(void){
    REG_IME=0;REG_IE=0;
    REG_DISPCNT=DCNT_BLANK;
    for(unsigned i=0;i<4;i++){
        R16(0x040000ba+i*12)=0;
        R16(0x04000102+i*4)=0;
    }
    /* Clear display, sound and timers. Keep WRAM (includes our stack and ticket). */
    __asm__ volatile("movs r0,#252\nswi 1" ::: "r0","r1","r2","r3","memory");
    REG_IME=0;REG_IE=0;
    /* Match BORE and the full intro, even when skipping it. Flash needs
       eight wait states, including the initial directory scan. */
    R16(0x04000204)=0x4317;
}

void danny_checkpoint(void){
    unsigned ime=REG_IME;
    REG_IME=0;
    if(danny_available())write_failed=!danny_store();
    REG_IME=ime;
}
int danny_full_intro(void){return STEEL_TRANSFER->options&STEEL_FULL;}
int danny_direct(void){return STEEL_TRANSFER->options&STEEL_DIRECT;}
void danny_stamp(void){STEEL_TRANSFER->options|=STEEL_STAMP;}
void danny_footer(unsigned char *p){
    const char *msg=write_failed?"SAVE ERROR":danny_available()?"BORE SAVE":"SESSION ONLY";
    hd_text(p,224-hd_text_width(msg,1,0),26,msg,write_failed?HD_RED:HD_PAPER,1,0);
    if(STEEL_TRANSFER->options&STEEL_STAMP){
        hd_rect(p,152,47,80,13,HD_INK);
        hd_text(p,157,50,"TICKET STAMPED",HD_LAMP,1,0);
    }
}

__attribute__((noreturn)) void danny_return(void){
    stop_host();
    if(write_failed)STEEL_TRANSFER->options|=STEEL_ERROR;
    STEEL_TRANSFER->signature=STEEL_RETURN;
    while((~REG_KEYINPUT)&1023){}
    ((void (*)(void))0x09b60049u)();
    __builtin_unreachable();
}

/* Set a fresh system stack before clearing BORE's IWRAM globals. The
   loader itself has no writable state until the copies are complete. */
__attribute__((used,noreturn)) void danny_boot(void){
    unsigned *d=__ram,*s=__source;
    while(d<__loaded)*d++=*s++;
    while(d<__zero_end)*d++=0;
    for(d=__work;d<__work_end;)*d++=0;
    danny_load((STEEL_TRANSFER->options&STEEL_GUEST)?0:STEEL_TRANSFER->capacity);
    while((~REG_KEYINPUT)&1023){}
    main();
    danny_return();
}
__attribute__((noreturn)) void danny_join(unsigned capacity,unsigned options,const char *code){
    stop_host();
    STEEL_TRANSFER->signature=0;
    STEEL_TRANSFER->capacity=capacity;
    STEEL_TRANSFER->options=options;
    /* Read the same wardrobe fields as EP9 restore. Discard the three
       route bits, keep all 32 original progress bits in order. */
    const char *alphabet="23456789ABCDEFGHJKLMNPQRSTUVWXYZ";
    unsigned value=0;
    for(int i=0;i<9;i++){
        STEEL_TRANSFER->code[i]=code[i];
        if(i<7){
            unsigned digit=0;
            while(digit<32&&alphabet[digit]!=code[i])digit++;
            value=(value<<5)|(digit&31);
        }
    }
    STEEL_TRANSFER->passenger=(value>>28)|(((value>>18)&7)<<4)|(((value>>15)&1)<<7);
    STEEL_TRANSFER->arrival=(options&STEEL_DIRECT)?90:0;
    STEEL_TRANSFER->tracks=STEEL_TRANSFER->flash=STEEL_TRANSFER->ending=0;
    __asm__ volatile("ldr r3,=0x03007e00\nmov sp,r3\nbl danny_boot\n.ltorg\n" :::"r3","memory");
    __builtin_unreachable();
}
