/* Native EP5 uses the already allocated framebuffer and the active Bore.
 * The surrounding Story menu owns pack availability and save policy. */
#include "night_record.h"
static NightRecord nightRecord EWRAM_BSS;
extern void nightNativeVisit(NightProgress *progress);
unsigned short *nightNativeFrame(void){ return fb; }
const unsigned char *nightNativeLook(void){ return look; }
void nightNativeShow(void){ uiPresent(); }
void nightNativeSound(int effect){ sfxPlay(effect); }
/* Inspect the current player's actual records without entering a shift.
 * Remaining wages are derived from existing milestones, never awarded here. */
static void nightReviewNative(const NightProgress*p){
 static const char*const zones[]={"DOCKS","DEPOT","VAULT","TOWER","ANNEX"};
 int zone=0,dirty=1;unsigned short prev=keyNow();
 for(;;){
  unsigned short k=keyNow(),pr=k&~prev;prev=k;
  if(pr&(K_B|K_START))return;
  if(pr&(K_A|K_RIGHT|K_R)){zone=(zone+1)%5;dirty=1;}
  else if(pr&(K_LEFT|K_L)){zone=(zone+4)%5;dirty=1;}
  if(!dirty){vsync();continue;}dirty=0;
  int clears=0,gold=0,clean=0;
  for(int i=0;i<NIGHT_BAYS;i++){clears+=p->best[i]!=0;gold+=(p->gold>>i)&1u;clean+=(p->clean>>i)&1u;}
  char row[40],*e=slCat(row,"CLEARS ");e=slNum(e,clears);e=slCat(e,"/30 G");e=slNum(e,gold);e=slCat(e," C");slNum(e,clean);
  box(3,1,234,157);text(12,8,"Doin' BorverTime / BAY RECORDS",GOLD,1);text(12,22,row,WHITE,1);
  e=slCat(row,zones[zone]);e=slCat(e,"  ");e=slNum(e,zone+1);slCat(e,"/5");text(12,36,row,GOLD,1);
  text(12,49,"BAY",DIMC,1);text(83,49,"PUSHES",DIMC,1);text(153,49,"MEDAL",DIMC,1);
  for(int j=0;j<6;j++){
   int i=zone*6+j,y=62+j*10;unsigned bit=1u<<i;
   slNum(row,i+1);text(12,y,row,WHITE,1);
   if(p->best[i])slNum(row,p->best[i]);else slCat(row,"--");
   text(83,y,row,WHITE,1);
   text(153,y,(p->clean&bit)?"CLEAN":(p->gold&bit)?"GOLD":p->best[i]?"CLEAR":"OPEN",(p->gold&bit)?GOLD:DIMC,1);
  }
  e=slCat(row,"WAGES STILL AVAILABLE ");slNum(e,3000-50*clears-25*gold-25*clean);
  text(12,130,row,GOLD,1);text(12,147,"L/R ZONE   B BACK",DIMC,1);uiPresent();
 }
}
static void nightOpenNative(void){
 if(!sgPid){ toast("PLAY A SAVED LIFE FIRST"); return; }
 if((REG_DISPCNT&7)!=3){ toast("RETURN TO YOUR LIFE FIRST"); return; }
 unsigned char owner=sgPid;
 NightProgress prior={0};
 if(nightRecordPresent(&nightRecord,owner))prior=nightRecord.progress;
 if(nightRecordPresent(&nightRecord,owner)){
  static const char*const items[]={"CONTINUE SHIFT","VIEW BAY RECORDS","BACK"};
  for(;;){
   int c=menu("Doin' BorverTime",items,3);
   if(c<0||c==2)return;
   if(c==0)break;
   nightReviewNative(&prior);
  }
 }
 NightProgress progress=prior;
 unsigned short display=REG_DISPCNT;
 keyFlush();
 vsync(); REG_DISPCNT=0x0403; /* no base-life OBJ sprites over the shift */
 nightNativeVisit(&progress);
 while((~REG_KEYINPUT)&0x3ff) vsync();
 vsync(); REG_DISPCNT=display;
 keyFlush();
 if(owner==sgPid&&!nightProgressEqual(&prior,&progress)){
  int wage=nightProgressWage(&prior,&progress);
  if(wage>=0&&nightRecordStore(&nightRecord,owner,&progress)){
   if(wage){ simMoneyAdd((money_t)wage); simEventV(SE_CASH,simMoneyI()); }
   sgDirty=1;
   toast(wage?"SHIFT PAY CREDITED  SAVE GAME":"SHIFT RECORD READY  SAVE GAME");
  }
 }
 liveInvalidate(); camSnap=1;
}
