/* A single Last Tram contract. Keep the same course clock across the
   three venues, including a retry. Only a complete shift changes Life. */
typedef struct {const char *name; B job[3];} CallRoute;
static const CallRoute callRoutes[]={
 {"CURTAIN CALL",{4,0,3}},{"NIGHT FREIGHT",{4,2,3}},{"ROAD SHOW",{2,0,3}}
};
static int callPay(const Life *s,int level,int stars){
 return cap(24+6*level+3*stars+(s->end?5:0),63-(int)s->cash);
}
static void callIcon(int x,int job,int c){
 /* Painted icons under each stop on the ticket: mug, mic, box, signal. */
 const int y=49;
 static const B stamp[][8]={
  {28,62,62,28,8,8,8,62},{0},
  {126,231,231,255,195,195,195,255},
  {60,90,90,66,90,90,60,24},
  {36,72,0,254,235,238,124,0}
 };
 for(int j=0;j<8;j++)for(int i=0;i<8;i++)
  if(stamp[job][j]&(128>>i))rect(x+i*2,y+j*2,2,2,c);
}
static void callTicket(const Life*s,int card,int level,const int *grades,int done,
                       int retry,int failed,int points,int total){
 static const char *const names[]={"STAGE","","COURIER","SIGNALS","CAFE"};
 static const char *const difficulty[]={"EASY","NORMAL","EXPERT"};
 int stars=0;
 for(int i=0;i<done;i++)stars+=grades[i]==2;
 int lost=failed&&!retry,finished=done==3;
 rect(0,0,240,160,DEEP);
 rect(0,0,240,17,TEAL);txt(8,5,"LAST CALL",WHITE);
 txt(126,5,retry?"ONE RETRY":"RETRY USED",ICE);
 num(207,5,card+1,GOLD);txt(215,5,"/3",WHITE);
 txt(9,24,callRoutes[card].name,GOLD);txt(190,24,difficulty[level],MINT);
 rect(39,40,162,2,SLATE);
 for(int i=0;i<3;i++){
  int job=callRoutes[card].job[i],x=40+i*80;
  int c=i<done?MINT:i==done?(failed?PINK:GOLD):GRAY;
  rect(x-4,37,8,8,c);rect(x-2,39,4,4,DEEP);
  callIcon(x-8,job,c);
  txt(x-len(names[job])*3,68,names[job],WHITE);
  const char *stamp=i<done?(grades[i]==2?"GREAT":"CLEAR"):i==done?(failed?"MISS":"NEXT"):"-";
  txt(x-len(stamp)*3,79,stamp,c);
 }
 rect(7,91,226,34,BLUE);
 if(finished){
  txt(14,97,"SHIFT COMPLETE",MINT);txt(142,97,"PAY",ICE);
  num(177,97,callPay(s,level,stars)*10,GOLD);
  center(112,stars==3?"THREE GREATS / FULL BONUS":"ALL THREE JOBS CLEARED",WHITE);
 }else if(failed){
  txt(14,97,lost?"RUN ENDED":"JOB MISSED",PINK);
  num(165,97,points,WHITE);txt(182,97,"/",GRAY);num(192,97,total,WHITE);
  center(112,lost?"NO TIME OR CASH LOST":"RETRY THIS JOB ON THE SAME COURSE",WHITE);
 }else{
  txt(14,97,"CLEAR PAY",ICE);num(76,97,callPay(s,level,stars)*10,MINT);
  txt(132,97,"BEST PAY",ICE);num(192,97,callPay(s,level,stars+3-done)*10,GOLD);
  if(!done)center(112,"CLEAR ALL THREE TO GET PAID",WHITE);
  else{
   txt(14,112,"LAST SCORE",ICE);num(82,112,points,WHITE);txt(99,112,"/",GRAY);num(108,112,total,WHITE);
   txt(144,112,"GREATS",ICE);num(193,112,stars,GOLD);
  }
 }
 if(finished||lost)center(141,"A OR B   RETURN TO WATERFRONT",MINT);
 else if(failed)center(141,"R RETRY JOB       B END SHIFT",MINT);
 else if(done)center(141,"A NEXT JOB       B END SHIFT",MINT);
 else{
  center(131,"LEFT/RIGHT ROUTE     UP/DOWN LEVEL",ICE);
  center(146,"A CLOCK IN       B BACK",MINT);
 }
}
static void lastCall(Life *s){
 int card=0,level=0,grades[3],done=0,retry=1,failed=0;
 int score=0,total=0;
 unsigned clock=(s->day-1)*4+s->phase;
 for(;;){
  callTicket(s,card,level,grades,done,retry,failed,score,total);
  int k=readkey();
  if(done==3){
   if(!(k&3))continue;
   int stars=(grades[0]==2)+(grades[1]==2)+(grades[2]==2);
   tick(s,callPay(s,level,stars));return;
  }
  if(k&2)return;
  if(failed){
   if(!retry){if(k&1)return;continue;}
   if(!(k&256))continue;
   retry=0;
  }else if(!(k&1)){
   if(!done){
    if(k&48)card=(card+(k&16?1:2))%3;
    if(k&192)level=(level+(k&128?1:2))%3;
   }
   continue;
  }
  int grade=game(callRoutes[card].job[done],level,clock,&score,&total);
  if(grade<0)return;
  failed=grade==0;
  if(!failed)grades[done++]=grade;
 }
}
