/* The existing eight-symbol ticket has exactly seven wardrobe bits. */
static int guestStudio(Life *s){
 static const char*const faces[]={"CLASSIC","GLASSES","BEARD","FRECKLES"};
 static const char*const cuts[]={"SPORT","PUFFER","DENIM","VEST"};
 static const char*const shades[]={"MINT","RED","GOLD","PLUM","SKY","PINK","SNOW","LEAF"};
 static const B colors[]={MINT,RED,GOLD,PURPLE,SKY,PINK,WHITE,GREEN};
 static const char*const rows[]={"FACE","JACKET","COLOR"};
 if(s->native)return 0;
 Life t=*s;
 int row=0;
 unsigned dice=IO(6)+31;
 for(;;){
  look(&t);
  rect(0,0,240,160,INK);panorama(60,0);
  rect(0,0,240,17,DEEP);rect(0,15,240,1,SKY);
  txt(7,4,"CREATE A BORE",GOLD);txt(148,4,"PIER 09 / GUEST",ICE);
  /* Zoom the actual back-page sprite. Copy first so the enlarged
     silhouette can overlap its source and keep mode 4 writes aligned. */
  rect(16,54,20,28,BLUE);person(26,81,0,0);
  B portrait[28][20];
  for(int j=0;j<28;j++)for(int i=0;i<20;i++)
   portrait[j][i]=((volatile B*)page())[(54+j)*240+16+i];
  panel(6,23,87,101);rect(11,28,77,90,BLUE);
  for(int j=0;j<28;j++)for(int i=0;i<20;i++)
   if(portrait[j][i]!=BLUE)rect(20+3*i,31+3*j,3,3,portrait[j][i]);
  panel(98,23,136,101);
  for(int i=0;i<3;i++){
   int y=30+i*22,c=row==i?INK:WHITE;
   rect(102,y,128,19,row==i?MINT:BLUE);
   txt(107,y+6,rows[i],c);
   txt(162,y+6,i==0?faces[t.face]:i==1?cuts[t.cut]:shades[t.coat],c);
  }
  for(int i=0;i<8;i++){
   int x=106+15*i;
   rect(x,100,14,16,i==(int)t.coat?WHITE:SLATE);rect(x+2,102,10,12,colors[i]);
  }
  rect(0,130,240,30,INK);rect(0,130,240,1,SKY);
  center(135,"UP DOWN PICK   LEFT RIGHT CHANGE",ICE);
  center(148,"L RESET  R MIX  A APPLY  B BACK",MINT);
  int k=readkey();
  if(k&2){look(s);return 0;}
  if(k&1){*s=t;return 1;}
  if(k&192)row=(row+(k&128?1:2))%3;
  if(k&48){unsigned *part=row==0?&t.face:row==1?&t.cut:&t.coat;
   *part=(*part+(k&16?1:7))&(row==2?7:3);}
  if(k&512)t=*s;
  if(k&256){
   dice=dice*1664525u+1013904223u;
   t.face=(dice>>16)&3;t.cut=(dice>>18)&3;t.coat=(dice>>20)&7;
  }
 }
}
