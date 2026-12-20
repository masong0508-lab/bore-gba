// gotchi.h - BOREAGOTCHI!'s MODE: THE HANDHELD. A keychain egg with a little LCD, and on it a pixel blob that needs you, constantly.
//   THE BLOB  hatches from an egg, then grows: BABY, CHILD, TEEN, ADULT. Who it grows into depends on how you look after it: few CARE MISTAKES
//             and some discipline make a SUPER BORE, too many snacks a CHILL BORE (half-shut eyes, very relaxed), neglect a SLOB BORE.
//   NEEDS     HUNGER and HAPPY (four hearts each), DISCIPLINE, WEIGHT. It poops, it gets sick when the poop sits, it sleeps at night (turn the light
//             off). When it needs something the ATTENTION icon lights up; leave it lit too long and that is a CARE MISTAKE. Sometimes it calls for
//             nothing at all: that is a test, and SCOLD is the answer. Neglect it badly and it goes back to its home planet (a new egg is waiting).
//   ICONS     LEFT RIGHT pick, A uses: FEED (a MEAL or a SNACK), LIGHT, PLAY (WHICH WAY?, COPY CAT, HEARTBEAT, STAR CATCH, FIREFLY FLIP, MOON HOP, FRUIT TRAIL, LANTERN DASH), MEDICINE, CLEAN, STATS,
//             SCOLD, and the ATTENTION light. B leaves.
//   TIME      runs while you hold it (a tick every half second) and while you live your life (a tick every game minute), so it keeps you company.
//             While you play, a hungry or messy blob BEEPS at you now and then.
// SAVED at GO_OFF (20 bytes, and the player save's chunk 'H'). Missions (expand.h): goStage, and the GA_ events through stQEvent.
#define GO_LEN 20
_Static_assert(GO_OFF+GO_LEN<=BD_OFF,"the handheld's block runs into the board block");
enum { GS_EGG, GS_BABY, GS_CHILD, GS_TEEN, GS_ADULT };
enum { GF_SICK=1, GF_SLEEP=2, GF_DARK=4, GF_CALL=8, GF_FAKE=16, GF_ON=32 };
typedef struct { u8 stage, form; u16 age; u8 hun, hap, disc, wt, poop, fl, miss, needT, snk, meal, nm, sub; } Gotchi;
static Gotchi go EWRAM_BSS;
static const char* const goNames[8]={"BLOBERT","SNORLOCK","MEH-CHAN","DOZY","SIR SIGH","YAWNIE","PUDDLE","KEVIN"};
static const char* const goStNm[5]={"EGG","BABY","CHILD","TEEN","ADULT"};
static const char* const goFormNm[5][3]={{"EGG","",""},{"BLOBBY","",""},{"BORELET","",""},{"ANGSTY BORE","SLOUCHY BORE",""},{"SUPER BORE","SLOB BORE","CHILL BORE"}};
static u8 goSum(volatile const u8*m){ u8 s=0x47; for(int i=2;i<GO_LEN-1;i++) s=(u8)(s*5+m[i]); return s; }
static void goPack(volatile u8*m){ m[0]='G'; m[1]='O'; m[2]=go.stage; m[3]=go.form; m[4]=(u8)go.age; m[5]=(u8)(go.age>>8); m[6]=go.hun; m[7]=go.hap; m[8]=go.disc; m[9]=go.wt;
    m[10]=go.poop; m[11]=go.fl; m[12]=go.miss; m[13]=go.needT; m[14]=go.snk; m[15]=go.meal; m[16]=go.nm; m[17]=go.sub; m[18]=0; m[19]=goSum(m); }
static int goUnpack(volatile const u8*m){ if(m[0]!='G'||m[1]!='O'||m[19]!=goSum(m)||m[2]>GS_ADULT) return 0;
    // The checksum alone cannot validate an imported form index. Keep the
    // saved pet and clamp impossible forms rather than indexing outside art.
    go.stage=m[2]; go.form=m[3]; if(go.form>(go.stage==GS_ADULT?2:go.stage==GS_TEEN?1:0)) go.form=0; go.age=(u16)(m[4]|(m[5]<<8)); go.hun=m[6]; go.hap=m[7]; go.disc=m[8]; go.wt=m[9]; go.poop=m[10]; go.fl=m[11]; go.miss=m[12]; go.needT=m[13];
    go.snk=m[14]; go.meal=m[15]; go.nm=m[16]&7; go.sub=m[17]; return 1; }
static void goClear(void){ Gotchi z={0}; go=z; goStage=0; }
static void goSave(void){ goPack(SRAM_BASE+GO_OFF); }
static void goLoad(void){ goClear(); if(!goUnpack(SRAM_BASE+GO_OFF)) goClear(); goStage=(go.fl&GF_ON)?go.stage:0; }
static int goHas(void){ return xpHave(XP_GOTCHI)&&(go.fl&GF_ON)&&go.stage>GS_EGG; }   // (self.h: CHECK THE BOREAGOTCHI)
static void goNew(void){ goClear(); go.fl=GF_ON; go.hun=4; go.hap=4; go.wt=5; go.nm=(u8)(rnd8()&7); goStage=0; }
static int goNeeds(void){ return go.stage>GS_EGG&&(go.hun==0||go.hap==0||go.poop||(go.fl&GF_SICK)||((go.fl&GF_SLEEP)&&!(go.fl&GF_DARK))||(go.fl&GF_FAKE)); }
// ---- one tick of its life (a game minute, or half a second in your hand) ----
static void goTick(void){
    if(!(go.fl&GF_ON)) return;
    if(go.age<65000) go.age++;
    if(go.stage==GS_EGG){ if(go.age>=20){ go.stage=GS_BABY; go.age=0; go.hun=3; go.hap=3; } goStage=go.stage; return; }
    int night=simIsNight(), sl=(go.fl&GF_SLEEP)!=0;
    if(night&&!sl&&go.stage>=GS_CHILD){ go.fl|=GF_SLEEP; } else if(!night&&sl){ go.fl&=(u8)~(GF_SLEEP|GF_DARK); }
    sl=(go.fl&GF_SLEEP)!=0;
    int rate=go.stage==GS_BABY?30:go.stage==GS_CHILD?45:60; if(sl) rate*=3;
    if(go.age%rate==0&&go.hun) go.hun--;
    if(go.age%(rate+10)==0&&go.hap) go.hap--;
    if(!sl&&go.meal&&go.age%90==45&&go.poop<3) go.poop++;
    if(go.poop&&go.age%60==30&&((int)rnd8()*100>>8)<35) go.fl|=GF_SICK;
    if(!(go.fl&GF_FAKE)&&!goNeeds()&&!sl&&go.age%150==75&&(rnd8()&1)) go.fl|=GF_FAKE;   // a test: it calls for nothing
    if(goNeeds()){ go.fl|=GF_CALL; if(++go.needT>=15){ go.needT=0; if(go.miss<99) go.miss++; if(go.fl&GF_FAKE) go.fl&=(u8)~GF_FAKE; } }
    else { go.fl&=(u8)~GF_CALL; go.needT=0; }
    // growing up
    static const u16 grow[5]={0,240,720,1440,0};
    if(go.stage<GS_ADULT&&go.age>=grow[go.stage]){ go.stage++; go.age=0;
        if(go.stage==GS_TEEN) go.form=go.miss<=2?0:1;
        if(go.stage==GS_ADULT) go.form=go.snk>go.meal&&go.snk>=6?2:(go.miss<=2&&go.disc>=50)?0:1;
        go.miss=0; }
    if(go.hun==0&&go.hap==0&&(go.fl&GF_SICK)&&go.miss>=12){ go.fl&=(u8)~GF_ON; go.stage=0; }   // badly neglected: it goes home (to its planet)
    goStage=go.stage;
}
static u8 goBeepT;
static void goMinute(void){   // sims.h simMinute: it lives on while you play, and beeps when it needs you
    if(!xpHave(XP_GOTCHI)||!(go.fl&GF_ON)) return; /* suspend, not erase, a removed pack's pet */
    goTick(); goSave();
    if(goNeeds()&&go.stage>GS_EGG&&++goBeepT>=45){ goBeepT=0; lnote="YOUR BOREAGOTCHI IS BEEPING"; lnoteT=120; sfxPlay(SFX_TICK); }
}
// ---- the LCD: 32 x 16 dots ----
#define GL_X 56
#define GL_Y 50
#define GL_P 4
// One bit per LCD dot; the last displayed rows make an unchanged picture free.
// Both bitmaps together use 128 bytes instead of the old 512-byte byte grid.
#include "gotchi_parts.h"
#include "gotchi_case.h"
static u16 goKit EWRAM_BSS;
static u32 goDot[16] EWRAM_BSS, goDrawn[16] EWRAM_BSS;
static u8 goLcdValid EWRAM_BSS, goLcdDark EWRAM_BSS;
static void gdClear(void){ for(int y=0;y<16;y++) goDot[y]=0; }
static void gdArt(const char* const*a,int h,int x0,int y0,int fl){ for(int r=0;r<h;r++){ const char*s=a[r]; for(int q=0;s[q];q++){ if(s[q]!='#') continue; int x=x0+(fl?(int)(15-q):q), y=y0+r; if(x>=0&&x<32&&y>=0&&y<16) goDot[y]|=1u<<x; } } }
/* Use the same expressive LCD stamps as the December 9 overlay. Every
 * visible dot must be '#', including the sleepy eyes on the slouchy
 * teen and the adult in a pompom hat. */
static const char* const gaEgg[2][12]={
    {".....##.....","....#..#....","...#....#...","..#..##..#..",
    ".#..####..#.",".#...##...#.",".#......#.#.",".#.##.....#.",
    ".#.##.##..#.","..#......#..","...######...","............"},
    {"............","....##......","...#..##....","..#.....#...",
    ".#..##...#..",".#.####..#..",".#..##..#.#.",".#........#.",
    ".#.##.##..#.","..#......#..","...######...","............"}};
static const char* const gaBaby[8]={".....##....","....#......","..######...",".#......#..",
    "#...#..#.#.","#.....#..#.",".#......#..","..######..."};
static const char* const gaChild[10]={"....#...#...","...######...","..#......#..",".#...#..#.#.",
    ".#...#..#.#.",".#....##..##","###.......#.","...######...",
    "...#...#....","..##...##..."};
static const char* const gaTeen[2][12]={
    {"....#..##....","...####.#....","..#.....###..",".#.........#.",
    ".#...##..###.",".#....#...##.",".#......#..#.","..#.......#..",
    "..#########..",".##.#....#.##","....#....#...","...##....##.."},
    {".............","....#####....","...#.....##..","..#........#.",
    ".#..###.##.#.",".#.........#.",".#....###..#.","..#.......#..",
    "..#########..","..#.#....#.#.","....#....#...","...##....##.."}};
static const char* const gaAdult[3][14]={
    {"......#......","..#..###..#..","..#########..","..#.......#..",
    ".#...#...#.#.",".#...#...#.#.",".#....#.#..#.","..#....#..#..",
    "..#########..",".##.#.##.#.##","#...#..#.#...","###.######...",
    "....#....#...","...##....##.."},
    {"....####.....","..##....##...",".#...###..#..",".#.....##..#.",
    ".#...##..###.",".#.........#.",".#.....###.#.","#..........#.",
    "#.##......#.#","#..#.....#..#",".#.........#.","..#########..",
    "..##.....##..","............."},
    {".....##......",".....##......","...######....","..#.#.#..#...",
    ".##########..",".#.........#.",".#..###.##.#.",".#.........#.",
    ".#....#..#.#.","..#....##.#..","...#######...","..#.#...#.#..",
    "..#.#...#.#..",".##.#...#.##."}};
static const char* const gaPoop[4]={".#..","..#.",".##.","####"};
static const char* const gaSkull[5]={".###.","#.#.#","#####",".###.",".#.#."};
static const char* const gaZ[5]={"###.","..#.",".#..","###.","...."};
static void goScene(int fr,int look){   // the blob on the LCD (look: -1 left, 1 right, 0 as it likes)
    gdClear();
    int bob=fr&1;
    if(!(go.fl&GF_ON)) return;
    if((go.fl&GF_SLEEP)&&(go.fl&GF_DARK)){ gdArt(gaZ,5,24,2+bob,0); return; }
    int fl=look?look<0:(fr&2)!=0;
    /* gdArt mirrors in a 16-dot cell. Center each narrower pose in
     * the cell before reflecting, otherwise babies skip sideways on a turn. */
    int inset=go.stage==GS_BABY?3:go.stage==GS_CHILD?2:1;
    int x=8+(fl?-inset:inset)+(look?0:2*((fr>>1)%3-1));
    if(!gp_pose(goDot,goKit,go.stage,(unsigned)fr,look,0))switch(go.stage){
    case GS_EGG: gdArt(gaEgg[bob],12,10,3,0); break;
    case GS_BABY: gdArt(gaBaby,8,x,7-bob,fl); break;
    case GS_CHILD: gdArt(gaChild,10,x,5-bob,fl); break;
    case GS_TEEN: gdArt(gaTeen[go.form&1],12,x,3-bob,fl); break;
    default: gdArt(gaAdult[go.form<3?go.form:0],14,x,2-bob,fl); break; }
    /* Reserve two outer lanes for explicit Which Way and Copy Cat cues.
     * Symmetric face parts must be playable too. */
    if(look){
        static const u8 cue[2][5]={{8,4,31,4,8},{2,4,31,4,2}};
        for(int i=0;i<5;i++)goDot[6+i]|=(u32)cue[look>0][i]<<(look>0?27:0);
        return;
    }
    for(int i=0;i<go.poop;i++) gdArt(gaPoop,4,28-(i&1)*4,12-(i>>1)*5,0);
    if(go.fl&GF_SICK) gdArt(gaSkull,5,1,1,0);
    if(go.fl&GF_SLEEP) gdArt(gaZ,5,24,1,0);
}
static void goLcd(int dark){   // repaint changed dots; palette changes and an overwritten LCD redraw the complete panel
    u16 bg=dark?RGB(5,8,4):RGB(19,23,14), on=dark?RGB(17,21,12):RGB(4,6,3), off=dark?RGB(6,9,5):RGB(17,21,12);
    int full=!goLcdValid||goLcdDark!=(dark!=0);
    if(full) rect(GL_X-4,GL_Y-4,32*GL_P+8,16*GL_P+8,bg);
    for(int y=0;y<16;y++){
        u32 changed=full?~0u:goDot[y]^goDrawn[y];
        for(int x=0;changed;x++,changed>>=1) if(changed&1u)
            rect(GL_X+x*GL_P,GL_Y+y*GL_P,GL_P-1,GL_P-1,(goDot[y]&(1u<<x))?on:off);
        goDrawn[y]=goDot[y];
    }
    goLcdValid=1; goLcdDark=(u8)(dark!=0);
}
static const char* const goIconNm[8]={"FEED","LIGHT","PLAY","MEDICINE","CLEAN","STATS","SCOLD","ATTENTION"};
static void goIcon(int i,int x,int y,int on,int lit){   // 9 x 7 icons above and below the LCD
    static const char* const ic[8][7]={
      {"...#.....","..#.##...",".#####...","#######..","#######..",".#####...","........."},   // an apple
      {"...###...","..#...#..","..#...#..","...#.#...","...###...","...###...","........."},   // a bulb
      {".#######.","#..#....#","#.###.#.#","#..#..#.#","#.......#",".#######.","........."},   // a controller
      {"...###...","...#.#...",".###.###.",".#.....#.",".###.###.","...#.#...","...###..."},   // a cross
      {"..#.#.#..","...#.#...","..#####..","...###...","...###...","..#####..","........."},   // a brush (the duck)
      {"#........","#..#.....","#..#..#..","#.##..#..","#.##.##..","#########","........."},   // a meter
      {".#####...",".#...#...",".#.#.#...",".#####...","...#.....","...###...","........."},   // a finger wagging
      {"...#.....","..###....","..###....",".#####...",".#####...","#######..","...#....."}};  // a bell
    u16 c=on?GO_INK:lit?GO_GOLD:RGB(22,25,29);
    goInset(x-3,y-3,24,20,on?GO_PEARL:RGB(10,13,19));
    goInset(x-2,y-2,22,18,on?(lit?GO_GOLD:GO_MINT):RGB(6,8,15));
    for(int r=0;r<7;r++) for(int q=0;q<9;q++)
        if(ic[i][r][q]=='#') rect(x+q*2,y+r*2,2,2,c);
}
static const char*goMa; static const char*goMb; static u8 goMT;   // the message on show (redrawn with the rest) and how long it stays
static void goBody(void){
    /* A full redraw also closes any timed game prompt. Its text can
     * point at temporary round data that is no longer current. */
    goMa=goMb=0; goMT=0;
    goLcdValid=0;
    goHousing();
    /* Raised keyring and a recessed key hint clear of the LCD & captions. */
    disc(29,29,10,RGB(16,5,12));
    disc(29,28,9,RGB(15,17,22));
    disc(28,27,8,GO_PEARL);
    disc(29,28,6,GO_INK);
    disc(214,29,6,RGB(14,5,13));
    disc(214,29,4,RGB(24,17,22));
    rect(211,28,6,2,GO_INK);
    goMeters(go.hun,go.hap,go.stage==GS_EGG,go.age);
    /* Visible in minigames. The care screen replaces both with actions. */
    text(120-tw("BOREAGOTCHI",1)/2,28,"BOREAGOTCHI",GO_MINT,1);
    text(120-tw("B  OR  START  EXIT",1)/2,126,"B  OR  START  EXIT",GO_PEARL,1);
}
static void goIcons(int sel){
    goInset(198,18,32,22,GO_INK);
    text(214-tw("SELECT",1)/2,22,"SELECT",GO_GOLD,1);
    text(214-tw("LOOK",1)/2,31,"LOOK",GO_PEARL,1);
    rect(48,20,144,21,GO_PANEL);
    rect(48,120,144,20,GO_PANEL);
    for(int i=0;i<8;i++){
        int x=59+(i&3)*35, y=i<4?GL_Y-26:GL_Y+16*GL_P+9;
        goIcon(i,x,y,i==sel,i==7&&(go.fl&GF_CALL));
    }
    goMeters(go.hun,go.hap,go.stage==GS_EGG,go.age);
}
static void goMsgDraw(void){ rect(0,0,SW,9,GO_INK); if(goMa) text(120-tw(goMa,1)/2,1,goMa,RGB(31,26,6),1);
    rect(GL_X-6,GL_Y+16*GL_P+26,32*GL_P+12,10,GO_INK); if(goMb) text(120-tw(goMb,1)/2,GL_Y+16*GL_P+27,goMb,WHITE,1); }
static void goMsg(const char*a,const char*b){ goMa=a; goMb=b; goMT=150; goMsgDraw(); }   // a line at the top, one under the LCD
static void goStats(void){   // STATS: hearts and numbers on the LCD's place
    goLcdValid=0;
    u16 prev=keyNow();
    for(int page=0;page<2;){
        u16 k=keyNow(), pr=k&~prev; prev=k;
        rect(GL_X-4,GL_Y-4,32*GL_P+8,16*GL_P+8,RGB(19,23,14));
        if(page==0){ text(GL_X,GL_Y,"HUNGER",RGB(4,6,3),1); text(GL_X,GL_Y+30,"HAPPY",RGB(4,6,3),1);
            for(int i=0;i<4;i++){ u16 c=i<go.hun?RGB(4,6,3):RGB(15,18,11); disc(GL_X+8+i*14,GL_Y+18,5,c); c=i<go.hap?RGB(4,6,3):RGB(15,18,11); disc(GL_X+8+i*14,GL_Y+48,5,c); } }
        else { char b[32]; char*e=slCat(b,goNames[go.nm]); text(GL_X,GL_Y,b,RGB(4,6,3),1);
            e=slCat(b,goStNm[go.stage]); if(go.stage>=GS_TEEN){ e=slCat(e,"  "); slCat(e,goFormNm[go.stage][go.form]); } text(GL_X,GL_Y+11,b,RGB(4,6,3),1);
            e=slCat(b,"AGE "); e=slNum(e,go.age/60); slCat(e," HOURS"); text(GL_X,GL_Y+22,b,RGB(4,6,3),1);
            e=slCat(b,"WEIGHT "); e=slNum(e,go.wt); slCat(e," G"); text(GL_X,GL_Y+33,b,RGB(4,6,3),1);
            e=slCat(b,"DISCIPLINE "); e=slNum(e,go.disc); slCat(e,"%"); text(GL_X,GL_Y+44,b,RGB(4,6,3),1);
            e=slCat(b,"CARE MISTAKES "); slNum(e,go.miss); text(GL_X,GL_Y+55,b,RGB(4,6,3),1); }
        uiPresentRect(GL_X-4,GL_Y-4,GL_X+32*GL_P+4,GL_Y+16*GL_P+4);
        if(pr&(K_A|K_RIGHT|K_DOWN)) page++; if(pr&(K_B|K_START)) break;
    }
}
static int goGameWait(int frames,u16*prev){   // every game's result/watch pause accepts the same exit buttons
    for(int t=0;t<frames;t++){ vsync(); u16 k=keyNow(),pr=k&~*prev; *prev=k; if(pr&(K_B|K_START)) return 0; }
    return 1;
}
static void goRoundMsg(const char*title,int round,int won){
    static char b[20] EWRAM_BSS; char*e=slCat(b,"ROUND "); e=slNum(e,round+1); e=slCat(e,"  WINS "); slNum(e,won); goMsg(title,b);
}
static int goPlay(void){   // WHICH WAY? it looks left or right: guess first. 5 rounds, 3 to win
    int won=0; u16 prev=keyNow();
    for(int r=0;r<5;r++){
        int guess=0;
        for(int t=0;!guess;t++){ u16 k=keyNow(), pr=k&~prev; prev=k; if(pr&K_LEFT) guess=-1; if(pr&K_RIGHT) guess=1; if(pr&(K_B|K_START)) return -1;
            if((t&15)==0){ goScene(t>>4,0); goLcd(0); goRoundMsg("WHICH WAY? LEFT OR RIGHT",r,won); uiPresent(); } else vsync(); }
        int way=(rnd8()&1)?1:-1; goScene(0,way); goLcd(0); int ok=way==guess; won+=ok;
        goMsg(ok?"YES!":"NOPE",ok?"IT LOOKED YOUR WAY":"IT LOOKED THE OTHER WAY"); uiPresent(); sfxPlay(ok?SFX_STICK:SFX_BONK);
        if(!goGameWait(50,&prev)) return -1; }
    return won;
}
// Five memory rounds (2,3,4,5,6 turns): watch the blob, then repeat its
// directions. No additional saved state, and the original guessing game stays.
static int goMemory(void){
    int won=0;
    for(int r=0;r<5;r++){
        int len=r+2; u8 pattern=rnd8(); u16 prev=keyNow();
        for(int q=0;q<len;q++){
            goScene(q,(pattern&(1u<<q))?1:-1); goLcd(0);
            goMsg("COPY CAT  WATCH THE PATTERN",0); uiPresent();
            if(!goGameWait(36,&prev)) return -1;
            goScene(q,0); goLcd(0); uiPresent();
            if(!goGameWait(12,&prev)) return -1;
        }
        int ok=1;
        for(int q=0;q<len;q++){
            goScene(0,0); goLcd(0);
            { static char b[26]; char*e=slCat(b,"TURN "); e=slNum(e,q+1); e=slCat(e," OF "); slNum(e,len); goMsg("LEFT OR RIGHT  REPEAT IT",b); }
            uiPresent();
            for(;;){ vsync(); u16 k=keyNow(),pr=k&~prev; prev=k; if(pr&(K_B|K_START)) return -1;
                int dir=(pr&K_LEFT)?-1:(pr&K_RIGHT)?1:0;
                if(dir){ if(dir!=((pattern&(1u<<q))?1:-1)) ok=0; goScene(0,dir); goLcd(0); uiPresent(); break; } }
        }
        won+=ok; goMsg(ok?"PATTERN PERFECT":"PATTERN MISSED",ok?"YOU REMEMBERED":"TRY THE NEXT ROUND");
        uiPresent(); sfxPlay(ok?SFX_STICK:SFX_BONK);
        if(!goGameWait(45,&prev)) return -1;
    }
    return won;
}
// A visual timing game: stop the moving dot inside the box. The window gets
// narrower and the dot quicker over five rounds; a held A cannot win again.
static void goBeatScene(int pos,int left,int width){
    gdClear(); u32 box=((1u<<(width+2))-1u)<<(left-1);
    goDot[3]=goDot[11]=box;
    for(int y=4;y<11;y++) goDot[y]=(1u<<(left-1))|(1u<<(left+width));
    for(int y=6;y<9;y++) goDot[y]|=1u<<pos;
}
static int goHeartbeat(void){
    static const u8 pace[5]={4,4,3,3,2};
    int won=0; u16 prev=keyNow();
    for(int r=0;r<5;r++){
        int width=7-r, left=6+rnd8()%16, pos=0, dir=1, step=0, ok=0, hit=0;
        goBeatScene(pos,left,width); goLcd(0); goRoundMsg("HEARTBEAT  A IN THE BOX",r,won); uiPresent();
        for(int t=0;t<180;t++){
            u16 k=keyNow(),pr=k&~prev; prev=k;
            if(pr&(K_B|K_START)) return -1;
            if(pr&K_A){ hit=1; ok=pos>=left&&pos<left+width; break; }   // judge the position the player actually saw
            if(++step>=pace[r]){
                step=0; pos+=dir; if(pos==31||pos==0) dir=-dir;
                goBeatScene(pos,left,width); goLcd(0);
                uiPresentRect(GL_X-4,GL_Y-4,GL_X+32*GL_P+4,GL_Y+16*GL_P+4);
            } else vsync();
        }
        won+=ok;
        goMsg(ok?"RIGHT ON THE BEAT":hit?"JUST MISSED":"TIME IS UP",ok?"A HAPPY LITTLE HEART":"TRY THE NEXT ROUND");
        uiPresent(); sfxPlay(ok?SFX_STICK:SFX_BONK);
        if(!goGameWait(45,&prev)) return -1;
    }
    return won;
}
/* STAR CATCH: steer a five-dot basket under a falling star. All positions
   are LCD dots; the result is judged after the last visible fall step.
   Uses the existing dirty-dot cache, no new persistent pet state. */
static void goStarScene(int basket,int star,int y){
    gdClear();
    goDot[y]=(7u<<(star-1));
    goDot[y-1]|=1u<<star;
    goDot[14]=(1u<<(basket-2))|(1u<<(basket+2));
    goDot[15]=31u<<(basket-2);
}
static int goStarCatch(void){
    int won=0;u16 prev=keyNow();
    for(int r=0;r<5;r++){
        int star=2+(rnd8()+7*r)%28,basket=15,y=1,step=0,motion=0;
        goStarScene(basket,star,y);goLcd(0);goRoundMsg("STAR CATCH  STEER THE BASKET",r,won);uiPresent();
        while(y<13){
            u16 k=keyNow(),pr=k&~prev;prev=k;
            if(pr&(K_B|K_START))return -1;
            int old=basket,oldY=y;
            if(++motion>=2){
                motion=0;
                if((k&(K_LEFT|K_RIGHT))==K_LEFT&&basket>2)basket--;
                if((k&(K_LEFT|K_RIGHT))==K_RIGHT&&basket<29)basket++;
            }
            if(++step>=5-r/2){step=0;y++;}
            if(basket!=old||y!=oldY){
                goStarScene(basket,star,y);goLcd(0);
                uiPresentRect(GL_X-4,GL_Y-4,GL_X+32*GL_P+4,GL_Y+16*GL_P+4);
            }else vsync();
        }
        int ok=star>=basket-2&&star<=basket+2;won+=ok;
        goMsg(ok?"STAR CAUGHT":"STAR MISSED",ok?"IT LOVES THE STARS":"TRY THE NEXT ROUND");
        uiPresent();sfxPlay(ok?SFX_STICK:SFX_BONK);
        if(!goGameWait(45,&prev))return -1;
    }
    return won;
}
#include "gotchi_firefly.h"
static void goFireScene(unsigned remaining,int cursor,int hint){
    unsigned lights=gf_lights(remaining);
    gdClear();
    for(int i=0;i<9;i++){
        int x=2+(i%3)*10,y=(i/3)*5;
        unsigned cap=(lights&(1u<<i))?14u:4u,mid=(lights&(1u<<i))?31u:10u;
        goDot[y+1]|=cap<<(x+1);goDot[y+2]|=mid<<(x+1);goDot[y+3]|=cap<<(x+1);
        if(i==cursor){goDot[y]|=99u<<x;goDot[y+4]|=99u<<x;}
        if(i==hint){goDot[y+1]|=(1u<<(x-2))|(1u<<(x+7));goDot[y+3]|=(1u<<(x-2))|(1u<<(x+7));}
    }
}
static char goPuzzleMsg[36] EWRAM_BSS;
static void goFireDraw(int round,unsigned remaining,int cursor,int flips,int hint){
    char*e=slCat(goPuzzleMsg,"R");e=slNum(e,round+1);e=slCat(e," FLIPS ");e=slNum(e,flips);
    e=slCat(e," NEED ");slNum(e,gf_min(remaining));
    goFireScene(remaining,cursor,hint);goLcd(0);
    goMsg(hint==-2?"TOO FEW FLIPS  SELECT RESET":"FIREFLY FLIP  A FLIP  R HINT",goPuzzleMsg);uiPresent();
}
static int goFirefly(void){
    int won=0;u16 prev=keyNow();
    for(int r=0;r<5;r++){
        unsigned remaining=gf_open[r];int cursor=4,flips=r+3,hint=-1,dirty=1;
        while(remaining&&flips){
            if(dirty){goFireDraw(r,remaining,cursor,flips,hint);dirty=0;}
            else vsync();
            u16 k=keyNow(),pr=k&~prev;prev=k;
            if(pr&(K_B|K_START))return -1;
            if(pr&K_SEL){remaining=gf_open[r];cursor=4;flips=r+3;hint=-1;dirty=1;continue;}
            if(pr&K_R){hint=gf_hint(remaining,flips);dirty=1;continue;}
            if(pr&K_A){remaining^=1u<<cursor;flips--;hint=-1;dirty=1;sfxPlay(SFX_TICK);continue;}
            int next=cursor;
            if((pr&K_LEFT)&&cursor%3)next--;
            else if((pr&K_RIGHT)&&cursor%3!=2)next++;
            else if((pr&K_UP)&&cursor>=3)next-=3;
            else if((pr&K_DOWN)&&cursor<6)next+=3;
            if(next!=cursor){cursor=next;dirty=1;}
        }
        int ok=!remaining;won+=ok;
        goFireScene(remaining,cursor,-1);goLcd(0);goMsg(ok?"ALL NINE AGLOW":"OUT OF FLIPS",ok?"IT LOVES THE LIGHTS":"TRY THE NEXT ROUND");
        uiPresent();sfxPlay(ok?SFX_STICK:SFX_BONK);
        if(!goGameWait(45,&prev))return -1;
    }
    return won;
}
#include "gotchi_trail.h"
/* The original Moon Hop approach, judged against the visible LCD obstacle. */
static void goHopScene(int round,int x,int jump){
    int rise=gh_height[jump],base=13-rise,h=2+round/2,wide=round>=3?3:2;
    gdClear();goDot[0]=0x01800000;goDot[1]=0x00c00000;
    goDot[2]=0x00c00100|(1u<<((x+11)&31));goDot[3]=0x01800000;
    goDot[5]|=1u<<((x+22)&31);goDot[14]=0xffffffffu;goDot[15]=0x11111111u<<(x&3);
    goDot[base-4]|=14u<<3;goDot[base-3]|=23u<<3;
    goDot[base-2]|=31u<<3;goDot[base-1]|=14u<<3;
    goDot[base]|=(jump?10u:(x&1)?17u:6u)<<3;
    for(int i=0;i<h;i++)goDot[13-i]|=((1u<<wide)-1u)<<x;
}
static int goMoonHop(void){
    int won=0;u16 prev=keyNow();
    for(int r=0;r<GT_ROUNDS;r++){
        int jump=0,ok=1,pace=4-r/2;
        for(int x=29;x>=0;x--){
            goHopScene(r,x,jump);goLcd(0);
            if(x==29){goRoundMsg("MOON HOP  A TO JUMP",r,won);uiPresent();}
            else uiPresentRect(GL_X-4,GL_Y-4,GL_X+32*GL_P+4,GL_Y+16*GL_P+4);
            int press=0;
            for(int t=0;t<pace;t++){
                u16 k=keyNow(),pr=k&~prev;prev=k;
                if(pr&(K_B|K_START))return -1;
                if(pr&K_A)press=1;
                if(t+1<pace)vsync();
            }
            if(!gh_clear(r,x,jump)){ok=0;break;}
            jump=gh_next(jump,press);
        }
        won+=ok;goMsg(ok?"OVER THE MOON":"MIND THE ROCK",ok?"A SAFE LANDING":"TRY THE NEXT ROUND");
        uiPresent();sfxPlay(ok?SFX_STICK:SFX_BONK);
        if(!goGameWait(45,&prev))return -1;
    }
    return won;
}
/* Four dots per tile; immutable original mazes, reversible bounded moves. */
static void goTrailScene(const GtLevel*l,const GtRun*r){
    gdClear();
    for(int k=0;k<32;k++){
        int x=(k&7)*4,y=(k>>3)*4;
        unsigned shape=k==r->pos?0x7d57u:(r->left>>k)&1?0x0272u:(l->walls>>k)&1?0xf9ffu:0;
        for(int i=0;i<4;i++,shape>>=4)goDot[y+i]|=(shape&15u)<<x;
    }
}
static void goTrailDraw(int round,const GtLevel*l,const GtRun*r,int hint){
    static const char*const directions[]={"FRUIT TRAIL  GO LEFT","FRUIT TRAIL  GO RIGHT","FRUIT TRAIL  GO UP","FRUIT TRAIL  GO DOWN"};
    int distance=gt_distance(round,r),steps=l->limit-r->used;
    char*e=slCat(goPuzzleMsg,"R");e=slNum(e,round+1);e=slCat(e," STEPS ");e=slNum(e,steps);
    e=slCat(e," NEED ");slNum(e,distance);
    goTrailScene(l,r);goLcd(0);
    goMsg(distance>steps?"FRUIT TRAIL  UNDO OR A RESET":hint>=0&&hint<4?directions[hint]:"FRUIT TRAIL A RESET SEL UNDO R HINT",goPuzzleMsg);uiPresent();
}
static int goFruitTrail(void){
    int won=0;u16 prev=keyNow();
    for(int round=0;round<GT_ROUNDS;round++){
        const GtLevel*l=&gtLevels[round];GtRun run;gt_reset(l,&run);
        int dirty=1,hint=-1;
        while(run.left&&run.used<l->limit){
            if(dirty){goTrailDraw(round,l,&run,hint);dirty=0;}else vsync();
            u16 k=keyNow(),pr=k&~prev;prev=k;
            if(pr&(K_B|K_START))return -1;
            if(pr&K_A){gt_reset(l,&run);hint=-1;dirty=1;continue;}
            if(pr&K_SEL){if(gt_undo(&run)){hint=-1;dirty=1;}continue;}
            if(pr&K_R){hint=gt_hint(round,&run);dirty=1;continue;}
            int dir=pr&K_LEFT?0:pr&K_RIGHT?1:pr&K_UP?2:pr&K_DOWN?3:-1;
            if(dir>=0){int moved=gt_move(l,&run,dir);if(moved){hint=-1;dirty=1;sfxPlay(moved==2?SFX_STICK:SFX_TICK);}}
        }
        int ok=!run.left;won+=ok;
        goTrailScene(l,&run);goLcd(0);goMsg(ok?"ALL FRUIT COLLECTED":"OUT OF STEPS",ok?"A HAPPY HARVEST":"TRY THE NEXT ROUND");
        uiPresent();sfxPlay(ok?SFX_STICK:SFX_BONK);
        if(!goGameWait(45,&prev))return -1;
    }
    return won;
}
/* LANTERN DASH: read each approaching two-lane gate and steer into the
 * open lane. The top row previews the following gate. Five rounds,
 * 4..8 gates and increasing speed; mirror the authored patterns with
 * the existing RNG. Every gate has one open lane. No save allocation. */
static const u8 goDashGate[5][8]={
    {1,0,2,1},
    {2,0,1,2,0},
    {0,2,1,0,1,2},
    {1,2,0,2,1,0,2},
    {2,1,0,2,0,1,2,0}
};
static inline unsigned goDashMask(int safe){
    unsigned m=0;
    for(int i=0;i<3;i++)if(i!=safe)m|=127u<<(2+10*i);
    return m;
}
static void goDashScene(int lane,int safe,int next,int y){
    gdClear();
    if(next>=0)goDot[0]=goDashMask(next);
    goDot[1]=0xffffffffu;
    for(int i=2;i<16;i++)goDot[i]=(1u<<10)|(1u<<20);
    goDot[y]|=goDashMask(safe);goDot[y+1]|=goDashMask(safe);
    unsigned shift=4u+10u*(unsigned)lane;
    goDot[13]|=2u<<shift;goDot[14]|=7u<<shift;goDot[15]|=7u<<shift;
}
static int goLanternDash(void){
    int won=0;u16 prev=keyNow();
    for(int r=0;r<5;r++){
        int lane=1,count=4+r,mirror=rnd8()&1,ok=1,pace=6-r;
        for(int gate=0;gate<count;gate++){
            int safe=goDashGate[r][gate],next=gate+1<count?goDashGate[r][gate+1]:-1;
            if(mirror){safe=2-safe;if(next>=0)next=2-next;}
            int shownLane=-1,shownY=-1;
            for(int frame=0;frame<9*pace;frame++){
                u16 k=keyNow(),pr=k&~prev;prev=k;
                if(pr&(K_B|K_START))return -1;
                if((pr&(K_LEFT|K_RIGHT))==K_LEFT&&lane>0)lane--;
                else if((pr&(K_LEFT|K_RIGHT))==K_RIGHT&&lane<2)lane++;
                int y=3+frame/pace;
                if(y!=shownY||lane!=shownLane){
                    goDashScene(lane,safe,next,y);goLcd(0);
                    if(!gate&&!frame){goRoundMsg("LANTERN DASH  LEFT OR RIGHT",r,won);uiPresent();}
                    else uiPresentRect(GL_X-4,GL_Y-4,GL_X+32*GL_P+4,GL_Y+16*GL_P+4);
                    shownLane=lane;shownY=y;
                }else vsync();
            }
            /* Judge the exact lane drawn on the final visible frame. */
            if(lane!=safe){ok=0;break;}
        }
        won+=ok;goMsg(ok?"GATES CLEARED":"GATE HIT",ok?"A BRIGHT LITTLE RUN":"TRY THE NEXT ROUND");
        uiPresent();sfxPlay(ok?SFX_STICK:SFX_BONK);
        if(!goGameWait(45,&prev))return -1;
    }
    return won;
}
/* The attention panel is a read-only care checklist. It recommends a
 * real action rather than consuming a tick or giving an automatic reward.
 * Sleeping pets still allow medicine and lights, but not meals or games.
 * A false call is handled last, after all real needs have been addressed. */
enum {GC_OK,GC_NOW,GC_WAIT,GC_EGG};
enum {GC_MED,GC_LIGHT,GC_FEED,GC_CLEAN,GC_PLAY,GC_SCOLD,GC_ROWS};
static const u8 goCareIcon[GC_ROWS]={3,1,0,4,2,6};
static int goCareState(int row){
    if(row<0||row>=GC_ROWS||!(go.fl&GF_ON))return GC_OK;
    if(go.stage==GS_EGG)return GC_EGG;
    int sleeping=(go.fl&GF_SLEEP)!=0;
    switch(row){
    case GC_MED:return go.fl&GF_SICK?GC_NOW:GC_OK;
    case GC_LIGHT:return sleeping&&!(go.fl&GF_DARK)?GC_NOW:GC_OK;
    case GC_FEED:return !go.hun?(sleeping?GC_WAIT:GC_NOW):GC_OK;
    case GC_CLEAN:return go.poop?(sleeping?GC_WAIT:GC_NOW):GC_OK;
    case GC_PLAY:return !go.hap?(sleeping?GC_WAIT:GC_NOW):GC_OK;
    case GC_SCOLD:
        if(!(go.fl&GF_FAKE))return GC_OK;
        return sleeping||!go.hun||!go.hap||go.poop||(go.fl&GF_SICK)?GC_WAIT:GC_NOW;
    default:return GC_OK;
    }
}
static int goCarePick(void){
    static const char*const names[GC_ROWS]={"MEDICINE","LIGHTS OUT","MEAL","CLEAN UP","PLAY","FALSE CALL"};
    static const char*const labels[]={"OK","NEEDS CARE","DEFERRED","AFTER HATCH"};
    int row=0,dirty=1;
    for(int i=0;i<GC_ROWS;i++)if(goCareState(i)==GC_NOW){row=i;break;}
    u16 prev=keyNow();
    for(;;){
        if(dirty){
            box(3,1,234,157);text(12,8,"CARE CHECKLIST",GOLD,1);
            text(12,20,go.stage==GS_EGG?"WAIT FOR YOUR EGG TO HATCH":go.fl&GF_SLEEP?"YOUR PET IS ASLEEP":"A GUIDE TO CURRENT NEEDS",DIMC,1);
            for(int i=0;i<GC_ROWS;i++){
                int y=34+15*i,status=goCareState(i);
                rect(9,y-2,222,14,i==row?RGB(9,18,20):RGB(4,8,13));
                text(14,y,names[i],i==row?GOLD:WHITE,1);
                text(145,y,labels[status],status==GC_NOW?GOLD:DIMC,1);
            }
            text(12,132,"UP/DOWN PICK   A GO TO ICON",WHITE,1);
            text(12,146,"B BACK   NO AUTOMATIC CARE",DIMC,1);
            uiPresent();dirty=0;
        }else vsync();
        u16 k=keyNow(),pr=k&~prev;prev=k;
        if(pr&(K_B|K_START))return -1;
        if(pr&K_A){
            if(goCareState(row)==GC_NOW)return goCareIcon[row];
            sfxPlay(SFX_BONK);continue;
        }
        if(pr&(K_UP|K_DOWN)){row=(row+(pr&K_UP?GC_ROWS-1:1))%GC_ROWS;dirty=1;}
    }
}
static void goAct(int i){
    if(!(go.fl&GF_ON)) return;
    if(go.stage==GS_EGG&&i!=5){ goMsg("IT IS STILL AN EGG","GIVE IT A MINUTE"); return; }
    int sl=(go.fl&GF_SLEEP)!=0;
    if(sl&&i!=1&&i!=5&&i!=3){ goMsg("SHHH  IT IS ASLEEP",0); return; }
    switch(i){
    case 0: { static const char* const fd[2]={"A MEAL","A SNACK"}; int c=menu("FEED",fd,2); goBody(); if(c<0) return;
        if(c==0){ if(go.hun>=4){ goMsg("IT REFUSES","IT IS FULL"); return; } go.hun++; if(go.wt<99) go.wt++; if(go.meal<250) go.meal++; goMsg("NOM NOM","A MEAL"); stQEvent(QE_GOTCHI,GA_FEED); }
        else { if(go.hap<4) go.hap++; if(go.wt<98) go.wt+=2; if(go.snk<250) go.snk++; goMsg("CRUNCH","A SNACK  IT LOOKS VERY RELAXED"); stQEvent(QE_GOTCHI,GA_SNACK); }
        sfxPlay(SFX_MUNCH); break; }
    case 1: go.fl^=GF_DARK; goMsg(go.fl&GF_DARK?"LIGHTS OUT":"LIGHTS ON",sl?"GOOD NIGHT":"IT IS NOT SLEEPY"); stQEvent(QE_GOTCHI,GA_LIGHT); break;
    case 2: { static const char* const games[8]={"WHICH WAY?","COPY CAT","HEARTBEAT","STAR CATCH","FIREFLY FLIP","MOON HOP","FRUIT TRAIL","LANTERN DASH"}; int pick=menu("PLAY",games,8); goBody(); if(pick<0) return;
        int w=pick==0?goPlay():pick==1?goMemory():pick==2?goHeartbeat():pick==3?goStarCatch():pick==4?goFirefly():pick==5?goMoonHop():pick==6?goFruitTrail():goLanternDash(); goBody(); if(w<0) return; if(w>=3){ if(go.hap<4) go.hap++; if(go.wt>1) go.wt--; goMsg("IT WON  SO HAPPY",0); voxPlay(V_yahoo); } else goMsg("IT LOST  STILL FUN",0); stQEvent(QE_GOTCHI,GA_PLAY); break; }
    case 3: if(!(go.fl&GF_SICK)){ goMsg("IT IS NOT SICK","IT SPITS IT OUT"); return; } go.fl&=(u8)~GF_SICK; goMsg("ALL BETTER",0); stQEvent(QE_GOTCHI,GA_MED); break;
    case 4: if(!go.poop){ goMsg("NOTHING TO CLEAN",0); return; } go.poop=0; goMsg("FLUSHED",0); sfxPlay(SFX_FLUSH); stQEvent(QE_GOTCHI,GA_CLEAN); break;
    case 5: goStats(); goBody(); return;
    case 6: if(go.fl&GF_FAKE){ go.fl&=(u8)~GF_FAKE; go.disc=(u8)(go.disc+25>100?100:go.disc+25); goMsg("IT KNOWS BETTER NOW","DISCIPLINE UP"); }
            else { if(go.hap) go.hap--; goMsg("IT DID NOTHING WRONG","IT IS SAD NOW"); }
            stQEvent(QE_GOTCHI,GA_SCOLD); break;
    case 7: goMsg(go.fl&GF_CALL?"IT WANTS SOMETHING":"ALL GOOD",go.fl&GF_CALL?(go.hun==0?"IT IS HUNGRY":go.hap==0?"IT IS BORED":go.poop?"IT MADE A MESS":(go.fl&GF_SICK)?"IT IS SICK":(go.fl&GF_SLEEP)?"THE LIGHT IS ON":"IT IS TESTING YOU"):0); return;
    }
    goTick(); goSave();
}
// ---- THE HANDHELD (expand.h exModeRun) ----
/* A fitting preview uses the same LCD stamps as the care screen.
 * All changes are visit-local; cancel keeps the previously worn outfit. */
static void goPartsEdit(void){
    unsigned kit=goKit&GP_ON?goKit:gp_seed(look[LK_SHAPE],look[LK_HSTYLE],look[LK_HAT],look[LK_EYES],look[LK_GLASS],look[LK_MOUTH],look[LK_SHOE]);
    int row=0,dirty=1;u16 prev=keyNow();
    for(;;){
        if(dirty){
            box(3,1,234,157);text(12,8,"POCKET PARTS",GOLD,1);text(130,8,"THIS VISIT ONLY",DIMC,1);
            rect(8,30,88,88,RGB(9,17,15));rect(11,33,82,82,RGB(19,23,14));
            gp_pose(goDot,kit,4,0,1,1);
            for(int y=0;y<16;y++)for(int x=8;x<24;x++)
                rect(12+5*(x-8),34+5*y,4,4,(goDot[y]>>x)&1u?RGB(4,6,3):RGB(17,21,12));
            for(int i=0;i<GP_FIELDS;i++){
                int y=30+18*i;
                rect(103,y,129,16,i==row?RGB(9,18,20):RGB(4,8,13));
                text(107,y+4,gpLabels[i],i==row?GOLD:DIMC,1);
                text(170,y+4,gpNames[i][(kit>>(3*i))&7u],WHITE,1);
            }
            text(12,123,"UP/DOWN PICK  LEFT/RIGHT CHANGE",DIMC,1);
            text(12,135,"A WEAR  B CANCEL  SELECT REMOVE",GOLD,1);
            text(12,147,"AFTER HATCH  CARE STAYS THE SAME",DIMC,1);uiPresent();dirty=0;
        }else vsync();
        u16 k=keyNow(),pr=k&~prev;prev=k;
        if(pr&(K_B|K_START))break;
        if(pr&K_A){goKit=(u16)(kit|GP_ON);break;}
        if(pr&K_SEL){goKit=0;break;}
        if(pr&(K_UP|K_DOWN))row=(row+(pr&K_UP?4:1))%5;
        else if(pr&(K_LEFT|K_RIGHT))kit=gp_step(kit,row,pr&K_LEFT?-1:1);
        else continue;
        dirty=1;sfxPlay(SFX_TICK);
    }
    goBody();
}
XPF static int goRun(void){
    objHideAll(); REG_DISPCNT=0x0403;goKit=0;
    if(!(go.fl&GF_ON)){ goNew(); goSave(); }
    goBody(); int sel=0, fr=0; u16 prev=keyNow(); static char nb[28];
    goScene(0,0); goLcd((go.fl&GF_SLEEP)&&(go.fl&GF_DARK)); goIcons(sel);
    if(go.stage==GS_EGG) goMsg("A NEW EGG","KEEP IT CLOSE"); else goMT=0;
    uiPresent();
    for(int t=0;;t++){
        u16 k=keyNow(), pr=k&~prev; prev=k;
        if(pr&(K_B|K_START)) break;
        int redraw=0;
        if(pr&K_RIGHT){ sel=(sel+1)&7; redraw=1; } if(pr&K_LEFT){ sel=(sel+7)&7; redraw=1; }
        if(pr&K_SEL){goPartsEdit();redraw=1;prev=keyNow();}
        else if((pr&K_R)||((pr&K_A)&&sel==7)){
            int action=goCarePick();goBody();
            if(action>=0){sel=action;goMsg("CARE CHECKLIST",goIconNm[sel]);}
            redraw=1;prev=keyNow();
        }
        else if(pr&K_A){ goAct(sel); redraw=1; prev=keyNow(); }
        if((t%30)==0){ fr++; goTick(); if((t%600)==0) goSave(); redraw=1; if(goNeeds()&&(fr&7)==0) sfxPlay(SFX_TICK); }
        if(goMT&&!--goMT) redraw=1;
        if(!redraw){ vsync(); continue; }
        goScene(fr,0); goLcd((go.fl&GF_SLEEP)&&(go.fl&GF_DARK)); goIcons(sel);
        if(!goMT){ char*e=slCat(nb,goNames[go.nm]); e=slCat(e,"  "); slCat(e,go.stage>=GS_TEEN?goFormNm[go.stage][go.form]:goStNm[go.stage]); goMa=nb; goMb=sel==7?"A / R CARE CHECKLIST":goIconNm[sel]; }
        goMsgDraw();
        if(!(go.fl&GF_ON)){ goMsg("IT WENT BACK TO ITS HOME PLANET","A NEW EGG WILL COME"); uiPresent(); for(int i=0;i<180;i++) vsync();
            goKit=0;goNew(); goSave(); goBody(); goScene(0,0); goLcd(0); goIcons(sel); goMsg("A NEW EGG","KEEP IT CLOSE"); }
        uiPresent();
    }
    goKit=0;goSave(); return go.stage;
}
static void sgEncGotchi(SlW*w){ goSave(); volatile u8*m=SRAM_BASE+GO_OFF; for(int i=0;i<GO_LEN;i++) slwPut(w,m[i]); }
