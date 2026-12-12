/* Source-linked EP9 entry, separate from the fixed December 9 BPS overlay.
 * Only the optional native-ep9 build enables this translation-unit bridge.
 */
#include "ep9_passport.h"
static Ep9Passport ep9Passport EWRAM_BSS;
extern void ep9NativeVisit(const unsigned char *resident,char *card,const unsigned short *frame);
void ep9NativeWait(void){ vsync(); }
unsigned short ep9NativeKeys(void){ return keyNow(); }
/* Keep a manual backup available even when the episode is not opened.
 * This menu only reads the owner's already validated travel card. */
static void ep9ReviewNative(void){
 Ep9CardInfo info;
 if(!ep9PassportPresent(&ep9Passport,sgPid)||!ep9CardRead(ep9Passport.code,&info))return;
 static const char*const stops[]={"APARTMENT","APARTMENT","JO'S CAFE","NEON STAGE","PIER PARK","DISPATCH","LAST TRAM"};
 static const char*const phases[]={"DAWN","NOON","DUSK","NIGHT"};
 char rows[8][36],*e;
 e=slCat(rows[0],"CODE  ");slCat(e,ep9Passport.code);
 e=slCat(rows[1],"DAY ");e=slNum(e,info.day);e=slCat(e,"  ");slCat(e,phases[info.phase]);
 e=slCat(rows[2],"RETURN  ");slCat(e,stops[info.stop]);
 e=slCat(rows[3],"WALLET  ");slNum(e,info.cash*10);
 e=slCat(rows[4],"JO ");e=slNum(e,info.bond);e=slCat(e,"/3  HOME ");e=slNum(e,info.flat);slCat(e,"/3");
 slCat(rows[5],info.pet?"REX HAS A HOME":"REX NOT HOMED");
 e=slCat(rows[6],"STAGE ");e=slNum(e,info.won[0]);e=slCat(e," FETCH ");e=slNum(e,info.won[1]);e=slCat(e," ROUTE ");slNum(e,info.won[2]);
 slCat(rows[7],info.end?"TRAM ENDING SEEN":"TRAM ENDING NOT SEEN");
 const char*items[9];for(int i=0;i<8;i++)items[i]=rows[i];items[8]="BACK";
 for(;;){int c=menu("SAVED TRAVEL CARD",items,9);if(c<0||c>=8)return;}
}
static void ep9OpenNative(void){
 if(!sgPid){ toast("PLAY A SAVED LIFE FIRST"); return; }
 char card[9]={0};
 int have=ep9PassportPresent(&ep9Passport,sgPid);
 if(have){
  static const char* const options[]={"CONTINUE LAST TRAM","START NEW TRIP","BACK","VIEW TRAVEL CARD"};
  int c;
  for(;;){c=menu("Bore 1.5 / THE LAST TRAM",options,4);if(c!=3)break;ep9ReviewNative();}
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
