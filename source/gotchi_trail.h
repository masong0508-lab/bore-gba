/* Original EP7 Moon Hop and Fruit Trail boards. The pure game rules
 * are independent of the LCD and do not allocate saved state. */
#ifndef BORE_GOTCHI_TRAIL_H
#define BORE_GOTCHI_TRAIL_H
#include <stdint.h>
enum { GT_ROUNDS=5, GT_STEPS=24 };
typedef struct {uint32_t walls,berries;uint8_t start,limit;} GtLevel;
static const GtLevel gtLevels[GT_ROUNDS]={
 {0x44003780u,0x00480008u,0,14},
 {0x6a005444u,0x00080090u,9,18},
 {0x2212b200u,0x01800110u,19,24},
 {0x08802720u,0x90000081u,17,24},
 {0x10445904u,0x81000091u,21,24}
};
typedef struct {uint32_t left;uint8_t pos,used,history[GT_STEPS];} GtRun;
static inline void gt_reset(const GtLevel*l,GtRun*r){
 r->left=l->berries;r->pos=l->start;r->used=0;
}
static inline int gt_neighbor(int pos,int dir){
 if(pos<0||pos>=32)return -1;
 if(dir==0)return (pos&7)?pos-1:-1;
 if(dir==1)return (pos&7)<7?pos+1:-1;
 if(dir==2)return pos>=8?pos-8:-1;
 if(dir==3)return pos<24?pos+8:-1;
 return -1;
}
static inline int gt_move(const GtLevel*l,GtRun*r,int dir){
 int n=gt_neighbor(r->pos,dir);
 if(n<0||r->used>=l->limit||r->used>=GT_STEPS||(l->walls&(1u<<n)))return 0;
 int fruit=(r->left>>n)&1u;
 r->history[r->used++]=(uint8_t)(r->pos|(fruit<<5));
 r->left&=~(1u<<n);r->pos=(uint8_t)n;return fruit?2:1;
}
static inline int gt_undo(GtRun*r){
 if(!r->used)return 0;
 unsigned old=r->history[--r->used];
 if(old&32)r->left|=1u<<r->pos;
 r->pos=(uint8_t)(old&31);return 1;
}
static const uint8_t gh_height[11]={0,2,4,6,7,8,8,7,6,4,2};
static inline int gh_clear(int round,int x,int jump){
 int h=2+round/2,w=round>=3?3:2;
 return x>7||x+w<=3||gh_height[jump]>=h;
}
static inline int gh_next(int jump,int pressed){
 return jump?(jump+1)%11:pressed?1:0;
}
#endif
