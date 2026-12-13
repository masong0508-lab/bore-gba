#include <stdio.h>
#include <assert.h>
#include <string.h>
#define HOST
#include "night_shift.c"

static int pad(int d){
 assert(d==1||d==-1||d==10||d==-10);
 return d==1?RIGHT:d==-1?LEFT:d==10?DOWN:UP;
}

static int follow(int id){
 Run p;p.worn=initial();load(&p,id);int walk=0;
 while(p.left){
  Guide g;
  assert(!blocked(&p) && guide(&p,&g));
  assert(p.has[g.crate] && g.stand+g.d==g.crate);
  int path[70],n=0;
  for(int i=g.stand;i!=p.pos;i=g.from[i]){
   assert(i>0 && i<70 && !p.has[i] && !p.wall[i] && n<70);
   path[n++]=i;
  }
  walk+=n;
  while(n)assert(play(&p,pad(path[--n]-p.pos))==9);
  assert(p.pos==g.stand);
  assert(play(&p,pad(g.d))>=10);
  assert(p.shoved<=pars[id]);
 }
 assert(p.shoved==pars[id]);
 return walk+p.shoved;
}

/* Select rewinds the newest push together with subsequent walking. Only
 * recorded history may be consumed, even after the ring has wrapped. */
static void rewind_push(void){
 Run p;
 load(&p,0);
 int start=p.pos;
 assert(play(&p,RIGHT)==10);
 assert(play(&p,RIGHT)==10);
 assert(play(&p,LEFT)==9);
 assert(play(&p,SEL) && p.pos==start+1 && p.shoved==1 && p.n==1);
 assert(play(&p,SEL) && p.pos==start && !p.shoved && !p.n);
 assert(!play(&p,SEL) && p.pos==start);
 assert(play(&p,RIGHT)==10);
 for(int i=0;i<70;i++){
  assert(play(&p,LEFT)==9);
  assert(play(&p,RIGHT)==9);
 }
 assert(p.n==128 && !play(&p,SEL));
 assert(p.n==128 && p.shoved==1 && p.pos==start+1);
}
static void expect_text(int x,int y,const char *s,U color){
 static U before[240*160];
 memcpy(before,buffer,sizeof(before));
 say(x,y,s,color,1);
 assert(!memcmp(before,buffer,sizeof(before)));
}

static void walk_route(Run *p,const char *route){
 for(;*route;route++)assert(p->left && play(p,pad(direction(*route))));
}

static void guide_detours(void){
 Run p;Guide g;p.worn=initial();load(&p,0);
 walk_route(&p,"rdru");
 assert(!blocked(&p) && guide(&p,&g));
 assert(g.crate==34 && g.stand==24 && g.d==10);
 cue(&p,1);expect_text(91,147,"REJOIN",MINT);
 walk_route(&p,"l");
 assert(guide(&p,&g) && g.crate==34 && g.from[g.stand]!=0);
 assert(play(&p,A) && guide(&p,&g) && g.crate==34);
 /* Two pushes now receive an exact recovery. Three misplaced pushes
  * still have no guaranteed guide. A real dead square remains a warning. */
 walk_route(&p,"u");assert(!blocked(&p) && guide(&p,&g)==REJOIN_TWO);
 assert(g.crate==24&&g.stand==14&&g.d==10);
 cue(&p,1);expect_text(91,147,"2 PUSH FIX",MINT);
 Run old;old.worn=initial();load(&old,0);walk_route(&old,"rdruurul");
 assert(!blocked(&old)&&!guide(&old,&g));
 cue(&old,1);expect_text(9,147,"OFF ROUTE",SUN);
 for(int i=0;i<64;i++)walk_route(&old,"rl");
 cue(&old,1);expect_text(82,147,"R RETRY",MINT);
 walk_route(&p,"u");assert(blocked(&p)==14 && !guide(&p,&g));
 cue(&p,1);expect_text(10,147,"CRATE STUCK",PINK);
 assert(play(&p,SEL) && !blocked(&p) && guide(&p,&g)==REJOIN_TWO);
 assert(play(&p,SEL) && guide(&p,&g) && g.stand==24);
 walk_route(&p,"ruuld");
 assert(guide(&p,&g) && g.d==1 && g.crate==44);
}

/* Try each reachable push at each authored push boundary. A suggested
 * rejoin must be playable from this particular side of the crates and
 * must finish the bay or give the worker access to an authored next push. */
static int audit_rejoins(Run *p){
 B seen[70]={0},queue[70];int end=1,rejoins=0;
 seen[p->pos]=1;queue[0]=p->pos;
 for(int n=0;n<end;n++)for(int j=0;j<4;j++){
  int d=delta[j],stand=queue[n],crate=stand+d;
  if(p->wall[crate])continue;
  if(!p->has[crate]){
   if(!seen[crate]){seen[crate]=1;queue[end++]=crate;}
   continue;
  }
  if(p->wall[crate+d] || p->has[crate+d])continue;
  Run trial=*p;trial.pos=stand;
  assert(play(&trial,pad(d))>=10);
  Guide g;
  if(!trial.left || guide(&trial,&g)!=REJOIN)continue;
  assert(!blocked(&trial));
  int trail[70],length=0;
  for(int at=g.stand;at!=trial.pos;at=g.from[at]){
   assert(length<70 && g.from[at]);trail[length++]=at;
  }
  while(length)assert(play(&trial,pad(trail[--length]-trial.pos))==9);
  assert(play(&trial,pad(g.d))>=10);
  assert(!trial.left || guide(&trial,&g)==ON_ROUTE);
  rejoins++;
 }
 return rejoins;
}

/* Enumerate legal pushes from the reachable component, not authored
 * movement strings. Every advertised two-push fix must execute legally
 * and immediately become an exact or one-push rejoin. */
static int follow_hint_step(Run *p,const Guide *g){
 int trail[70],n=0;
 for(int at=g->stand;at!=p->pos;at=g->from[at]){
  assert(n<70&&g->from[at]);trail[n++]=at;
 }
 while(n)assert(play(p,pad(trail[--n]-p->pos))==9);
 return play(p,pad(g->d));
}
static int audit_two_rejoins(const Run *p,int *checked){
 B from[70],second[70];int fixes=0;
 walk_map(p->wall,p->has,p->pos,0,from);
 for(int stand=0;stand<70;stand++)if(from[stand])for(int i=0;i<4;i++){
  int d=delta[i],a=stand+d;
  if(!p->has[a]||p->wall[a+d]||p->has[a+d])continue;
  Run first=*p;first.pos=stand;assert(play(&first,pad(d))>=10);
  if(!first.left)continue;
  walk_map(first.wall,first.has,first.pos,0,second);
  for(int next=0;next<70;next++)if(second[next])for(int j=0;j<4;j++){
   int e=delta[j],b=next+e;
   if(!first.has[b]||first.wall[b+e]||first.has[b+e])continue;
   Run trial=first;trial.pos=next;assert(play(&trial,pad(e))>=10);(*checked)++;
   Guide g;
   if(!trial.left||guide(&trial,&g)!=REJOIN_TWO)continue;
   assert(!blocked(&trial)&&follow_hint_step(&trial,&g)>=10);
   if(trial.left){
    int mode=guide(&trial,&g);assert(mode==ON_ROUTE||mode==REJOIN);
    if(mode==REJOIN){assert(follow_hint_step(&trial,&g)>=10);
     assert(!trial.left||guide(&trial,&g)==ON_ROUTE);}
   }
   fixes++;
  }
 }
 return fixes;
}

static void complete_route(Run *p,const char *route){
 for(;*route;route++)assert(p->left && play(p,pad(direction(*route))));
 assert(p->left==0);
}

static void mirror_deck(void){
 Shift records[2]={0};
 int moves=0,guided=0;
 for(int id=0;id<LAYOUTS;id++){
  Run p,normal;p.worn=normal.worn=initial();
  load_variant(&p,id,1);load(&normal,id);
  int start=p.pos,crates=p.left;
  B before[70];memcpy(before,p.has,sizeof before);
  assert(p.mirror&&p.pos==reflected_cell(normal.pos)&&p.left==normal.left);
  for(int i=0;i<70;i++){
   int j=reflected_cell(i);
   assert(p.wall[i]==normal.wall[j]&&p.goal[i]==normal.goal[j]&&p.has[i]==normal.has[j]&&p.safe[i]==normal.safe[j]);
  }
  title_variant(id,&records[1],p.worn,1);expect_text(10,8,id<COUNT?"MIR / EP5":"MIR STOCK",SUN);
  expect_text(178,132,"L MIRROR",SUN);board(&p,id,1,0);expect_text(9,5,"MIR",accent[id/6]);
  for(const char*s=paths[id];*s;s++){
   Guide g;assert(!blocked(&p)&&guide(&p,&g));
   assert(play(&p,pad(variant_direction(*s,1))));
   assert(play(&normal,pad(direction(*s))));
   assert(p.pos==reflected_cell(normal.pos)&&p.left==normal.left&&p.shoved==normal.shoved);
   moves++;
  }
  assert(!p.left&&p.shoved==pars[id]);finish_bay(&records[p.mirror],&p);
  assert(!records[0].best[id]&&!records[0].gold&&!records[0].clean);
  modal(&p,id,0,0);expect_text(26,124,id>=COUNT?"STOCKROOM / SESSION RECORD ONLY":"MIRROR / SESSION RECORD ONLY",MINT);
  while(p.n)assert(play(&p,A));
  assert(p.pos==start&&p.left==crates&&!p.shoved&&!memcmp(before,p.has,sizeof before));
  load_variant(&p,id,1);
  while(p.left){Guide g;assert(guide(&p,&g)&&follow_hint_step(&p,&g)>=10);guided++;assert(p.shoved<=pars[id]);}
  assert(p.shoved==pars[id]);
  load_variant(&p,id,0);assert(!p.mirror&&p.pos==reflected_cell(start));
 }
 assert(records[1].gold==(1ULL<<LAYOUTS)-1&&records[1].clean==records[1].gold);
 printf("Mirror warehouse: %d bays, %d reflected moves, %d guided pushes, isolated session medals and undo passed\n",LAYOUTS,moves,guided);
}
static void session_bests(void){
 Shift shift={{0},0,0};
 Run p;p.worn=initial();
 load(&p,0);
 title(0,&shift,p.worn);
 expect_text(200,73,"--",PAPER);
 /* A longer legal solution establishes a clear without a medal. */
 complete_route(&p,"rrdrruldllurrr");
 assert(p.shoved==6 && finish_bay(&shift,&p)==0);
 assert(shift.best[0]==6 && !shift.gold && !shift.clean);
 modal(&p,0,0,0);expect_text(26,85,"FIRST RECORD",MINT);
 load(&p,0);
 board(&p,0,1,shift.best[0]);expect_text(208,86,"06",MINT);
 /* Solve at par after undo. The total improves, earning gold. */
 assert(play(&p,RIGHT)==10 && play(&p,A)==9);
 complete_route(&p,"rrrr");
 int old=finish_bay(&shift,&p);
 assert(old==6 && shift.best[0]==4 && shift.gold==1 && !shift.clean);
 modal(&p,0,0,old);expect_text(26,85,"NEW BEST",MINT);expect_text(166,85,"06",PAPER);
 /* An equal unassisted replay adds Clean. A slower one keeps both. */
 load(&p,0);complete_route(&p,"rrrr");old=finish_bay(&shift,&p);
 assert(old==4 && shift.best[0]==4 && shift.clean==1);
 modal(&p,0,0,old);expect_text(26,85,"TIED BEST",MINT);
 load(&p,0);complete_route(&p,"rrdrruldllurrr");old=finish_bay(&shift,&p);
 assert(old==4 && shift.best[0]==4 && shift.clean==1 && shift.gold==1);
 modal(&p,0,0,old);expect_text(26,85,"BEST STANDS",MINT);
 title(0,&shift,p.worn);expect_text(200,73,"04",PAPER);
 title(1,&shift,p.worn);expect_text(200,73,"--",PAPER);
}

/* Read screen columns at native 2x scale. Capitals, the lowercase x-height
 * and the raised apostrophe must survive the title/preview composition. */
static void expect_title_column(int x,int bits){
 for(int row=0;row<7;row++)
  for(int yy=0;yy<2;yy++)for(int xx=0;xx<2;xx++)
   assert((buffer[240*(23+2*row+yy)+x+xx]==PAPER)==((bits>>row)&1));
}

static void check_title(void){
 Shift empty={{0},0,0};
 title(0,&empty,initial());
 expect_title_column(10,127);  /* D */
 expect_title_column(22,56);   /* o */
 expect_title_column(32,125);  /* i */
 expect_title_column(36,124);  /* n */
 expect_title_column(46,4);    /* apostrophe tail */
 expect_title_column(48,3);    /* apostrophe tip */
 expect_title_column(57,127);  /* B */
 expect_title_column(69,56);   /* o */
 expect_title_column(79,124);  /* r */
 expect_title_column(87,28);   /* v */
 expect_title_column(99,56);   /* e */
 expect_title_column(109,124); /* r */
 expect_title_column(121,127); /* T crossbar and stem */
 expect_title_column(129,125); /* i */
 expect_title_column(137,120); /* middle of m */
 expect_title_column(151,24);  /* end of e */
 for(int x=153;x<168;x++)expect_title_column(x,0);
}

/* Pixel-exact comparison of every optimized edge shape with a scalar fill.
 * The sentinel surrounding the rectangle detects stray writes. */
static void fill_equivalence(void){
 static U expected[240*160];
 unsigned seed=31;
 for(int j=0;j<256;j++){
  seed=seed*1664525u+1013904223u;
  int x=j<32?j&1:(seed>>8)%240;
  int y=j<32?j>>1:(seed>>16)%160;
  int w=j<32?j/2:1+(seed%(240-x));
  int h=j<32?1:1+((seed>>12)%(160-y));
  U ink=(U)(seed>>16);
  for(int i=0;i<240*160;i++)buffer[i]=expected[i]=(U)(i*17u+seed);
  for(int row=y;row<y+h;row++)
   for(int col=x;col<x+w;col++)expected[row*240+col]=ink;
  box(x,y,w,h,ink);
  assert(!memcmp(buffer,expected,sizeof expected));
 }
}
/* Each shaded model must stay inside its tile; both pallet colors
 * have independently visible top, front and side faces. */
static void depth_art(void){
 for(int ok=0;ok<2;ok++)for(int corner=0;corner<4;corner++){
  int x=(corner&1)?224:0,y=(corner&2)?144:0;
  for(int i=0;i<240*160;i++)buffer[i]=0xffff;
  crate(x,y,ok);
  assert(buffer[y*240+x+5]==(ok?C(22,31,23):C(31,27,12)));
  assert(buffer[(y+7)*240+x+10]==(ok?MINT:C(30,16,4)));
  assert(buffer[(y+7)*240+x+13]==(ok?C(4,19,15):C(20,10,3)));
  assert(buffer[(y+15)*240+x+15]==MATTE);
  for(int row=0;row<160;row++)for(int col=0;col<240;col++)
   if(row<y||row>=y+16||col<x||col>=x+16)assert(buffer[row*240+col]==0xffff);
 }
 for(int z=0;z<5;z++)for(int i=0;i<70;i++){
  int x=9+(i%10)*16,y=23+(i/10)*16;
  for(int j=0;j<240*160;j++)buffer[j]=0xffff;
  shelf(i,z);
  assert(buffer[y*240+x+4]==C(16,21,25));
  assert(buffer[(y+5)*240+x+12]==C(8,12,17));
  assert(buffer[(y+8)*240+x+14]==C(4,7,12));
  for(int row=0;row<160;row++)for(int col=0;col<240;col++)
   if(row<y||row>=y+16||col<x||col>=x+16)assert(buffer[row*240+col]==0xffff);
 }
}
static void resident_continuity(void){
 unsigned seed=17;
 for(int j=0;j<1024;j++){
  B native[25],original[25];
  for(int i=0;i<25;i++){seed=seed*1664525u+1013904223u;native[i]=(B)(seed>>24);}
  memcpy(original,native,sizeof native);
  Suit suit=boreResidentLook(native);
  for(int i=0;i<6;i++)assert(suit.v[i]<limits[i]);
  assert(!memcmp(native,original,sizeof native));
  Run p;p.worn=suit;
  for(int id=0;id<LAYOUTS;id++){
   load(&p,id);
   assert(!memcmp(&p.worn,&suit,sizeof suit));
  }
 }
}
int main(int argc,char **argv){
 if(argc==2 && !strcmp(argv[1],"--annex")){
  for(int i=24;i<COUNT;i++)printf("%s\t%d\n",rooms[i],pars[i]);
  return 0;
 }
 if(argc==2 && !strcmp(argv[1],"--stockroom")){
  for(int i=COUNT;i<LAYOUTS;i++)printf("%s\t%d\n",rooms[i],pars[i]);
  return 0;
 }
 fill_equivalence();depth_art();resident_continuity();
 check_title();
 guide_detours();
 rewind_push();
 session_bests();
 mirror_deck();
 Run counter;
 counter.worn=initial();
 load(&counter,0);
 counter.shoved=123;
 board(&counter,0,1,0);
 expect_text(178,62,"123",PINK);
 counter.shoved=1000;
 board(&counter,0,0,0);
 expect_text(178,62,">999",PINK);
 board(&counter,0,1,0);cue(&counter,0);modal(&counter,0,0,0);
 for(int y=145;y<157;y++)for(int x=8;x<232;x++)assert(buffer[240*y+x]==MATTE);
 unsigned all=(1u<<COUNT)-1;
 Shift completed={{0},all,0};
 for(int i=0;i<COUNT;i++)completed.best[i]=pars[i];
 title(0,&completed,counter.worn);
 expect_text(78,8,"PERFECT SHIFT!",SUN);
 completed.clean=all;
 title(0,&completed,counter.worn);
 expect_text(78,8,"ALL CLEAN!",SUN);
 Suit test=initial();
 for(int r=0;r<6;r++){
  assert(test.v[r]<limits[r]);
  for(int i=0;i<limits[r];i++){
   test.v[r]=i;locker(&test,r);
   worker(224,144,-1,1,test);worker(0,0,1,1,test);
  }
 }
 int steps=0,hinted=0,warnings=0,rejoins=0,two_fixes=0,two_checked=0;
 Shift empty={{0},0,0},campaign={{0},0,0};
 assert(COUNT==30 && COUNT<32);
 for(int i=0;i<COUNT;i++)assert(next_goal(&empty,i)==(i+1)%COUNT);
 Shift goals={{0},0,0};
 for(int i=0;i<COUNT;i++)goals.best[i]=pars[i];
 goals.best[17]=0;
 for(int i=0;i<COUNT;i++)assert(next_goal(&goals,i)==17);
 goals.best[17]=pars[17];goals.gold=all&~(1u<<9);
 for(int i=0;i<COUNT;i++)assert(next_goal(&goals,i)==9);
 goals.gold=all;goals.clean=all&~(1u<<25);
 for(int i=0;i<COUNT;i++)assert(next_goal(&goals,i)==25);
 goals.clean=all;
 for(int i=0;i<COUNT;i++)assert(next_goal(&goals,i)==i);

 assert(LAYOUTS==36);
 for(int i=COUNT;i<LAYOUTS;i++){
  assert(next_goal(&empty,i)==(i+1==LAYOUTS?COUNT:i+1));
  assert(pars[i]==i);
  for(int j=0;j<i;j++){
   int diff=0,reflected=0;
   for(int k=0;k<70;k++){
    diff+=(rooms[i][k]=='#')!=(room_cell(j,k,0)=='#');
    reflected+=(rooms[i][k]=='#')!=(room_cell(j,k,1)=='#');
   }
   assert(diff && reflected);
  }
 }
 for(int i=0;i<LAYOUTS;i++){
  assert(strlen(rooms[i])==70 && strlen(paths[i])<=128 && strlen(titles[i])<=18);
  int seats=0,pads=0;
  for(int j=0;j<70;j++){
   if(j/10==0 || j/10==6 || j%10==0 || j%10==9)assert(rooms[i][j]=='#');
   seats+=rooms[i][j]=='@';pads+=rooms[i][j]=='.';
  }
  Run p;p.worn=initial();load(&p,i);
  int start=p.pos,remain=p.left;
  assert(seats==1 && p.left==pads && p.left>0);
  if(i>=COUNT)assert(pads==5);
  if(i>=24)assert(pads>=4 && pars[i]>pars[i-1]);
  B old[70];memcpy(old,p.has,sizeof(old));
  title(i,&empty,p.worn);title(i,&completed,p.worn);
  board(&p,i,1,0);modal(&p,i,1,0);
  int bay_fixes=0;
  for(const char *s=paths[i];*s;s++){
   Guide g;
   assert(p.left && !blocked(&p) && guide(&p,&g));
   if(p.has[p.pos+direction(*s)]){
    rejoins+=audit_rejoins(&p);
    bay_fixes+=audit_two_rejoins(&p,&two_checked);
   }
   board(&p,i,1,0);cue(&p,1);
   assert(play(&p,pad(direction(*s))));steps++;
  }
  assert(bay_fixes>0);two_fixes+=bay_fixes;
  assert(!p.left && p.shoved==pars[i]);
  assert(finish_bay(&campaign,&p)==0 && campaign.best[i]==pars[i]);
  board(&p,i,1,0);modal(&p,i,0,0);
  hinted+=follow(i);
  while(p.n)assert(play(&p,A));
  assert(p.pos==start && p.left==remain && p.shoved==0 && !memcmp(old,p.has,sizeof(old)));
  assert(play(&p,A)==0);
  unsigned seed=1733;
  for(int t=0;t<8000;t++){
   seed=seed*1664525+1013904223;
   play(&p,(seed>>29)==0?A:RIGHT<<((seed>>25)&3));
   int left=0,c=0;
   for(int k=0;k<70;k++)if(p.has[k]){c++;assert(!p.wall[k] && p.pos!=k);left+=!p.goal[k];}
   assert(!p.wall[p.pos] && c==remain && left==p.left && p.n>=0 && p.n<=128);
   if(t%23==0){
    Guide g;
    if(blocked(&p)){assert(!guide(&p,&g));warnings++;}
    cue(&p,1);
   }
  }
 }
 for(int i=0;i<LAYOUTS;i++)assert(campaign.best[i]==pars[i]);
 assert(warnings>0 && rejoins>0);
 printf("%d one-push rejoins verified across all bays. ",rejoins);
 printf("%d two-push recoveries from %d legal detours across all bays. ",two_fixes,two_checked);
 printf("%d solutions, %d moves and undos, %d guided moves, %d warning checks, %d mixed actions passed\n",
        LAYOUTS,steps,hinted,warnings,8000*LAYOUTS);
}
