"""Test the guest store with BORE's actual slot scanner and flash driver.

Replace the physical save bus with a byte-wide chip, including bank commands,
program latency, and power loss. No game ROM or personal save is needed.
"""

import os
import re
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "source"


def fixture():
    guest = (HERE / "danny_store.c").read_text()
    save = (SOURCE / "save.h").read_text()
    slots = (SOURCE / "slots.h").read_text()
    # Host reads via svPtr see the currently selected window. Turn individual
    # command bytes and busy reads in the native driver into bus operations.
    save = re.sub(
        r"^#define SVB .*", "#define SVB (chip + bank*65536)", save, flags=re.MULTILINE
    )
    save = re.sub(r"SVB\[([^\]]+)\]\s*=(?!=)\s*([^;]+);", r"write_bus(\1,\2);", save)
    save = re.sub(r"SVB\[([^\]]+)\]", r"read_bus(\1)", save)
    guest = guest.replace('#include "../../source/save.h"', save)
    guest = re.sub(r"#define IWRAM_THUMB .*", "#define IWRAM_THUMB", guest)

    def extract(begin, end):
        return slots[slots.index(begin) : slots.index(end, slots.index(begin))]

    scanner = "\n".join(
        (
            "typedef signed char s8;",
            extract("#define SLOT_BASE ", "#define SLOT_DIR "),
            extract("enum { SLK_ROOM", "static u8 sgPid"),
            extract("#define SLO(s)", "static void slInitN"),
            extract("static int slSumOf", "// ---------- chunks: ROOM"),
            extract("typedef struct { u8 ok,kind", "static void slOpen"),
            extract("static int slInfo(", "static int slActive"),
        )
    )
    return f"{BUS}\n{guest}\n{scanner}\n{TESTS}"


BUS = r"""
#include <assert.h>
#include <setjmp.h>
#include <string.h>
#include <stdio.h>

static unsigned char chip[131072], initial[131072], old[800], danny_ram[800];
static unsigned capacity, bank, cmd, phase, accesses, changes, cut, fail, busy, status;
static jmp_buf restart;
static unsigned read_bus(unsigned a) {
    accesses++;
    assert(a < 65536 && a+65536*bank < capacity);
    if (busy) { busy--; return status; }
    return chip[a+65536*bank];
}
static void changed(void) {
    changes++;
    if (cut && changes == cut) longjmp(restart, 1);
}
static void write_bus(unsigned a, unsigned v) {
    accesses++;
    unsigned p = a+bank*65536;
    assert(a < 65536 && p < capacity);
    if (capacity == 32768) { chip[p] = v; changed(); return; }
    if (cmd == 0xa0) {
        assert(!busy && (v & chip[p]) == v);
        cmd = 0;
        if (!fail) chip[p] &= v;
        busy = 108; status = v == 0 ? 0 : 0x5f;
        changed(); return;
    }
    if (cmd == 0xb0) {
        assert(!a && capacity == 131072 && v <= 1);
        bank = v; cmd = 0; return;
    }
    if (v == 0xf0 && a == 0x5555) { busy = phase = cmd = 0; return; }
    assert(!busy);
    if (!phase) { assert(a == 0x5555 && v == 0xaa); phase++; return; }
    if (phase == 1) { assert(a == 0x2aaa && v == 0x55); phase++; return; }
    phase = 0;
    if (cmd == 0x80) {
        assert(!(p & 4095) && v == 0x30);
        memset(chip+p, 255, 4096);
        cmd = 0; changed(); return;
    }
    assert(a == 0x5555 && (v == 0xa0 || v == 0x80 || v == 0xb0));
    cmd = v;
}
"""

TESTS = r"""
static void fresh(unsigned bytes) {
    capacity = bytes;
    bank = capacity == 131072;
    accesses = cmd = phase = cut = changes = busy = fail = 0;
    slN = bytes == 131072 ? 42 : bytes == 65536 ? 18 : 12;
    memset(chip, 0xff, sizeof(chip));
    memcpy(chip+4808, "LY\2", 3);
    if (bytes == 32768) memcpy(chip+4880, "SK", 2);
    memset(chip, 0xc2, 4096);
}
static void values(int k) {
    for (int i=0; i<800; ++i) danny_ram[i] = i*17+k;
}
static void roundtrip(unsigned bytes) {
    fresh(bytes);
    unsigned end = SLO(slN), unit = bytes == 32768 ? 2048 : 4096;
    memcpy(initial, chip, sizeof(chip));
    danny_load(bytes);
    assert(danny_available() && !changes && !bank);
    for (int i=0; i<800; ++i) assert(danny_ram[i]==255);
    for (int k=1; k<=3; k++) {
        values(k);
        memcpy(old, danny_ram, 800);
        assert(danny_store() && !bank);
        unsigned writes=changes;
        assert(danny_store() && changes==writes);
        memset(danny_ram, 0, 800);
        danny_load(bytes);
        assert(!memcmp(old,danny_ram,800) && !bank && danny_available());
    }
    assert(!memcmp(chip,initial,end-2*unit));
    assert(!memcmp(chip+end,initial+end,sizeof(chip)-end));
    slScan();
    for (int i=slN-2*unit/SLOT_SZ; i<slN; i++) {
        int o=slOwner[i];
        assert(o>=0 && slGood[o] && slI[o].span == unit/SLOT_SZ);
        assert(!strncmp(slI[o].name,"DANNY ",6));
    }
    /* A silent data flip must recover the previous copy, including FF/00
       substitutions which Fletcher alone cannot distinguish. */
    assert(chip[end-unit+47+60]==255);
    chip[end-unit+47+60]=0;
    slScan(); assert(slGood[slN-unit/SLOT_SZ]);
    values(2); memcpy(old,danny_ram,800);
    danny_load(bytes);
    assert(!memcmp(danny_ram,old,800));
}
static void foreign(unsigned bytes) {
    fresh(bytes);
    unsigned end=SLO(slN), unit=bytes==32768 ? 2048 : 4096;
    int s=slN-2*unit/SLOT_SZ-1;
    memset(chip+SLOT_BASE,0x44,SLO(s)-SLOT_BASE);
    /* A valid house owns the entire blank final span even when its body
       checksum is bad. A torn header with the same span is also protected. */
    u8 *p=chip+SLO(s);
    memset(p,0,SLOT_HDR);
    p[0]='S'; p[1]='V'; p[2]=1; p[3]=SLK_HOUSE; p[4]=slN-s; p[8]=1;
    p[31]=0x5b; for(int i=0;i<31;i++)p[31]+=p[i];
    slScan(); assert(slOwner[slN-1]==s && !slGood[s]);
    for(int i=0; i<3; ++i) {
        if(i==1)p[0]=p[1]=255;
        if(i==2){memset(p,0x44,SLOT_SZ); chip[end-1]=1;}
        danny_load(bytes); values(5);
        assert(!danny_available() && !danny_store() && !changes);
    }
    /* An invalid stale span immediately before a real head may overlap
       that head. Never skip the real head and allocate inside its tail. */
    fresh(bytes);
    memset(chip+SLOT_BASE,0x44,SLO(s)-SLOT_BASE);
    u8 *stale=chip+SLO(s-1);
    stale[0]=stale[1]=0; stale[2]=1; stale[3]=3; stale[4]=2;
    memset(p,0,SLOT_HDR);
    p[0]='S'; p[1]='V'; p[2]=1; p[3]=SLK_TOWN; p[4]=slN-s;
    p[31]=0x5b; for(int i=0;i<31;i++)p[31]+=p[i];
    slScan(); assert(slOwner[slN-1]==s && slGood[s]);
    danny_load(bytes); values(6);
    assert(!danny_available() && !danny_store() && !changes);
    fresh(bytes);
    danny_load(bytes);
    chip[end-1]=0x81;
    values(2);
    assert(!danny_store() && !changes);
    fresh(bytes);
    chip[4810]=1;
    danny_load(bytes); values(4);
    assert(!danny_available() && !danny_store() && !changes);
}
static void isolation(unsigned bytes) {
    fresh(bytes);
    unsigned end=SLO(slN), unit=bytes==32768 ? 2048 : 4096;
    /* Even a stale active pointer protects its sector. Deleted-but-not-
       erased bytes protect another sector. The last two safe sectors may
       still be used without moving either of those protected ones. */
    chip[4992]='S'; chip[4993]='D'; chip[4994]=slN-1; chip[4995]=0x5d+slN-1;
    chip[end-2*unit]=chip[end-2*unit+1]=0;
    memcpy(initial,chip,sizeof(chip));
    danny_load(bytes); assert(danny_available());
    values(1); assert(danny_store());
    values(2); assert(danny_store());
    memset(danny_ram,255,800); assert(danny_store()); /* clear both campaigns */
    values(3); danny_load(bytes);
    for(int i=0;i<800;i++) assert(danny_ram[i]==255);
    assert(!memcmp(chip,initial,end-4*unit));
    assert(!memcmp(chip+end-2*unit,initial+end-2*unit,sizeof(chip)-end+2*unit));
    /* New foreign bytes in a previously verified record's padding block
       the next erase. The verified snapshot remains readable. */
    chip[end-3*unit-1]=0;
    memcpy(initial,chip,sizeof(chip));
    values(4); assert(!danny_store());
    assert(!memcmp(chip,initial,sizeof(chip)));
    danny_load(bytes);
    for(int i=0;i<800;i++) assert(danny_ram[i]==255);
    /* BORE clears SRAM to zero. A non-uniform slot is still off limits.
       Flash clears to FF, so zero-filled flash must never be reclaimed. */
    fresh(bytes); memset(chip+SLO(8),0,end-SLO(8));
    chip[end-1]=1;
    danny_load(bytes); values(3);
    if(bytes==32768){
        assert(danny_available() && danny_store());
        assert(chip[end-1]==1 && !chip[end-unit]);
        values(4); assert(danny_store());
        memcpy(old,danny_ram,800);
        danny_load(bytes);
        assert(danny_available() && !memcmp(old,danny_ram,800));
        chip[end-2*unit-1]=1; /* one nonzero byte in SRAM padding */
        values(5); assert(!danny_store());
    }else assert(!danny_available() && !danny_store() && !changes);
}
static void power(unsigned bytes,int k) {
    fresh(bytes);
    danny_load(bytes);
    values(1); assert(danny_store());
    values(2); assert(danny_store());
    if(k==4){ values(3); assert(danny_store()); }
    memcpy(old,danny_ram,800);
    memcpy(initial,chip,sizeof(chip));
    unsigned end=SLO(slN), unit=bytes==32768 ? 2048 : 4096;
    unsigned target=end-(k==3?unit:2*unit);
    changes=0; values(k); assert(danny_store());
    unsigned total=changes;
    assert(total>800);
    for (unsigned i=1;i<total;i++) {
        memcpy(chip,initial,sizeof(chip));
        changes=cmd=phase=busy=0;
        danny_load(bytes); values(k);
        cut=i;
        if(!setjmp(restart)){danny_store(); assert(!"missing power cut");}
        cut=busy=0;
        assert(!memcmp(chip,initial,target));
        assert(!memcmp(chip+target+unit,initial+target+unit,sizeof(chip)-target-unit));
        danny_load(bytes);
        if(memcmp(danny_ram,old,800))
            fprintf(stderr,"lost save with %u byte chip, save %d, cut at %u\n",bytes,k,i);
        assert(!memcmp(danny_ram,old,800));
    }
    if (bytes>32768) {
        memcpy(chip,initial,sizeof(chip));
        danny_load(bytes); values(4); fail=1;
        assert(!danny_store() && !bank);
        fail=0; danny_load(bytes);
        assert(!memcmp(danny_ram,old,800));
    }
}
int main(void) {
    fresh(32768);
    danny_load(0); assert(!danny_available() && !danny_store() && !accesses);
    danny_load(32769); assert(!danny_available() && !danny_store() && !accesses);
    for(unsigned n=32768; n<=131072; n*=2) {
        roundtrip(n); foreign(n); isolation(n); power(n,3); power(n,4);
    }
    puts("Danny guest saves passed on SRAM, FLASH and FLASH1M.");
}
"""


def test_guest():
    with tempfile.TemporaryDirectory() as d:
        binary = Path(d) / "store"
        subprocess.run(
            [
                os.environ.get("CC", "cc"),
                "-std=c11",
                "-O2",
                "-x",
                "c",
                "-",
                "-o",
                binary,
            ],
            input=fixture(),
            text=True,
            check=True,
        )
        subprocess.run([binary], check=True)


if __name__ == "__main__":
    test_guest()
