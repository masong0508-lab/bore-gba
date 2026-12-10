/* Host replay tests for the three EP9 rounds. Run with
   cc -O2 -Wall -Wextra -Werror test_ep9_games.c -o /tmp/test_ep9_games */
#include <assert.h>
#include <stdio.h>
#include <string.h>
enum { INK,DEEP,BLUE,SKY,ICE,WHITE,GOLD,ORANGE,RED,PINK,PURPLE,TEAL,
       MINT,GREEN,SKIN,BROWN,GRAY,SLATE };
static int frames,calls,buttons[2400],checks,draws;
static int tap,samples;
static void rect(int x,int y,int w,int h,int c){
    if(!calls++)assert(!x&&!y&&w==240&&h==160);
    assert(w>=0&&h>=0&&c>=INK&&c<=SLATE);
}
static void txt(int x,int y,const char *s,int c){
    assert(x>=0&&y>=0&&x+6*(int)strlen(s)<=240&&y+7<=160&&c>=INK&&c<=SLATE);
}
static void num(int x,int y,int n,int c){
    assert(x>=0&&y>=0&&x+12<=240&&y+7<=160&&n>=0&&n<=99&&c>=INK&&c<=SLATE);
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
    int got=game(id,level);
    if(got!=want)fprintf(stderr,"game %d level %d got %d instead of %d at frame %d\n",
                         id,level,got,want,frames);
    assert(got==want);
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
int main(void){
    for(int level=0;level<3;level++){
        for(int id=0;id<3;id++){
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
    }
    printf("EP9 rounds: %d controller replays, %d complete frames\n",checks,draws);
    return 0;
}
