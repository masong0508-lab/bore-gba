/* Native EP5 uses the already allocated framebuffer and the active Bore.
 * The surrounding Story menu owns pack availability and save policy. */
#include "night_record.h"
static NightRecord nightRecord EWRAM_BSS;
extern void nightNativeVisit(NightProgress *progress);
unsigned short *nightNativeFrame(void){ return fb; }
const unsigned char *nightNativeLook(void){ return look; }
void nightNativeShow(void){ uiPresent(); }
void nightNativeSound(int effect){ sfxPlay(effect); }
static void nightOpenNative(void){
 if(!sgPid){ toast("PLAY A SAVED LIFE FIRST"); return; }
 if((REG_DISPCNT&7)!=3){ toast("RETURN TO YOUR LIFE FIRST"); return; }
 unsigned char owner=sgPid;
 NightProgress progress={0};
 if(nightRecordPresent(&nightRecord,owner))progress=nightRecord.progress;
 unsigned short display=REG_DISPCNT;
 keyFlush();
 vsync(); REG_DISPCNT=0x0403; /* no base-life OBJ sprites over the shift */
 nightNativeVisit(&progress);
 while((~REG_KEYINPUT)&0x3ff) vsync();
 vsync(); REG_DISPCNT=display;
 keyFlush();
 if(owner==sgPid&&nightProgressValid(&progress)&&
    (nightRecord.owner!=owner||!nightProgressEqual(&progress,&nightRecord.progress))){
  if(nightRecordStore(&nightRecord,owner,&progress)&&nightRecordPresent(&nightRecord,owner)){
   sgDirty=1; toast("SHIFT RECORD READY  SAVE GAME");
  }
 }
 liveInvalidate(); camSnap=1;
}
