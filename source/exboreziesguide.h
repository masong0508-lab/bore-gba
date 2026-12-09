// EP2 field-guide data belongs to the BOREZIES slot. The shared reader checks
// xpHave before selecting any of these pages or chapter hints.
static const char exBzHints[5][2][53]={
    {"Face a Borezie and choose JOKE.","Fists daze; cheerful socials cure."},
    {"Face the groan; raise L to parry.","Cure three and use HIGH FIVE."},
    {"Keep a way out between the tables.","Cure four; HUG and one KO also count."},
    {"Follow the white tank's warm/cold clue.","Get close, then use PUFF PUFF PASS."},
    {"Patient Zero arrives with the crowd.","Daze him and keep cheering him up."}
};
static const ExFieldPage exBzGuide[]={
    {"FISTS AND FUN",{
        "The living bored drain FUN with bites.",
        "JOKE, HIGH FIVE, HUG and COMPLIMENT",
        "can bring them back. Heavy foes need",
        "more than one cheerful attempt.",
        "Campaign knockouts leave them dazed.",
        "Move close and cheer them up quickly."}},
    {"READ THE GROAN",{
        "A Borezie stops, faces you and groans.",
        "Face it and hold L to block the bite.",
        "Raise L as the groan begins to parry.",
        "A parry costs no FUN and staggers it.",
        "A late block still costs a little FUN.",
        "A hit can interrupt its wind-up."}},
    {"QUICK AND HEAVY",{
        "Fidgety Borezies close in quickly but",
        "take more damage from your blows.",
        "Heavy Borezies move slowly and soak",
        "up hits. Give yourself room to turn.",
        "Separate the fast ones from the slow.",
        "A daze makes cheerful attempts count."}},
    {"NOISE COMPLAINT",{
        "Purple Screamers call reinforcements.",
        "Watch for the gathering-breath warning.",
        "Hit, daze or cure one to stop its call.",
        "Walls block a nearby support call.",
        "Each wave has a limited call budget.",
        "Deal with the caller before the crowd."}},
    {"HANDLE WITH CARE",{
        "Yellow Bloaters burst when knocked out.",
        "The burst drains nearby player FUN and",
        "can hurt a survivor standing close.",
        "Curing one safely disarms its burst.",
        "Keep your helpers away before a KO.",
        "A damaging burst spoils a clean wave."}},
    {"PATIENT ZERO",{
        "The pale boss soaks up heavy damage.",
        "Several cheerful gestures are needed.",
        "Daze him to make each attempt stronger.",
        "PUFF PUFF PASS does not cure him alone.",
        "In Horde, bosses come every ten waves",
        "when boss waves and all kinds are on."}},
    {"KEEP THEM HUMAN",{
        "Horde bites also build INFECTION.",
        "At 100, you turn and lose a life.",
        "Cures lower infection; time helps too.",
        "ANTIBODIES cuts the infection gain.",
        "Losing all FUN also costs a life.",
        "Use the breather before the next wave."}},
    {"SURVIVOR TEAM",{
        "The NEEDS option can add survivors.",
        "They need visitor space to arrive.",
        "SELECT cycles FOLLOW, HOLD and CHARGE.",
        "When a cure goal remains, helpers daze",
        "their target for you to cheer up.",
        "Keep them clear of Bloater bursts."}},
    {"SHORT RUNS",{
        "Finish the five chapters for Horde.",
        "In setup, R opens six medal contracts.",
        "L opens six new Outbreak scenarios.",
        "Read each wave and cure objective.",
        "Some runs also require clean waves.",
        "Your normal settings return afterward."}},
    {"REPLAY AND REWARDS",{
        "New Outbreaks give a run result grade.",
        "They do not overwrite saved medals or",
        "normal 100-wave and endless records.",
        "All five story chapters unlock",
        "STAGED THE FULL PERFORMANCE.",
        "Short runs do not replace that goal."}}
};
_Static_assert(sizeof(exBzHints)/sizeof(exBzHints[0])==sizeof(xmZomb)/sizeof(xmZomb[0]),"every BOREZIES chapter needs a hint");
