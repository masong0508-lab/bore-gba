// expand.h - EXPANSION PACKS: seven packs of MISSIONS you play inside your own life (the roadmap's 1st to 4th and 6th to 8th packs), and
// first on the shelf THE BASE GAME's own ten: one mission for each thing the game does (build, skate, the town, the pie menu, romance,
// the career, pets, fights, the neighbours, the green), each staged by a scenario (a housewarming grant, ramps dropped in your yard with a
// board, three neighbours at the door, a bill in the mail, a challenger, seeds with no note).
//   1 BORE-OUT MAN!  a space oddity    5 missions    a burnt-out desk jockey becomes an astronaut: the SPACEPORT, a launch, a spacewalk
//   2 BOREZIES!                        5 missions + HORDE MODE   the town got so bored it turned: Borezies shamble in; fun cures them, fists daze them. A story in five
//                                      chapters, each on its own arena (arena.h). After the five: waves (horde.h), on your lot or any arena
//   3 WORLD WAR BORE                  10 missions    the Eastern Army cut down your hedge: enlistment, boot camp, requisitions, a front line on your lawn
//   4 BORTUA FIGHTER                   5 missions + ARCADE MODE and BALLZ MODE (3D, bortua3d.h): challengers want a fight, the DOJO, the cabinet at the arcade
//   6 THE LAND BOREFORE TIME          16 missions + KINGDOM MODE: a giant builds a kingdom among tiny folk
//   7 BOREagotchi!                    15 missions + THE HANDHELD: a pixel blob on a keychain, and the real pets
//   8 BOREpilogue                     20 missions    grown-ups only: retire, remember, settle scores, leave a legacy
// A MISSION is a scene like a story chapter: a title, two lines of what is going on, up to three TASKS that tick off in any order, a SCENARIO
// (what the mission does to your life while it runs) and its pay. A pack's missions open one after the other. A COMING SOON row is a PLACEHOLDER:
// its title is there, it cannot be played yet, and the mission after it opens without it.
// WRITING A MISSION: one row in the pack's table (see docs/NOTES.md, EXPANSION PACKS):
//   XM(title, line 1, line 2, scenario, pay in hundreds, up to three tasks)   or   XSOON(title)   for a placeholder.
//   Tasks: TA(CT_ place,"GO TO ...")    TE(SE_ / QE_ event, at least,"...")    TD(VA_ venue action,"...")    TS(SC_ social you do,"...")
//          TP(pet action,"...")         TG(GA_ handheld action,"...")          TK(QK_ kind, number,"...")    TL(SK_ skill, level,"...")
//          and story.h's own: {QK_HOME,0,0,"..."}, {QK_GUEST,0,0,"..."}, {QK_ROOM,0,0,"..."} ...
// SCENARIOS  XS_ZOMB   BOREZIES: every visitor turns up grey-green and groaning, day and night, shambles after you and bores you (FUN drains).
//                      A joke, a hug, a high five, a compliment or a trick cures one (the mission's counter); PUFF PUFF PASS cures them all.
//            XS_WAR    ENEMY SOLDIERS: visitors in khaki come to fight; they wind up (HIYAH: guard!) and swing. Knock them out (the counter).
//            XS_ARENA  CHALLENGERS: the same, the BORTUA way (a purse for every win). The DOJO's CALL OUT A CHALLENGER brings one any time.
//            XS_PUDDLE a pet had an accident: a puddle to mop when the mission starts.   XS_GHOST  a ghost turns up the first night.
//            XS_GRANT  1500 simoleons to spend (the counter: things bought in buy mode).  XS_RAMPS  a board if you have none, and a kicker and a
//                      quarter pipe set down in your yard, yours to keep (the counter: tricks landed).  XS_PARTY  three neighbours come round at once.
//            XS_BILLS  the bills take 150 when the mission starts.   XS_SEEDS  two seed packs turn up (grown-ups only: the mission says so).
// SAVED  EX_OFF: the mission you are on (it goes with your player save, chunk 'X'). EXD_OFF: the missions done, in every life (like the story
//        missions). BF_OFF: the arcade's record (bortua.h). GO_OFF: the handheld (gotchi.h).
// Needs before it: story.h (StT, QK_, stBack, stSparkle), venues.h (VA_), pets.h / petui.h, house.h (visitors, socials), fight.h, travel.h, the UI kit.
#define EX_OFF  7472
#define EX_LEN  9
#define EXD_OFF 7482
#define EXD_LEN 11
#define BF_OFF  7494   // bortua.h
#define GO_OFF  7502   // gotchi.h (up to 7551: the board block is at 7552, board.h)
_Static_assert(GO_OFF+50<=BD_OFF,"the handheld's block runs into the board block");
_Static_assert(WD_OFF+WD_LEN<=STM_OFF&&STM_OFF<EX_OFF,"story.h STM_OFF: the story memory byte sits in the gap after the stash");
_Static_assert(WD_OFF+WD_LEN<=EX_OFF&&EX_OFF+EX_LEN<=EXD_OFF&&EXD_OFF+EXD_LEN<=BF_OFF&&BF_OFF+8<=GO_OFF&&GO_OFF<LG_OFF,"the expansion blocks sit between the stash and the life stats");
enum { XP_SPACE, XP_ZOMB, XP_WAR, XP_FIGHT, XP_GOTCHI, XP_EPI, XP_BASE, XP_KING, XP_N };   // (XP_BASE stays 6 so the saved pack numbers stay valid; XP_KING, EP6, comes after it: its ROM slot is number 6 (XP_AT6), its pack number 7)
// EXPANSION PACKS AS PATCHES. The base game (bore-base.gba) ships without the seven packs: each is a BPS patch (packs/, tools/make_packs.py) that fills
// its own fixed slot at the top of the ROM (packslots.h, GENERATED: its header first, then its code, its mission table and its data,
// tools/bore.ld + tools/packs.ld). A pack is there when its header is (xpHave). Every slot ends with four bytes that keep the whole ROM's CRC32
// unchanged, so each patch finds the checksum it expects whichever other packs are already in: they apply in any order, alone or together.
#include "packslots.h"
#define XP_MAGIC 0x4B505842u   // 'BXPK'
enum { XS_NONE, XS_SOON, XS_ZOMB, XS_WAR, XS_ARENA, XS_PUDDLE, XS_GHOST, XS_GRANT, XS_RAMPS, XS_PARTY, XS_BILLS, XS_SEEDS };
enum { XMODE_NONE, XMODE_FIGHTER, XMODE_GOTCHI, XMODE_HORDE, XMODE_KING };
typedef struct { u32 magic, pack, ver, slot; } XpHd;   // the first 16 bytes of a pack's slot
#define XP_HD(n) XP_HD2(n,n)   // (a slot's number is its pack's number, except EP6: slot 6, pack XP_KING)
#define XP_HD2(n,pk) static const XpHd xpHd##n __attribute__((section(".xphd" #n),used))={XP_MAGIC,pk,1,XP_AT##n}; \
                 static const u32 xpCp##n __attribute__((section(".xpc" #n),used))=0xFFFFFFFFu;   // (the slot's last word: make_packs.py sets it so the slot leaves the CRC32 alone)
XP_HD(0) XP_HD(1) XP_HD(2) XP_HD(3) XP_HD(4) XP_HD(5) XP_HD2(6,XP_KING)
static int xpHave(int p){   // is pack p in this ROM? (the base game's own missions always are)
    if(p==XP_BASE) return 1; if(p<0||p>=XP_N) return 0;
    static const u32 at[XP_N]={XP_AT0,XP_AT1,XP_AT2,XP_AT3,XP_AT4,XP_AT5,0,XP_AT6};   // (by pack number; the base game, 6, has no slot)
    const volatile u32*h=(const volatile u32*)at[p]; return h[0]==XP_MAGIC&&h[1]==(u32)p&&h[2]==1&&h[3]==at[p]; }
// Shared venue counters exist even in base-only builds. Check the pack
// before taking payment or applying the action. RETURN TO EARTH remains
// available so a save made on Lunrado is never trapped after EP1 removal.
static int exVenuePack(int sp){
    switch(sp){
    case VS_LAUNCH: case VS_SPACEWALK: case VS_SYSJOB: case VS_SATJOB:
    case VS_FUND: case VS_GAUGE: case VS_REFUEL10: case VS_REFUEL35: return XP_SPACE;
    case VS_FIGHTER: return XP_FIGHT;
    default: return XP_BASE;
    }
}
static int exVenuePackReady(int sp){
    int p=exVenuePack(sp); if(xpHave(p)) return 1;
    lnote=p==XP_SPACE?"INSTALL BORE-OUT MAN FIRST":"INSTALL BORTUA FIGHTER FIRST"; lnoteT=100; voxPlay(V_nah); return 0;
}
static const char* const xpFile[XP_N]={"BORE-EP1-BORE-OUT-MAN.BPS","BORE-EP2-BOREZIES.BPS","BORE-EP3-WORLD-WAR-BORE.BPS","BORE-EP4-BORTUA-FIGHTER.BPS","BORE-EP7-BOREAGOTCHI.BPS","BORE-EP8-BOREPILOGUE.BPS","","BORE-EP6-BOREFORE-TIME.BPS"};
// task kinds the packs add to story.h's (QK_EV, QK_AT ... QK_FREE)
enum { QK_PETS=QK_FREE+1, QK_PLOVE, QK_PTRICKS, QK_POTTY, QK_STAGE, QK_CNT, QK_DAYS, QK_SECURE, QK_HAPPY, QK_BFW, QK_BFCHAMP, QK_GOTCHI,
       QK_DO, QK_SOC, QK_PETDO, QK_GDO };   // the last four tick on an event that names one thing (a venue action, a social, a pet action, a handheld action)
// the handheld's actions (gotchi.h)
enum { GA_FEED, GA_SNACK, GA_PLAY, GA_CLEAN, GA_MED, GA_SCOLD, GA_LIGHT, GA_N };
// the pet actions of the pet's pie menu (petui.h petPie)
enum { PD_PET, PD_CUDDLE, PD_PLAY, PD_TRICK, PD_TRAIN, PD_FEED, PD_OUT, PD_POTTY, PD_SCOLD, PD_SHOO };
typedef struct { u8 k, a; u32 n; char nm[31]; } XT;   // a mission's task: story.h's StT with its name inline
typedef struct { char nm[28]; char br[2][120]; u8 sc, pay; XT t[3]; u8 ar; const char*in,*out; } XMs;   // the words are inline (not pointers into the shared strings) so a pack's table carries them into its own ROM slot (EXPANSION PACKS AS PATCHES below)
// ar: the arena the mission is played on (AMAP_, arena.h; 0 = your own lot), in / out: the story told before and after it (pages split by |)   // ar: the arena the mission is played on (AMAP_, arena.h; 0 = your own lot), in / out: the story told before and after it (pages split by |)
typedef struct { const char*nm,*sub,*bl[3]; const XMs*ms; u8 n, no, mode, adult; u16 a, b; const char*modeNm; } XPk;
#define XM(nm,b0,b1,sc,pay,...) {nm,{b0,b1},sc,pay,{__VA_ARGS__}}
#define XMS(nm,b0,b1,sc,pay,ar,in,out,...) {nm,{b0,b1},sc,pay,{__VA_ARGS__},ar,in,out}   // a story mission: it is played on an arena and tells a story
enum { AMAP_HOME, AMAP_CULDESAC, AMAP_PUB, AMAP_LAB, AMAP_ARCADE, AMAP_SCRAP, AMAP_CARPARK };   // (the arenas of arenas.h, in its order)
static const char* arName(int a);   // arena.h
#define XSOON(nm) {nm,{"COMING SOON","A MISSION STILL BEING WRITTEN"},XS_SOON,0,{{0,0,0,0}}}
#define TA(c,nm)   {QK_AT,c,0,nm}
#define TE(e,n,nm) {QK_EV,e,n,nm}
#define TD(a,nm)   {QK_DO,a,0,nm}
#define TS(a,nm)   {QK_SOC,a,0,nm}
#define TP(a,nm)   {QK_PETDO,a,0,nm}
#define TG(a,nm)   {QK_GDO,a,0,nm}
#define TK(k,n,nm) {k,0,n,nm}
#define TL(s,n,nm) {QK_LSKILL,s,n,nm}
// ---- 1 BORE-OUT MAN!  a space oddity ----
static const char xns1In[]=
  "The printer is called Brenda. She has jammed four times since lunch and each time she makes a noise like a small disappointed whale. The report is due at five.|"
  "On the noticeboard, between a lost umbrella and a yoga class nobody goes to, there is a flyer. ASTRONAUTS WANTED. NO EXPERIENCE. MUST BE ABLE TO SIT STILL.|"
  "Work one last shift. Then go to the library and make your brain a bit bigger, because the flyer also says logic level 2 and you have been running on coffee since March.";
static const char xns1Out[]=
  "You handed in the report at 4:59. Nobody read it. Brenda printed one last page, all on her own, and it said GOOD LUCK in a font you did not know she had.|"
  "An email arrives from the space program: Thank you for your interest. We have had one other applicant, and he was a pigeon. Please report for a physical.";
static const char xns2In[]=
  "Commander Pell looks you up and down, writes something on a clipboard, and turns the clipboard so you cannot see it. She has a face like a locked drawer.|"
  "Dr. Fennimore, the flight surgeon, says your arms are decorative. He says the rocket does not care about decorative. He says it very kindly, which is worse.|"
  "Go to the gym and lift something that is heavier than your lunch. Then drink the protein shake. It comes in a tub the size of a bin and it is called ULTRA MASS.";
static const char xns2Out[]=
  "The shake tasted like wet chalk with a rumour of vanilla. You finished it. Dr. Fennimore clapped once, quietly, like a man at a very tense golf tournament.|"
  "Your arms are now merely average. Commander Pell crossed something out on her clipboard and wrote something else. You choose to believe it was a compliment.";
static const char xns3In[]=
  "The spaceport smells of hot metal and floor polish. The instructor is called Rook and he smiles at everything, including the fire exits. The centrifuge does not smile.|"
  "It spins you at nine times your own weight. Your face moves to a different part of your head. Rook says this is called a learning experience and it is on a form you signed.|"
  "Get yourself to the spaceport. Ride the centrifuge, then pass spacewalk training. The one rule is that nobody is sick in the helmet. Nobody has kept to it yet.";
static const char xns3Out[]=
  "You were not sick in the helmet. You were sick near the helmet, which Rook says counts, because the form only says in. He gave you a sticker. It says I SURVIVED.|"
  "Commander Pell watched from the glass booth and did not smile. Then she did, very briefly, and put it away again as if she had been caught with something.";
static const char xns4In[]=
  "Your seat is booked. The countdown is on. Mission Control says in a calm voice that the main antenna is, technically, not working, and that this is a bit awkward.|"
  "Somebody in Mission Control asks whether anybody has tried turning it off and on again. Somebody else says that is not a thing in space. Nobody is sure.|"
  "Launch. Climb out into the dark with a spanner on a string and fix the antenna in orbit. Do not look down. Everyone says do not look down. Everyone looks down.";
static const char xns4Out[]=
  "The antenna clicked back into place. Mission Control cheered, then apologised for cheering, then cheered again. Somebody played a song over the radio. It was not a good one.|"
  "You did look down. It was very blue and very small. You thought about your desk and Brenda and the lost umbrella. Then you came home. It is a long way, home.";
static const char xns5In[]=
  "You are back on the ground. The grass is where you left it. The neighbour waves and asks if you have been away. You tell him you were in space. He says: lovely.|"
  "Nobody noticed. The town has been busy with a very serious argument about bins. You were in orbit for a week and the bin argument is still going.|"
  "Get home. Hug somebody. Then have somebody over and tell the whole thing, from Brenda to the antenna. Somebody has to hear it, and it might as well be someone with biscuits.";
static const char xns5Out[]=
  "They listened to all of it. They said wow in the right places. Somebody asked if it was cold up there and you said yes, and that you had not minded, which surprised you.|"
  "Brenda is gone, but there is a new printer. It jams on the first day. You pat it, and say: I know. And somewhere above the clouds, a very small antenna keeps working.";
static const XMs xmSpace[]={
  XMS("BURNT OUT","The printer jammed again, the boss wants it by five, and a flyer on the noticeboard says astronauts are wanted.","Work one last shift, hit the library for some brains, and get your logic up to level 2.",XS_NONE,30,AMAP_HOME,xns1In,xns1Out,
     TE(SE_SHIFT,1,"WORK ONE LAST SHIFT"),TD(VA_STUDY,"STUDY AT THE LIBRARY"),TL(SK_LOGIC,2,"REACH LOGIC LEVEL 2")),
  XMS("TAKE YOUR PROTEIN PILLS","The space program took one look at you and politely said you are soft.","Hit the gym, lift something heavy, and choke down a protein shake to get your body to level 2.",XS_NONE,35,AMAP_HOME,xns2In,xns2Out,
     TD(VA_LIFT,"LIFT WEIGHTS"),TD(VA_SHAKE,"DOWN A PROTEIN SHAKE"),TL(SK_BODY,2,"REACH BODY LEVEL 2")),
  XMS("PUT YOUR HELMET ON","Training day at the spaceport, where the instructors smile a lot and the centrifuge does not.","Get over there, survive the spinning, and pass spacewalk training without being sick in your helmet.",XS_NONE,40,AMAP_HOME,xns3In,xns3Out,
     TA(CT_SPACE,"GO TO THE SPACEPORT"),TD(VA_CENTRI,"RIDE THE CENTRIFUGE"),TE(QE_SPACEWALK,1,"PASS SPACEWALK TRAINING")),
  XMS("FLOATING IN A TIN CAN","Your seat is booked, the countdown has started, and the antenna up there is broken, naturally.","Launch into space and fix the antenna in orbit. Try not to look down.",XS_NONE,50,AMAP_HOME,xns4In,xns4Out,
     TE(QE_LAUNCH,1,"LAUNCH INTO SPACE"),TE(QE_SPACEWALK,2,"FIX THE ANTENNA IN ORBIT")),
  XMS("PLANET EARTH IS BLUE","You are back on the ground and nobody noticed you were gone, which is both a relief and an insult.","Head home, hug somebody, and have a person over to hear the whole story.",XS_NONE,60,AMAP_HOME,xns5In,xns5Out,
     {QK_HOME,0,0,"GET BACK HOME"},TS(SC_HUG,"HUG SOMEONE"),{QK_GUEST,0,0,"HAVE SOMEONE OVER"}),
};
// ---- 2 BOREZIES! ----
// the chapters' story pages: arrays of their own (not pointers into the shared strings) so they ride in the BOREZIES! patch with the table
static const char xz1In[]=
  "It started with the neighbor. He stood at your fence all morning, staring at nothing, groaning one word. Booooore.|"
  "Nobody is sure when the town got so bored it turned. The TV was on. The feed was refreshed. Somebody said: there is nothing to do.|"
  "Now he is shuffling your way. Fists daze them. Fun cures them. Hold L when you hear the groan: that is the bite coming.|"
  "A field note from the neighbour: face the groan, guard the bite, then try a joke or high five. A clean parry gives you a moment to act. The point is to bring them back, not just to knock them down.";
static const char xz1Out[]=
  "He blinked. He said: wow, I was gone for a while there. Then he went home to watch a documentary. One down.|"
  "The rest of the street is still groaning. Your phone has fourteen messages that all say the same word.";
static const char xz2In[]=
  "Dawn. Every house on the cul-de-sac has gone quiet and grey, except yours. They are coming out of their front doors in bathrobes.|"
  "The mail carrier survived by walking very fast. He says boredom spreads through eye contact and small talk. Do not say nice weather.|"
  "Hold the block. They come from every road. There are barrels and cones lying about: they make good cover, and different ones every time.|"
  "Keep the road behind you open. The quick ones arrive before the rest of the crowd. Let one come close, face it, and guard before trying to cheer it up. A high five is a surprisingly good emergency service.";
static const char xz2Out[]=
  "The sun came up on a street full of people blinking in their bathrobes. Somebody asked what day it was. Nobody knew. It was a good sign.|"
  "The mail carrier is still walking very fast. He says he has to. It is his job.";
static const char xz3In[]=
  "The plan is simple. Go to the Winchester. Have a nice cold pint. Wait for all of this to blow over.|"
  "The plan was not simple. The pub is full of regulars who went bored with a drink in their hand. The jukebox is stuck on one song.|"
  "Tables are cover. Kegs are cover. The barman says nothing. He has heard worse. Mind the back door.|"
  "The swollen yellow ones are trouble when they go down. Keep an escape route and do not stand inside a crowd. The heavy ones need several cheerful attempts. The barman would like his tables back in one piece.";
static const char xz3Out[]=
  "Last orders was called, and nobody drifted off, for the first time in years. The jukebox skipped to a new song. Round of applause.|"
  "The barman said the pint was on the house. It was a very flat pint. You drank it anyway.";
static const char xz4In[]=
  "A signal from a lab outside town: we know what cures boredom for good. It is in a white tank. Do not open the yellow ones.|"
  "The scientists went bored mid experiment. The lab is full of canisters, all labelled, none legibly. The white tank is the only one that matters.|"
  "Walk up to the white tank and the lab will tell you warmer or colder. The cure is simple: puff puff pass. Be quick, they are still coming.|"
  "The temperature clue is a distance hint, not a timer. Walk close to the white tank to collect the cure; your special meter fills. If you save and return, a tank you already found stays found. Keep moving while you search.";
static const char xz4Out[]=
  "The cure works by reminding everyone that they are still alive and have the whole weekend off.|"
  "The scientists went back to their experiment. It turned out to be a sandwich. They had been staring at it for nine days.";
static const char xz5In[]=
  "Patient Zero. The first of the bored. He stands in the arcade, staring at a screen that says: insert coin.|"
  "He has played the same level for nine days. He is the high score. He is also the last one left.|"
  "He comes in with a crowd. Cure them, then go for Zero. He hits harder than the rest, and he blocks bad jokes.|"
  "Patient Zero takes more than one cheerful gesture. Daze him, keep facing him, and work through his resistance. The last cure opens Horde Mode: a hundred waves or an endless night, twelve arenas, six medal contracts and six short Outbreaks.";
static const char xz5Out[]=
  "Zero blinked. He looked at the score. He looked at you. He said: that was... fun? And the whole town woke up.|"
  "They came back the next night, all of them, wanting more. The town missed you. It is not over: it never is.";
static const XMs xmZomb[]={
  XMS("NIGHT OF THE LIVING BORED","A neighbour is shuffling up the path, groaning one long word that sounds a lot like boooore.","Cheer them up with a joke before the groaning spreads, and cure your first Borezie.",XS_ZOMB,30,AMAP_HOME,
      xz1In,
      xz1Out,
      TK(QK_CNT,1,"CURE A BOREZIE"),TE(SE_LAUGH,1,"TELL A JOKE")),
  XMS("DAWN OF THE BORED","The whole street has gone grey and quiet, and everyone is heading for your house in their bathrobes.","Hold the cul-de-sac, cure three of them, share a high five, and parry a bite when it comes.",XS_ZOMB,35,AMAP_CULDESAC,
      xz2In,
      xz2Out,
      TK(QK_CNT,3,"CURE 3 BOREZIES"),TS(SC_HIGH5,"GIVE A HIGH FIVE"),TE(QE_PARRY,1,"PARRY A BITE")),
  XMS("SHAUN OF THE BORED","The plan was simple: go to the Winchester, have a cold pint, and wait for all this to blow over.","It will not blow over. Cure four Borezies, hug it out with the regulars, and knock one out cold if you must.",XS_ZOMB,40,AMAP_PUB,
      xz3In,
      xz3Out,
      TK(QK_CNT,4,"CURE 4 BOREZIES"),TS(SC_HUG,"HUG IT OUT"),TE(QE_KO,1,"KNOCK ONE OUT COLD")),
  XMS("28 BONGS LATER","A lab outside town says it has the cure, locked in a white tank among a lot of badly labelled yellow ones.","Find the white tank, cure four Borezies, and puff puff pass it on.",XS_ZOMB,45,AMAP_LAB,
      xz4In,
      xz4Out,
      TE(QE_TANK,1,"FIND THE WHITE TANK"),TK(QK_CNT,4,"CURE 4 BOREZIES"),TS(SC_PASS,"PUFF PUFF PASS")),
  XMS("BORED OF THE DEAD","Patient Zero is at the arcade, still playing the same level he started nine days ago.","Cure five Borezies, then go and beat his high score.",XS_ZOMB,60,AMAP_ARCADE,
      xz5In,
      xz5Out,
      TK(QK_CNT,5,"CURE 5 BOREZIES"),TE(QE_ZERO,1,"BEAT PATIENT ZERO")),
};
// ---- 3 WORLD WAR BORE ----
// BORE WORLD WAR chapters 8 and 9: their story pages ride in the WORLD WAR BORE patch with the table
static const char xw8In[]=
  "They took Dennis. Nobody knows why. He is not a soldier. He is a dental receptionist who once waved at the enemy.|"
  "They are holding him in the scrapyard, behind a fence and a sign that says KEEP OUT in two different handwritings.|"
  "Get in, get Dennis, and hug him on the way out. He will hug back. Dennis hugs everyone. It is the whole reason he was taken.";
static const char xw8Out[]=
  "Dennis walked out of the scrapyard holding a clipboard. He had spent the whole time reorganising their filing. They were sorry to see him go.|"
  "He says the Eastern Army has a lot of feelings about that hedge. You nod. You did not know hedges could cause feelings.";
static const char xw9In[]=
  "Intelligence says the Eastern Army has one plan: all of them, at once, through the car park, at lunchtime. It is not a good plan. It is the only one they have.|"
  "You have a hedge trimmer, a grudge and an excellent view of the entrance. Their general is a man called Gary. He is holding a megaphone.|"
  "Hold the car park. Knock them out and parry what you cannot dodge. Nobody gets hurt badly. The Eastern Army has a very good medical plan.";
static const char xw9Out[]=
  "Gary dropped the megaphone. He said: honestly, I forgot what we were fighting about.|"
  "You said: the hedge. He said: ah. Then you both looked at the hedge, which was fine, and stood there for a while.|"
  "Armistice talks are on Friday. Bring snacks.";
static const char xnw1In[]=
  "It was a very good hedge. Eight feet of privet, trimmed with love. Overnight, somebody from the Eastern Army cut it down to the height of a rather ambitious lawn.|"
  "General Hedgewick calls an emergency meeting in his shed. He has a map, a kettle and four biscuits. He calls this an act of war. The kettle agrees.|"
  "Before anybody fires a shot, hear the enemy envoy out. His name is Pomfrey and he has brought a folder. Then sign up two recruits. The army is currently you, a map and a shed.";
static const char xnw1Out[]=
  "Envoy Pomfrey said the hedge had been in the way of a view. You said you had planted it. He said that was the problem. Nobody could work out which of you was winning.|"
  "Two recruits signed up: a postman and a man who just wanted to see what happened. General Hedgewick saluted them with a biscuit. The war was on.";
static const char xnw2In[]=
  "The Bore Defence Force has one rule: you cannot be in it if you cannot touch your toes. You have not seen your toes since a wedding in 2019.|"
  "Sergeant Spinn runs boot camp from the gym. She has a whistle, a clipboard, and a bike that does not go anywhere. She calls this the front line. It is very loud.|"
  "Report to the gym. Survive the Sarge's spin class, and come out at body level 2. Do not ask how many miles. It is the same number as when you started.";
static const char xnw2Out[]=
  "You survived. You fell off the bike twice, but the bike was not going anywhere, so it did not count. Sergeant Spinn gave you a certificate. It said GOOD EFFORT.|"
  "You now have thighs. They are loud thighs. They have opinions and they want to be used. General Hedgewick says that is what an army marches on.";
static const char xnw3In[]=
  "Intelligence says the Eastern Army has acquired a super soaker. It holds two litres. It has a pump action. Command has looked at your garden hose and gone quiet.|"
  "General Hedgewick presses a form into your hand. It is the requisition form, in triplicate, and it has been stamped by a man who does not know what a requisition is.|"
  "Go to the arms shop. Requisition a proper weapon. The man behind the counter has seen everything and enjoyed none of it. Be polite. He has a very large drawer. Command has also sent a grant of 1500 simoleons, to be spent as if it were your own, only wiser.";
static const char xnw3Out[]=
  "The man behind the counter looked at your form for a long time and then at you for a longer time. He sold you something heavy, wrapped in paper. He did not say a word.|"
  "You carried it home as if it were a cake. General Hedgewick unwrapped it, nodded, and wrapped it up again. We will not be needing the hose, he said.";
static const char xnw4In[]=
  "Scouts report that the front line now runs across your lawn, at an angle, through the birdbath. The birds have filed a complaint. It is under review.|"
  "General Hedgewick unfolds his map on the bonnet of a car. He draws a line on it with a biro. He says: this is where we make our stand. It is the patio.|"
  "Put up two gates or cameras and fortify the lot. Then hold the line for a full day. They will come in waves, and they have been told you are soft.";
static const char xnw4Out[]=
  "Night fell. The line held. The birdbath did not, but the birds were kind about it. The enemy went home at dusk, as they always do, for tea.|"
  "General Hedgewick said: that is how it is done. Then he asked if you had any more biscuits. You did not. The war had cost you your biscuits. The war was serious.";
static const char xnw5In[]=
  "A patrol of the Eastern Army has reached your fence. There are six of them. They are in khaki and the one at the front is holding a flag on a stick.|"
  "Nobody has told them they are allowed to shout. They are doing it anyway. Their words are mostly vowels and one of them is clearly the word hedge.|"
  "Not one of them may come through. Knock out three and parry what you cannot dodge. Hold L when you see the wind-up. Remember it is only a small, silly war.";
static const char xnw5Out[]=
  "The patrol retreated in good order. One of them stayed behind to apologise, then ran after the rest. The flag on the stick lay in the road for a long time.|"
  "General Hedgewick picked it up and put it in the shed with the biscuits. It is a trophy now. Nobody has the heart to tell him it was a mop.";
static const char xnw6In[]=
  "A war is not only won with fists. It is won with songs, with posters, and with someone shouting reassurances into a radio in the middle of the night.|"
  "Right now the town has the morale of a wet biscuit. People are saying that the hedge was not that good. This is dangerous talk. It is also true.|"
  "Broadcast on the radio. Rally the plaza with a speech. Win four allies to the cause. It does not matter if they understand the cause. Few of us do.";
static const char xnw6Out[]=
  "The speech went well. A man cried and a dog barked, and both were taken as a good sign. Four allies signed up, and one of them brought a trumpet.|"
  "On the radio they played your voice all night, between two songs about rain. Somewhere, in a dark kitchen, a man with a very small hedge nodded along.";
static const char xnw7In[]=
  "The enemy officers are dug in around old town, in a row of terraced houses with the curtains drawn. They are drinking tea. This is thought to be a tactic.|"
  "General Hedgewick says it needs a small and quiet team. You are a small team. You are, at times, quiet. He gives you a balaclava that is slightly too big.|"
  "Sneak into old town without being seen, and take out two soldiers. Do not use the front door. They know about the front door. It squeaks.";
static const char xnw7Out[]=
  "Two soldiers were put to sleep, gently, with a cushion. You left a note that said SORRY, and a biscuit, as is the custom in this war.|"
  "You came home before dawn with a map you did not need and a story you cannot tell. General Hedgewick pretended he had never doubted you.";
static const char xnw8In[]=
  "The war has gone on so long that nobody remembers why it started. A man on the Eastern side thinks it was about a goose. A woman on yours thinks it was a parking space.|"
  "General Hedgewick has gone quiet in his shed. He has been looking at a photograph of a hedge. It was a very good hedge. He has started to cry into the kettle.|"
  "End it. Say sorry. Share a hug, because it is the only treaty anyone understands. Then sign a lasting peace with six friends. The pens are in the shed.";
static const char xnw8Out[]=
  "They signed. Gary shook your hand, then hugged you, then shook your hand again to be safe. A very small band played a very small anthem.|"
  "The hedge is already growing back. It is only an inch. General Hedgewick measures it every morning, with a ruler, and says: that is how peace looks.";
static const XMs xmWar[]={
  XMS("BORDER INCIDENT","Enemy troops crossed the border and cut down your hedge. Command calls it an act of war.","Debate the enemy envoy, and enlist two recruits before the first shots are fired.",XS_NONE,30,AMAP_HOME,xnw1In,xnw1Out,
     TS(SC_ARGUE,"DEBATE THE ENEMY ENVOY"),TK(QK_FRIENDS,2,"ENLIST 2 RECRUITS")),
  XMS("BOOT CAMP","The Bore Defence Force needs soldiers, and you are the only volunteer.","Report to the gym, survive the sergeant's spin class, and get fit for duty.",XS_NONE,35,AMAP_HOME,xnw2In,xnw2Out,
     TA(CT_GYM,"REPORT TO THE GYM"),TD(VA_SPIN,"SURVIVE THE SARGE'S SPIN CLASS"),TL(SK_BODY,2,"REACH BODY LEVEL 2")),
  XMS("REQUISITION","Intelligence says the enemy has a super soaker, and command wants something bigger.","Visit the arms shop and requisition a weapon.",XS_GRANT,40,AMAP_HOME,xnw3In,xnw3Out,
     TA(CT_ARMS,"GO TO THE ARMS SHOP"),TE(QE_BUY,1,"REQUISITION A WEAPON")),
  XMS("DIG IN","The front line runs straight across your lawn, and the enemy is on the way.","Fortify with two gates or cameras, then hold the line for a full day.",XS_WAR,45,AMAP_HOME,xnw4In,xnw4Out,
     TK(QK_SECURE,2,"PUT UP 2 GATES OR CAMERAS"),TK(QK_DAYS,1,"HOLD THE LINE FOR A DAY")),
  XMS("FIRST CONTACT","An enemy patrol has reached your fence, and not one of them can be allowed through.","Knock out three soldiers, and parry what you cannot dodge.",XS_WAR,50,AMAP_CULDESAC,xnw5In,xnw5Out,
     TK(QK_CNT,3,"KNOCK OUT 3 SOLDIERS"),TE(QE_PARRY,1,"PARRY A BLOW")),
  XMS("MORALE","A war is won on the airwaves as much as on the field, and morale is low.","Broadcast on the radio, rally the plaza, and win four allies.",XS_NONE,50,AMAP_HOME,xnw6In,xnw6Out,
     TE(SE_RADIO,1,"PLAY THE RADIO"),TA(CT_PLAZA,"GO TO THE PLAZA"),TK(QK_FRIENDS,4,"WIN 4 ALLIES")),
  XMS("BEHIND ENEMY LINES","Their officers are dug in around old town. A small, quiet team could end this fast.","Slip in unseen and take out two soldiers.",XS_WAR,55,AMAP_HOME,xnw7In,xnw7Out,
     TA(CT_OLDTOWN,"SNEAK INTO OLD TOWN"),TK(QK_CNT,2,"KNOCK OUT 2 SOLDIERS")),
  XMS("RESCUE MISSION","The enemy captured Private Dennis, a dental receptionist and a loyal soldier.","Raid the scrapyard, free him, and bring him home.",XS_WAR,60,AMAP_SCRAP,
      xw8In,
      xw8Out,
      TK(QK_CNT,3,"KNOCK OUT 3 GUARDS"),TE(QE_PARRY,1,"PARRY A SWING"),TS(SC_HUG,"HUG DENNIS ON THE WAY OUT")),
  XMS("THE BIG PUSH","Every enemy soldier is coming through the car park at lunchtime. It is their only plan.","Hold the position, knock out five soldiers, and parry two blows.",XS_WAR,70,AMAP_CARPARK,
      xw9In,
      xw9Out,
      TK(QK_CNT,5,"KNOCK OUT 5 SOLDIERS"),TE(QE_PARRY,2,"PARRY 2 BLOWS")),
  XMS("ARMISTICE DAY","The war has dragged on until nobody remembers why it started.","Say sorry, share a hug, and sign a lasting peace with six friends.",XS_NONE,80,AMAP_HOME,xnw8In,xnw8Out,
     TS(SC_SORRY,"SAY SORRY"),TS(SC_HUG,"HUG IT OUT"),TK(QK_FRIENDS,6,"SIGN THE PEACE WITH 6 FRIENDS")),
};
// ---- 4 BORTUA FIGHTER ----
static const char xnf1In[]=
  "A man called Skeeter filmed you punching somebody. You were defending a sandwich, but the video starts after that part. It has four million views and a drum solo.|"
  "Now everybody in town has a take on it. People stop you in the shop. They do not say hello. They say: you are the punch guy. They say it like a job title.|"
  "A challenger is on the way. Knock them out, then learn to parry before the next one turns up. Hold L when the wind-up starts. Skeeter will be filming. Skeeter is always filming.";
static const char xnf1Out[]=
  "The challenger went down, got up, shook your hand and asked for a selfie. Skeeter posted the fight before you had stopped breathing. It got more views than the first one.|"
  "Your phone buzzes all night. Forty strangers want a rematch. One of them is a grandmother. She sounds very polite. She has a black belt in something.";
static const char xnf2In[]=
  "Every great fighter has a training montage. There are stairs, sweat, a man in a hood, and a song with the word fire in it. You have the hood. You will need the rest.|"
  "There is no music budget, so you hum it yourself, quietly, between sets. Master Ume says that is allowed. He says it from behind a newspaper, without looking.|"
  "Lift weights. Swim laps. Repeat until your body is at level 3. If anyone asks, you are not doing this for the video. You are doing it for the fire.";
static const char xnf2Out[]=
  "The montage ended the way they all do: running up some steps, arms in the air, in front of a very confused postman. He applauded. You think he understood.|"
  "You can now carry two shopping bags at once. In a fight, this will not help, but at the supermarket it feels like winning.";
static const char xnf3In[]=
  "At the back of the arcade there is a Bortua Fighter cabinet that smells of cola and old thumbs. The top score has been there since you were at school. It says NAN.|"
  "NAN has never been beaten. Nobody knows who NAN is. Some say it is a man, some say it is a machine, and one boy says it is his gran. He is not allowed to say that again.|"
  "Go to the arcade and win three fights. Quarters are optional, but without them you will be standing there looking at the attract mode, and it is a very sad song.";
static const char xnf3Out[]=
  "You beat three opponents. Each of them was a very angry pixel. The last one said something rude in a language that does not exist, and you took it personally.|"
  "NAN is still on top. But now the screen has a second name just below it, and it is yours. A boy at the next machine said: not bad. He was nine. He meant it.";
static const char xnf4In[]=
  "Master Ume runs the dojo from a cushion in the middle of the floor. He is very old and very still. He once held a sneeze for forty minutes. It is a long story.|"
  "He says fireballs are real. He says it flatly, the way a man says the bins go out on Tuesday. He does not smile. This worries you more than anything.|"
  "Go to the dojo, land a special move, and knock out two challengers to prove him right. The pad does a lot of the work. The belief is on you.";
static const char xnf4Out[]=
  "The fireball was small, and it was made of mostly sweat and noise, but there was a flicker at the end of it. Master Ume opened one eye. It was the most emotion he had shown all year.|"
  "He said: again. You said you were tired. He said: again. You did it again. Neither of you said anything about the flicker, but he put a biscuit in your bag.";
static const char xnf5In[]=
  "The final boss is made of chrome. Her name is CHROME. She has never lost, never blinked and never been asked to turn her music down. She has been waiting for you.|"
  "Nobody has seen her fight. People who have say she does not so much throw a punch as arrive in it. The arcade holds its breath when she is mentioned.|"
  "Beat arcade mode all the way to the end. Then go out on the street and knock out three challengers, just to be sure. It is not the same when it counts, but you know that.";
static const char xnf5Out[]=
  "CHROME bowed, which no one expected. Then she said it was a very good fight and that she would be back, and that you were not allowed to practise without her.|"
  "On the cabinet a new top score blinks. It says YOU. Underneath it, in a smaller font, somebody has typed: NAN WAS HERE. You are fairly sure that was Master Ume.";
static const XMs xmFight[]={
  XMS("THE VIRAL VIDEO","Somebody filmed you punching a guy, and now everyone in town has seen it and wants a turn.","Knock out a challenger, and learn to parry a blow before the next one turns up.",XS_ARENA,30,AMAP_HOME,xnf1In,xnf1Out,
     TK(QK_CNT,1,"KNOCK OUT A CHALLENGER"),TE(QE_PARRY,1,"PARRY A BLOW")),
  XMS("TRAINING MONTAGE","Every great fighter has a training montage, with sweat, stairs and some very dramatic music.","Lift weights, swim laps, and repeat until your body is at level 3.",XS_NONE,35,AMAP_HOME,xnf2In,xnf2Out,
     TD(VA_LIFT,"LIFT WEIGHTS"),TD(VA_SWIM,"SWIM LAPS"),TL(SK_BODY,3,"REACH BODY LEVEL 3")),
  XMS("THE CABINET","There is a Bortua Fighter machine at the arcade, and a high score on it that you plan to beat.","Go to the arcade and win three fights. Quarters are optional, but they help.",XS_NONE,40,AMAP_HOME,xnf3In,xnf3Out,
     TA(CT_ARCADE,"GO TO THE ARCADE"),TK(QK_BFW,3,"WIN 3 ARCADE FIGHTS")),
  XMS("SPECIAL MOVES","The old master at the dojo swears that fireballs are real. He is not smiling, which is worrying.","Visit the dojo, land a special move, and knock out two challengers to prove him right.",XS_ARENA,50,AMAP_HOME,xnf4In,xnf4Out,
     TA(CT_DOJO,"GO TO THE DOJO"),TE(QE_SPECIAL,1,"LAND A SPECIAL MOVE"),TK(QK_CNT,2,"KNOCK OUT 2 CHALLENGERS")),
  XMS("BORTUA CHAMPION","The final boss is made of chrome, she has never lost, and she has been waiting for you.","Beat arcade mode, then knock out three challengers on the street to be sure.",XS_ARENA,80,AMAP_HOME,xnf5In,xnf5Out,
     TK(QK_BFCHAMP,0,"BEAT ARCADE MODE"),TK(QK_CNT,3,"KNOCK OUT 3 CHALLENGERS")),
};
// ---- 7 BOREagotchi! ----
// BOREagotchi! chapters 11 to 14: their story pages ride in the BOREagotchi! patch with the table
static const char xg11In[]=
  "The blob made an account. It has two followers and one of them is a bot. It posts at 3 a.m. about snacks.|"
  "You did not set this up. The blob did it from the keychain. Nobody is sure how.|"
  "Spend some time with it before it starts a podcast. Play a game, then tell your friends. Let them judge.";
static const char xg11Out[]=
  "The blob hit ten followers. Seven are real. It posted: thank you for the support, I am just a little guy. Then it asked for a snack.|"
  "You are not sure whether to be proud or worried. It is both. It is always both.";
static const char xg12In[]=
  "Two pets, one sofa, zero agreements. The cat holds the cushions. The dog holds a grudge.|"
  "The blob watches from the keychain and takes notes. It will repeat all of this at the worst possible moment.|"
  "Bring a second pet home if you only have one. Play with them both, and scold whoever started it. It was the cat.";
static const char xg12Out[]=
  "A truce, sort of. The cat sits at one end of the sofa and the dog at the other. Between them is an invisible line. Neither crosses it.|"
  "You sit in the middle. You are the line now.";
static const char xg13In[]=
  "The gate was open for four seconds. That was enough. A pet is out in the world, and it is not coming back for dinner.|"
  "The blob is no help. It just beeps. It says it will help, then asks for a snack.|"
  "Let a pet out, go to the park, and remind them who feeds them. It works better if they love you.";
static const char xg13Out[]=
  "Found it. It was sitting in the park next to a stranger's sandwich, looking at you like it had been waiting for you to be late.|"
  "It came home. The gate is now locked, taped and guarded by the blob, which is not helping.";
static const char xg14In[]=
  "The dog says the blob is not a real pet. The blob says the dog has no pixels. Neither of them is wrong.|"
  "It has become a thing. Food bowls are being compared. Somebody is keeping score and it is not you.|"
  "Feed the blob first, then feed the dog, and be fair about it. Fair is the whole job. Also, the dog needs to stop doing that on the rug.";
static const char xg14Out[]=
  "A draw. The dog got a bone, the blob got a snack, and you got a very long look from both of them.|"
  "They are sitting side by side now, watching the same wall. You think this is friendship. It could also be a plot.";
static const char xng1In[]=
  "The egg on your keychain has been quiet for three days. This morning it went tick, then tock, then a noise like a small kettle that has seen something.|"
  "It hatched. It is a blob. It has two black eyes and no plan. You call it Beep, because that is the only word it knows, and it says it at three in the morning.|"
  "It wants you, and it wants you constantly. Hatch it properly, and then feed it a meal before the beeping goes from cute to a medical concern.";
static const char xng1Out[]=
  "Beep ate. It made a happy noise, a short wet one, and then it fell asleep on your thumb. It weighs nothing. You have never been so afraid of dropping something.|"
  "Three minutes later it woke up and needed feeding again. This, you realise, is the rest of your life. You are surprisingly fine with that.";
static const char xng2In[]=
  "Beep is lovely. Beep is also made of pixels, and cannot fetch a stick, or sit on your feet, or look at you with that disappointed face when you eat the last biscuit.|"
  "You have started to notice animals in the street. A dog in a window. A cat on a wall. A parrot that said hello in your own voice and then looked embarrassed.|"
  "Adopt a pet with actual fur. Then stroke it. Do both slowly. It is a very big decision for a very small creature, and she has been practising her face.";
static const char xng2Out[]=
  "She is a mongrel with one ear that stands up and one that does not. She leaned on your leg and sighed, and that was the end of the discussion.|"
  "Beep watched from the keychain with its two small eyes. You told it: do not worry. It said beep, in a worried way, and you put it by the radiator.";
static const char xng3In[]=
  "Your pet follows you from room to room. It sits outside the bathroom. It sleeps on your coat, on purpose, so you cannot leave without waking it. This is love, probably.|"
  "You have been given a look, up from the floor, that says: I would like to be loved at 60. The vet has charts for this. Dr. Whisk calls it the bonding curve.|"
  "Cuddle your pet. Play with it. Do both until it loves you at 60. Do not pretend you are not enjoying it. It can tell. It has always known.";
static const char xng3Out[]=
  "At 60 it did a thing it had never done: it rolled onto its back, with all four legs in the air, and trusted you with the whole of itself. You have never felt so important.|"
  "Dr. Whisk says that is the sign. She says some owners wait years. You tell her you will keep this one for years. She writes something down.";
static const char xng4In[]=
  "There is a stain on the good rug. It is the shape of a country nobody has heard of. Everyone in the room is looking at the pet, and the pet is looking at a wall.|"
  "Dr. Whisk says pets do this out of confusion, not malice. She says it with the face of someone who has said it to a great many people, all holding the same rug.|"
  "Mop up the puddle. Then house train your pet. It will take patience, treats and a roll of kitchen paper. At 30 per cent, you will be able to put the rug back.";
static const char xng4Out[]=
  "The rug will never be the same. It has a story now. You decided not to turn it over. When guests ask you say: that is a map of the day we learned.|"
  "The pet sat by the door that evening, quietly, and waited. You let it out. It looked back at you as if it had passed an exam. It had.";
static const char xng5In[]=
  "Every good pet knows at least one trick. Even a bad pet can do something, if only a very small something, and look as if it meant it.|"
  "Yours already has a look it does for the postman. You would like to turn that into something with a name. A trick. A thing a person can clap at.|"
  "Teach a new trick. Then show it off to someone who will clap. It does not have to be a clever audience, only a kind one. Dr. Whisk is available on Thursdays.";
static const char xng5Out[]=
  "It sat. It stayed. It looked at you for a very long time, to make sure that you were watching. Then it did a small, proud spin and the audience lost its mind.|"
  "The audience was one neighbour and a toddler, but both clapped. The pet bowed its head. You are not sure where it learned that. You think it was always in there.";
static const char xng6In[]=
  "Beep is not a baby any more. It has grown a second pixel. It has started to wander off the screen and come back with an attitude.|"
  "It has also noticed that you are not as quick as you were. It sighs at your reflexes. It sighs at your pocket. It sighs a great deal, for something with no lungs.|"
  "Raise it to a child, then play a game with it to celebrate. It will win. You will let it. That is how the whole thing works, with children, with blobs, with life.";
static const char xng6Out[]=
  "Beep won three rounds out of five. Then it looked at you, held for a second, and let you take the fourth. You did not say anything. It pretended it had not done it.|"
  "On the little screen it does a victory dance. There are only two frames. It has been doing them all evening, and they have lost none of their power.";
static const char xng7In[]=
  "You have been good lately. You have fed everyone and cleaned everything. By any measure you have earned a treat, and the pets have decided it should be for them.|"
  "The shop is run by Mr. Penhaligon, who wears a waistcoat with a dog on it. He says every animal in the shop is on a waiting list. He says it of the goldfish, too.|"
  "Go to the pet shop. Buy a squeaky toy. Then book some grooming. Yes, the toy is for you really. Yes, you will squeak it when nobody is watching. Everybody does.";
static const char xng7Out[]=
  "The toy is shaped like a small hamburger. It squeaks in a key that does not exist. The pet adored it for nine minutes and then buried it in the garden.|"
  "Grooming took an hour. It came back smelling of a meadow that has never been to a meadow. It sat on the sofa and looked, for once, better than you.";
static const char xng8In[]=
  "One pet looks lonely, says the pet shop, which is of course the place that sells pets. Mr. Penhaligon is on his best behaviour and has put a bell on the counter.|"
  "To be fair, the pet has been looking out of the window a lot. It watches other animals pass. It does a small, quiet sigh, then goes to its bowl and pushes it around.|"
  "Bring home a second pet. Make sure they both get fed. There will be some sniffing, some growling, and a great deal of looking away. This is called a friendship.";
static const char xng8Out[]=
  "They ignored each other for three hours. Then, at midnight, you found them both asleep on your coat, back to back, pretending it was an accident.|"
  "Two bowls on the floor. Two noses in them. You sat on the stairs and watched. It was the best thing you had seen all week, and you would not tell anyone.";
static const char xng9In[]=
  "Beep has slammed its tiny pixel door. It says nobody understands it. It has put a poster on the wall of a blob you have never heard of, in a band with no members.|"
  "It does not want to eat. It does want to be left alone, and it does want you to notice that it wants to be left alone. This is a teenage blob. It is entirely normal.|"
  "Raise it to a teen and set some rules, with a firm voice and a soft heart. It will roll its eyes. It has only two, and they roll in a quite remarkable way.";
static const char xng9Out[]=
  "You said: bedtime is at nine. It said: that is so unfair. It went to bed at nine. Through the door you heard it say beep, once, in a voice that meant thank you.|"
  "In the morning there was a note in tiny pixels. It said: sorry. It was spelled wrong, and the wrong spelling was the best thing you have ever read.";
static const char xng10In[]=
  "The judges at the Best in Show want tricks. They also want to see that your pet loves you back. They have a form for it. It has a box marked EYES, and a box marked DEVOTION.|"
  "The head judge is a small, tidy woman who has been doing this for thirty years and has never once smiled. Every owner in the hall is sweating. Some of the dogs, too.|"
  "Teach a pet three tricks and earn a love of 90. It is not about the ribbon. It is about the way your pet looks at you when the judges are not looking.";
static const char xng10Out[]=
  "The pet did all three tricks, one after another, with a dignity that suggested it had thought of them itself. The head judge wrote a number. Then she smiled.|"
  "You did not win. You came second, to a poodle called Maurice. But as you left the hall your pet leaned against your leg and sighed, and that was the real prize.";
static const char xng11In[]=
  "Beep is all grown up now, and so are the pets. You find yourself standing in the kitchen looking at the three of them and getting rather misty-eyed about nothing.|"
  "There are photographs on the fridge. In the first one Beep is a pixel. In the last it is a very smug adult blob, with an animal on each side, all looking at the camera.|"
  "Raise it to an adult. Keep a pet by your side. Love it to a full 100. There is no prize. There is just the three of them, and the sound of them breathing at night.";
static const char xng11Out[]=
  "Beep did the two-frame victory dance one last time, and it did not feel like a game any more. It felt like an old friend, waving at you, from far away, on a good day.|"
  "The pets are asleep. The blob is on the windowsill. The house hums. You stand in the doorway, in the dark, and decide not to turn the light on. Nobody needs to be told.";
static const XMs xmGotchi[]={
  XMS("IT HATCHED","The egg on your keychain has hatched and it is beeping. It wants you, and it wants you constantly.","Hatch your Boreagotchi and feed it a meal before the beeping gets any worse.",XS_NONE,30,AMAP_HOME,xng1In,xng1Out,
     TK(QK_GOTCHI,1,"HATCH YOUR BOREAGOTCHI"),TG(GA_FEED,"FEED IT A MEAL")),
  XMS("A REAL ONE","The blob is lovely, but it cannot fetch anything, and that is starting to bother you.","Adopt a pet with actual fur and give it a good stroke.",XS_NONE,35,AMAP_HOME,xng2In,xng2Out,
     TK(QK_PETS,1,"ADOPT A PET"),TP(PD_PET,"PET YOUR PET")),
  XMS("PUPPY LOVE","Your pet follows you from room to room, and it has been looking up at you for some time now.","Cuddle it, play with it, and love it back until it loves you at 60.",XS_NONE,35,AMAP_HOME,xng3In,xng3Out,
     TP(PD_CUDDLE,"CUDDLE YOUR PET"),TP(PD_PLAY,"PLAY WITH YOUR PET"),TK(QK_PLOVE,60,"A PET LOVES YOU 60")),
  XMS("WHO PEED ON THE RUG","Somebody has had an accident on the good rug, and everyone in the room is looking at the pet.","Mop up the puddle, then house train your pet so it does not happen again.",XS_PUDDLE,40,AMAP_HOME,xng4In,xng4Out,
     TE(QE_PMOP,1,"MOP UP THE PUDDLE"),TP(PD_POTTY,"HOUSE TRAIN YOUR PET"),TK(QK_POTTY,30,"A PET 30% HOUSE TRAINED")),
  XMS("SIT  STAY  GOOD","Every good pet knows at least one trick, or at the very least pretends to.","Teach a new trick, then show it off to somebody who will clap.",XS_NONE,40,AMAP_HOME,xng5In,xng5Out,
     TE(QE_PLEARN,1,"TEACH A NEW TRICK"),TP(PD_TRICK,"SHOW OFF A TRICK")),
  XMS("THE BLOB GROWS UP","Your Boreagotchi is not a baby anymore, and it has started to notice that you are not as fast as you were.","Raise it to a child, and play a game with it to celebrate.",XS_NONE,40,AMAP_HOME,xng6In,xng6Out,
     TK(QK_GOTCHI,2,"RAISE IT TO A CHILD"),TG(GA_PLAY,"PLAY A GAME WITH IT")),
  XMS("PET SHOP SPREE","You have been good lately, so treat yourself. Then treat the pets, since this is mostly about the pets.","Go to the pet shop, buy a squeaky toy, and book some grooming.",XS_NONE,45,AMAP_HOME,xng7In,xng7Out,
     TA(CT_PETSHOP,"GO TO THE PET SHOP"),TD(VA_TOY,"BUY A SQUEAKY TOY"),TD(VA_GROOM,"BOOK PET GROOMING")),
  XMS("TWO'S COMPANY","One pet looks lonely, according to the pet shop, which is of course the place that sells pets.","Bring home a second pet and make sure they both get fed.",XS_NONE,45,AMAP_HOME,xng8In,xng8Out,
     TK(QK_PETS,2,"HAVE 2 PETS"),TP(PD_FEED,"FEED A PET")),
  XMS("TEEN BLOB ANGST","The blob has slammed its tiny pixel door and says nobody understands it.","Raise it to a teen and set some rules, with a firm voice and a soft heart.",XS_NONE,50,AMAP_HOME,xng9In,xng9Out,
     TK(QK_GOTCHI,3,"RAISE IT TO A TEEN"),TG(GA_SCOLD,"DISCIPLINE IT")),
  XMS("BEST IN SHOW","The judges want tricks, and they want to see that your pet loves you back.","Teach a pet three tricks and earn a love of 90.",XS_NONE,60,AMAP_HOME,xng10In,xng10Out,
     TK(QK_PTRICKS,3,"A PET KNOWS 3 TRICKS"),TK(QK_PLOVE,90,"A PET LOVES YOU 90")),
  XMS("THE BLOB GOES ONLINE","The blob made an account from a keychain. It has two followers, and one of them is a bot.","Tell a friend about it, play a game with it, and build up to three friends.",XS_NONE,50,AMAP_HOME,
      xg11In,
      xg11Out,
      TS(SC_TALK,"TELL A FRIEND ABOUT IT"),TG(GA_PLAY,"PLAY A GAME WITH IT"),TK(QK_FRIENDS,3,"HAVE 3 FRIENDS")),
  XMS("PAWS AND CLAWS","The cat is hoarding the cushions and the dog is holding a grudge, and you are stuck in the middle.","Keep the peace with two pets. Play with one, scold the other, and be fair about which.",XS_NONE,50,AMAP_HOME,
      xg12In,
      xg12Out,
      TK(QK_PETS,2,"HAVE 2 PETS"),TP(PD_PLAY,"PLAY WITH A PET"),TP(PD_SCOLD,"SCOLD A PET")),
  XMS("THE GREAT ESCAPE","The gate was open for four seconds, and four seconds was plenty.","Let a pet out, find it at the park, and be loved enough that it comes home (95).",XS_NONE,55,AMAP_HOME,
      xg13In,
      xg13Out,
      TP(PD_OUT,"LET A PET OUT"),TA(CT_PARK,"GO TO THE PARK"),TK(QK_PLOVE,95,"A PET LOVES YOU 95")),
  XMS("BLOB VERSUS DOG","The dog says the blob is not a real pet. The blob says the dog has no pixels.","Feed the blob first, feed a pet second, and make it look like a fair draw.",XS_NONE,60,AMAP_HOME,
      xg14In,
      xg14Out,
      TG(GA_FEED,"FEED THE BLOB FIRST"),TP(PD_FEED,"FEED A PET SECOND"),TK(QK_POTTY,60,"A PET 60% HOUSE TRAINED")),
  XMS("FOREVER FRIENDS","The blob is all grown up now, and so are the pets, and you are looking at them a bit misty-eyed.","Raise it to an adult, keep a pet by your side, and love it to a full 100.",XS_NONE,90,AMAP_HOME,xng11In,xng11Out,
     TK(QK_GOTCHI,4,"RAISE IT TO AN ADULT"),TK(QK_PETS,1,"KEEP A PET"),TK(QK_PLOVE,100,"A PET LOVES YOU 100")),
};
// ---- 8 BOREpilogue ----
// BOREpilogue chapters 11 to 19: their story pages ride in the BOREpilogue patch with the table
static const char xe11In[]=
  "A lawyer in a very small hat says it is time to write the will. You say you are not dead. He says: yet.|"
  "Decide who gets what. The house, the money, the good armchair. Somebody gets the armchair and somebody gets the nice speech about the armchair.|"
  "Save up, read the fine print and tell someone they are in it. Do not tell them how much. It is never as much as they hoped. His invoice has already arrived. It charges 150 simoleons for the hat.";
static const char xe11Out[]=
  "The will is signed. Everyone got something. The dog got the armchair. Nobody has been told, but the dog knows.|"
  "Your lawyer shook your hand and left. The hat stayed behind. It is yours now. It is in the will.";
static const char xe12In[]=
  "You woke up this morning without a single noise. No creaking, no popping, no sigh. It was unsettling.|"
  "Apparently you have a second wind. Doctors do not know where it came from. They have asked you not to waste it.|"
  "Use it. Swim some laps, survive spin class and drink the shake that tastes like chalk and ambition.";
static const char xe12Out[]=
  "You did not die. In fact you feel good, which is suspicious. You called the doctor, who said: enjoy it.|"
  "You are enjoying it. You are also not trusting it.";
static const char xe13In[]=
  "The invitation says: the class of long ago, thirty years on. It does not say which year. It does not need to.|"
  "Everyone will be there. The one who peaked at prom. The one who peaked later and will not stop mentioning it. The one who owes you money.|"
  "Invite them over, hug the ones who deserve it, and keep a straight face when someone says you have not changed. The first three have already arrived, and one of them is holding a photo album like a weapon.";
static const char xe13Out[]=
  "It was a good night. The one who owed you money paid you back in a nicely wrapped sandwich. You counted it.|"
  "Someone made a speech. Someone cried. Someone said: we should do this more often. Nobody meant it, and everybody did.";
static const char xe14In[]=
  "Every winter the old folks go south. They stay at a place called Sunny Palms, or Shady Pines, or the Sunset Whatever.|"
  "You are going. You have a hat, a lawn chair and a book you will not read. The sun is a bit much. You like it.|"
  "Go to the pool, go to the cafe and make a day of it. Do not do anything useful. That is the entire point.";
static const char xe14Out[]=
  "A tan like a walnut. A pool full of people who talk about their knees. You had a great time and told nobody in case it spread.|"
  "You are home now. The hat is by the door. It is already packed for next year.";
static const char xe15In[]=
  "The board is in the attic. It is dusty. It is also, somehow, still good. The hip is another matter.|"
  "The kids at the skate park do not know who you are. That is about to change.|"
  "Get to the park and catch a little air. Land a combo if the hip allows. If not, land a bail. A dignified bail is still a trick.";
static const char xe15Out[]=
  "You landed it. Mostly. The kids went quiet, then somebody said: wait, who is that? And somebody else said: that is the one from the old video.|"
  "You left with a limp and a legend. The legend lasted longer.";
static const char xe16In[]=
  "Thursday is bingo. Nobody misses bingo. It is the most serious event in town, and that includes the elections.|"
  "There is a woman called Maureen who has not lost since 1994. People say she has a system. People say she has a cousin.|"
  "Go to the lounge and dispute a call, politely and with the whole room watching. Then charm the caller. That is how you get the good numbers.";
static const char xe16Out[]=
  "You shouted BINGO. It was not a bingo. There was a long, terrible silence. Then Maureen started clapping, slowly, and the whole room followed.|"
  "It was the best night of your retirement. You are banned for a month.";
static const char xe17In[]=
  "The recipe card is stained, creased and written in a hand nobody can read. It says: a little of this, a bit of that, until it looks right.|"
  "Grandma never measured anything. She said measuring was for people who did not trust themselves. She was also never wrong.|"
  "Get the ingredients, taste as you go, then feed somebody who will tell you the truth. If they cry, it worked. Either way.";
static const char xe17Out[]=
  "It tasted exactly like hers. Not close: exactly. You stood there holding the spoon for a long moment.|"
  "Someone asked what was in it. You said: a little of this, a bit of that. The whole table nodded. Everyone knew.";
static const char xe18In[]=
  "What are you leaving behind? A house, a bank account, some opinions. A well organised sock drawer.|"
  "A legacy is not what you own. It is what people say about you at the party afterwards. You would like them to say something nice. Failing that, something short.|"
  "Save up, make a room that does you proud, and fill your life with friends. Seven is a good number. It is lucky.";
static const char xe18Out[]=
  "The house looks good. The people are good. The sock drawer is, frankly, a masterpiece.|"
  "One day somebody will say something about you. You hope it is: they were fun. Anything beyond that is a bonus.";
static const char xe19In[]=
  "Goodbyes take time. You have been saying yours for about ten years, and some of them keep not noticing.|"
  "There are people you want to hold. There are things you want to say. Most of them are just thank you. A few are I told you so.|"
  "Hug them, tell them what they mean to you, and then come home. The kettle is on. It is always on.";
static const char xe19Out[]=
  "Everyone got their goodbye. Some of them said it back. Some of them said: stop it, you are not going anywhere.|"
  "You smiled and went to make tea. You are not going anywhere. Not yet. There is one more chapter, and it is a big one.";
static const char xne1In[]=
  "Forty years at the same desk. They give you a cake the size of a coaster and a watch that, you notice, is already two minutes slow. A man makes a speech. He gets your name wrong, twice.|"
  "The speech goes: you have been a pillar of this company. You think about the pillar. It is a long way from the window and nobody has looked at it since 1992.|"
  "Work one last shift, because it is rude not to. Then save up 20000 simoleons and walk out of the door a free person. The door is a bit stiff. It was always stiff.";
static const char xne1Out[]=
  "You walked out into the car park at 5:01. The air was different out here. It had no printer in it. You stood there for a good while, holding a watch, grinning like a man who has stolen something.|"
  "The watch is two minutes slow. You have decided to leave it that way. From now on, you will always be two minutes behind, and nobody can ask you to hurry.";
static const char xne2In[]=
  "There is a list. It is on the back of an envelope, and the envelope is older than some of your friends. It says: 1. Cannonball. 2. Movie. 3. Sing. Number 4 is crossed out.|"
  "You never worked out what number 4 was. You decide it is something to do with a goat. You are probably wrong. It does not matter, you have ticked it off in your head.|"
  "Do a cannonball. Watch a movie, one that is not about money. Sing karaoke like nobody can hear you. Everybody can hear you. That is the whole point of karaoke.";
static const char xne2Out[]=
  "The cannonball was spectacular. A child in the shallow end gave it a score of nine. A man on a sunlounger gave it a four and left. He was jealous.|"
  "The karaoke went on for some time. Nobody asked you to stop. When you finished a stranger bought you a drink, and said it was the worst and best thing he had ever heard.";
static const char xne3In[]=
  "Every retiree needs a garden. Yours has weeds, a broken gnome, and a patch of ground that has not grown anything since the last century, out of what feels like spite.|"
  "You have a book called Gardening for Fools. Its cover has a smiling man holding a carrot. He is clearly lying. Nobody has ever been that pleased about a carrot.|"
  "Read up on gardening, then harvest something from a planter. Anything at all. A single tomato, a stray herb, a handful of mud with a hint of hope. Two seed packets have arrived in the post with no note. You decide not to ask.";
static const char xne3Out[]=
  "You harvested one radish. It was small, red and crooked, and you held it up to the light like a diamond. You ate it on the porch with some salt, and it was wonderful.|"
  "The gnome has been mended. It leans a bit. You decide that it, too, has earned the right to lean. Together you watch the garden, doing what it does.";
static const char xne4In[]=
  "Rex still lives in town. He has the same laugh and a slightly different knee. You have seen him twice this month, once at the shop, once pretending not to see him at the shop.|"
  "Nothing was ever finished between you. There was a summer, a bad haircut, a disagreement about a boat, and then thirty years, which took care of the rest.|"
  "Have him over. Flirt like it is 1985. Wear something with shoulders. Do not mention the boat, whatever you do. It is a sore point, and a very large boat.";
static const char xne4Out[]=
  "He arrived with flowers and a bag of the biscuits you used to like. You both pretended you were not nervous, and failed, and laughed about it for an hour.|"
  "He did mention the boat. You said: it was a good boat. He said: it was a terrible boat. It was the best conversation you had had in thirty years.";
static const char xne5In[]=
  "The kids have moved out. The house echoes now, in a way it never did when somebody was always in the bathroom. You can hear the fridge thinking.|"
  "In the spare room there is a wall of height marks, pencil, going up in steps, with dates. You stand in front of it a long time. You do not tell anyone.|"
  "Fill it back up. Get three people living here. Make one room look great, so that when they come round they have a reason to say: oh, this is nice.";
static const char xne5Out[]=
  "By Friday the house was loud again. Someone was in the bathroom, someone was shouting about socks, and someone had eaten something labelled DO NOT EAT.|"
  "You sat on the stairs and listened, with a cup of tea. You have never been so happy to be annoyed. The pencil marks on the wall had one more line, and a new date.";
static const char xne6In[]=
  "There is a feud from 1997. Nobody can quite explain it. It involves a casserole dish, a wedding, and a remark that was said to have been about someone's hat.|"
  "You have carried it for twenty-eight years. It has grown heavy and a bit smelly and it takes up room in the house of your mind. It is time to put it down.|"
  "Say sorry. Make three friends while you are at it, because it is hard to stay cross with someone who is holding a plate of biscuits. Start with the casserole.";
static const char xne6Out[]=
  "You said sorry. They said: sorry for what? And then, after a pause, they said: oh, that. You both laughed so hard that a dog barked at the window.|"
  "The casserole dish was returned. It had been in their attic since 1997. It had a note inside. The note said: this is yours. It had been the whole time.";
static const char xne7In[]=
  "You want to write it all down before you forget, and you have already forgotten where you put your glasses. They are on your head. They have been on your head for an hour.|"
  "The title is MY LIFE AND OTHER MISTAKES. It has no first page. You have a pen, a pad and a very confident feeling that chapter one is going to be the one about the boat.|"
  "Study at the library. Read a novel for ideas, because a good writer steals gently. Get your creativity to level 3. The librarian will shush you once. It is tradition.";
static const char xne7Out[]=
  "You wrote a page. It was a good page, and the next was a terrible one, and the third was a page of pure joy. You put the three together and called it a draft.|"
  "The librarian read it over your shoulder, said nothing, and slipped a bookmark into your hand. It had a small drawing of a boat. She had been waiting a long time.";
static const char xne8In[]=
  "Everything is cheaper at your age if you ask loudly enough. Nobody is quite sure of the rules. You intend to find out, from the very front of the queue.|"
  "You have a card. It has a photo of you from before the cardigan. It is held up in front of every till in town like a small badge from a very odd police force.|"
  "Order an oat latte, and come back for fourth meal after six in the evening. Get a checkup while you are out. The nurse will say: you are in better shape than I am.";
static const char xne8Out[]=
  "The latte was two pounds off. The fourth meal was a cheese scone that tasted like victory. The nurse took your blood pressure and then, quietly, her own.|"
  "You came home with a bag of free samples and a leaflet about knees. It was the best day out you have had in years. Tomorrow, you will do it all again.";
static const char xne9In[]=
  "Something goes bump in the night. Then it goes clank. Then, in the moonlight at the end of the landing, it looks a great deal like your old boss.|"
  "He is wearing the same tie. He is holding the same clipboard. He says, in a hollow voice, from somewhere around his knees: have you finished that report?|"
  "Get spooked, as is only polite. Then sleep it off. It is only a ghost. He cannot hurt you, he can only ask about deadlines, and you have no deadlines left.";
static const char xne9Out[]=
  "You told him: it is done. He said: oh. He looked at his clipboard, and for the first time in his life, or death, he had nothing to add. He faded out, quite peacefully.|"
  "In the morning the clipboard was on the stairs. On it was a form. It was signed. It said: well done. You framed it. It is the best review you ever got.";
static const char xne10In[]=
  "You are throwing one last party. You have invited everyone you ever loved, and a handful you did not, because you have realised they were mostly the funny ones.|"
  "There is a banner, and a cake, and a speaker the size of a fridge. The neighbours have been warned in writing, in a neat hand. Maureen has agreed to run the raffle.|"
  "Make five friends, have someone over, and crank the stereo. Crank it until the windows tell a story. This is not a goodbye. It is a very loud hello. Three early guests are already at the door, holding casseroles and grudges.";
static const char xne10Out[]=
  "At midnight everyone sang, and nobody was in tune, and it was perfect. A man you had not seen in forty years hugged you for such a long time that you both lost track.|"
  "When the last guest had gone you sat on the kitchen floor with a plate of crisps. You were tired. You were full. You were more alive than you could remember being.";
static const char xne11In[]=
  "You have grown old and grown wise, and somewhere on the way you grew a rather good moustache. You want to leave the town better than you found it. You have a plan.|"
  "The plan is a very short list. Grow into an elder, because that takes time. Leave some money behind, because it helps. Make friends, because that is what money is for.|"
  "Make it eight friends and 100000 simoleons. Leave the rest to the town. It is not much, but it is yours, and it has been a long, loud, ridiculous time.";
static const char xne11Out[]=
  "The town came to the house, in the end. Not for the money. They came with plates and stories, and they all stood in the garden in the evening sun.|"
  "Somebody asked what you were going to do next. You thought about it for a good while. Then you said: I do not know. And for the first time in forty years, that felt exactly right.";
static const XMs xmEpi[]={
  XMS("THE GOLD WATCH","Forty years at one desk, and all they give you is a watch and a slice of cake.","Work one last shift, save 20000 simoleons, and walk out the door a free person.",XS_NONE,30,AMAP_HOME,xne1In,xne1Out,
     TE(SE_SHIFT,1,"WORK ONE LAST SHIFT"),TK(QK_MONEY,20000,"EARN 20000 SIMOLEONS")),
  XMS("BUCKET LIST","There is a list of things to do before you kick the bucket, and you are starting with the fun ones.","Do a cannonball, watch a movie, and sing karaoke like nobody can hear you.",XS_NONE,35,AMAP_HOME,xne2In,xne2Out,
     TD(VA_CANNON,"DO A CANNONBALL"),TD(VA_MOVIE,"WATCH A MOVIE"),TD(VA_KARAOKE,"SING KARAOKE")),
  XMS("GREEN THUMB","Every retiree needs a garden, and yours has mostly weeds and ambition.","Read up on gardening and harvest something from a planter, anything at all.",XS_SEEDS,40,AMAP_HOME,xne3In,xne3Out,
     TE(QE_HARVEST,1,"HARVEST A PLANTER"),TE(SE_READ,1,"READ UP ON GARDENING")),
  XMS("OLD FLAMES","An old flame still lives in town, and you have been thinking about them far too often.","Have them over and flirt like it is 1985.",XS_NONE,40,AMAP_HOME,xne4In,xne4Out,
     {QK_GUEST,0,0,"HAVE SOMEONE OVER"},TS(SC_FLIRT,"FLIRT LIKE IT IS 1985")),
  XMS("THE QUIET HOUSE","The kids have moved out and the house echoes in a way it never used to.","Fill it back up with three people living here, and make one room look great.",XS_NONE,45,AMAP_HOME,xne5In,xne5Out,
     TK(QK_HOUSE,3,"3 SIMS LIVING HERE"),{QK_ROOM,0,0,"MAKE A ROOM LOOK GREAT"}),
  XMS("MAKING AMENDS","There is a feud from 1997 that nobody can quite explain, and it is time to let it go.","Say sorry, and make three friends while you are at it.",XS_NONE,45,AMAP_HOME,xne6In,xne6Out,
     TS(SC_SORRY,"SAY SORRY"),TK(QK_FRIENDS,3,"MAKE 3 FRIENDS")),
  XMS("MEMOIRS","You want to write it all down before you forget, and you cannot remember where your glasses are.","Study at the library, read a novel for ideas, and get your creativity to level 3.",XS_NONE,50,AMAP_HOME,xne7In,xne7Out,
     TD(VA_STUDY,"STUDY AT THE LIBRARY"),TD(VA_NOVEL,"READ A NOVEL FOR IDEAS"),TL(SK_CREAT,3,"REACH CREATIVITY LEVEL 3")),
  XMS("SENIOR DISCOUNT","Everything is cheaper at your age if you ask loudly enough, and you intend to ask very loudly.","Order an oat latte, eat a fourth meal, and get a checkup while you are out.",XS_NONE,50,AMAP_HOME,xne8In,xne8Out,
     TD(VA_LATTE,"ORDER AN OAT LATTE"),TD(VA_FOURTH,"EAT FOURTH MEAL"),TD(VA_CHECKUP,"GET A CHECKUP")),
  XMS("THE GHOST OF BORES PAST","Something goes bump in the night, and in the moonlight it looks a lot like your old boss.","Get spooked, then sleep it off.",XS_GHOST,55,AMAP_HOME,xne9In,xne9Out,
     TE(QE_SPOOK,1,"GET SPOOKED"),TE(SE_SLEEP,1,"SLEEP IT OFF")),
  XMS("ONE LAST PARTY","You are throwing one last party and inviting everyone you ever loved, plus a few you did not.","Make five friends, have someone over, and crank the stereo.",XS_PARTY,70,AMAP_HOME,xne10In,xne10Out,
     TK(QK_FRIENDS,5,"MAKE 5 FRIENDS"),{QK_GUEST,0,0,"HAVE SOMEONE OVER"},TE(SE_RADIO,1,"CRANK THE STEREO")),
  XMS("THE WILL","A lawyer in a very small hat wants to know who gets the good armchair.","Save 40000 simoleons, read the fine print, and tell somebody they are in it.",XS_BILLS,50,AMAP_HOME,
      xe11In,
      xe11Out,
      TK(QK_MONEY,40000,"EARN 40000 SIMOLEONS"),TD(VA_STUDY,"READ THE FINE PRINT"),TS(SC_COMPL,"TELL SOMEONE THEY ARE IN IT")),
  XMS("SECOND WIND","You woke up without a single creak, and the doctors say not to waste it.","Swim laps, survive spin class, and down a protein shake.",XS_NONE,55,AMAP_HOME,
      xe12In,
      xe12Out,
      TD(VA_SWIM,"SWIM LAPS"),TD(VA_SPIN,"SURVIVE SPIN CLASS"),TD(VA_SHAKE,"DOWN A PROTEIN SHAKE")),
  XMS("THE REUNION","Thirty years on, the whole class is coming, even the one who still owes you money.","Have six friends in, have someone over, and hug an old friend.",XS_PARTY,60,AMAP_HOME,
      xe13In,
      xe13Out,
      TK(QK_FRIENDS,6,"HAVE 6 FRIENDS"),{QK_GUEST,0,0,"HAVE SOMEONE OVER"},TS(SC_HUG,"HUG AN OLD FRIEND")),
  XMS("SNOWBIRDS","Pack the hat and the lawn chair, because it is time to do absolutely nothing useful.","Go to the pool, go to the cafe, and enjoy a whole day of it.",XS_NONE,60,AMAP_HOME,
      xe14In,
      xe14Out,
      TA(CT_POOL,"GO TO THE POOL"),TA(CT_CAFE,"GO TO THE CAFE"),TK(QK_DAYS,1,"ENJOY A WHOLE DAY OF IT")),
  XMS("ONE LAST SKATE","The board is in the attic and the hip is not what it was, but you are going anyway.","Go to the skate park, catch air one last time, and land a combo if the hip allows.",XS_NONE,65,AMAP_HOME,
      xe15In,
      xe15Out,
      TA(CT_SKATE,"GO TO THE SKATE PARK"),TE(SE_AIR,1,"CATCH AIR ONE LAST TIME"),TE(SE_COMBO,1,"LAND A COMBO")),
  XMS("BINGO NIGHT","Maureen has not lost at bingo since 1994, and people say she has a cousin.","Go to the lounge, dispute a call, and charm the caller.",XS_NONE,65,AMAP_HOME,
      xe16In,
      xe16Out,
      TA(CT_LOUNGE,"GO TO THE LOUNGE"),TS(SC_ARGUE,"DISPUTE A BINGO CALL"),TS(SC_JOKE,"CHARM THE CALLER")),
  XMS("GRANDMA'S RECIPE","There is no written recipe, just a little of this and a bit of that until it looks right.","Buy the ingredients, taste it, and feed somebody else.",XS_NONE,70,AMAP_HOME,
      xe17In,
      xe17Out,
      TD(VA_GROCER,"BUY THE INGREDIENTS"),TE(SE_EAT,1,"TASTE IT"),{QK_GUEST,0,0,"HAVE SOMEONE OVER FOR DINNER"}),
  XMS("LEGACY","A house, some savings, and a lot of opinions. Now make people say something nice.","Save 60000 simoleons, make a room look great, and have seven friends.",XS_NONE,80,AMAP_HOME,
      xe18In,
      xe18Out,
      TK(QK_MONEY,60000,"EARN 60000 SIMOLEONS"),{QK_ROOM,0,0,"MAKE A ROOM LOOK GREAT"},TK(QK_FRIENDS,7,"HAVE 7 FRIENDS")),
  XMS("THE LONG GOODBYE","Some of them have started not to notice, so hug them anyway and put the kettle on.","Hug someone goodbye, tell someone they are loved, and get back home.",XS_NONE,90,AMAP_HOME,
      xe19In,
      xe19Out,
      TS(SC_HUG,"HUG SOMEONE GOODBYE"),TS(SC_COMPL,"TELL SOMEONE THEY ARE LOVED"),{QK_HOME,0,0,"GET BACK HOME"}),
  XMS("THE END  AND THE ONE AFTER","You have grown old and grown wise, and you want to leave the town better than you found it.","Grow into an elder, leave 100000 simoleons behind, and make eight friends.",XS_NONE,120,AMAP_HOME,xne11In,xne11Out,
     TK(QK_STAGE,AG_ELDER,"GROW INTO AN ELDER"),TK(QK_MONEY,100000,"EARN 100000 SIMOLEONS"),TK(QK_FRIENDS,8,"MAKE 8 FRIENDS")),
};
// ---- THE BASE GAME: ten missions, one for each thing the game does ----
static const char xnb1In[]=
  "The walls are bare, the floor has a mystery stain, and a man from the council has just handed you an envelope. It holds 1500 simoleons and a form to say you have received 1500 simoleons.|"
  "He says it is a welcome grant. He says the town has had a lot of people leave and would like one to stay. He says this without eye contact.|"
  "Spend it. Build, buy and decorate until the place feels like home. Three new things is the minimum. A room that looks great is the aim. A lamp is a good start.";
static const char xnb1Out[]=
  "You stood in the middle of the room and turned slowly. It was not a palace. But the lamp was on, the sofa was where a sofa should be, and somebody had left a plant on the step.|"
  "It smelled like paint and a little like possibility. You sat down on the sofa, which made a noise. You decided that this was home now, noise and all.";
static const char xnb2In[]=
  "You woke up and there was a skateboard in the yard. Beside it, two ramps, set up with the care of someone who knew what they were doing and did not want credit.|"
  "There was no note. There is never a note. The neighbours say they saw nothing, in a way that suggests they saw everything and quite liked it.|"
  "Do not question it. Go and ride them. Catch some air off a ramp, land three tricks and, if you are feeling brave, land a combo. Wear a helmet. Or do not. You will learn.";
static const char xnb2Out[]=
  "You landed it on the sixth go. It was not pretty. It was the sort of landing that makes strangers wince and children cheer. You will take it.|"
  "The ramps are yours now. Somebody in the street clapped from a window. When you looked up, the curtain twitched. You waved anyway.";
static const char xnb3In[]=
  "The whole town is out there waiting. There is a taco on the other side of the street with your name on it, or at least, a name very like yours with the wrong spelling.|"
  "You have been indoors for far too long. The sofa has a groove in it that is, frankly, a portrait. Time to be in the world and make bad decisions in it.|"
  "Grab a crunchy taco at Taco Bore. Pump some iron at the gym. Lose a few quarters at the arcade. Do them in any order. Sauce is not optional.";
static const char xnb3Out[]=
  "The taco shattered on the first bite. Half of it was on you, the other half was on a pigeon, who looked at you with something like respect.|"
  "You lost nine quarters to a machine that said INSERT COIN in a menacing voice. You went home sore, salty and happy. That is called Tuesday.";
static const char xnb4In[]=
  "Three neighbours are standing at your door. None of them knows what to say. One is holding a plant, one a casserole, and one is holding nothing, and seems very sorry about it.|"
  "You can hear the clock. You can hear their shoes. The silence has got a texture, like felt, and it is going to take a joke, or a high five, to cut through it.|"
  "Open the pie menu. Tell somebody a joke. High five somebody. Make a friend. It does not have to be a good joke. It only has to be brave.";
static const char xnb4Out[]=
  "The joke was bad. They laughed anyway, out of the sheer relief of it, and then the relief was funnier than the joke. By the end the casserole was in the oven.|"
  "Nobody stood on the doorstep any more. Everyone had a place on a sofa, and the plant was on the table. A friend is a very small word for it.";
static const char xnb5In[]=
  "Somebody at the door caught your eye. Then they caught it again, on purpose, and held it a half a second longer than anybody needs to. Your hands have forgotten what to do.|"
  "You are suddenly very interested in the carpet. They are suddenly very interested in the carpet. The carpet has never been so popular. This is a thing that is happening.|"
  "Flirt a little. Steal a kiss, if the mood is right. See where the evening goes. Mind the plant. The plant has seen things, and is not impressed.";
static const char xnb5Out[]=
  "You did it. A first kiss, brief and clumsy, which knocked over a glass. Neither of you cared. Somebody in the kitchen said: oh. They said it very quietly.|"
  "You said goodnight three times. On the fourth you stood in the doorway for so long that the porch light went off by itself. It was a very good night.";
static const char xnb6In[]=
  "The bills came. They arrived in a stack, with the look of something that had been waiting. The phone is full of job offers, mostly from people who sound tired.|"
  "A job is not a personality, but it is a start. It pays for the kettle, and the kettle is the only thing you have not been able to live without.|"
  "Work a shift. Do it well enough to be noticed, which is a quiet, dangerous achievement. Then earn a promotion. They will give you a desk plant. It will be dead already.";
static const char xnb6Out[]=
  "The boss said: nice work. He said it as if reading it from a card, but somebody had to have written the card. You felt, for a second, like a person with a future.|"
  "The promotion came with a mug, a raise and a chair that spins. You spun it twice, alone, in the empty office. Nobody tells you the chair is the best part.";
static const char xnb7In[]=
  "In the window of the pet shop there is a very small face. It has been there all week. It has looked at you every day, and every day the look has gotten a little bit worse.|"
  "Dr. Pim, the owner, says the face has picked you. She says this in a flat voice, like a woman who has seen it happen a hundred times and still hates the paperwork.|"
  "Go to the pet shop. Adopt the pet. Bring it home and teach it its first trick. It will not be a good trick. It will be the best trick in the world.";
static const char xnb7Out[]=
  "It sat. Then it fell over. Then it sat again, looking very proud, and waited for a treat that had already been eaten. You gave it another one. This is how it starts.|"
  "It is asleep on your foot. You have a cup of tea going cold and a programme you wanted to watch. You are not moving. Good boy. Good, good boy.";
static const char xnb8In[]=
  "Somebody has been talking. It started in the shop, went through the laundrette, and arrived at your door as a challenge, carried by a man with very large knuckles.|"
  "You did not start it. You do not even know what was said. But it was said, and by now it has a weight of its own, like a suitcase that nobody remembers packing.|"
  "Train at the gym. Learn to guard and parry, then beat your challenger. Hold L for the guard. Do not forget the guard. The guard is the whole thing.";
static const char xnb8Out[]=
  "He went down gently and got up quickly. He shook your hand and said: no hard feelings. There were a few, in your ribs, but you smiled and nodded.|"
  "Later, at the shop, people nodded at you. Nobody said a word. It was the nicest thing that had ever happened in a queue, and it was, somehow, over a loaf of bread.";
static const char xnb9In[]=
  "Word got around. Word always does. A small crowd has formed at the end of the street and is walking, in single file, with the quiet energy of people who have heard of a sofa.|"
  "The whole street wants to meet you. They have brought gifts: a vase, three spoons, and a lamp that does not work. It is the thought that counts, they say.|"
  "Have a neighbour over, order food for everyone, and make them welcome. If you are very lucky, somebody will like it enough to stay. That is called a housemate, or a miracle.";
static const char xnb9Out[]=
  "The pizzas arrived in a pile, like a leaning tower. The room was loud and warm. Somebody put on a song, somebody else put on a different one, and nobody stopped them.|"
  "At midnight a neighbour asked: do you have a spare room? You said: it is full of boxes. They said: I like boxes. And that was that, and the house was fuller than it had ever been.";
static const char xnb10In[]=
  "A packet of seeds arrived in the post. No note, no return address, a stamp from a country you cannot find on the map. It is for grown-ups only. It says so, in four languages.|"
  "You hold it up to the light. It rattles gently, like a very small maraca. Somewhere in your head, a voice that sounds a lot like your gran says: do not be silly. Plant them.|"
  "Plant them. Harvest the crop. Then go to the dispensary and sell some of it, the legal way, with a receipt. It is a very small business. It is, notably, a green one.";
static const char xnb10Out[]=
  "The first crop was lumpy, fragrant and rather smug. The dispensary man weighed it, nodded slowly, and gave you a receipt with a little leaf on it.|"
  "You pinned the receipt to the fridge. It is your first real paycheque. It is very small and very green, and you look at it every morning like a man looking at the sea.";
static const XMs xmBase[]={
  XMS("MOVING IN","The walls are bare, and the town has just handed you 1500 simoleons to spend.","Build, buy and decorate until this place finally feels like home.",XS_GRANT,5,AMAP_HOME,xnb1In,xnb1Out,
     TK(QK_CNT,3,"BUY THREE THINGS FOR THE PLACE"),{QK_ROOM,0,0,"MAKE A ROOM LOOK GREAT"}),
  XMS("DROP IN","Overnight, a skateboard and two ramps appeared in your yard. There was no note.","Don't question it. Go and ride them, and see what you can land.",XS_RAMPS,8,AMAP_HOME,xnb2In,xnb2Out,
     TE(SE_AIR,1,"CATCH AIR OFF A RAMP"),TK(QK_CNT,3,"LAND THREE TRICKS"),TE(SE_COMBO,1,"LAND A COMBO")),
  XMS("TACO TUESDAY","The whole town is out there waiting, and you have been indoors far too long.","Grab a taco, pump some iron, and lose a few quarters at the arcade.",XS_NONE,6,AMAP_HOME,xnb3In,xnb3Out,
     TD(0,"A CRUNCHY TACO AT TACO BORE"),TD(VA_LIFT,"PUMP IRON AT THE GYM"),TD(VA_CABINET,"A CABINET AT THE ARCADE")),
  XMS("ICEBREAKER","Three neighbours are standing at your door, and none of them knows what to say.","Open the pie menu, break the ice, and make a friend.",XS_PARTY,6,AMAP_HOME,xnb4In,xnb4Out,
     TS(SC_JOKE,"TELL SOMEBODY A JOKE"),TS(SC_HIGH5,"HIGH FIVE SOMEBODY"),TK(QK_FRIENDS,1,"MAKE A FRIEND")),
  XMS("SPARKS","Somebody at the door caught your eye, and it looks like they noticed you too.","Flirt a little, steal a kiss, and see where the night takes you.",XS_PARTY,8,AMAP_HOME,xnb5In,xnb5Out,
     TS(SC_FLIRT,"FLIRT WITH SOMEBODY"),TE(SE_KISS,1,"A FIRST KISS"),TE(SE_LOVE,1,"FALL IN LOVE")),
  XMS("NINE TO FIVE","The bills came, and the phone is full of job offers.","Work a shift, do it well enough to be noticed, and earn a promotion.",XS_BILLS,10,AMAP_HOME,xnb6In,xnb6Out,
     TE(SE_SHIFT,1,"WORK A SHIFT"),TE(SE_ACE,1,"ACE A SHIFT"),TE(SE_PROMO,1,"GET PROMOTED")),
  XMS("GOOD BOY","A little face in the pet shop window picked you, and it will not take no for an answer.","Bring it home and teach it its first trick.",XS_NONE,8,AMAP_HOME,xnb7In,xnb7Out,
     TA(CT_PETSHOP,"GO TO THE PET SHOP"),TK(QK_PETS,1,"ADOPT A PET"),TP(PD_TRICK,"TEACH IT A TRICK")),
  XMS("FIGHT NIGHT","Somebody has been talking, and now they want a piece of you.","Train at the gym, learn to guard and parry, then beat your challenger.",XS_ARENA,10,AMAP_HOME,xnb8In,xnb8Out,
     TA(CT_GYM,"TRAIN AT THE GYM"),TE(QE_PARRY,1,"PARRY A PUNCH"),TK(QK_CNT,1,"BEAT A CHALLENGER")),
  XMS("OPEN HOUSE","Word got around, and the whole street wants to meet you.","Feed everyone, make them welcome, and see if one of them stays.",XS_PARTY,10,AMAP_HOME,xnb9In,xnb9Out,
     {QK_GUEST,0,0,"HAVE A NEIGHBOUR OVER"},TE(QE_FOOD,1,"ORDER FOOD FOR EVERYONE"),TK(QK_HOUSE,2,"SOMEBODY MOVES IN")),
  XMS("THE GREEN THUMB","A package of seeds arrived in the mail with no note. Grown-ups only.","Plant them, harvest the crop, and sell it the legal way.",XS_SEEDS,15,AMAP_HOME,xnb10In,xnb10Out,
     TE(QE_HARVEST,1,"HARVEST A PLANT"),TA(CT_DISP,"GO TO THE DISPENSARY"),TE(QE_SOLD,1,"SELL SOME OF IT")),
};
// ---- 6 THE LAND BOREFORE TIME (EP6, Phase 5c: the ten missions) ----
// You are a giant in a land of tiny folk. The ten missions (kingmis.h) are played in your own life and done in the realm: kingtask.h's numbers from the open realm tick their tasks (exKingTick below).
// (The shared done bits hold 64: the five older packs use 0 to 59. EP6 keeps its own block (kingdone.h, sixteen missions).)
#include "kingq.h"       // the kingdom task kinds and the realm's numbers they count (pure C)
#include "kingtask.h"    // ktFeed: the numbers from the running simulation (kingdom.h, kingsim.h and kinglog.h come first in main.c)
#include "kingmis.h"     // the ten missions: xmKing
#undef XM
#undef XSOON
#undef TA
#undef TE
#undef TD
#undef TS
#undef TP
#undef TG
#undef TK
#undef TL
#define XN(a) ((u8)(sizeof(a)/sizeof(a[0])))
static const XPk xPk[XP_N]={
  {"BORE-OUT MAN!","A SPACE ODDITY",{"Burnt out at a desk job. One flyer","later you are an astronaut.","Sort of."},xmSpace,XN(xmSpace),1,XMODE_NONE,0,RGB(2,3,12),RGB(10,24,31),0},
  {"BOREZIES!","THE BORED WALK AMONG US",{"The town got so bored it turned.","Cure them with fun: jokes, hugs,","and pass the dutchie."},xmZomb,XN(xmZomb),2,XMODE_HORDE,0,RGB(3,9,3),RGB(14,30,10),"HORDE MODE"},
  {"WORLD WAR BORE","A WAR OVER A HEDGE",{"The Bore Defence Force against","the Eastern Army. A very small,","very silly war. Enlist today."},xmWar,XN(xmWar),3,XMODE_HORDE,0,RGB(9,9,3),RGB(27,23,9),"FRONT LINE MODE"},
  {"BORTUA FIGHTER","THE 3D FIGHTING SENSATION",{"One viral punch, and now every Bore","wants a piece of you.","Plus an arcade mode, and BALLZ in 3D."},xmFight,XN(xmFight),4,XMODE_FIGHTER,0,RGB(13,2,2),RGB(31,22,4),"FIGHT MODES"},
  {"BOREAGOTCHI!","IT NEEDS YOU  CONSTANTLY",{"A pixel blob on a keychain, and","real pets who are jealous.","Plus the handheld."},xmGotchi,XN(xmGotchi),7,XMODE_GOTCHI,0,RGB(14,3,12),RGB(31,20,27),"THE HANDHELD"},
  {"BOREPILOGUE","THE LAST CHAPTER",{"Retire, reminisce, settle old scores","and leave a legacy.","Grown-ups only."},xmEpi,XN(xmEpi),8,XMODE_NONE,1,RGB(7,5,10),RGB(25,22,29),0},
  {"BORE","THE BASE GAME  TEN MISSIONS",{"One mission for each thing the game","does: build, skate, love, work,","fight, grow."},xmBase,XN(xmBase),0,XMODE_NONE,0,RGB(3,6,12),RGB(31,26,6),0},
  {"BOREFORE TIME","A GIANT AMONG THE SMALL",{"Be a giant in a land of tiny folk.","Gather, haul, and build a","castle fit for a king."},xmKing,XN(xmKing),6,XMODE_KING,0,RGB(3,10,4),RGB(20,30,12),"KINGDOM MODE"},
};
static const u8 xpBase[XP_N]={0,5,10,20,25,40,0,60};   // where each pack's missions start in the done bits (the base game has its own block: BM_OFF)
#define EX_SHELF (XP_N-1)   // the shelf lists the seven packs; the base game's ten missions are in story mode (pause menu > STORY > STORY MISSIONS)
static const u8 exOrd[EX_SHELF]={XP_SPACE,XP_ZOMB,XP_WAR,XP_FIGHT,XP_KING,XP_GOTCHI,XP_EPI};   // the shelf's order
_Static_assert(XN(xmSpace)==5&&XN(xmZomb)==5&&XN(xmWar)==10&&XN(xmFight)==5&&XN(xmGotchi)==15&&XN(xmEpi)==20&&XN(xmBase)==10&&XN(xmKing)==16,"the packs have 5, 5, 10, 5, 15, 20, 10 and 16 missions");
#define BM_OFF 7556   // SRAM: the base game's missions done ('M', ten bits in two bytes, checksum)
_Static_assert(BD_OFF+4<=BM_OFF&&BM_OFF+4<=LG_OFF,"the base missions' block sits between the board block and the life stats");
#include "kingdone.h"   // EP6's own missions-done block (KD_OFF, 3 bytes after the game totals; 16 bits)
_Static_assert(KD_OFF>=LG_OFF+3+4*LG_N&&KD_OFF+KD_LEN<=LS_OFF,"the EP6 done block sits in the gap between the game totals and the life stats");
_Static_assert(40+20<=64,"the done bits (8 bytes) are full");
_Static_assert(XN(xmKing)<=KD_MAX,"EP6 has only sixteen done bits (kingdone.h): more missions need a bigger block");
#undef XN
// ---- state ----
static int exKv[EXK_N] EWRAM_BSS;   // the realm's numbers as of the last second played in KINGDOM MODE (kingq.h): for the task list only
static u8 exP, exM, exTk, exCnt, exDay=255;   // exP: pack + 1 (0: no mission), the mission, task bits 0-2, day-255 bit 3, legacy visit bit 7, counter, start day
#define EX_DAY255 8   // disambiguates an anchor of 254 from actual day 255; the nine-byte record and legacy visit bit stay unchanged
static u8 exShown, exLastP, exLastM;          // the mission whose card was shown (a card once per mission and power on); the one just finished (its card)
// (hzOn, hzScore: main.c, before the HUD. horde.h has the rest)
static void hzIntroCard(void), hzPerkCard(void), hzResultCard(void), hzCommandCard(void), hzEnd(int res); static int hzSetup(void), hzUnlocked(void), hzUnlockedP(int p);
static int hzCap(void), hzSpeedPct(void), hzToughPct(void), hzBiteMul(void), hzCureRule(void), hzCureAssist(void); static void hzKillScore(int kind,int cured), hzFunOut(void);   // (horde.h; the numbers are 100 when no horde runs)
static u8 exHA[TW_N], exHS[TW_N], exHHp[TW_N], exSpar, exGhostDay=255;   // a hostile visitor's step counter, stun, last health; a challenger called; the ghost's night
static u16 exHPal[TW_N][16] EWRAM_BSS;        // a hostile visitor's own colours (put back when cured or beaten)
static u8 bfWins, bfChamp, goStage;           // the modes: arcade fights won, the ladder beaten, the handheld blob's stage (bortua.h, gotchi.h keep them)
static char exB[52] EWRAM_BSS;
static u8 exDay8(void){ u8 b=(u8)(simDay&255); return b==255?254:b; }
static void exDayStart(void){ exDay=exDay8(); exTk=(u8)((exTk&~EX_DAY255)|((simDay&255)==255?EX_DAY255:0)); }
static int exDays(void){ return exDay==255?0:((simDay&255)-(exDay==254&&(exTk&EX_DAY255)?255:exDay))&255; }
static const XMs* exMs(void){ return (exP>=1&&exP<=XP_N&&exM<xPk[exP-1].n&&xpHave(exP-1))?&xPk[exP-1].ms[exM]:0; }   // (a pack that is not in the ROM: no mission; it waits in the save until the pack is back)
static int exTkN(const XMs*x){ int n=0; if(x) while(n<3&&x->t[n].k) n++; return n; }
static int exSoon(int p,int m){ return !xpHave(p)||xPk[p].ms[m].sc==XS_SOON; }   // (a pack not in the ROM has nothing to play)
// ---- saving ----
static u8 exSum(volatile const u8*m){ u8 s=0x58; for(int i=2;i<EX_LEN-1;i++) s=(u8)(s*3+m[i]); return s; }
static void exSave(void){ volatile u8*m=SRAM_BASE+EX_OFF; m[0]='X'; m[1]='P'; m[2]=1; m[3]=exP; m[4]=exM; m[5]=exTk; m[6]=exCnt; m[7]=exDay; m[8]=exSum(m); }
static void exClear(void){ exP=exM=exTk=exCnt=0; exDay=255; }
static int exLoadFrom(volatile const u8*m){   // 1 = a sound block
    if(m[0]!='X'||m[1]!='P'||m[2]!=1||m[8]!=exSum(m)||m[3]>XP_N) return 0;
    exP=m[3]; exM=m[4]; exTk=m[5]; exCnt=m[6]; exDay=m[7];
    if(exP&&xpHave(exP-1)&&(exM>=xPk[exP-1].n||exSoon(exP-1,exM))) exClear();   // (a mission of a pack not in the ROM is kept for when it is)
    return 1;
}
static void exLoad(void){ exClear(); if(!exLoadFrom(SRAM_BASE+EX_OFF)) exClear(); }
static int exDoneBit(int b){
    volatile u8*m=SRAM_BASE+EXD_OFF; if(m[0]!='X'||m[1]!='D') return 0;
    u8 x=0x3C; for(int i=0;i<8;i++) x^=m[2+i]; if(m[10]!=x) return 0;
    return (m[2+(b>>3)]>>(b&7))&1;
}
static void exDoneSet(int b){
    volatile u8*m=SRAM_BASE+EXD_OFF; u8 v[8], x=0x3C; int ok=m[0]=='X'&&m[1]=='D';
    for(int i=0;i<8;i++){ v[i]=ok?m[2+i]:0; x^=v[i]; }
    if(ok&&m[10]!=x) for(int i=0;i<8;i++) v[i]=0;   // (a damaged block starts again)
    v[b>>3]|=(u8)(1<<(b&7)); x=0x3C; for(int i=0;i<8;i++) x^=v[i];
    m[0]='X'; m[1]='D'; for(int i=0;i<8;i++) m[2+i]=v[i]; m[10]=x;
}
static int bmDoneBits(void){ volatile u8*m=SRAM_BASE+BM_OFF; if(m[0]!='N'||m[3]!=(u8)(0x4D^m[1]^m[2])) return 0; return m[1]|(m[2]<<8); }
static void bmDoneSet(int b){ int v=bmDoneBits()|(1<<b); volatile u8*m=SRAM_BASE+BM_OFF; m[0]='N'; m[1]=(u8)v; m[2]=(u8)(v>>8); m[3]=(u8)(0x4D^m[1]^m[2]); }
static int exDone(int p,int m){ if(p==XP_BASE) return (bmDoneBits()>>m)&1; if(p==XP_KING) return kdGet(m); return exDoneBit(xpBase[p]+m); }   // (EP6: its own block; the old placeholder missions' shared bits 60..63 no longer count: the missions are different now)
static int exPackDone(int p){   // validate each saved ledger once, then count its bits locally; no pointers into absent pack slots
    if(p<0||p>=XP_N) return 0;
    int n=0;
    if(p==XP_BASE||p==XP_KING){ unsigned bits=(unsigned)(p==XP_BASE?bmDoneBits():kdBitsOf(SRAM_BASE+KD_OFF));
        for(int i=0;i<xPk[p].n;i++) n+=(bits>>i)&1; return n; }
    volatile const u8*m=SRAM_BASE+EXD_OFF; if(m[0]!='X'||m[1]!='D') return 0;
    u8 bits[8], sum=0x3C; for(int i=0;i<8;i++){ bits[i]=m[2+i]; sum^=bits[i]; } if(m[10]!=sum) return 0;
    for(int i=0;i<xPk[p].n;i++){ int b=xpBase[p]+i; n+=(bits[b>>3]>>(b&7))&1; } return n;
}
static int exSongBit(int p){
    switch(p){ case XP_ZOMB:return UL_BOREZIES; case XP_GOTCHI:return UL_GOTCHI;
    case XP_KING:return UL_KING; case XP_EPI:return UL_EPILOGUE; default:return 0; }
}
static int exSongEarned(void){   // xPk counts and the validated done ledgers stay in the base ROM; pack mission tables need not be installed
    int bits=0;
    for(int p=0;p<XP_N;p++){ int bit=exSongBit(p); if(bit&&exPackDone(p)==xPk[p].n) bits|=bit; }
    return bits;
}
static int exPackPlay(int p){ int n=0; for(int i=0;i<xPk[p].n;i++) n+=!exSoon(p,i); return n; }
static int exOpen(int p,int m){   // can mission m be played: not a placeholder, and the playable one before it is done
    if(exSoon(p,m)) return 0; if(sUnlock) return 1;
    for(int i=m-1;i>=0;i--) if(!exSoon(p,i)) return exDone(p,i);
    return 1;
}
static int exNext(int p,int m){ for(int i=m+1;i<xPk[p].n;i++) if(!exSoon(p,i)) return i; return -1; }
// ---- the HOSTILE VISITORS: Borezies, soldiers and challengers (house.h twTick calls exHArrive and exHStay) ----
// KINDS   1 a BOREZIE (shambles, bites FUN, cured by fun)   2 an ENEMY SOLDIER   3 a CHALLENGER (the last two: fists, fight.h fgCounter)
//         4 a FIDGETY BOREZIE (a sprinter: quick, frail)    5 a HEAVY BOREZIE (a brute: slow, soaks blows, needs two cheer-ups)
//         6 PATIENT ZERO (the boss: soaks nearly everything, needs four cheer-ups, bites hard)   (4 to 6 come in the last missions and in HORDE MODE, horde.h)
// A BOREZIE'S BITE IS A MOVE, NOT A DICE ROLL: it stops at the edge of your reach, faces you, groans (the wind-up, 16 steps: that is your cue), then bites.
//   Hold L facing it and the bite is BLOCKED (a quarter of the fun lost); raise the guard just as the groan starts and it is PARRIED (it reels, your next
//   blow lands half as hard again). A punch during the wind-up staggers it and starts the wind-up again. After any bite you cannot be bitten for 45 steps
//   (exIF), so two Borezies never chain you into a stun-lock. They shuffle in at their own pace, never onto a tile a crowd mate stands on, and close in
//   to the edge of the tile you stand next to, so a jab always reaches the one that can bite you.
// A KNOCK-OUT DAZES A BOREZIE (it sees stars for about two seconds) instead of getting up at once: a dazed one is cured by any cheerful social, and a
//   dazed one cannot be hit. So the way to play it is punch, punch, joke.
enum { XH_NONE, XH_BORE, XH_SOLD, XH_CHAL, XH_SPRINT, XH_BRUTE, XH_BOSS, XH_SCREAM, XH_BLOAT, XH_N };   // (XH_SCREAM: a SCREAMER calls more of them; XH_BLOAT: a BLOATER bursts when it goes down)
static inline int exBz(int kind){ return kind==XH_BORE||kind>=XH_SPRINT; }   // a member of the Borezie family
static const u8  exHSpd[XH_N]={0,50,100,100,110,50,60,80,40};        // pace: percent of a walking step each tick
static const u8  exHStg[XH_N]={0,24,24,24,18,12,6,16,22};            // steps it reels from a blow
static const u8  exHCdT[XH_N]={0,70,85,75,45,95,60,80,100};           // steps between its attacks
static const u16 exHArmT[XH_N]={0,170,100,100,220,70,25,150,55};      // percent of a blow that lands on it (a Borezie is soft: four blows; a sprinter is frail; the heavy ones soak)
static const u8  exHBite[XH_N]={0,10,0,0,6,16,22,4,12};             // fun a bite takes
static const u8  exHNeed[XH_N]={0,1,1,1,1,2,4,2,3};
static const u8  exHInf[XH_N]={0,6,0,0,4,10,15,5,9};   // HORDE MODE: how much of INFECTION (out of 100) a bite adds
static u8 exHScr[TW_N];   // interruptible SCREAMER / GENERAL support wind-up; no new visitor state
static int hzInfect(int kind); static void hzBiteTaken(void); static void hzInfCure(void); static int hzSquadN(void);   // horde.h                // cheer-ups it takes to cure it
#define EX_BITE 300    // how far (1/256 tiles) a Borezie can bite from; a jab reaches 304 (fight.h fgReach)
#define EX_CLOSE 150   // how close it comes (straight at you, inside its own tile) once its path has brought it next to you
#define XH_ALLY 9   // (only ever an exHPend value or a tint: a recruit of your squad instead of an enemy)
static u8 exAlly[TW_N], exAKills[TW_N], exAHit[TW_N];   // ally flag, rank progress; exAHit is an ally's swing timer or a foe's cached attack delay
static u8 hzOrder, hzHoldX, hzHoldY, hzStrike, hzReserves; static u16 hzFallen, hzRecruitT, hzReq; static char hzFallenNm[6][12];   // the squad's order (0 FOLLOW ME, 1 HOLD HERE, 2 CHARGE) and where HOLD was given; the air strike is armed; recruits left (255 endless); soldiers lost; the next recruit; requisition points; the first six lost
static const char* const exARankNm[4]={"PVT","CPL","SGT","LT"};
static int exARank(int kills){ return kills>=12?3:kills>=7?2:kills>=3?1:0; }
static u8 exHVar[TW_N];   // FRONT LINE: which kind of soldier it is (XH_BORE a private, XH_SPRINT a scout, XH_BRUTE a sergeant, XH_BOSS the general)
static u8 exHAcc[TW_N], exHR[TW_N], exHW[TW_N], exHDz[TW_N], exHDie[TW_N], exHN[TW_N], exHTx[TW_N], exHTy[TW_N], exIF, exHArr, exHPend[TW_N];   // pace counter, replan timer, wind-up, daze, going (steps), cheer-ups still needed, where the path leads, bite immunity, arrivals this mission, the kind the horde asked for
static u16 exHPc[TW_N], exHAr[TW_N];   // its pace (percent) and the percent of a blow that lands on it
static int exHCap(void){   // how many hostile visitors may be on the lot at once
    if(hzOn) return hzCap();
    const XMs*x=exMs(); if(x&&x->sc==XS_ZOMB&&exP==XP_ZOMB+1){ static const u8 c[5]={1,2,2,3,4}; return c[exM<5?exM:4]; }
    return 2;
}
static int exHFull(void){ int n=0; for(int k=0;k<TW_N;k++) if(exHT[k]&&twOn[k]&&!exHDie[k]&&!exAlly[k]) n++; return n>=exHCap(); }
static int exHFullFor(int k){ if(hzOn&&!exHPend[k]) return 1; return exHPend[k]==XH_ALLY?0:exHFull(); }   // (a recruit is never kept waiting by the enemy's crowd limit)
static int exAllyM(int m){ int k=HH_MAX-1-m; return k>=0&&k<TW_N&&exAlly[k]; }
static int exHTaken(int uid){ int k=uid-GU0; if(k<0||k>=TW_N||!exHT[k]) return 100; return exHAr[k]; }
static int exHKind(void){ if(hzOn) return hzWar?XH_SOLD:1; const XMs*x=exMs(); int sc=x?x->sc:0; return sc==XS_ZOMB?1:sc==XS_WAR?2:sc==XS_ARENA?3:exSpar?3:0; }   // what the next visitor is (0: a normal neighbour)
static int exHMode(void){ return exHKind()!=0; }
static void exPalBad(int v){ for(int b=0;b<16;b++) if(hhPkey[b]==v) hhPkey[b]=-1; }   // the bank holding that palette loads again next frame
static void exTint(int k,int kind){   // a Borezie goes grey-green, a sprinter sickly yellow, a brute bruised red, PATIENT ZERO ghost pale, a soldier khaki (a challenger keeps their own colours)
    int v=TW_V(k); u16*p=hhPal[v]; for(int c=0;c<16;c++) exHPal[k][c]=p[c];
    if(kind==3) return;
    for(int c=1;c<16;c++){ int r=p[c]&31, g=(p[c]>>5)&31, b=(p[c]>>10)&31, l=(r*5+g*9+b*2)>>4;
        switch(kind){
        case XH_BORE:   r=l*4/5+2; g=l*9/10+5; b=l*3/5+2; break;
        case XH_SPRINT: r=l*4/5+4; g=l*5/6+4; b=l/3; break;
        case XH_BRUTE:  r=l+5; g=l*2/5; b=l/3+2; break;
        case XH_BOSS:   r=l*3/4+5; g=l*5/6+6; b=l+6; break;
        case XH_ALLY:   r=l/2+1; g=l*3/4+4; b=l+8; break;   // YOUR squad: blue
        case XH_SCREAM: r=l*3/4+5; g=l/3; b=l+5; break;     // a screamer: bruise purple
        case XH_BLOAT:  r=l+3; g=l+6; b=l/4; break;         // a bloater: swollen and sickly yellow
        default:        r=(r+l+14)/3; g=(g+l+12)/3; b=(b+l)/4; }
        p[c]=RGB(r>31?31:r,g>31?31:g,b>31?31:b); }
    exPalBad(v);
}
static void exRestorePal(int k){ int v=TW_V(k); for(int c=0;c<16;c++) hhPal[v][c]=exHPal[k][c]; exPalBad(v); }   // its own colours back (it stays a hostile visitor a moment: cured, going)
static void exUntint(int k){ if(!exHT[k]) return; exRestorePal(k); exHT[k]=0; }
static void exHClearAll(void){
    for(int k=0;k<TW_N;k++){ exUntint(k); exHDie[k]=exHDz[k]=0; exAlly[k]=0; exAKills[k]=0; }
    exSpar=0; exHArr=0; exIF=0;
    if(!hzOn&&twLim>2){ twLim=2; for(int k=2;k<TW_N;k++){ twHas[k]=0; twOn[k]=0; } }   // (the extra places the crowd used: back to the neighbours' two)
}
static void exGroan(int uid){ sfxNStp=(u32)SFX_STEP*62u/100u; voxPan(uid,&sfxNGL,&sfxNGR); sfxNSet=1; sfxPlay(VS(V_death_of_hunger)); if(!sSnd) sfxNSet=0; }   // a Borezie's BOOORE: the hunger groan, slow and low
static void exHGone(int k){   // it is over for this one: it leaves the lot at once and its place is free for the next
    exAlly[k]=0; exAKills[k]=0; exAHit[k]=0;
    HhSim*s=&hhM[TW_V(k)]; exUntint(k); exHDie[k]=exHDz[k]=0; s->act=HA_IDLE; s->t=0; s->hp=HP_MAX; s->pn=s->pi=0; s->bubT=0; twOn[k]=0; twWait[k]=30000; liveInvalidate();
}
static int exMKind(void){   // the mission's mix: Borezies, with sprinters, brutes and PATIENT ZERO coming in as the missions go
    if(exP!=XP_ZOMB+1) return XH_BORE;
    int r=rnd8(), m=exM; if(exHArr<255) exHArr++;
    if(m==4&&exHArr==3) return XH_BOSS;
    if(m>=3&&r<100) return XH_SPRINT; if(m>=1&&m!=3&&r<70) return XH_SPRINT; if(m>=2&&r>=210) return XH_BRUTE; if(m>=1&&r>=170&&r<190) return XH_BLOAT;
    return XH_BORE;
}
static int hzScreamCall(void);   // horde.h: one more to the wave, if the wave can take it
static void exBurst(int k){   // a BLOATER goes down: it bursts. Anyone close is bored stiff for a moment
    if(exHT[k]!=XH_BLOAT) return; HhSim*b=&hhM[TW_V(k)]; s32 dx=b->fx-lfx, dy=b->fy-lfy;
    if((int)((dx*dx+dy*dy)>>8)<(480*480>>8)){
        int before=moodFun; moodFun=moodClamp(moodFun-14*MOOD_ONE); if(moodFun<before) hzBiteTaken();
        lstun=20; lnote="THE BLOATER BURSTS  YOU ARE SO BORED"; lnoteT=90; sfxPlay(SFX_GASP);
        if(hzOn&&!hzWar&&moodFun<=0){ hzFunOut(); if(!hzOn) return; }
    }
    for(int j=0;j<TW_N;j++){ if(!exAlly[j]||!twOn[j]) continue; HhSim*a=&hhM[TW_V(j)]; s32 ax=b->fx-a->fx, ay=b->fy-a->fy; if((int)((ax*ax+ay*ay)>>8)<(480*480>>8)&&a->hp>25) a->hp=(u8)(a->hp-20); }
}
static void exHStats(int k,int kind){
    int speed=hzSpeedPct(), pc=exHSpd[kind]*speed/100, ar=exHArmT[kind]*100/hzToughPct();
    exHPc[k]=(u16)(pc>250?250:pc<20?20:pc); exHAr[k]=(u16)(ar<4?4:ar>400?400:ar); exHN[k]=exHNeed[kind];
    // Wave, mutators and perks stay fixed for this foe. Reuse its otherwise
    // unused ally-timer byte instead of dividing again each attack step.
    int lim=exHCdT[kind]; if(hzOn) lim=lim*100/(speed<60?60:speed);
    if(hzOn&&hzWar){ int v=exHVar[k]; lim=v==XH_SPRINT?lim*65/100:v==XH_BRUTE?lim*115/100:v==XH_BOSS?lim*80/100:lim; }
    exAHit[k]=(u8)(exAlly[k]?0:lim);
}
static void exHWarStats(int k){   // FRONT LINE: the soldier's rank sets its pace and how much a blow does to it
    int v=exHVar[k], pc=exHPc[k], ar=exHAr[k];
    if(v==XH_SPRINT){ pc=pc*150/100; ar=ar*140/100; } else if(v==XH_BRUTE){ pc=pc*80/100; ar=ar*45/100; } else if(v==XH_BOSS){ pc=pc*90/100; ar=ar*18/100; }
    exHPc[k]=(u16)(pc>250?250:pc<20?20:pc); exHAr[k]=(u16)(ar<4?4:ar>400?400:ar);
}
static void exHMake(int k,int kind){   // visitor k turns hostile
    HhSim*s=&hhM[TW_V(k)]; exTint(k,exAlly[k]?XH_ALLY:kind); exHT[k]=(u8)kind; exHA[k]=0; exHS[k]=0; exHHp[k]=s->hp=HP_MAX; exHStats(k,kind); if(exAlly[k]){ exHPc[k]=115; exHAr[k]=80; } else if(hzOn&&hzWar){ exHWarStats(k); if(hzStrike){ s->hp=HP_MAX/2; exHHp[k]=s->hp; } } exHAcc[k]=0; exHR[k]=0; exHW[k]=0; exHDz[k]=0; exHDie[k]=0; exHTx[k]=exHTy[k]=0;
    char*e=exB; int say=!hzOn||kind==XH_BOSS;   // (HORDE MODE keeps the top bar for the wave: only a boss gets a note)
    if(hzOn&&exAlly[k]){ if(hzWar){ e=simCat(e,"RECRUIT  "); e=simCat(e,s->name); simCat(e,"  REPORTS FOR DUTY"); } else { e=simCat(e,"SURVIVOR  "); e=simCat(e,s->name); simCat(e,"  JOINS THE FIGHT"); } lnote=exB; lnoteT=90; return; }
    if(exBz(kind)){ e=simCat(e,kind==XH_BOSS?"PATIENT ZERO  ":kind==XH_SPRINT?"A FIDGETY BOREZIE  ":kind==XH_BRUTE?"A HEAVY BOREZIE  ":kind==XH_SCREAM?"A SCREAMER  ":kind==XH_BLOAT?"A BLOATER  ":"A BOREZIE SHAMBLES IN  "); simCat(e,s->name); if(say||!sSnd) exGroan(s->uid); if(kind==XH_SCREAM||kind==XH_BLOAT){ lnote=exB; lnoteT=110; } }
    else if(kind==2){ e=simCat(e,hzOn&&hzWar&&exHVar[k]==XH_BOSS?"THE GENERAL  ":"ENEMY SOLDIER  "); simCat(e,s->name); voxSay(s->uid,V_lets_fight); if(hzOn&&hzWar&&exHVar[k]==XH_BOSS){ lnote=exB; lnoteT=150; } }
    else { e=simCat(e,s->name); simCat(e," WANTS A FIGHT"); voxSay(s->uid,V_lets_fight); exSpar=0; }
    if(say){ lnote=exB; lnoteT=150; }
}
static void exHArrive(int k){   // twTick: visitor k starts walking in
    int kind=exHKind(); if(!kind) return;
    if(hzOn){ kind=exHPend[k]?exHPend[k]:XH_BORE; exHPend[k]=0; exAlly[k]=0; exHScr[k]=0;
        if(kind==XH_ALLY){ exAlly[k]=1; exHVar[k]=0; kind=XH_SOLD; } else if(hzWar){ exHVar[k]=(u8)kind; kind=XH_SOLD; } } else if(kind==XH_BORE) kind=exMKind();
    exHMake(k,kind);
}
static void exFaceTo(HhSim*s,s32 tx,s32 ty){ s32 dx=tx-s->fx, dy=ty-s->fy; s->hd=(u8)((dx<0?-dx:dx)>(dy<0?-dy:dy)?(dx>0?0:8):(dy>0?4:12)); }   // face a point
static void exFace(HhSim*s){ s32 dx=lfx-s->fx, dy=lfy-s->fy; s->hd=(u8)((dx<0?-dx:dx)>(dy<0?-dy:dy)?(dx>0?0:8):(dy>0?4:12)); }
static int exHOcc(int k,int tx,int ty){ for(int j=0;j<TW_N;j++){ if(j==k||!twHas[j]||!twOn[j]) continue; const HhSim*o=&hhM[TW_V(j)]; if((int)(o->fx>>8)==tx&&(int)(o->fy>>8)==ty) return 1; } return 0; }   // a crowd mate stands on that tile
static void exHMove(int k,HhSim*s){   // one tick of walking at the Sim's own pace along its path, never onto a tile a crowd mate stands on
    exHAcc[k]=(u8)(exHAcc[k]+exHPc[k]>250?250:exHAcc[k]+exHPc[k]);
    while(exHAcc[k]>=100&&s->pi<s->pn){
        if(!s->gok){ int d=s->path[s->pi], nx=(int)(s->fx>>8)+hhDx[d], ny=(int)(s->fy>>8)+hhDy[d];
            if(exHOcc(k,nx,ny)){ exHAcc[k]=0; if(++exHW[k]>12){ exHW[k]=0; s->pn=s->pi=0; exHR[k]=30; } return; } }   // (blocked by a crowd mate: wait a moment, then find another way)
        exHAcc[k]-=100; s->act=HA_WALK; hhStepAlong(s); }
}
static int exHNudge(int k,HhSim*s,s32 dx,s32 dy){   // straight at you, inside its own tile, until it stands close enough to bite (and be hit). 1 = it moved
    int adx=dx<0?-dx:dx, ady=dy<0?-dy:dy, m=adx>ady?adx:ady; if(m<EX_CLOSE) return 0;
    int amt=6+exHPc[k]/24, sx=(int)(-dx*amt/m), sy=(int)(-dy*amt/m); s32 nx=s->fx+sx, ny=s->fy+sy;
    if((nx>>8)!=(s->fx>>8)||(ny>>8)!=(s->fy>>8)) return 0;
    for(int j=0;j<TW_N;j++){ if(j==k||!twHas[j]||!twOn[j]) continue; const HhSim*o=&hhM[TW_V(j)]; s32 ox=o->fx-nx, oy=o->fy-ny; if(ox*ox+oy*oy<110*110) return 0; }   // (not on top of another)
    s->fx=nx; s->fy=ny; s->act=HA_WALK; return 1;
}
// A normal visitor path stops at any adjacent tile, even across a thin wall.
// Combat uses this bounded fallback only when already close but obstructed.
// It borrows the household BFS scratch; the caller still spends the one-plan
// budget. Goal centres must be in reach and visible from the actual target.
static int exHDetour(HhSim*s,s32 tx,s32 ty){
    int sx=(int)(s->fx>>8), sy=(int)(s->fy>>8);
    if(!hhWalk(sx,sy)){ if(!hhOut(s)) return 0; sx=(int)(s->fx>>8); sy=(int)(s->fy>>8); }
    for(int i=0;i<MW*MH;i++) hhDist[i]=0xFFFF;
    __builtin_memset(hhWm,0,sizeof hhWm);
    int qh=0,qt=0,goal=-1,start=sy*MW+sx,target=(int)(ty>>8)*MW+(int)(tx>>8);
    hhDist[start]=0; hhQ[qt++]=(u16)start;
    while(qh<qt){
        int p=hhQ[qh++],y=(p*1639)>>16,x=p-y*MW;
        s32 fx=p==start?s->fx:x*256+128,fy=p==start?s->fy:y*256+128,dx=fx-tx,dy=fy-ty;
        if(dx*dx+dy*dy<=EX_BITE*EX_BITE&&wallClear(fx,fy,tx,ty)){ goal=p; break; }
        if(hhDist[p]>=HH_PATH) continue;
        for(int d=0;d<4;d++){ int nx=x+hhDx[d],ny=y+hhDy[d],np=ny*MW+nx;
            if(np!=target&&hhWalkM(nx,ny)&&hhDist[np]==0xFFFF){ hhDist[np]=(u16)(hhDist[p]+1); hhQ[qt++]=(u16)np; }
        }
    }
    if(goal<0){ s->pn=s->pi=0; s->gok=0; return 0; }
    int n=hhDist[goal],p=goal; s->pn=(u8)n; s->pi=0; s->gok=0;
    for(int k=n-1;k>=0;k--){ int y=(p*1639)>>16,x=p-y*MW;
        for(int d=0;d<4;d++){ int px=x-hhDx[d],py=y-hhDy[d],pp=py*MW+px;
            if(px>=0&&py>=0&&px<MW&&py<MH&&hhDist[pp]==hhDist[p]-1){ s->path[k]=(u8)d; p=pp; break; }
        }
    }
    return n+1;
}
// Support enemies telegraph for forty steps. A landed hit cancels the whole
// wind-up. They need a visible target within five tiles; a general never
// heals itself, resurrects a casualty or affects your blue squad.
static void exHSupport(int k,HhSim*s,int kind,s32 tx,s32 ty,int d2){
    int general=hzWar&&kind==XH_SOLD&&exHVar[k]==XH_BOSS;
    if(!hzOn||(!general&&(hzWar||kind!=XH_SCREAM))) return;
    if(d2>(1280*1280>>8)||!wallClear(s->fx,s->fy,tx,ty)){ exHScr[k]=0; return; }
    if(++exHScr[k]==160){
        hhSay(s->uid,IC_SAD,general?"RALLY!":"BOOOORE"); if(!general) exGroan(s->uid);
        lnote=general?"THE GENERAL RALLIES  INTERRUPT!":"THE SCREAMER INHALES  INTERRUPT!"; lnoteT=70;
    }
    if(exHScr[k]<200) return; exHScr[k]=0;
    if(!general){ if(hzScreamCall()){ hhSay(s->uid,IC_SAD,"BOOOORE"); exGroan(s->uid); lnote="THE SCREAMER CALLS FOR MORE"; lnoteT=90; } return; }
    int healed=0;
    for(int j=0;j<TW_N;j++){
        if(j==k||exHT[j]!=XH_SOLD||exAlly[j]||!twOn[j]||exHDie[j]||exHDz[j]) continue;
        HhSim*o=&hhM[TW_V(j)]; if(o->hp>=HP_MAX||(o->act==HA_SOC&&o->t>=500)) continue;
        // Let an unprocessed hit cause its stagger / interrupted wind-up
        // before a rally can hide the HP drop from that actor's next turn.
        if(o->hp<exHHp[j]) continue;
        s32 dx=o->fx-s->fx,dy=o->fy-s->fy;
        if(dx*dx+dy*dy>1280*1280||!wallClear(s->fx,s->fy,o->fx,o->fy)) continue;
        o->hp=(u8)(o->hp>HP_MAX-10?HP_MAX:o->hp+10); hhSay(o->uid,IC_STAR,"RALLIED"); healed++;
    }
    if(healed){ lnote="THE GENERAL RALLIES WOUNDED SOLDIERS"; lnoteT=90; }
}
static void exPush(s32 fx,s32 fy,int amt){   // shove you away from (fx, fy): never into a wall or up a step
    s32 dx=lfx-fx, dy=lfy-fy; int ax=dx>50?1:dx<-50?-1:0, ay=dy>50?1:dy<-50?-1:0; if(!ax&&!ay) return;
    s32 nx=lfx+ax*amt, ny=lfy+ay*amt; int zp=(int)(lz>>8);
    if(moveH(nx,ny)<=zp+3&&wallClear(lfx,lfy,nx,ny)){ lfx=nx; lfy=ny; }
}
static void exBite(int k,HhSim*s){   // a Borezie gets to you: it is SO boring
    int kind=exHT[k], fun=exHBite[kind]*hzBiteMul()/100; if(fun<1) fun=1;
    if(exIF){ hhSay(s->uid,IC_SAD,"..."); return; }   // (it has just bitten, or someone has: it waits its turn)
    int bdx=(int)(s->fx-lfx), bdy=(int)(s->fy-lfy), fax, fay; wpAim(0,&fax,&fay);
    int blocking=fgG&&fgCd==0&&(bdx*fax+bdy*fay>=0);
    if(blocking&&fgGT<=FG_PARRY){ exHS[k]=60; exHA[k]=0; fgPar=50; exIF=25; sfxPlay(SFX_HIT); hhSay(s->uid,IC_BAIL,"WHOA"); lnote="PARRY"; lnoteT=50; specAdd(100); stQEvent(QE_PARRY,1); return; }
    if(blocking){ hzBiteTaken(); moodFun=moodClamp(moodFun-(fun/4>0?fun/4:1)*MOOD_ONE); if(hzOn&&moodFun<=0){ hzFunOut(); return; } exIF=25; sfxPlay(SFX_HIT); lnote="BLOCKED"; lnoteT=40; hhSay(s->uid,IC_SAD,"BOOORE"); return; }
    hzBiteTaken(); moodFun=moodClamp(moodFun-fun*MOOD_ONE); if(sSoc>4) sSoc-=4; lstun=10; lsp=0; lgrind=0; exIF=45; if(hzOn&&!hzWar&&hzInfect(kind)) return;
    exPush(s->fx,s->fy,kind==XH_BRUTE||kind==XH_BOSS?90:40);
    static const char* const moan[4]={"BOOORE","BRAAAINS ARE BORING","TELL ME ABOUT TAXES","LET ME SHOW YOU MY SPREADSHEET"};
    hhSay(s->uid,IC_SAD,"BOOORE"); exGroan(s->uid);
    if(moodFun<=0){ if(hzOn) hzFunOut(); else { lstun=150; lnote="BORED STIFF  YOU NEARLY TURNED"; lnoteT=150; moodEvent(M_SPOOK); } }
    else { lnote=moan[(rnd8()+k)&3]; lnoteT=80; }
}
// ---- FRONT LINE: THE SQUAD. Recruits come in at the gate (the visitor places), fight beside you on your orders, earn stripes and fall like cannon fodder ----
static void exAllyKill(int k,int j){   // a survivor sets up a needed cure; other knockouts count as kills and can earn a stripe
    HhSim*e=&hhM[TW_V(j)];
    if((exBz(exHT[j])||(hzWar&&exHT[j]==XH_SOLD))&&hzCureAssist()){
        if(hzWar&&e->hp>=HP_MAX/2) e->hp=HP_MAX/2-1;
        exHDz[j]=110; exHScr[j]=0; e->act=HA_SOC; e->t=600; exHHp[j]=e->hp; exHW[j]=exHA[j]=0;
        lnote=hzWar?"SQUAD SETS UP A SURRENDER":"SURVIVOR SETS UP A CURE"; lnoteT=110; if(!hzWar) exGroan(e->uid); return;
    }
    int wasOn=hzOn; exBurst(j); if(wasOn&&!hzOn) return; hzKillScore(exHT[j]!=XH_SOLD?exHT[j]:exHVar[j]?exHVar[j]:XH_BORE,0); exRestorePal(j); exHDie[j]=44; exHDz[j]=0; e->act=HA_SOC; e->t=600; voxSay(e->uid,V_lost_the_fight);
    int r0=exARank(exAKills[k]); if(exAKills[k]<250) exAKills[k]++; int r1=exARank(exAKills[k]);
    if(r1>r0){ HhSim*a=&hhM[TW_V(k)]; char*q=simCat(exB,exARankNm[r1]); *q++=' '; q=simCat(q,a->name); simCat(q,"  PROMOTED"); lnote=exB; lnoteT=110; sfxPlay(SFX_STICK); a->bub=IC_STAR; a->bubT=90; }
}
static void exAllyFall(int k){   // a recruit is down: it goes, its name goes on the BOOT HILL, and the next recruit is on the way
    HhSim*s=&hhM[TW_V(k)]; if(hzFallen<6){ int i=0; for(;i<11&&s->name[i];i++) hzFallenNm[hzFallen][i]=s->name[i]; hzFallenNm[hzFallen][i]=0; } if(hzFallen<60000) hzFallen++;
    char*e=simCat(exB,exARankNm[exARank(exAKills[k])]); *e++=' '; e=simCat(e,s->name); simCat(e,"  HAS FALLEN"); lnote=exB; lnoteT=130;
    s->bub=IC_SKULL; s->bubT=120; exHDie[k]=50; s->act=HA_SOC; s->t=60; exAKills[k]=0; sfxPlay(SFX_CRY);
    if(hzRecruitT<150) hzRecruitT=150;
}
static int exFoeAlly(int k,const HhSim*s,s32*tx,s32*ty){   // a soldier picks who to go for: the nearest of you and your squad. -1 = you, else the squad member's place
    s32 dx=s->fx-lfx, dy=s->fy-lfy; int best=-1, bd=(int)((dx*dx+dy*dy)>>8);
    for(int j=0;j<TW_N;j++){ if(!exAlly[j]||!twOn[j]||exHDie[j]) continue; const HhSim*a=&hhM[TW_V(j)]; if(a->act==HA_SOC&&a->t>=500) continue;
        s32 ax=s->fx-a->fx, ay=s->fy-a->fy; int d=(int)((ax*ax+ay*ay)>>8); if(d<bd){ bd=d; best=j; } }
    if(best>=0){ *tx=hhM[TW_V(best)].fx; *ty=hhM[TW_V(best)].fy; }
    return best;
}
static int exAllyStay(int k,int*planned){   // one recruit's turn: rest, or the nearest enemy that matters for its orders, else follow them
    int v=TW_V(k); HhSim*s=&hhM[v]; twWait[k]=600;
    if(s->bubT) s->bubT--;
    if(exHDie[k]){ if(--exHDie[k]==0) exHGone(k); return 1; }
    if(s->act==HA_SOC&&s->t>=500){ exAllyFall(k); return 1; }
    if(s->act==HA_SOC){ if(s->t>0) s->t--; else s->act=HA_IDLE; return 1; }
    if(s->hp<exHHp[k]) exHS[k]=14;   // a blow landed: it reels
    exHHp[k]=s->hp; if(s->hp<HP_MAX&&(lfr&127)==0) s->hp++;
    if(exHS[k]){ exHS[k]--; return 1; }
    if(curFl||ldead) return 1;
    int ord=hzOrder, tj=-1, bd=0x7FFFFFFF;
    for(int j=0;j<TW_N;j++){ if(j==k||!exHT[j]||exAlly[j]||exHDie[j]||!twOn[j]||exHDz[j]) continue;
        const HhSim*o=&hhM[TW_V(j)]; if(o->act==HA_SOC&&o->t>=500) continue;
        s32 dx=o->fx-s->fx, dy=o->fy-s->fy; int d=(int)((dx*dx+dy*dy)>>8);
        if(ord==0){ s32 ex=o->fx-lfx, ey=o->fy-lfy; if((int)((ex*ex+ey*ey)>>8)>6400&&d>2304) continue; }                                   // FOLLOW: what is near you, or near it
        else if(ord==1){ s32 hx=o->fx-(hzHoldX*256+128), hy=o->fy-(hzHoldY*256+128); if((int)((hx*hx+hy*hy)>>8)>6400&&d>1600) continue; }   // HOLD: what comes at the spot, or at it
        if(d<bd){ bd=d; tj=j; } }
    if(tj>=0){
        HhSim*o=&hhM[TW_V(tj)]; s32 dx=s->fx-o->fx, dy=s->fy-o->fy; int d2=bd;   // the target scan already measured this distance
        int blocked=d2<=(EX_BITE*EX_BITE>>8)&&!wallClear(s->fx,s->fy,o->fx,o->fy);
        if(d2>(EX_BITE*EX_BITE>>8)||blocked){   // walk at it, including around a nearby wall
            int ptx=(int)(o->fx>>8), pty=(int)(o->fy>>8), dtx=ptx-exHTx[k], dty=pty-exHTy[k], stale=!s->gok&&((dtx<0?-dtx:dtx)+(dty<0?-dty:dty)>=2);
            if(s->pi<s->pn&&!stale){ exHMove(k,s); return 1; }
            if(!blocked&&s->pi>=s->pn&&d2<(560*560>>8)&&exHNudge(k,s,dx,dy)) return 1;
            if(!*planned&&++exHR[k]>=(stale?4:12)){ exHR[k]=0; hhGX=ptx; hhGY=pty; exHTx[k]=(u8)ptx; exHTy[k]=(u8)pty; *planned=1; s->act=(blocked?exHDetour(s,o->fx,o->fy):hhPlan(s,1))>1?HA_WALK:HA_IDLE; }
            else if(s->pi<s->pn) exHMove(k,s); else s->act=HA_IDLE;
            return 1; }
        s->pn=s->pi=0; s->act=HA_IDLE; exFaceTo(s,o->fx,o->fy); exHR[k]=0; exHNudge(k,s,dx,dy);
        int rk=exARank(exAKills[k]);
        if(++exAHit[k]<46-4*rk) return 1; exAHit[k]=0;
        if(!wallClear(s->fx,s->fy,o->fx,o->fy)) return 1;
        fgMul=100+25*rk; fightHit(s->uid,o->uid); fgMul=0; sfxPlay(SFX_HIT);
        if(o->act==HA_SOC&&o->t>=500) exAllyKill(k,tj);
        return 1; }
    s32 gx=ord==1?hzHoldX*256+128:lfx, gy=ord==1?hzHoldY*256+128:lfy, dx=s->fx-gx, dy=s->fy-gy;   // nobody to fight: HOLD the spot, otherwise stay close to you
    if((int)((dx*dx+dy*dy)>>8)<=(ord==1?600:1200)){ s->act=HA_IDLE; s->pn=s->pi=0; return 1; }
    int ptx=(int)(gx>>8), pty=(int)(gy>>8), dtx=ptx-exHTx[k], dty=pty-exHTy[k];
    int stale=!s->gok&&((dtx<0?-dtx:dtx)+(dty<0?-dty:dty)>=2);
    if(s->pi<s->pn&&!stale){ exHMove(k,s); return 1; }
    if(!*planned&&++exHR[k]>=(stale?4:10)){ exHR[k]=0; hhGX=ptx; hhGY=pty; exHTx[k]=(u8)ptx; exHTy[k]=(u8)pty; *planned=1; s->act=hhPlan(s,1)>1?HA_WALK:HA_IDLE; } else s->act=HA_IDLE;
    return 1;
}
static int exHStay(int k,int*planned){   // a hostile visitor on the lot: chase you, then wind up and bite or swing. 0 = not hostile (the normal visit)
    if(!exHT[k]) return 0;
    if(exAlly[k]) return exAllyStay(k,planned);   // (one of your squad)
    int v=TW_V(k); HhSim*s=&hhM[v]; int kind=exHT[k];
    twWait[k]=600;   // (it does not go home while it is hostile)
    if(s->bubT) s->bubT--;
    if(exHDie[k]){ if(--exHDie[k]==0) exHGone(k); return 1; }   // going down for good, or waving goodbye cured
    if(exHDz[k]){   // DAZED: it sees stars; any cheerful social cures it now, and nothing can hit it
        if(--exHDz[k]){ s->act=HA_SOC; s->t=600; exHHp[k]=s->hp; return 1; }
        s->act=HA_IDLE; s->t=0; s->hp=70; exHHp[k]=70; exHS[k]=20; hhSay(s->uid,IC_SAD,hzWar&&kind==XH_SOLD?"BACK IN LINE":"BOOORE"); return 1; }
    if(s->act==HA_SOC){ if(s->t>0) s->t--; else s->act=HA_IDLE; return 1; }   // knocked down: it waits
    if(s->hp<exHHp[k]){ exHS[k]=exHStg[kind]; exHA[k]=0; exHW[k]=0; exHScr[k]=0; }   // a blow landed: it reels, and its wind-up starts again
    exHHp[k]=s->hp; if(!hzOn&&s->hp<HP_MAX&&(lfr&63)==0) s->hp++;
    if(exHS[k]){ exHS[k]--; return 1; }
    s32 tfx=lfx, tfy=lfy; int tal=-1; if(hzOn&&(hzWar||hzSquadN())) tal=exFoeAlly(k,s,&tfx,&tfy);   // (it may go for one of your squad, or a survivor, instead of you)
    if(curFl||(tal<0&&(ldead||prIn()||simAct))) return 1;   // (not while you are upstairs, down, inside or asleep)
    s32 dx=s->fx-tfx, dy=s->fy-tfy; int d2=(int)((dx*dx+dy*dy)>>8);
    exHSupport(k,s,kind,tfx,tfy,d2);
    int blocked=d2<=(EX_BITE*EX_BITE>>8)&&!wallClear(s->fx,s->fy,tfx,tfy);
    if(d2>(EX_BITE*EX_BITE>>8)||blocked){   // pursue, or take a visible route around a nearby wall
        int ptx=(int)(tfx>>8), pty=(int)(tfy>>8), dtx=ptx-exHTx[k], dty=pty-exHTy[k];
        int stale=!s->gok&&((dtx<0?-dtx:dtx)+(dty<0?-dty:dty)>=2);   // (you have moved on: the path leads to where you were)
        if(hzOn&&d2>(2300*2300>>8)){ exHMove(k,s); if(d2>(3300*3300>>8)) exHMove(k,s); }   // (HORDE MODE: from far away they come at double and triple pace, so a wave does not spend its first ten seconds walking in)
        if(s->pi<s->pn&&!stale){ exHMove(k,s); return 1; }
        if(!blocked&&s->pi>=s->pn&&d2<(560*560>>8)&&exHNudge(k,s,dx,dy)) return 1;
        if(!*planned&&++exHR[k]>=(stale?4:12)){ exHR[k]=0; hhGX=ptx; hhGY=pty; exHTx[k]=(u8)ptx; exHTy[k]=(u8)pty; *planned=1; s->act=(blocked?exHDetour(s,tfx,tfy):hhPlan(s,1))>1?HA_WALK:HA_IDLE; }
        else if(s->pi<s->pn) exHMove(k,s);
        else s->act=HA_IDLE;
        return 1; }
    s->pn=s->pi=0; s->act=HA_IDLE; exFaceTo(s,tfx,tfy); exHR[k]=0;
    exHNudge(k,s,dx,dy);   // (still closing in to the edge of its tile while it winds up)
    int lim=exAHit[k];   // exact delay computed at spawn; scouts swing quickly, sergeants slowly
    exHA[k]++;
    if(exBz(kind)&&exHA[k]==lim-16&&wallClear(s->fx,s->fy,tfx,tfy)){ hhSay(s->uid,IC_SAD,"BOOORE"); exGroan(s->uid); exHW[k]=1; }   // the wind-up: the groan is your cue
    if(exHA[k]<lim) return 1;
    exHA[k]=0; exHW[k]=0;
    if(!wallClear(s->fx,s->fy,tfx,tfy)) return 1;
    if(tal>=0){ fightHit(s->uid,hhM[TW_V(tal)].uid); sfxPlay(SFX_HIT); return 1; }   // (a swing or a bite at one of your squad)
    if(exBz(kind)){ exBite(k,s); return 1; }
    if(fgOk()){ if(!fgFoeT){ fgFoe=s->uid; fgFoeT=22; fgMode=300; } }   // it winds up (HIYAH at 14 steps: guard!) and swings (fight.h fgCounter)
    else socDo(s->uid,hhPUid,SC_SHOVE);   // (on a board, or too young for fists: a shove)
    return 1;
}
static int exCounts(void){ const XMs*x=exMs(); int sc=x?x->sc:0; return sc==XS_ZOMB?1:sc==XS_WAR?2:sc==XS_ARENA?3:sc==XS_RAMPS?4:sc==XS_GRANT?5:0; }   // what the mission's counter counts
static const char* const exCntNm[6]={"","BOREZIE CURED  ","SOLDIER DOWN  ","CHALLENGER BEATEN  ","TRICK LANDED  ","BOUGHT  "};
static const char* const exCntJn[6]={"","BOREZIES CURED  ","SOLDIERS DOWN  ","CHALLENGERS BEATEN  ","TRICKS LANDED  ","THINGS BOUGHT  "};
static void exCountUp(int kind){
    if(exCounts()!=kind) return;
    if(exCnt<250) exCnt++; exSave();
    const XMs*x=exMs(); int want=0; for(int i=0;i<exTkN(x);i++) if(x->t[i].k==QK_CNT&&(int)x->t[i].n>want) want=(int)x->t[i].n;
    char*e=simCat(exB,exCntNm[kind]); e=simCatN(e,exCnt);
    if(want){ e=simCat(e," OF "); simCatN(e,want); } lnote=exB; lnoteT=130;
}
static void exCure(int k){   // a Borezie laughs and comes back to life
    HhSim*s=&hhM[TW_V(k)]; int u=s->uid, kind=exHT[k];
    if(hhPUid>=0&&hhPUid<RU_N&&u<RU_N){ relD[u][hhPUid]=(signed char)clampR(relD[u][hhPUid]+15); relL[u][hhPUid]=(signed char)clampR(relL[u][hhPUid]+8); }
    hhSay(u,IC_STAR,"I FEEL ALIVE"); moodEvent(M_WANT); stQEvent(QE_ZCURE,1); if(kind==XH_BOSS) stQEvent(QE_ZERO,1); exCountUp(1); if(hzOn) hzInfCure();   // cheering a BLOATER up disarms it; only a knockout bursts
    if(hzOn){ hzKillScore(kind,1); exRestorePal(k); exHDz[k]=0; exHDie[k]=36; s->act=HA_SOC; s->t=600; }   // (HORDE MODE: its own colours, a wave goodbye, and it is gone)
    else { exUntint(k); twWait[k]=(short)(420+rnd8()); }
}
static void exSoc(int a,int b,int i,int ok){   // house.h socDo: a social happened (you did it: the packs' social tasks; to a Borezie: maybe a cure)
    if(a!=hhPUid) return;
    if(ok) stQEvent(QE_SOC,i);   // (a mean one always lands)
    if(!uGuest(b)) return; int k=b-GU0;
    if(hzOn&&hzWar&&k>=0&&k<TW_N&&exHT[k]==XH_SOLD&&!exAlly[k]&&!exHDie[k]&&hzCureRule()==0&&(i==SC_SORRY||i==SC_HUG||i==SC_HIGH5||i==SC_COMPL)){   // FRONT LINE: a beaten enemy soldier will lay down his arms for a kind word
        HhSim*sd=&hhM[TW_V(k)];
        if(sd->hp>=HP_MAX/2){ hhSay(b,IC_ANGRY,"NEVER"); lnote="NOT BEATEN YET  WEAR HIM DOWN FIRST"; lnoteT=90; return; }
        if(hhPUid>=0&&hhPUid<RU_N&&b<RU_N){ relD[b][hhPUid]=(signed char)clampR(relD[b][hhPUid]+15); relL[b][hhPUid]=(signed char)clampR(relL[b][hhPUid]+8); }
        hhSay(b,IC_STAR,"I SURRENDER"); moodEvent(M_WANT); hzKillScore(exHVar[k]?exHVar[k]:XH_BORE,1); exRestorePal(k); exHDz[k]=0; exHDie[k]=36; sd->act=HA_SOC; sd->t=600; return; }
    if(k<0||k>=TW_N||!exBz(exHT[k])||exHDie[k]) return;
    if(hzCureRule()==2){ if(i==SC_JOKE||i==SC_HIGH5||i==SC_HUG||i==SC_COMPL||i==SC_PASS){ hhSay(b,IC_SAD,"BOOORE"); lnote="THIS ONE ONLY RESPECTS FISTS"; lnoteT=80; } return; }   // (HORDE MODE: FISTS ONLY)
    if(i==SC_PASS){ int n=0; for(int j=0;j<TW_N;j++) if(exBz(exHT[j])&&!exHDie[j]&&exHT[j]!=XH_BOSS){ exCure(j); n++; }
        if(n>1){ lnote="PUFF PUFF PASS  THE WHOLE STREET MELLOWS OUT"; lnoteT=160; } else if(!n&&exHT[k]==XH_BOSS){ exHN[k]=exHN[k]>1?exHN[k]-1:1; lnote="PATIENT ZERO COUGHS  IT IS WORKING"; lnoteT=90; } return; }
    int dazed=exHDz[k]>0;
    if(i==SC_JOKE||i==SC_HIGH5||i==SC_HUG||i==SC_COMPL||i==SC_TRICK||(i==SC_TALK&&(dazed||(rnd8()&1)))){
        if(exHN[k]>1&&!(dazed&&exHN[k]==2)){ exHN[k]=(u8)(exHN[k]-(dazed?2:1)); if(exHN[k]<1) exHN[k]=1; hhSay(b,IC_STAR,"HA"); lnote="IT IS WEAKENING  AGAIN"; lnoteT=70; return; }
        exCure(k); return; }
    if(socT[i].fl&SA_MEAN){ hhSay(b,IC_SAD,"BOOORE"); lnote="IT DOES NOT EVEN NOTICE  TRY FUN"; lnoteT=90; }
}
static void exKO(int uid){   // house.h fightHit: you knocked someone out
    stQEvent(QE_KO,1);
    if(!uGuest(uid)) return; int k=uid-GU0; if(k<0||k>=TW_N||!exHT[k]||exHDie[k]) return;
    if(hzOn&&exAlly[k]){ exAllyFall(k); return; }   // your recruit belongs on the loss tally, never in enemy kills or mission counts
    HhSim*s=&hhM[TW_V(k)]; int kind=exHT[k];
    if(exBz(kind)){
        if(hzOn&&hzCureRule()!=1){ exBurst(k); if(!hzOn) return; hzKillScore(kind,0); exHDie[k]=44; exHDz[k]=0; voxSay(uid,V_lost_the_fight); return; }   // (HORDE MODE: a knock-out is a kill)
        exHDz[k]=hzOn?110:150; exHScr[k]=0; s->act=HA_SOC; s->t=600; exHHp[k]=s->hp; exHW[k]=0; exHA[k]=0;
        lnote="IT SEES STARS  QUICK  CHEER IT UP"; lnoteT=110; exGroan(uid); return; }   // DAZED (the missions): fists and fun work together
    if(hzOn&&hzWar){ hzKillScore(exHVar[k]?exHVar[k]:XH_BORE,0); exRestorePal(k); exHDie[k]=44; exHDz[k]=0; s->act=HA_SOC; s->t=600; voxSay(uid,V_lost_the_fight); return; }   // (FRONT LINE: a knock-out is a kill)
    exUntint(k); twWait[k]=200;   // beaten: it lies there a while, then limps home
    voxSay(uid,V_lost_the_fight);
    if(kind==3){ simMoneyAdd(50); }   // the purse
    exCountUp(kind);
}
static void exSparCall(void){   // the DOJO's CALL OUT A CHALLENGER: a visitor here takes you on now, or the next one to come does
    for(int k=0;k<TW_N;k++) if(twHas[k]&&twOn[k]==2&&!exHT[k]&&TW_V(k)>=hhN){ exHMake(k,3); return; }
    exSpar=1; for(int k=0;k<TW_N;k++) if(twHas[k]&&!twOn[k]&&twWait[k]>60) twWait[k]=60;
    lnote="YOU CALL OUT THE ROOM  SOMEONE WILL ANSWER"; lnoteT=120;
}
// ---- the mission's tasks ----
static int exPetBest(int what){ int b=0; for(int i=0;i<petN;i++){ const Pet*p=&petM[i]; int v=what==0?p->love:what==1?p->potty:0; if(what==2){ for(int q=0;q<PET_TRK;q++) v+=(p->tricks>>q)&1; } if(v>b) b=v; } return b; }
static int exVal(const XT*t){   // the number a task counts (-1: it has none to show)
    int me=hhPUid;
    switch(t->k){
    case QK_CNT: return exCnt;
    case QK_DAYS: return exDays();
    case QK_FRIENDS: { int n=0; for(int u=0;u<HU_N;u++) if(u!=me&&(relF[me][u]&RF_FRIEND)) n++; return n; }
    case QK_MONEY: return stbEarned();   // (earned since the mission began: story.h stbGet)
    case QK_PETS: return petN;
    case QK_PLOVE: return exPetBest(0);
    case QK_POTTY: return exPetBest(1);
    case QK_PTRICKS: return exPetBest(2);
    case QK_SECURE: return secCount('n')+secCount('j');
    case QK_BFW: return bfWins;
    case QK_HOUSE: return hhN+1;
    case QK_LSKILL: return skLvl(t->a);
    case QK_SKATE: return skillLvl;
    case QK_JOB: return jobLvl;
    case QK_TRICKS: return (int)simTricks;
    case QK_WANTS: return simDone;
    }
    if(exkIs(t->k)) return exkVal(t->k,t->a,exKv);   // (the last numbers the realm gave: shown in the list; only exKingTick ticks these)
    return -1;
}
static int exEvKind(int k){ return k==QK_EV||k==QK_DO||k==QK_SOC||k==QK_PETDO||k==QK_GDO; }   // ticked by an event, never by a state
static int exTkNow(const XT*t){   // is a task's state met right now?
    switch(t->k){
    case QK_AT: return trvHere(t->a);
    case QK_HOME: return !nbOk||nbT.cur==nbT.home;
    case QK_GUEST:
        if(exTk&0x80) return 1;   // a visit recorded by an older save
        if(nbOk&&nbT.cur!=nbT.home) return 0;
        for(int k=0;k<TW_N;k++) if(!exHT[k]&&guestHere(GU0+k)) return 1;
        return 0;
    case QK_STAGE: return stage>=(int)t->n;
    case QK_HAPPY: return moodState()>=MS_HAPPY;
    case QK_BFCHAMP: return bfChamp!=0;
    case QK_GOTCHI: return goStage>=t->n;
    case QK_ROOM: return sRoom>=80;
    case QK_FREE: return !prDays&&!prIn();
    }
    if(exkIs(t->k)) return 0;   // (ticked in the realm, by exKingTick)
    { int v=exVal(t); return v>=0&&v>=(int)t->n; }
}
static void exTkDone(int i,const XMs*x){ exTk|=(u8)(1<<i); exSave(); char*e=simCat(exB,"DONE  "); simCat(e,x->t[i].nm); lnote=exB; lnoteT=150; sfxPlay(SFX_STICK); }
static void exQEvent(int ev,int v){   // story.h stQEvent passes every life event and story event on
    const XMs*x=exMs(); if(!x) return; int n=exTkN(x);
    for(int i=0;i<n;i++){ const XT*t=&x->t[i]; if((exTk>>i)&1) continue;
        int hit=(t->k==QK_EV&&t->a==ev&&v>=(int)t->n)||(t->k==QK_DO&&ev==QE_VACT&&v==t->a)||(t->k==QK_SOC&&ev==QE_SOC&&v==t->a)
              ||(t->k==QK_PETDO&&ev==QE_PET&&v==t->a)||(t->k==QK_GDO&&ev==QE_GOTCHI&&v==t->a);
        if(hit) exTkDone(i,x); }
    if(ev==SE_TRICK&&x->sc==XS_RAMPS) exCountUp(4); if(ev==QE_BOUGHT&&x->sc==XS_GRANT) exCountUp(5);   // the base game's counters
}
static void exTkText(const XT*t,int ok,char*b){   // "+ CURE 3 BOREZIES" / "- CURE 3 BOREZIES  1/3"
    char*e=slCat(b,ok?"+ ":"- "); e=slCat(e,t->nm);
    if(ok||exEvKind(t->k)||t->k==QK_LSKILL||t->k==QK_STAGE||t->n<2||t->n>9999) return;
    int v=exVal(t); if(v<0) return;
    if(v>(int)t->n) v=(int)t->n; e=slCat(e,"  "); e=slNum(e,v); e=slCat(e,"/"); slNum(e,(int)t->n);
}
static int exKingTick(const KSim*S){   // KINGDOM MODE, about once a second: tick the open mission's realm tasks. Returns 0, or 1 + the task that just came true (exB says so). The life game completes the mission (exTick).
    if(exP!=XP_KING+1) return 0; const XMs*x=exMs(); if(!x) return 0;
    ktFeed(S,exKv); int n=exTkN(x), got=0;
    for(int i=0;i<n;i++){ const XT*t=&x->t[i]; if((exTk>>i)&1||!exkIs(t->k)) continue;
        int v=exkVal(t->k,t->a,exKv); if(v>=(int)t->n){ exTkDone(i,x); if(!got) got=i+1; } }
    return got;
}
static void exTkList(const XMs*x,int x0,int y,int dy,int live){
    for(int i=0;i<exTkN(x);i++){ int ok=live&&((exTk>>i)&1); char l[60]; exTkText(&x->t[i],ok,l); if(!live) l[0]='-'; text(x0,y+i*dy,l,ok?RGB(10,28,12):WHITE,1); }
}
static int exActionPlace(int a){   // fixed venue-action IDs, at most eighteen short rows; no world mutation while browsing
    for(unsigned v=0;v<sizeof(venues)/sizeof(venues[0]);v++) if(a>=venues[v].a0&&a<venues[v].a0+venues[v].an) return venues[v].ct;
    return -1;
}
static int exPlace(int*ct){   // next unfinished visit, venue action or return home (*ct = kind; -2 = home). 0 = none
    const XMs*x=exMs(); int n=exTkN(x);
    for(int i=0;i<n;i++){ if((exTk>>i)&1) continue; const XT*t=&x->t[i];
        if(t->k==QK_AT){ *ct=t->a; return 1; }
        if(t->k==QK_DO){ int at=exActionPlace(t->a); if(at>=0){ if(trvHere(at)) return 0; *ct=at; return 1; } }
        if(t->k==QK_HOME&&nbOk&&nbT.cur!=nbT.home){ *ct=-2; return 1; } }
    return 0;
}
// ---- scenarios ----
static void stSeeds(void){ wdSeed[0]=(u8)(wdSeed[0]+2); wdSave(); }   // THE GREEN THUMB story: two seed packs in the mail
static u8 exStoryOn;   // a mission just began in this session: its story is told once (not again when a save is loaded)
static void exScSetup(const XMs*x){   // a mission starts: its places are in the town, its scenario begins
    if(!stId) stbSet();   // (its money goals count from here; inside a running story they share the chapter's count, so a mission never wipes a chapter's progress)
    if(!x) return;
    arPend=(u8)(x->ar?x->ar+1:(arOn?1:0)); exStoryOn=1;   // (the arena goes up after the cards; arena.h)
    for(int i=0;i<exTkN(x);i++){ if(x->t[i].k==QK_AT) trvPlace(x->t[i].a);
        if(x->t[i].k==QK_DO){ int at=exActionPlace(x->t[i].a); if(at>=0) trvPlace(at); } }   // (a venue action: that venue is in town)
    if(x->sc==XS_GRANT){ simMoneyAdd(1500); lnote="A HOUSEWARMING GIFT  1500 SIMOLEONS  SPEND IT"; lnoteT=200; sfxPlay(SFX_CASH); }
    if(x->sc==XS_BILLS&&simMoneyI()>300){ simMoneyAdd(-150); lnote="THE BILLS CAME  150 SIMOLEONS  GONE"; lnoteT=200; simEvent(SE_BILLS); }
    if(x->sc==XS_SEEDS){ wdSeed[0]=(u8)(wdSeed[0]+2); wdSave(); lnote="TWO SEED PACKS IN THE MAIL  NO NOTE"; lnoteT=200; }
    if(x->sc==XS_RAMPS){   // a board if you have none, and a kicker and a quarter pipe (with its wall) set down on the first clear strip of yard
        if(!bdOwn) bdGot(1,"A BOARD CAME WITH THE RAMPS  YOURS TO KEEP");
        int fx0=-1, fy0=-1, best=0x7FFFFFFF, px=(int)(lfx>>8), py=(int)(lfy>>8);   // the clear strip of yard (12 x 3, outdoors) nearest to you
        if(!curFl&&!prHere()) for(int y=2;y<MH-4;y++) for(int x=2;x<MW-14;x++){ int ok=1, dx=x+6-px, dy=y+1-py, d=dx*dx+dy*dy; if(d>=best) continue;
            for(int j=0;j<3&&ok;j++) for(int i=0;i<12&&ok;i++) if(lifeMap[y+j][x+i]!='.'||wInside[y+j][x+i]||!hhWalk(x+i,y+j)) ok=0;   // (bare, outdoors, nothing standing on it)
            if(ok){ fx0=x; fy0=y; best=d; } }
        if(fx0>=0){ for(int j=0;j<3;j++){ lifeMap[fy0+j][fx0+3]='4'; lifeMap[fy0+j][fx0+9]='8'; lifeMap[fy0+j][fx0+10]='#'; } liveInvalidate(); lnote="TWO RAMPS IN THE YARD  THEY ARE YOURS"; lnoteT=200; }
    }
    if(x->sc==XS_PARTY){   // three neighbours come round at once (friendly: exHKind is 0 for this scenario)
        int any=0; for(int k=0;k<TW_N;k++) any|=twHas[k];
        if(!any&&!curFl&&!prHere()){ twKeep=0; hhBakeAll(); ldEnd(); liveInvalidate(); }
        int n=0; for(int k=0;k<TW_N;k++) if(twHas[k]&&!twOn[k]&&n<3){ twWait[k]=(short)(120+n*240); n++; }
        lnote="A KNOCK  THEN ANOTHER  THEN ANOTHER"; lnoteT=200;
    }
    if(x->sc==XS_ZOMB||x->sc==XS_WAR||x->sc==XS_ARENA){
        int any=0, lim=x->sc==XS_ZOMB?exHCap():2; if(lim<2) lim=2; for(int k=0;k<TW_N;k++) any|=twHas[k];
        if((!any||twLim<lim)&&!curFl&&!prHere()){ twLim=(u8)lim; twKeep=0; hhBakeAll(); ldEnd(); liveInvalidate(); }   // (no visitors set up here: PRE-MADE SIMS off; or the crowd is bigger than the places set up: somebody has to come)
        for(int k=0;k<TW_N;k++) if(twHas[k]&&!twOn[k]) twWait[k]=(short)(150+k*240);
        exHArr=0;
    }
    if(x->sc==XS_PUDDLE&&pudN<PUD_N){   // somebody had an accident
        int tx=(int)(lfx>>8), ty=(int)(lfy>>8); if(petN){ tx=(int)(petM[0].w.fx>>8); ty=(int)(petM[0].w.fy>>8); }
        for(int r=1;r<4;r++){ int x2=tx+r, y2=ty; if(x2<MW-1&&lifeMap[y2][x2]=='.'){ pudX[pudN]=(u8)x2; pudY[pudN]=(u8)y2; pudN++; liveInvalidate(); break; } x2=tx-r; if(x2>0&&lifeMap[y2][x2]=='.'){ pudX[pudN]=(u8)x2; pudY[pudN]=(u8)y2; pudN++; liveInvalidate(); break; } }
    }
    exGhostDay=255;
}
static void exScTick(const XMs*x){   // once a second while a mission runs
    if(x->sc==XS_GHOST&&simIsNight()&&exGhostDay!=exDay8()&&!curFl&&!prIn()){   // the first night: your old boss comes back to haunt you
        exGhostDay=exDay8();
        if(xo[XO_GHOSTS]&&fxGN<GH_MAX){ fxGhostBorn(0); FxGhost*g=&fxG[fxGN-1];
            int hx=(int)(lfx>>8)+5, hy=(int)(lfy>>8)+2; if(hx>MW-2) hx=MW-2; if(hy>MH-2) hy=MH-2;
            g->hx=(u8)hx; g->hy=(u8)hy; g->fx=hx*256+128; g->fy=hy*256+128; g->tx=(s16)g->fx; g->ty=(s16)g->fy; g->age=255; g->cd=90;
            lnote="A CHILL  SOMETHING FAMILIAR IS HERE"; lnoteT=150; sfxPlay(SFX_GHOST); }
        else { lnote="SOMETHING WHISPERS  YOU ARE FIRED  BOO"; lnoteT=150; sfxPlay(SFX_GHOST); moodEvent(M_SPOOK); stQEvent(QE_SPOOK,1); }   // (GHOSTS off: it is only a voice)
    }
    if(exHMode()&&!hzOn) for(int k=0;k<TW_N;k++) if(twHas[k]&&!twOn[k]&&twWait[k]>420) twWait[k]=(short)(240+rnd8());   // they keep coming
}
// ---- starting, finishing, leaving ----
static void exAnnounce(const XMs*x){ char*e=slCat(exB,xPk[exP-1].nm); e=slCat(e,"  "); slCat(e,x->nm); lnote=exB; lnoteT=240; }
static void exStart(int p,int m){
    exHClearAll(); exP=(u8)(p+1); exM=(u8)m; exTk=0; exCnt=0; exDayStart(); exSave(); sgDirty=1;
    exScSetup(exMs()); exShown=(u8)(exP*32+exM+1); exModal=1;
}
static void exQuit(void){ exHClearAll(); exClear(); exSave(); sgDirty=1; if(arOn) arPend=1; }   // (your lot comes back)
static void exComplete(void){
    const XMs*x=exMs(); if(!x) return; int p=exP-1;
    simMoneyAdd((money_t)x->pay*100); dnaAdd(15); persSave(); simsSave();
    if(p==XP_BASE) bmDoneSet(exM); else if(p==XP_KING) kdSet(exM); else exDoneSet(xpBase[p]+exM);
    { int bit=exSongBit(p); if(bit&&exPackDone(p)==xPk[p].n) jbUnlock(bit); }   // silent reward; saved before the closing scene, also recovered by jbSetup for older saves
    exHClearAll(); exLastP=(u8)p; exLastM=exM;
    int nx=exNext(p,exM);
    if(nx>=0){ exM=(u8)nx; exTk=0; exCnt=0; exDayStart(); exSave(); exScSetup(exMs()); exShown=(u8)(exP*32+exM+1); exModal=2; }
    else { exClear(); exSave(); exModal=3; if(arOn) arPend=1; }
    sgDirty=1; voxPlay(V_yahoo);
}
static void exTick(void){   // once per logic step in the life game (main.c, next to stTick)
    if(exIF&&!hzOn) exIF--;   // (the bite immunity runs out; in a horde hzTick does it)
    if(!exP) return;
    static u8 c; if(++c<60) return; c=0;
    const XMs*x=exMs(); if(!x){ if(exP&&!xpHave(exP-1)) return; exQuit(); return; }   // (its pack is not in the ROM: the mission sleeps)
    if(exDay==255){ exDayStart(); exSave(); }
    exScTick(x);
    int n=exTkN(x);
    for(int i=0;i<n;i++){ if((exTk>>i)&1) continue; const XT*t=&x->t[i]; if(!exEvKind(t->k)&&exTkNow(t)) exTkDone(i,x); }
    if(n&&(exTk&((1<<n)-1))==(1<<n)-1) exComplete();
}
static void hzReset(void);
static void exEnter(void){   // entering the life game
    exLoad(); hzReset(); for(int k=0;k<TW_N;k++) exHT[k]=0; exSpar=0; exStoryOn=0;
    const XMs*x=exMs(); if(!x) return;
    exAnnounce(x); if(x->ar) arPend=(u8)(x->ar+1);
    if(exShown!=(u8)(exP*32+exM+1)){ exShown=(u8)(exP*32+exM+1); exModal=1; }
}
// ---- the look ----
static void exIcon(int p,int x,int y,int sc,u16 c){   // a picture per pack (9 x 8): a rocket, a zombie hand, a helmet, a fist, an egg, an hourglass
    static const char* const pic[XP_N][8]={
      {"....X....","...XXX...","...X.X...","...XXX...","...XXX...","..XXXXX..",".X.XXX.X.","...X.X..."},
      {".X.X.X...",".X.X.X.X.",".XXXXXXX.",".XXXXXXX.","..XXXXX..","..XXXXX..","...XXX...","...XXX..."},
      {"...XXX...",".XXXXXXX.","XXXXXXXXX","XXXXXXXXX","X.......X",".........","..X...X..","..XX.XX.."},
      {"..XXXX...",".XXXXXX..",".XXXXXXX.","XXXXXXXX.","XXXXXXXX.",".XXXXXX..","..XXXX...","..XXXX..."},
      {"...XXX...","..XXXXX..",".XX.X.XX.",".XXXXXXX.","XX.XXX.XX","XXXXXXXXX",".XXXXXXX.","..XXXXX.."},
      {"XXXXXXXXX",".X.....X.","..X...X..","...XXX...","...X.X...","..X...X..",".XXXXXXX.","XXXXXXXXX"},
      {"....X....","...XXX...","..XXXXX..",".XXXXXXX.","XXXXXXXXX",".XXX.XXX.",".XXX.XXX.",".XXX.XXX."},
      {"X.X.X.X.X","XXXXXXXXX","XXXXXXXXX",".XXXXXXX.",".XX.X.XX.",".XXXXXXX.",".XXX.XXX.",".XXX.XXX."}};   // (the base game: a house; EP6: a castle)
    for(int r=0;r<8;r++) for(int q=0;q<9;q++) if(pic[p][r][q]=='X') rect(x+q*sc,y+r*sc,sc,sc,c);
}
static u16 exMix(u16 a,u16 b,int t){ int r=(a&31)+(((b&31)-(a&31))*t>>4), g=((a>>5)&31)+((((b>>5)&31)-((a>>5)&31))*t>>4), bb=((a>>10)&31)+((((b>>10)&31)-((a>>10)&31))*t>>4); return RGB(r,g,bb); }
#include "exart.h"   // the packs' animated banners
static void exCover(int p,int x,int y,int w,int h,int on){   // a pack's box: its colours, its picture, its roadmap number
    const XPk*P=&xPk[p];
    for(int j=0;j<h;j++) rect(x,y+j,w,1,exMix(P->a,P->b,j*10/h));
    rect(x,y,w,1,on?GOLD:P->b); rect(x,y+h-1,w,1,on?GOLD:RGB(2,2,4)); rect(x,y,1,h,on?GOLD:P->b); rect(x+w-1,y,1,h,on?GOLD:RGB(2,2,4));
    exIcon(p,x+(w-18)/2,y+8,2,on?WHITE:exMix(P->b,WHITE,8));
    rect(x+2,y+h-14,w-4,11,RGB(2,3,6)); { char b[4]; b[0]=P->no?(char)('0'+P->no):'B'; b[1]=0; text(x+(w-tw(b,1))/2,y+h-12,b,on?GOLD:DIMC,1); }   // ('B': the base game)
}
static int exModeRun(int p);   // the packs' modes (bortua.h, gotchi.h)
static void exEpiWatch(int chapter);   // native Gold Watch, accessible even after the finale
// ---- PACK: its missions ----
static void exNotIn(int p){   // a pack that is not in this ROM: what to do about it
    u16 prev=keyNow(); u32 cnt=0;
    for(;;){
        u16 k=keyNow(), pr=k&~prev; prev=k; cnt++;
        if(cnt>10&&(pr&(K_A|K_B|K_START))) return;
        if(cnt>1&&(cnt&31)){ exBannerLive(p,3,3,234,19,(int)cnt,xPk[p].nm,0); continue; }   // (the card does not change: only its banner moves)
        stBack(xPk[p].nm,(int)cnt); exBanner(p,3,3,234,19,(int)cnt,xPk[p].nm,0);
        s2rr(8,22,224,118,RGB(16,27,31)); s2rr(9,23,222,116,RGB(2,6,13)); s2grad(10,24,220,114,3,9,19,1,4,10);
        exIcon(p,16,30,4,xPk[p].b); text(60,30,"NOT INSTALLED",GOLD,2); text(60,50,xPk[p].sub,RGB(17,29,31),1);
        rect(14,64,212,1,RGB(14,26,31));
        text(16,72,"THIS EXPANSION PACK IS A PATCH",WHITE,1); text(16,82,"PATCH YOUR BORE ROM WITH",WHITE,1); text(16,94,xpFile[p],GOLD,1);
        text(16,108,"PACKS GO ON IN ANY ORDER",RGB(20,26,31),1); text(16,117,"ONE AT A TIME OR ALL TOGETHER",RGB(20,26,31),1); text(16,126,"YOUR SAVE KEEPS WORKING",RGB(20,26,31),1);
        s2pill(5,147,40,"A OK"); present();
    }
}
// a mission's brief line: written as sentences; when it is wider than the card it scrolls (a pause, a slow slide to the end, a pause, again)
static u32 exMqT;   // the frame counter of the screen that draws it
static const char* exBrT(const XMs*x){ static char b[244] EWRAM_BSS; char*e=slCat(b,x->br[0]); e=slCat(e," "); slCat(e,x->br[1]); return b; }   // the two lines as one text
static int exOver(const XMs*x,int w){ return vsOver(exBrT(x),w,2); }   // does the brief need the scroll (more than two lines)?
static void exBrief(int x,int y,int w,const XMs*m,u16 c){ vsDraw(x,y,w,2,c,exBrT(m),exMqT); }   // two lines show, the rest scrolls up
#define EXR 8   // mission rows on a pack screen
#include "expcredits.h"   // EP8's two full-song closing rolls; only called after the pack gate and all twenty mission bits
static void exTell(int p,int m,int outro);
static void exFieldGuide(int p);   // independent EP2/EP3 manuals, available before the post-story modes unlock
static void exPackScreen(int p,int ingame){
    if(!xpHave(p)){ exNotIn(p); return; }
    const XPk*P=&xPk[p]; int credits=p==XP_EPI&&exPackDone(p)==P->n;
    int hasMode=P->mode!=XMODE_NONE||p==XP_EPI, rows=P->n+hasMode, sel=0, top=0;
    // Mission completion runs in the life loop, which is paused throughout this visit.
    const char*title=p==XP_BASE?"STORY MISSIONS":P->nm;
    char progress[24]; char*e=slNum(progress,exPackDone(p)); e=slCat(e," OF "); e=slNum(e,exPackPlay(p)); slCat(e," DONE");
    int hordeOpen=(p==XP_ZOMB||p==XP_WAR)&&hzUnlockedP(p), scrolls=0;
    for(int i=0;i<P->n;i++) if(exOpen(p,i)&&!exDone(p,i)){ sel=i+hasMode; break; }   // (the first open mission not done yet)
    if(exP==p+1&&exM<P->n&&!exSoon(p,exM)) sel=exM+hasMode; // resume the real active mission, not the first unfinished one
    u16 prev=keyNow(); int dirty=1; u32 cnt=0;
    for(;;){
        u16 k=keyNow(), pr=k&~prev; prev=k; cnt++;
        if(pr&(K_B|K_START)) return;
        if(pr&K_DOWN){ sel=(sel+1)%rows; dirty=1; } if(pr&K_UP){ sel=(sel+rows-1)%rows; dirty=1; }
        if(pr&K_R){ sel=sel+EXR<rows?sel+EXR:rows-1; dirty=1; } if(pr&K_L){ sel=sel>EXR?sel-EXR:0; dirty=1; }
        if((pr&K_SEL)&&hasMode&&sel==0&&(p==XP_ZOMB||p==XP_WAR)){ exFieldGuide(p); prev=keyNow(); dirty=1; continue; }
        if((pr&K_SEL)&&sel>=hasMode){ int m=sel-hasMode;
            if(!exSoon(p,m)&&exOpen(p,m)){ exTell(p,m,0); if(exDone(p,m)) exTell(p,m,1); }
            else toast("FINISH THE PREVIOUS MISSION FIRST");
            prev=keyNow(); dirty=1; continue; }
        if(pr&K_A){
            if(hasMode&&sel==0){
                if(p==XP_EPI){
                    static const char*const activities[]={"GOLD WATCH","CLOSING CREDITS"};
                    int q=menu("BOREPILOGUE ACTIVITIES",activities,credits?2:1);
                    if(q==0){int chapter=0;
                        if(exP==p+1&&exM<P->n)chapter=exM;
                        else for(int m=0;m<P->n;m++)if(!exDone(p,m)){chapter=m;break;}
                        exEpiWatch(chapter);
                    }else if(q==1&&credits)exCredits();
                }
                else if(p==XP_ZOMB||p==XP_WAR){ if(!ingame) toast("PLAY YOUR LIFE  THEN PAUSE  STORY  PACKS"); else if(hzOn) toast(hzWar?"A BATTLE IS ALREADY RUNNING":"A HORDE IS ALREADY RUNNING"); else { hzWar=(u8)(p==XP_WAR); if(hzSetup()) return; } }
                else exModeRun(p);
                prev=keyNow(); dirty=1; continue; }
            int m=sel-hasMode;
            if(exSoon(p,m)) toast("COMING SOON  A MISSION STILL BEING WRITTEN");
            else if(!exOpen(p,m)) toast("FINISH THE MISSION BEFORE IT FIRST");
            else if(!ingame) toast("PLAY YOUR LIFE  THEN PAUSE  STORY  PACKS");
            else if(exP==p+1&&exM==m){ toast("MISSION ALREADY ACTIVE"); return; }
            else if(hzOn) toast(hzWar?"GIVE UP THE BATTLE FIRST":"GIVE UP THE HORDE FIRST");
            else if(P->adult&&stage<AG_ADULT) toast("THIS PACK IS FOR GROWN-UPS");
            else if(xPk[p].ms[m].sc==XS_SEEDS&&stage<AG_ADULT) toast("THIS MISSION IS FOR GROWN-UPS");
            else if(prIn()) toast("NOT FROM A PRISON CELL");
            else if(xPk[p].ms[m].ar&&(curFl||prHere())) toast("NOT FROM UPSTAIRS OR A PRISON LOT");
            else { static const char* const yn[2]={"START THIS MISSION","NOT NOW"}; const char*q=exP?"YOUR MISSION NOW ENDS":xPk[p].ms[m].nm;
                if(menu(q,yn,2)==0){ exStart(p,m); return; } }
            prev=keyNow(); dirty=1; continue; }
        exMqT=cnt;
        if(dirty) scrolls=sel>=hasMode&&exOver(&P->ms[sel-hasMode],216);
        if(!dirty&&(cnt&(scrolls?1:15))){ exBannerLive(p,3,3,234,31,(int)cnt,title,progress); continue; }
        dirty=0;
        if(sel<top) top=sel; if(sel>=top+EXR) top=sel-(EXR-1);
        stBack(title,(int)cnt); exBanner(p,3,3,234,31,(int)cnt,title,progress);
        int tr=P->b&31, tg=(P->b>>5)&31, tb=(P->b>>10)&31;   // (the chosen row is lit in the pack's own colour)
        for(int r=0;r<EXR&&top+r<rows;r++){ int i=top+r, y=37+r*10, on=i==sel;
            if(on){ s2grad(8,y-1,224,10,tr*6/10,tg*6/10,tb*6/10,tr*2/10,tg*2/10,tb*2/10); rect(8,y-1,2,10,GOLD); }
            if(hasMode&&i==0){ const char*pl=((p==XP_ZOMB||p==XP_WAR)&&!hordeOpen)?"LOCKED":"PLAY"; rect(11,y+1,8,7,RGB(31,22,4)); text(23,y,p==XP_EPI?"GOLD WATCH / ACTIVITIES":P->modeNm,on?WHITE:GOLD,1); text(229-tw(pl,1),y,pl,pl[0]=='L'?RGB(12,16,22):GOLD,1); continue; }
            int m=i-hasMode, done=exDone(p,m), soon=exSoon(p,m), open=exOpen(p,m), cur=exP==p+1&&exM==m;
            u16 bx=done?RGB(8,26,10):cur?GOLD:open?RGB(14,22,30):RGB(7,10,16); rect(11,y+1,8,7,bx); rect(12,y+2,6,5,RGB(2,6,13));
            if(done) text(12,y,"+",WHITE,1); else if(soon) text(13,y,"?",DIMC,1);
            { char b[48]; char*e=slNum(b,m+1); e=slCat(e,"  "); slCat(e,xPk[p].ms[m].nm); text(23,y,b,soon?(on?RGB(16,19,23):RGB(10,13,17)):done?RGB(10,22,12):open?WHITE:(on?RGB(20,24,28):RGB(12,16,22)),1); }
            const char*rt=soon?"SOON":cur?"NOW":!open?"LOCKED":0; char pb[12];
            if(!rt){ char*e=slCat(pb,"+"); e=slNum(e,xPk[p].ms[m].pay*100); rt=pb; }
            text(229-tw(rt,1),y,rt,cur?GOLD:soon||!open?RGB(12,16,22):RGB(14,24,16),1); }
        rect(8,121,224,1,RGB(14,26,31));
        if(hasMode&&sel==0){ if(p==XP_EPI){ text(12,125,"Fix 26 watches. Beat your best.",RGB(20,26,31),1); text(12,134,credits?"Closing credits also unlocked.":"Finish the story to unlock credits.",RGB(17,29,31),1); }
          else if(p==XP_ZOMB){ text(12,125,"Horde: 100 waves, endless and short runs.",RGB(20,26,31),1); text(12,134,hordeOpen?"Setup: R contracts. L new Outbreaks.":"Finish all five missions to open it.",RGB(17,29,31),1); }
          else if(p==XP_WAR){ text(12,125,"Front Line: waves, squads and Operations.",RGB(20,26,31),1); text(12,134,hordeOpen?"Setup: L for six short Operations.":"Finish all ten missions to open it.",RGB(17,29,31),1); }
          else { text(12,125,"A mode of its own. No life needed.",RGB(20,26,31),1); text(12,134,P->bl[2],RGB(17,29,31),1); } }
        else { const XMs*x=&P->ms[sel-hasMode]; exBrief(12,125,216,x,RGB(20,26,31)); }
        const char*act=sel>=hasMode&&exP==p+1&&exM==sel-hasMode?"A RESUME":"A START";
        s2pill(5,147,tw(act,1)+10,act); s2pill(9+tw(act,1)+10,147,tw("B BACK",1)+10,"B BACK");
        if(sel>=hasMode) s2pill(13+tw(act,1)+tw("B BACK",1)+20,147,tw("SEL STORY",1)+10,"SEL STORY");
        else if(p==XP_ZOMB||p==XP_WAR) s2pill(13+tw(act,1)+tw("B BACK",1)+20,147,tw("SEL GUIDE",1)+10,"SEL GUIDE");
        present();
    }
}
// ---- THE SHELF: every pack ----
static void exShelf(int ingame){
    int sel=0; if(exP) for(int i=0;i<EX_SHELF;i++) if(exOrd[i]==exP-1) sel=i;   // (sel: a place on the shelf; exOrd[sel] the pack)
    u16 prev=keyNow(); int dirty=1; u32 cnt=0;
    for(;;){
        u16 k=keyNow(), pr=k&~prev; prev=k; cnt++;
        if(pr&(K_B|K_START)) return;
        if(pr&(K_RIGHT|K_R)){ sel=(sel+1)%EX_SHELF; dirty=1; } if(pr&(K_LEFT|K_L)){ sel=(sel+EX_SHELF-1)%EX_SHELF; dirty=1; }
        if(pr&K_A){ exPackScreen(exOrd[sel],ingame); if(ingame&&exModal) return; prev=keyNow(); dirty=1; continue; }
        if(!dirty){ exBannerLive(exOrd[sel],3,3,234,30,(int)cnt,xPk[exOrd[sel]].nm,"EXPANSION PACKS"); continue; }   // (the banner moves)
        dirty=0;
        stBack("EXPANSION PACKS",(int)cnt);
        const XPk*P=&xPk[exOrd[sel]]; exBanner(exOrd[sel],3,3,234,30,(int)cnt,P->nm,"EXPANSION PACKS");
        for(int i=0;i<EX_SHELF;i++){ int on=i==sel; exCover(exOrd[i],9+i*32,on?36:39,30,on?46:40,on); }
        s2rr(8,86,224,56,RGB(10,20,30)); s2rr(9,87,222,54,RGB(2,6,13));
        text(48,93,P->nm,GOLD,1); text(48,102,P->sub,RGB(17,29,31),1);
        for(int i=0;i<3;i++) text(48,113+i*9,P->bl[i],RGB(20,26,31),1);
        exIcon(exOrd[sel],15,96,3,P->b);
        if(!xpHave(exOrd[sel])){ text(229-tw("NOT INSTALLED",1),93,"NOT INSTALLED",RGB(31,14,8),1); text(229-tw("A PATCH",1),102,"A PATCH",DIMC,1); }
        else { char b[32]; char*e=slNum(b,exPackDone(exOrd[sel])); e=slCat(e,"/"); e=slNum(e,exPackPlay(exOrd[sel])); slCat(e," DONE"); text(229-tw(b,1),93,b,WHITE,1);
          char*f=slNum(b,P->n); slCat(f," MISSIONS"); text(229-tw(b,1),102,b,DIMC,1); }
        if(P->mode) text(229-tw("+ A MODE",1),113,"+ A MODE",GOLD,1);
        { const char*a="A OPEN"; s2pill(5,147,tw(a,1)+10,a); s2pill(9+tw(a,1)+10,147,tw("LEFT RIGHT PICK",1)+10,"LEFT RIGHT PICK"); }
        present();
    }
}
// ---- the mission's cards and the journal ----
static void exCardBody(int p,int m,int y,int live){   // a mission's title, its two lines and its tasks
    const XMs*x=&xPk[p].ms[m];
    { char b[48]; char*e=slCat(b,"MISSION "); e=slNum(e,m+1); e=slCat(e,"  "); slCat(e,x->nm); text(16,y,b,GOLD,1); }
    exBrief(16,y+10,208,x,RGB(20,26,31));
    exTkList(x,16,y+30,9,live);
}
// ---- a mission's story: pages of text told before the mission card and after the mission ----
static char exPg[8][56] EWRAM_BSS; static u8 exPgN;
static void exWrap(const char*s,int n){   // one page of a story, broken into lines that fit the card
    exPgN=0; char t[56]; int l=0, i=0;
    while(i<n&&exPgN<8){
        int j=i; while(j<n&&s[j]!=' ') j++;
        char c[56]; int cl=0; for(int q=0;q<l&&cl<54;q++) c[cl++]=t[q];
        if(l&&cl<54) c[cl++]=' ';
        for(int q=i;q<j&&cl<54;q++) c[cl++]=s[q];
        c[cl]=0;
        if(l&&tw(c,1)>204){ t[l]=0; for(int q=0;q<=l;q++) exPg[exPgN][q]=t[q]; exPgN++; l=0; continue; }   // (that word starts the next line)
        for(int q=0;q<=cl;q++) t[q]=c[q]; l=cl; i=j+1;
    }
    if(l&&exPgN<8){ t[l]=0; for(int q=0;q<=l;q++) exPg[exPgN][q]=t[q]; exPgN++; }
}
static void exStoryRead(const char*txt,const char*head,const char*ttl,const char*loc,int p){   // the pages one after the other, typed out; A fills the page and turns it, B skips the lot
    int np=1; for(const char*c=txt;*c;c++) if(*c=='|') np++;
    int pg=0, shown=-1, rev=0, tot=0; u16 prev=keyNow(); u32 cnt=0;
    for(;;){
        u16 k=keyNow(), pr=k&~prev; prev=k; cnt++;
        if(shown!=pg){ shown=pg; const char*s=txt; for(int q=0;q<pg;q++){ while(*s&&*s!='|') s++; if(*s) s++; }
            int n=0; while(s[n]&&s[n]!='|') n++; exWrap(s,n); rev=0; tot=0; for(int i=0;i<exPgN;i++){ int l=0; while(exPg[i][l]) l++; tot+=l; } }
        if(pr&(K_B|K_START)) return;
        if(pr&K_A){ if(rev<tot) rev=tot; else if(++pg>=np) return; }
        if(rev<tot) rev+=4;   // (a frame takes a few vsyncs to draw: four letters a pass is about a letter a frame)
        stBack(head,(int)cnt); exBanner(p,3,3,234,19,(int)cnt,head,0);
        s2rr(8,22,224,118,RGB(16,27,31)); s2rr(9,23,222,116,RGB(2,6,13)); s2grad(10,24,220,114,3,9,19,1,4,10);
        exIcon(p,16,28,3,xPk[p].b);
        text(48,28,ttl,GOLD,1); text(48,38,loc,RGB(17,29,31),1);
        { char b[12]; char*e=slNum(b,pg+1); e=slCat(e," / "); slNum(e,np); text(229-tw(b,1),38,b,DIMC,1); }
        rect(14,56,212,1,RGB(14,26,31));
        { int done=0; for(int i=0;i<exPgN;i++){ int l=0; while(exPg[i][l]) l++; int left=rev-done; if(left<=0) break; char b[56]; int m=left<l?left:l; for(int q=0;q<m;q++) b[q]=exPg[i][q]; b[m]=0; text(16,62+i*10,b,WHITE,1); done+=l; } }
        { const char*a=rev<tot?"A SKIP":pg+1<np?"A NEXT":"A OK"; s2pill(5,147,tw(a,1)+10,a); s2pill(9+tw(a,1)+10,147,tw("B SKIP ALL",1)+10,"B SKIP ALL"); }
        present();
    }
}
static void exTell(int p,int m,int outro){   // a mission's story before it starts (outro 0) or after it is done (1)
    const XMs*x=&xPk[p].ms[m]; const char*t=outro?x->out:x->in; if(!t) return;
    char h[24]; char*e=slCat(h,"CHAPTER "); e=slNum(e,m+1); if(outro) slCat(e," DONE"); else { e=slCat(e," OF "); slNum(e,xPk[p].n); }
    exStoryRead(t,h,x->nm,x->ar?arName(x->ar):"YOUR OWN LOT",p);
}
#include "exfieldguide.h"
static void exRunModal(void){   // the mission card (1 a mission starts, 2 one is done and the next starts, 3 the last one is done)
    int kind=exModal; exModal=0; u16 prev=keyNow(); u32 cnt=0; int p=kind==1?exP-1:exLastP;
    if(kind==4){ hzIntroCard(); return; } if(kind==5){ hzPerkCard(); return; } if(kind==6){ hzResultCard(); return; } if(kind==7){ hzCommandCard(); return; }   // (HORDE MODE's cards: horde.h)
    if(p<0||p>=XP_N||!xpHave(p)) return;
    if(kind==1&&exStoryOn){ exStoryOn=0; exTell(p,exM,0); prev=keyNow(); }   // (a mission begins: its story first)
    for(;;){
        u16 k=keyNow(), pr=k&~prev; prev=k; cnt++;
        if(pr&(K_A|K_B|K_START)) break;
        exMqT=cnt;
        stBack(kind==1?(p==XP_BASE?"STORY MISSION":"EXPANSION PACK"):"MISSION COMPLETE",(int)cnt); exBanner(p,3,3,234,19,(int)cnt,kind==1?(p==XP_BASE?"STORY MISSION":"NEW MISSION"):"MISSION COMPLETE",xPk[p].nm);
        s2rr(8,22,224,118,RGB(16,27,31)); s2rr(9,23,222,116,RGB(2,6,13)); s2grad(10,24,220,114,3,9,19,1,4,10);
        exIcon(p,16,30,4,xPk[p].b);
        text(60,30,xPk[p].nm,GOLD,1); text(60,40,xPk[p].sub,RGB(17,29,31),1);
        if(kind==1){ char b[24]; char*e=slCat(b,"MISSION "); slNum(e,exM+1); text(60,52,b,WHITE,2); rect(14,72,212,1,RGB(14,26,31)); exCardBody(p,exM,78,1); }
        else {
            { char b[48]; char*e=slCat(b,"DONE  "); slCat(e,xPk[p].ms[exLastM].nm); text(60,52,b,WHITE,1); }
            { char b[40]; char*e=slCat(b,"+"); e=slNum(e,xPk[p].ms[exLastM].pay*100); slCat(e," SIMOLEONS  +15 JENES"); text(60,62,b,RGB(10,28,12),1); }
            stSparkle(cnt,12,26,216,100); rect(14,72,212,1,RGB(14,26,31));
            if(kind==2) exCardBody(p,exM,78,1);
            else if(exPackDone(p)>=exPackPlay(p)){ text(16,80,"PACK COMPLETE",GOLD,2); text(16,100,"Every mission here is done. Take a bow.",WHITE,1); }
            else { text(16,80,"THAT IS ALL FOR NOW",GOLD,1); text(16,92,"More missions are on the way.",WHITE,1); }
        }
        s2pill(5,147,40,"A OK");
        { int ct; if(kind!=3&&exPlace(&ct)) text(50,149,"GO THERE  PAUSE  STORY  MISSION",RGB(17,29,31),1); }
        present();
    }
    if(kind>=2){ exTell(p,exLastM,1); if(kind==2&&exStoryOn){ exStoryOn=0; exTell(p,exM,0); } }   // (the end of the one just done, then the start of the next)
    if(kind==3&&p==XP_EPI&&exPackDone(p)==xPk[p].n) exCredits();
}
#include "expilogue.h"   // EP8 field notes and live earnings; only called after exMs has validated the installed pack
#include "epi_watch_ui.h"   // full native controller/UI dependencies
static void exJournal(void){   // pause menu > STORY > the mission: what it asks, live. A goes there, SELECT gives it up
    if(!exP||exP>XP_N) return;
    int p=exP-1; const XMs*x=exMs();
    if(!x){ if(!xpHave(p)) exNotIn(p); return; }
    int sh=exOver(x,208)?1:4;
    u16 prev=keyNow(); u32 cnt=0, lt=~0u;
    for(;;){
        u16 k=keyNow(), pr=k&~prev; prev=k; cnt++;
        { int ct; if((pr&K_A)&&exPlace(&ct)){ int lot=ct==-2?nbT.home:trvPlace(ct); if(lot>=0&&trvGo(lot)){ sfxPlay(SFX_CASH); toast("THE CAB IS HERE"); } else if(lot<0) toast("NO SUCH PLACE IN TOWN"); return; } }
        if((pr&K_R)&&(p==XP_ZOMB||p==XP_WAR)){ exFieldGuide(p); prev=keyNow(); lt=~0u; continue; }
        if((pr&K_R)&&p==XP_EPI){ exEpiWatch(exM); prev=keyNow(); lt=~0u; continue; }
        if(pr&K_SEL){ static const char* const yn[2]={"KEEP GOING","GIVE IT UP"}; if(menu("GIVE UP THIS MISSION?",yn,2)==1){ exQuit(); toast("MISSION OVER  START IT AGAIN ANY TIME"); return; } prev=keyNow(); lt=~0u; continue; }
        if(pr&(K_A|K_B|K_START)) return;
        exMqT=cnt; if(!pr&&(cnt>>sh)==lt){ exBannerLive(p,3,3,234,19,(int)cnt,"MISSION",xPk[p].nm); continue; } lt=cnt>>sh;
        stBack("MISSION",(int)cnt); exBanner(p,3,3,234,19,(int)cnt,"MISSION",xPk[p].nm);
        exIcon(p,9,21,2,xPk[p].b); text(32,21,xPk[p].nm,GOLD,1); text(32,30,xPk[p].sub,RGB(17,29,31),1);
        { char b[24]; char*e=slNum(b,exM+1); e=slCat(e," OF "); slNum(e,xPk[p].n); text(233-tw(b,1),21,b,WHITE,1); }
        rect(14,42,212,1,RGB(14,26,31));
        exCardBody(p,exM,48,1);
        if(p==XP_EPI) exEpiJournal(exM,x);
        if(p==XP_ZOMB||p==XP_WAR) exFieldNotes(p,exM);
        if(exCounts()){ char b[40]; char*e=slCat(b,exCntJn[exCounts()]); slNum(e,exCnt); text(16,112,b,RGB(17,29,31),1); }
        { int ct,w=50; if(exPlace(&ct)){ char b[34]; char*e=slCat(b,"A GO TO "); slCat(e,ct==-2?"HOME":ctNm[ct]); w=tw(b,1)+10; s2pill(5,147,w,b); }
          else s2pill(5,147,w,"B BACK");
          int give=tw("SEL GIVE UP",1)+10; s2pill(9+w,147,give,"SEL GIVE UP");
          const char*extra=p==XP_EPI?"R WATCH":(p==XP_ZOMB||p==XP_WAR)?"R GUIDE":0;
          if(extra&&13+w+give+tw(extra,1)+10<=235) s2pill(13+w+give,147,tw(extra,1)+10,extra); }
        present();
    }
}
#ifdef BORE_NATIVE_EP9
#include "legacy_expansion.h"
static void goPack(volatile u8*m);  // gotchi.h follows expand.h in main.c
static int exLegacyCapture(LaArchive*a,const LtRecord*resident){
    static const int order[LA_MISSIONS]={XP_BASE,XP_SPACE,XP_ZOMB,XP_WAR,XP_FIGHT,XP_KING,XP_GOTCHI,XP_EPI};
    memset(a,0,sizeof *a);
    if(!sgPid)return 0;
    u8 packet[LT_MAX];int n=lt_encode(resident,packet,sizeof packet);if(!n)return 0;
    a->active_card=lt_get32(packet+n-4);
    for(int i=0;i<LA_MISSIONS;i++){
        int p=order[i];
        if(i&&xpHave(p))a->installed|=(u16)(1u<<(xPk[p].no-1));
        /* Completion ledgers are global, and retained even if a patch
           is removed; never inspect a missing pack's mission table. */
        for(int m=0;m<la_chapters[i];m++)if(exDone(p,m))a->done[i]|=1u<<m;
    }
    if(xpHave(XP_FIGHT))a->installed|=1u<<4;
    a->installed|=1u<<8;
    a->fighter_wins=(u8)ltBound(bfWins,250);a->fighter_champ=bfChamp!=0;
    goPack(a->pet);
    if(la_pet_valid(a->pet))a->present|=LA_PET;
    if(nightRecordPresent(&nightRecord,sgPid)){a->night=nightRecord.progress;a->present|=LA_NIGHT;}
    if(ep9PassportPresent(&ep9Passport,sgPid)){memcpy(a->tram,ep9Passport.code,9);a->present|=LA_TRAM;}
    if(watchRecordPresent(&watchRecord,sgPid)){memcpy(a->watch,watchRecord.best,WATCH_BOARDS);a->present|=LA_WATCH;}
    return la_valid(a);
}
/* Review the exact frozen archive; no second capture or live save reads.
 * Keep the cartridge-wide mission ledger distinct from player records. */
static void exLegacyReview(const LaArchive*a){
    static const char*const packNames[LA_MISSIONS]={"BASE STORY","EP1 SPACE","EP2 BOREZIES","EP3 WORLD WAR","EP4 FIGHTER","EP6 KINGDOM","EP7 HANDHELD","EP8 EPILOGUE"};
    static const char*const tabs[]={"CARTRIDGE MISSIONS","PLAYER EXPANSION RECORDS","GOLD WATCH BEST TURNS"};
    int page=0,dirty=1;u16 prev=keyNow();
    for(;;){
        u16 k=keyNow(),pr=k&~prev;prev=k;
        if(pr&(K_B|K_START))return;
        if(pr&(K_A|K_RIGHT|K_R)){page=(page+1)%3;dirty=1;}
        else if(pr&(K_LEFT|K_L)){page=(page+2)%3;dirty=1;}
        if(!dirty){vsync();continue;}dirty=0;
        box(3,1,234,157);text(12,8,tabs[page],GOLD,1);
        if(!page){
            text(12,22,"SHARED MISSION HISTORY",DIMC,1);
            static const u8 packNo[LA_MISSIONS]={0,1,2,3,4,6,7,8};
            for(int i=0;i<LA_MISSIONS;i++){
                int done=0;for(int m=0;m<la_chapters[i];m++)done+=(a->done[i]>>m)&1u;
                char row[32],*e=slNum(row,done);e=slCat(e,"/");slNum(e,la_chapters[i]);
                int y=35+i*11;text(12,y,packNames[i],WHITE,1);text(126,y,row,GOLD,1);
                text(185,y,!i||(a->installed&(1u<<(packNo[i]-1)))?"IN":"OUT",DIMC,1);
            }
            text(12,128,"REMOVED PACK HISTORY RETAINED",DIMC,1);
        }else if(page==1){
            char row[44],*e=slCat(row,"FIGHTER WINS ");e=slNum(e,a->fighter_wins);
            slCat(e,a->fighter_champ?"  CHAMPION":"");text(12,23,row,WHITE,1);
            if(a->present&LA_NIGHT){
                int clears=0,gold=0,clean=0;
                for(int i=0;i<NIGHT_BAYS;i++){clears+=a->night.best[i]!=0;gold+=(a->night.gold>>i)&1u;clean+=(a->night.clean>>i)&1u;}
                e=slCat(row,"NIGHT ");e=slNum(e,clears);e=slCat(e,"/30 G");e=slNum(e,gold);e=slCat(e," C");slNum(e,clean);
                text(12,37,row,WHITE,1);
            }else text(12,37,"WAREHOUSE NOT INCLUDED",DIMC,1);
            if(a->present&LA_PET){
                e=slCat(row,"PET STAGE ");e=slNum(e,a->pet[2]);e=slCat(e," FORM ");slNum(e,a->pet[3]);text(12,51,row,WHITE,1);
            }else text(12,51,"HANDHELD NOT INCLUDED",DIMC,1);
            if(a->present&LA_TRAM){
                Ep9CardInfo info;
                if(ep9CardRead(a->tram,&info)){
                    e=slCat(row,"TRAM DAY ");e=slNum(e,info.day);slCat(e,info.end?" ENCORE":"");text(12,65,row,WHITE,1);
                    e=slCat(row,"STAGE ");e=slNum(e,info.won[0]);e=slCat(e," FETCH ");e=slNum(e,info.won[1]);e=slCat(e," ROUTE ");slNum(e,info.won[2]);text(12,79,row,WHITE,1);
                }
            }else text(12,65,"TRAM NOT INCLUDED",DIMC,1);
            text(12,108,"PLAYER HISTORY  NOT LIVE REWARDS",GOLD,1);
        }else if(a->present&LA_WATCH){
            for(int i=0;i<WATCH_BOARDS;i++){
                char row[20],*e=slNum(row,i+1);e=slCat(e,": ");
                if(a->watch[i])slNum(e,a->watch[i]);else slCat(e,"--");
                text(12+(i/9)*75,27+(i%9)*11,row,a->watch[i]==watchPar[i]?GOLD:WHITE,1);
            }
            text(12,128,"GOLD = ORIGINAL PAR",DIMC,1);
        }else text(12,35,"WATCH HISTORY NOT INCLUDED",DIMC,1);
        text(12,147,"L/R PAGE  B BACK",GOLD,1);uiPresent();
    }
}
static void exLegacyArchive(void){
    if(!sgPid){toast("OPEN A SAVED LIFE FIRST");return;}
    LtRecord r;int renamed=ltCapture(&r,-1);LaArchive archive;u8 b[LT_MAX];
    if(!exLegacyCapture(&archive,&r)){toast("EXPANSION HISTORY UNAVAILABLE");return;}
    int n=la_encode(&archive,b,sizeof b);if(!n)return;
    char row[36];char*e=slCat(row,"EXPANSION HISTORY  ");e=slNum(e,lt_page_count(n));slCat(e," PAGES");
    const char*items[]={"CURRENT BORE FULL CARD",row,"REVIEW EXPANSION HISTORY","BACK"};
    for(;;){
        int c=menu("LEGACY EXPANSION ARCHIVE",items,4);
        if(c<0||c==3)return;
        if(!c)ltShow(&r,renamed);
        else if(c==2)exLegacyReview(&archive);
        else ltShowPacket(b,n,"BORE EXPANSION HISTORY","CARTRIDGE","AND SAVE RECORDS",
                          "HISTORY ONLY  NO REWARD GRANTS","KEEP WITH YOUR FULL BORE CARD",0);
    }
}
/* One source-linked directory for all nine expansions. Existing native
   pack IDs, slots and mission ledgers remain unchanged; EP5 and EP9
   are linked episodes rather than two extra interchangeable patches. */
static void exAllPacks(void){
    static const int packs[9]={XP_SPACE,XP_ZOMB,XP_WAR,XP_FIGHT,-1,XP_KING,XP_GOTCHI,XP_EPI,-1};
    static const char*const names[9]={"1 BORE-OUT MAN","2 BOREZIES","3 WORLD WAR BORE",
        "4 BORTUA FIGHTER","5 Doin' BorverTime","6 BOREFORE TIME","7 BOREAGOTCHI","8 BOREPILOGUE","9 Bore 1.5"};
    int cursor=0;
    if(exP)for(int i=0;i<9;i++)if(packs[i]==exP-1)cursor=i;
    for(;;){
        char rows[9][48];const char*items[13];
        for(int i=0;i<9;i++){
            char*e=slCat(rows[i],names[i]);e=slCat(e,"  ");
            int p=packs[i];
            if(p>=0){
                if(!xpHave(p))slCat(e,"PATCH");
                else {e=slNum(e,exPackDone(p));e=slCat(e,"/");e=slNum(e,exPackPlay(p));
                    if(p==XP_EPI&&watchRecordPresent(&watchRecord,sgPid)){
                        e=slCat(e," W");e=slNum(e,watchRecordSolved(&watchRecord));e=slCat(e," G");slNum(e,watchRecordGold(&watchRecord));
                    }
                }
            }else if(i==4){
                if(!xpHave(XP_FIGHT))slCat(e,"NEEDS EP4");
                else {
                    int done=0,gold=0,clean=0;
                    if(nightRecordPresent(&nightRecord,sgPid)){
                        for(int j=0;j<NIGHT_BAYS;j++){
                            done+=nightRecord.progress.best[j]!=0;
                            gold+=(nightRecord.progress.gold>>j)&1u;
                            clean+=(nightRecord.progress.clean>>j)&1u;
                        }
                    }
                    e=slNum(e,done);e=slCat(e,"/30 G");e=slNum(e,gold);e=slCat(e," C");slNum(e,clean);
                }
            }else{
                Ep9CardInfo info;
                if(ep9PassportPresent(&ep9Passport,sgPid)&&ep9CardRead(ep9Passport.code,&info)){
                    e=slCat(e,"DAY ");e=slNum(e,info.day);if(info.end)slCat(e," ENCORE");
                }else slCat(e,"NEW TRIP");
            }
            items[i]=rows[i];
        }
        items[9]="LEGACY TRANSFER TO BORE 2";items[10]="EXPORT EXPANSION HISTORY";
        items[11]="CLASSIC PACK SHELF";items[12]="BACK";
        menuInit=cursor;
        int c=menu("EXPANSION PACKS 1-9",items,13);
        if(c<0||c>=12)return;
        cursor=c;
        if(c==9){ltExport();continue;}
        if(c==10){exLegacyArchive();continue;}
        if(c==11){exShelf(1);if(exModal)return;continue;}
        if(c==4){
            if(!xpHave(XP_FIGHT)){toast("INSTALL BORTUA FIGHTER FIRST");continue;}
            nightOpenNative();
        }else if(c==8)ep9OpenNative();
        else {exPackScreen(packs[c],1);if(exModal)return;}
    }
}
#endif
static void exStoryTile(void){   // pause menu > STORY: the mission, the story journal, the packs
    for(;;){
        const char* it[5]; int id[5], n=0; static char mt[40] EWRAM_BSS;
        if(exP){ const XMs*x=exMs(); char*e=simCat(mt,"MISSION  "); simCat(e,x?x->nm:"PACK NOT INSTALLED"); it[n]=mt; id[n++]=0; }
        if(hzOn){ it[n]=hzWar?"GIVE UP THE BATTLE":"GIVE UP THE HORDE"; id[n++]=3; }
        it[n]="STORY JOURNAL"; id[n++]=1; it[n]="EXPANSION PACKS"; id[n++]=2;

        int c=menu("STORIES AND PACKS",it,n); if(c<0) return;
#ifdef BORE_NATIVE_EP9
        if(id[c]==2&&!hzOn&&!arOn){ exAllPacks(); if(exModal)return; continue; }
#endif
        if(id[c]==0) exJournal(); else if(id[c]==1){ storyScreen(); return; } else if(id[c]==3){ static const char* const yn[2]={"KEEP FIGHTING","GIVE UP"}; if(menu(hzWar?"GIVE UP THE BATTLE?":"GIVE UP THE HORDE?",yn,2)==1){ hzEnd(3); return; } } else if(id[c]==4){ exPackScreen(XP_BASE,1); if(exModal) return; } else { exShelf(1); if(exModal) return; }
    }
}
// ---- a screen that takes over the life game (lifeModeRun plays it like the TV's clips) ----
static void exLaunch(void); static int exSpacewalk(int real); static void lnJobRun(int t);   // (lunrado.h)
static void exTakeRun(int t){
    { int need=(t==EXT_LAUNCH||t==EXT_SWTRAIN||t==EXT_SYSJOB||t==EXT_SATJOB)?XP_SPACE:t==EXT_FIGHTER?XP_FIGHT:t==EXT_GOTCHI?XP_GOTCHI:-1;   // (the spaceport's launch and spacewalk, the arcade's cabinet, the handheld: their pack must be in)
      if(need>=0&&!xpHave(need)){ exNotIn(need); hhExtraDone(); return; } }
    if(t==EXT_LAUNCH) exLaunch();
    else if(t==EXT_SWTRAIN){ if(exSpacewalk(0)){ stQEvent(QE_SPACEWALK,1); toast("TRAINING PASSED  YOU ARE READY"); } else toast("MISSION CONTROL REELED YOU IN"); }
    else if(t==EXT_FIGHTER) exModeRun(XP_FIGHT);
    else if(t==EXT_GOTCHI) exModeRun(XP_GOTCHI);
    else if(t==EXT_ARCADE) arcGameRun();
    else if(t==EXT_SYSJOB||t==EXT_SATJOB) lnJobRun(t);
    hhExtraDone();   // (the ghosts' and the cops' sprites go back into OBJ VRAM: a mode may have used it)
}
static int exSeatFree(void){ const XMs*x=exMs(); if(!x) return 0; for(int i=0;i<exTkN(x);i++) if(x->t[i].k==QK_EV&&x->t[i].a==QE_LAUNCH&&!((exTk>>i)&1)) return 1; return 0; }   // the mission booked your seat on the rocket
// ---- the player save chunk ----
static void sgEncExp(SlW*w){ exSave(); volatile u8*m=SRAM_BASE+EX_OFF; for(int i=0;i<EX_LEN;i++) slwPut(w,m[i]); }
