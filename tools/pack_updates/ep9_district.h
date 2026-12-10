/* San Boreas district slice. Uses the sequel's 18-tile blocks, exact
   road/kerb classification, and outdoor floor textures. Six small lots
   are arranged on a 3x2 block grid; this is not the full PS1 world streamer. */
static int sb_screen_x(int x,int y,int px,int py){return 120+12*(x-px)+2*(y-py);}
static int sb_screen_y(int y,int py){return 80+8*(y-py);}
static void sb_ground(U*target,int x,int y,int tex){
 if(x>=240||x<=-12||y>=130||y<=6)return;
 for(int j=0;j<8;j++){
  int yy=y+j;if(yy<14||yy>=130)continue;
  U *dst=target+120*yy;
  for(int k=0;k<6;k++){
   int xx=x+2*k;
   if((unsigned)xx<240)dst[xx/2]=districtTile[tex][j*6+k];
  }
 }
}
static int sb_ground_type(int x,int y){
 int lx=x%SB_BLOCK,ly=y%SB_BLOCK;
 int kind=sb_tile_class(3,1,0,lx,ly);
 if(kind==SB_KERB)return 1;
 if(kind==SB_ROAD){
  if(ly<5&&lx==6)return 6;
  if(lx<5&&ly==6)return 5;
  if(ly==2&&lx>=5)return 3;
  if(lx==2&&ly>=5)return 4;
  return 2;
 }
 if(lx>=7&&lx<=13&&ly>=8&&ly<=14)return 7;
 return 0;
}
static void district_building(int id,int px,int py){
 int wx=id%3*18+7,wy=id/3*18+8;
 int x=sb_screen_x(wx,wy,px,py),y=sb_screen_y(wy,py);
 if(x>252||x+106<0||y>168||y+48<4)return;
 if(id==3){
  for(int j=0;j<3;j++){
   int a=x+12+26*j,b=y+18+(j&1)*15;
   rect(a,b-13,3,16,BROWN);rect(a-7,b-23,17,13,GREEN);
   rect(a-4,b-24,11,5,MINT);rect(a-9,b+3,21,2,DEEP);
  }
  rect(x+22,y+37,44,4,BROWN);rect(x+25,y+41,3,5,INK);rect(x+59,y+41,3,5,INK);
  return;
 }
 static const B wall[]={ORANGE,MINT,PINK,TEAL,SLATE,ICE};
 static const B roof[]={RED,TEAL,PURPLE,GREEN,BLUE,GRAY};
 int h=id==2?32:id==5?26:21;
 /* Cut away tall facades when the active resident is immediately behind. */
 if(py<wy&&py>=wy-3&&px>=wx&&px<=wx+8)h=8;
 rect(x+12,y+48,84,h/4+3,DEEP);
 for(int j=0;j<48;j++){
  int a=x+2*(j/8),b=y+j-h;
  rect(a,b,84,1,(j==0||j==47)?INK:roof[id]);
 }
 for(int j=0;j<h;j++){
  rect(x+12,y+48-h+j,84,1,wall[id]);
  rect(x+96,y+48-h+j,3,1,DEEP);
 }
 rect(x+12,y+48-h,84,2,ICE);rect(x+12,y+47,84,2,INK);
 for(int j=0;j<4;j++){
  int a=x+20+j*18,b=y+49-h;
  if(h>12){rect(a,b+5,11,8,DEEP);rect(a+2,b+6,7,5,SKY);rect(a+6,b+6,1,5,WHITE);}
 }
 rect(x+48,y+35,12,13,DEEP);rect(x+57,y+40,2,2,GOLD);
 if(h>12)rect(x+25,y+48-h-4,57,4,roof[id]);
}
static void district(const Life*s,int px,int py,int t,int walking,const EpDelivery*job){
 look(s);
 /* Four original colors for each outdoor texture, darkened at dusk and
    night. The UI and resident palettes retain their separate indices. */
 for(int i=0;i<8;i++)for(int j=0;j<4;j++)
  PAL[52+i*4+j]=ab_tone(districtPal[i][j],s->phase==3?6:s->phase==2?8:0);
 rect(0,0,240,160,DEEP);
 U*target=page();
 for(int y=py-9;y<=py+7;y++){
  if((unsigned)y>=SB_H)continue;
  for(int x=px-12;x<=px+12;x++){
   if((unsigned)x>=SB_W)continue;
   int sx=sb_screen_x(x,y,px,py),sy=sb_screen_y(y,py);
   sb_ground(target,sx,sy,sb_ground_type(x,y));
  }
 }
 /* Painter order is based on the lot's front edge. The active resident
    is never occluded by an unrelated foreground overlay. */
 for(int i=0;i<6;i++)if(sb_door_y(i)<=py)district_building(i,px,py);
 if(s->pet){
  int dx=sb_walkable(px-1,py)?-1:sb_walkable(px+1,py)?1:0;
  int dy=dx?0:sb_walkable(px,py+1)?1:sb_walkable(px,py-1)?-1:0;
  dog(sb_screen_x(px+dx,py+dy,px,py)+6,sb_screen_y(py+dy,py)+10,t);
 }
 person(126,91,0,walking?t:0);
 for(int i=0;i<6;i++)if(sb_door_y(i)>py)district_building(i,px,py);
 /* Paint the two UI strips last, even when a tall roof crosses the view. */
 rect(0,0,240,14,INK);txt(5,4,"SAN BOREAS",MINT);
 txt(78,4,timeName[s->phase],GOLD);txt(112,4,"D",GRAY);num(124,4,s->day,WHITE);
 wallet_label(235,4,1);
 rect(0,130,240,30,INK);
 int door=sb_near_door(px,py);
 int target=ep9_delivery_target(job);
 if(target>=0){
  txt(6,134,door==target?"A DROP":"NEXT",GOLD);txt(65,134,place[target],WHITE);
  num(145,134,job->next+1,MINT);txt(157,134,"/",ICE);num(169,134,job->length,MINT);
 }else if(door>=0){txt(6,134,"A ENTER",MINT);txt(65,134,place[door],WHITE);}
 else txt(6,134,"WALK TO A FRONT DOOR",WHITE);
 for(int j=0;j<6;j++){
  int a=194+(j%3)*13,b=134+(j/3)*8;
  rect(a,b,11,6,j==target?GOLD:j==sb_stop(px,py)?MINT:SLATE);
 }
 txt(6,148,job->active?"B CANCEL":"L/R STOP",GOLD);
 txt(74,148,"SEL MAP",ICE);txt(150,148,"START NOTES",GRAY);
}
static void district_map(const Life*s,const EpDelivery*job,int px,int py){
 rect(0,0,240,160,INK);txt(8,7,"SAN BOREAS / DISTRICT",GOLD);wallet_label(235,7,0);
 int target=ep9_delivery_target(job);
 for(int i=0;i<6;i++){
  int x=7+(i%3)*77,y=22+(i/3)*53;
  rect(x,y,72,48,SLATE);rect(x+1,y+1,70,46,DEEP);
  if(i==target)rect(x+1,y+1,70,2,GOLD);
  if(i==sb_stop(px,py))rect(x+1,y+44,70,3,MINT);
  txt(x+4,y+5,place[i],i==target?GOLD:WHITE);
  if(i==target)txt(x+4,y+24,"DELIVER",GOLD);
  else if(i==sb_stop(px,py))txt(x+4,y+24,"YOU",MINT);
  else if(i==4)txt(x+4,y+24,"JOBS",ICE);
  else txt(x+4,y+24,"VISIT",GRAY);
 }
 if(target>=0){txt(8,132,"WALK TO THE GOLD ADDRESS",GOLD);}
 else txt(8,132,"L/R FAST TRAVEL IN DISTRICT",WHITE);
 center(148,"PRESS A OR B TO RETURN",MINT);
 readkey();
}
