# BOREZIES! and WORLD WAR BORE — December 9, 2026

This expansion-only pass continues the delivered source
`98fe55c4f9b1b3010357a909faa4c629bd3fce57`. All seven expansion packs remain in
the complete set. The fifteen existing BOREZIES/World War campaign chapters,
six Horde medal contracts, custom 100-wave/endless modes, fourteen mutators,
saved records and all previous pet, kingdom, space, fighting and epilogue work
are retained.

## Playable content

There are **six new BOREZIES Outbreaks**, **six new Front Line Operations** and
**six new 40 × 40 arenas**, bringing the shared map picker to twelve arenas
plus your own lot. The new scenarios add 110 waves across their twelve finite
routes. Their fixed settings, cure/surrender targets, clean-wave goals and
finale bosses change how each run plays.

Open the unlocked Horde or Front Line setup and press **L**. The rule review
shows the objectives before you choose START THIS RUN. Horde's **R** shortcut
still opens the original six saved-medal contracts. See `BATTLE-SCENARIOS.md`
in the set for all twelve new scenarios, map layouts, controls and grades.

New Outbreaks: Floodgate Fever; Depot Night Shift; Glasshouse Recovery;
Signal Static; Triage Run; Last Stop Outbreak.

New Operations: Floodgate Relief; Depot Supply Line; Glasshouse Truce;
Signal Blackout; Triage Escort; Last Train Home.

The two fifteen-wave finales have bosses at both waves ten and fifteen. Other
runs offer fun-only rescues, fast sprinter waves, early heavy enemies,
Screamer waves without supply drops, surrender objectives with squad help,
limited reserves, and a solo one-life battle without a special meter.

Every listed objective must be met. Grade A requires a successful run, no
lost player lives and at least half its waves clean; Front Line additionally
requires no fallen recruits. Other successful runs receive B. Grades belong
to the result card and do not consume new save bytes, replace the six medal
bits, grant songs or write normal 100-wave/endless records. Normal settings
are restored on all endings and failed starts.

## Combat and squad improvements

- Close enemies and allies can route around a wall that blocks their attack.
  The normal adjacent-target pathfinder previously considered them close
  enough even when they could not reach one another. A bounded combat detour
  uses existing routing scratch and the shared one-plan-per-step allowance.
- Screamers have a forty-step visible warning before their support call.
  A landed hit or daze cancels the wind-up; range, line of sight and the
  existing reinforcement budget constrain calls.
- Generals have an interruptible rally: nearby living, wounded enemy soldiers
  can regain up to ten health. The General cannot heal itself, your squad,
  casualties or targets behind a wall. The support action uses an existing
  visitor timer and adds no mutable array.
- Curing a Bloater disarms it. Knockout bursts still affect nearby player FUN
  and survivors. A burst that empties FUN correctly costs a life; terminal
  cleanup prevents extra scoring or visitor changes after the run ends.
- Squad knockouts create a short surrender opportunity while an Operation
  still needs surrenders. Missing that opening returns the soldier to combat.
  Once the goal is met, ordinary squad defeat behavior resumes.
- Front Line damage now marks the wave as hit. Clean-wave objectives and
  bonuses distinguish a successful parry from a block that still hurts.
- Between-wave barrels and canisters avoid active visitors, including
  surviving squad members, as well as the player, household and pets.

## Guidance and presentation

Each pack has a **ten-page field guide** covering controls, enemy types,
support behavior, team tactics and short-run rules. Highlight its mode row
on the pack page and press SELECT, or press R from an active campaign mission
journal. The guides are available before the post-story modes unlock.
Every one of the fifteen existing campaign chapters has two specific hints.
The guides do not change mission progress, save data or rewards.

The map picker scrolls a bounded seven-row list. It shows a map index and
uses the actual cartridge map for its preview. Live finite-run HUD objectives
and result cards show wave/cure/surrender/clean progress and the outcome.
Normal records, the old six contract medals and their original mission IDs
remain separate from new scenario grades.

## Optimization and memory

The thumbnail renderer combines adjacent same-color cells into row spans.
Across all twelve arena previews, measured rectangle calls fall from
**19,200 to 4,264**, a **77.8% reduction**, with pixel-identical output. This is
a rendering-operation measurement, not a claim of physical-console FPS.

The new scenario engine adds five transient byte fields. Guides use immutable
pack data and stack locals; arenas add immutable cells; combat reuses existing
pathfinding scratch and support timers. No SRAM record or offset expands.
The full ARM link and reserved-stack capacity remain a hosted release gate.

## Regression evidence

The four new host suites are required in the GBA workflow:

```sh
python3 tools/test_expansion_arenas.py
python3 tools/test_horde_operations.py
python3 tools/test_borezies_war_combat.py
python3 tools/test_battle_fieldguide.py
```

They run production C with controlled input/drawing boundaries and the shipped
font. AddressSanitizer and UndefinedBehaviorSanitizer remain enabled. The
inherited suites still cover original contracts, score saturation, survivors,
Front Line purchases/orders, all seven pack gates, suspended mission saves,
song rewards, kingdom/pet/fighting/space/epilogue behavior and shared save bounds.

Focused checks include generated-map identity, actual walkability and gate
reachability, repeated scattering, exact home restoration, preview pixels,
all picker selections, finite-wave endings and objective failures, old flags
and saved custom settings, normal 100-wave/endless routes, blocked combat
detours against an independent BFS, support warnings/interruption, Bloater
final-life cleanup, surrender windows, all guide pages and chapter hints,
and 15,120 player-damage combinations. Old source reproduces the blocked-wall
and missed-player-hit regressions.

The exact published source must pass all four GBA jobs before delivery:
full/base/creator rebuild, all seven matching BPS files, all 128 installation
subsets, patch order and duplicate application, exact headers, all 54 original
voice bytes and sound IDs, inherited mGBA cinematic checks, and complete-set
packaging. `SOURCE_COMMIT.txt`, `MANIFEST.json` and `SHA256SUMS.txt` identify the
artifact actually delivered.

**Limits:** host fixtures do not certify a complete controller playthrough of
every campaign and all eighteen finite runs, nor physical GBA frame rate.
SNES and other games are outside this pass.

## Exact expansion song unlocks

| Expansion | Unlock condition | Songs |
| --- | --- | --- |
| EP1 — BORE-OUT MAN! | No dedicated song assigned | None |
| EP2 — BOREZIES! | Complete all five campaign missions | STAGED THE FULL PERFORMANCE |
| EP3 — WORLD WAR BORE | No dedicated song assigned | None |
| EP4 — BORTUA FIGHTER | No dedicated song assigned | None |
| EP6 — THE LAND BOREFORE TIME | Complete all sixteen campaign missions | HOT DAMN |
| EP7 — BOREagotchi! | Complete all fifteen campaign missions | OHIO HOE |
| EP8 — BOREPILOGUE | Complete all twenty campaign missions | CORPORATIONS (YOU'RE WINNER); DUCK & COVER; HERE TODAY (MISSY'S SONG) |

These assignments and original completion bits are unchanged. The EP8 closing
roll still plays full CORPORATIONS and WORTHLESS CLOUDS; hearing WORTHLESS
CLOUDS there does not replace its separate first-lifetime-want Jukebox unlock.
Missy's song also retains its TV-story unlock route. Earned valid song flags
remain after an expansion is removed.
