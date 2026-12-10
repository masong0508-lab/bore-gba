/* EP9 arcade. All round state is stack-local. Game time advances only
   after the matching picture has actually been presented. */
enum { MG_PLAY=-2, MG_CANCEL=-1, MG_MISS=0, MG_CLEAR=1, MG_GREAT=2 };
typedef struct {
    int level, frame, total, goal, score;
    int flash, event, streak, best, misses, lane;
    int jump, lives, disc, jumpBuffer;
    int x, y, dx, dy, move, seconds, budget, cooldown;
} MgRound;

static int mg_abs(int x){return x<0?-x:x;}
static void mg_common(const MgRound *g,int id){
    static const char *const labels[]={"STAGE","FETCH","COURIER"};
    static const char *const tips[]={"D PAD OR A ON THE LINE","A OR UP  JUMP","D PAD  MOVE TO GOLD"};
    rect(0,0,240,17,INK);
    rect(0,17,240,1,id==0?PINK:id==1?MINT:GOLD);
    txt(6,5,labels[id],WHITE);
    txt(66,5,id==0?"HITS":id==1?"DISCS":"DROPS",ICE);
    num(103,5,g->score,GOLD);
    txt(119,5,"OF",SLATE);
    num(137,5,g->total,WHITE);
    txt(175,5,id==2?"TIME":"GOAL",ICE);
    num(208,5,id==2?g->seconds:g->goal,id==2&&g->seconds<=5?RED:MINT);
    rect(0,144,240,16,INK);
    txt(7,149,tips[id],WHITE);
    txt(195,149,"B BACK",GRAY);
}
static void mg_intro(int id){
    static const char *const name[]={"STAGE","FETCH","COURIER"};
    static const char *const first[]={"MATCH THE FALLING ARROW OR A","JUMP THE FENCES WITH A OR UP","FOLLOW THE ROADS WITH THE D PAD"};
    static const char *const second[]={"TAP AT THE STRIPE FOR A HIT","CATCH HIGH AND LOW DISCS","REACH EACH GOLD MAILBOX"};
    static const char *const third[]={"CHAIN HITS FOR A GREAT SHOW","THREE CRASHES END YOUR RUN","CARS COST TIME   BLUE NEXT"};
    int c=id==0?PINK:id==1?MINT:GOLD;
    rect(16,40,212,94,INK);
    rect(13,36,212,94,c);
    rect(15,38,208,90,DEEP);
    txt(25,46,name[id],c);
    txt(25,62,first[id],WHITE);
    txt(25,75,second[id],WHITE);
    txt(25,88,third[id],ICE);
    rect(25,102,188,1,SLATE);
    txt(25,111,"A PLAY",GOLD);
    txt(176,111,"B BACK",GRAY);
}

/* Stage. The authored chart plays at three tempos. Edge-triggered input
   prevents holding one lane or mashing chords through the whole song. */
static int mg_beat(const MgRound *g,int i){
    static const unsigned char swing[]={0,0,0,4,0,0,5,0};
    return 58+i*(25-4*g->level)+swing[i&7];
}
static int mg_lane(int level,int i){
    static const unsigned char song[]={0,2,3,1,2,0,1,3,0,3,2,2,1,0,3,1,0,2,1,3};
    return song[(i+3*level)%20];
}
static void mg_note(int x,int y,int lane,int c){
    rect(x-10,y-6,20,13,INK);
    rect(x-9,y-5,18,11,c);
    if(lane==3){txt(x-3,y-3,"A",INK);return;}
    if(lane==1){
        rect(x-1,y-3,3,8,INK);
        for(int i=0;i<3;i++)rect(x-i-1,y+i-4,3+2*i,1,INK);
    }else{
        int s=lane==0?-1:1;
        rect(x-5,y-1,11,3,INK);
        for(int i=0;i<3;i++)rect(x+s*(5-i*2)-(s<0?0:1),y-1-i,2,3+2*i,INK);
    }
}
static void mg_stage(const MgRound *g){
    static const int cols[]={MINT,SKY,GOLD,PINK};
    int t=g->frame;
    rect(0,0,240,160,DEEP);
    /* Spotlights and a dancing audience behind the performer. */
    for(int i=0;i<7;i++){
        rect(9+4*i,20+9*i,14+3*i,9,BLUE);
        rect(83-7*i,20+9*i,14+3*i,9,PURPLE);
    }
    for(int i=0;i<3;i++){
        int x=10+32*i;
        rect(x,20,16,5,INK);rect(x+2,25,12,2,cols[(i+t/12)&3]);
    }
    for(int i=0;i<11;i++){
        int h=4+((i*11+t/4)&15);
        rect(3+i*10,88-h,7,h,SLATE);
        rect(3+i*10,87-h,7,2,cols[i&3]);
    }
    rect(0,89,113,54,INK);rect(0,89,113,3,PINK);
    for(int i=0;i<10;i++){
        int y=101+((t/6+i*3)&3);
        rect(i*12,y,9,9,PURPLE);rect(i*12+3,y-4,3,5,PURPLE);
    }
    person(56,90-((t/6)&1)*3,0,t);
    person(23,93,1,t+12);
    person(88,93,2,t+6);
    txt(8,116,"CHAIN",ICE);num(49,116,g->streak,WHITE);
    if(g->flash){
        static const char *const call[]={"MISS","HIT","PERFECT","WRONG KEY"};
        txt(8,130,call[g->event],g->event==1||g->event==2?GOLD:RED);
    }
    rect(112,18,4,126,INK);
    for(int i=0;i<4;i++){
        int x=129+29*i;
        if(g->flash&&i==g->lane)rect(x-13,108,27,18,BLUE);
        for(int j=0;j<8;j++)rect(x-14,19+j*16,2,10,INK);
        for(int j=0;j<6;j++)rect(x-1,19+j*16+((2*t)&15),2,2,SLATE);
        rect(x-13,114,27,2,cols[i]);
        mg_note(x,133,i,SLATE);
    }
    for(int i=g->score+g->misses;i<g->total;i++){
        int dy=mg_beat(g,i)-t;
        if(dy>49)break;
        int lane=mg_lane(g->level,i);
        mg_note(129+29*lane,115-2*dy,lane,cols[lane]);
    }
}
static int mg_tap(MgRound *g,int press){
    static const int keysForLane[]={32,64,16,1};
    int i=g->score+g->misses,delta=mg_beat(g,i)-g->frame;
    int window=6-g->level;
    if(g->flash)g->flash--;
    int key=press&(1|16|32|64|128);
    if(delta < -window || (key && delta<=window)){
        int lane=mg_lane(g->level,i);
        g->lane=lane;g->flash=15;
        if(delta>=-window&&key==keysForLane[lane]){
            g->score++;g->streak++;
            if(g->streak>g->best)g->best=g->streak;
            g->event=mg_abs(delta)<=3?2:1;
        }else{
            g->event=key?3:0;
            g->streak=0;g->misses++;
        }
        if(i+1==g->total)
            return g->score<g->goal?MG_MISS:
                g->score>=g->total-1&&g->best>=g->total/2?MG_GREAT:MG_CLEAR;
    }
    return MG_PLAY;
}

/* Fetch. Some floating discs have no fence. Running underneath these
   is safe but misses the disc. Start a jump up to four ticks before landing. */
static int mg_disc(const MgRound *g,int i){
    static const unsigned char chart[]={1,0,2,0,1,2,0,1,0,2,1,0,2,1,0,1,2,0};
    return chart[(i+g->level*2)%18];
}
static int mg_due(const MgRound *g,int i){
    return 72+i*(42-g->level*4)+(i%3==1?4:0);
}
static int mg_height(int jump){return jump*(30-jump)*37/225;}
static void mg_fetch(const MgRound *g){
    int t=g->frame;
    rect(0,0,240,160,SKY);
    rect(194,29,20,20,GOLD);rect(197,26,14,26,GOLD);
    for(int i=0;i<3;i++){
        int x=264-((i*94+t/6)%282);
        rect(x-22,39,42,6,WHITE);rect(x-11,33,22,6,WHITE);
    }
    rect(0,84,240,51,TEAL);
    for(int i=0;i<6;i++){
        int x=266-((i*48+t/2)%288),h=56+((i*15)&15);
        rect(x-3,h,6,43,BROWN);
        rect(x-12,h-6,24,26,GREEN);rect(x-17,h,34,14,GREEN);
        rect(x-8,h-10,16,10,MINT);
    }
    rect(0,105,240,33,GREEN);
    rect(0,132,240,12,BROWN);rect(0,130,240,4,MINT);
    for(int i=0;i<8;i++){
        int x=245-((32*i+t*2)&255);
        rect(x,137,10,2,ORANGE);rect(x+2,112,4,3,TEAL);
    }
    for(int i=0;i<3;i++){
        int x=8+i*14,c=i<g->lives?RED:SLATE;
        rect(x,26,10,4,c);rect(x+2,30,6,2,c);rect(x+4,32,2,2,c);
        rect(x+1,24,3,2,c);rect(x+6,24,3,2,c);
    }
    for(int i=0;i<g->total;i++){
        int x=44+2*(mg_due(g,i)-t);
        if(x>250)break;
        if(x< -10)continue;
        int kind=mg_disc(g,i);
        if(kind==1){
            rect(x-6,113,3,17,BROWN);rect(x+3,113,3,17,BROWN);
            rect(x-8,113,16,7,RED);rect(x-6,115,4,3,WHITE);rect(x+2,115,4,3,WHITE);
        }
        if(g->disc>i)continue;
        int y=kind?89:123;
        rect(x-8,y-2,16,6,INK);rect(x-6,y-4,12,8,INK);
        rect(x-7,y-1,14,4,ORANGE);rect(x-5,y-3,10,4,GOLD);
        rect(x-4,y-2,5,1,WHITE);
    }
    int rise=mg_height(g->jump);
    rect(34,130,20,2,TEAL);
    dog(44,130-rise,t);
    if(g->flash)txt(28,69,g->event?"GOT IT":"OUCH",g->event?INK:RED);
}
static int mg_run(MgRound *g,int press){
    if(g->flash)g->flash--;
    int i=g->disc;
    if(g->frame==mg_due(g,i)){
        int kind=mg_disc(g,i),h=mg_height(g->jump);
        if(kind==1&&h<17){g->lives--;g->flash=18;g->event=0;}
        else if(kind?h>=23:h<=10){g->score++;g->flash=13;g->event=1;}
        g->disc++;
        if(!g->lives)return MG_MISS;
        if(g->disc==g->total)return g->score<g->goal?MG_MISS:
            g->score>=g->total-1&&g->lives==3?MG_GREAT:MG_CLEAR;
    }
    if(press&(1|64))g->jumpBuffer=5;
    if(g->jump&&++g->jump>=30)g->jump=0;
    if(g->jumpBuffer){g->jumpBuffer--;if(!g->jump){g->jump=1;g->jumpBuffer=0;}}
    return MG_PLAY;
}

/* Courier. Seven by four intersections. Each cross-town street is open.
   The connecting north/south roads have different gaps in each district. */
static int mg_link(int x,int y){
    static const unsigned char cross[]={0x5b,0x6d,0x57};
    return y>=0&&y<3&&((cross[y]>>x)&1);
}
static int mg_stop(const MgRound *g,int n){
    static const unsigned char stops[]={4,23,13,1,26,14,5,21,12,15,6,22};
    return stops[n+g->level*2];
}
static int mg_car(const MgRound *g,int j){
    int v=(g->frame+(g->level==2?g->frame/2:0)+j*91+36)&255;
    return j&1?248-v:v-8;
}
static int mg_x(const MgRound *g){return 21+32*g->x+g->dx*g->move*4;}
static int mg_y(const MgRound *g){return 34+32*g->y+g->dy*g->move*4;}
static void mg_city(const MgRound *g){
    rect(0,0,240,160,DEEP);
    for(int y=0;y<3;y++){
        int top=34+32*y;
        for(int x=0;x<7;x++){
            int left=21+32*x;
            if(mg_link(x,y))rect(left-7,top+7,15,18,SLATE);
            if(x==6)continue;
            int c=(y*5+x)%3==0?TEAL:BLUE;
            rect(left+9,top+9,14,14,c);
            rect(left+9,top+9,14,2,SKY);
            rect(left+11,top+14,3,3,ICE);
            rect(left+17,top+14,3,3,GOLD);
        }
    }
    for(int j=0;j<4;j++){
        int y=34+32*j;
        rect(0,y-7,240,15,SLATE);
        for(int x=0;x<7;x++)rect(34+x*32,y,5,1,GRAY);
        if(j==0&&g->level==0)continue;
        int x=mg_car(g,j);
        rect(x-7,y-4,15,10,INK);
        rect(x-6,y-4,13,8,RED);
        rect(x-3,y-3,7,6,DEEP);
        rect(x+(j&1?-6:5),y-3,2,6,WHITE);
    }
    for(int i=1;i>=0;i--){
        if(g->score+i>=g->total)continue;
        int index=mg_stop(g,g->score+i),x=21+index%7*32,y=34+index/7*32;
        int color=i?ICE:GOLD;
        rect(x-2,y,4,7,BROWN);
        rect(x-8,y-7,17,11,INK);
        rect(x-7,y-6,15,9,color);
        rect(x-4,y-3,9,2,INK);
        if(!i){
            int b=(g->frame/8)&1;
            rect(x-4,y-15+b,9,2,GOLD);
            rect(x-2,y-13+b,5,2,GOLD);
            rect(x,y-11+b,1,2,GOLD);
        }
    }
    int x=mg_x(g),y=mg_y(g);
    if(g->flash)rect(x-10,y+7,21,2,g->event?MINT:RED);
    person(x,y+10,0,g->move?g->frame:0);
    rect(0,141,240,3,INK);
    rect(0,141,g->budget*240/((18+7*g->level)*30),3,g->seconds<=5?RED:MINT);
}
static int mg_ride(MgRound *g,int held){
    if(g->flash)g->flash--;
    if(g->cooldown)g->cooldown--;
    if(!g->move){
        g->dx=g->dy=0;
        if((held&64)&&mg_link(g->x,g->y-1))g->dy=-1;
        else if((held&128)&&mg_link(g->x,g->y))g->dy=1;
        else if((held&16)&&g->x<6)g->dx=1;
        else if((held&32)&&g->x>0)g->dx=-1;
    }
    if((g->dx||g->dy)&&++g->move==8){
        g->x+=g->dx;g->y+=g->dy;g->move=0;
        if(g->y*7+g->x==mg_stop(g,g->score)){
            g->score++;g->event=1;g->flash=20;
            if(g->score==g->total)return g->budget>=(18+g->level*7)*10?MG_GREAT:MG_CLEAR;
        }
    }
    for(int j=g->level==0;j<4;j++){
        if(g->move&&!g->cooldown&&mg_abs(mg_x(g)-mg_car(g,j))<11&&mg_abs(mg_y(g)-34-32*j)<8){
            g->budget-=30;g->cooldown=35;g->event=0;g->flash=32;
        }
    }
    if(--g->budget<=0)return MG_MISS;
    g->seconds=(g->budget+29)/30;
    return MG_PLAY;
}

static int game(int id,int difficulty){
    if((unsigned)id>2||(unsigned)difficulty>2)return MG_CANCEL;
    MgRound g;
    /* Keep the freestanding image free of libc initialization calls. */
    for(unsigned k=0;k<sizeof g;k++)((volatile unsigned char *)&g)[k]=0;
    g.level=difficulty;
    g.total=id==0?12+4*difficulty:id==1?10+4*difficulty:4+2*difficulty;
    g.goal=id==2?g.total:(g.total*2+2)/3;
    g.lives=id==1?3:0;
    g.seconds=18+7*difficulty;g.budget=g.seconds*30;
    int previous=keys(),ready=0;
    for(;;){
        if(!id)mg_stage(&g);
        else if(id==1)mg_fetch(&g);
        else mg_city(&g);
        /* Sample between draw passes too. A short tap can start and end
           while an instruction panel and the next frame are being drawn. */
        int mid=keys();
        mg_common(&g,id);
        if(id==2&&g.flash)txt(154,5,g.event?"OK":"-1",g.event?MINT:RED);
        int hud=keys();
        if(!ready)mg_intro(id);
        int drawn=keys();
        present();
        int held=keys(),press=(mid&~previous)|(hud&~mid)|(drawn&~hud)|(held&~drawn);
        previous=held;
        if((held|press)&2)return MG_CANCEL;
        if(!ready){if(press&1)ready=1;continue;}
        int result=id==0?mg_tap(&g,press):id==1?mg_run(&g,press):mg_ride(&g,held|press);
        if(result!=MG_PLAY)return result;
        g.frame++;
    }
}
