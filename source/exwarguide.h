// EP3-only field notes; shared UI never reads these when EP3 is absent.
static const char exWarHints[10][2][53]={
    {"Choose ARGUE in a social menu.","Keep two people at friendship level."},
    {"Use the gym counter for SPIN CLASS.","Training builds your BODY skill."},
    {"Visit the arms shop; buy a weapon.","Command's grant helps pay the bill."},
    {"Place two security gates or cameras.","Stay alive until the next day."},
    {"Three soldier knockouts count here.","Face the wind-up and raise L to parry."},
    {"Play a radio, then visit the plaza.","Keep four friendships going."},
    {"Use A below to reach Old Town.","Knock out two enemy soldiers there."},
    {"Clear three guards and parry a swing.","Use HUG to finish the rescue chapter."},
    {"Leave room to move in the car park.","Five knockouts and two parries win."},
    {"Choose SAY SORRY, then share a HUG.","Keep six friendships for the treaty."}
};
static const ExFieldPage exWarGuide[]={
    {"THE FRONT LINE",{
        "Finish all ten chapters for Front Line.",
        "Soldiers damage HEALTH with their hits.",
        "Face the wind-up and hold L to guard.",
        "A timely parry creates an opening.",
        "A knockout costs one of your lives.",
        "Keep a clear route out of the crowd."}},
    {"KNOW THE RANKS",{
        "Privates form the bulk of the army.",
        "Scouts move and swing more quickly.",
        "Sergeants are slower, with more armour.",
        "The General is heavily protected.",
        "Pull quick foes away from their cover.",
        "Do not let the ranks surround you."}},
    {"BREAK THE RALLY",{
        "A General can rally wounded soldiers.",
        "Watch for the rally warning nearby.",
        "A hit or daze interrupts the rally.",
        "The General cannot heal himself.",
        "Walls block help to nearby soldiers.",
        "Pressure him while your squad fights."}},
    {"TAKE A SURRENDER",{
        "Set SURRENDERS to HUGS ACCEPTED.",
        "Wear an enemy below half HEALTH.",
        "Offer SORRY, HUG, HIGH FIVE or praise.",
        "Surrender Operations let your squad",
        "leave a short opening after a knockout.",
        "Act before the soldier recovers."}},
    {"GIVE AN ORDER",{
        "SELECT cycles your squad's orders.",
        "FOLLOW keeps them close to you.",
        "HOLD defends your current position.",
        "CHARGE sends them after nearby foes.",
        "A new order cancels the old route.",
        "Use the walls to limit enemy angles."}},
    {"KEEP THE SQUAD",{
        "Recruits arrive when there is room.",
        "A full household limits your squad.",
        "A fallen recruit spends your reserves.",
        "Surviving recruits heal between waves.",
        "Squad Report shows rank and health.",
        "A downed recruit cannot be healed."}},
    {"EARN YOUR STRIPES",{
        "Recruits earn rank through knockouts.",
        "Three wins: CPL. Seven: SGT. Twelve: LT.",
        "Higher ranks hit harder and faster.",
        "Command training promotes an eligible",
        "living recruit, even with an LT nearby.",
        "Protect experienced squad members."}},
    {"COMMAND BUDGET",{
        "Enemy defeats earn requisition points.",
        "Between waves, spend them at Command.",
        "Medics heal only when somebody needs it.",
        "Training improves an eligible recruit.",
        "Buy six reserves or call an air strike.",
        "The strike weakens the next wave."}},
    {"SIX OPERATIONS",{
        "Press L in the Front Line setup.",
        "Six short Operations use the new maps.",
        "Some need surrenders or clean waves.",
        "Clean: no enemy hit and no life lost.",
        "Parries keep the wave clean.",
        "Check live W, S and N goal counters."}},
    {"AFTER ACTION",{
        "Complete every listed objective to win.",
        "A stronger grade rewards clean waves,",
        "no lost lives and no fallen recruits.",
        "Operations leave normal records alone.",
        "Your custom setup returns afterward.",
        "The old 100-wave and endless runs stay."}}
};
_Static_assert(sizeof(exWarHints)/sizeof(exWarHints[0])==sizeof(xmWar)/sizeof(xmWar[0]),"every WORLD WAR BORE chapter needs a hint");
