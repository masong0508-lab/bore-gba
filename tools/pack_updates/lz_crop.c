/* Compress occupied 4bpp OBJ tile runs into one independent BIOS stream per pose. */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
enum { FRAME = 4096, TILE = 32, SLOTS = 4096 };
typedef struct { uint16_t count, value; } Token;

static int encode(const uint8_t *src, int n, uint8_t *dst) {
    int link[FRAME], head[SLOTS] = {0};
    int cost[FRAME+1];
    Token last[FRAME+1], stack[FRAME];
    cost[0]=0;
    for(int i=1;i<=n;i++) cost[i]=1<<24;
    /* One bit per flag. Minimizing total bits also minimizes whole
       bytes when the last flag byte and the stream receive padding. */
    for(int i=0;i<n;i++) {
        if(cost[i]+9<cost[i+1]) {
            cost[i+1]=cost[i]+9;
            last[i+1]=(Token){1,src[i]};
        }
        if(i+3>n) continue;
        int h=((src[i]*257+src[i+1])*257+src[i+2])&(SLOTS-1);
        int cap=n-i<18?n-i:18, prev=head[h]-1, best=2;
        link[i]=prev;
        head[h]=i+1;
        for(int j=prev;j>=0 && best<cap;j=link[j]) {
            /* Distance one would read a halfword before it commits. */
            if(i-j<2 || src[i+best]!=src[j+best]) continue;
            int k=0;
            while(k<cap && src[i+k]==src[j+k]) k++;
            for(int len=best+1;len<=k;len++) {
                if(cost[i]+17<cost[i+len]) {
                    cost[i+len]=cost[i]+17;
                    last[i+len]=(Token){len,i-j-1};
                }
            }
            if(k>best) best=k;
        }
    }
    int count=0;
    for(int i=n;i;i-=last[i].count) stack[count++]=last[i];
    dst[0]=0x10; dst[1]=n; dst[2]=n>>8; dst[3]=0;
    int pos=4;
    while(count) {
        int flags=pos++;
        dst[flags]=0;
        for(int bit=128;bit && count;bit>>=1) {
            Token t=stack[--count];
            if(t.count>1) {
                dst[flags]|=bit;
                dst[pos++]=((t.count-3)<<4)|(t.value>>8);
            }
            dst[pos++]=t.value;
        }
    }
    assert(pos==4+(cost[n]+7)/8);
    while(pos%4) dst[pos++]=0;
    return pos;
}

int main(void) {
    uint8_t input[FRAME], packed[FRAME], output[FRAME*2], empty[TILE]={0};
    size_t count;
    while((count=fread(input,1,FRAME,stdin))) {
        if(count!=FRAME) return 1;
        uint8_t runs[FRAME/TILE]={0};
        int n=0, bytes=0;
        for(int tile=0;tile<FRAME/TILE;) {
            if(!memcmp(input+tile*TILE,empty,TILE)){tile++;continue;}
            int start=tile;
            do {tile++;} while(tile<FRAME/TILE && memcmp(input+tile*TILE,empty,TILE));
            int size=(tile-start)*TILE;
            runs[2*n]=start;
            runs[2*n+1]=tile;
            n++;
            memcpy(packed+bytes,input+start*TILE,size);
            bytes+=size;
        }
        if(!bytes) return 3;
        int len=encode(packed,bytes,output+4);
        output[0]=len; output[1]=len>>8; output[2]=n; output[3]=0;
        if(fwrite(output,1,len+4,stdout)!=(size_t)(len+4)) return 2;
        int padded=(2*n+3)&~3;
        if(fwrite(runs,1,padded,stdout)!=(size_t)padded) return 2;
    }
    return ferror(stdin)!=0;
}
