#ifndef BORE_ACTIVE_LOOK_H
#define BORE_ACTIVE_LOOK_H
/* Read-only adapter for the pinned December 9 GBA look[] layout.
   The swatches are copied directly from source/main.c at 52c1299992d4a5cdf9ecf84047ccc68b2ddad01e.
   Standalone Night Shift has no household, so it uses the starter look.
   Normal tone sliders match setColors; debug-only doubled sliders are not imported. */
static const unsigned short ab_skinTones[24]={18174,10776,7571,5389,11086,30314,28086,20031,23423,16061,12923,9719,9716,6480,4298,3207,7007,6623,6364,25384,13204,31248,21074,30620};
static const unsigned short ab_hairTones[8]={2149,4366,6843,4380,23221,13002,29064,23006};
static const unsigned short ab_topTones[8]={23176,6428,6942,8970,26952,26966,31710,8357};
static const unsigned short ab_botTones[8]={20776,8357,6546,16878,12952,8712,6362,31710};

static inline const unsigned char *ab_look(void){
#if defined(HOST) || defined(SOLO) || defined(TRIP_TEST)
    static const unsigned char starter[108]={0};
    return starter;
#else
    return (const unsigned char*)0x020235f0;
#endif
}
static inline unsigned short ab_tone(unsigned short color,unsigned dial){
    int e=(int)((dial+4u)%9u)-4;
    unsigned short result=0;
    for(int k=0;k<3;k++){
        int c=(color>>(k*5))&31;
        if(e<0)c=c*(16+2*e)/16;
        if(e>0)c+=(31-c)*e/8;
        result|=(unsigned short)(c<<(k*5));
    }
    return result;
}
static inline void ab_colors(const unsigned char *lk,unsigned short out[4]){
    out[0]=ab_tone(ab_skinTones[lk[1]%24],lk[9]);
    out[1]=ab_tone(ab_hairTones[lk[6]%8],lk[37]);
    out[2]=ab_tone(ab_topTones[lk[7]%8],lk[38]);
    out[3]=ab_tone(ab_botTones[lk[8]%8],lk[39]);
}
#endif
