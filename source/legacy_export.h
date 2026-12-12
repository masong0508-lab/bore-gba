/* Original BORE: export a snapshot of a real resident. Never switches the
 * controlled Sim, consumes an item, modifies the source save or writes SRAM. */
#include "legacy_transfer.h"
#include "legacy_household_plan.h"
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
/* Review the exact selected card, not the currently changing game state.
   The preview neither edits the resident nor grants destination effects. */
static void ltReviewValue(int y,const char*label,u32 v){
    char b[12];int n=0;do{b[n++]=(char)('0'+v%10u);v/=10u;}while(v);
    for(int i=0;i<n/2;i++){char c=b[i];b[i]=b[n-1-i];b[n-1-i]=c;}b[n]=0;
    text(12,y,label,DIMC,1);text(159,y,b,WHITE,1);
}
static void ltReview(const LtRecord*r){
    static const char*const stageName[5]={"BABY","CHILD","TEEN","ADULT","ELDER"};
    static const char*const needs[8]={"FOOD","BLADDER","REST","HYGIENE","COMFORT","FUN","SOCIAL","ROOM"};
    static const char*const skills[9]={"COOKING","LOGIC","BODY","CHARISMA","CREATIVITY","GRINDING","AIR TRICKS","BALANCE","SKATING"};
    static const char*const abilities[5]={"SPEED","JUMP","GRIP","STYLE","STAMINA"};
    static const char*const stats[18]={"SCORE","SECONDS PLAYED","TRICKS","BEST COMBO","BEST TRICK","BAILS","DEATHS","DAYS","LIVES","COMBOS","WANTS","PROMOTIONS","AIR TRICKS","GRINDS","MEALS","BOARD SECONDS","GRIND SECONDS","STEPS"};
    static const char*const titles[5]={"IDENTITY AND NEEDS","SKILL HISTORY","SOURCE EFFECT HISTORY","LIFETIME RECORD 1/2","LIFETIME RECORD 2/2"};
    int view=0,dirty=1;u16 prev=keyNow();
    for(;;){
        u16 k=keyNow(),pr=k&~prev;prev=k;
        if(pr&(K_B|K_START|K_SEL))return;
        if(pr&(K_A|K_RIGHT|K_R)){view=(view+1)%5;dirty=1;}
        if(pr&(K_LEFT|K_L)){view=(view+4)%5;dirty=1;}
        if(!dirty){vsync();continue;}dirty=0;
        box(3,1,234,157);text(12,8,titles[view],GOLD,1);
        text(12,21,r->first,WHITE,1);text(115,21,r->last,WHITE,1);
        if(view==0){
            text(12,33,stageName[r->stage],GOLD,1);ltReviewValue(33,"",r->age);
            text(195,33,"DAYS",DIMC,1);
            if(r->present&LT_NEEDS){
                for(int i=0;i<8;i++){
                    if(r->need_mask&(1u<<i))ltReviewValue(46+10*i,needs[i],r->needs[i]);
                    else {text(12,46+10*i,needs[i],DIMC,1);text(159,46+10*i,"--",DIMC,1);}
                }
            }else text(12,54,"NEEDS NOT INCLUDED",DIMC,1);
        }else if(view==1){
            if(r->present&LT_SKILLS){
                for(int i=0;i<9;i++){
                    ltReviewValue(35+10*i,skills[i],r->skills[i]);
                    char b[12],*e;
                    if(i<5){e=slCat(b,"LV ");slNum(e,lt_skill_convert(r->skills[i],0)/400);}
                    else slCat(b,"HIST");
                    text(199,35+10*i,b,DIMC,1);
                }
                text(12,127,"RAW PTS / SEQUEL LEVEL OR HISTORY",GOLD,1);
            }
            else text(12,54,"SKILLS NOT INCLUDED",DIMC,1);
        }else if(view==2){
            if(r->present&LT_EFFECTS){
                for(int i=0;i<5;i++)ltReviewValue(35+10*i,abilities[i],r->ability[i]);
                ltReviewValue(85,"ASPIRATION POINTS",r->aspiration_points);
                ltReviewValue(95,"JENES",r->dna);
                ltReviewValue(105,"CAREER RANK",r->rank);
                text(12,118,"HISTORY ONLY  NOT A BONUS GRANT",GOLD,1);
            }else text(12,54,"EFFECT HISTORY NOT INCLUDED",DIMC,1);
        }else{
            if(r->present&LT_STATS){int at=(view-3)*9;for(int i=0;i<9;i++)ltReviewValue(35+10*i,stats[at+i],r->stats[at+i]);}
            else text(12,54,"LIFETIME STATS NOT INCLUDED",DIMC,1);
        }
        text(12,139,"L/R NEXT VIEW  B RETURN TO CODE",GOLD,1);
        text(12,150,"EXACT VALUES IN SELECTED CARD",DIMC,1);uiPresent();
    }
}
static void ltShowPacket(const u8*packet,int n,const char*heading,const char*first,const char*last,const char*summary,const char*notice,const LtRecord*review){
    int total=lt_page_count(n),page=0,dirty=1;u16 prev=keyNow(),marked=0;
    if(!total)return;
    for(;;){
        u16 k=keyNow(),pr=k&~prev;prev=k;
        if(pr&(K_B|K_START))return;
        if(review&&(pr&K_SEL)){ltReview(review);prev=keyNow();dirty=1;continue;}
        if(pr&K_DOWN){marked^=(u16)(1u<<page);dirty=1;}
        else if(pr&K_UP){
            for(int i=1;i<=total;i++){
                int p=(page+i)%total;
                if(!(marked&(1u<<p))){page=p;break;}
            }
            dirty=1;
        }else if(pr&(K_A|K_RIGHT|K_R)){page=(page+1)%total;dirty=1;}
        else if(pr&(K_LEFT|K_L)){page=(page+total-1)%total;dirty=1;}
        if(!dirty){vsync();continue;}dirty=0;
        char code[LT_PAGE_CHARS+1],line[28],num[32];
        if(!lt_page(packet,(size_t)n,page,code))return;
        box(3,1,234,157);text(12,9,heading,GOLD,1);
        text(12,23,first,WHITE,1);text(115,23,last,WHITE,1);
        char *e=slCat(num,"PAGE ");e=slNum(e,page+1);e=slCat(e," OF ");e=slNum(e,total);
        e=slCat(e,"  SET ");for(int i=3;i<7;i++)*e++=code[i];*e=0;
        text(12,36,num,GOLD,1);
        rect(9,49,222,51,RGB(5,6,10));
        for(int i=0;i<LT_PAGE_CHARS;){
            int j=0,start=i;
            while(i<LT_PAGE_CHARS&&i-start<20){
                line[j++]=code[i++];if((i-start)%4==0&&i<LT_PAGE_CHARS&&i-start<20)line[j++]=' ';
            }
            line[j]=0;text(15,53+(start/20)*14,line,WHITE,1);
        }
        int markedCount=0;
        for(int i=0;i<total;i++)markedCount+=(marked>>i)&1u;
        e=slCat(num,"MARKED ");e=slNum(e,markedCount);e=slCat(e,"/");e=slNum(e,total);
        slCat(e,(marked&(1u<<page))?"  THIS: YES":"  THIS: NO");
        text(12,104,num,markedCount==total?GOLD:DIMC,1);
        text(12,114,summary,DIMC,1);
        text(12,124,notice,DIMC,1);
        text(12,139,"L/R PAGE   A NEXT   B BACK",GOLD,1);
        text(12,150,review?"DOWN MARK  UP FIND  SEL REVIEW":"DOWN MARK/UNMARK  UP FIND",DIMC,1);
        uiPresent();
    }
}
static void ltShow(const LtRecord*r,int renamed){
    u8 packet[LT_MAX];int n=lt_encode(r,packet,sizeof packet);
    if(!n){toast("THIS BORE NEEDS A NEWER TRANSFER FORMAT");return;}
    ltShowPacket(packet,n,"LEGACY TRANSFER TO BORE 2",r->first,r->last,
        (r->present&LT_SKILLS)?"INCLUDES ACTIVE LIFE SKILL HISTORY":
        (r->present&LT_NEEDS)?"RESIDENT LOOK  NEEDS  PERSONALITY":"IDENTITY  APPEARANCE  PERSONALITY",
        renamed?"UNSUPPORTED NAME LETTERS CHANGED":"NO SOURCE SAVE DATA IS CHANGED",r);
}
/* Freeze the active player first, followed by the visible household order.
   These indices are only local to this export; never encode native UIDs. */
static int ltCaptureHouse(LhHouse*h,int*members){
    memset(h,0,sizeof *h);
    if(hhN<1||hhN>=LH_N||hhPUid<0||hhPUid>=HU_N)return 0;
    int uid[LH_N];members[0]=-1;uid[0]=hhPUid;h->count=1;
    for(int i=0;i<hhN;i++){
        int u=hhM[i].uid;
        if(u<0||u>=HU_N)return 0;
        for(int j=0;j<h->count;j++)if(uid[j]==u)return 0;
        members[h->count]=i;uid[h->count++]=u;
    }
    for(int i=0;i<h->count;i++){
        LtRecord r;u8 b[LT_MAX];ltCapture(&r,members[i]);
        int n=lt_encode(&r,b,sizeof b);if(!n)return 0;
        h->card[i]=lt_get32(b+n-4);
        for(int j=0;j<h->count;j++)if(i!=j){
            LhEdge*e=&h->edge[i][j];int a=uid[i],z=uid[j];
            e->daily=relD[a][z];e->lifetime=relL[a][z];e->flags=relF[a][z];e->kin=kin[a][z];
        }
    }
    return lh_valid(h);
}
/* Review both directions of the exact frozen companion, not live scores.
   This also explains what the current destination schema can represent. */
static const char* ltHouseStatus(int status){
    switch(status){
    case LHP_OK:return "PARENT/PARTNER LINKS FIT";
    case LHP_PARENTS:return "MORE THAN TWO PARENTS";
    case LHP_PARTNERS:return "MORE THAN ONE PARTNER";
    case LHP_CYCLE:return "CIRCULAR PARENT LINKS";
    case LHP_KIN_PARTNER:return "CONFLICTING FAMILY PARTNERS";
    case LHP_AGE:return "PARENT/PARTNER AGE CONFLICT";
    default:return "FAMILY LINKS NEED REVIEW";
    }
}
static int ltHousePreflight(const LhHouse*h,const int*members){
    LhPlan plan;int status=lhp_graph(h,&plan);
    if(status!=LHP_OK)return status;
    u8 stages[LH_N];
    for(int i=0;i<h->count;i++){
        LtRecord card;ltCapture(&card,members[i]);
        if(lh_card_slot(h,&card)!=i)return LHP_CARD;
        stages[i]=card.stage;
    }
    return lhp_ages(&plan,stages);
}
static void ltHouseReview(const LhHouse*h,const char*const*names,int status){
    static const char*const roles[LH_KIN_N]={
        "NONE","ROOMMATE","PARTNER","WIFE","HUSBAND","MOTHER","FATHER","PARENT","DAUGHTER","SON","CHILD",
        "SISTER","BROTHER","SIBLING","GRANDMOTHER","GRANDFATHER","GRANDDAUGHTER","GRANDSON","AUNT","UNCLE",
        "NIECE","NEPHEW","COUSIN","STEPMOTHER","STEPFATHER","STEPDAUGHTER","STEPSON","SPOUSE"
    };
    int a=0,b=1,dirty=1;u16 prev=keyNow();
    for(;;){
        u16 k=keyNow(),pr=k&~prev;prev=k;
        if(pr&(K_B|K_START))return;
        if(pr&(K_A|K_RIGHT|K_R)){
            if(++b>=h->count){if(++a>=h->count-1)a=0;b=a+1;}dirty=1;
        }else if(pr&(K_LEFT|K_L)){
            if(--b<=a){if(--a<0)a=h->count-2;b=h->count-1;}dirty=1;
        }
        if(!dirty){vsync();continue;}dirty=0;
        box(3,1,234,157);text(12,8,"HOUSEHOLD LINK REVIEW",GOLD,1);
        text(12,21,names[a],WHITE,1);text(12,31,names[b],WHITE,1);
        const LhEdge*edges[2]={&h->edge[a][b],&h->edge[b][a]};
        for(int i=0;i<2;i++){
            const LhEdge*edge=edges[i];char line[40],*e;int y=45+37*i;
            e=slCat(line,"MEMBER ");e=slNum(e,(i?b:a)+1);e=slCat(e," TO ");slNum(e,(i?a:b)+1);
            text(12,y,line,GOLD,1);text(114,y,roles[edge->kin],WHITE,1);
            e=slCat(line,"DAILY ");if(edge->daily<0)e=slCat(e,"-");e=slNum(e,edge->daily<0?-edge->daily:edge->daily);
            e=slCat(e,"  LIFE ");if(edge->lifetime<0)e=slCat(e,"-");slNum(e,edge->lifetime<0?-edge->lifetime:edge->lifetime);
            text(12,y+11,line,WHITE,1);
            e=slCat(line,"FLAGS ");slNum(e,edge->flags);text(12,y+22,line,DIMC,1);
        }
        text(12,123,ltHouseStatus(status),status==LHP_OK?WHITE:GOLD,1);
        text(12,134,"ALL ORIGINAL LINKS STAY IN CARD",DIMC,1);
        text(12,147,"L/R PAIR   B BACK",GOLD,1);uiPresent();
    }
}
/* Export all cards in one paused menu so needs, stats and the relationship
   snapshot cannot drift between the member pages. The scope-2 companion
   requires a sequel build with household restoration. Marking copied
   pages is visit-local only. No change to source saves or active character. */
static void ltHouseExport(void){
    LhHouse h;int members[LH_N];u8 packet[LT_MAX];
    if(!ltCaptureHouse(&h,members)){toast("HOUSEHOLD CANNOT BE MATCHED SAFELY");return;}
    int status=ltHousePreflight(&h,members),canMap=status==LHP_OK;
    int n=lh_encode(&h,packet,sizeof packet);
    if(!n){toast("HOUSEHOLD NEEDS NEWER FORMAT");return;}
    const char*items[LH_N+2];char names[LH_N][32];items[0]="RELATIONSHIP COMPANION";
    for(int i=0;i<h.count;i++){
        char*e=slNum(names[i],i+1);e=slCat(e,"  ");
        if(i){e=slCat(e,hhM[members[i]].name);e=slCat(e," ");slCat(e,hhM[members[i]].last);}
        else slCat(e,"CURRENT BORE");
        items[i+1]=names[i];
    }
    items[h.count+1]="REVIEW FAMILY LINKS";
    for(;;){
        int c=menu("HOUSEHOLD LEGACY CARDS",items,h.count+2);
        if(c<0)return;
        if(c==h.count+1){ltHouseReview(&h,items+1,status);continue;}
        if(c==0){
            ltShowPacket(packet,n,"HOUSEHOLD RELATIONSHIPS","RELATIONSHIP","COMPANION",
                         canMap?"COPY EVERY FULL MEMBER CARD":"FAMILY LINKS NEED REVIEW","NEEDS FAMILY-IMPORT BUILD",0);
        }else{
            LtRecord r;int changed=ltCapture(&r,members[c-1]);
            if(lh_card_slot(&h,&r)!=c-1){toast("HOUSEHOLD CHANGED  REOPEN EXPORT");return;}
            ltShow(&r,changed);
        }
    }
}
static void ltExport(void){
    if(!sgPid){toast("OPEN A SAVED LIFE FIRST");return;}
    const char*items[HH_MAX+2];int members[HH_MAX+2],n=0;
    items[n]="CURRENT BORE";members[n++]=-1;
    for(int i=0;i<hhN&&n<HH_MAX+1;i++){
        if(hhM[i].uid==hhPUid)continue;
        items[n]=hhM[i].name;members[n++]=i;
    }
    if(hhN){items[n]="ENTIRE HOUSEHOLD";members[n++]=-2;}
    int c=menu("EXPORT WHICH BORE?",items,n);
    if(c<0)return;
    if(members[c]==-2){ltHouseExport();return;}
    LtRecord r;int changed=ltCapture(&r,members[c]);
    /* Shorter cards trade off optional data, not identity or appearance.
       The full record remains the default and never duplicates shared
       active-life skills into another household member. */
    static const char*const sizeNames[]={"FULL RECORD","LOOK AND LIVE STATS","IDENTITY AND LOOK"};
    char sizeRows[3][36];const char* sizes[4];
    for(int i=0;i<3;i++){
        LtRecord preview=r;u8 bytes[LT_MAX];
        if(i==1)preview.present&=LT_NEEDS|LT_SKILLS|LT_EFFECTS;
        if(i==2)preview.present=0;
        int n=lt_encode(&preview,bytes,sizeof bytes);
        char*e=slCat(sizeRows[i],sizeNames[i]);e=slCat(e,"  ");
        if(n){e=slNum(e,lt_page_count(n));slCat(e," PAGES");}
        else slCat(e,"UNAVAILABLE");
        sizes[i]=sizeRows[i];
    }
    sizes[3]="BACK";
    int kind=menu("HOW MUCH TO TRANSFER?",sizes,4);
    if(kind<0||kind==3)return;
    if(kind==1)r.present&=LT_NEEDS|LT_SKILLS|LT_EFFECTS;
    if(kind==2)r.present=0;
    ltShow(&r,changed);
}
