/* Verify free hints from every cell, stop count and switch position by
   independently relaxing the reverse distances, without a queue. */
static void line_distances(void){
 int checked=0;
 for(int i=0;i<LINE_COUNT;i++){
  const LineRoute *r=&nightRoutes[i];
  int dist[LINE_HOME+1],edges[LINE_HOME][5];
  assert(r->par+2<=LINE_LIMIT);
  for(int p=0;p<30;p++){
   char c=r->map[(p/6)*2][(p%6)*2];
   if(p==r->start)assert(c=='S');
   for(int j=0;j<4;j++)if(r->stop[j]==p)assert(c=="123H"[j]);
  }
  dist[LINE_HOME]=0;
  for(int s=0;s<LINE_HOME;s++){
   dist[s]=999;
   for(int a=1;a<=5;a++){
    int to=lineStep(r,s,a);
    assert(to>=0&&to<=LINE_HOME);
    edges[s][a-1]=to;
    if(a==5)assert(to==(i<2?s:(s^1)));
    else if(to<LINE_HOME)assert((s&1)==(to&1)&&(to&6)>=(s&6));
   }
  }
  for(int pass=0;pass<LINE_HOME;pass++){
   int changed=0;
   for(int s=0;s<LINE_HOME;s++)for(int a=0;a<5;a++){
    int d=dist[edges[s][a]]+1;
    if(d<dist[s]){dist[s]=d;changed=1;}
   }
   if(!changed)break;
  }
  assert(dist[8*r->start]==r->par);
  for(int s=0;s<LINE_HOME;s++){
   int length,key=lineHint(r,s,&length);
   if(dist[s]==999)assert(!key&&!length);
   else{
    assert(key>=1&&key<=5&&length==dist[s]);
    assert(dist[edges[s][key-1]]==length-1);
   }
   checked++;
  }
  int n;
  assert(!lineHint(r,LINE_HOME,&n)&&!n);
  assert(lineStep(r,LINE_HOME,LINE_RIGHT)==LINE_HOME);
 }
 assert(checked==1440);
}
static void night_line_tests(void){
 static const char *const paths[6][3]={
  {"RLDRU","RLUDRU","RLRLDRU"},
  {"ULDURDL","ULDURDRL","RLULDURDL"},
  {"UARDULRD","UARDULRAD","UDUARDULRD"},
  {"RURLALRARD","RURLARLRARD","RLRURLALRARD"},
  {"URALDULDARUR","URALUDULDARUR","LRURALDULDARUR"},
  {"URLARDALUARDULD","URLARDALURARDULD","URLRLARDALUARDULD"}
 };
 line_distances();
 /* Passing 2 before 1 leaves 2 uncollected. Bay Lights collects 2 and
    3 on one southbound glide. Midnight crosses H mid-track on its last
    move, but an earlier pass over that same H must keep moving. */
 assert(lineStep(&nightRoutes[0],8*19,LINE_DOWN)==8*25);
 assert(lineStep(&nightRoutes[4],2+1,LINE_DOWN)==8*24+6+1);
 assert(lineStep(&nightRoutes[5],8*3+6+1,LINE_DOWN)==LINE_HOME);
 assert(lineStep(&nightRoutes[5],8*3+1,LINE_DOWN)==8*15+1);
 for(int i=0;i<6;i++)for(int extra=0;extra<3;extra++){
  Life s={.day=extra==1?31:9,.phase=3,.cash=6,.bond=3,.pet=1,.flat=3,
          .won={2,1,3},.end=extra==1,.native=1,.resumeStop=6},want=s;
  int k[96]={512},n=1;
  for(int j=0;j<i;j++)k[n++]=128;
  k[n++]=1;
  /* Traverse all six courses with real keypad input through the desk.
     Undo the first two turns (including a gate toggle on Twin Keys). */
  const char *path=paths[i][extra];
  assert((int)strlen(path)==nightRoutes[i].par+extra);
  for(int j=0;path[j];j++){
   int key=path[j]=='R'?16:path[j]=='L'?32:path[j]=='U'?64:path[j]=='D'?128:1;
   k[n++]=256;k[n++]=key;
   if(j==1){
    int first=k[n-3];
    k[n++]=512;k[n++]=512;k[n++]=first;k[n++]=key;
   }
  }
  k[n++]=8; /* A finished board cannot reset or pay twice. */
  k[n++]=extra?2:1;
  inputs(k,n);visitStop(&s,5);
  want.day=extra==1?31:10;want.phase=0;
  want.cash+=(extra?6:9)+3*(i/2)+(extra==1?5:0);
  assert(used==count&&!memcmp(&want,&s,sizeof s));
  assert(screen_has(extra?"LINE CLEAR":"GOLD / RIGHT ON TIME"));
 }
 Life s={.day=9,.phase=1,.cash=62,.won={2,1,3},.end=1,.resumeStop=6},before=s;
 inputs((int[]){512,64,2},3);visitStop(&s,5);
 assert(used==count&&!memcmp(&s,&before,sizeof s)&&screen_has("MIDNIGHT"));
 inputs((int[]){512,1,16,32,16,32,16,32,16,1,16,2},12);visitStop(&s,5);
 assert(used==count&&!memcmp(&s,&before,sizeof s)&&screen_has("NO TURNS LEFT"));
 inputs((int[]){512,1,16,32,16,32,16,32,256,2},10);visitStop(&s,5);
 assert(used==count&&!memcmp(&s,&before,sizeof s)&&screen_has("TOO FEW TURNS"));
 inputs((int[]){512,1,256,2},4);visitStop(&s,5);
 assert(used==count&&!memcmp(&s,&before,sizeof s)&&screen_has("TRY")&&screen_has("RIGHT"));
 inputs((int[]){512,128,128,1,1,2},6);visitStop(&s,5);
 assert(used==count&&!memcmp(&s,&before,sizeof s)&&screen_has("PINK GATES OPEN"));
 /* Reset a partly played line, then try an empty undo, an inactive
    switch and a blocked slide. All are free. Only ten cash fits. */
 inputs((int[]){512,1,128,16,8,512,1,32,16,32,128,16,64,1},14);visitStop(&s,5);
 before.phase++;before.cash=63;
 assert(used==count&&!memcmp(&s,&before,sizeof s)&&screen_has("GOLD / RIGHT ON TIME"));
 assert(strstr(lines[114],"10"));
 /* A full wallet still advances exactly one phase on success. */
 inputs((int[]){512,1,16,32,128,16,64,2},8);visitStop(&s,5);
 before.phase++;
 assert(used==count&&!memcmp(&s,&before,sizeof s)&&strstr(lines[114],"0"));
 puts("Night Line: 1440 hint states, six routes at par and both spare-turn limits, undo, reset, blocked moves, cancel and capped pay passed");
}
