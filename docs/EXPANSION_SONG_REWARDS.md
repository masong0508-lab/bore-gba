# BORE GBA expansion song rewards

These are completion rewards in this expansion pass. Installing a BPS patch
opens its content; it does not award the song. Finish every mission in the
pack's story ledger to earn its reward. The titles below match the Jukebox.

| Expansion | Song unlocked | Required completion |
| --- | --- | --- |
| EP1 — BORE-OUT MAN! | No dedicated song reward | Its five missions and space activities remain available. |
| EP2 — BOREZIES! | **STAGED THE FULL PERFORMANCE** | All **5** story missions. Horde waves and contract medals are separate goals. |
| EP3 — WORLD WAR BORE | No dedicated song reward | Its ten missions and Front Line mode retain their own progression. |
| EP4 — BORTUA FIGHTER | No dedicated song reward | Its five missions and fighting modes retain their own progression. |
| EP6 — THE LAND BOREFORE TIME | **HOT DAMN** | All **16** missions, including the six Royal Years missions after the crown. |
| EP7 — BOREagotchi! | **OHIO HOE** | All **15** pack missions. One five-round handheld game alone does not complete the pack. |
| EP8 — BOREPILOGUE | **CORPORATIONS (YOU'RE WINNER)**; **DUCK & COVER**; **HERE TODAY (MISSY'S SONG)** | All **20** missions. All three become available silently before the ending. |

The assignments for EP2, EP6, EP7 and EP8 implement the user's earlier named
song requests. No allocation was supplied for EP1, EP3 or EP4; this release
does not invent a song reward for those packs.

## Saving and older progress

The four pack reward flags use the four remaining bits in the existing
checksummed Jukebox unlock byte. No save record grows and no SRAM offset moves.
Each mission completion checks the full pack ledger. Jumping directly to its
last mission with debug access does not count as completing the preceding ones.

When the Jukebox list is rebuilt at startup, valid older completion ledgers are
reconciled automatically. Already completed packs receive their songs without
repeating missions. The check reads shared pack counts and saved completion
bits, so it also works when a pack is absent. Once earned, a song stays earned
after the pack is removed. A damaged completion ledger cannot grant a new
reward; an already valid saved unlock remains earned. ERASE EVERYTHING resets
progress and rewards through the existing erase behavior.

The specified reward tracks now start locked in a fresh game. Their audio
assets, catalog identities, artist credits and checkbox preferences are
preserved. The ORIGINAL arrangements retain their existing secret-code rule.

## BOREPILOGUE closing credits

After the twentieth mission and its closing story, the first credit roll plays
**CORPORATIONS (YOU'RE WINNER)** for its full pass. A second roll then plays
**WORTHLESS CLOUDS**. The roll follows playback progress; with sound disabled,
it follows the equivalent sample duration using the VBlank clock.

Press **B** or **START** to return early. Rewards have already been saved, so
skipping the credits does not remove them. A completed EP8 page adds
**THE CLOSING CREDITS** as a replay entry. Existing game, radio, menu or creator
music ownership is restored on return. The ending shows no song-unlocked pop-up.

## Existing base-story rewards

**HERE TODAY (MISSY'S SONG)** also keeps its existing alternate unlock through
TV SHOW & TELL chapter 5. That chapter still awards **HERE TODAY GONE TOMORROW**
and **HERE TODAY (FULL VERSION)**. EP8 does not award those other two versions.

**WORTHLESS CLOUDS** retains its existing lifetime-want unlock. Playing it in
the EP8 credits is separate from adding it to the Jukebox. **CLOSER TO THE END**
and **TREE-AGE IN ACTION** retain their existing half-story completion rule.
This pass changes no base campaign goals or ordinary simulation progression.

## Implementation and verification

`source/unlocks.h` is the exact title-to-flag table. `source/expand.h` contains
`exSongBit`, `exSongEarned` and the completion/replay entry points.
`source/main.c` reconciles older rewards while preserving visible-song identity.
`source/expcredits.h` contains the two closing rolls.

`tools/test_expansion_music.py` executes the production ledger, reward and
credit code with controlled host boundaries. `tools/test_music_selection.py`
checks all 256 unlock-byte combinations, current-song/history identity,
checkbox persistence and the original TV reward routes. These host fixtures
do not certify audio fidelity or every end-to-end GBA controller route.
