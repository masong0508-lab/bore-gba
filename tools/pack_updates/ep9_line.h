/* Last Tram / Night Line. The timetable, route search and undo stack are
   local to this visit. Only the completed run enters the travel ledger. */
typedef struct {
 const char *name;
 B par,start,gated,stop[4];
 char map[9][12]; /* 6 x 5 junctions interleaved with horizontal and vertical links */
} LineRoute;
static const LineRoute nightRoutes[]={
 {"PIER LOOP",5,19,0,{21,25,28,11},{
  "      .-.  ",
  "      |    ",
  "      . . H",
  "      | | |",
  "  .-. .-.-.",
  "  |     | |",
  "  S-.-1-.-.",
  "  |       |",
  ".-2-.-.-3-."
 }},
 {"MARKET RUN",7,16,0,{4,1,6,19},{
  ".-2-.-.-1  ",
  "|       |  ",
  "3 .   . . .",
  "| |   | | |",
  ".-.-.-. S-.",
  "    |   | |",
  "  H-.-.-.-.",
  "  |   |    ",
  ".-. .-.-.  "
 }},
 {"TWIN KEYS",8,18,1,{6,15,0,27},{
  "3P.P.-. .  ",
  "|     | |  ",
  "1-.-.-. .-.",
  "| |   | | M",
  ". . . 2 .-.",
  "| | | | M |",
  "S . .-.-.-.",
  "    | |    ",
  "  .-.-H-.-."
 }},
 {"CROSS TOWN",10,24,1,{27,4,0,17},{
  "3P.-.M.-2-.",
  "| | | |   |",
  ".-. .-. .P.",
  "| P | |   |",
  ". .-.-.   H",
  "|   | |    ",
  ". .-. .M.-.",
  "      |   |",
  "S-.-.-1 .M."
 }},
 {"BAY LIGHTS",12,19,1,{14,6,18,16},{
  ".-.-.-. .M.",
  "|   | P   P",
  "2 .M.-. . .",
  "| | |   | |",
  ".-. 1P.-H .",
  "| | | | | |",
  "3-S .-.-.-.",
  "P     | M  ",
  ".-.-.M. .-."
 }},
 {"MIDNIGHT",15,6,1,{3,19,22,9},{
  ".-.-.M1-.-.",
  "| | | | P  ",
  "SP.-.PH-. .",
  "    | | | M",
  ".-.-.P.-. .",
  "  | |   | M",
  ". 2-. .-3-.",
  "| M |     |",
  ".P.M.   .-."
 }},
};
enum {LINE_COUNT=sizeof nightRoutes/sizeof nightRoutes[0],LINE_HOME=30*4*2,LINE_LIMIT=17};
enum {LINE_RIGHT=1,LINE_LEFT,LINE_UP,LINE_DOWN,LINE_SWAP};

/* A byte holds the junction in bits 3..7, the next stop in bits 1..2 and
   the open gate colour in bit 0. HOME is terminal, never put in the queue. */
static int lineStep(const LineRoute *r,int state,int action){
 if((unsigned)state>=LINE_HOME||action<LINE_RIGHT||action>LINE_SWAP)return state;
 if(action==LINE_SWAP)return r->gated?state^1:state;
 int p=state>>3,next=(state>>1)&3,side=state&1;
 int dx=(action==LINE_RIGHT)-(action==LINE_LEFT);
 int dy=(action==LINE_DOWN)-(action==LINE_UP);
 int y=p/6,x=p-6*y;
 for(;;){
  if((unsigned)(x+dx)>=6||(unsigned)(y+dy)>=5)break;
  char rail=r->map[2*y+dy][2*x+dx];
  if(rail!='-'&&rail!='|'&&rail!=(side?'P':'M'))break;
  x+=dx;y+=dy;p+=dx+dy*6;
  if(p==r->stop[next]){
   next++;
   if(next==4)return LINE_HOME;
  }
 }
 return 8*p+2*next+side;
}

/* Breadth first, one layer per turn. Each state enters once. The first
   key is propagated forward, so no path or parent list is needed. Keep
   this scratch off the stack during other venue activities. */
static int __attribute__((noinline)) lineHint(const LineRoute *r,int from,int *distance){
 B queue[LINE_HOME],first[LINE_HOME];
 *distance=0;
 if((unsigned)from>=LINE_HOME)return 0;
 for(int i=0;i<LINE_HOME;i++)first[i]=0;
 int head=0,tail=1,depth=0;
 queue[0]=from;first[from]=255;
 while(head<tail){
  int end=tail;
  depth++;
  while(head<end){
   int at=queue[head++];
   for(int a=LINE_RIGHT;a<=LINE_SWAP;a++){
    int dest=lineStep(r,at,a),key=at==from?a:first[at];
    if(dest==LINE_HOME){*distance=depth;return key;}
    if(!first[dest]){first[dest]=key;queue[tail++]=dest;}
   }
  }
 }
 return 0;
}
static void lineTram(int x,int y){
 rect(x-7,y-5,15,11,INK);rect(x-5,y-7,11,15,INK);
 rect(x-4,y-6,9,1,GOLD);rect(x-5,y-5,11,10,WHITE);
 rect(x-6,y-4,13,8,ORANGE);rect(x-5,y-4,11,5,INK);
 for(int i=-4;i<=1;i+=5){
  rect(x+i,y-3,4,3,SKY);rect(x+i,y-3,1,2,ICE);
  rect(x+i,y+2,3,2,WHITE);rect(x+i,y+5,3,2,GRAY);
 }
 rect(x-1,y+2,3,2,BROWN);rect(x-2,y+5,5,1,RED);
}
static void lineBanner(int route){
 rect(0,0,240,160,INK);
 rect(0,0,240,16,BLUE);rect(0,15,240,1,SKY);
 rect(0,15,89,1,GOLD);
 lineTram(12,7);txt(25,4,"NIGHT LINE",WHITE);
 if(route<0)txt(140,4,"LAST TRAM DEPOT",ICE);
 else{
  txt(105,4,"NO.",ICE);num(127,4,route+1,GOLD);
  txt(143,4,nightRoutes[route].name,WHITE);
 }
}
/* Bright rails and dark gaps are distinguishable without colour.
   Open switches have solid badges, closed switches have hollow ones. */
static void lineRail(int x,int y,int w,int h,char rail,int side,int trail,int small){
 int gate=rail=='M'||rail=='P',open=!gate||rail==(side?'P':'M');
 int color=rail=='M'?MINT:rail=='P'?PINK:trail?GOLD:SKY;
 if(open){
  if(!small){
   rect(x-2,y-2,w+4,h+4,gate?(rail=='M'?TEAL:PURPLE):BLUE);
   rect(x-1,y-1,w+2,h+2,color);
  }
  rect(x,y,w,h,small?color:trail?WHITE:gate?color:ICE);
 }
 if(gate){
  int cx=x+w/2,cy=y+h/2;
  if(small)rect(cx-1,cy-1,3,3,color);
  else{
   rect(cx-4,cy-5,9,11,color);
   if(!open)rect(cx-3,cy-4,7,9,INK);
   txt(cx-2,cy-3,rail=='M'?"M":"P",open?INK:color);
  }
 }
}
static void lineMap(const LineRoute *r,int state,int old,int small){
 int p=state==LINE_HOME?r->stop[3]:state>>3;
 int next=state==LINE_HOME?4:(state>>1)&3;
 int side=(state==LINE_HOME?old:state)&1;
 int sx=small?18:30,sy=small?13:24,x0=small?132:14,y0=26;
 int a=old>>3,low=a<p?a:p,high=a<p?p:a;
 for(int i=0;i<30;i++){
  int v=i/6,u=i-6*v,x=x0+sx*u,y=y0+sy*v;
  const char *row=r->map[2*v];
  if(u<5&&row[2*u+1]!=' ')
   lineRail(x,y,sx+1,1,row[2*u+1],side,i>=low&&i<high&&low/6==high/6,small);
  if(v<4&&r->map[2*v+1][2*u]!=' ')
   lineRail(x,y,1,sy+1,r->map[2*v+1][2*u],side,i>=low&&i<high&&low%6==high%6&&u==low%6,small);
 }
 for(int i=0;i<30;i++){
  int v=i/6,u=i-6*v,x=x0+sx*u,y=y0+sy*v;
  char mark=r->map[2*v][2*u];
  int stop=mark=='H'?3:mark-'1';
  if(mark==' '){if(!small)rect(x,y,1,1,SLATE);continue;}
  if((unsigned)stop<4){
   int c=next==stop?GOLD:next>stop?MINT:ICE;
   if(small){rect(x-3,y-4,7,9,c);txt(x-2,y-3,(char[]){mark,0},INK);}
   else{
    rect(x-6,y-4,13,9,INK);rect(x-4,y-6,9,13,INK);
    rect(x-5,y-4,11,9,c);rect(x-4,y-5,9,11,c);
    if(stop>next)rect(x-4,y-4,9,9,DEEP);
    txt(x-2,y-3,(char[]){mark,0},stop>next?c:INK);
   }
  }else if(small)rect(x-1,y-1,3,3,ICE);
  else{
   rect(x-3,y-2,7,5,SKY);rect(x-2,y-3,5,7,SKY);
   rect(x-2,y-2,5,5,DEEP);rect(x-1,y-1,3,3,ICE);
  }
 }
 int tx=x0+sx*(p%6),ty=y0+sy*(p/6);
 lineTram(tx,ty);
 if(!small)for(int i=0;i<4;i++)if(p==r->stop[i]){
  int color=next>i?MINT:next==i?GOLD:ICE;
  rect(tx+4,ty-9,7,9,color);
  txt(tx+5,ty-8,(char[]){"123H"[i],0},INK);
 }
}
static void linePreview(const Life *s,int route){
 const LineRoute *r=&nightRoutes[route];
 lineBanner(-1);
 rect(4,19,112,90,DEEP);
 for(int i=0;i<LINE_COUNT;i++){
  int y=23+15*i,here=i==route;
  if(here)rect(4,y-3,112,14,MINT);
  else rect(7,y-2,11,11,BLUE);
  num(10,y,i+1,here?INK:ICE);
  txt(24,y,nightRoutes[i].name,here?INK:WHITE);
  num(108-(nightRoutes[i].par>=10?6:0),y,nightRoutes[i].par,here?INK:GOLD);
 }
 rect(120,19,115,68,DEEP);
 lineMap(r,8*r->start,8*r->start,1);
 txt(122,91,"CLEAR",ICE);num(155,91,10*challengePay(s,3,route/2,1),MINT);
 txt(181,91,"GOLD",ICE);num(211,91,10*challengePay(s,3,route/2,2),GOLD);
 txt(122,102,"PAR",GOLD);num(145,102,r->par,WHITE);
 txt(182,102,"LIMIT",ICE);num(216,102,r->par+2,WHITE);
 center(116,"D-PAD GLIDES TO THE END OF A TRACK.",ICE);
 center(127,"PASS 1 > 2 > 3 > H IN ORDER.",GOLD);
 rect(0,141,240,19,BLUE);
 center(147,"UP/DOWN LINE    A START    B BACK",WHITE);
}
static void lineHud(const LineRoute *r,int state,int spent,int paid){
 int done=state==LINE_HOME,next=done?4:(state>>1)&3;
 rect(179,16,61,116,DEEP);
 txt(185,22,"STOPS",ICE);
 rect(187,38,43,1,SLATE);
 for(int j=0;j<4;j++){
  int x=184+13*j;
  rect(x,33,11,11,j<next?MINT:j==next?GOLD:SLATE);
  txt(x+3,35,(char[]){"123H"[j],0},j<=next?INK:WHITE);
 }
 txt(185,53,"PAR",GOLD);num(222,53,r->par,WHITE);
 txt(185,66,"USED",ICE);num(222,66,spent,WHITE);
 txt(185,79,"LEFT",ICE);num(222,79,r->par+2-spent,spent>=r->par?PINK:MINT);
 rect(185,92,49,1,SLATE);
 if(done){
  txt(185,100,"PAY",ICE);num(185,114,paid*10,GOLD);
 }else if(!r->gated){
  txt(185,100,"NEXT",GRAY);
  txt(185,114,next==3?"H / HOME":"STOP",GOLD);
  if(next<3)num(216,114,next+1,GOLD);
 }else{
  txt(185,100,"OPEN",GRAY);
  rect(184,112,50,11,state&1?PINK:MINT);
  txt(188,114,state&1?"P / PINK":"M / MINT",INK);
 }
}
static void nightLine(Life *s){
 static const char *const hints[]={"","RIGHT","LEFT","UP","DOWN","A / SWAP"};
 int route=0;
 for(;;){
  linePreview(s,route);
  int k=readkey();
  if(k&2)return;
  if(k&1)break;
  if(k&192)route=(route+(k&128?1:LINE_COUNT-1))%LINE_COUNT;
 }
 const LineRoute *r=&nightRoutes[route];
 B history[LINE_LIMIT+1];
 int spent=0,hint=0,distance=0;
 history[0]=8*r->start;
 const char *message=0;
 for(;;){
  int state=history[spent],left=r->par+2-spent,done=state==LINE_HOME;
  int gold=spent==r->par,pay=done?challengePay(s,3,route/2,1+gold):0;
  lineBanner(route);
  lineMap(r,state,history[spent?spent-1:0],0);
  lineHud(r,state,spent,pay);
  rect(0,132,240,1,BLUE);
  if(done){
   center(136,gold?"GOLD / RIGHT ON TIME!":"LINE CLEAR / WELCOME HOME!",gold?GOLD:MINT);
   center(149,"A OR B   RETURN TO WATERFRONT",WHITE);
  }else{
   if(!left)center(136,"NO TURNS LEFT / UNDO OR RESET",PINK);
   else if(hint){
    txt(16,136,"TRY",ICE);txt(42,136,hints[hint],GOLD);
    txt(134,136,"MIN TURNS",ICE);num(198,136,distance,WHITE);
   }else if(message)center(136,message,GOLD);
   else center(136,r->gated?"A SWAPS MINT/PINK / COSTS ONE TURN":"D-PAD SLIDE / FOLLOW THE GOLD STOP",ICE);
   center(149,"L UNDO  R HINT  START RESET  B EXIT",WHITE);
  }
  int k=readkey();
  if(done){if(k&3){tick(s,pay);return;}continue;}
  if(k&2)return;
  message=0;hint=0;
  if(k&8){spent=0;message="BACK AT THE DEPOT";continue;}
  if(k&512){
   if(spent){spent--;message="TURN UNDONE";}
   else message="NO TURNS TO UNDO";
   continue;
  }
  if(!left)continue;
  if(k&256){
   hint=lineHint(r,state,&distance);
   if(!hint||distance>left){hint=0;message="TOO FEW TURNS / UNDO OR RESET";}
   continue;
  }
  int action=k&1?LINE_SWAP:k&16?LINE_RIGHT:k&32?LINE_LEFT:
             k&64?LINE_UP:k&128?LINE_DOWN:0;
  if(!action)continue;
  int dest=lineStep(r,state,action);
  if(dest==state){
   message=action==LINE_SWAP?"NO GATES ON THIS LINE":"TRACK BLOCKED / NO TURN SPENT";
   continue;
  }
  history[++spent]=dest;
  if(dest==LINE_HOME)continue;
  if(action==LINE_SWAP)message=dest&1?"PINK GATES OPEN":"MINT GATES OPEN";
  else if((dest&6)!=(state&6))message=(dest&6)==6?"ALL STOPS / HEAD FOR H":"STOP REACHED / FOLLOW GOLD";
 }
}
