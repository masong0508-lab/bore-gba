/* Write only the changed pose, after VRAM LZ and before the sprite is shown.
   The renderer mirrors the entire 64x128 sprite, including all new pixels. */
typedef unsigned short U;
typedef unsigned char B;
typedef signed char S;
#include "stamps.h"
#define LOOK ((const B*)0x020235f0)
#define FIT ((const B*)0x02001890)
#define LAD ((const unsigned*)0x098e3d58)
#define AX ((const B*)0x098e3fa8)
#define IDX(x,y) (((y)>>3)*128+((x)>>3)*16+((y)&7)*2+(((x)&7)>>2))
static inline int get(U*dest,int x,int y){
    return (dest[IDX(x,y)]>>((x&3)*4))&15;
}
static inline void dot(U*dest,int x,int y,int c){
    U*q=dest+IDX(x,y);
    int shift=(x&3)*4;
    *q=(*q&~(15<<shift))|(c<<shift);
}
static void ink(U*dest,const B *part,int x,int y,int mode){
    while(part[2]){
        int dx=(S)part[0],dy=(S)part[1],n=part[2];
        part+=3;
        int v=y+dy,u=x+dx;
        if(!mode && u>=0 && u+n<=64 && (unsigned)v<128){
            /* Four consecutive pixels share a VRAM halfword. */
            while(n && (u&3)){dot(dest,u,v,*part++);u++;n--;}
            while(n>=4){
                dest[IDX(u,v)]=part[0]|(part[1]<<4)|(part[2]<<8)|(part[3]<<12);
                n-=4;u+=4;part+=4;
            }
            while(n--){dot(dest,u,v,*part++);u++;}
            continue;
        }
        while(n--){
            int col=*part++;
            int xx=mode==2?x-dx:mode==3?x+dy:x+dx;
            int yy=mode==3?y-dx:v;dx++;
            if((unsigned)xx>=64 || (unsigned)yy>=128)continue;
            if(mode==1 && (unsigned)(get(dest,xx,yy)-5)>2)continue;
            if(mode==4 && get(dest,xx,yy)==14)continue;
            dot(dest,xx,yy,col);
        }
    }
}
static void remap(U*d,int x,int y,int width,int height,int start,int diff){
    for(int v=y;v<y+height && v<128;v++)if(v>=0){
        for(int u=x;u<x+width && u<64;u++)if(u>=0){
            int c=get(d,u,v);
            if((unsigned)(c-start)<3)dot(d,u,v,c+diff);
        }
    }
}
#define PICK(a,n) ((a)[(unsigned)(n)<sizeof(a)/sizeof(a[0])?(unsigned)(n):0])
static void dress(U*d,const B*lk,int build,int f,int seat,int opponent,int badge,int crest){
    if((f>=53&&f<87) || (unsigned)build>2 || (unsigned)seat>2 || (unsigned)f>=93)return;
    int pi=build*279+f;
    const B*a=pose+11*(build*93+f);
    int delta=AX[pi+seat*93]-a[10];
    int x=a[0]+delta,y=a[1],cx=a[2]+delta,cy=a[3],sx=a[4]+delta,sy=a[5];
    int bx=a[6]+delta,by=a[7];
    int top=opponent?opponent-1:9+(lk[18]<4?lk[18]:0);
    if(build==2 && f<45 && (f<34 || f>37)){
        /* Clear the baked ponytail of the old shared slim frame. */
        for(int v=y-5;v<y+9;v++)for(int u=x-11;u<=x-4;u++){
            if((unsigned)u>=64 || (unsigned)v>=128)continue;
            int k=get(d,u,v);
            if(k==11||k==12||k==15||(k==1&&v<=y+5))dot(d,u,v,0);
        }
    }
    if(f<45 || f>=50){
        if(top==3 || top==4 || top==11)
            remap(d,sx-5,sy-4,9,15,5,-3);
        if(top==5||top==7||top==10||top==12)
            remap(d,(int)a[8]+delta-9,a[9]+1,12,13,2,3);
        if(!opponent && lk[19]==1)remap(d,bx-21,by+19,42,25,8,-6);
        if(!opponent && lk[19]==2 && f<17){
            for(int v=0;v<12;v++){
                int r=7+v/2;
                for(int j=-r;j<=r;j++){
                    int xx=bx+j;
                    if((unsigned)xx<64)dot(d,xx,by+4+v,v==11||j==-r||j==r?1:8+((j+13)%5==0?0:j>0?2:1));
                }
            }
        }
        if(f<34||f>37){
            ink(d,jersey[top],cx,cy,1);
            if(!opponent && crest)ink(d,PICK(pin,crest),cx-2,cy-4,0);
        }
    }
    int m=f==34||f==35?2:f>=47&&f<=49?3:f==10||f==12?4:0;
    ink(d,profile[opponent?opponent-1:9],x,y,m);
    if(!opponent){
        int hs=lk[5];
        if(lk[15] && (hs==12||hs==4||hs==5||hs==6||hs==8||hs==14))hs=0;
        ink(d,PICK(hair,hs),x,y,m);
        ink(d,PICK(eye,lk[2]),x,y,m);
        ink(d,PICK(brow,lk[21]),x,y,m);
        ink(d,PICK(mouth,lk[3]),x,y,m);
        ink(d,PICK(beard,lk[17]),x,y,m);
        ink(d,PICK(glass,lk[24]),x,y,m);
        ink(d,PICK(hat,lk[15]),x,y,m);
        ink(d,PICK(mark,badge),x,y,m);
    }
    if(f==36||f==37){
        for(int j=-4;j<=4;j++)for(int i=-5;i<=5;i++)
            if((unsigned)(x+i)<64 && i*i+j*j<29)dot(d,x+i,y+j,opponent==9?12:j>2?11:12);
    }else if(f>=43&&f<=49 && opponent!=9){
        ink(d,eye[11],x,y,m);
        if(opponent!=6&&opponent!=3&&opponent!=5)ink(d,mouth[2],x,y,m);
    }
}
void paint(int i,U *tiles){
    const int*a=(const int*)0x02001e4c+i*42;
    int enemy=0;
    if(i)for(int j=0;j<9;j++)if(LAD[j*5]==(unsigned)a[25])enemy=j+1;
    dress(tiles,LOOK,a[17],a[15],a[18],enemy,FIT[0],FIT[1]);
}
void preview(U*out,const B*lk,int build,int badge,int crest){
    if((unsigned)build>2)return;
    const U*src=idle+build*2048;
    for(int i=0;i<2048;i++)out[i]=src[i];
    dress(out,lk,build,0,0,0,badge,crest);
}
__asm__(".section .entry,\"ax\"\n.thumb\n.balign 4\n"
        "ldr r3,=paint\n bx r3\n"
        "push {r4}\n ldr r4,=preview\n mov ip,r4\n pop {r4}\n bx ip\n .ltorg\n .text\n");
