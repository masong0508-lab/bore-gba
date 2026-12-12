/* Optional player chunk validation, owner isolation, and exact code format. */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "../source/ep9_passport.h"

static void encode(unsigned bits,unsigned stop,char code[9]){
 const char *a="23456789ABCDEFGHJKLMNPQRSTUVWXYZ";
 unsigned check=9;
 for(int i=6;i>=0;i--){
  unsigned d=bits&31;
  if(!i)d|=stop<<2;
  code[i]=a[d];check=check*13+d;bits>>=5;
 }
 code[7]=a[check&31];code[8]=0;
}
int main(void){
 Ep9Passport p={0};
 assert(!ep9PassportPresent(&p,1));
 ep9PassportReset(&p,12);
 assert(ep9CardValid("22222S3Y"));
 assert(ep9PassportStore(&p,12,"22222S3Y"));
 assert(ep9PassportPresent(&p,12)&&!ep9PassportPresent(&p,13));
 unsigned state=0x9c441129,cases=0,typos=0;
 for(int i=0;i<1024;i++){
  state=state*1664525u+1013904223u;
  unsigned bits=state|1;
  for(unsigned stop=0;stop<7;stop++){
   char card[9];encode(bits,stop,card);
   Ep9CardInfo info={0};assert(ep9CardRead(card,&info));
   assert(info.stop==stop&&info.day==(bits&31)&&info.phase==((bits>>5)&3)&&info.cash==((bits>>7)&63));
   assert(info.bond==((bits>>13)&3)&&info.pet==((bits>>15)&1)&&info.flat==((bits>>16)&3)&&info.end==((bits>>27)&1));
   for(int k=0;k<3;k++)assert(info.won[k]==((bits>>(21+2*k))&3));
   unsigned char chunk[9]={1};memcpy(chunk+1,card,8);
   Ep9Passport before=p;
   assert(ep9PassportChunk(&p,chunk,9,0));
   assert(!memcmp(&p,&before,sizeof p));
   assert(ep9PassportChunk(&p,chunk,9,1));
   assert(ep9PassportPresent(&p,12)&&!strcmp(p.code,card));
   before=p;
   for(int k=0;k<9;k++){
    unsigned char old=chunk[k];
    if(!k)chunk[k]=2;
    else {
     const char *a="23456789ABCDEFGHJKLMNPQRSTUVWXYZ";
     chunk[k]=(unsigned char)a[(ep9Digit(old)+1)&31];
    }
    if(k){Ep9CardInfo beforeInfo=info;assert(!ep9CardRead((const char*)chunk+1,&info)&&!memcmp(&beforeInfo,&info,sizeof info));}
    assert(!ep9PassportChunk(&p,chunk,9,0));
    assert(!ep9PassportChunk(&p,chunk,9,1));
    assert(!memcmp(&p,&before,sizeof p));
    chunk[k]=old;typos++;
   }
   assert(!ep9PassportChunk(&p,chunk,8,1));
   assert(!ep9PassportChunk(&p,chunk,10,1));
   assert(!memcmp(&p,&before,sizeof p));
   cases++;
  }
 }
 char invalid[9];encode(1,7,invalid);assert(!ep9CardValid(invalid));
 encode(0,1,invalid);assert(!ep9CardValid(invalid));
 ep9PassportReset(&p,13);assert(!ep9PassportPresent(&p,13)&&!ep9PassportPresent(&p,12));
 assert(ep9PassportStore(&p,13,"22222S3Y"));
 assert(ep9PassportPresent(&p,13)&&!ep9PassportPresent(&p,12));
 ep9PassportReset(&p,0);assert(!ep9PassportStore(&p,0,"22222S3Y"));
 printf("%u player-file card chunks, %u corrupt chunk cases, legacy codes and owner isolation passed\n",cases,typos);
 return 0;
}
