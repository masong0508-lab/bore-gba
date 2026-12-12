/* Source-linked EP9 entry, separate from the fixed December 9 BPS overlay.
 * Only the optional native-ep9 build enables this translation-unit bridge.
 */
#include "ep9_passport.h"
static Ep9Passport ep9Passport EWRAM_BSS;
extern void ep9NativeVisit(const unsigned char *resident,char *card,const unsigned short *frame);
void ep9NativeWait(void){ vsync(); }
unsigned short ep9NativeKeys(void){ return keyNow(); }
static void ep9OpenNative(void){
 if(!sgPid){ toast("PLAY A SAVED LIFE FIRST"); return; }
 char card[9]={0};
 int have=ep9PassportPresent(&ep9Passport,sgPid);
 if(have){
  static const char* const options[]={"CONTINUE LAST TRAM","START NEW TRIP","BACK"};
  int c=menu("BORE EP9 / LAST TRAM",options,3);
  if(c<0||c==2)return;
  if(c==0)for(int i=0;i<9;i++)card[i]=ep9Passport.code[i];
  else {
   static const char* const confirm[]={"KEEP OLD TRIP","START OVER"};
   if(menu("REPLACE SAVED TRIP?",confirm,2)!=1)return;
  }
 }
 unsigned char owner=sgPid;
 keyFlush();
 ep9NativeVisit(look,card,fb);
 keyFlush();
 if(owner!=sgPid)return;
 if(ep9CardValid(card)){
  int changed=!have;
  for(int i=0;i<8;i++)if(card[i]!=ep9Passport.code[i])changed=1;
  if(changed&&ep9PassportStore(&ep9Passport,owner,card)){
   sgDirty=1;
   toast("TRAVEL CARD READY  SAVE GAME");
  }
 }
 liveInvalidate(); camSnap=1;
}
