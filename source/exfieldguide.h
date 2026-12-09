// Shared reader for two independent packs. All data is immutable and the UI
// uses stack locals; it never awards tasks, writes saves or changes a run.
typedef struct { char title[28]; char line[6][53]; } ExFieldPage;
#include "exboreziesguide.h"
#include "exwarguide.h"
static const ExFieldPage* exFieldPages(int p,int*n){
    *n=0; if((p!=XP_ZOMB&&p!=XP_WAR)||!xpHave(p)) return 0;
    if(p==XP_ZOMB){ *n=sizeof(exBzGuide)/sizeof(exBzGuide[0]); return exBzGuide; }
    *n=sizeof(exWarGuide)/sizeof(exWarGuide[0]); return exWarGuide;
}
static void exFieldNotes(int p,int m){
    if((p!=XP_ZOMB&&p!=XP_WAR)||!xpHave(p)||m<0) return;
    int n=p==XP_ZOMB?sizeof(exBzHints)/sizeof(exBzHints[0]):sizeof(exWarHints)/sizeof(exWarHints[0]);
    if(m>=n) return;
    const char(*h)[53]=p==XP_ZOMB?exBzHints[m]:exWarHints[m];
    text(16,123,h[0],RGB(17,29,31),1); text(16,133,h[1],RGB(17,29,31),1);
}
XPF static void exFieldGuide(int p){
    int n; const ExFieldPage*pages=exFieldPages(p,&n); if(!pages||!n) return;
    int page=0,dirty=1; u16 prev=keyNow(); u32 cnt=0;
    for(;;){
        u16 k=keyNow(),pr=k&~prev; prev=k; cnt++;
        if(pr&(K_B|K_START)) return;
        if(pr&(K_A|K_RIGHT|K_R)){ page=(page+1)%n; dirty=1; }
        else if(pr&(K_LEFT|K_L)){ page=(page+n-1)%n; dirty=1; }
        if(!dirty){ exBannerLive(p,3,3,234,19,(int)cnt,"FIELD GUIDE",0); continue; }
        dirty=0;
        stBack("FIELD GUIDE",(int)cnt); exBanner(p,3,3,234,19,(int)cnt,"FIELD GUIDE",0);
        text(16,30,pages[page].title,GOLD,1);
        char b[16]; char*e=slNum(b,page+1); e=slCat(e," / "); slNum(e,n);
        text(224-tw(b,1),30,b,WHITE,1); rect(16,43,208,1,RGB(14,26,31));
        for(int i=0;i<6;i++) text(16,54+i*12,pages[page].line[i],WHITE,1);
        text(16,131,p==XP_ZOMB?"BOREZIES!  SURVIVAL NOTES":"WORLD WAR BORE  FIELD MANUAL",RGB(17,29,31),1);
        s2pill(5,147,tw("L BACK",1)+10,"L BACK");
        s2pill(19+tw("L BACK",1),147,tw("R NEXT",1)+10,"R NEXT");
        s2pill(33+tw("L BACK",1)+tw("R NEXT",1),147,tw("B CLOSE",1)+10,"B CLOSE");
        present();
    }
}
