/* Four channels share eight units of signal. A transfer uses one of the
   three adjacent channel pairs. The whole console is local to this set. */
typedef struct {B levels[4]; const char *name;} MixCue;
static const MixCue mixes[]={
 {{3,1,1,3},"SPLIT MONITORS"},{{1,1,4,2},"VOCAL LEAD"},{{4,2,1,1},"DRUM BREAK"}
};
static const char *const channels[]={"DRUM","BASS","VOX","KEYS"};
typedef struct {
 int level[4],pair,spent,par,lastPair,lastDir,undone,checkChannel;
 const char *message;
} MixDesk;

/* The net signal crossing each boundary is fixed by the target to its
   left. Summing those three absolute flows gives the minimum moves. */
static int mixPar(const MixDesk *d,const MixCue *cue){
 int flow=0,steps=0;
 for(int i=0;i<3;i++){
  flow+=cue->levels[i]-d->level[i];
  steps+=flow<0?-flow:flow;
 }
 return steps;
}
static int mixMismatch(const MixDesk *d,const MixCue *cue){
 for(int i=0;i<4;i++)if(cue->levels[i]!=d->level[i])return i;
 return -1;
}
static void mixScreen(const MixDesk *d,const MixCue *cue,int number){
 rect(0,0,240,160,DEEP);rect(0,0,240,16,PURPLE);
 txt(7,4,"NEON STAGE / SOUNDCHECK",WHITE);
 txt(182,4,"CUE",ICE);num(205,4,number,GOLD);txt(215,4,"/3",ICE);
 txt(8,23,cue->name,MINT);txt(113,23,"LEFT",GRAY);num(144,23,d->par+2-d->spent,WHITE);
 txt(174,23,"PAR",GRAY);num(203,23,d->par,GOLD);
 for(int i=0;i<4;i++){
  int x=7+57*i,selected=i==d->pair||i==d->pair+1;
  rect(x,37,53,66,BLUE);txt(x+9,42,channels[i],selected?WHITE:ICE);
  for(int j=1;j<=4;j++)rect(x+9,84-j*7,26,5,j<=d->level[i]?MINT:SLATE);
  rect(x+37,85-cue->levels[i]*7,8,3,GOLD);
  num(x+12,91,d->level[i],WHITE);txt(x+23,91,"/",GRAY);num(x+33,91,cue->levels[i],GOLD);
 }
 int left=32+57*d->pair;
 rect(left,103,2,5,MINT);rect(left,107,58,2,MINT);rect(left+56,103,2,5,MINT);
 if(d->checkChannel>=0){
  int i=d->checkChannel,diff=cue->levels[i]-d->level[i];
  txt(52,115,channels[i],GOLD);txt(85,115,"NEEDS",WHITE);
  num(123,115,diff<0?-diff:diff,GOLD);txt(136,115,diff>0?"MORE":"LESS",WHITE);
 }else{
  const char *msg=d->message;
  if(mixMismatch(d,cue)<0)msg="LEVELS MATCH / A LOCKS THIS CUE";
  else if(d->spent==d->par+2)msg=d->undone?"NO MOVES / A END SHIFT":"NO MOVES / L UNDO OR A END SHIFT";
  center(115,msg?msg:"MATCH EACH LEVEL TO ITS GOLD MARK",GOLD);
 }
 rect(0,129,240,31,INK);
 center(133,"LEFT/RIGHT PAIR   UP LEFT / DOWN RIGHT",ICE);
 center(147,d->undone?"UNDO USED   A CHECK   B BACK":"L UNDO   A CHECK   B BACK",WHITE);
}
static void mixTransfer(MixDesk *d,int dir){
 int p=d->pair,source=dir>0?p+1:p,dest=dir>0?p:p+1;
 if(!d->level[source]){d->message="SOURCE EMPTY / NO MOVE SPENT";return;}
 if(d->level[dest]==4){d->message="CHANNEL FULL / NO MOVE SPENT";return;}
 if(d->spent==d->par+2)return;
 d->level[p]+=dir;d->level[p+1]-=dir;
 d->lastPair=p;d->lastDir=dir;d->spent++;
}
static int runMixCue(MixDesk *d,const MixCue *cue,int number){
 d->spent=0;d->undone=0;d->lastPair=-1;d->pair=0;d->par=mixPar(d,cue);
 d->message=0;d->checkChannel=-1;
 for(;;){
  mixScreen(d,cue,number);int k=readkey();
  if(k&2)return -1;
  d->message=0;d->checkChannel=-1;
  if(k&1){
   int i=mixMismatch(d,cue);
   if(i<0)return d->spent==d->par?2:1;
   if(d->spent==d->par+2)return 0;
   d->checkChannel=i;
  }else if(k&512){
   if(d->undone){d->message="UNDO USED FOR THIS CUE";continue;}
   int p=d->lastPair;
   if(p<0){d->message="MAKE A TRANSFER FIRST";continue;}
   d->level[p]-=d->lastDir;d->level[p+1]+=d->lastDir;d->spent--;d->undone=1;
   d->pair=p;d->message="TRANSFER UNDONE";
  }else if(k&48)d->pair=(d->pair+(k&16?1:2))%3;
  else if(k&192)mixTransfer(d,k&64?1:-1);
 }
}
static void soundcheck(Life *s){
 rect(0,0,240,160,DEEP);panel(6,7,228,146);
 txt(15,17,"NEON STAGE / SOUNDCHECK",GOLD);
 txt(15,34,"MIX THREE CUES FOR TONIGHT'S SET.",WHITE);
 txt(15,49,"LEFT/RIGHT PICKS A CHANNEL PAIR.",ICE);
 txt(15,64,"UP SLIDES ONE UNIT TO THE LEFT.",WHITE);
 txt(15,77,"DOWN SLIDES ONE TO THE RIGHT.",WHITE);
 txt(15,92,"GOLD MARKS EACH TARGET. A CHECKS.",ICE);
 txt(15,105,"L CAN UNDO ONE MOVE PER CUE.",ICE);
 txt(15,120,"MEET ALL THREE PARS FOR BONUS PAY.",GOLD);
 txt(15,138,"A START SET   B BACK",MINT);
 int k;do{k=readkey();}while(!(k&3));
 if(k&2)return;
 int first=((s->day-1)*4+s->phase)%3;
 for(;;){
  MixDesk desk;
  for(int i=0;i<4;i++)desk.level[i]=2;
  int locked=0,grade=2;
  while(locked<3){
   int result=runMixCue(&desk,&mixes[(first+locked)%3],locked+1);
   if(result<0)return;
   if(!result){grade=0;break;}
   if(result==1)grade=1;
   locked++;
  }
  int pay=challengePay(s,0,1,grade);
  if(grade)tick(s,pay);
  street(s,300,0,0);panel(6,87,228,67);
  txt(14,96,grade==2?"STUDIO GRADE":grade?"SET READY":"SET CUT SHORT",grade?GOLD:PINK);
  txt(14,111,"CUES LOCKED",ICE);num(88,111,locked,WHITE);txt(99,111,"/3",GRAY);
  txt(141,111,"PAY",ICE);num(171,111,pay*10,MINT);
  txt(14,124,grade?"THE STAGE IS READY FOR THE BAND.":"NO TIME OR CASH LOST.",WHITE);
  txt(14,140,grade?"A NEXT":"R RETRY SET   A/B BACK",MINT);
  if(!(readkey()&256)||grade)return;
 }
}
