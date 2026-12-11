/* Native EP5 uses the already allocated framebuffer and the active Bore.
 * The surrounding Story menu owns pack availability and save policy. */
extern void nightNativeVisit(void);
unsigned short *nightNativeFrame(void){ return fb; }
const unsigned char *nightNativeLook(void){ return look; }
void nightNativeShow(void){ uiPresent(); }
void nightNativeSound(int effect){ sfxPlay(effect); }
static void nightOpenNative(void){
 if(!sgPid){ toast("PLAY A SAVED LIFE FIRST"); return; }
 if((REG_DISPCNT&7)!=3){ toast("RETURN TO YOUR LIFE FIRST"); return; }
 unsigned short display=REG_DISPCNT;
 keyFlush();
 vsync(); REG_DISPCNT=0x0403; /* no base-life OBJ sprites over the shift */
 nightNativeVisit();
 while((~REG_KEYINPUT)&0x3ff) vsync();
 vsync(); REG_DISPCNT=display;
 keyFlush();
 liveInvalidate(); camSnap=1;
}
