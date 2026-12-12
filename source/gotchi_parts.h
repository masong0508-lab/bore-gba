/* Native EP7 Pocket Parts: original five six-choice LCD stamp sets.
 * Temporary cosmetics only; pet stage, needs and battery remain untouched. */
#ifndef BORE_GOTCHI_PARTS_H
#define BORE_GOTCHI_PARTS_H
#include <stdint.h>
enum { GP_FIELDS=5,GP_CHOICES=6,GP_ON=0x8000 };
static const char*const gpLabels[GP_FIELDS]={"HEAD","EYES","MOUTH","BODY","FEET"};
static const char*const gpNames[GP_FIELDS][GP_CHOICES]={
 {"CURL","CAT","FEELERS","CAP","CROWN","BOB"},
 {"BRIGHT","SLEEPY","SPECS","HAPPY","SHADES","FIERCE"},
 {"LINE","GRIN","GASP","POUT","BEAK","FANGS"},
 {"SLIM","SQUARE","ROUND","VEST","ROBOT","BELL"},
 {"TINY","BOOTS","SKATES","TENTACLES","WIDE","WHEEL"}
};
static inline int gp_valid(unsigned kit){
 for(int i=0;i<GP_FIELDS;i++)if(((kit>>(3*i))&7u)>=GP_CHOICES)return 0;
 return !(kit&~0xffffu);
}
static inline unsigned gp_step(unsigned kit,int field,int dir){
 if(!gp_valid(kit)||field<0||field>=GP_FIELDS)return kit;
 unsigned shift=3u*(unsigned)field,v=(kit>>shift)&7u;
 v=(v+(dir<0?5u:1u))%6u;
 return (kit&~(7u<<shift))|(v<<shift);
}
static inline unsigned gp_seed(unsigned shape,unsigned hair,unsigned hat,unsigned eyes,unsigned glasses,unsigned mouth,unsigned shoes){
 static const uint8_t styles[15]={0,5,5,0,4,5,3,1,1,5,0,1,4,0,0};
 return (hat?3u:styles[hair%15u])|((glasses?2u:eyes%6u)<<3)|((mouth%6u)<<6)|((shape%6u)<<9)|((shoes%6u)<<12);
}
static inline int gp_pose(uint32_t dots[16],unsigned kit,int stage,unsigned frame,int facing,int demo){
 static const uint16_t head[6][3]={
  {0x020,0x010,0x1fc},{0x404,0x60c,0x7fc},{0x208,0x104,0x1fc},
  {0x000,0x1fe,0x7ff},{0x104,0x154,0x1fc},{0x1fc,0x3fe,0x7ff}};
 static const uint16_t eyes[6][2]={
  {0x088,0x088},{0x000,0x18c},{0x1dc,0x154},{0x088,0x154},{0x1fc,0x0d8},{0x104,0x088}};
 static const uint16_t mouth[6][2]={
  {0x000,0x070},{0x088,0x070},{0x070,0x070},{0x020,0x050},{0x050,0x020},{0x0f8,0x088}};
 static const uint16_t body[6][4]={
  {0x088,0x088,0x088,0x0f8},{0x18c,0x104,0x104,0x1fc},
  {0x104,0x202,0x202,0x1fc},{0x104,0x1fc,0x088,0x0f8},
  {0x1fc,0x124,0x174,0x1fc},{0x088,0x0f8,0x104,0x1fc}};
 static const uint16_t feet[6][2]={
  {0x050,0x0d8},{0x088,0x38e},{0x888,0x707},{0x0a8,0x154},{0x104,0x38e},{0x104,0x1fc}};
 if(!gp_valid(kit)||stage<0||stage>4||(!demo&&(!(kit&GP_ON)||!stage)))return 0;
 int h=kit&7,e=(kit>>3)&7,m=(kit>>6)&7,b=(kit>>9)&7,f=(kit>>12)&7;
 int flip=facing?facing<0:(frame&2u)!=0,bob=frame&1u;
 int x=demo||facing?10:8+2*(int)((frame/2u)%3u),n=demo?4:stage,y=5-n-bob;
 uint16_t stamp[15]={0};
 for(int i=0;i<3;i++)stamp[i]=head[h][i];
 stamp[3]=0x202;
 for(int i=0;i<2;i++){stamp[4+i]=0x401|(eyes[e][i]<<1);stamp[6+i]=0x401|mouth[m][i];}
 stamp[8]=0x3fe;
 for(int i=0;i<n;i++)stamp[9+i]=body[b][i==n-1?3:i];
 stamp[9]|=bob?0x606:0x003;stamp[9+n]=feet[f][0];stamp[10+n]=feet[f][1];
 for(int i=0;i<16;i++)dots[i]=0;
 for(int i=0;i<11+n;i++)for(int k=0;k<12;k++)if((stamp[i]>>k)&1u)dots[y+i]|=1u<<(x+(flip?11-k:k));
 return 1;
}
#endif
