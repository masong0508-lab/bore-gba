// unlocks.h - SONGS THAT START LOCKED. A song listed here is left out of the jukebox, the menu music and the game music until its unlock bit is set.
//
//   UNLOCK("SONG NAME",bit)     SONG NAME = the name exactly as it is written in source/songs.h; bit = UL_... (a power of two, defined in sims.h)
//
// The bits are saved in the existing byte next to the jukebox flags (jukebox.h), so an unlock is for good; ERASE EVERYTHING locks them again, and the title-screen code
// (UP UP DOWN DOWN LEFT LEFT RIGHT B A START) shows locked songs too. A row with several bits accepts ANY of them. jbUnlock(bit) in main.c sets a bit:
// WORTHLESS CLOUDS unlocks when the player meets their LIFETIME WANT.
UNLOCK("WORTHLESS CLOUDS",UL_CLOUDS)
// CLOSER TO THE END comes once HALF of all the story missions are done (5 per story, so the bar grows with every story), counted across every life (jbStoryDone in story.h)
UNLOCK("CLOSER TO THE END",UL_CLOSER)
// TREE-AGE IN ACTION comes with the same half of the story missions
UNLOCK("TREE-AGE IN ACTION",UL_TREE)

// HERE TODAY: every version of the song the last TV SHOW & TELL chapter ends on (the 12 minute suite, the full version, Missy's song) is locked until that chapter is done:
// the closing scene (story.h) sets UL_HERETODAY, and a save that already finished it gets the bit when the list is built (jbEarnedOld in main.c). Only the chiptune ORIGINAL stays secret.
UNLOCK("HERE TODAY GONE TOMORROW",UL_HERETODAY)
UNLOCK("HERE TODAY (FULL VERSION)",UL_HERETODAY)
UNLOCK("HERE TODAY (MISSY'S SONG)",UL_HERETODAY|UL_EPILOGUE)

// Expansion rewards: finish EVERY story mission in the named pack. Installation,
// a debug jump to its last mission, and a side-game score alone do not count.
// exSongEarned() also reconciles old completed saves, even with the pack removed.
// The ORIGINAL arrangements retain their separate title-code restriction.
UNLOCK("STAGED THE FULL PERFORMANCE",UL_BOREZIES)
UNLOCK("OHIO HOE",UL_GOTCHI)
UNLOCK("HOT DAMN",UL_KING)
UNLOCK("CORPORATIONS (YOU'RE WINNER)",UL_EPILOGUE)
UNLOCK("DUCK & COVER",UL_EPILOGUE)
