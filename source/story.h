// story.h - STORY MODE (NEW GAME > STORY MODE): a life with chapters, so the game is more than a sandbox. Three stories, each a start
// (who you live with and how you feel about them) and a run of chapter goals the game checks by itself (stTick, every second):
//   ROOMMATES      romance: you and a roommate you barely know: become friends, fall in love, go steady, get promoted, a child comes home
//   NEWLYWEDS      romance and family: you and your love: get promoted, save up, a child comes home, become your kid's friend, save more
//   SINGLE PARENT  family: you and your kid: get promoted, become your kid's friend, save up, have a neighbor over, get promoted again
// A finished chapter pays its story reward and 25 jenes; the next one starts. The child that comes home looks like both of you (stMixLook).
// Saved at STORY_OFF (8 bytes): 'S' 'Y', story, chapter (bit 6: an unplayed TV cutscene transition, bit 7: a neighbor came over), your partner's uid, your kid's uid, the
// promised child comes home, checksum (255 = nobody / no day).
// The household bank (households.h) keeps it with the household, so every household has its own story.
// Needs before it: house.h (hhM, hhAdd, relF), sims.h (simMoney, jobLvl, simDay), households.h, lookTrueRandom, the UI kit.
_Static_assert(OPT_OFF+3+XO_N+1<=STORY_OFF&&STORY_OFF+8<=SLOT_DIR,"the story block overlaps the options or the slot directory");
enum { STY_NONE, STY_ROOM, STY_WED, STY_PARENT, STY_SKATE, STY_HOUSE, STY_FRIEND, STY_RAGS, STY_CLIMB, STY_TOWN, STY_SECOND, STY_TVSHOW, STY_MOVEIN, STY_DROPIN, STY_TACO, STY_ICE, STY_SPARKS, STY_NINE, STY_GOODBOY, STY_FIGHT, STY_OPENH, STY_GREEN, STY_N };   // (new stories go at the END: the saved story number stays valid)
enum { SG_FRIEND, SG_LOVE, SG_STEADY, SG_JOB, SG_MONEY, SG_KID, SG_KIDFRIEND, SG_GUEST, SG_END,
    SG_SKILL, SG_TRICKS, SG_WANTS, SG_HOUSE, SG_FRIENDS, SG_BFF, SG_DAYS, SG_SCRIPT, SG_MULTI, SG_TASKS };   // SG_TASKS: the chapter's tasks (stBk), all ticked   // (SG_SCRIPT: no number to count: only a scripted cutscene ends the chapter, with stComplete)
//   TV SHOW & TELL  drama: a fallen TV judge wins her fans back in five chapters (Dancing with the Bars, Pull Yourself a Sweater, The Winner Takes It All, The Loser Has To Fall, While She's Dancing with the Stars)   // (the last seven: skill level, tricks landed, wants fulfilled, Sims in the house, friends in the house, a best friend, days since the chapter began)
typedef struct { const char* nm; u8 goal; u32 arg; } StCh;
// THE FIRST TEN STORIES (story step 4) are stories now: each chapter is a scene with a title, two lines of what is going on (stBk, the chapter
// card and the journal) and up to three TASKS (stBk) that tick off in any order and stay ticked. The tasks take you round the town and the
// game: the skate park, the lounge, the plaza, the park, old town, the arms shop and the prison; skating, the career, the phone, fights,
// friends and love. A place task can take you there from the journal (GO THERE: travel.h). The rows here are the chapter titles.
static const StCh stRoom[]={ {"THE NEW ROOMMATE",SG_TASKS,0}, {"SKATE DATE",SG_TASKS,0}, {"SOMETHING MORE",SG_TASKS,0},
    {"THE LOUNGE",SG_TASKS,0}, {"A CHILD COMES HOME",SG_KID,0}, {"THE END  A FAMILY OF YOUR OWN",SG_END,0} };
static const StCh stWed[]={ {"BILLS BILLS BILLS",SG_TASKS,0}, {"DATE NIGHT",SG_TASKS,0}, {"A CHILD COMES HOME",SG_KID,0},
    {"FAMILY DAY",SG_TASKS,0}, {"MOVING UP",SG_TASKS,0}, {"THE END  HAPPY EVER AFTER",SG_END,0} };
static const StCh stPar[]={ {"JUST US TWO",SG_TASKS,0}, {"FRESH AIR",SG_TASKS,0}, {"MONEY IS TIGHT",SG_TASKS,0},
    {"OPEN DOOR",SG_TASKS,0}, {"ONE MORE STEP",SG_TASKS,0}, {"THE END  YOU MADE IT WORK",SG_END,0} };
static const StCh stSkate[]={ {"THE DRIVEWAY",SG_TASKS,0}, {"THE SKATE PARK",SG_TASKS,0}, {"S K A T E",SG_TASKS,0},
    {"GOING PRO",SG_TASKS,0}, {"THE WHOLE TOWN WATCHING",SG_TASKS,0}, {"THE END  A TRUE SKATER",SG_END,0} };
static const StCh stHouse[]={ {"HOUSE RULES",SG_TASKS,0}, {"MAKE IT NICE",SG_TASKS,0}, {"OPEN HOUSE",SG_TASKS,0},
    {"THE OLD TOWN CROWD",SG_TASKS,0}, {"FOUR PEOPLE ONE FRIDGE",SG_TASKS,0}, {"THE END  A HOUSE FULL OF LIFE",SG_END,0} };
static const StCh stFriend[]={ {"TWO NEW FACES",SG_TASKS,0}, {"NIGHT OUT",SG_TASKS,0}, {"RIDE OR DIE",SG_TASKS,0},
    {"THE BIG HANGOUT",SG_TASKS,0}, {"DREAMS AND SAVINGS",SG_TASKS,0}, {"THE END  FRIENDS FOR LIFE",SG_END,0} };
static const StCh stRags[]={ {"NOTHING BUT A BED",SG_TASKS,0}, {"EASY MONEY",SG_TASKS,0}, {"BUSTED",SG_TASKS,0},
    {"OUT",SG_TASKS,0}, {"GOING STRAIGHT",SG_TASKS,0}, {"THE END  RICH AT LAST",SG_END,0} };
static const StCh stClimb[]={ {"FIRST DAY",SG_TASKS,0}, {"NETWORKING",SG_TASKS,0}, {"THE FIRST STEP",SG_TASKS,0},
    {"THE BIG DEAL",SG_TASKS,0}, {"CORNER OFFICE",SG_TASKS,0}, {"THE END  TOP OF THE LADDER",SG_END,0} };
static const StCh stTown[]={ {"UNPACKING",SG_TASKS,0}, {"SEE THE SIGHTS",SG_TASKS,0}, {"THE LOCALS",SG_TASKS,0},
    {"OPEN HOUSE",SG_TASKS,0}, {"THE SKATE PARK CROWD",SG_TASKS,0}, {"THE END  YOU BELONG HERE",SG_END,0} };
static const StCh stSecond[]={ {"THE COLD SHOULDER",SG_TASKS,0}, {"OLD HABITS",SG_TASKS,0}, {"FALLING AGAIN",SG_TASKS,0},
    {"PROVE IT",SG_TASKS,0}, {"A HOME WORTH IT",SG_TASKS,0}, {"THE END  WORTH FIXING",SG_END,0} };
static const StCh stTv[]={ {"DANCING WITH THE BARS",SG_MULTI,0}, {"PULL YOURSELF A SWEATER",SG_MULTI,0}, {"THE WINNER TAKES IT ALL...",SG_MULTI,0},
    {"...THE LOSER HAS TO FALL",SG_MULTI,0}, {"WHILE SHE'S DANCING WITH THE STARS",SG_MULTI,0}, {"THE END  HERE TODAY",SG_END,0} };
_Static_assert(sizeof(stTv)/sizeof(stTv[0])==6,"a story has five chapters and the END row");
// THE TEN BASE MISSIONS (MOVING IN ... THE GREEN THUMB) are stories too: the chapter rows
static const StCh stMovein[]={ {"BARE WALLS",SG_TASKS,0},{"FIRST NIGHT",SG_TASKS,0},{"KNOCK KNOCK",SG_TASKS,0},{"MAKING A LIVING",SG_TASKS,0},{"HOUSE PROUD",SG_TASKS,0},
    {"THE END  HOME SWEET HOME",SG_END,0} };
static const StCh stDropin[]={ {"THE YARD",SG_TASKS,0},{"LINKING UP",SG_TASKS,0},{"THE LOCALS",SG_TASKS,0},{"LEVELLING UP",SG_TASKS,0},{"RAMP KING",SG_TASKS,0},
    {"THE END  KING OF THE YARD",SG_END,0} };
static const StCh stTaco[]={ {"GET OUT MORE",SG_TASKS,0},{"LEG DAY",SG_TASKS,0},{"LOUNGE NIGHT",SG_TASKS,0},{"OLD TOWN EATS",SG_TASKS,0},{"A REGULAR",SG_TASKS,0},
    {"THE END  TACO TUESDAY",SG_END,0} };
static const StCh stIce[]={ {"THE DOORSTEP",SG_TASKS,0},{"MORE GUESTS",SG_TASKS,0},{"FOOD AND HUGS",SG_TASKS,0},{"THE PLAZA",SG_TASKS,0},{"BEST FRIENDS",SG_TASKS,0},
    {"THE END  NO MORE STRANGERS",SG_END,0} };
static const StCh stSparks[]={ {"EYES MEET",SG_TASKS,0},{"FIRST KISS",SG_TASKS,0},{"DATE NIGHT",SG_TASKS,0},{"MAKING IT OFFICIAL",SG_TASKS,0},{"A HOME FOR TWO",SG_TASKS,0},
    {"THE END  SPARKS FLY",SG_END,0} };
static const StCh stNine[]={ {"THE BILLS CAME",SG_TASKS,0},{"ACE THE SHIFT",SG_TASKS,0},{"THE PROMOTION",SG_TASKS,0},{"THE LOUNGE DEAL",SG_TASKS,0},{"THE NEXT STEP",SG_TASKS,0},
    {"THE END  EMPLOYEE OF THE YEAR",SG_END,0} };
static const StCh stGoodboy[]={ {"THE PET SHOP",SG_TASKS,0},{"FIRST TRICKS",SG_TASKS,0},{"ON THE RUG",SG_TASKS,0},{"WALKIES",SG_TASKS,0},{"GOOD BOY",SG_TASKS,0},
    {"THE END  BEST IN SHOW",SG_END,0} };
static const StCh stFight[]={ {"TRAINING",SG_TASKS,0},{"GUARD AND PARRY",SG_TASKS,0},{"ARMED AND READY",SG_TASKS,0},{"THE CHALLENGER",SG_TASKS,0},{"THE FINAL BELL",SG_TASKS,0},
    {"THE END  STILL STANDING",SG_END,0} };
static const StCh stOpenh[]={ {"WORD GETS AROUND",SG_TASKS,0},{"MAKE IT NICE",SG_TASKS,0},{"SOMEONE STAYS",SG_TASKS,0},{"MORE FROM OLD TOWN",SG_TASKS,0},{"FULL HOUSE",SG_TASKS,0},
    {"THE END  OPEN DOORS",SG_END,0} };
static const StCh stGreen[]={ {"NO NOTE",SG_TASKS,0},{"THE DISPENSARY",SG_TASKS,0},{"SECOND CROP",SG_TASKS,0},{"WATCH YOUR BACK",SG_TASKS,0},{"A GREEN THUMB",SG_TASKS,0},
    {"THE END  GREEN FINGERS",SG_END,0} };
// the two lines under a TV SHOW & TELL chapter on its card (what the chapter is about; nothing is counted)
static const char* const stTvBrief[5][2]={ {"HUNGOVER AND UNSTEADY  PULL YOURSELF","TOGETHER AND JUDGE THE TALENT SHOW"},
    {"TWO MONTHS ON  YOUR FANS HAVE GONE COLD","GO A WEEK WITHOUT DRINKING  I DARE YOU"},
    {"THE PAPARAZZI ARE EVERYWHERE  LOCK","THE GATEWAY  GATES AND CAMERAS"},
    {"PLAY AS MAMESY  SUPPORT MISSY'S CARE","WIN TIME FOR A MEDICAL REVIEW"},
    {"ONE MORE LIVE SHOW  ON YOUR TERMS","YOUR SISTER HELPED YOU GET HERE"} };
// THE TASKS of the first ten stories: per chapter two lines of story and up to three tasks (a SG_KID chapter has the lines and no tasks).
// A task: QK_AT a place (CT_ kind: SKATE takes a PARK + SKATE lot too), QK_HOME back home, QK_EV a life event (SE_, or a story event QE_; n = the
// least it counts, a combo's length), QK_FRIEND / LOVE / STEADY / BFF with the story's partner, QK_FRIENDS n friends, QK_MONEY, QK_JOB the career
// level, QK_SKATE the skating level, QK_LSKILL a life skill (a) at level n, QK_TRICKS / WANTS lifetime counts, QK_HOUSE Sims living here,
// QK_GUEST a neighbor over, QK_KIDFRIEND your kid's friend, QK_ROOM a room that looks great (80), QK_BUSTED the cops take you in (the story does it),
// QK_FREE out of prison again.
enum { QK_NONE, QK_AT, QK_HOME, QK_EV, QK_FRIEND, QK_LOVE, QK_STEADY, QK_BFF, QK_FRIENDS, QK_MONEY, QK_JOB, QK_SKATE, QK_LSKILL, QK_TRICKS, QK_WANTS,
       QK_HOUSE, QK_GUEST, QK_KIDFRIEND, QK_ROOM, QK_BUSTED, QK_FREE };
typedef struct { u8 k, a; u32 n; const char* nm; } StT;
typedef struct { const char* br[2]; StT t[3]; } StB;
#define T_AT(c,nm)   {QK_AT,c,0,nm}
#define T_EV(e,n,nm) {QK_EV,e,n,nm}
static const StB stBk[20][5]={
  { // ROOMMATES: Jad moves into a flatshare with Brannet
    {{"BRANNET KEEPS TO HERSELF","FOOD AND A CHAT BREAK THE ICE"},{T_EV(QE_FOOD,1,"ORDER FOOD ON THE PHONE"),{QK_FRIEND,0,0,"BECOME FRIENDS WITH BRANNET"}}},
    {{"SHE SAYS SHE SKATES BETTER","PROVE IT AT THE SKATE PARK"},{T_AT(CT_SKATE,"GO TO THE SKATE PARK"),T_EV(SE_COMBO,3,"LAND A 3 TRICK COMBO")}},
    {{"BACK HOME IT FEELS DIFFERENT","MAKE HER LAUGH  WIN HER HEART"},{T_EV(SE_LAUGH,1,"TELL A JOKE"),{QK_LOVE,0,0,"FALL IN LOVE WITH BRANNET"}}},
    {{"A FIRST REAL DATE AT THE","LOUNGE  THEN MAKE IT OFFICIAL"},{T_AT(CT_LOUNGE,"GO TO THE LOUNGE"),{QK_STEADY,0,0,"GO STEADY WITH BRANNET"}}},
    {{"JAD AND BRANNET ARE READY","A CHILD COMES HOME TOMORROW"}} },
  { // NEWLYWEDS
    {{"THE HONEYMOON IS OVER  WORK","A SHIFT  MAKE THE PLACE NICE"},{T_EV(SE_SHIFT,1,"WORK A SHIFT"),{QK_ROOM,0,0,"MAKE A ROOM LOOK GREAT"}}},
    {{"ELI MISSES GOING OUT  A CAB","TO THE LOUNGE AND SOME MUSIC"},{T_AT(CT_LOUNGE,"GO TO THE LOUNGE"),T_EV(SE_RADIO,1,"PLAY THE RADIO OR STEREO")}},
    {{"THE NURSERY IS READY","SOMEONE SMALL IS ON THE WAY"}},
    {{"A DAY AT THE PARK  THEN BE","THERE FOR YOUR KID"},{T_AT(CT_PARK,"GO TO THE PARK"),{QK_KIDFRIEND,0,0,"BECOME YOUR KID'S FRIEND"}}},
    {{"A BIGGER FAMILY NEEDS A","BIGGER PAYCHECK"},{T_EV(SE_PROMO,1,"GET A PROMOTION"),{QK_MONEY,0,100000,"EARN 100000 SIMOLEONS"}}} },
  { // SINGLE PARENT
    {{"JUNIE MISSES THE OLD HOUSE","TV TOGETHER  THEN WORK"},{T_EV(SE_TV,1,"WATCH TV"),T_EV(SE_SHIFT,1,"WORK A SHIFT")}},
    {{"A DAY AT THE PARK  YOU BOTH","COULD USE A FRIEND"},{T_AT(CT_PARK,"GO TO THE PARK"),{QK_FRIENDS,0,1,"MAKE A FRIEND"}}},
    {{"READ UP AT HOME AND ASK THE","BOSS FOR MORE"},{T_EV(SE_READ,1,"READ A BOOK"),T_EV(SE_PROMO,1,"GET A PROMOTION")}},
    {{"JUNIE WANTS COMPANY  CALL","A NEIGHBOR OVER"},{{QK_GUEST,0,0,"HAVE A NEIGHBOR OVER"},{QK_KIDFRIEND,0,0,"BECOME YOUR KID'S FRIEND"}}},
    {{"ONE MORE STEP UP THE LADDER","AND A NEST EGG FOR JUNIE"},{T_EV(SE_PROMO,1,"GET ANOTHER PROMOTION"),{QK_MONEY,0,32000,"EARN 32000 SIMOLEONS"}}} },
  { // SKATE LIFE: Dex and a board
    {{"A RAIL AND A MANUAL PAD OUT","FRONT  WARM UP AT HOME"},{T_EV(SE_GRIND,1,"GRIND A RAIL"),T_EV(SE_MANUAL,1,"DO A MANUAL"),{QK_TRICKS,0,20,"LAND 20 TRICKS IN ALL"}}},
    {{"THE LOCALS ARE WATCHING","SHOW THEM WHAT YOU GOT"},{T_AT(CT_SKATE,"GO TO THE SKATE PARK"),T_EV(SE_COMBO,4,"LAND A 4 TRICK COMBO"),T_EV(SE_WALLTAP,1,"DO A WALL TAP")}},
    {{"LETTERS ARE HIDDEN ON EVERY","LOT  GRAB ONE AND LEVEL UP"},{T_EV(SE_LETTER,1,"GRAB A SKATE LETTER"),{QK_SKATE,0,2,"REACH SKATING LEVEL 2"}}},
    {{"PRO SKATER IS YOUR JOB NOW","PUT IN A SHIFT  GET PROMOTED"},{T_EV(SE_SHIFT,1,"WORK A SHIFT"),T_EV(SE_PROMO,1,"GET A PROMOTION")}},
    {{"THE WHOLE TOWN KNOWS YOUR","NAME  PROVE IT ONE LAST TIME"},{{QK_TRICKS,0,150,"LAND 150 TRICKS IN ALL"},{QK_SKATE,0,4,"REACH SKATING LEVEL 4"}}} },
  { // HOUSEFULL: Bram and Ivan
    {{"IVAN HOGS THE TV AND EATS","YOUR FOOD  MAKE PEACE"},{T_EV(SE_TV,1,"WATCH TV"),{QK_FRIEND,0,0,"BECOME FRIENDS WITH IVAN"}}},
    {{"THE PLACE IS A MESS  BUILD","AND BUY TILL IT FEELS HOME"},{{QK_ROOM,0,0,"MAKE A ROOM LOOK GREAT"}}},
    {{"THROW THE DOORS OPEN  HAVE","THE NEIGHBORS OVER"},{{QK_GUEST,0,0,"HAVE A NEIGHBOR OVER"},{QK_FRIENDS,0,3,"MAKE 3 FRIENDS"}}},
    {{"THE FUN PEOPLE HANG OUT IN","OLD TOWN  BRING ONE HOME"},{T_AT(CT_OLDTOWN,"GO TO OLD TOWN"),{QK_HOUSE,0,4,"FILL THE HOUSE WITH 4 SIMS"}}},
    {{"FOUR PEOPLE  ONE FRIDGE","KEEP THE BILLS PAID"},{T_EV(SE_PROMO,1,"GET A PROMOTION"),{QK_MONEY,0,60000,"EARN 60000 SIMOLEONS"}}} },
  { // BEST FRIENDS: Sam, Kiki and Russ
    {{"KIKI AND RUSS JUST MOVED IN","BREAK THE ICE WITH A JOKE"},{T_EV(SE_LAUGH,1,"TELL A JOKE"),{QK_FRIEND,0,0,"BECOME FRIENDS WITH KIKI"}}},
    {{"KIKI KNOWS A PLACE  THE","LOUNGE  PLAY SOMETHING LOUD"},{T_AT(CT_LOUNGE,"GO TO THE LOUNGE"),T_EV(SE_RADIO,1,"PLAY THE RADIO OR STEREO"),{QK_FRIENDS,0,2,"MAKE 2 FRIENDS"}}},
    {{"KIKI HAD A BAD DAY  BE THE","ONE SHE CALLS"},{T_EV(SE_HUGGED,1,"GIVE A HUG"),{QK_BFF,0,0,"BE KIKI'S BEST FRIEND"}}},
    {{"EVERYONE MEETS AT THE PLAZA","THEN BACK TO YOURS"},{T_AT(CT_PLAZA,"GO TO THE PLAZA"),{QK_GUEST,0,0,"HAVE A NEIGHBOR OVER"}}},
    {{"DREAMS COME TRUE WITH","FRIENDS AROUND"},{{QK_WANTS,0,5,"FULFIL 5 WANTS IN ALL"},{QK_MONEY,0,20000,"EARN 20000 SIMOLEONS"}}} },
  { // RAGS TO RICHES: Penny, from nothing (and a night in the cells)
    {{"ONE BED  ONE FRIDGE  NO","MONEY  GET TO WORK"},{T_EV(SE_SHIFT,1,"WORK A SHIFT"),{QK_MONEY,0,12000,"EARN 12000 SIMOLEONS"}}},
    {{"A GUY AT THE ARMS SHOP HAS","A JOB FOR YOU  NO QUESTIONS"},{T_AT(CT_ARMS,"GO TO THE ARMS SHOP"),T_EV(QE_BUY,1,"BUY A WEAPON")}},
    {{"IT WAS A SETUP  THE COPS","GRAB YOU  DO YOUR TIME"},{{QK_BUSTED,0,0,"GET BOOKED"},T_EV(QE_PJOB,1,"TAKE A PRISON JOB"),T_EV(SE_RUN,1,"WORK OUT IN THE GYM")}},
    {{"SERVE YOUR DAYS  PAY BAIL","OR MAKE A RUN FOR IT"},{{QK_FREE,0,0,"GET OUT OF PRISON"},{QK_HOME,0,0,"GET BACK HOME"}}},
    {{"A CLEAN RECORD AND A REAL","JOB  THIS TIME IT PAYS"},{T_EV(SE_PROMO,1,"GET A PROMOTION"),{QK_MONEY,0,120000,"EARN 120000 SIMOLEONS"}}} },
  { // CAREER CLIMBER: Wes
    {{"A DESK  A PHONE  A FUTURE","WORK HARD AND STUDY UP"},{T_EV(SE_SHIFT,1,"WORK A SHIFT"),T_EV(SE_READ,1,"READ A BOOK")}},
    {{"EVERYONE WHO MATTERS GOES","TO THE LOUNGE  MAKE A CONTACT"},{T_AT(CT_LOUNGE,"GO TO THE LOUNGE"),{QK_FRIENDS,0,1,"MAKE A FRIEND"}}},
    {{"THE BOSS NOTICED YOU","NOW EARN IT"},{T_EV(SE_PROMO,1,"GET A PROMOTION"),{QK_MONEY,0,24000,"EARN 24000 SIMOLEONS"}}},
    {{"A CLIENT WANTS TO MEET IN","OLD TOWN  DON'T BE LATE"},{T_AT(CT_OLDTOWN,"GO TO OLD TOWN"),{QK_WANTS,0,5,"FULFIL 5 WANTS IN ALL"}}},
    {{"ONE MORE PROMOTION AND YOU","ARE THE BOSS"},{T_EV(SE_PROMO,1,"GET ANOTHER PROMOTION"),{QK_LSKILL,SK_LOGIC,3,"REACH LOGIC LEVEL 3"}}} },
  { // NEW IN TOWN: Rosa and Gwen
    {{"BOXES EVERYWHERE AND A","HOUSEMATE YOU DON'T KNOW"},{T_EV(QE_FOOD,1,"ORDER FOOD ON THE PHONE"),{QK_FRIEND,0,0,"BECOME FRIENDS WITH GWEN"}}},
    {{"TAKE A CAB ROUND TOWN  THE","PLAZA  THEN THE PARK"},{T_AT(CT_PLAZA,"GO TO THE PLAZA"),T_AT(CT_PARK,"GO TO THE PARK")}},
    {{"OLD TOWN IS WHERE THE","STORIES ARE  MEET SOMEONE"},{T_AT(CT_OLDTOWN,"GO TO OLD TOWN"),{QK_FRIENDS,0,2,"MAKE 2 FRIENDS"}}},
    {{"HAVE THE NEW FRIENDS OVER","MAYBE ONE OF THEM STAYS"},{{QK_GUEST,0,0,"HAVE A NEIGHBOR OVER"},{QK_HOUSE,0,3,"FILL THE HOUSE WITH 3 SIMS"}}},
    {{"THE SKATE PARK CROWD WANTS","TO MEET YOU  LIVE A LITTLE"},{T_AT(CT_SKATE,"GO TO THE SKATE PARK"),{QK_WANTS,0,8,"FULFIL 8 WANTS IN ALL"}}} },
  { // SECOND CHANCE: Leo and Val
    {{"VAL WON'T LOOK AT YOU","START SMALL  A JOKE  A CHAT"},{T_EV(SE_LAUGH,1,"TELL A JOKE"),{QK_FRIEND,0,0,"BECOME FRIENDS AGAIN"}}},
    {{"THE OLD CREW HANGS AT THE","PLAZA  TELL THEM YOU ARE DONE"},{T_AT(CT_PLAZA,"GO TO THE PLAZA"),T_EV(SE_FIGHT,1,"STAND UP TO SOMEONE")}},
    {{"VAL HEARD YOU WALKED AWAY","SHE IS SOFTENING"},{T_EV(SE_HUGGED,1,"GIVE A HUG"),{QK_LOVE,0,0,"FALL BACK IN LOVE"}}},
    {{"MAKE IT REAL THIS TIME AND","TAKE HER SOMEWHERE NICE"},{{QK_STEADY,0,0,"GO STEADY AGAIN"},T_AT(CT_PARK,"GO TO THE PARK")}},
    {{"A HOME WORTH COMING BACK TO","SAVE UP  MAKE IT NICE"},{{QK_MONEY,0,32000,"EARN 32000 SIMOLEONS"},{QK_ROOM,0,0,"MAKE A ROOM LOOK GREAT"}}} },
  // THE TEN BASE MISSIONS as stories (the order of STY_MOVEIN ...)
  { // MOVING IN
    {{"THE WALLS ARE BARE  AND THE","TOWN SENT 1500 TO FILL THEM"},{T_EV(QE_BOUGHT,1,"BUY SOMETHING FOR THE PLACE"),{QK_ROOM,0,0,"MAKE A ROOM LOOK GREAT"}}},
    {{"FIRST NIGHT IN THE NEW PLACE","EAT AT HOME  SLEEP IN YOUR BED"},{T_EV(SE_EAT,1,"EAT A MEAL AT HOME"),T_EV(SE_SLEEP,1,"SLEEP IN YOUR OWN BED")}},
    {{"THE NEIGHBOURS WANT A LOOK","INSIDE  SHOW OFF THE PLACE"},{{QK_GUEST,0,0,"HAVE A NEIGHBOR OVER"},{QK_FRIENDS,0,1,"MAKE A FRIEND"}}},
    {{"THE MONEY WON'T LAST  GET TO","WORK AND KEEP THE BILLS PAID"},{T_EV(SE_SHIFT,1,"WORK A SHIFT"),{QK_MONEY,0,15000,"EARN 15000 SIMOLEONS"}}},
    {{"ONE LAST PUSH  MAKE IT THE","NICEST HOUSE ON THE STREET"},{{QK_ROOM,0,0,"MAKE A ROOM LOOK GREAT"},{QK_WANTS,0,5,"FULFIL 5 WANTS IN ALL"}}} },
  { // DROP IN
    {{"A BOARD AND TWO RAMPS WERE","LEFT IN YOUR YARD  NO NOTE"},{T_EV(SE_AIR,1,"CATCH AIR OFF A RAMP"),{QK_TRICKS,0,3,"LAND 3 TRICKS IN ALL"}}},
    {{"ONE TRICK IS A FLUKE  LINK","A FEW INTO A COMBO"},{T_EV(SE_COMBO,3,"LAND A 3 TRICK COMBO"),T_EV(SE_GRIND,1,"GRIND A RAIL")}},
    {{"WORD GOT ROUND  THE LOCALS","WANT TO SEE WHAT YOU HAVE"},{T_AT(CT_SKATE,"GO TO THE SKATE PARK"),T_EV(SE_WALLTAP,1,"DO A WALL TAP")}},
    {{"THE YARD IS TOO SMALL NOW","LEVEL UP AND KEEP LANDING"},{{QK_SKATE,0,2,"REACH SKATING LEVEL 2"},{QK_TRICKS,0,40,"LAND 40 TRICKS IN ALL"}}},
    {{"EVERY KID ON THE STREET","KNOWS THE YARD  OWN IT"},{{QK_SKATE,0,3,"REACH SKATING LEVEL 3"},{QK_TRICKS,0,100,"LAND 100 TRICKS IN ALL"},{QK_FRIENDS,0,2,"MAKE 2 FRIENDS"}}} },
  { // TACO TUESDAY
    {{"THE WHOLE TOWN IS OUT THERE","AND YOU ARE HUNGRY  TACOS"},{T_AT(CT_TACO,"GO TO TACO BORE"),T_EV(SE_EAT,1,"EAT SOMETHING")}},
    {{"EARN THE TACO FIRST  THE GYM","IS RIGHT THERE"},{T_AT(CT_GYM,"GO TO THE GYM"),T_EV(SE_RUN,1,"WORK OUT IN THE GYM")}},
    {{"THE LOUNGE HAS A TACO NIGHT","AND EVERYONE WILL BE THERE"},{T_AT(CT_LOUNGE,"GO TO THE LOUNGE"),{QK_FRIENDS,0,2,"MAKE 2 FRIENDS"}}},
    {{"OLD TOWN SELLS THE BEST ONE","TELL A JOKE  MAKE A SCENE"},{T_AT(CT_OLDTOWN,"GO TO OLD TOWN"),T_EV(SE_LAUGH,1,"TELL A JOKE")}},
    {{"IT IS TUESDAY AGAIN  YOU ARE","A REGULAR NOW  HOST IT"},{{QK_GUEST,0,0,"HAVE A NEIGHBOR OVER"},T_EV(QE_FOOD,1,"ORDER FOOD FOR EVERYONE"),{QK_FRIENDS,0,4,"MAKE 4 FRIENDS"}}} },
  { // ICEBREAKER
    {{"A NEIGHBOUR STANDS AT YOUR","DOOR  BREAK THE ICE"},{T_EV(SE_LAUGH,1,"TELL A JOKE"),{QK_FRIEND,0,0,"BECOME FRIENDS WITH DEV"}}},
    {{"DEV BROUGHT TWO MORE PEOPLE","MAKE THEM FEEL WELCOME"},{{QK_GUEST,0,0,"HAVE A NEIGHBOR OVER"},{QK_FRIENDS,0,3,"MAKE 3 FRIENDS"}}},
    {{"EVERYONE IS HUNGRY AND SHY","FOOD AND A HUG HELP"},{T_EV(QE_FOOD,1,"ORDER FOOD ON THE PHONE"),T_EV(SE_HUGGED,1,"GIVE A HUG")}},
    {{"DEV WANTS TO SHOW YOU THE","PLAZA  BRING THE WHOLE CREW"},{T_AT(CT_PLAZA,"GO TO THE PLAZA"),{QK_FRIENDS,0,5,"MAKE 5 FRIENDS"}}},
    {{"THE STREET KNOWS YOUR NAME","AND DEV IS YOUR BEST FRIEND"},{{QK_BFF,0,0,"BE DEV'S BEST FRIEND"},{QK_WANTS,0,5,"FULFIL 5 WANTS IN ALL"}}} },
  { // SPARKS
    {{"SOMEBODY AT THE DOOR CAUGHT","YOUR EYE  TALK TO THEM"},{T_EV(SE_TALK,1,"HAVE A CHAT"),{QK_FRIEND,0,0,"BECOME FRIENDS WITH JUNO"}}},
    {{"THEY NOTICED YOU TOO  MAKE","THEM LAUGH  STEAL A KISS"},{T_EV(SE_LAUGH,1,"TELL A JOKE"),T_EV(SE_KISS,1,"A FIRST KISS")}},
    {{"A FIRST REAL DATE AT THE","LOUNGE  SEE WHERE IT GOES"},{T_AT(CT_LOUNGE,"GO TO THE LOUNGE"),{QK_LOVE,0,0,"FALL IN LOVE WITH JUNO"}}},
    {{"A WALK IN THE PARK  THEN","MAKE IT OFFICIAL"},{T_AT(CT_PARK,"GO TO THE PARK"),{QK_STEADY,0,0,"GO STEADY WITH JUNO"}}},
    {{"LOVE NEEDS A NICE HOME  AND","A LITTLE MONEY PUT BY"},{{QK_ROOM,0,0,"MAKE A ROOM LOOK GREAT"},{QK_MONEY,0,20000,"EARN 20000 SIMOLEONS"}}} },
  { // NINE TO FIVE
    {{"THE BILLS CAME  THE PHONE IS","FULL OF JOB OFFERS"},{T_EV(SE_SHIFT,1,"WORK A SHIFT"),{QK_MONEY,0,10000,"EARN 10000 SIMOLEONS"}}},
    {{"DO IT WELL ENOUGH AND THE","BOSS WILL NOTICE"},{T_EV(SE_ACE,1,"ACE A SHIFT"),T_EV(SE_READ,1,"READ A BOOK")}},
    {{"A PROMOTION IS ON THE TABLE","EARN IT"},{T_EV(SE_PROMO,1,"GET PROMOTED"),{QK_MONEY,0,20000,"EARN 20000 SIMOLEONS"}}},
    {{"THE LOUNGE IS WHERE DEALS GET","MADE  MAKE A CONTACT"},{T_AT(CT_LOUNGE,"GO TO THE LOUNGE"),{QK_FRIENDS,0,2,"MAKE 2 FRIENDS"}}},
    {{"ONE MORE STEP UP AND THE","DESK IS NEARLY YOURS"},{T_EV(SE_PROMO,1,"GET ANOTHER PROMOTION"),{QK_MONEY,0,40000,"EARN 40000 SIMOLEONS"}}} },
  { // GOOD BOY
    {{"A LITTLE FACE IN THE PET SHOP","WINDOW PICKED YOU"},{T_AT(CT_PETSHOP,"GO TO THE PET SHOP"),{QK_HOME,0,0,"BRING IT HOME"}}},
    {{"IT FOLLOWS YOU EVERYWHERE  IT","NEEDS TO LEARN A TRICK"},{T_EV(QE_PLEARN,1,"TEACH IT A TRICK"),{QK_WANTS,0,3,"FULFIL 3 WANTS IN ALL"}}},
    {{"SOMEBODY HAD AN ACCIDENT ON","THE RUG  MOP IT UP"},{T_EV(QE_PMOP,1,"MOP UP A PUDDLE"),{QK_FRIENDS,0,1,"MAKE A FRIEND"}}},
    {{"THE PARK IS FULL OF DOGS AND","PEOPLE  TAKE IT OUT"},{T_AT(CT_PARK,"GO TO THE PARK"),{QK_FRIENDS,0,3,"MAKE 3 FRIENDS"}}},
    {{"A PET IS FOR LIFE  SHOW IT","ALL YOU HAVE LEARNED"},{T_EV(QE_PLEARN,1,"TEACH IT ANOTHER TRICK"),{QK_WANTS,0,6,"FULFIL 6 WANTS IN ALL"}}} },
  { // FIGHT NIGHT
    {{"SOMEBODY HAS BEEN TALKING AND","NOW THEY WANT A PIECE OF YOU"},{T_AT(CT_GYM,"GO TO THE GYM"),T_EV(SE_RUN,1,"WORK OUT IN THE GYM")}},
    {{"LEARN TO GUARD AND TO PARRY","BEFORE THE BELL"},{T_EV(QE_PARRY,1,"PARRY A PUNCH"),T_EV(SE_FIGHT,1,"STAND UP TO SOMEONE")}},
    {{"THE ARMS SHOP SELLS WHAT THE","GYM CAN'T  BE READY"},{T_AT(CT_ARMS,"GO TO THE ARMS SHOP"),T_EV(QE_BUY,1,"BUY A WEAPON")}},
    {{"YOUR CHALLENGER IS ASKING","AROUND  FIND YOUR NERVE"},{T_EV(QE_KO,1,"KNOCK SOMEBODY OUT"),{QK_FRIENDS,0,2,"MAKE 2 FRIENDS"}}},
    {{"WIN OR LOSE  THE STREET WILL","TALK  KEEP YOUR HEAD UP"},{T_EV(QE_KO,1,"BEAT YOUR CHALLENGER"),{QK_MONEY,0,20000,"EARN 20000 SIMOLEONS"}}} },
  { // OPEN HOUSE
    {{"WORD GOT AROUND  THE WHOLE","STREET WANTS TO MEET YOU"},{{QK_GUEST,0,0,"HAVE A NEIGHBOR OVER"},T_EV(QE_FOOD,1,"ORDER FOOD FOR EVERYONE")}},
    {{"MAKE THE PLACE NICE FOR YOUR","GUESTS  AND MAKE FRIENDS"},{{QK_ROOM,0,0,"MAKE A ROOM LOOK GREAT"},{QK_FRIENDS,0,2,"MAKE 2 FRIENDS"}}},
    {{"SOME PEOPLE ARE WORTH KEEPING","SEE IF ONE WANTS TO STAY"},{{QK_HOUSE,0,2,"SOMEBODY MOVES IN"},{QK_FRIENDS,0,3,"MAKE 3 FRIENDS"}}},
    {{"OLD TOWN HAS MORE PEOPLE TO","MEET  BRING THEM HOME"},{T_AT(CT_OLDTOWN,"GO TO OLD TOWN"),{QK_HOUSE,0,3,"FILL THE HOUSE WITH 3 SIMS"}}},
    {{"A FULL HOUSE NEEDS A FULL","FRIDGE  KEEP THE PARTY GOING"},{{QK_HOUSE,0,4,"FILL THE HOUSE WITH 4 SIMS"},{QK_MONEY,0,30000,"EARN 30000 SIMOLEONS"}}} },
  { // GREEN THUMB
    {{"A PACKAGE OF SEEDS CAME IN THE","MAIL  NO NOTE  PLANT THEM"},{T_EV(QE_HARVEST,1,"HARVEST A PLANT"),{QK_WANTS,0,2,"FULFIL 2 WANTS IN ALL"}}},
    {{"THE DISPENSARY BUYS THE CROP","THE LEGAL WAY"},{T_AT(CT_DISP,"GO TO THE DISPENSARY"),T_EV(QE_SOLD,1,"SELL SOME OF IT")}},
    {{"THE FIRST CROP PAID FOR THE","NEXT  KEEP IT GOING"},{T_EV(QE_HARVEST,1,"HARVEST ANOTHER PLANT"),{QK_MONEY,0,15000,"EARN 15000 SIMOLEONS"}}},
    {{"WORD GETS AROUND  BE CAREFUL","WHO YOU TRUST"},{{QK_FRIENDS,0,2,"MAKE 2 FRIENDS"},T_EV(QE_SOLD,1,"SELL MORE OF IT")}},
    {{"A GARDEN THAT PAYS  THE GREEN","THUMB OF THE STREET"},{{QK_MONEY,0,40000,"EARN 40000 SIMOLEONS"},{QK_ROOM,0,0,"MAKE A ROOM LOOK GREAT"}}} },
};
#undef T_AT
#undef T_EV
static const char* stRowNm(const StCh*c){ const char*s=c->nm; return (c->goal==SG_END&&s[0]=='T'&&s[1]=='H'&&s[2]=='E'&&s[3]==' '&&s[4]=='E'&&s[5]=='N'&&s[6]=='D'&&s[7]==' '&&s[8]==' ')?s+9:s; }   // the sixth row is listed by its title alone: no THE END in front
static const StCh* const stChs[STY_N]={0,stRoom,stWed,stPar,stSkate,stHouse,stFriend,stRags,stClimb,stTown,stSecond,stTv,stMovein,stDropin,stTaco,stIce,stSparks,stNine,stGoodboy,stFight,stOpenh,stGreen};
static const u8 stLen[STY_N]={0,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6};   // (6 each: the story card and the journal have room for six rows)
static const char* const stNm[STY_N]={"","ROOMMATES","NEWLYWEDS","SINGLE PARENT","SKATE LIFE","HOUSEFULL","BEST FRIENDS","RAGS TO RICHES","CAREER CLIMBER","NEW IN TOWN","SECOND CHANCE","TV SHOW & TELL","MOVING IN","DROP IN","TACO TUESDAY","ICEBREAKER","SPARKS","NINE TO FIVE","GOOD BOY","FIGHT NIGHT","OPEN HOUSE","GREEN THUMB"};
static int stRew(int ch){ return 5000+ch*1000; }   // the pay of a chapter rises with the story: 5000, 6000, 7000 ...
static const char* const stAbout[STY_N]={"","A new roommate, and maybe more.","Just married. A family to start.","You and your kid, on your own."};
static const char* const stTag[STY_N]={"","ROMANCE","ROMANCE AND FAMILY","FAMILY","SKILL AND CAREER","FRIENDSHIP AND HOME","FRIENDSHIP","MONEY AND CAREER","CAREER AND SKILL","FRIENDSHIP AND TOWN","ROMANCE AND REPAIR","FAME AND RECOVERY","HOME AND BUILDING","SKATE AND RAMPS","TOWN AND FOOD","FRIENDSHIP","ROMANCE","MONEY AND CAREER","PETS AND FAMILY","FIGHTS AND GRIT","FRIENDSHIP AND HOME","GROWN-UPS AND PLANTS"};
static const char* const stBlurb[STY_N][3]={{0,0,0},{"Jad moves into a flatshare with","Brannet, a stranger. The town","does the rest."},
    {"Nick and Eli just got married.","Bills, date nights and a family","to start."},
    {"Mara and her girl Junie, on","their own. Make the money work,","and let people in."},
    {"Dex and a board. From the","driveway to the skate park to","a pro contract."},
    {"Bram shares with Ivan. Fix up","the place and fill it with","friends from old town."},
    {"Sam, Kiki and Russ: nights at the","lounge, the plaza, and one","true best friend."},
    {"Penny has nothing. A shady deal,","a night in the cells, then the","straight road up."},
    {"Wes has a desk and a plan. The","lounge, old town deals, and the","corner office."},
    {"Rosa just moved in with Gwen.","See every corner of town and","make it home."},
    {"Leo and Val fell out. The old","crew, the plaza, one last","chance to fix it."},
    {"A former TV judge facing the","clip that ended her career.","Repair a life, not just ratings."},
    {"The walls are bare and the town","sent 1500 simoleons. Make it","feel like home."},
    {"A board and two ramps were left","in your yard. No note. Ride","them, then ride the town."},
    {"You have been indoors far too","long. Tacos, the gym, the lounge,","and a town to eat."},
    {"A neighbour stands at your door.","Neither of you knows what to say.","Break the ice."},
    {"Somebody at the door caught your","eye, and looks like they noticed","you too."},
    {"The bills came, and the phone is","full of job offers. Work well,","get noticed, climb."},
    {"A little face in the pet shop","window picked you. Bring it home","and teach it manners."},
    {"Somebody has been talking, and now","they want a piece of you. Train,","guard, and beat them."},
    {"Word got around and the whole","street wants to meet you. Feed","them, see who stays."},
    {"A package of seeds came in the","mail with no note. Plant them,","sell the crop legally."}};
static u16 stShown;   // the chapter whose card was shown last (id*16+chapter+1): a card once per chapter
static u8 stId, stCh, stPart=255, stKid=255, stKidDay=255, stGuest;   // the story, its chapter, your partner and your kid (uids), the day the promised child comes, a guest came
#include "missyrules.h"
static u8 stTkL, stPending;   // tasks: bits 3-5 (TV: MS_DAY_255); Missy's unwatched transition scene: spare bit 6
static const StB* stBkNow(void){ return (stCh<5&&stId>=1&&stId!=STY_TVSHOW&&stId<STY_N)?&stBk[stId<STY_TVSHOW?stId-1:stId-2][stCh]:0; }   // (TV SHOW & TELL has no task rows: the ten stories after it follow the first ten)
static int stTkN(const StB*b){ int n=0; if(b) while(n<3&&b->t[n].k) n++; return n; }
static u8 stSum(volatile u8*m){ return (u8)(0x53+m[2]+m[3]*3+m[4]*5+m[5]*7+m[6]*11); }
static void stSave(void){ volatile u8*m=SRAM_BASE+STORY_OFF; m[0]='S'; m[1]='Y'; m[2]=stId; m[3]=(u8)msStatusPack(stCh,stTkL,stPending,stGuest); m[4]=stPart; m[5]=stKid; m[6]=stKidDay; m[7]=stSum(m); }
static void stLoad(void){ volatile u8*m=SRAM_BASE+STORY_OFF; stId=0; stCh=0; stPart=stKid=stKidDay=255; stGuest=0; stTkL=stPending=0;
    if(m[0]!='S'||m[1]!='Y'||m[2]>=STY_N||m[7]!=stSum(m)) return;
    stId=m[2]; stCh=(u8)msStatusChapter(m[3]); stTkL=(u8)msStatusTasks(m[3]); stPending=(u8)msStatusPending(m[3]); stGuest=(u8)msStatusGuest(m[3]); stPart=m[4]; stKid=m[5]; stKidDay=m[6]; if(stId&&stCh>=stLen[stId]) stCh=(u8)(stLen[stId]-1); }
static void stUidMap(const u8*nu,int n){   // house.h hhLoad gave the uids out again (you 0, the members 1..): the story's partner and kid move with them, in RAM and in SRAM
    volatile u8*m=SRAM_BASE+STORY_OFF; int ok=m[0]=='S'&&m[1]=='Y'&&m[2]<STY_N&&m[7]==stSum(m);
    if(stPart<n&&nu[stPart]!=255) stPart=nu[stPart]; if(stKid<n&&nu[stKid]!=255) stKid=nu[stKid];
    if(ok){ if(m[4]<n&&nu[m[4]]!=255) m[4]=nu[m[4]]; if(m[5]<n&&nu[m[5]]!=255) m[5]=nu[m[5]]; m[7]=stSum(m); }
}
static void stOff(void){ stId=0; stCh=0; stPart=stKid=stKidDay=255; stGuest=0; stTkL=stPending=0; stSave(); }   // a game without a story
static int stMember(int uid){ for(int m=0;m<hhN;m++) if(hhM[m].uid==uid) return m; return -1; }
static void stMixLook(u8*out,const u8*a,const u8*b,int stg){   // a child of a and b: every pick, slider and colour from one of them, then fitted to the age
    u8 sl[LK_N], ss=stage; for(int i=0;i<LK_N;i++){ sl[i]=look[i]; look[i]=(rnd8()&1)?a[i]:b[i]; }
    stage=(u8)stg; look[LK_BEARD]=0; fixLook(); for(int i=0;i<LK_N;i++) out[i]=look[i];
    for(int i=0;i<LK_N;i++) look[i]=sl[i];
    stage=ss;
}
static int stAddSim(const u8*lk,int stg,const char*last){   // someone moves in for the story (not the debug-code HOUSEHOLD menu): their place, -1 = full
    u8 tr[TR_N]; for(int i=0;i<TR_N;i++) tr[i]=(u8)(rnd8()%11);
    int m=hhAdd(lk,stg,stg<AG_ADULT?AS_GROW:rnd8()%AS_PICK,rnd8()&1,tr); if(m<0) return -1;
    if(last){ int k=0; for(;last[k]&&k<HH_NM-1;k++) hhM[m].last[k]=last[k]; hhM[m].last[k]=0; }
    return m;
}
static void stRel(int a,int b,int d,int l,u8 f){ relD[a][b]=relD[b][a]=(signed char)d; relL[a][b]=relL[b][a]=(signed char)l; relF[a][b]=relF[b][a]=f; }
static void stKidHome(void){   // the promised child moves in: a mix of you and your partner (or a look of their own)
    int p=stMember(stPart); u8 lk[LK_N];
    if(p>=0) stMixLook(lk,look,hhM[p].look,AG_CHILD); else { u8 st=AG_CHILD; lookTrueRandom(lk,&st); }
    lk[LK_SEX]=sexRoll();   // (a girl, a boy or neither: a surprise)
    int m=stAddSim(lk,AG_CHILD,hhPLast); if(m<0){ toast("The house is full. No room for a kid."); return; }
    famInherit(&hhM[m],hhPUid,p>=0?hhM[p].uid:255);   // (famtree.h)
    stRel(hhPUid,hhM[m].uid,50,40,RF_FRIEND); if(p>=0) stRel(hhM[p].uid,hhM[m].uid,50,40,RF_FRIEND);
    kinParent(hhPUid,hhM[m].uid); if(p>=0) kinParent(hhM[p].uid,hhM[m].uid);   // your DAUGHTER / SON / CHILD
    for(int k=0;k<hhN;k++){ hhOld[k].x0=hhOld[k].x1=0; hhOldSig[k]=0xFFFFFFFFu; }
    toast("One moment. Your kid is on the way."); hhBakeAll(); hhSave(); liveInvalidate();
    static char t[44] EWRAM_BSS; char*e=simCat(t,"YOUR "); e=simCat(e,sexWord(SW_KID,lk[LK_SEX])); *e++=' '; e=simCat(e,hhM[m].name); simCat(e," IS HOME"); toast(t);
    stKid=hhM[m].uid;   // (the kid goals are about this child)
}
// TV SHOW & TELL: every chapter is SEVERAL goals at once and ALL of them must hold at the same moment (no skating in this story: it is about getting a life back).
// The chapter clock lives in stKidDay (no kid in this story): the day the chapter began, or the day of the last RELAPSE (a puff) or COLLAPSE (faint / pass out) in the chapters that watch for them.
static const char* const stqNm[9]={"DAYS CLEAN","DAYS HOLDING ON","FRIENDS","SIMOLEONS","SIMS LIVING HERE","HAVE A NEIGHBOR OVER","FEEL HAPPY RIGHT NOW","SECURITY PIECES","PLUG PRESSURE"};
enum { TQ_CLEAN, TQ_DAYS, TQ_FRIENDS, TQ_MONEY, TQ_HOUSE, TQ_GUEST, TQ_HAPPY, TQ_SECURE, TQ_PLUG };
// TV SHOW & TELL step 4: the PLUG. Chapter 4 only. Missy lies unconscious and the hospital (Dr. Okafor) wants to pull the plug: plugV is its PRESSURE, 0 to 100.
// You are Mamesy; each 10 seconds, the care review adds two pressure without support.
// Two real friends, a happy mood, and 8k earned for hospital bills each cancel one point.
// With all three the pressure falls by one; fewer supports may still hold it steady.
// Every new day Dr. Okafor calls: the life-support bill is paid from your cash (PLUG_BILL; if you cannot, the pressure jumps). A new friend, a best friend or a promotion eases it.
// At 75 and 90 you are warned. At 100 there is ONE MORE NIGHT: one extra
// day is needed, the existing bedside progress stays intact, a deposit is
// taken and pressure drops to 50. Review use and pressure survive reloads in
// the original story memory byte; the successful appeal requires pressure <=60.
#define PLUG_START 20
#define PLUG_BILL 400
#define PLUG_OK 60
static u8 plugV=PLUG_START; static u16 plugDay=0xFFFF; static u8 plugSec, plugTen, plugNight;   // plugNight: the ONE MORE NIGHT was used (the next time the pressure hits 100 Missy dies)
typedef struct { u8 k; u32 n; } StQ;
static const StQ stqT[5][5]={
    { {TQ_GUEST,1}, {TQ_FRIENDS,1}, {TQ_MONEY,8000} },                                                   // 1 hungover: have somebody over, a friend, a little cash
    { {TQ_CLEAN,7}, {TQ_FRIENDS,2}, {TQ_HAPPY,1} },                                                                                               // 2 a week clean (a puff or a faint starts it again)
    { {TQ_HOUSE,3}, {TQ_CLEAN,4}, {TQ_MONEY,16000}, {TQ_FRIENDS,2}, {TQ_SECURE,4} },                                      // 3 a private house with a crew around you
    { {TQ_DAYS,5}, {TQ_FRIENDS,2}, {TQ_MONEY,8000}, {TQ_HAPPY,1}, {TQ_PLUG,1} },                          // 4 you are Mamesy: hold on, and keep the hospital from pulling the plug
    { {TQ_CLEAN,10}, {TQ_FRIENDS,4}, {TQ_HOUSE,4}, {TQ_MONEY,18000}, {TQ_HAPPY,1} } };                     // 5 the comeback: all of it, together
static const u8 stqN[5]={3,3,5,5,5};
// STORY MEMORY: the existing one-byte record in the household save region.
// Bits 0-1: chapter 2 slips, 2-3: chapter 3 slips, 4: ONE MORE NIGHT used,
// bits 5-7: approximate hospital review pressure (no new save offsets). Cleared at a new TV story.
#define STM_OFF 7471
static int stmGet(void){ return SRAM_BASE[STM_OFF]; }
static void stmPut(int v){ SRAM_BASE[STM_OFF]=(u8)v; }
static int stmSlips(void){ int m=stmGet(); return (m&3)+((m>>2)&3); }
// NO HEAD STARTS: a money goal counts what was EARNED since the chapter began (cash now minus the cash it began with), so money carried over from the last
// chapter (or the cash a story starts with) can never tick a goal before the chapter has asked for anything. The starting cash: 3 SRAM bytes (64 simoleon units)
// in the gap after the life stats, set when the story starts and at every new chapter; if it is ever above the cash now (an old save, another household) it
// starts again from the cash now, so a goal can lose progress there but is never met for free.
#define STB_OFF 8189
_Static_assert(LS_OFF+3+4*LS_N*LS_CH<=STB_OFF&&STB_OFF+3<=SLOT_BASE,"story.h STB_OFF: the chapter's starting cash sits in the gap after the life stats");
static long long stbGet(void){ volatile u8*m=SRAM_BASE+STB_OFF; return (long long)((u32)m[0]|((u32)m[1]<<8)|((u32)m[2]<<16))*64; }
static void stbSet(void){ long long c=(long long)simMoneyI(); if(c<0) c=0; u32 v=(u32)((c+63)/64); if(v>0xFFFFFF) v=0xFFFFFF; volatile u8*m=SRAM_BASE+STB_OFF; m[0]=(u8)v; m[1]=(u8)(v>>8); m[2]=(u8)(v>>16); }
static int stbEarned(void){ long long c=(long long)simMoneyI(), b=stbGet(); if(b>c+64){ stbSet(); b=stbGet(); } long long e=c-b; return e<0?0:e>0x7FFFFFFF?0x7FFFFFFF:(int)e; }
static void plugRemember(int v){ int old=stmGet(), next=(int)msPressurePack((unsigned)old,(unsigned)v); if(next!=old) stmPut(next); }
static void plugRestore(void){   // Events may arrive before the first hospital tick after loading SRAM.
    if(plugDay!=0xFFFF) return;
    plugDay=(u16)simDay; plugNight=(u8)msNightUsed((unsigned)stmGet());
    plugV=(u8)msPressureResume((unsigned)stmGet());
}
static void stmSlip(int ch){ int m=stmGet(), sh=ch==1?0:ch==2?2:-1; if(sh<0) return; int n=(m>>sh)&3; if(n<3) stmPut((m&~(3<<sh))|((n+1)<<sh)); }
// CONTINUITY (mission pass 2): every goal says what it means in the story, every chapter card opens with what just happened, and reaching a goal plays a
// line of the story (who calls, what changes). Same order as stqT.
static const char* const stqL[5][5]={
    {"HAVE SOMEONE OVER TO SAY SORRY TO","FRIEND WHO STILL PICKS UP","EARNED FOR THE LAWYER"},
    {"DAYS CLEAN FOR THE NETWORK","FRIENDS IN HER CORNER","FEEL LIKE HERSELF AGAIN"},
    {"SIMS UNDER HER ROOF","DAYS CLEAN WITH CAMERAS OUT","EARNED FOR THE HOUSE","FRIENDS WHO STAYED","LOCKS ON THE GATE"},
    {"DAYS AT HER BEDSIDE","FRIENDS IN HER CORNER","EARNED FOR HOSPITAL","KEEP YOUR CHIN UP",0},
    {"DAYS CLEAN","FRIENDS IN THE FRONT ROW","SIMS AT HOME","EARNED FOR THE COMEBACK","BE HAPPY. MEAN IT."} };
static const char* const stqWhy[5]={"THE MORNING AFTER THE CLIP. START SMALL.","THE OFFER: ONE CLEAN WEEK OR NO SHOW.","THE DEAL BOUGHT A HOUSE. NOW THE GATE.","SHE FELL. YOU ARE MAMESY. HOLD ON.","SHE WOKE UP. ONE MORE SHOW, DONE RIGHT."};
static const char* const stqBeat[5][5]={
    {"Mamesy came by. Coffee, no lecture.","Dex texts: Still here. Call me.","The lawyer is paid. One fire out."},
    {"Seven days. Vance calls it a start.","Two friends who don't want a clip.","She laughed today. A real one."},
    {"A full house. Nobody here alone.","Clean, with a crew camped outside.","The house is hers. Paid, not loaned.","Friends who stayed when it got ugly.","The gate locks. The phones stay out."},
    {"The days at her bedside finally count.","Friends take shifts at the bedside.","Her care is funded another week.","You find the strength to stay.","Okafor grants the review appeal."},
    {"Ten days. The longest she has gone.","Four friends. Front row, all of them.","Loud dinners at home again.","The comeback money is real.","Happy. Not for a camera."} };
static u8 stqDay(void){ u8 b=(u8)(simDay&255); return b==255?254:b; }
static void stqStartDay(void){
    stKidDay=stqDay();
    if(stId==STY_TVSHOW) stTkL=(u8)((stTkL&~MS_DAY_255)|((simDay&255)==255?MS_DAY_255:0));
}
static int stqDays(void){
    if(stKidDay==255) return 0;
    int day=stKidDay;
    if(stId==STY_TVSHOW&&day==254&&(stTkL&MS_DAY_255)) day=255;
    return ((simDay&255)-day)&255;
}
static int stqVal(const StQ*q){
    switch(q->k){
    case TQ_CLEAN: return stqDays();
    case TQ_DAYS: return (int)msDaysProgress((unsigned)stqDays(),
        stId==STY_TVSHOW&&stCh==3&&msNightUsed((unsigned)stmGet()));
    case TQ_FRIENDS: { int me=hhPUid, ex=stCh==3?(int)stKid:(int)stPart, n=0; for(int u=0;u<HU_N;u++) if(u!=me&&u!=ex&&(relF[me][u]&RF_FRIEND)) n++; return n+nrFriends(me); }   // Town friends include synced visitors once; absent Mamesy and the hospital patient remain excluded.
    case TQ_MONEY: return stbEarned();   // (earned this chapter: see stbGet)
    case TQ_HOUSE: { int n=hhN+1; if(stCh==4&&stPart!=255&&stMember(stPart)>=0) n--; return n; }
    case TQ_SECURE: { int c=secCount('n'), g=secCount('j'); return (c>2?2:c)+(g>2?2:g); }   // chapter 3: tight security = 2 SECURITY CAMERAS and 2 SECURITY GATES on the lot you are on
    case TQ_GUEST: return stGuest?1:0;
    case TQ_HAPPY: return moodState()>=MS_HAPPY;
    case TQ_PLUG: if(stId==STY_TVSHOW&&stCh==3&&stKidDay!=255) plugRestore(); return plugV<=PLUG_OK;   // chapter 4: restore before a multi-goal completion check
    }
    return 0;
}
static int stqOk(const StQ*q){ return stqVal(q)>=(int)q->n; }
static int stqDone(void){ if(stCh>=5) return 0; int n=0; for(int i=0;i<stqN[stCh];i++) n+=stqOk(&stqT[stCh][i]); return n; }
static int stqAll(void){ return stCh<5&&stqDone()==stqN[stCh]; }
static void stqText(const StQ*q,char*b){   // one goal line, b at least 44 long: "+ 5 OF 7 DAYS CLEAN" / "- 1 OF 4 FRIENDS"
    int v=stqVal(q), target=(int)q->n; char*e=slCat(b,stqOk(q)?"+ ":"- ");
    // A final night adds a bedside day; show the longer goal without erasing a day already spent.
    if(q->k==TQ_DAYS&&stId==STY_TVSHOW&&stCh==3&&msNightUsed((unsigned)stmGet())){ v=stqDays(); target++; }
    const char*nm=stqNm[q->k]; { int ix=(int)(q-&stqT[stCh][0]); if(stCh<5&&ix>=0&&ix<stqN[stCh]&&stqL[stCh][ix]) nm=stqL[stCh][ix]; }   // (the story's own words for it)
    if(q->k==TQ_GUEST||q->k==TQ_HAPPY){ slCat(e,nm); return; }
    if(q->k==TQ_PLUG){ e=slCat(e,"PLUG PRESSURE "); e=slNum(e,plugV); slCat(e," OF 60 MAX"); return; }
    if(v>target) v=target;
    e=slNum(e,v); e=slCat(e," OF "); e=slNum(e,target); e=slCat(e," "); slCat(e,nm);
}
static void stqList(int x,int y,int dy){ if(stCh>=5) return; for(int i=0;i<stqN[stCh];i++){ char b[48]; stqText(&stqT[stCh][i],b); text(x,y+i*dy,b,b[0]=='+'?RGB(10,28,12):WHITE,1); } }
static void stTvEvent(int ev){   // sims.h simEventV calls this for every game event: a puff or a collapse in chapters 2, 3 and 5 starts the clock again
    if(stId==STY_TVSHOW&&stCh==3&&stKidDay!=255&&(ev==SE_FRIEND||ev==SE_BFF||ev==SE_PROMO)){   // step 4: good news eases the hospital
        plugRestore(); int d=ev==SE_BFF?15:10; plugV=(u8)msPressureEase(plugV,(unsigned)d); plugRemember(plugV); lnote=ev==SE_PROMO?"A raise. Okafor eases off.":"A friend helps. Okafor eases."; lnoteT=90; }
    if(stId!=STY_TVSHOW||stKidDay==255||(stCh!=1&&stCh!=2&&stCh!=4)) return;
    if(ev!=SE_PIPE&&ev!=SE_FAINT&&ev!=SE_PASSOUT) return;
    stmSlip(stCh); stqStartDay(); stSave(); toast(ev==SE_PIPE?"You relapsed. The clock restarts.":"You collapsed. The clock resets.");
}
static int stValue(const StCh*c){   // the number a goal counts (-1: the goal has none)
    switch(c->goal){
        case SG_MONEY: return simMoneyI();      case SG_JOB: return jobLvl;      case SG_SKILL: return skillLvl;
        case SG_TRICKS: return simTricks;    case SG_WANTS: return simDone;   case SG_HOUSE: return hhN+1;
        case SG_DAYS: return stKidDay==255?0:((simDay&255)-stKidDay)&255;   // (the day the chapter began lives in stKidDay: no story has both this goal and a child)
        case SG_FRIENDS: { int me=hhPUid, n=0; for(int u=0;u<HU_N;u++) if(u!=me&&(relF[me][u]&RF_FRIEND)) n++; return n+nrFriends(me); }
    }
    return -1;
}
static int stDone(const StCh*c){   // is the chapter's goal met?
    int me=hhPUid, p=stMember(stPart), pu=p>=0?hhM[p].uid:-1;
    switch(c->goal){
        case SG_FRIEND: return pu>=0&&(relF[me][pu]&RF_FRIEND);
        case SG_LOVE: return pu>=0&&(relF[me][pu]&RF_LOVE);
        case SG_STEADY: return pu>=0&&(relF[me][pu]&RF_STEADY);
        case SG_JOB: return jobLvl>=c->arg;
        case SG_MONEY: return simMoney>=c->arg;
        case SG_KID: return 0;   // (an event: stTick brings the child home a day after the chapter starts)
        case SG_KIDFRIEND: { int k=stMember(stKid); return k>=0&&(relF[me][hhM[k].uid]&RF_FRIEND); }
        case SG_GUEST: return stGuest;
        case SG_SCRIPT: return 0;   // (ended by its cutscene: stComplete)
        case SG_MULTI: return stqAll();   // (TV SHOW & TELL: every goal of the chapter at once)
        case SG_TASKS: { int n=stTkN(stBkNow()); return n>0&&(stTkL&((1<<n)-1))==(1<<n)-1; }   // (every task ticked)
        case SG_BFF: return pu>=0&&(relF[me][pu]&RF_BFF);
        case SG_SKILL: case SG_TRICKS: case SG_WANTS: case SG_HOUSE: case SG_FRIENDS: case SG_DAYS: { int v=stValue(c); return v>=(int)c->arg; }
    }
    return 0;
}
// STORY MISSIONS (roadmap #4): every story chapter finished, in any life, is counted once for good (the same chapter again adds nothing). The END card of a story is not a mission,
// so a story has 5. Half of all of them (the missions of every story in the game) unlock CLOSER TO THE END and TREE-AGE IN ACTION.
// Lives in story.h (it needs STY_N). Saved in the jukebox block at JB_OFF+40: 'M' 'S', 8 bytes (a bit per mission: story-1 * 5 + chapter, room for 12 stories), the bytes xor 0x5A (appended; nothing moved).
#define SM_PER 5
_Static_assert((STY_TVSHOW-1)*SM_PER+4==54,"jbEarnedOld in main.c reads the TV SHOW chapter 5 mission bit by number");
_Static_assert(STY_TVSHOW*SM_PER<=64,"the story mission bits (8 bytes) are full: 12 stories at most");
// The ten stories after TV SHOW & TELL do not fit those 8 bytes: each keeps ONE bit (the story finished = its 5 missions) in expand.h's small block (bmDoneBits / bmDoneSet).
static int bmDoneBits(void); static void bmDoneSet(int b); static void stSeeds(void);
static int smNewDone(int story){ return story>STY_TVSHOW&&((bmDoneBits()>>(story-STY_TVSHOW-1))&1); }
static int smTotalOf(const u8*v){ int n=0; for(int i=0;i<STY_TVSHOW*SM_PER;i++) n+=(v[i>>3]>>(i&7))&1; for(int s=STY_TVSHOW+1;s<STY_N;s++) if(smNewDone(s)) n+=SM_PER; return n; }
static int jbStoryCount(int story){   // how many missions of a story are done (read only; 0 when the block is missing or damaged)
    if(story<1||story>=STY_N) return 0;
    if(story>STY_TVSHOW) return smNewDone(story)?SM_PER:0;
    volatile u8*m=SRAM_BASE+JB_OFF+40; if(m[0]!='M'||m[1]!='S') return 0;
    u8 x=0x5A; for(int i=0;i<8;i++) x^=m[2+i]; if(m[10]!=x) return 0;
    int n=0; for(int ch=0;ch<SM_PER;ch++){ int b=(story-1)*SM_PER+ch; if(b<64) n+=(m[2+(b>>3)]>>(b&7))&1; } return n;
}
static int jbStoryDone(int story,int ch){   // 1 when this mission was the one that reached half of them and songs came free
    if(story<1||story>=STY_N||ch<0||ch>=SM_PER) return 0;
    volatile u8*m=SRAM_BASE+JB_OFF+40; u8 v[8]; u8 x=0x5A;
    for(int i=0;i<8;i++){ v[i]=(m[0]=='M'&&m[1]=='S')?m[2+i]:0; x^=v[i]; }
    if(m[0]=='M'&&m[1]=='S'&&m[10]!=x) for(int i=0;i<8;i++) v[i]=0;   // a damaged block starts again
    if(story>STY_TVSHOW){ if(ch==SM_PER-1) bmDoneSet(story-STY_TVSHOW-1); }   // (a new story counts when it is finished)
    else { int b=(story-1)*SM_PER+ch; if(b<64) v[b>>3]|=(u8)(1<<(b&7)); }
    x=0x5A; for(int i=0;i<8;i++) x^=v[i];
    m[0]='M'; m[1]='S'; for(int i=0;i<8;i++) m[2+i]=v[i]; m[10]=x;
    int n=smTotalOf(v);
    if(n*2<(STY_N-1)*SM_PER) return 0;   // half of ALL the missions: it grows with every story added (21 stories = 105 missions = 53 needed)
    int a=jbUnlock(UL_CLOSER), t=jbUnlock(UL_TREE); return a|t;
}
static int rwTotal(void){   // story missions done in every life: the REWARDS category of BUY opens with this count
    volatile u8*m=SRAM_BASE+JB_OFF+40; u8 v[8], x=0x5A; int ok=m[0]=='M'&&m[1]=='S';
    for(int i=0;i<8;i++){ v[i]=ok?m[2+i]:0; x^=v[i]; }
    if(ok&&m[10]!=x) for(int i=0;i<8;i++) v[i]=0;
    return smTotalOf(v);
}
static const char* stGotP[2]; static u8 stGotN;   // what the chapter just finished unlocked (names of a REWARDS item and / or a slider pack): the CHAPTER COMPLETE card lists them
static void stGotAdd(const char*nm){ if(stGotN<2) stGotP[stGotN++]=nm; }
static void stAnnounce(void){ static char t[52] EWRAM_BSS; /* was 44: the longest banner is 44 letters plus the end mark */ char*e=slCat(t,"CHAPTER "); e=slNum(e,stCh+1); e=slCat(e,"  "); slCat(e,stChs[stId][stCh].nm); lnote=t; lnoteT=240; }
static void stComplete(void){   // the current chapter is done: pay it, open what it unlocks and start the next one (stTick calls it when the goal is met; a scripted chapter's cutscene calls it too)
    if(!stId||stCh>=stLen[stId]||stChs[stId][stCh].goal==SG_END) return;
    const StCh*c=&stChs[stId][stCh];
    if(stId==STY_TVSHOW&&(stCh==0||stCh==2||stCh==3)){   // MONEY WITH A PURPOSE: the lawyer (1), the house (3) and the hospital (4) are paid out of what the chapter earned
        static const int due[4]={8000,0,16000,8000}; simMoneyAdd(-(money_t)due[stCh]);
        simQPush(stCh==0?"THE LAWYER IS PAID":stCh==2?"THE HOUSE IS PAID FOR":"THE HOSPITAL IS PAID"); }
    simMoneyAdd(stRew(stCh)); dnaAdd(25); persSave(); simsSave();
    stGotN=0; int rwWas=rwTotal(); int slkWas=jbStoryCount(stId); if(jbStoryDone(stId,stCh)){ simQPush("MORE SCOOBY STUFF TO FIND"); simQPush("TOUCH GRASS TO FIND IT"); }   // half of all the story missions: secret songs (no names, go and look)
    if(slkWas<SM_PER&&jbStoryCount(stId)>=SM_PER){ int p=slkGift(stId); if(p>=0){ static char sg[32] EWRAM_BSS; simCat(simCat(sg,slkNm[p])," UNLOCKED"); simQPush(sg); stGotAdd(slkNm[p]); } }   // all 5 missions of this story are done: a free slider pack
    for(int j=0;j<RW_N;j++) if(rwWas<rwNeed[j]&&rwTotal()>=rwNeed[j]){ simQPush("NEW REWARD IN BUY MODE"); stGotAdd(palNm[catItems[NCAT-1][j]]); break; }
    if(c->goal==SG_DAYS||c->goal==SG_MULTI){ stKidDay=255; if(c->goal==SG_MULTI) stGuest=0; }
    stCh++; stTkL=0; stPending=(u8)(stId==STY_TVSHOW&&stCh>=1&&stCh<=5);
    if(stId==STY_TVSHOW&&stCh==3) stmPut(msPressurePack((unsigned)stmGet(),PLUG_START)); // initialize hospital pressure before first save
    stbSet(); stSave(); stAnnounce(); stShown=(u16)(stId*16+stCh+1); stModal=2;   // the CHAPTER COMPLETE card (stRunModal)
}
// TV SHOW & TELL, chapter 4 (YOU ARE MAMESY NOW): the CAST ARRIVAL and the hand-over of control.
// Cast arrival = a person the chapter needs moves in as a real Sim of the household (not only a figure in a cutscene). Here: Mamesy, Missy's sister.
// She comes with the chapter and you take over her; chapter 5 hands you back to Missy. This story has no partner and no kid, so its two story bytes hold the uids:
// stPart = Mamesy, stKid = Missy. Only the game's own switch is used (hhSwitchTo, as the HOUSEHOLD menu does). stTvWant (not saved) = 1 go to Mamesy, 2 back to Missy.
// MAMESY'S LOOK: fixed, so the game and the cutscenes (csart.h csface.h) show the same woman: a slim-average build, Missy's skin (they are sisters), long brown hair, a teal long-sleeve top, jeans.
static const u8 stMamesyLook[LK_N]={[LK_SHAPE]=0,[LK_SKIN]=1,[LK_EYES]=1,[LK_MOUTH]=1,[LK_EARS]=1,[LK_HSTYLE]=2,[LK_HCOL]=1,[LK_TOP]=0,[LK_BOT]=0,[LK_BROW]=1,[LK_NOSE]=1,[LK_CHEEK]=1,[LK_TOPSTY]=1};
static u8 stTvWant, stTvWarn;
static void stTvUidRemoved(int uid){
    if(stId!=STY_TVSHOW) return;
    int patient=stKid<HU_N&&uid==(int)stKid, sister=stPart<HU_N&&uid==(int)stPart;
    if(!patient&&!sister) return;
    // The old UID may be assigned to the next person who moves in. An
    // unfinished story cannot silently make that stranger one of its leads.
    if(stCh<5&&(patient||(sister&&stCh<4))){
        stOff(); stTvWant=stTvWarn=0; stModal=stShown=0;
        lnote=patient?"MISSY IS GONE. STORY ENDED.":"MAMESY IS GONE. STORY ENDED."; lnoteT=300;
        liveInvalidate(); return;
    }
    // Mamesy's chapter-five absence, and a completed story, need no new cast.
    if(patient) stKid=255;
    if(sister) stPart=255;
    stSave();
}
static int stTvStoryAbsentUid(int uid){ // house.h calls this before any household AI decisions
    if(stId!=STY_TVSHOW) return 0;
    if(stCh==3&&stKid!=255&&hhPUid!=(int)stKid&&uid==(int)stKid) return 1; // Missy is in hospital
    if(stCh>=4&&stPart!=255&&hhPUid!=(int)stPart&&uid==(int)stPart) return 1; // Mamesy died on Route 9
    return 0;
}
static const char* stTvStoryAbsentLabel(int uid){
    return stCh==3&&uid==(int)stKid?"IN HOSPITAL":"REMEMBERED";
}
static void stTvPatientRest(int m){ // the recovery scene is over: Missy may be controlled again
    HhSim*s=&hhM[m]; s->act=HA_IDLE; s->use=HN_FUN; s->item=0;
    s->pn=s->pi=0; s->gok=0; s->think=20; hhUp[m]=0; hhFl[m]=0;
    s->fx=(s32)hhExX*256+128; s->fy=(s32)hhExY*256+128;
}
static int stTvCan(int m){
    if(custom){ if(!stTvWarn){ stTvWarn=1; toast("REBUILD CUSTOM BODY FOR STORY CAST"); } return 0; }
    return m>=0&&!(hhM[m].act==HA_AWAY&&!hhOnOtherFloor(m));
}   // the switch would work right now (else we ask again in a second, silently)
// Reuse Mamesy when replaying in an existing household, provided she really
// is the saved protagonist's sister. Also avoids demanding an extra slot.
static int stTvMamesyMember(int patientUid){
    if(patientUid<0||patientUid>=HU_N) return -1;
    for(int k=0;k<hhN;k++){
        const char*nm="MAMESY", *name=hhM[k].name; int n=0;
        while(n<HH_NM&&nm[n]&&nm[n]==name[n]) n++;
        if(!nm[n]&&!name[n]&&kin[patientUid][hhM[k].uid]==KN_SISTER) return k;
    }
    return -1;
}
static int stTvMamesyUid(int patientUid){
    if(patientUid<0||patientUid>=HU_N) return -1;
    // The active Sim lives outside hhM. She may already be Mamesy when the
    // chapter ends, including after a save/reload of an existing household.
    if(hhPUid>=0&&hhPUid<HU_N&&kin[patientUid][hhPUid]==KN_SISTER){
        const char*nm="MAMESY", *name=hhPName; int n=0;
        while(n<HH_NM&&nm[n]&&nm[n]==name[n]) n++;
        if(!nm[n]&&!name[n]) return hhPUid;
    }
    int m=stTvMamesyMember(patientUid);
    return m>=0?hhM[m].uid:-1;
}
static void stTvControl(void){
    if(stId!=STY_TVSHOW||!stTvWant){ stTvWant=0; return; }
    if(stTvWant==1){   // chapter 4: be Mamesy
        if(stCh!=3){ stTvWant=0; return; }
        int patientUid=(int)msPatientUid((unsigned)stKid,(unsigned)hhPUid);
        if(patientUid>=HU_N){ if(!stTvWarn){ stTvWarn=1; toast("MISSY'S SAVE ID NEEDS REPAIR"); } return; }
        int patientMember=patientUid==hhPUid?-1:stMember(patientUid);
        if(patientUid!=hhPUid&&patientMember<0){
            if(!stTvWarn){ stTvWarn=1; toast("MISSY MUST BE HOME FOR THE HANDOVER"); }
            return;
        }
        int m=stPart!=255?stMember(stPart):-1;
        if(m<0&&stPart==255){ // reuse a known sister instead of duplicating cast
            int uid=stTvMamesyUid(patientUid);
            if(uid>=0){
                stPart=(u8)uid; m=stMember(uid);
                if(m>=0) stTvPatientRest(m);
                stSave();
            }
        }
        if(m<0&&hhPUid!=(int)stPart){   // the cast arrives: Mamesy, the way the cutscenes draw her (stMamesyLook)
            u8 lk[LK_N]; for(int i=0;i<LK_N;i++) lk[i]=stMamesyLook[i];
            m=stAddSim(lk,AG_ADULT,patientUid==hhPUid?hhPLast:hhM[patientMember].last);
            if(m<0){ if(!stTvWarn){ stTvWarn=1; toast("No room for Mamesy. Make some space."); } return; }
            { const char*nm="MAMESY"; int k=0; for(;nm[k]&&k<HH_NM-1;k++) hhM[m].name[k]=nm[k]; hhM[m].name[k]=0; }
            stPart=hhM[m].uid; stRel(patientUid,hhM[m].uid,70,70,RF_FRIEND|RF_BFF); kin[patientUid][hhM[m].uid]=KN_SISTER; kin[hhM[m].uid][patientUid]=KN_SISTER;
            for(int k=0;k<hhN;k++){ hhOld[k].x0=hhOld[k].x1=0; hhOldSig[k]=0xFFFFFFFFu; }
            toast("One moment. Mamesy is moving in."); hhBakeAll(); hhSave(); liveInvalidate(); stSave();
        }
        if(hhPUid!=(int)stPart){
            if(!stTvCan(m)) return;
            hhSwitchTo(m);
            if(hhPUid!=(int)stPart) return;   // it did not switch: try again later
        }
        stKid=(u8)patientUid; stTvWant=0;
        { int patient=stMember(stKid); if(patient>=0){
            HhSim*p=&hhM[patient]; p->act=HA_AWAY; p->use=HN_REST; p->item=0;
            p->pn=p->pi=0; hhUp[patient]=0;
        } } // no single frame where a newly switched comatose Missy can be selected
    } else {   // chapter 5: return to Missy, even if the player selected a different housemate
        if(stCh<4||stKid==255){ stTvWant=0; return; }
        if(hhPUid==(int)stKid){ stTvWant=0; return; }
        int m=stMember(stKid); if(m<0) return;  // never delete the pending handover
        if(hhM[m].act==HA_AWAY&&!hhUp[m]) stTvPatientRest(m);
        if(!stTvCan(m)) return;
        hhSwitchTo(m);
        if(hhPUid!=(int)stKid) return;
        stTvWant=0;
    }
    stTvWarn=0; lnote=hhPName; lnoteT=90; liveInvalidate(); camSnap=1; stSave(); hhSave();
}
// TV SHOW & TELL step 3: the PAPARAZZI. Only in chapter 3, on the ground floor of the lot you stand on. Up to PAP_MAX photographers walk in from a way off the lot
// (twFar) and close in on you, a step every 1 to 2 seconds. A SECURITY CAMERA scares them: within 4 tiles of one they back away (it films them). A SECURITY GATE is a wall they
// cannot cross, so a line of gates keeps them out. Any that get within 5 tiles of you (and are not near a camera) flash: THE PAPARAZZI SNAP YOU and a small mood hit,
// at most once every 6 seconds. Nothing is saved: they are made again when the chapter is running.
static u8 papT, papKey, papCool, papW[PAP_MAX] EWRAM_BSS, papCN, papCX[8] EWRAM_BSS, papCY[8] EWRAM_BSS;
static int papNear(int x,int y,int*cx,int*cy){   // the nearest security camera within 4 tiles of (x,y): 1 and where, else 0
    int best=99; for(int i=0;i<papCN;i++){ int d=fxAbs(x-papCX[i])+fxAbs(y-papCY[i]); if(d<=4&&d<best){ best=d; *cx=papCX[i]; *cy=papCY[i]; } }
    return best<99;
}
static int papFree(int x,int y,int me){ if(!hhWalk(x,y)) return 0; for(int i=0;i<papN;i++) if(i!=me&&papX[i]==x&&papY[i]==y) return 0; return !(x==(int)(lfx>>8)&&y==(int)(lfy>>8)); }
static void papStep(int p,int tx,int ty,int away){   // one tile toward (or away from) a target, the longer way first, the other way if blocked
    int x=papX[p], y=papY[p], dx=tx-x, dy=ty-y; if(away){ dx=-dx; dy=-dy; }
    int sx=dx<0?-1:dx>0?1:0, sy=dy<0?-1:dy>0?1:0, ax=fxAbs(dx), ay=fxAbs(dy), tryX=ax>=ay;
    for(int pass=0;pass<2;pass++,tryX=!tryX){
        if(tryX&&sx&&papFree(x+sx,y,p)){ papX[p]=(u8)(x+sx); return; }
        if(!tryX&&sy&&papFree(x,y+sy,p)){ papY[p]=(u8)(y+sy); return; } }
    int d=rnd8()&3; if(papFree(x+hhDx[d],y+hhDy[d],p)){ papX[p]=(u8)(x+hhDx[d]); papY[p]=(u8)(y+hhDy[d]); }   // boxed in: a sidestep
}
static void papTick(void){   // once per logic step (stTick)
    int on=stId==STY_TVSHOW&&stCh==2&&!curFl&&!ldead&&nbOk;
    u8 key=(u8)(nbOk?nbT.cur+1:0);
    if(!on||key!=papKey){ papN=0; papKey=key; papCN=0; papT=0; if(!on) return; }
    int px=(int)(lfx>>8), py=(int)(lfy>>8), i, cx=0, cy=0;
    if(papCool) papCool--;
    for(i=0;i<papN;i++) if(papFl[i]) papFl[i]--;
    if(++papT>=60){ papT=0;   // once a second: where the cameras are, and maybe one more photographer
        papCN=0; for(int y=0;y<MH&&papCN<8;y++) for(int x=0;x<MW&&papCN<8;x++) if(lifeMap[y][x]=='n'){ papCX[papCN]=(u8)x; papCY[papCN]=(u8)y; papCN++; }
        if(papN<PAP_MAX&&(rnd8()&1)){ int a=twFar();
            if(a>=0){ int x=a%MW, y=a/MW; if(papFree(x,y,-1)&&!papNear(x,y,&cx,&cy)){ papX[papN]=(u8)x; papY[papN]=(u8)y; papFl[papN]=0; papW[papN]=(u8)(30+(rnd8()&31)); papN++;
                if(papN==1){ lnote="Cameras outside again."; lnoteT=90; } } } } }
    for(i=0;i<papN;i++){
        int x=papX[i], y=papY[i], d=fxAbs(x-px)+fxAbs(y-py), scared=papNear(x,y,&cx,&cy);
        if(papW[i]) papW[i]--; else { papW[i]=(u8)(45+(rnd8()&45));
            if(scared) papStep(i,cx,cy,1); else if(d>2) papStep(i,px,py,0); }
        if(!scared&&d<=5&&!papFl[i]&&(rnd8()&63)==0){ papFl[i]=10;
            if(!papCool){ papCool=240; moodEvent(M_SPOOK); lnote="They got a shot of you. Ugh."; lnoteT=70; } } }
}
static void plugTick(void){   // once per logic step (stTick): the hospital's pressure in chapter 4
    int on=stId==STY_TVSHOW&&stCh==3&&stKidDay!=255;
    if(!on){ plugV=PLUG_START; plugDay=0xFFFF; plugSec=0; plugTen=0; plugNight=0; return; }
    if(++plugSec<60) return; plugSec=0;
    static const StQ qF={TQ_FRIENDS,2}, qH={TQ_HAPPY,1}, qM={TQ_MONEY,8000};
    plugRestore(); // restore before any hospital pressure changes
    int old=plugV, v=plugV;
    if((u16)simDay!=plugDay){ plugDay=(u16)simDay;   // a new day: Dr. Okafor calls about the life support
        v+=8; { static const char* const ok3[3]={"Okafor called. Bill's paid.","Bill paid. One more day.","Paid. Okafor sounds calmer."}, * const no3[3]={"You can't cover the bill.","Okafor called. No money.","Overdue bill. Okafor noticed."}; int r=rnd8()%3; if(simMoney>=PLUG_BILL){ simMoney-=PLUG_BILL; lnote=ok3[r]; } else { v+=20; lnote=no3[r]; } } lnoteT=120; }
    if(++plugTen>=10){ plugTen=0; unsigned support=(unsigned)(stqOk(&qF)+stqOk(&qH)+stqOk(&qM));
        v=(int)msPressureStep((unsigned)(v>100?100:v),support);
    }
    if(v>100) v=100;
    if(msPressureOutcome((unsigned)v,(unsigned)plugNight)==2u){ plugV=100; plugRemember(100); if(!stModal) stModal=3; return; }   // the second time there is no more night: the hospital pulls the plug (stModal 3: stRunModal0 plays the loss, then back to your last save)
    if(msPressureOutcome((unsigned)v,(unsigned)plugNight)==1u){   // one final-night extension, keep bedside progress
        v=50; if(simMoney>=1000) simMoney-=1000; plugNight=1; stmPut(stmGet()|16);
        toast("One more night. One extra day."); lnote="There won't be another one."; lnoteT=200; }
    else if(old<90&&v>=90){ static const char* const l90[3]={"Last chance. Save Missy.","She's almost out of time.","Mamesy, hurry. Please."}; lnote=l90[rnd8()%3]; lnoteT=150; }
    else if(old<75&&v>=75){ static const char* const l75[3]={"Okafor's losing patience.","Okafor won't stop hinting.","The hospital wants an answer."}; lnote=l75[rnd8()%3]; lnoteT=150; }
    plugV=(u8)v; plugRemember(v);
}
static void stTkTick(void);
static void stTick0(void){   // once per logic step in the life game: is this chapter done?
    static u8 cnt; if(!stId||++cnt<60) return; cnt=0;
    if(stCh>=stLen[stId]) return;
    for(int k=0;k<TW_N;k++) if(twOn[k]==2) stGuest=1;   // a neighbor is staying over (HAVE A NEIGHBOR OVER)
    const StCh*c=&stChs[stId][stCh];
    if(c->goal==SG_TASKS) stTkTick();
    if(c->goal==SG_END) return;
    // The story cannot finish a bedside chapter while the wrong person is being played.
    if(stId==STY_TVSHOW&&stCh==3&&(stPart==255||hhPUid!=(int)stPart)){ stTvWant=1; return; }
    if(stId==STY_TVSHOW&&stCh==4&&stKid!=255&&hhPUid!=(int)stKid){ stTvWant=2; return; }
    if(c->goal==SG_DAYS&&stKidDay==255){ u8 b=(u8)(simDay&255); stKidDay=b==255?254:b; stSave(); return; }   // the clock starts when the chapter does
    if(c->goal==SG_MULTI&&stKidDay==255){ stqStartDay(); stGuest=0; stSave(); return; }   // (the chapter clock starts with the chapter)
    if(c->goal==SG_KID){   // a day after the chapter starts the child comes home
        if(stKidDay==255){ stKidDay=(u8)((simDay+1)&255); stSave(); return; }
        if((u8)simDay!=stKidDay) return;
        stKidHome(); stKidDay=255;
    } else if(!stDone(c)) return;
    stComplete();
}
// ---- the tasks: ticked by what happens (stQEvent, from sims.h simEventV and a few spots) or by how things are (stTkTick, once a second) ----
static void stTkDone(int i,const StB*b){   // task i is done: tick it, say so
    stTkL|=(u8)(1<<i); stSave();
    static char t[44] EWRAM_BSS; char*e=simCat(t,"DONE  "); simCat(e,b->t[i].nm); lnote=t; lnoteT=150; sfxPlay(SFX_STICK);
}
static void exQEvent(int ev,int v);   // expand.h: the packs' missions hear every event too
static void stQEvent(int ev,int v){   // a life event or a story event (QE_): ticks a task that waits for it
    exQEvent(ev,v);
    if(!stId||stCh>=stLen[stId]||stChs[stId][stCh].goal!=SG_TASKS) return;
    const StB*b=stBkNow(); int n=stTkN(b);
    for(int i=0;i<n;i++){ const StT*t=&b->t[i]; if(!(stTkL>>i&1)&&t->k==QK_EV&&t->a==ev&&v>=(int)t->n) stTkDone(i,b); }
}
static int stTkNow(const StT*t){   // is a task's state met right now? (QK_EV only ticks on its event)
    int me=hhPUid, p=stMember(stPart), pu=p>=0?hhM[p].uid:-1;
    switch(t->k){
    case QK_AT: return trvHere(t->a);
    case QK_HOME: return !nbOk||nbT.cur==nbT.home;
    case QK_FRIEND: return pu>=0&&(relF[me][pu]&RF_FRIEND);
    case QK_LOVE: return pu>=0&&(relF[me][pu]&RF_LOVE);
    case QK_STEADY: return pu>=0&&(relF[me][pu]&RF_STEADY);
    case QK_BFF: return pu>=0&&(relF[me][pu]&RF_BFF);
    case QK_FRIENDS: { int n=0; for(int u=0;u<HU_N;u++) if(u!=me&&(relF[me][u]&RF_FRIEND)) n++; return n+nrFriends(me)>=(int)t->n; }
    case QK_MONEY: return stbEarned()>=(int)t->n;   // (earned since the chapter began: no head start from the cash you came in with)
    case QK_JOB: return jobLvl>=(int)t->n;
    case QK_SKATE: return skillLvl>=(int)t->n;
    case QK_LSKILL: return skLvl(t->a)>=(int)t->n;
    case QK_TRICKS: return simTricks>=t->n;
    case QK_WANTS: return simDone>=t->n;
    case QK_HOUSE: return hhN+1>=(int)t->n;
    case QK_GUEST: return stGuest;
    case QK_KIDFRIEND: { int k=stMember(stKid); return k>=0&&(relF[me][hhM[k].uid]&RF_FRIEND); }
    case QK_ROOM: return sRoom>=80;
    case QK_FREE: return !prDays&&!prIn();
    }
    return 0;
}
static void stTkTick(void){   // once a second while a chapter of tasks runs
    const StB*b=stBkNow(); int n=stTkN(b);
    for(int i=0;i<n;i++){ const StT*t=&b->t[i]; if(stTkL>>i&1) continue;
        if(t->k==QK_BUSTED){   // the story's arrest: the cops take you in (the prison's own booking), then this ticks once you are inside
            if(prIn()){ stTkDone(i,b); continue; }
            if(prGo||ldead) continue;   // (already on the way)
            if(prDays||!prBook()){ stTkDone(i,b); continue; }   // (no town or no room for a prison: the story goes on without it)
            moodEvent(M_HURT_BIG); sfxPlay(SFX_HIT); lnote="BUSTED  IT WAS A SETUP"; lnoteT=120; continue; }
        if(t->k!=QK_EV&&stTkNow(t)) stTkDone(i,b); }
}
static int stTkPlace(int*ct){   // the place the chapter still wants you at (*ct = its kind; -2 = home). 0 = none
    const StB*b=(stId&&stCh<stLen[stId]&&stChs[stId][stCh].goal==SG_TASKS)?stBkNow():0; int n=stTkN(b);
    for(int i=0;i<n;i++){ if(stTkL>>i&1) continue; if(b->t[i].k==QK_AT){ *ct=b->t[i].a; return 1; } if(b->t[i].k==QK_HOME&&nbOk&&nbT.cur!=nbT.home){ *ct=-2; return 1; } }
    return 0;
}
static void stPlaces(void){   // a chapter starts: every place it sends you to is in the town (a town without a lounge gets one)
    const StB*b=(stId&&stCh<stLen[stId]&&stChs[stId][stCh].goal==SG_TASKS)?stBkNow():0; int n=stTkN(b);
    for(int i=0;i<n;i++) if(b->t[i].k==QK_AT) trvPlace(b->t[i].a);
}
static void stTkList(int x,int y,int dy){   // the tasks of the chapter, ticked: "+ GO TO THE SKATE PARK" / "- LAND A 3 TRICK COMBO"
    const StB*b=stBkNow(); int n=stTkN(b);
    for(int i=0;i<n;i++){ int ok=stTkL>>i&1; char l[48]; char*e=slCat(l,ok?"+ ":"- "); slCat(e,b->t[i].nm); text(x,y+i*dy,l,ok?RGB(10,28,12):WHITE,1); }
}
static const char* stqWhyNow(void){   // the chapter card's first line, coloured by what happened before
    int sl=stmSlips(), m=stmGet();
    if(stCh==2&&(m&3)) return "THE DEAL CAME ANYWAY. VANCE KNOWS.";
    if(stCh==3&&sl>=2) return "SHE FELL. THE SLIPS CAUGHT UP. HOLD ON.";
    if(stCh==4&&(m&16)) return "ONE NIGHT FROM GONE. SHE WOKE UP.";
    if(stCh==4&&!sl) return "SHE WOKE UP CLEAN. ONE MORE SHOW.";
    return stqWhy[stCh];
}
static const char* stqBeatNow(int i){   // a goal's story line, coloured by what happened before
    int sl=stmSlips(), m=stmGet();
    if(stCh==4&&i==0) return sl?"Ten days. Longer than any stretch before.":"Ten days. Clean since that first week.";
    if(stCh==3&&i==0&&sl) return "Five days. You stop counting her slips.";
    if(stCh==4&&i==1&&(m&16)) return "Four friends. Okafor sends flowers too.";
    if(stCh==2&&i==1&&(m&3)) return "Clean with cameras out. Vance hates it.";
    return stqBeat[stCh][i];
}
static void stqBeatTick(void){   // a goal reached for the first time this chapter: its line of the story (goals already met when the chapter or the game starts stay quiet)
    static u8 ch=255, got; static u16 id=0xFFFF; if(stId!=STY_TVSHOW||stCh>=5||stKidDay==255){ ch=255; return; }
    u8 now=0; for(int i=0;i<stqN[stCh];i++) if(stqOk(&stqT[stCh][i])) now|=(u8)(1<<i);
    if(ch!=stCh||id!=stId){ ch=(u8)stCh; id=(u16)stId; got=now; return; }
    u8 nw=(u8)(now&~got); if(!nw) return; got|=nw;
    for(int i=0;i<stqN[stCh];i++) if((nw>>i)&1){ lnote=stqBeatNow(i); lnoteT=150; sfxPlay(SFX_POP); break; }
}
static void stTick(void){ { static u8 bt; if(++bt>=45){ bt=0; stqBeatTick(); } } papTick(); plugTick(); stTick0(); if(stTvWant&&stId==STY_TVSHOW){ static u8 tc; if(++tc>=60){ tc=0; stTvControl(); } } }   // (TV SHOW & TELL: keep asking while the hand-over is waiting)
static void stFix(void);
static void stEnter(void){ stLoad(); stFix(); if(stId==STY_TVSHOW&&stCh==3&&stKidDay!=255){ plugDay=0xFFFF; plugSec=plugTen=0; plugRestore(); } if(stId){
        if(stId==STY_TVSHOW){
            int unavailable=stCh==3?stKid:stCh>=4?stPart:255;
            if(unavailable!=255&&hhPUid!=unavailable){ int m=stMember(unavailable);
                if(m>=0){ hhM[m].act=HA_AWAY; hhUp[m]=0; }
            }
        } // hide the absent sister before the first rendered frame
        stAnnounce();
        if(stPending&&stId==STY_TVSHOW){ stShown=(u16)(stId*16+stCh+1); stModal=2; }  // a save/reload must not silently skip Missy's ending scenes
        else if(stShown!=(u16)(stId*16+stCh+1)){ stShown=(u16)(stId*16+stCh+1); stModal=1; }
    } }   // (a chapter card once per chapter and power on)   // entering the life game: the current goal on the top bar
// ---- the look: Sims 2 / Life Stories panels (the pieces live in main.c next to HOW TO PLAY) ----
static void s2rr(int x,int y,int w,int h,u16 c); static void s2grad(int x,int y,int w,int h,int r0,int g0,int b0,int r1,int g1,int b1);
static void s2pill(int x,int y,int w,const char*s);
static void stBack(const char*title,int cnt){   // the backdrop, the frame, the title bar
    objHideAll();
    s2grad(0,0,SW,SH,1,4,10,2,9,17);
    for(int y=0;y<SH;y+=8) for(int x=(y&8)?4:0;x<SW;x+=8) rect(x,y,1,1,RGB(3,9,17));
    s2rr(1,1,238,158,RGB(10,20,30)); s2rr(2,2,236,156,RGB(2,6,13));
    s2grad(3,3,234,14,8,18,28,3,10,19); rect(3,17,234,1,RGB(14,26,31));
    text(11,7,title,WHITE,1);
}
static void stIcon(int s,int x,int y,int sc,u16 c){   // a little picture per story: a heart, a ring, a parent with a kid (9 x 8 pixels, drawn big)
    static const char* const pic[STY_N][8]={{0},
      {".XX...XX.","XXXX.XXXX","XXXXXXXXX","XXXXXXXXX",".XXXXXXX.","..XXXXX..","...XXX...","....X...."},
      {"....X....","...XXX...","....X....","..XXXXX..",".X.....X.",".X.....X.",".X.....X.","..XXXXX.."},
      {".XX......",".XX......","XXXX.....","XXXX.XX..",".XX..XX..",".XX.XXXX.",".XX..XX..","XXXX.X.X."},
      {".........",".........","XXXXXXXXX",".XXXXXXX.",".........",".XX...XX.",".XX...XX.","........."},
      {"....X....","...XXX...","..XXXXX..",".XXXXXXX.","XXXXXXXXX","XX.XXX.XX","XX.XXX.XX","XXXXXXXXX"},
      {".XX...XX.",".XX...XX.","XXXX.XXXX","XXXX.XXXX",".XX...XX.",".XX...XX.",".X.X.X.X.",".X.X.X.X."},
      {"..XXXXX..",".XXXXXXX.","XXXX.XXXX","XXX...XXX","XXXX.XXXX","XXXXXXXXX",".XXXXXXX.","..XXXXX.."},
      {"......XX.","......XX.","....XXXX.","....XX...","..XXXX...","..XX.....","XXXX.....","XXXX....."},
      {"XXXXXXX..","XXXXXXXX.","XXXXXXX..","....X....","....X....","....X....","....X....","...XXX..."},
      {".XX...XX.","XXXX.XXXX","XXXXX.XXX","XXXX.XXXX",".XXX.XXX.","..XX.XX..","...XXX...","....X...."},
      {"X.......X",".X.....X.","XXXXXXXXX","X.......X","X...X...X","X.......X","XXXXXXXXX",".X.....X."},
      {"....X....","...XXX...","..XXXXX..",".XXXXXXX.","XXXXXXXXX",".XX.X.XX.",".XX.X.XX.",".XXXXXXX."},
      {".........",".........",".......XX","......XXX",".....XXXX","...XXXXXX","..XXXXXXX","XXXXXXXXX"},
      {".........","..XXXXX..",".X.X.X.X.","X.X.X.X.X","X.X.X.X.X","XX.X.X.XX","XXXXXXXXX","........."},
      {"XXXXXXXXX","X.......X","X.XXXXX.X","X.......X","XXXXXXXXX","..XX.....","..X......","........."},
      {"....X....","....X....","X..XXX..X",".XXXXXXX.","..XXXXX..",".XXXXXXX.","XXX...XXX","XX.....XX"},
      {"...XXX...","...X.X...","XXXXXXXXX","XXXXXXXXX","XXXX.XXXX","XXXXXXXXX","XXXXXXXXX","........."},
      {"X..X.X..X","X..X.X..X",".X.....X.","...XXX...","..XXXXX..","..XXXXX..","...X.X...","........."},
      {".XXXXXX..","XXXXXXXX.","XXXXXXXXX","XXXXXXXXX",".XXXXXXX.","..XXXXX..","..XXXXX..","..XXXXX.."},
      {"XXXXXXX..","X.....XX.","X.....X.X","X...X.X.X","X.....X.X","X.....X.X","X.....XX.","XXXXXXX.."},
      {"......XXX","....XXXXX","..XXXXXX.",".XXXXXX..","XXXXXX...","XXXX.....","X.X......","X........"}};   // SECOND CHANCE: a cracked heart; TV SHOW & TELL: a television; then the ten base-mission stories
    for(int r=0;r<8;r++) for(int q=0;q<9;q++) if(pic[s][r][q]=='X') rect(x+q*sc,y+r*sc,sc,sc,c);
}
static void stSparkle(u32 cnt,int x0,int y0,int w,int h){   // a few twinkling pixels (a cheap celebration)
    for(int i=0;i<10;i++){ u32 h1=(u32)(i*2654435761u)>>8; int x=x0+(int)(h1%(u32)w), y=y0+(int)((h1>>9)%(u32)h); int ph=(int)((cnt>>2)+(u32)i*5)&15;
        if(ph<4){ u16 c=ph<2?RGB(31,30,18):RGB(24,22,8); rect(x,y,1,1,c); if(ph==1){ rect(x-1,y,3,1,c); rect(x,y-1,1,3,c); } } }
}
// the chapter goal's progress as text (only the goals that have a number)
static int stProg(const StCh*c,char*b){
    if(c->goal==SG_MULTI){ if(stCh>=5) return 0; char*e=slNum(b,stqDone()); e=slCat(e," OF "); slNum(e,stqN[stCh]); return 1; }
    int v=stValue(c), of=c->arg; if(v<0) return 0;
    if(v>of) v=of;
    char*e=slNum(b,v); e=slCat(e," OF "); slNum(e,of); return 1;
}
static int storyPick(void); static void storySetup(int s);   // (below)
static void storyJoin(void){   // floors step 10: pause menu > STORY with no story: pick one for the life you are living now (nobody is wiped; the new housemate or kid just moves in)
    int s=storyPick(); if(!s) return;
    if(s==STY_TVSHOW&&custom){ toast("MISSY STORY NEEDS A STANDARD SIM BODY"); return; } // mandatory cast switches cannot use hand-built geometry
    int need=(s==STY_ROOM||s==STY_WED||s==STY_PARENT||s==STY_SECOND||s==STY_HOUSE||s==STY_TOWN||s==STY_ICE||s==STY_SPARKS||s==STY_TVSHOW)?1:s==STY_FRIEND?2:0;   // Sims the story brings in
    if(s==STY_TVSHOW&&stTvMamesyMember(hhPUid)>=0) need=0; // an existing sister needs no extra household slot
    if(hhN+need>HH_MAX){ toast("Too many people home for that story."); return; }
    static const char* const yn[2]={"START THIS STORY","NOT NOW"}; if(menu(stNm[s],yn,2)!=0) return;
    money_t money=simMoney; storySetup(s); if(s==STY_RAGS) simMoney=money;   // (RAGS TO RICHES keeps your money here: a new life is the way to start it poor)
    stEnter();   // the first chapter card
}
static void stqPage(void){   // the journal page of TV SHOW & TELL (L R): what this chapter asks, live
    if(stCh>=5){ text(14,23,"THE END, IS HERE TODAY",GOLD,1); return; }
    text(14,23,stChs[stId][stCh].nm,GOLD,1);
    text(14,34,stTvBrief[stCh][0],RGB(20,26,31),1); text(14,43,stTvBrief[stCh][1],RGB(20,26,31),1);
    rect(14,54,212,1,RGB(14,26,31)); text(14,58,"ALL OF THESE AT THE SAME TIME",RGB(17,29,31),1);
    stqList(14,70,10);
    if(stCh==2&&hhN>=HH_MAX&&stTvMamesyUid((int)msPatientUid((unsigned)stKid,(unsigned)hhPUid))<0) text(14,124,"MAMESY NEEDS A FREE HOUSEHOLD SLOT",RGB(31,20,22),1);
    else if(stCh==3) text(14,124,"AS MAMESY  KEEP PRESSURE 60 OR LESS",RGB(17,29,31),1);
    else if(stCh==1||stCh==2||stCh==4) text(14,124,"A PUFF OR A FAINT STARTS THE CLOCK AGAIN",RGB(31,20,22),1);
    text(14,136,"L OR R  BACK TO THE STORY",RGB(12,18,24),1);
}
static void stTkPage(void){   // the journal page of the first ten stories (L R): this chapter's story and its tasks, live
    if(stCh>=stLen[stId]-1){ text(14,23,"THE END",GOLD,1); text(14,36,"YOUR STORY GOES ON  KEEP PLAYING",WHITE,1); return; }
    const StCh*c=&stChs[stId][stCh]; const StB*b=stBkNow();
    { char t[56]; char*e=slCat(t,"CHAPTER "); e=slNum(e,stCh+1); e=slCat(e,"  "); slCat(e,c->nm); text(14,23,t,GOLD,1); }
    if(b){ text(14,36,b->br[0],RGB(20,26,31),1); text(14,45,b->br[1],RGB(20,26,31),1); }
    rect(14,56,212,1,RGB(14,26,31));
    if(c->goal==SG_TASKS){ text(14,60,"DO ALL OF THESE  IN ANY ORDER",RGB(17,29,31),1); stTkList(14,72,11); }
    else if(c->goal==SG_KID) text(14,60,"A CHILD COMES HOME TOMORROW",RGB(17,29,31),1);
    { int ct; if(stTkPlace(&ct)){ text(14,112,"A TAKES YOU THERE  OR CALL A CAB",RGB(17,29,31),1); text(14,121,"ON THE PHONE",RGB(17,29,31),1); } }
    text(14,136,"L OR R  MORE PAGES",RGB(12,18,24),1);
}
static void rwPage(void){   // the REWARDS page of the journal (L R): what the story missions open in BUY mode, and the creator slider packs
    int tot=rwTotal(); char b[44]; char*e=slNum(b,tot); e=slCat(e," OF "); e=slNum(e,(STY_N-1)*SM_PER); slCat(e," STORY MISSIONS DONE");
    text(14,23,b,GOLD,1); text(14,33,"MISSIONS COUNT IN EVERY LIFE",RGB(17,29,31),1);
    for(int j=0;j<RW_N;j++){ int y=46+j*14, nd=rwNeed[j], open=sUnlock||tot>=nd;
        if(open){ rect(10,y+1,10,8,RGB(5,18,7)); rect(11,y+2,8,6,RGB(8,26,10)); text(12,y+2,"+",WHITE,1); } else { rect(10,y+1,10,8,RGB(7,14,22)); rect(11,y+2,8,6,RGB(2,6,13)); }
        text(25,y+2,palNm[catItems[NCAT-1][j]],open?RGB(10,22,12):WHITE,1);
        if(open) text(231-tw("OPEN",1),y+2,"OPEN",RGB(10,22,12),1); else { char*f=slNum(b,nd); slCat(f," MISSIONS"); text(231-tw(b,1),y+2,b,GOLD,1); } }
    text(14,106,"FINISH ALL 5 MISSIONS OF A STORY",WHITE,1); text(14,115,"FOR A FREE CREATOR SLIDER PACK",WHITE,1);
    { int n=0; for(int i=0;i<NSLK;i++) n+=(sUnlock||(slkUl>>i&1))?1:0; char*f=slNum(b,n); f=slCat(f," OF "); f=slNum(f,NSLK); slCat(f," SLIDER PACKS OPEN"); text(14,125,b,RGB(17,29,31),1); }
    text(14,136,"L OR R  BACK TO THE STORY",RGB(12,18,24),1);
}
static void storyScreen(void){   // pause menu > STORY: the story journal, a chapter timeline (no story yet: A picks one for this life)
    int pg=0;   // 0 the story, 1 the REWARDS list (L R)
    u16 prev=keyNow(); u32 cnt=0, lt=~0u;
    for(;;){
        u16 k=keyNow(), pr=k&~prev; prev=k; cnt++;
        if(pr&(K_L|K_R|K_LEFT|K_RIGHT)){ pg=(pg+1)%(stId?3:2); lt=~0u; }
        { int ct; if(stId&&(pr&K_A)&&stTkPlace(&ct)){ int lot=ct==-2?nbT.home:trvPlace(ct); if(lot>=0&&trvGo(lot)){ sfxPlay(SFX_CASH); toast("THE CAB IS HERE"); } else if(lot<0) toast("NO SUCH PLACE IN TOWN"); return; } }   // GO THERE (travel.h)
        if(!stId&&!pg&&(pr&K_A)){ storyJoin(); prev=keyNow(); lt=~0u; if(stId) stModal=0; continue; }   // (the card is shown now by the journal itself: no second one when you close it)
        if(pr&(K_A|K_B|K_START)) return;
        if(!pr&&(cnt>>3)==lt){ vsync(); continue; }   // idle: the picture on the screen is still right (the whole backdrop used to be redrawn every frame, so taps landed between polls and were lost)
        lt=cnt>>3;
        stBack(pg==2?"THIS CHAPTER":pg?"REWARDS":stId?"STORY JOURNAL":"STORY",(int)cnt);
        if(pg==2){ if(stId==STY_TVSHOW) stqPage(); else stTkPage(); } else if(pg) rwPage(); else
        if(!stId){
            s2rr(8,24,224,60,RGB(10,20,30)); s2rr(9,25,222,58,RGB(2,6,13));
            text(16,32,"NO STORY RIGHT NOW",GOLD,1); text(16,46,"PICK ONE FOR THIS LIFE WITH A",WHITE,1); text(16,56,"OR PLAY  NEW GAME  STORY MODE",RGB(17,29,31),1);
            text(16,70,"TWENTY ONE STORIES  SIX CHAPTERS",RGB(20,24,28),1);
        } else {
            int n=stLen[stId]-1, rows=stLen[stId];   // (n = the five chapters you count: CHAPTER x OF 5 and the bar; rows = all six, the sixth is the story's title)
            stIcon(stId,9,21,2,RGB(31,20,22));   // the story's picture, its name and kind, and how far you are
            text(32,21,stNm[stId],GOLD,1); text(32,30,stTag[stId],RGB(17,29,31),1);
            { char b[24]; char*e=slCat(b,"CHAPTER "); e=slNum(e,stCh+1>n?n:stCh+1); e=slCat(e," OF "); slNum(e,n); text(233-tw(b,1),21,b,WHITE,1);
              int bw=84, fx=233-bw; rect(fx-1,31,bw+2,7,RGB(14,26,31)); rect(fx,32,bw,5,RGB(3,5,9)); int f=bw*(stCh>n-1?n-1:stCh)/(n>1?n-1:1); if(f>bw) f=bw; if(f>0){ s2grad(fx,32,f,5,10,26,12,6,18,8); rect(fx,32,f,1,RGB(18,31,20)); } }
            for(int i=0;i<rows;i++){ int y=44+i*13, st=i<stCh?2:i==stCh?1:0; const StCh*c=&stChs[stId][i];
                if(i+1<rows) rect(14,y+9,2,4,st==2?RGB(8,26,10):RGB(7,14,22));   // the line down to the next chapter
                if(st==2){ rect(10,y+1,10,8,RGB(5,18,7)); rect(11,y+2,8,6,RGB(8,26,10)); text(12,y+2,"+",WHITE,1); }   // done: a green tick
                else if(st==1){ int g=(cnt>>3)&1; rect(10,y+1,10,8,g?RGB(31,26,6):RGB(24,19,3)); rect(11,y+2,8,6,RGB(3,5,9)); rect(13,y+4,4,2,GOLD); }   // now: a gold blinking ring
                else { rect(10,y+1,10,8,RGB(7,14,22)); rect(11,y+2,8,6,RGB(2,6,13)); }
                if(st==1){ s2grad(23,y,208,11,6,16,26,3,9,17); }
                text(25,y+2,stRowNm(c),st==2?RGB(10,22,12):st==1?WHITE:RGB(12,18,24),1);
                if(st==1){ char b[16]; if(stProg(c,b)) text(231-tw(b,1),y+2,b,GOLD,1); }
                else if(c->goal!=SG_END){ char b[12]; char*e=slCat(b,"+"); slNum(e,stRew(i)); text(231-tw(b,1),y+2,b,st==2?RGB(10,22,12):RGB(12,18,24),1); } }   // what each chapter pays
        }
        { int ct; if(stId&&stTkPlace(&ct)){ char b[34]; char*e=slCat(b,"A GO TO "); slCat(e,ct==-2?"HOME":ctNm[ct]); int w=tw(b,1)+10; s2pill(5,147,w,b); s2pill(9+w,147,tw("B BACK",1)+10,"B BACK"); }
          else if(stId) s2pill(5,147,60,"A OR B BACK"); }
        if(!stId){ int pw=tw("A PICK A STORY",1)+10; s2pill(5,147,pw,"A PICK A STORY"); s2pill(9+pw,147,tw("B BACK",1)+10,"B BACK"); }
        { int ct; if(stId&&!stTkPlace(&ct)){ char b[34]; int tot=0; for(int i=0;i<stCh;i++) tot+=stRew(i); char*e=slCat(b,"EARNED "); e=slNum(e,tot); slCat(e," SIMOLEONS"); s2pill(69,147,tw(b,1)+10,b); } }
        present();
    }
}
// CHAPTER 4 LOST: the plug pressure hit 100 with no night left. Missy dies (cutscene 6), a FAILED card says what happens, then play ends and the LAST SAVE FILE comes back:
// sgDiscard=2 makes sgLeaveSave (savegame.h) reload the file even with AUTO saving. No save file yet (sgPid 0): nothing to go back to, so the chapter starts over where you stand.
static void stPlugLose(void){
    csStoryMemory=(u8)stmGet(); csPlay(6); plugV=PLUG_START; plugDay=0xFFFF; plugSec=plugTen=0; plugNight=0;
    int back=sgPid!=0; u16 prev=keyNow(); u32 cnt=0;
    for(;;){
        u16 k=keyNow(), pr=k&~prev; prev=k; cnt++;
        if(pr&(K_A|K_B|K_START)) break;
        stBack("CHAPTER 4  TOO LATE",(int)cnt);
        s2rr(8,22,224,116,RGB(16,27,31)); s2rr(9,23,222,114,RGB(2,6,13)); s2grad(10,24,220,112,3,9,19,1,4,10);
        stIcon(stId,16,32,4,RGB(31,20,22));
        text(60,30,stNm[stId],GOLD,1); text(60,40,"...THE LOSER HAS TO FALL",RGB(17,29,31),1);
        text(18,62,"She's gone.",RGB(31,8,8),2);
        text(18,84,"The hospital pulled the plug.",WHITE,1);
        text(18,98,back?"Deep breath. Back to your save.":"Deep breath. Let's try again.",RGB(20,26,31),1);
        if(back) text(18,110,"Whatever you did since is lost.",RGB(20,26,31),1);
        s2pill(5,147,40,"A OK");
        present();
    }
    if(back) sgDiscard=2; else {
        // There is no player file to restore. Reset the saved review state too,
        // or plugRestore immediately brings back terminal pressure and no reprieve.
        stmPut(msPressurePack((unsigned)stmGet()&~MS_ONE_MORE_NIGHT,PLUG_START));
        stqStartDay(); stGuest=0; stSave(); toast("No save to go back to. Try again.");
    }
}
// the chapter cards: CHAPTER n (a chapter starts) and CHAPTER COMPLETE (a chapter was done). Shown by lifeModeRun like the pause menu.
static void stRunModal0(void){
    int kind=stModal; stModal=0; if(!stId) return;
    if(kind==3){ stPlugLose(); return; }   // (chapter 4 lost)
    if(stId==STY_TVSHOW&&kind==1&&stCh==0&&stKidDay==255){ stmPut(0); stbSet(); csPlay(7); stqStartDay(); stGuest=0; stSave(); sgDirty=1; }   /* cutfix: unsaved until the game is saved */   // a brand new TV SHOW & TELL: the night it all started plays once, before chapter 1 (the chapter clock starts here, which is also what stops it playing again)
    if(stId==STY_TVSHOW&&kind==2&&stCh>=1&&stCh<=5){   // the scenes that close the chapter just finished and open the next (cutscene.h): the bars (preceded by THE REFILL, followed by THE OFFER), the sweater (then THE GATE), the fall, waking up (then THE DRIVE and the news), here today (after THE WINGS)
        static const u8 seq[6][4]={{255},{12,0,8,255},{1,9,255},{2,255},{3,10,4,255},{11,5,255}};
        csStoryMemory=(u8)stmGet();
        for(int i=0;i<4&&seq[stCh][i]!=255;i++) csPlay(seq[stCh][i]);
        if(stCh==5) jbUnlock(UL_HERETODAY);
        if(stPending){ stPending=0; stSave(); } // scenes reached their end or were deliberately skipped
    }   // the scene that closes the chapter just finished (cutscene.h; chapter 5 closes with scene 5, its opening news is scene 4)
    stPlaces();   // (every place the chapter sends you to is in the town)
    u16 prev=keyNow(); u32 cnt=0; const StCh*c=&stChs[stId][stCh];
    int end=c->goal==SG_END; const StB*bk=end?0:stBkNow(); int pct; int place=stTkPlace(&pct);
    for(;;){
        u16 k=keyNow(), pr=k&~prev; prev=k; cnt++;
        if(pr&(K_A|K_B|K_START)) return;
        stBack(kind==2?"CHAPTER COMPLETE":"YOUR STORY",(int)cnt);
        s2rr(8,22,224,116,RGB(16,27,31)); s2rr(9,23,222,114,RGB(2,6,13)); s2grad(10,24,220,112,3,9,19,1,4,10);
        stIcon(stId,16,32,4,RGB(31,20,22));
        text(60,30,stNm[stId],GOLD,1); text(60,40,stTag[stId],RGB(17,29,31),1);
        // The final END row is completion, not an additional playable chapter.
        { char b[24]; char*e=slCat(b,"CHAPTER "); e=slNum(e,end?stLen[stId]-1:kind==2?stCh:stCh+1); text(60,52,b,WHITE,2); }
        if(kind==2){ char b[40]; char*e=slCat(b,"DONE  +"); e=slNum(e,stRew(stCh-1)); slCat(e," SIMOLEONS  +25 JENES"); text(60,70,b,RGB(10,28,12),1); stSparkle(cnt,12,26,216,100); }
        if(kind==2&&stGotN){ static char gb[60] EWRAM_BSS; char*e=simCat(gb,"UNLOCKED  "); e=simCat(e,stGotP[0]); if(stGotN>1){ e=simCat(e,"  AND  "); simCat(e,stGotP[1]); } if(tw(gb,1)>206) simCat(gb,"UNLOCKED  2 NEW THINGS"); text(16,77,gb,GOLD,1); }   // (what this chapter opened: a BUY reward and / or a slider pack)
        if(stId==STY_TVSHOW&&kind==2&&stCh==5) text(16,112,"NEW SONGS  3 HERE TODAY VERSIONS",GOLD,1);
        rect(14,84,212,1,RGB(14,26,31));
        if(bk){   // the first ten stories: the chapter's title, what is going on, and its tasks
            { char b[44]; char*e=slCat(b,kind==2?"NEXT  ":"NOW  "); slCat(e,c->nm); text(16,88,b,GOLD,1); }
            text(16,97,bk->br[0],RGB(20,26,31),1); text(16,105,bk->br[1],RGB(20,26,31),1);
            if(c->goal==SG_TASKS) stTkList(16,114,8); else if(c->goal==SG_KID) text(16,114,"+ A CHILD COMES HOME",WHITE,1);
        } else {
        text(16,90,(stId==STY_TVSHOW&&!end&&stCh<5)?stqWhyNow():kind==2?(end?"THE END, IS HERE TODAY":"NEXT CHAPTER"):(end?"THE END, IS HERE TODAY":c->goal==SG_MULTI?"ALL OF THESE AT ONCE":"YOUR GOAL"),GOLD,1);   // (TV SHOW & TELL: what just happened, in one line)
        if(c->goal!=SG_MULTI||end) text(16,102,end?(kind==2?"YOUR STORY GOES ON  KEEP PLAYING":"YOUR STORY GOES ON  KEEP PLAYING"):c->nm,WHITE,1);
        if(!end&&c->goal!=SG_MULTI){ char b[16]; if(stProg(c,b)) text(16,112,b,RGB(20,26,31),1); } }
        if(stId==STY_TVSHOW&&!end&&stCh<5) stqList(16,99,8);   // (the goals of the chapter, ticked as they hold)   // (what this chapter is about)
        s2pill(5,147,40,"A OK");
        if(place) text(50,149,"GO THERE  PAUSE  STORY  A",RGB(17,29,31),1);   // (or CALL A CAB on the phone)
        present();
    }
}
static void stRunModal(void){   // the card, then the TV SHOW & TELL hand-over of control (chapter 4 starts as Mamesy, chapter 5 as Missy again)
    int kind=stModal; stRunModal0(); if(kind==3) return;   // (3 = chapter 4 lost: lifeModeRun leaves play when sgDiscard is 2)
    if(stId!=STY_TVSHOW) return;
    if(stCh==3&&(stPart==255||hhPUid!=(int)stPart)) stTvWant=1;  // reload mid-handover must still give Mamesy control
    else if(stCh==4&&stKid!=255&&hhPUid!=(int)stKid) stTvWant=2;
    stTvControl();
}
// STORY CAST (story step 1): STORY MODE does not make you build a Sim. Every story has its own pre-made lead, who is who you play (the creator is for CREATE A BORE).
// One row per story, in the order of the STY_ enum; the last name comes from the family name like a pre-made family (a trailing S is dropped, so these end in a letter that is not S).
//   look: SHAPE SKIN EYES MOUTH EARS HSTYLE HCOL TOP BOT  TONE EARSZ EARLF
static const HhFam stLead[STY_N]={
    {"",0},
    {"THE PARKER",1,{ {"JAD",  {5,3,2,1,1,0,2,3,2, 0,0,0},AG_ADULT,AS_PLEAS, 6,SX_MALE} }},   // ROOMMATES: Jad
    {"THE KOWALSKI",1,{ {"NICK", {5,2,1,1,1,0,3,3,2, 0,0,0},AG_ADULT,AS_HOME, 1,SX_MALE} }},   // NEWLYWEDS
    {"THE BRENNAN",1,{ {"MARA", {4,1,2,2,1,1,4,5,1, 0,0,0},AG_ADULT,AS_HOME, 2,SX_FEMALE} }},   // SINGLE PARENT
    {"THE VALDEZ",1,{ {"DEX",  {6,1,6,2,1,2,6,1,3, 0,0,0},AG_ADULT,AS_POP,  4,SX_MALE} }},   // SKATE LIFE
    {"THE OKAFOR",1,{ {"BRAM", {3,2,3,1,1,3,1,2,4, 0,0,0},AG_ADULT,AS_PLEAS,9,SX_MALE} }},   // HOUSEFULL
    {"THE LINDQVIST",1,{ {"SAM",  {1,4,3,1,2,4,5,5,2, 0,0,0},AG_ADULT,AS_KNOW, 8,SX_NB} }},   // BEST FRIENDS
    {"THE QUINN",1,{ {"PENNY",{0,2,1,2,2,1,3,2,5, 0,0,0},AG_ADULT,AS_FORTUNE,9,SX_FEMALE} }},   // RAGS TO RICHES
    {"THE HARLOW",1,{ {"WES",  {5,6,2,0,1,2,0,1,1, 0,0,0},AG_ADULT,AS_FORTUNE,0,SX_MALE} }},   // CAREER CLIMBER
    {"THE MORENO",1,{ {"ROSA", {4,5,0,1,2,5,2,6,3, 0,0,0},AG_ADULT,AS_POP,  3,SX_FEMALE} }},   // NEW IN TOWN
    {"THE ASHBY",1,{ {"LEO",  {5,0,2,3,1,0,1,3,1, 0,0,0},AG_ADULT,AS_HOME, 5,SX_MALE} }},   // SECOND CHANCE
    {"THE TELLER",1,{ {"MISSY",{[LK_SHAPE]=4,[LK_SKIN]=1,[LK_EYES]=0,[LK_MOUTH]=4,[LK_EARS]=1,[LK_HSTYLE]=9,[LK_HCOL]=0,[LK_TOP]=4,[LK_BOT]=0,[LK_BROW]=1,[LK_GLASS]=1,[LK_EYECOL]=2},AG_ADULT,AS_POP,  3} }},   // TV SHOW & TELL
    {"THE FOSTER",1,{ {"TESS",{4,3,2,1,1,2,3,4,2, 0,0,0},AG_ADULT,AS_HOME,5,SX_FEMALE} }},   // MOVING IN
    {"THE KANE",1,{ {"KAI",{6,1,6,2,1,2,6,1,3, 0,0,0},AG_ADULT,AS_POP,4,SX_MALE} }},   // DROP IN
    {"THE ROSSI",1,{ {"MARCO",{3,2,1,3,2,4,2,5,1, 0,0,0},AG_ADULT,AS_PLEAS,7,SX_MALE} }},   // TACO TUESDAY
    {"THE LARSEN",1,{ {"NOLA",{2,4,3,2,2,1,4,6,2, 0,0,0},AG_ADULT,AS_POP,8,SX_FEMALE} }},   // ICEBREAKER
    {"THE PEARCE",1,{ {"ROMY",{4,5,1,2,1,3,5,2,4, 0,0,0},AG_ADULT,AS_PLEAS,1,SX_FEMALE} }},   // SPARKS
    {"THE MARTELL",1,{ {"GUS",{5,6,2,0,1,2,0,1,1, 0,0,0},AG_ADULT,AS_FORTUNE,0,SX_MALE} }},   // NINE TO FIVE
    {"THE BRODIE",1,{ {"PIPPA",{0,2,4,2,1,1,3,5,2, 0,0,0},AG_ADULT,AS_GROW,2,SX_FEMALE} }},   // GOOD BOY
    {"THE KOVAC",1,{ {"BRUNO",{6,0,0,0,1,0,5,0,6, 0,0,0},AG_ADULT,AS_KNOW,9,SX_MALE} }},   // FIGHT NIGHT
    {"THE WILDE",1,{ {"HANA",{1,3,5,3,2,6,2,5,1, 0,0,0},AG_ADULT,AS_PLEAS,11,SX_FEMALE} }},   // OPEN HOUSE
    {"THE FINCH",1,{ {"FERN",{3,2,3,1,1,5,1,3,4, 0,0,0},AG_ADULT,AS_HOME,6,SX_FEMALE} }},   // GREEN THUMB
};
static int storyLead(int s){   // the story's lead becomes you (the same hand-over as A PRE-MADE FAMILY: they move in, you take their place, who you were leaves). 0 = it did not fit
    if(s<1||s>=STY_N) return 0;
    if(hhMoveIn(&stLead[s])>0){ hhSwap(&hhM[0]); hhRemove(0); return 1; }
    return 0;
}
// NEW GAME > STORY MODE: pick a story on a story card (LEFT RIGHT to flip through them, A to start)
static int storyPick(void){
    int sel=1; u16 prev=keyNow(); u32 cnt=0, lt=~0u;
    for(;;){
        u16 k=keyNow(), pr=k&~prev; prev=k; cnt++;
        if(pr&(K_RIGHT|K_R|K_DOWN)) sel=sel%(STY_N-1)+1;
        if(pr&(K_LEFT|K_L|K_UP)) sel=(sel+STY_N-3)%(STY_N-1)+1;
        if(pr&K_A) return sel;
        if(pr&(K_B|K_START)) return 0;
        if(!pr&&(cnt>>3)==lt){ vsync(); continue; }   // idle: the picture on the screen is still right (the whole backdrop used to be redrawn every frame, so taps landed between polls and were lost)
        int full=lt==~0u; lt=cnt>>3;
        if(full) stBack("WHICH STORY?",(int)cnt);   // the backdrop and title bar only once: a flip redraws just the card (it paints over the old one)
        s2rr(8,21,224,126,RGB(16,27,31)); s2rr(9,22,222,124,RGB(2,6,13)); s2grad(10,23,220,122,3,9,19,1,4,10);
        s2rr(14,27,44,40,RGB(10,20,30)); s2grad(15,28,42,38,7,16,26,3,8,16); stIcon(sel,18+((cnt>>4)&1),33,4,RGB(31,20,22));   // the story's picture (it beats slowly)
        // layout (the 3 blurb lines used to run into the divider and THE CHAPTERS): title 27, kind 40, blurb 49/57/65 (ends 72), divider 75, header 78, chapters 88 + 8 a row (ends 136), dots 139
        text(64,27,stNm[sel],GOLD,2); text(64,40,stTag[sel],RGB(17,29,31),1);
        for(int i=0;i<3;i++) text(64,49+i*8,stBlurb[sel][i],WHITE,1);
        rect(14,75,212,1,RGB(14,26,31)); text(16,78,"THE CHAPTERS",RGB(17,29,31),1);
        { char b[32]; int pay=0; for(int i=0;i<stLen[sel]-1;i++) pay+=stRew(i); int dn=jbStoryCount(sel); char*e=slNum(b,dn); e=slCat(e," OF 5 DONE  PAYS "); slNum(e,pay); text(226-tw(b,1),78,b,dn>=SM_PER?GOLD:RGB(20,26,31),1); }   // missions finished in any life, and what the story pays in all
        for(int i=0;i<stLen[sel];i++){ char b[44]; char*e=slNum(b,i+1); e=slCat(e,"  "); slCat(e,stRowNm(&stChs[sel][i])); text(16,88+i*8,b,i==stLen[sel]-1?GOLD:RGB(24,27,30),1); }   // all six rows (the sixth, in gold, is the title)
        for(int i=1;i<STY_N;i++){ int x=(SW-((STY_N-2)*9+5))/2+(i-1)*9; s2rr(x,139,5,4,i==sel?GOLD:RGB(7,14,22)); }   // which of the stories this is
        text(14,138,"<",GOLD,1); text(223,138,">",GOLD,1);
        { static const char* const bt[3]={"LEFT RIGHT STORY","A START","B BACK"}; int x=5;   // the buttons are as wide as their words (they were fixed widths, and LEFT RIGHT STORY ran into A START)
          for(int i=0;i<3;i++){ int w=tw(bt[i],1)+10; s2pill(x,147,w,bt[i]); x+=w+4; } }
        present();
    }
}
// STORY CAST (story step 2): the people a story brings home are pre-made, named characters too (last = 0: they take your last name).
typedef struct { const char* last; HhPre p; } StCast;
//    look: SHAPE SKIN EYES MOUTH EARS HSTYLE HCOL TOP BOT  TONE EARSZ EARLF
static const StCast stCast[STY_N][2]={
    {{0}},
    {{"DUNMORE", {"BRANNET",{4,2,3,1,2,2,1,5,0, 0,0,0},AG_ADULT,AS_KNOW,  8,SX_FEMALE}}},   // ROOMMATES: Brannet, the roommate Jad barely knows
    {{0,         {"ELI",   {4,4,2,1,2,2,5,6,0, 0,0,0},AG_ADULT,AS_FORTUNE,6,SX_FEMALE}}},   // NEWLYWEDS: your spouse
    {{0,         {"JUNIE", {0,1,1,2,2,1,4,5,5, 0,0,0},AG_CHILD,AS_GROW,   2,SX_FEMALE}}},   // SINGLE PARENT: your kid
    {{0}}, // SKATE LIFE: just you
    {{"BELOV",   {"IVAN",  {6,0,4,2,1,3,0,2,6, 0,0,0},AG_ADULT,AS_KNOW,   5,SX_MALE}}},   // HOUSEFULL: a housemate
    {{"TANAKA",  {"KIKI",  {1,3,5,3,2,6,2,5,1, 0,0,0},AG_ADULT,AS_POP,    7,SX_FEMALE}},    // BEST FRIENDS: two housemates
     {"OKONKWO", {"RUSS",  {3,6,0,0,1,1,3,1,7, 0,0,0},AG_ADULT,AS_HOME,   4,SX_MALE}}},
    {{0}}, // RAGS TO RICHES: just you
    {{0}}, // CAREER CLIMBER: just you
    {{"ABERNATHY",{"GWEN", {4,2,1,1,2,0,6,7,1, 0,0,0},AG_ADULT,AS_PLEAS,  11,SX_FEMALE}}},   // NEW IN TOWN: a housemate
    {{0,         {"VAL",   {5,3,2,3,1,5,0,6,4, 0,0,0},AG_ADULT,AS_POP,    10,SX_FEMALE}}},   // SECOND CHANCE: the one you fell out with
    {{0}}, // TV SHOW & TELL: the cast arrives with the chapters
    {{0}}, // MOVING IN: just you
    {{0}}, // DROP IN: just you
    {{0}}, // TACO TUESDAY: just you
    {{"OSEI",   {"DEV",   {5,2,2,1,1,3,2,4,3, 0,0,0},AG_ADULT,AS_KNOW,  6,SX_MALE}}},   // ICEBREAKER: the neighbour at the door
    {{0,        {"JUNO",  {3,1,4,3,2,5,0,6,2, 0,0,0},AG_ADULT,AS_POP,   10,SX_FEMALE}}},   // SPARKS: the one who caught your eye
    {{0}}, // NINE TO FIVE: just you
    {{0}}, // GOOD BOY: just you
    {{0}}, // FIGHT NIGHT: just you
    {{0}}, // OPEN HOUSE: just you
    {{0}}, // GREEN THUMB: just you
};
static void stFix(void){   // a story saved before stUidMap may point its partner (SINGLE PARENT: the kid) at you or at nobody: find the story's own person by name
    if(stId<1||stId>=STY_N||stId==STY_TVSHOW) return;
    const StCast*c=&stCast[stId][0]; if(!c->p.name) return;
    u8*w=stId==STY_PARENT?&stKid:&stPart; if(*w==255) return;
    if(*w!=(u8)hhPUid&&stMember(*w)>=0) return;   // (fine)
    int f=-1; for(int m=0;m<hhN&&f<0;m++){ const char*a=hhM[m].name,*b=c->p.name; int k=0; while(a[k]&&a[k]==b[k]) k++; if(!a[k]&&!b[k]) f=m; }
    *w=f>=0?hhM[f].uid:255; stSave();
}
static int stCastSim(const StCast*c){   // one of the story's people moves in (their look, name, aspiration and personality). -1 = the house is full
    int m=stAddSim(c->p.look,c->p.stage,c->last); if(m<0) return -1;
    HhSim*s=&hhM[m]; int k=0; for(;c->p.name[k]&&k<HH_NM-1;k++) s->name[k]=c->p.name[k]; s->name[k]=0;
    s->look[LK_SEX]=c->p.sex;   // (their gender: the words, never the look)
    s->asp=(u8)(c->p.stage<AG_ADULT?AS_GROW:c->p.asp); for(int i=0;i<TR_N;i++) s->tr[i]=signTr[c->p.sign][i];
    return m;
}
static void bdSave(void);   // board.h
static void storySetup(int s){   // after the new life is set up and the old household has gone
    stShown=0; stModal=0; stTvWant=stTvWarn=0; // replay a fresh opening even if this story was played earlier in the session
    plugV=PLUG_START; plugDay=0xFFFF; plugSec=plugTen=plugNight=0;
    if(s==STY_TVSHOW) stmPut(0); // never inherit an old run's last-night decision or pressure
    stId=(u8)s; stCh=0; stPart=stKid=stKidDay=255; stGuest=0; stTkL=stPending=0; stbSet();
    int m;
    switch(s){
    case STY_ROOM: m=stCastSim(&stCast[s][0]); if(m>=0){ stRel(hhPUid,hhM[m].uid,10,0,0); stPart=hhM[m].uid; } break;
    case STY_WED: m=stCastSim(&stCast[s][0]);
        if(m>=0){ stRel(hhPUid,hhM[m].uid,70,80,RF_CRUSH|RF_LOVE|RF_STEADY|RF_KISSED|RF_FRIEND|RF_BFF); stPart=hhM[m].uid; } break;
    case STY_PARENT: m=stCastSim(&stCast[s][0]); if(m>=0){ stRel(hhPUid,hhM[m].uid,40,30,0); stKid=hhM[m].uid; } break;
    case STY_SKATE: bdOwn=1; bdSave(); break;   // just you and a board (yours: the story starts with it)
    case STY_RAGS: simMoney=2000; break;   // you start with almost nothing
    case STY_SECOND: m=stCastSim(&stCast[s][0]);   // someone you fell out with (they start cold)
        if(m>=0){ stRel(hhPUid,hhM[m].uid,-20,-10,0); stPart=hhM[m].uid; } break;
    case STY_CLIMB: break;   // just you and a job to climb
    case STY_MOVEIN: simMoneyAdd(1500); jobNone=0; break;   // the town's housewarming grant, and a job to pay for it
    case STY_DROPIN: bdOwn=1; bdSave(); break;   // a board and the ramps (the lot's rail and pad)
    case STY_NINE: jobNone=0; break;   // you start with a job
    case STY_GREEN: stSeeds(); break;   // two seed packs in the mail, no note
    case STY_ICE: m=stCastSim(&stCast[s][0]); if(m>=0){ stRel(hhPUid,hhM[m].uid,10,0,0); stPart=hhM[m].uid; } break;
    case STY_SPARKS: m=stCastSim(&stCast[s][0]); if(m>=0){ stRel(hhPUid,hhM[m].uid,30,10,0); stPart=hhM[m].uid; } break;
    case STY_TVSHOW: stKid=(u8)hhPUid; break;   // record Missy now, before the player can switch household members
    case STY_HOUSE: case STY_FRIEND: case STY_TOWN:   // housemates who are not friends yet (BEST FRIENDS: two of them)
        for(int i=0;i<(s==STY_FRIEND?2:1);i++){ m=stCastSim(&stCast[s][i]); if(m>=0){ stRel(hhPUid,hhM[m].uid,20,0,0); if(!i) stPart=hhM[m].uid; } }
        break;
    }
    hhSave(); stSave();
}
