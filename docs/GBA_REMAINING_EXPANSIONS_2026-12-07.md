# BORE GBA — remaining expansion improvements

## Scope and starting point

This pass continues the verified seven-pack release at
`21877e5ed6b34cdd57a2a5d3cba59022e62b169d`. It concentrates on EP1
BORE-OUT MAN!, EP3 WORLD WAR BORE, EP4 BORTUA FIGHTER and EP8 BOREPILOGUE.
The preceding BOREZIES, BOREagotchi and kingdom improvements remain included.
The base game receives only the shared code needed by the expansion changes.
SNES, GodGuy, historical builders and original assets are unchanged.

The downloadable set identifies its actual rebuilt source in
`SOURCE_COMMIT.txt`, and records every payload's size and SHA-256 in
`MANIFEST.json` and `SHA256SUMS.txt`. Use all patches from that same set.

## EP1 — BORE-OUT MAN!

The ship's three-system repair console now judges the cursor position visible
when A is pressed. Previously it advanced the cursor before checking the input,
so an edge hit could be rejected, or a position just outside the green zone
could be accepted. The green zone's right edge now matches its drawn width.

Each system has its own result lamp: green for repaired, red for failed. A later
success no longer lights an earlier failed system. Holding A through a result
cannot complete the next system. B or START leaves the console immediately,
including during result feedback, retaining only repairs actually completed.

Spacewalk controls now include **hold L to brake**. Equal positive and negative
velocities coast symmetrically; thrust, speed limits, oxygen use and the tether
remain as before. B or START reels you in from the briefing or the game. The
briefing and result text fit their panels, and a cancelled briefing clears the
previous run's repaired-panel count. Partial jobs retain the existing payment
rules; training credit still requires all training panels.

The console redraws and copies its moving gauge, warning and lamps rather than
the full screen every frame. In the 600-frame host comparison, display-copy
work fell from **46,156,800 to 8,874,720 bytes**, about **80.8% less**. Tests use
the real font and compare framebuffer/LCD pixels at input boundaries.

## EP3 — WORLD WAR BORE / Front Line

**Command → Squad Report** shows each active recruit's rank, name and health,
plus reserves and incoming recruits. Incapacitated recruits display DOWN.

Training selects the most experienced living recruit who can still be promoted.
One lieutenant no longer prevents the rest of the squad from advancing. Ties
retain their existing deterministic order and the promotion thresholds stay
unchanged.

Medics do not spend requisition when everyone eligible is fully recovered.
Training excludes incapacitated or departing recruits. The recruit purchase
requires space for all six and a run that can use a squad; solo runs, endless
reserves and a full reserve roster no longer waste requisition. Useful purchases
still charge their original prices once.

SELECT replaces the squad's previous route when switching FOLLOW, HOLD or
CHARGE. FOLLOW also refreshes a destination that has fallen behind the player,
while allowing the current tile step to finish. The shared limit remains one
path calculation per logic step. These shared order improvements also apply
to BOREZIES survivors; contracts, cure assistance and the two modes' independent
installation gates are preserved.

Fixed Command labels no longer occupy mutable menu buffers. This removes
**164 bytes of explicit EWRAM allocation** on the 32-bit target; use the hosted
linker's memory report for the final combined totals. Targeting also reuses the
nearest-target distance already found by its bounded scan.

## EP4 — BORTUA FIGHTER

Every Arcade opponent and continue now begins with **zero round wins**. The
previous match's wins could carry over and end the next best-of-three early.
Round wins still accumulate normally within each individual match.

Both Arcade and BALLZ pause menus now have **MOVE LIST**, using each mode's
actual attacks, guard, throw, jumping and camera controls. Close the move list
to resume the match, or use the separate quit entry.

BALLZ correctly mirrors only the horizontal component of an alternate limb,
and applies the mirror once to the attack keyframes. Height and depth no
longer invert; ordinary idle and jump endpoints remain continuous. Projected
spheres draw from far to near, so a distant body part no longer paints over
a nearer one.

An airborne fighter hit or knocked out now continues falling instead of hanging
at its current height. Hit-stun and knockout states retain their timers; the
ordinary jump trajectory, throw arc, horizontal knockback and single vertical ring-out
fall update are preserved. Seven targeted production-core routes cover this
correction in addition to the pose and match tests.

BALLZ reuses the inactive Arcade HUD caches for health, damage trails and round
markers. Full HUD redraws invalidate the caches, including returns from pause
and help. The clock redraws when an overlapping bar would erase its edge.
In **240 unchanged HUD frames**, bar/clock rectangle drawing fell from **5,280
calls / 1,425,600 pixels to zero**. This measures avoided drawing work, not
console frame rate or complete-screen transfer bandwidth.

## EP8 — BOREPILOGUE

All twenty chapters now have two concise field-note lines in the active mission
journal. They identify the relevant venue, social action, household requirement
or timing condition. SENIOR DISCOUNT now explains that Fourth Meal is available
at Taco Bore from **6 PM until 4 AM**.

The four large money goals display an **EARNED current / target** line and
progress bar. The existing earnings rules still apply; opening funds are not
a free completion and spending can lower progress. An already completed money
task remains visibly complete. The new display reads the current cash and saved
baseline without changing them, even when the baseline needs repair during
normal progression.

GRANDMA'S RECIPE now requires the grocery purchase at the checkout. Merely
entering the store no longer completes BUY THE INGREDIENTS. Its final task
clearly asks for a guest at home for dinner. The mission and task positions are
unchanged, so older completed task bits remain completed.

The mission journal offers direct travel to the next unfinished venue action,
as it already did for explicit visit objectives. After an action completes,
the destination advances. It offers no duplicate cab trip while already at the
next action's venue. This also helps the other expansions' venue-action goals.

SNOWBIRDS and WORLD WAR BORE's day objective no longer count a day immediately
when started on day 255 of the saved byte cycle. An unused flag in the existing
nine-byte mission record distinguishes that anchor; task bits, the older guest
flag, offsets, checksum and format remain unchanged. Older valid records retain
their original interpretation. The inherent byte-cycle limit remains 256 days;
the affected shipped objectives require one day.

## Shared optimization and preservation

Pack completion counts validate the relevant saved ledger once and count its
bits locally. EP8's twenty-mission count now performs **11 SRAM byte reads
instead of 240**, with identical results for valid and damaged records. It does
not inspect mission-table pointers belonging to absent packs. This helps pack
menus, completion checks and song-reward reconciliation without adding a cache
that could become stale.

All seven pack IDs, fixed ROM slots, mission counts, existing completed missions,
saved pet forms, realm formats and original 54 voices remain. No SRAM record
grows and no new persistent global buffers are introduced. The emergency Return
to Earth option remains available after removing EP1. EP7 time remains suspended
when that pack is absent.

## Expansion song rewards

This pass retains the existing assignments; it adds no substitute reward songs.

| Pack | Required completion | Songs unlocked |
| --- | --- | --- |
| EP1 BORE-OUT MAN! | No dedicated song assignment | None |
| EP2 BOREZIES! | All 5 missions | STAGED THE FULL PERFORMANCE |
| EP3 WORLD WAR BORE | No dedicated song assignment | None |
| EP4 BORTUA FIGHTER | No dedicated song assignment | None |
| EP6 THE LAND BOREFORE TIME | All 16 missions | HOT DAMN |
| EP7 BOREagotchi! | All 15 missions | OHIO HOE |
| EP8 BOREPILOGUE | All 20 missions | CORPORATIONS (YOU'RE WINNER); DUCK & COVER; HERE TODAY (MISSY'S SONG) |

EP8 retains its full-song CORPORATIONS then WORTHLESS CLOUDS closing rolls and
the completed-pack replay entry. Playing WORTHLESS CLOUDS in the credits does
not grant its separate Jukebox reward. Its original first-lifetime-want unlock
remains. Missy's song also retains the TV SHOW & TELL route. See
`EXPANSION-SONGS.md` for the complete rules and old-save reconciliation.

## Verification and limits

The five focused commands added to the existing GBA workflow are:

```sh
python3 tools/test_space_expansion.py
python3 tools/test_frontline.py
sh tools/test_bortua3d.sh
python3 tools/test_bortua_expansion.py
python3 tools/test_expansion_guidance.py
```

They execute production C under address/undefined-behavior sanitizers, covering
the repair loops and display boundaries, squad purchases/orders, fighting match
flow and projections, all twenty EP8 field-note layouts, money previews, day
rollover, save/resume, corrupted ledgers and missing-pack pointers. Each concrete
bug was checked against the earlier production behavior. Independent review
caught and corrected an initial fighter idle-pose discontinuity and a money
preview that could repair saved accounting during drawing.

The inherited workflow also rebuilds full/base/creator cartridges and all seven
matching BPS files, tests all 128 installation subsets and patch order/repeated
application, validates runtime headers and all 54 original voices, and runs the
existing mGBA hospital/awakening checks before creating the complete set.

Host operation counts establish reduced work in those tested paths. They do
not establish physical-hardware FPS or an end-to-end controller playthrough of
every mission, full launch/descent, or every fighting opponent on an emulator.
Deliver the exact pushed revision's artifact only after all four GBA workflow
jobs have succeeded.
