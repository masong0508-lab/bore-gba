/* Host replay tests for the EP9 rounds. Run with
   cc -O2 -Wall -Wextra -Werror test_ep9_games.c -o /tmp/test_ep9_games */
#include <assert.h>
#include <stdio.h>
#include <string.h>
enum { INK,DEEP,BLUE,SKY,ICE,WHITE,GOLD,ORANGE,RED,PINK,PURPLE,TEAL,
       MINT,GREEN,SKIN,BROWN,GRAY,SLATE };
static int frames,calls,buttons[2400],checks,draws;
static int tap,samples;
static unsigned char signalView[160][240];
static int capture,errorColumn,shownErrors;
static void rect(int x,int y,int w,int h,int c){
    if(!calls++)assert(!x&&!y&&w==240&&h==160);
    assert(w>=0&&h>=0&&c>=INK&&c<=SLATE);
    if(capture){
        assert(x>=0&&x+w<=240&&y>=0&&y+h<=160);
        for(int j=y;j<y+h;j++)memset(signalView[j]+x,c,w);
    }
}
static void txt(int x,int y,const char *s,int c){
    assert(x>=0&&y>=0&&x+6*(int)strlen(s)<=240&&y+7<=160&&c>=INK&&c<=SLATE);
    if(capture&&y==5&&!strcmp(s,"ERRORS"))errorColumn=x+36;
}
static void num(int x,int y,int n,int c){
    assert(x>=0&&y>=0&&x+12<=240&&y+7<=160&&n>=0&&n<=99&&c>=INK&&c<=SLATE);
    if(capture&&y==5&&errorColumn&&x>=errorColumn&&x<=errorColumn+12)shownErrors=n;
}
static void person(int x,int y,int look,int step){
    assert(x>=8&&x<=232&&y>=25&&y<160&&look>=0&&look<=2&&step>=0);
}
static void dog(int x,int y,int step){person(x,y,0,step);}
static int keys(void){
    /* A very short B tap that only exists between the two draw passes. */
    if(tap&&frames==27&&++samples==2)return 2;
    return buttons[frames];
}
static void present(void){
    assert(calls>20&&calls<280);
    calls=0;draws++;
    frames++;
    assert(frames<2400);
}
#include "ep9_games.h"

static void setup(void){
    memset(buttons,0,sizeof buttons);frames=tap=samples=0;
    buttons[0]=1; /* A already held from the city menu */
    buttons[2]=1; /* explicit press after release */
}
static void check(int id,int level,int want){
    int score=0,total=0,got=game(id,level,0,&score,&total);
    if(got!=want)fprintf(stderr,"game %d level %d got %d instead of %d at frame %d\n",
                         id,level,got,want,frames);
    assert(got==want);
    if(got>=0)assert(score>=0&&score<=total&&total>0);
    checks++;
}
/* Breadth-first search for the next delivery. Confirm the entire
   district is connected, including streets outside this route. */
static int step(int start,int goal){
    int queue[28]={start},first[28]={0},head=0,tail=1;
    first[start]=-1;
    while(head<tail){
        int a=queue[head++];
        int next[]={a+1,a-1,a-7,a+7};
        int legal[]={a%7<6,a%7>0,mg_link(a%7,a/7-1),mg_link(a%7,a/7)};
        for(int k=0;k<4;k++)if(legal[k]&&!first[next[k]]){
            first[next[k]]=a==start?16<<k:first[a];
            queue[tail++]=next[k];
        }
    }
    assert(tail==28&&first[goal]>0);
    return first[goal];
}
/* Build independent table-service replay input from the authored
 * ticket chart; never ask the production planner for a route. */
static void cafe_walk(int*at,int dest,int*t){
    while(*at!=dest){
        int key=*at/4<dest/4?128:*at/4>dest/4?64:*at%4<dest%4?16:32;
        for(int i=0;i<6;i++)buttons[(*t)++]=key;
        *at+=key==128?4:key==64?-4:key==16?1:-1;
    }
}
static void cafe_orders(void){
    static const int table[]={4,7,10};
    static const unsigned char charts[3][10]={
        {0,2,1,0,1,2,0,2,1,2},
        {1,0,2,1,2,0,1,0,2,0},
        {2,1,0,2,0,1,2,1,0,1}
    };
    int cases=0;
    for(int level=0;level<3;level++)for(int timetable=0;timetable<12;timetable++){
        setup();int at=1,t=4,score=-1,total=-1;
        for(int i=0;i<6+2*level;i++){
            cafe_walk(&at,1,&t);buttons[t++]=1;t++;
            cafe_walk(&at,table[charts[timetable%3][(i+2*level)%10]],&t);
            buttons[t++]=1;t++;
        }
        capture=1;
        assert(game(4,level,(unsigned)timetable,&score,&total)==MG_GREAT);
        capture=0;
        assert(total==6+2*level&&score==total);cases++;
    }
    /* Press A during the final tick of every delivery walk. The real
       frame loop must collect at the exact destination, never twice. */
    for(int level=0;level<3;level++)for(int timetable=0;timetable<12;timetable++){
        setup();int at=1,t=4,score=-1,total=-1;
        for(int i=0;i<6+2*level;i++){
            cafe_walk(&at,1,&t);buttons[t++]=1;t++;
            cafe_walk(&at,table[charts[timetable%3][(i+2*level)%10]],&t);
            buttons[t-1]|=1;t+=2;
        }
        capture=1;
        assert(game(4,level,(unsigned)timetable,&score,&total)==MG_GREAT);
        capture=0;assert(score==total&&total==6+2*level);cases++;
    }
    /* Miss an order without picking anything up; then recover. */
    for(int level=0;level<3;level++){
        setup();int at=1,t=4+120-22*level,score=-1,total=-1;
        for(int i=1;i<6+2*level;i++){
            cafe_walk(&at,1,&t);buttons[t++]=1;t++;
            cafe_walk(&at,table[charts[0][(i+2*level)%10]],&t);
            buttons[t++]=1;t++;
        }
        assert(game(4,level,0,&score,&total)==MG_CLEAR&&score==total-1);
        MgRound r={.level=level,.total=6+2*level,.goal=4,.budget=120-22*level,.x=0,.y=0};
        int before=r.budget;
        assert(mg_cafe_step(&r,0,1)==MG_PLAY&&r.budget==before-9&&!r.points&&!r.score);
        r.x=1;assert(mg_cafe_step(&r,0,1)==MG_PLAY&&r.points&&!r.score);
        assert(mg_cafe_step(&r,0,1)==MG_PLAY&&r.points&&!r.score);
        cases++;
    }
    /* Late arrival, early tap, and expiration use the real step routine. */
    for(int at=0;at<12;at++)for(int dir=0;dir<4;dir++)for(int edge=1;edge<=5;edge++){
        int dx=(int[]){1,-1,0,0}[dir],dy=(int[]){0,0,1,-1}[dir];
        int x=at%4+dx,y=at/4+dy;if(x<0||x>3||y<0||y>2)continue;
        MgRound r={.total=6,.goal=4,.budget=120,.x=at%4,.y=at/4,.dx=dx,.dy=dy,.move=edge};
        int target=x+4*y==1;
        assert(mg_cafe_step(&r,0,1)==MG_PLAY);
        while(r.move)assert(mg_cafe_step(&r,0,0)==MG_PLAY);
        assert(r.x==x&&r.y==y&&!r.jumpBuffer&&!r.score);
        assert(r.points==(target&&edge>=4));
        if(edge>=4)assert(r.event==(target?1:0)&&r.flash>0);
        if(edge==4){
            r=(MgRound){.total=6,.goal=4,.budget=1,.x=at%4,.y=at/4,.dx=dx,.dy=dy,.move=4};
            assert(mg_cafe_step(&r,0,1)==MG_PLAY&&r.misses==1&&!r.jumpBuffer);
            assert(mg_cafe_step(&r,0,0)==MG_PLAY&&!r.points&&!r.score);
        }
    }
    printf("Cafe Table Service: %d full, buffered and partial real-controller shifts; exact arrival, wrong-station and expired-ticket guards passed\n",cases);
}
static void check_inactive_turnout(void){
    /* Both levers can be set before selecting that side of the junction.
       Check that changing the inactive right lever changes its diagram. */
    MgRound g={.total=6,.budget=120};
    unsigned char right[40][80];
    capture=1;calls=0;mg_signals(&g);
    for(int y=0;y<40;y++)memcpy(right[y],signalView[72+y]+136,80);
    assert(mg_dispatch(&g,16)==MG_PLAY);mg_signals(&g);
    int changed=0;
    for(int y=0;y<40;y++)changed|=memcmp(right[y],signalView[72+y]+136,80)!=0;
    assert(changed);
    assert(mg_dispatch(&g,1)==MG_PLAY); /* platform 1, timetable asked for 3 */
    for(int i=0;i<21;i++)assert(mg_dispatch(&g,0)==MG_PLAY);
    shownErrors=-1;mg_common(&g,3);assert(shownErrors==1);
    capture=0;calls=0;
}
/* Independently authored fixture schedules. Drive the actual frame loop
 * for all twelve timetable positions and all three difficulties. */
static void rotating_courses(void){
 static const unsigned char lanes[3][20]={
  {0,2,3,1,2,0,1,3,0,3,2,2,1,0,3,1,0,2,1,3},
  {3,1,0,2,1,3,2,0,2,1,1,3,0,2,3,0,1,2,0,3},
  {1,3,2,0,3,1,0,2,0,2,3,1,2,0,1,3,2,1,3,0}};
 static const unsigned char swing[3][8]={{0,0,0,4,0,0,5,0},{0,3,0,0,5,0,2,0},{0,0,4,0,2,5,0,0}};
 static const unsigned char discs[3][18]={
  {1,0,2,0,1,2,0,1,0,2,1,0,2,1,0,1,2,0},
  {0,2,0,1,0,2,1,0,1,0,2,0,1,2,0,2,1,0},
  {2,1,0,2,0,1,0,1,2,0,2,1,0,1,0,2,0,1}};
 static const unsigned char stops[3][12]={
  {4,23,13,1,26,14,5,21,12,15,6,22},
  {17,9,26,2,25,7,27,5,15,4,22,1},
  {4,11,24,5,12,21,6,25,2,27,9,13}};
 int routes=0,great=0;
 for(int day=0;day<12;day++)for(int level=0;level<3;level++){
  int set=day%3,score=0,total=0;
  MgRound g={.level=level,.timetable=day};
  assert(mg_set(&g)==set);
  setup();
  for(int i=0;i<12+4*level;i++){
   int beat=58+i*(25-4*level)+swing[set][i&7],lane=lanes[set][(i+3*level)%20];
   assert(mg_beat(&g,i)==beat&&mg_stage_lane(&g,i)==lane);
   buttons[3+beat]=(int[]){32,64,16,1}[lane];
  }
  assert(game(0,level,(unsigned)day,&score,&total)==MG_GREAT&&score==total&&total==12+4*level);routes++;
  setup();
  for(int i=0;i<10+4*level;i++){
   int kind=discs[set][(i+2*level)%18],due=72+i*(42-4*level)+((i+set)%3==1?4:0);
   assert(mg_disc(&g,i)==kind&&mg_due(&g,i)==due);
   if(kind)buttons[3+due-15]=i&1?1:64;
  }
  assert(game(1,level,(unsigned)day,&score,&total)==MG_GREAT&&score==total&&total==10+4*level);routes++;
  setup();int at=0,t=3;unsigned seen=0;
  for(int i=0;i<4+2*level;i++){
   int dest=stops[set][i+2*level];assert(mg_stop(&g,i)==dest&&dest>0&&dest<28&&!(seen&(1u<<dest)));
   seen|=1u<<dest;
   while(at!=dest){
    int key=step(at,dest);
    assert(t+8<2400);
    for(int tick=0;tick<8;tick++)buttons[t++]=key;
    at+=key==16?1:key==32?-1:key==64?-7:7;
   }
  }
  int grade=game(2,level,(unsigned)day,&score,&total);
  assert(grade>=MG_CLEAR&&score==total&&total==4+2*level);
  great+=grade==MG_GREAT;routes++;
 }
 printf("Rotating EP9 courses: %d full controller routes over all timetable positions and difficulties; %d/36 courier routes graded GREAT\n",routes,great);
}
int main(void){
    check_inactive_turnout();
    rotating_courses();
    cafe_orders();
    for(int level=0;level<3;level++){
        for(int id=0;id<5;id++){
            setup();buttons[1]=2;check(id,level,-1);
            setup();buttons[45]=2;check(id,level,-1);
            setup();tap=1;check(id,level,-1);assert(frames==28);
            setup();check(id,level,0);
        }
        MgRound g={.level=level};
        for(int partial=0;partial<2;partial++){
            setup();
            for(int i=partial*2;i<12+4*level;i++){
                int lane=mg_lane(level,i);
                buttons[3+mg_beat(&g,i)]=(int[]){32,64,16,1}[lane];
            }
            check(0,level,2-partial);
            setup();
            int skipped=0;
            for(int i=0;i<10+4*level;i++)if(mg_disc(&g,i)){
                if(partial&&skipped<2){skipped++;continue;}
                buttons[3+mg_due(&g,i)-15]=i&1?1:64;
            }
            check(1,level,2-partial);
            setup();
            int t=3+(partial?200:0),at=0;
            for(int i=0;i<4+2*level;i++){
                int stop=mg_stop(&g,i);
                while(at!=stop){
                    int key=step(at,stop);
                    for(int tick=0;tick<8;tick++)buttons[t++]=key;
                    at+=key==16?1:key==32?-1:key==64?-7:7;
                }
            }
            check(2,level,2-partial);
        }
        /* Read the opening timetable as a driver would. Platform 1 is the
           outer left rail, platform 4 the outer right rail. */
        static const int platform[3][10]={
            {3,1,4,2,3,4}, {2,3,4,1,2,4,3,2}, {1,2,4,3,2,1,3,1,4,2}
        };
        for(int mistakes=0;mistakes<=2;mistakes++){
            setup();
            int side=0,point[2]={0,0};
            for(int i=0;i<6+2*level;i++){
                int target=platform[level][i]-1;
                if(i<mistakes)target^=1;
                int wantedSide=target/2,wantedPoint=target%2;
                int t=5+i*24;
                if(side!=wantedSide)buttons[t]=64;
                if(point[wantedSide]!=wantedPoint)buttons[t+2]=wantedSide?16:32;
                side=wantedSide;point[side]=wantedPoint;
                buttons[t+4]=1;
            }
            check(3,level,2-mistakes);
        }
        setup();
        int side=0,point[2]={0,0},total=6+2*level;
        int period=(int[]){120,96,72}[level];
        for(int i=0;i<total;i++){
            int t=2+(1+i)*period,target=platform[level][i]-1;
            int branch=target/2;
            if(point[branch]!=target%2)buttons[t-2]=buttons[t-1]=branch?16:32;
            if(side!=branch)buttons[t]=64; /* last instant before auto-departure */
            side=branch;point[branch]=target%2;
        }
        check(3,level,2);assert(frames==2+total*period);
    }
    setup();check(5,0,-1);assert(!frames);
    setup();check(3,3,-1);assert(!frames);
    printf("EP9 rounds: %d controller replays, %d complete frames\n",checks,draws);
    return 0;
}
