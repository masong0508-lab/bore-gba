/* Original EP7 Firefly Flip boards, ported from the verified overlay.
 * Each move toggles a cell and its orthogonal neighbors. The 3x3 cross
 * transform is invertible, so remaining's popcount is the exact minimum. */
#ifndef BORE_GOTCHI_FIREFLY_H
#define BORE_GOTCHI_FIREFLY_H
#include <stdint.h>
static const uint16_t gf_open[5]={0x010,0x101,0x10a,0x185,0x133};
static inline unsigned gf_cross(int cell){
    unsigned b=1u<<cell;
    if(cell%3)b|=1u<<(cell-1);
    if(cell%3!=2)b|=1u<<(cell+1);
    if(cell>=3)b|=1u<<(cell-3);
    if(cell<6)b|=1u<<(cell+3);
    return b;
}
static inline unsigned gf_lights(unsigned remaining){
    unsigned lights=511;
    for(int i=0;i<9;i++)if(remaining&(1u<<i))lights^=gf_cross(i);
    return lights;
}
static inline int gf_min(unsigned remaining){
    int n=0;for(;remaining;remaining&=remaining-1)n++;return n;
}
static inline int gf_hint(unsigned remaining,int flips){
    if(gf_min(remaining)>flips)return -2;
    for(int i=0;i<9;i++)if(remaining&(1u<<i))return i;
    return -1;
}
#endif
