/* Optional player-file chunk for the source-linked Last Tram edition.
 * No fixed battery address; the normal player-file writer owns allocation.
 * A passport belongs to the player file, not an appearance or an individual
 * family member. Unknown chunks are skipped by older retail readers.
 */
#ifndef BORE_EP9_PASSPORT_H
#define BORE_EP9_PASSPORT_H
enum { EP9_CARD_BYTES=8, EP9_CHUNK_BYTES=9 };
typedef struct { unsigned char owner; char code[9]; } Ep9Passport;
static inline int ep9Digit(unsigned char c){
 const char *a="23456789ABCDEFGHJKLMNPQRSTUVWXYZ";
 for(int i=0;i<32;i++)if((unsigned char)a[i]==c)return i;
 return -1;
}
static inline int ep9CardValid(const volatile char *code){
 unsigned check=9,v=0;
 for(int i=6;i>=0;i--){
  int d=ep9Digit((unsigned char)code[i]);
  if(d<0||(!i&&d>=28))return 0;
  check=check*13u+(unsigned)d;
 }
 if(ep9Digit((unsigned char)code[7])!=(int)(check&31))return 0;
 for(int i=0;i<7;i++)v=v*32u+(unsigned)(ep9Digit((unsigned char)code[i])&(i?31:3));
 return (v&31u)!=0;
}
static inline void ep9PassportReset(Ep9Passport *p,unsigned char owner){
 p->owner=owner;
 for(int i=0;i<9;i++)p->code[i]=0;
}
static inline int ep9PassportPresent(const Ep9Passport *p,unsigned char owner){
 return owner&&owner==p->owner&&ep9CardValid(p->code);
}
static inline int ep9PassportStore(Ep9Passport *p,unsigned char owner,const volatile char *code){
 if(!owner||!ep9CardValid(code))return 0;
 p->owner=owner;
 for(int i=0;i<8;i++)p->code[i]=code[i];
 p->code[8]=0;
 return 1;
}
static inline int ep9PassportChunk(Ep9Passport *p,const volatile unsigned char *bytes,int n,int apply){
 if(n!=EP9_CHUNK_BYTES||bytes[0]!=1||!ep9CardValid((const volatile char *)(bytes+1)))return 0;
 if(apply)return ep9PassportStore(p,p->owner,(const volatile char *)(bytes+1));
 return 1;
}
#endif
