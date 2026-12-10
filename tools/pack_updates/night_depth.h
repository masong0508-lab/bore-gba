/* The stage is rendered back-to-front, with low cutaway near walls.
   Render the same scene into a damage rectangle on movement/undo.
   No persistent framebuffer, tile cache, or new global RAM. */
static void depth_floor(Run*p,int i,NsRect clip){
 NsCell c=ns_cell(i,p->depth);
 U floor=p->wall[i]?C(5,8,11):((c.u+c.v)&1)?C(7,11,15):C(9,13,18);
 for(int j=0;j<c.h;j++){
  int x=c.x-c.shear*j/c.h;
  ns_fill(clip,x,c.y+j,c.w,1,j==c.h-1?LINE:floor);
  if(j==1)ns_fill(clip,x+1,c.y+j,1,1,C(15,19,22));
  if(p->goal[i]&&j>=2&&j<c.h-2){
   ns_fill(clip,x+2,c.y+j,c.w-4,1,(j==2||j==c.h-3)?MINT:C(3,13,12));
   if(j>2&&j<c.h-3){ns_fill(clip,x+2,c.y+j,1,1,MINT);ns_fill(clip,x+c.w-3,c.y+j,1,1,MINT);}
  }
 }
 if(p->goal[i])ns_fill(clip,c.x+c.w/2-2,c.y+c.h/2-1,3,2,MINT);
}
static void depth_block(NsRect clip,int x,int y,int w,int h,U front,U top,U side){
 for(int j=0;j<3;j++)ns_fill(clip,x+3-j,y-h-3+j,w,1,top);
 ns_fill(clip,x,y-h,w,h,front);
 for(int j=0;j<3;j++)ns_fill(clip,x+w+j,y-h-j-1,1,h,side);
 ns_fill(clip,x,y-1,w,1,MATTE);
}
static void depth_object(Run*p,int i,NsRect clip){
 NsCell c=ns_cell(i,p->depth);
 int x=c.x-c.shear+2,y=c.y+c.h-2,w=c.w-5;
 if(p->wall[i]){
  int h=c.v==c.rows-1?2:c.v==0?10:6;
  depth_block(clip,x,y,w,h,C(10,14,19),C(18,22,26),C(5,8,12));
  if(h>4){
   ns_fill(clip,x+1,y-h+1,w-2,1,accent[p->id/6]);
   ns_fill(clip,x+1,y-3,w-2,1,LINE);
   ns_fill(clip,x+2,y-h+2,1,h-4,C(16,21,25));
  }
 }else if(p->has[i]){
  int ok=p->goal[i];
  U hi=ok?MINT:SUN,lo=ok?C(3,12,8):C(16,7,2);
  ns_fill(clip,x-1,y-1,w+4,2,MATTE);
  depth_block(clip,x,y,w,10,ok?C(8,22,13):C(27,15,3),hi,lo);
  ns_fill(clip,x+1,y-9,w-2,1,ok?PAPER:hi);
  for(int j=1;j<8;j++)ns_fill(clip,x+1+j*(w-3)/7,y-9+j,1,1,lo);
  if(ok)ns_fill(clip,x+w/2-1,y-6,3,2,PAPER);
 }else if(i==p->pos){
  int face=ns_screen_dir(p->depth,p->face);
  worker_clip(c.x+c.w/2-c.shear/2-8,y-14,face,1,p->worn,clip,p->n&1);
 }
}
static void depth_scene(Run*p,NsRect damage){
 NsRect clip=ns_intersect(damage,ns_stage());
 if(!ns_valid(clip))return;
 ns_fill(clip,clip.x0,clip.y0,clip.x1-clip.x0,clip.y1-clip.y0,C(3,5,9));
 NsCell layout=ns_cell(0,p->depth);
 for(int pass=0;pass<2;pass++)for(int v=0;v<layout.rows;v++)for(int u=0;u<layout.cols;u++){
  int i=ns_index(u,v,p->depth);
  if(!ns_valid(ns_intersect(clip,ns_cell_bounds(i,p->depth))))continue;
  if(!pass)depth_floor(p,i,clip);else depth_object(p,i,clip);
 }
}
