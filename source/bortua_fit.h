/* Session-only EP4 fitting room. No look[] or save writes. All fields
 * resolve to the actual sprite palette/body and BALLZ display geometry. */
#ifndef BORE_BORTUA_FIT_H
#define BORE_BORTUA_FIT_H
enum { BFF_BUILD,BFF_SEAT,BFF_SKIN,BFF_HAIR,BFF_TOP,BFF_BOTTOM,BFF_TRIM,BFF_SHOE,BFF_HEAD,BFF_HAIRFORM,BFF_N };
enum { BFF_SWATCHES=9 };
typedef struct { unsigned char v[BFF_N]; } BfFit;
typedef struct { unsigned short skin,hair,top,bottom,trim,shoe; unsigned char body,seat; } BfFitStyle;
static const unsigned char bfFitCount[BFF_N]={4,4,7,9,9,9,9,9,4,6};
#define BFF_RGB(r,g,b) ((r)|((g)<<5)|((b)<<10))
static const unsigned short bfFitSkin[6]={
 BFF_RGB(31,27,23),BFF_RGB(30,22,16),BFF_RGB(25,16,10),BFF_RGB(19,12,7),BFF_RGB(12,7,4),BFF_RGB(13,25,21)
};
static const unsigned short bfFitColor[8]={
 BFF_RGB(6,5,9),BFF_RGB(28,28,29),BFF_RGB(27,5,7),BFF_RGB(6,13,29),
 BFF_RGB(6,24,16),BFF_RGB(27,19,6),BFF_RGB(19,8,25),BFF_RGB(28,15,7)
};
static const char*const bfFitLabel[BFF_N]={"BUILD","2D SEAT","SKIN","HAIR COLOR","TOP","BOTTOM","2D TRIM","SHOES","3D HEAD","3D HAIR"};
static const char*const bfFitBuild[4]={"RESIDENT","STANDARD","HEAVY","SLIM"};
static const char*const bfFitSeat[4]={"RESIDENT","FLAT","ROUND","FULL"};
static const char*const bfFitTone[7]={"RESIDENT","PORCELAIN","WARM","TAN","BROWN","DEEP","TEAL"};
static const char*const bfFitShade[9]={"RESIDENT","INK","IVORY","RED","COBALT","JADE","GOLD","VIOLET","COPPER"};
static const char*const bfFitHead[4]={"CLASSIC","COMPACT","BROAD","FULL"};
static const char*const bfFitHair[6]={"CLASSIC","SHAVED","CROP","FULL","CREST","LOW CAP"};
static inline void bfFitClear(BfFit*f){for(int i=0;i<BFF_N;i++)f->v[i]=0;}
static inline int bfFitValid(const BfFit*f){
 for(int i=0;i<BFF_N;i++)if(f->v[i]>=bfFitCount[i])return 0;
 return 1;
}
static inline void bfFitStep(BfFit*f,int field,int delta){
 if(field<0||field>=BFF_N)return;
 int n=bfFitCount[field],v=f->v[field];if(v>=n)v=0;
 f->v[field]=(unsigned char)((v+(delta<0?n-1:1))%n);
}
static inline const char*bfFitName(const BfFit*f,int field){
 if(field<0||field>=BFF_N)return "";
 unsigned v=f->v[field];if(v>=bfFitCount[field])v=0;
 if(field==BFF_BUILD)return bfFitBuild[v];
 if(field==BFF_SEAT)return bfFitSeat[v];
 if(field==BFF_SKIN)return bfFitTone[v];
 if(field==BFF_HEAD)return bfFitHead[v];
 if(field==BFF_HAIRFORM)return bfFitHair[v];
 return bfFitShade[v];
}
static inline unsigned short bfFitPaint(unsigned short base,unsigned v){return v&&v<BFF_SWATCHES?bfFitColor[v-1]:base;}
static inline BfFitStyle bfFitResolve(const BfFit*f,BfFitStyle source,int seatAllowed){
 if(!bfFitValid(f))return source;
 if(f->v[BFF_BUILD])source.body=f->v[BFF_BUILD]-1;
 if(seatAllowed&&f->v[BFF_SEAT])source.seat=f->v[BFF_SEAT]-1;
 if(f->v[BFF_SKIN])source.skin=bfFitSkin[f->v[BFF_SKIN]-1];
 source.hair=bfFitPaint(source.hair,f->v[BFF_HAIR]);
 source.top=bfFitPaint(source.top,f->v[BFF_TOP]);
 source.bottom=bfFitPaint(source.bottom,f->v[BFF_BOTTOM]);
 source.trim=bfFitPaint(source.trim,f->v[BFF_TRIM]);
 source.shoe=bfFitPaint(source.shoe,f->v[BFF_SHOE]);
 return source;
}
/* These are display radii only. No body position, attack or hit geometry
 * changes. Zero style preserves the original 3D head and hair exactly. */
static inline int bfFitHeadRadius(int radius,int style){
 static const unsigned char pct[4]={100,87,112,106};
 return style>0&&style<4?(radius*pct[style]+50)/100:radius;
}
static inline int bfFitHairRadius(int radius,int style){
 static const unsigned char pct[6]={100,0,73,126,86,109};
 return style>0&&style<6?(radius*pct[style]+50)/100:radius;
}
static inline int bfFitHairLift(int style){
 static const signed char lift[6]={0,0,-18,8,68,-36};
 return style>0&&style<6?lift[style]:0;
}
#undef BFF_RGB
#endif
