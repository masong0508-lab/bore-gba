#ifndef NIGHT_PROJECTION_H
#define NIGHT_PROJECTION_H
/* Four oblique views and an unchanged overhead plan. All camera math
   is visual; crate positions and the undo log remain world coordinates. */
typedef struct {int x0,y0,x1,y1;} NsRect;
typedef struct {int x,y,w,h,shear,u,v,cols,rows;} NsCell;
static inline NsRect ns_empty(void){return (NsRect){240,160,0,0};}
static inline NsRect ns_stage(void){return (NsRect){7,19,174,141};}
static inline int ns_valid(NsRect r){return r.x0<r.x1&&r.y0<r.y1;}
static inline int ns_max(int a,int b){return a>b?a:b;}
static inline int ns_min(int a,int b){return a<b?a:b;}
static inline NsRect ns_intersect(NsRect a,NsRect b){
 return (NsRect){ns_max(a.x0,b.x0),ns_max(a.y0,b.y0),ns_min(a.x1,b.x1),ns_min(a.y1,b.y1)};
}
static inline NsRect ns_join(NsRect a,NsRect b){
 if(!ns_valid(a))return b;
 if(!ns_valid(b))return a;
 return (NsRect){ns_min(a.x0,b.x0),ns_min(a.y0,b.y0),ns_max(a.x1,b.x1),ns_max(a.y1,b.y1)};
}
static inline NsCell ns_cell(int i,int view){
 int x=i%10,y=i/10,u=x,v=y,cols=10,rows=7;
 if(!view)return (NsCell){9+16*x,23+16*y,16,16,0,x,y,10,7};
 if(view==2){u=6-y;v=x;cols=7;rows=10;}
 else if(view==3){u=9-x;v=6-y;}
 else if(view==4){u=y;v=9-x;cols=7;rows=10;}
 int w=cols==10?13:18,h=cols==10?14:10,shear=cols==10?4:3;
 return (NsCell){90-(cols*w+(rows-1)*shear)/2+w*u+(rows-1-v)*shear,
                 31+v*h,w,h,shear,u,v,cols,rows};
}
static inline int ns_index(int u,int v,int view){
 if(view==2)return (6-u)*10+v;
 if(view==3)return (6-v)*10+9-u;
 if(view==4)return u*10+9-v;
 return v*10+u;
}
/* Direction indices: right, left, down, up. */
static inline int ns_world_dir(int view,int screen){
 static const unsigned char table[5][4]={{0,1,2,3},{0,1,2,3},{3,2,0,1},{1,0,3,2},{2,3,1,0}};
 return table[view][screen];
}
static inline int ns_screen_dir(int view,int world){
 for(int i=0;i<4;i++)if(ns_world_dir(view,i)==world)return i;
 return 0;
}
static inline NsRect ns_cell_bounds(int i,int view){
 NsCell c=ns_cell(i,view);
 if(!view)return (NsRect){c.x,c.y,c.x+16,c.y+16};
 /* Encloses floor, raised faces, hair, legs, shadows and hint overlay. */
 return (NsRect){c.x-c.shear-4,c.y-17,c.x+c.w+6,c.y+c.h+3};
}
#endif
