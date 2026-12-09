# BOREZIES! Outbreaks and WORLD WAR BORE Operations

## Where to play

In a life, pause and open **Story → Expansion Packs**. Complete all five
BOREZIES chapters to open **Horde Mode**, or all ten WORLD WAR BORE chapters
to open **Front Line**. In that mode's setup, press **L** for the new short
runs. Choose a scenario, review its rules, and choose **START THIS RUN**.
The regular custom 100-wave and endless modes remain available.

In Horde setup, **R** still opens the six original saved-medal contracts.
The new Outbreaks and Operations have a result grade for that run; they do
not add saved medals or overwrite normal records. They restore your normal
fourteen mutators, mode and map after completion, abandonment or a failed start.

## Six BOREZIES Outbreaks

All begin at wave one with three lives. Cure goals are totals across the run.
Survivor counts depend on free visitor places; the picker asks you to make
room if the household leaves none for a required survivor.

| Outbreak | Map | Required objectives | Main rules |
| --- | --- | --- | --- |
| Floodgate Fever | Floodgate | Clear 6 waves; cure 18 | Fun only, one survivor, alternating Bloater waves, daytime |
| Depot Night Shift | The Depot | Clear 8 waves; clear 2 without enemy damage or a lost life | Fast enemies, alternating sprinter waves, nighttime |
| Glasshouse Recovery | Glass Garden | Clear 7 waves; cure 24 | Fun only, two survivors, slow enemies, alternating shambler waves |
| Signal Static | Signal Hill | Clear 10 waves, including Patient Zero | Alternating Screamer waves, no supply drops, nighttime |
| Triage Run | Triage | Clear 9 waves; cure 30 | Two survivors, heavy enemies appear early in alternating waves |
| Last Stop Outbreak | Last Stop | Clear 15 waves; cure 20 | Fast swarm, one survivor, nighttime, Patient Zero at waves 10 and 15 |

## Six Front Line Operations

All begin at wave one. They give three lives except **Signal Blackout**, which
gives one. A fire team requests two recruits and a full squad requests three;
the household and available visitor places can reduce these numbers.

| Operation | Map | Required objectives | Main rules |
| --- | --- | --- | --- |
| Floodgate Relief | Floodgate | Clear 6 waves; accept 8 surrenders | Fire team, alternating scout waves, soft enemies |
| Depot Supply Line | The Depot | Clear 8 waves; clear 2 without enemy damage or a lost life | Fire team, eight reserves, alternating scout waves |
| Glasshouse Truce | Glass Garden | Clear 7 waves; accept 18 surrenders | Slow, soft army; fire team; alternating private waves |
| Signal Blackout | Signal Hill | Clear 10 waves, including the General | Solo, one life, no special meter, no surrenders, nighttime |
| Triage Escort | Triage | Clear 9 waves; accept 12 surrenders | Full squad, eight reserves, alternating sergeant waves |
| Last Train Home | Last Stop | Clear 15 waves; accept 20 surrenders | Full squad, fast swarm, nighttime, Generals at waves 10 and 15 |

Defeat the entire final wave, not just its boss. Missing a required cure,
surrender or clean-wave target ends the scenario as an objective failure.

## Grades and live objectives

**Grade A** requires all objectives, no lost player lives, and at least half
the waves clean, rounded up. Front Line also requires no fallen recruits.
**Grade B** is a successful run that does not meet the A conditions. A failed
or abandoned run does not receive a success grade. The grade is shown on the
result card and is not a new saved record.

A clean wave has no damaging enemy bite, hit or Bloater burst against the
player, and no lost life. A successful parry keeps it clean. A block that still
causes damage does not. Ordinary skating or environmental damage does not
mark a combat hit, though losing a life still spoils the wave. The HUD uses **W**
for completed waves, **C** for cures, **S** for
surrenders and **N** for clean waves. The next unmet secondary goal takes
priority if the HUD is crowded.

## Six new battlefields

| Map | Layout and tactical purpose |
| --- | --- |
| Floodgate | Two banks joined by three crossings; choose a crossing to defend and keep another available for retreat. |
| The Depot | Four cargo blocks form looping lanes around a central cross; break up fast groups and watch the exits. |
| Glass Garden | Four garden wings with multiple openings and a broad central cross; separate enemies and bring survivors through safely. |
| Signal Hill | Two offset defensive rings with several gates; hold a ring or fall back as enemies approach. |
| Triage | Four connected wards and wide cross-corridors; keep recruits from being surrounded between rooms. |
| Last Stop | Long platforms and a central concourse; expect pressure from both ends during the longer finales. |

All twelve arenas, including the original six, are available from the normal
map picker. The maps are shared by the two combat modes; Front Line works with
EP3 installed even if EP2 is absent. Arenas temporarily replace the active lot
and restore its tiles, floors, wallpaper, spawn point and board location on exit.

## Combat changes and field guides

- Enemies and squad members use a route around a nearby blocking wall instead
  of repeatedly trying to attack through it. A single shared path-planning
  allowance still bounds work per logic step.
- Screamers gather breath before calling reinforcements. Hit or daze one to
  cancel its support wind-up. Calls require nearby line of sight and retain
  the existing per-wave reinforcement cap.
- Generals warn before a rally. An uninterrupted rally can heal nearby living,
  wounded enemy soldiers by up to ten health. It cannot heal the General,
  your squad, a casualty or someone behind a wall. A landed hit cancels its
  wind-up.
- Curing a Bloater disarms its burst. Knocking it out in a Horde run can still
  hurt nearby player FUN and survivors. A burst that empties FUN correctly
  loses a life, and the final-life path stops further defeat processing.
- When an Operation still needs surrenders, a squad knockout leaves a short
  surrender opening. Move in and offer a kind social before the enemy recovers.
- Front Line health damage now marks the current wave as hit, so clean-wave
  challenges and bonuses use actual damage.

Highlight the Horde or Front Line row on its pack page and press **SELECT**
for the ten-page field guide, even before that mode unlocks. During one of the
fifteen campaign missions, open its mission journal and press **R** for the same
guide. **L/R** turn pages, **A** advances and **B/START** close it. Each campaign
chapter also has two specific hint lines in the journal.

## Songs

The original song requirements remain: all five BOREZIES campaign chapters
unlock **STAGED THE FULL PERFORMANCE**. WORLD WAR BORE has no dedicated song
assigned. New short-run grades do not replace story completion or grant songs.
See `EXPANSION-SONGS.md` in the complete set for all seven expansions.

## Verification limits

Production-source host tests cover layouts, scatter, home restoration,
navigation, scenario state, wave endings, objective failures, save preservation,
combat routes and bounded drawing. These are not complete controller
playthroughs of all eighteen finite runs or physical GBA frame-rate measurements.
The exact published commit must also pass the complete GBA workflow before
its full/base/creator ROMs and seven matching BPS patches are delivered.
