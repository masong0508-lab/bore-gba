/* A transfer is a change of program, never a call into a suspended household.
   Both directions carry the existing eight-character travel code verbatim. */
typedef struct {
    unsigned signature, capacity, options;
    char code[9];
    /* Only the trip owns these bytes. Never copied to either story slot. */
    unsigned char passenger, tracks, flash, arrival, ending;
} SteelTransfer;
#define STEEL_TRANSFER ((volatile SteelTransfer *)0x0203ff00)
#define STEEL_RETURN 0x534c3931u
#define STEEL_FULL 1
#define STEEL_GUEST 2
#define STEEL_STAMP 4
#define STEEL_ERROR 8
#define STEEL_DIRECT 16
#define STEEL_MIX 32
static inline unsigned steelReward(unsigned cash,unsigned options){
    if(!(options&STEEL_STAMP)||cash>=63)return 0;
    return cash>60?63-cash:3;
}
