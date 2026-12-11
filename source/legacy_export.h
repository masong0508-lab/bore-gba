/* Original BORE: export a snapshot of a real resident. Never switches the
 * controlled Sim, consumes an item, modifies the source save or writes SRAM. */
#include "legacy_transfer.h"
static const u8 ltSourceLook[LT_LOOK_N]={
    LK_SHAPE,LK_SKIN,LK_EYES,LK_MOUTH,LK_EARS,LK_HSTYLE,LK_HCOL,LK_TOP,LK_BOT,LK_BASE,LK_EARSZ,LK_EARLF,
    LK_TAIL,LK_HORNS,LK_BACK,LK_HAT,LK_HATCOL,LK_BEARD,LK_TOPSTY,LK_BOTSTY,LK_SHOE,LK_BROW,LK_NOSE,LK_CHEEK,
    LK_GLASS,LK_EYECOL,LK_HEIGHT,LK_WEIGHT,LK_EYESZ,LK_EYESP,LK_EYEHT,LK_MOUTHW,LK_MOUTHHT,LK_CLAWS,LK_ANTENNA,LK_PATTERN,
    LK_PATCOL,LK_HTONE,LK_TTONE,LK_BTONE,LK_EYETONE,LK_BROWHT,LK_NOSEHT,LK_TORSO,LK_ARMS,LK_STANCE,LK_FEARS,LK_MUZZLE,
    LK_FTAIL,LK_BUTT,LK_BUTTH,LK_BUTTW,LK_LEGW,LK_ARMW,LK_ANTLEN,LK_ANTSPR,LK_ANTTIP,LK_TAILLEN,LK_HORNSZ,LK_TAILCURL,
    LK_TAILTHK,LK_HORNSPR,LK_HORNCRV,LK_HORNHT,LK_EARFWD,LK_EARSPR,LK_HEADSZ,LK_HANDFT,LK_WINGSZ,LK_TAILTIP,LK_NECK,LK_HIPW,
    LK_WAISTW,LK_SHOULW,LK_THIGHW,LK_CALFW,LK_TAILHT,LK_TAILSW,LK_TAILTL,LK_HORNFB,LK_HORNTH,LK_WINGSP,LK_WINGHT,LK_ANTFB,
    LK_ANTGAP,LK_EARWID,LK_CHESTW,LK_BELLYW,LK_UARMW,LK_FARMW,LK_TAILTONE,LK_HORNTONE,LK_TAILTAPER,LK_TAILFLUF,LK_TAILWAVE,LK_TIPTONE,
    LK_HORNTIP,LK_WINGDROOP,LK_WINGTONE,LK_JAWW,LK_HANDSZ,LK_FOOTSZ,LK_NECKW,LK_SEX,LK_BROWSP,LK_GLASSHT,LK_CHEEKHT,LK_VOICE,
};
static int ltBound(int n,int hi){return n<0?0:n>hi?hi:n;}
static int ltCopyName(char *d,const char*s,int required){
    int changed=0,i=0;
    for(;i<LT_NAME-1&&s[i];i++){
        unsigned c=(unsigned char)s[i];
        d[i]=(char)(c>=32&&c<=126?c:'?');if(d[i]!=(char)c)changed=1;
    }
    if(!i&&required){d[i++]='?';changed=1;}
    for(;i<LT_NAME;i++)d[i]=0;
    return changed;
}
/* m=-1 is the active character. Other members have their own look, age,
   needs and lifetime counters, but not a copy of the active-life skills. */
static int ltCapture(LtRecord*r,int m){
    memset(r,0,sizeof *r);
    const u8 *lk=look,*tr=pTr;const char*first=hhPName,*last=hhPLast;
    int uid=hhPUid,changed=0;
    r->stage=stage;r->age=ageDays;r->asp=pAsp;r->ltw=pLtw;
    if(m>=0){
        const HhSim*s=&hhM[m];uid=s->uid;
        lk=s->look;tr=s->tr;first=s->name;last=s->last;
        r->stage=s->stage;r->age=uid<HU_N?famAge[uid]:0;r->asp=s->asp;r->ltw=s->ltw;
        for(int i=0;i<7;i++)r->needs[i]=(u8)ltBound(s->need[i],100);
        r->need_mask=127;r->present=LT_NEEDS;
    }else{
        const int needs[8]={lfood,100-lbl,sNrg,sHyg,sCom,moodFunPct(),sSoc,sRoom};
        for(int i=0;i<8;i++)r->needs[i]=(u8)ltBound(needs[i],100);
        r->present=LT_NEEDS|LT_SKILLS|LT_EFFECTS;r->need_mask=255;
        for(int i=0;i<8;i++)r->skills[i]=(u16)ltBound(skPts[i],250);
        r->skills[8]=(u16)ltBound(skillPts,9999);
        r->aspiration_points=(u16)ltBound(simAsp,9999);
        r->meter=(u16)ltBound(simMeter,1000);
        r->dna=(u16)ltBound(pDna,9999);r->unlocks=pUnl;r->flags=(u8)(simFlags&7);
        r->job=(u8)ltBound(jobTrack,8);r->rank=(u8)ltBound(jobLvl,5);
        r->branch=(u8)ltBound(jobBr,1);r->unemployed=(u8)(jobNone!=0);
        for(int i=0;i<5;i++)r->ability[i]=(u8)ltBound(abOf10(i),10);
    }
    if(lsInit&&uid>=0&&uid<LS_CH){
        for(int i=0;i<LT_STAT_N;i++)r->stats[i]=lsAll[uid][i];
        r->present|=LT_STATS;
    }
    changed|=ltCopyName(r->first,first,1);changed|=ltCopyName(r->last,last,0);
    for(int i=0;i<5;i++)r->traits[i]=tr[i];
    for(int i=0;i<LT_LOOK_N;i++)r->look[i]=lk[ltSourceLook[i]];
    return changed;
}
static void ltShow(const LtRecord*r,int renamed){
    u8 packet[LT_MAX];int n=lt_encode(r,packet,sizeof packet);
    if(!n){toast("THIS BORE NEEDS A NEWER TRANSFER FORMAT");return;}
    int total=lt_page_count(n),page=0,dirty=1;u16 prev=keyNow();
    for(;;){
        u16 k=keyNow(),pr=k&~prev;prev=k;
        if(pr&(K_B|K_START))return;
        if(pr&(K_A|K_RIGHT|K_R)){page=(page+1)%total;dirty=1;}
        if(pr&(K_LEFT|K_L)){page=(page+total-1)%total;dirty=1;}
        if(!dirty){vsync();continue;}dirty=0;
        char code[LT_PAGE_CHARS+1],line[28],num[26];
        if(!lt_page(packet,(size_t)n,page,code))return;
        box(3,1,234,157);text(12,9,"LEGACY TRANSFER TO BORE 2",GOLD,1);
        text(12,23,r->first,WHITE,1);text(115,23,r->last,WHITE,1);
        char *e=slCat(num,"PAGE ");e=slNum(e,page+1);e=slCat(e," OF ");slNum(e,total);
        text(12,36,num,GOLD,1);
        rect(9,49,222,51,RGB(5,6,10));
        for(int i=0;i<LT_PAGE_CHARS;){
            int j=0,start=i;
            while(i<LT_PAGE_CHARS&&i-start<20){
                line[j++]=code[i++];if((i-start)%4==0&&i<LT_PAGE_CHARS&&i-start<20)line[j++]=' ';
            }
            line[j]=0;text(15,53+(start/20)*14,line,WHITE,1);
        }
        text(12,104,"COPY ALL PAGES  IN ANY ORDER",DIMC,1);
        text(12,114,(r->present&LT_SKILLS)?"INCLUDES ACTIVE LIFE SKILL HISTORY":
                    (r->present&LT_NEEDS)?"RESIDENT LOOK  NEEDS  PERSONALITY":"IDENTITY  APPEARANCE  PERSONALITY",DIMC,1);
        text(12,124,renamed?"UNSUPPORTED NAME LETTERS CHANGED":"NO SOURCE SAVE DATA IS CHANGED",DIMC,1);
        text(12,139,"L/R PAGE   A NEXT   B BACK",GOLD,1);
        uiPresent();
    }
}
static void ltExport(void){
    if(!sgPid){toast("OPEN A SAVED LIFE FIRST");return;}
    const char*items[HH_MAX+1];int members[HH_MAX+1],n=0;
    items[n]="CURRENT BORE";members[n++]=-1;
    for(int i=0;i<hhN&&n<HH_MAX+1;i++){
        if(hhM[i].uid==hhPUid)continue;
        items[n]=hhM[i].name;members[n++]=i;
    }
    int c=menu("EXPORT WHICH BORE?",items,n);
    if(c<0)return;
    LtRecord r;int changed=ltCapture(&r,members[c]);
    /* Shorter cards trade off optional data, not identity or appearance.
       The full record remains the default and never duplicates shared
       active-life skills into another household member. */
    static const char*const sizes[]={"FULL LEGACY RECORD","LOOK AND LIFE SKILLS","IDENTITY AND LOOK ONLY","BACK"};
    int kind=menu("HOW MUCH TO TRANSFER?",sizes,4);
    if(kind<0||kind==3)return;
    if(kind==1)r.present&=LT_NEEDS|LT_SKILLS|LT_EFFECTS;
    if(kind==2)r.present=0;
    ltShow(&r,changed);
}
