// test_bortua3d.c - PC test of BORTUA FIGHTER's 3D mode core (source/bortua3dcore.h): maths, blows (reach, arc, guard, throw), the ring, the camera, and AI fights.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef short s16; typedef int s32;
#include "fsin.h"
static u32 lr=12345; static int rnd8(void){ lr=lr*1664525u+1013904223u; return (int)(lr>>24); }
#include "../source/bortua3dcore.h"
#include "../source/bortua3dvisual.h"
static int fails=0;
#define CHECK(c,...) do{ if(!(c)){ fails++; printf("FAIL line %d: ",__LINE__); printf(__VA_ARGS__); printf("\n"); } }while(0)
static void mk(Bz*f,int x,int z,int yaw,int d){ bzReset(f,x,z,yaw); f->pw=100; f->sp=17; f->d=(u8)d; f->body=0; }
static BzIn none(void){ BzIn i; memset(&i,0,sizeof i); return i; }
static void run(Bz*a,Bz*b,int n){ BzIn z=none(); for(int i=0;i<n;i++){ a->ev=b->ev=0; bzStep(a,b,&z); bzStep(b,a,&z); } }
static void mirrorExpected(BzPose *d,const BzPose *s){
    *d=*s;
    for(int g=0;g<4;g++)for(int side=0;side<2;side++)for(int axis=0;axis<3;axis++){
        const s16 *src=(const s16*)s+g*6; s16 *dst=(s16*)d+g*6;
        dst[side*3+axis]=(s16)(src[(1-side)*3+axis]*(axis?1:-1));
    }
}
static void poses(void){
    int cases=0;
    for(int pose=0;pose<PZ_N;pose++){
        BzPose want,got=bzPz[pose];mirrorExpected(&want,&got);bzMirror(&got);
        CHECK(!memcmp(&want,&got,sizeof got),"mirror pose %d must swap limbs and negate x only",pose);
        cases++;
    }
    for(int mv=0;mv<BM_N;mv++)for(int t=0;t<=bzMv[mv].start+bzMv[mv].act+bzMv[mv].rec;t++){
        const BzMv *m=&bzMv[mv];int total=m->start+m->act+m->rec;
        Bz f;mk(&f,0,0,0,0);f.st=BS_ATK;f.mv=mv;f.t=t;
        BzPose normal,other,want;int r0,y0,r1,y1;
        bzPoseOf(&f,&normal,&r0,&y0);f.arm=1;bzPoseOf(&f,&other,&r1,&y1);
        CHECK(r0==r1&&y0==y1,"arm choice must not change body height/rotation mv=%d t=%d",mv,t);
        if(mv==BM_PALM||mv==BM_SPIN||mv==BM_THROW){
            CHECK(!memcmp(&normal,&other,sizeof normal),"two-limb/special pose unchanged mv=%d t=%d",mv,t);
        }else if(t==0||t==total){
            CHECK(!memcmp(&normal,&bzPz[PZ_IDLE],sizeof normal)&&!memcmp(&other,&normal,sizeof normal),"both arms share continuous idle endpoints mv=%d t=%d",mv,t);
        }else if(t>=m->start/2&&t<m->start+m->act){
            mirrorExpected(&want,&normal);
            CHECK(!memcmp(&want,&other,sizeof want),"active striking limb mirrors once mv=%d t=%d",mv,t);
        }
        for(int g=0;g<4;g++)for(int side=0;side<2;side++)CHECK(((s16*)&other)[g*6+side*3+1]>0,"limb remains above ground mv=%d t=%d",mv,t);
        cases++;
    }
    for(int t=0;t<=24;t++){
        Bz f;mk(&f,0,0,0,0);f.st=BS_JUMP;f.jatk=1;f.t=t;
        BzPose a,b,want;int r0,y0,r1,y1;bzPoseOf(&f,&a,&r0,&y0);f.arm=1;bzPoseOf(&f,&b,&r1,&y1);
        CHECK(r0==r1&&y0==y1,"jump body remains at its intended height t=%d",t);
        if(!t)CHECK(!memcmp(&a,&bzPz[PZ_JUMP],sizeof a)&&!memcmp(&a,&b,sizeof a),"jump kick starts in the existing airborne pose");
        else if(t>=bzMv[BM_JKICK].start){mirrorExpected(&want,&a);CHECK(!memcmp(&want,&b,sizeof want),"jump kick target mirrors once t=%d",t);}
        else{
            mirrorExpected(&want,&bzPz[PZ_KICK_B]);const s16 *from=(const s16*)&bzPz[PZ_JUMP],*to=(const s16*)&want,*got=(const s16*)&b;
            for(unsigned i=0;i<sizeof b/sizeof(s16);i++)CHECK((got[i]>=from[i]&&got[i]<=to[i])||(got[i]>=to[i]&&got[i]<=from[i]),"jump interpolation stays between common start and mirrored kick t=%d joint=%u",t,i);
        }
        cases++;
    }
    for(int body=0;body<3;body++)for(int yaw=0;yaw<256;yaw+=16)for(int mv=0;mv<BM_N;mv++)for(int arm=0;arm<2;arm++){
        Bz f;mk(&f,400,-300,yaw,0);f.body=body;f.st=BS_ATK;f.mv=mv;f.t=bzMv[mv].start;f.arm=arm;
        BzBall a[BZ_NBALL],b[BZ_NBALL];bzBalls(&f,a);f.yaw=(yaw+128)&255;f.x=-400;f.z=300;bzBalls(&f,b);
        for(int i=0;i<BZ_NBALL;i++)CHECK(abs(a[i].x+b[i].x)<=1&&abs(a[i].z+b[i].z)<=1&&a[i].y==b[i].y&&a[i].r==b[i].r,"opposite facing body=%d yaw=%d mv=%d arm=%d ball=%d",body,yaw,mv,arm,i);
        cases++;
    }
    printf("%d pose, attack-arm, jump-kick and opposite-facing routes checked\n",cases);
}
static void airborne(void){
    int cases=0;
    // A jump's original 62 mm launch / 3 mm gravity and horizontal drift.
    {Bz a,b;mk(&a,-1500,0,64,0);mk(&b,1500,0,192,0);BzIn in=none();in.pj=1;in.mx=64;in.mz=128;
        int y=0,vy=62,x=-1500,z=0,landings=0;
        for(int frame=1;frame<=48;frame++){
            a.ev=0;bzStep(&a,&b,&in);in=none();
            if(frame<=43){y+=vy;vy-=3;x+=8;z+=17;if(y<=0){y=vy=0;}}
            CHECK(a.y==y&&a.vy==vy&&a.x==x&&a.z==z,"original jump trajectory frame=%d y=%d/%d vy=%d/%d",frame,a.y,y,a.vy,vy);
            landings+=(a.ev&BZE_LAND)!=0;
        }
        CHECK(landings==1&&a.st==BS_IDLE,"normal jump lands once");cases++;
    }
    // Production hit resolution changes state, but must not stop vertical motion.
    for(int lethal=0;lethal<2;lethal++)for(int rising=0;rising<2;rising++){
        Bz a,b,control;mk(&a,0,-400,0,0);mk(&b,0,300,128,0);b.st=BS_JUMP;b.y=300;b.vy=rising?25:-12;b.hp=lethal?5:100;
        control=b;control.hp=100;control.kx=control.kz=0;
        CHECK(bzLand(&a,&b,BM_KICK),"midair kick connects");
        CHECK(b.st==(lethal?BS_KO:BS_HIT),"hit chooses expected airborne state");
        BzIn in=none();int landings=0,stun=bzMv[BM_KICK].stun;
        for(int frame=1;frame<=50;frame++){
            b.ev=control.ev=0;bzStep(&b,&a,&in);bzStep(&control,&a,&in);
            CHECK(b.y==control.y&&b.vy==control.vy,"airborne hit gravity lethal=%d rising=%d frame=%d got=%d,%d want=%d,%d",lethal,rising,frame,b.y,b.vy,control.y,control.vy);
            if(lethal)CHECK(b.st==BS_KO&&b.hp==0,"airborne KO remains defeated frame=%d",frame);
            else if(frame<stun)CHECK(b.st==BS_HIT&&b.t==stun-frame,"gravity preserves remaining hit stun frame=%d t=%d",frame,b.t);
            landings+=(b.ev&BZE_LAND)!=0;
        }
        CHECK(b.y==0&&b.vy==0&&landings==1,"airborne victim lands exactly once lethal=%d rising=%d",lethal,rising);cases++;
    }
    // A hit can carry an airborne victim beyond the lip; landing begins a fall.
    {Bz a,b;mk(&a,0,1960,0,0);mk(&b,0,2660,128,0);b.st=BS_JUMP;b.y=150;b.vy=-40;
        CHECK(bzLand(&a,&b,BM_PALM),"airborne edge palm connects");BzIn in=none();int began=0;
        for(int frame=1;frame<=60;frame++){
            int was=b.fall,oldY=b.y,oldVy=b.vy;b.ev=0;bzStep(&b,&a,&in);
            if(!was&&b.fall){began++;CHECK(b.st==BS_KO&&b.y==0&&b.vy==0,"ring fall starts at the mat once");}
            if(was){int want=oldY+oldVy;if(want<-1600)want=-1600;CHECK(b.y==want&&b.vy==oldVy-4,"ring fall integrates once frame=%d",frame);}
        }
        CHECK(began==1&&b.fall&&b.y==-1600&&b.hp==85,"airborne hit still permits ring-out");cases++;
    }
    // Scripted throws retain their existing arc instead of also getting gravity.
    {Bz a,b;mk(&a,0,-300,0,0);mk(&b,0,400,128,0);CHECK(bzLand(&a,&b,BM_THROW),"ground throw connects");BzIn in=none();
        for(int frame=1;frame<39;frame++){b.ev=0;bzStep(&b,&a,&in);int p=frame*256/bzMv[BM_THROW].stun,q=p<128?p:256-p;CHECK(b.st==BS_THROWN&&b.y==q*5&&b.vy==0,"throw arc unchanged frame=%d",frame);}cases++;
    }
    printf("%d normal-jump, rising/falling hit/KO, airborne ring-out and throw-arc routes checked\n",cases);
}
static void visual_tables(void){
    int widths=0,joints=0;
    for(int r=0;r<=BZ_RMAX;r++){
        const u8*w=bzHalfWidths(r);
        for(int d=0;d<=r;d++){
            CHECK(w[d]==bzSqrt(r*r+r-d*d),"baked width r=%d d=%d",r,d);
            widths++;
        }
    }
    const unsigned short ref[21]={244,256,236,236,224,244,244,248,248,240,240,256,256,232,232,244,244,236,236,256,256};
    for(int body=0;body<3;body++)for(int yaw=0;yaw<256;yaw+=16){
        Bz f;mk(&f,0,0,yaw,0);f.body=body;
        BzBall b[BZ_NBALL];bzBalls(&f,b);
        for(int j=0;j<BZ_NBALL;j++){
            int v=bzVisualRadius(b[j].r,j);
            CHECK(v==(b[j].r*ref[j]+128)/256,"taper joint %d body %d",j,body);
            CHECK(v<=b[j].r,"taper may not enlarge joint %d",j);
            if(j==11||j==12||j==19||j==20)CHECK(v==b[j].r,"hand/foot changed");
            joints++;
        }
    }
    CHECK(widths==1035&&sizeof bzHW==1035,"triangular lookup size");
    printf("%d exact baked widths; %d render-only joint taper checks\n",widths,joints);
}
static void aiRecovery(void){
    int cases=0;
    const int locked[]={BS_ATK,BS_HIT,BS_BLOCK,BS_THROWN};
    for(int lv=0;lv<=9;lv++)for(unsigned j=0;j<sizeof locked/sizeof *locked;j++)
    for(int cooldown=0;cooldown<24;cooldown++)for(int action=0;action<12;action++){
        Bz f,o;mk(&f,0,-400,0,lv);mk(&o,0,400,128,lv);
        f.st=locked[j];f.aiT=cooldown;f.aiDo=action;o.st=BS_ATK;o.mv=BM_JAB;o.t=1;
        u32 seed=lr;BzIn in=none();bzAi(&f,&o,&in);
        CHECK(!in.mx&&!in.mz&&!in.a&&!in.b&&!in.pa&&!in.pb&&!in.pj&&!in.guard&&lr==seed,"locked fighter must not roll or issue an action");
        CHECK(!f.aiDo&&f.aiT==(cooldown?cooldown-1:0),"locked cooldown progresses");cases++;
    }
    const int choices[]={7,3,4,5,9},moves[]={BM_JAB,BM_KICK,BM_PALM,BM_SPIN,BM_THROW};
    for(int lv=0;lv<=9;lv++)for(int i=0;i<5;i++)for(int beyond=0;beyond<2;beyond++){
        Bz f,o;mk(&f,0,-400,0,lv);mk(&o,0,-400+bzMv[moves[i]].reach+BZ_BODY+beyond,128,lv);
        f.aiT=1;f.aiDo=choices[i];BzIn in=none();bzAi(&f,&o,&in);
        if(beyond)CHECK(!in.pa&&!in.pb&&in.mz>0&&f.aiDo==1&&f.aiT==4,"out-of-range ground action becomes approach");
        else{CHECK(in.pa||in.pb,"in-range ground attack");bzStep(&f,&o,&in);CHECK(f.st==BS_ATK&&f.mv==moves[i],"intended production attack");}
        cases++;
    }
    for(int used=0;used<2;used++)for(int far=0;far<2;far++)for(int landing=0;landing<2;landing++){
        Bz f,o;mk(&f,0,0,0,4);mk(&o,0,far?1800:800,128,4);
        f.st=BS_JUMP;f.jatk=used;f.y=landing?30:400;f.vy=landing?-30:15;f.aiT=0;
        BzIn in=none();bzAi(&f,&o,&in);
        CHECK(!!in.pb==(!used&&!far&&!landing),"aerial attack only within its usable window");
        if(in.pb){bzStep(&f,&o,&in);CHECK(f.jatk&&f.mv==BM_JKICK,"AI drives actual jump kick");}
        cases++;
    }
    printf("%d BALLZ locked-frame, exact range, approach and airborne decision cases checked\n",cases);
}
int main(void){
    aiRecovery();
    visual_tables();
    poses();
    airborne();
    // angles
    for(int a=2;a<254;a++){ if(a%64<2||a%64>62) continue; int g=bzAng(fsin(a)*100,fcos(a)*100); int d=bzWrap(g-a); CHECK(d>=-2&&d<=2,"bzAng %d -> %d",a,g); }
    CHECK(bzSqrt(144)==12&&bzSqrt(0)==0&&bzSqrt(99999)==316,"sqrt");
    // a jab in front lands; one to the side misses; a guard blocks; a throw works up close, not at range
    { Bz a,b; mk(&a,0,-500,0,0); mk(&b,0,300,128,0); BzIn in=none(); in.pa=in.a=1; a.ev=0; bzStep(&a,&b,&in); in=none(); for(int i=0;i<12;i++){ bzStep(&a,&b,&in); bzStep(&b,&a,&in); }
      CHECK(b.hp<100&&b.hp==100-bzMv[BM_JAB].dmg,"jab damage hp=%d",b.hp); }
    { Bz a,b; mk(&a,0,-500,0,0); mk(&b,1300,-300,128,0); BzIn in=none(); in.pa=in.a=1; bzStep(&a,&b,&in); in=none(); for(int i=0;i<12;i++){ bzStep(&a,&b,&in); bzStep(&b,&a,&in); }
      CHECK(b.hp==100,"a jab at 1300 mm off to the side must miss, hp=%d",b.hp); }
    { Bz a,b; mk(&a,0,-500,0,0); mk(&b,0,300,128,0); BzIn g=none(); g.guard=1; BzIn in=none(); in.pa=in.a=1; bzStep(&a,&b,&in); bzStep(&b,&a,&g); in=none();
      for(int i=0;i<12;i++){ bzStep(&a,&b,&in); bzStep(&b,&a,&g); }
      CHECK(b.hp==100,"a guard must block a jab, hp=%d",b.hp); }
    { Bz a,b; mk(&a,0,-300,0,0); mk(&b,0,400,128,0); BzIn in=none(); in.a=1; in.pb=1; bzStep(&a,&b,&in); in=none(); for(int i=0;i<30;i++){ bzStep(&a,&b,&in); bzStep(&b,&a,&in); }
      CHECK(b.hp<100,"a throw up close must land, hp=%d",b.hp); }
    { Bz a,b; mk(&a,0,-1800,0,0); mk(&b,0,1800,128,0); BzIn in=none(); in.a=1; in.pb=1; bzStep(&a,&b,&in);
      CHECK(a.st!=BS_ATK||a.mv!=BM_THROW,"no throw out of reach"); }
    // a K.O.: enough palms
    { Bz a,b; mk(&a,0,-400,0,0); mk(&b,0,300,128,0); b.hp=10; BzIn in=none(); in.mz=256; in.pa=in.a=1; bzStep(&a,&b,&in); in=none(); int ko=0; for(int i=0;i<40;i++){ a.ev=0; bzStep(&a,&b,&in); bzStep(&b,&a,&in); if(a.ev&BZE_KO) ko=1; }
      CHECK(b.st==BS_KO&&ko&&b.hp==0,"a palm on 10 hp must K.O. (st=%d hp=%d)",b.st,b.hp); }
    // the ring: a fighter walking outwards stops at the edge
    { Bz a,b; mk(&a,0,0,64,0); mk(&b,0,-1500,0,0); BzIn in=none(), z0=none(); in.mx=256; for(int i=0;i<300;i++){ a.ev=0; bzStep(&a,&b,&in); in.mx=256; bzStep(&b,&a,&z0); }
      int r=bzSqrt((int)(a.x/4)*(int)(a.x/4)+(int)(a.z/4)*(int)(a.z/4))*4; CHECK(r<=BZ_R,"walked out of the ring r=%d",r); }
    // knocked far out: falls
    { Bz a,b; mk(&a,0,2200,128,0); mk(&b,0,1700,0,0); a.kz=130; a.st=BS_HIT; a.t=a.stun=30; run(&a,&b,60); CHECK(a.fall||a.y<0,"a fighter knocked off the ring must fall (y=%d)",a.y); }
    // AI fights, many: no fighter leaves the ring, hp in range, a result in time, balls sane, the camera projects both
    int ko=0, tim=0; int bad=0;
    for(int seed=1;seed<=60;seed++){ lr=seed*7919u; Bz a,b; mk(&a,-1000,0,64,seed%4); mk(&b,1000,0,192,(seed*3)%5); a.body=seed%3; b.body=(seed/3)%3; b.sp=12+seed%8; BzCam cam; int mode=seed%3;
        bzCamUpdate(&cam,mode,&a,&b,1); int f;
        for(f=0;f<5400;f++){ BzIn ia,ib; bzAi(&a,&b,&ia); bzAi(&b,&a,&ib); a.ev=b.ev=0; bzStep(&a,&b,&ia); bzStep(&b,&a,&ib); bzCamUpdate(&cam,mode,&a,&b,0);
            Bz*fs[2]={&a,&b};
            for(int q=0;q<2;q++){ Bz*x=fs[q]; int r=bzSqrt((int)(x->x/4)*(int)(x->x/4)+(int)(x->z/4)*(int)(x->z/4))*4;
                if(!x->fall&&(bzFree(x)||x->st==BS_ATK||x->st==BS_JUMP)&&r>BZ_R){ if(bad++<3) printf("seed %d f %d: fighter %d out at r=%d st=%d\n",seed,f,q,r,x->st); }
                if(x->hp<0||x->hp>100){ if(bad++<3) printf("hp %d\n",x->hp); } }
            if(f%20==0&&!a.fall&&!b.fall){ BzBall bl[BZ_NBALL]; for(int q=0;q<2;q++){ bzBalls(fs[q],bl); for(int i=0;i<BZ_NBALL;i++){ int sx,sy,zc; if(bl[i].y<0&&!fs[q]->fall) { if(bad++<3) printf("ball below floor\n"); }
                        if(!bzProj(&cam,bl[i].x,bl[i].y,bl[i].z,&sx,&sy,&zc)){ if(bad++<3) printf("seed %d f %d mode %d: ball %d (fighter %d st %d) behind the camera: cam %d,%d yaw %d  ball %d,%d,%d\n",seed,f,mode,i,q,fs[q]->st,(int)cam.x,(int)cam.z,cam.yaw,(int)bl[i].x,bl[i].y,(int)bl[i].z); } } } }
            if(a.st==BS_KO&&a.t>40) break;
            if(b.st==BS_KO&&b.t>40) break;
            if(a.fall&&a.y<-1500) break;
            if(b.fall&&b.y<-1500) break; }
        if(f<5400) ko++; else tim++; }
    printf("60 AI fights: %d ended in a K.O. or ring-out, %d went to the time limit, %d anomalies\n",ko,tim,bad);
    CHECK(!bad,"anomalies in the fights"); CHECK(ko>=40,"too few fights end in a result (%d)",ko);
    // pose lerp / mirror sanity
    { BzPose p=bzPz[PZ_JAB_B]; BzPose q=p; bzMirror(&q); bzMirror(&q); CHECK(!memcmp(&p,&q,sizeof p),"mirror twice must be the identity"); }
    printf(fails?"FAILED: %d\n":"ok: bortua3dcore\n",fails); return fails?1:0;
}
