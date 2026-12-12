# BORE EP9 — native player-save candidate

This **experimental, separately linked** GBA edition is not the fixed December 9 EP4–9 patch set. It builds the current native life engine and the actual Last Tram episode together, using the original seven native pack slots. The follow-up candidate also links the actual thirty-bay Night Shift episode as native EP5, guarded by the existing EP4 installation. The native fighter renderer now uses the updated tapered joint proportions and a compact immutable circle-width table. The native kingdom caravan also has exact batch quotes and a premium-date calendar. The native candidate now adds nine-rival 2D/3D practice, a warehouse goal shortcut, capacity-safe caravan sales, Star Catch, 26 Gold Watch puzzles, correct partial cafe wages and a shared expansion/legacy directory. Remaining binary-overlay features are not yet integrated. Keep the verified all-nine-pack Location Continuity Edition as the playable fallback.

## Entry and saving

1. Open a saved player life, not the title creator or test map.
2. Pause → Story → EXPANSION PACKS (1–9) → EP9 Bore 1.5.
3. A begins or continues the saved trip; Select can import an existing eight-character card. Use the active character's look.
4. Open Notes on the waterfront with Start and press Select to return to the main life. This checkpoints the trip in the live player file state.
5. Use the normal SAVE GAME action or the existing save-on-leave flow. The native save policy, slot allocation and error handling are unchanged.
6. Reload the player and choose CONTINUE LAST TRAM. A fresh trip can be chosen with confirmation. Cancelling before a checkpoint leaves the previous card intact.

The card records episode day, phase, cash, friendship, pet/furniture progress, ranks, ending and return stop. The current player appearance overrides the stored appearance on entry. The card belongs to the player save, so it follows that household when changing the controlled Sim, and is not shared between different player files. Episode money and Jo/Rex relationships remain episode-local; they are not native household money or relationships.

## Native Night Shift

From a saved life, open Pause → Story → EXPANSION PACKS (1–9) → EP5 Doin' BorverTime (requires installed EP4). Your controlled Bore is the warehouse worker; there is no extra creator or locker. All 30 bays, guide, undo, retry and shift medals use the existing warehouse code and normal native input, sound and framebuffer. B leaves a bay; B on its preview returns to Story. The native candidate now returns all 30 best push counts and Gold/Clean medals to the current player file. Complete a bay, return to Story, and save normally. New clear milestones pay 50 simoleons, Gold adds 25, and Clean adds 25, for at most 3,000 across all 30 bays. Existing earned medals and better scores are retained; replays of earned milestones do not pay again. The pinned binary overlay retains its original session-only warehouse records.

## Later expansion navigation

The unified numbered directory shows all nine episodes, live mission completion counts, EP5 clear/Gold/Clean counts, and the current player's saved Last Tram day/encore status. The classic visual shelf remains accessible. Legacy Transfer and Export Expansion History are in the same directory. EP5 remains conditional on EP4; Select on its preview jumps to outstanding clears, Gold, then Clean medals. EP8's active journal offers R WATCH; arrows select/undo/reset, A turns, Select hints, L/R browse, and B returns. The transfer entry also remains available in the regular resident interface; cards display their actual page count and set identifier. Household relationship records are export data only until BORE 2 imports them.

The next source candidate also brings the five original Firefly Flip boards into EP7. Light all nine cells; A toggles a cross, R marks a shortest solution, Select resets, B exits. The display shows remaining flips and the exact minimum needed. The original PLAY event and reward rules stay in use. Export Expansion History now provides a separate optional record of cartridge-wide mission progress and current-player arcade, pet, warehouse and tram history. It is not a sequel importer or automatic award grant.

Moon Hop and Fruit Trail complete the native handheld's seven-game menu. They preserve the original obstacle widths, jump heights and five authored mazes; Fruit Trail has reset and reversible pickups. No new pet save fields. On a resident transfer card, Select reviews the actual encoded needs, skills, effect history and counters, with missing fields clearly labeled. A household companion warns when the future destination's structural relationship limits cannot represent the source graph; export remains read-only.

## Native fighter and kingdom challenges

EP4 Fight Modes now offers Rival Circuit and Comeback Challenge in both Arcade 2D and BALLZ 3D. The three original circuits select three distinct authored rivals and play a single full-health round per rival; two wins take the card, three sweep it. Scouting reports, rematches, change-rival and cancellation paths do not award any ladder wins, missions or championship. Comeback starts at 25 against 100 HP and uses the same round controller. The ordinary ladder remains best of three.

EP6's caravan now has Royal Dispatch beside Market Calendar. The four original commissions require 10 of each of two goods and the exact premium-day payout. The checklist uses actual stock reductions and this visit's sale receipt, reports short stock, an incompatible premium window, extra cargo, payout mismatches and insufficient wallet room. The report is read-only; leaving the wagon ends its receipt, with no additional rewards or persistent contract flags.

## Native fitting room and Gold Watch records

Choose Create a Bore in EP4 Fight Modes to edit a fighter for the current visit only. Build, skin, hair and gear colors are resolved from the active resident with optional overrides. The editor shows the actual Arcade idle sprite or the native BALLZ model. The 3D preview frames the projected spheres within its own panel, without altering match geometry; Start cycles front, Arcade 2D, side A, back and side B previews, L/R changes the two tabs, Up/Down selects a field, Left/Right changes it, Select resets, A applies and B cancels. 2D seat and trim are sprite-only, while 3D head and hair change display silhouette only. The nine rivals also have individual 3D head/hair silhouettes. No live resident appearance, unlock, save field or attack/collision attribute changes; the fitting choices reset when leaving Fight Modes. EP5 and EP9 continue to use the active save's resident with no creator.

EP8's shelf now opens Gold Watch directly, without requiring a live mission; closing credits remain gated by completed story missions. The native player file now retains best turns, solved and Gold counts for all 26 boards across visits and reloads. The regular non-linked build retains visit-only records. A completed board advances to an unfinished board, then one needing Gold. A 4,928-byte immutable lookup plus 52-byte offset table replaces the authored deck's search on input; exact distance/hints are independently checked by the reverse-BFS regression. The native candidate writes only an optional checked player-file chunk when scores have improved. No new fixed battery address or campaign reward.

## Native release family and saved passport review

Choose VIEW TRAVEL CARD in Last Tram's saved-trip menu to read the existing eight-symbol backup code, day/time, return stop, wallet, Jo relationship, Rex status, apartment upgrades, three game ranks and ending state without entering or changing the episode. The source-linked title now identifies itself as BORE EP9. The older pinned overlay title is unchanged.

The native delivery manifest identifies the exact source commit, all nine episode numbers, the seven ordinary BPS slot patches, the two linked episodes and SHA-256 checksums for the ROMs, patches and documentation. The packaging gate independently reconstructs each pack and the whole cartridge in forward/reverse patch order. EP5 requires EP4; EP9 requires a saved life. Do not mix these files with the regular seven-pack ROM or the pinned December 9 overlay patch family.

## New record review candidate

Native EP5's saved-shift menu now offers View Bay Records, showing all five warehouse zones, exact best push counts and medals, and the remaining one-time milestone wages. The review never enters gameplay or changes money, resident appearance or the save. The expansion history archive includes the new EP8 best scores when available and offers three read-only review panels. These changes are candidates pending their own tests.

## Restored native pocket customization

In EP7, press Select on the handheld care screen for Pocket Parts. Its five rows contain the original six head, eye, mouth, body and feet choices. A wears the outfit, B cancels, Select removes it. It applies to hatched pet stages, not the egg or dark sleeping screen, and is reset on leaving the visit or replacing the pet. The care record and active Bore's appearance are untouched. In EP8, Start opens the optional original six-row Watch portrait editor; A applies, B cancels. The small portrait uses the active resident's colors and appearance choices as its initial state. Editing never resets the puzzle or changes the resident or saved best scores. These are session-only cosmetics, not additional creators in Night Shift or Last Tram.

## Rotating Last Tram activity schedules

The trip clock now selects one of three authored course sets for Neon Stage, Fetch and Courier. First Set/Pier Dash/Market retain the original timetable-zero charts. After Hours/Low Tide/Docks and Blue Hour/Park Circuit/Cross Town add two different note charts, obstacle sequences and delivery routes. The schedule repeats every three game phases (the day cap and eight-symbol card remain unchanged); all three difficulties use the same timing and rank progression rules as before. Signal Box retains its original twelve-position platform timetable.

The venue displays the current course and exact CLEAR/GREAT payout for the highlighted difficulty before play, including the existing apartment and encore bonuses and wallet capacity. The receipt uses the same helper. No time or money is lost by declining the preview, and no additional save fields are needed. This follow-up requires its own native and pinned overlay tests.

## Compatibility and test limits

The optional 'V' player chunk contains one version byte and eight checked travel-code characters. A separate optional 'N' chunk contains 69 bytes: version, thirty unsigned little-endian 16-bit best scores, and two 30-bit medal masks. An optional 'J' chunk contains 27 bytes: version 1 followed by 26 best turn counts (zero unsolved, otherwise the board's verified par through 99). All three use the existing checked player-file writer, and are absent until progress is earned. No battery address range is reserved or overwritten. The game uses the ordinary save-slot sizing, checksum and allocation. Missing chunks are valid older saves and start a new trip. Duplicate, malformed or wrong-version chunks reject that player-file load before applying it. Older readers skip unknown chunks; saving a native candidate file in an older edition can discard its trip card, warehouse and Watch records (do not downgrade a native save if retaining earned wages/medals). Back up your battery and keep a manual travel code.

The optional build is `make native-ep9`. It produces `bore-native-ep9.gba`, a matching base variant, and its matching seven native BPS patches. It cannot accept patches built for the December 9 ROM; do not mix the two sets. The separate workflow includes host card and wrapper tests, inherited save/lineage/neighborhood tests, memory budgets, all original voices, pack split roundtrips and the compiled ARM episode entry fixture. A new host fixture executes the real player-slot serializer, checksum, allocation and two-pass loader against a simulated battery, including failed writes, capacity limits, wrong-version and duplicate chunks, player changes and a late household-load failure. The production slot fixture and all EP5/EP9 codec and wrapper gates passed at revision 924c712. The ARM link also succeeded but its redundant Makefile AWK memory check stopped packaging. The replacement single budget script is a hard limit for both RAM regions and ROM load addresses; the next complete compiled-cartridge fixture remains pending. A failed late household load restores the outgoing travel card and warehouse record, but this is not a general transactional rollback of every native field. Whole-game real-emulator power-cycle save/reload and physical cartridge QA remain necessary before promoting the native candidate.

## Verified fallback

- [Complete EP1–9 Location Continuity Edition](https://github.com/masong0508-lab/bore-gba/actions/runs/48811659738/artifacts/16537524585)
- [Upgrade from Depth Edition](https://github.com/masong0508-lab/bore-gba/actions/runs/48811659738/artifacts/16536133835)
- [Individual EP4–9 patches](https://github.com/masong0508-lab/bore-gba/actions/runs/48811659738/artifacts/16535744169)

## Expansion playability follow-up — Night Shift recovery

The warehouse Guide retains exact authored and one-push rejoins, and now recognizes a two-push correction of a single displaced crate. It checks the worker's reachable side before both pushes and confirms the authored next stand is accessible after the correction. The first instruction is marked 2 PUSH FIX; the next push is recomputed after the board changes. Unproven positions still display OFF ROUTE, immovable crates still show CRATE STUCK, and any guide use prevents Clean. The 30 original bays, medal thresholds, saved records and worker appearance remain unchanged. The new production host fixture enumerates two legal detours at every authored push boundary and follows each proposed fix. Native and historical overlay builds require verification before release.

## Native EP7 Fruit Trail route guidance

All five original Fruit Trail boards now show both steps left and the exact shortest number needed to collect the remaining fruit. R displays a legal next direction only if a full solution fits the budget; if not, the screen recommends Undo or Reset. The original movement, reversible pickups, authored limits, care rewards and player save stay unchanged. A 2560-byte immutable ROM distance table plus its 12-byte offsets replaces runtime path search; the minimum routes are 8, 13, 20, 22, 23 steps. The host regression compares every indexed state against independent forward searches and solves all five rounds through the actual R-hint controller path. Native builds remain gated.

## EP4 input and EP6 caravan follow-up

Arcade and BALLZ retain the most recent combat-button edge, with its original held modifiers, until a live physics step. A skipped render step or impact freeze no longer discards the press. No input crosses a pause or round boundary; separate presses are not merged into a throw. The host Arcade controller fixture replays both timing cases and the shared latch across 1,048,576 combinations. Native timing and 3D feel still need verification.

Royal Dispatch now offers an explicit, confirmed sale of only the remaining required cargo, using the current receipt, premium schedule, actual stock and remaining wallet capacity. A quote is rechecked before the sale; an already complete, mispriced, short or unaffordable commission is not charged again. Odd-unit split-sale rounding that makes the exact target impossible is reported early. No new persistent flags, money grants or save changes. The economy fixture checks 1,936 full/partial combinations and ledger conservation; hosted builds remain required.

## EP8 Watch journal and EP9 activity retry

Start in Gold Watch now opens a five-row board journal with all 26 titles, best turns, par and medal status. Up/Down selects a board, L/R changes page, Select jumps to the next unfinished or Gold goal, A opens it and B preserves the current puzzle. Start inside the journal retains the optional visit-local portrait editor. Neither browsing nor cancel changes the player record; selecting another board resets only the visit's live puzzle. Controller fixtures cover direct board 26 access, goal jumping and a mid-solve cancel before a par finish.

Last Tram failed activities offer R to retry the exact course and difficulty directly. A/B leaves the receipt; a successful retry advances the clock and grants its ordinary capped wage once. Cancelling a retried round leaves the previous trip unchanged. The native and overlay host replays drive an initial missed signal shift, a successful same-timetable retry and a cancelled retry. No new save bits, character editor or automatic rewards.

## Last Tram exact waterfront route guidance

Automatic guidance accounts for all three waybill states, current stop, automatic drop/load order, the two-parcel bag limit and the return to Dispatch. It indicates the next exchange or shoulder hop, minimum remaining crossings, and whether express, standard, or neither is still achievable. Manual waybill pins retain their existing behavior. The three authored express limits match the shortest complete routes (8, 10 and 6 crossings). A 486-byte immutable table replaces the old nearby-parcel priority rule; no runtime search or new save state. Host checks independently search and follow all 468 valid states; native and original overlay packaging remain gated.

## BALLZ clipped sphere rendering

The renderer rejects a sphere only when its full outer bounding box is outside the current clip rectangle. All three shaded layers, the original sphere proportions, depth ordering, and collision geometry remain unchanged for visible models. The shared disc scanline also skips an empty clipped row before forming its framebuffer pointer. No new static RAM. A host fixture compares the actual sphere/disc functions with an independent scalar rasterizer for all radii 0–52, screen edges, the fight HUD clip, and an inset preview clip (8,586 pixel-comparison cases). Native timing and link budgets still require measurement.

## EP6 Kingdom road-network report

Start > Road Network shows every building's coordinates and actual road distance to the nearest finished storehouse, or a specific missing-door/store/route warning. It includes unfinished building sites (including homes), distinguishes completed homes and amenities that do not need hauling, and respects the carrier engine's 254-step path limit. A single multi-source flood is computed when the paused report opens; no simulation map, reservation, goods, work counter or time is changed. The report uses bounded temporary stack memory and no new save or static RAM. The host regression compares 64 layouts against the actual carrier BFS maps and checks read-only behavior. Native compilation and hardware timing remain pending.

## EP7 handheld care checklist

R on the handheld care screen or A on Attention now opens a live six-row care checklist for medicine, lights, food, cleaning, play and false calls. It selects the first real actionable need, lets the player navigate other needs, and takes A only to the existing care icon; it never treats the pet or awards a mission automatically. Sleeping pets defer unavailable care, and false calls are deferred until real needs are addressed. B closes without changing age, care values or saved data. The read-only Stats screen also no longer adds an artificial care tick. The regular play-loop clock and existing action rules remain unchanged. Regression coverage enumerates 32,000 stage/flag/heart/mess states and checks direct navigation and read-only inspection; builds remain gated.

## EP9 additional waterfront shifts

The original three contracts remain unchanged. Morning Rush (8 crossings) collects three items from Jo's Cafe with a two-parcel bag; Studio Relay (6 crossings) links successive venue handoffs; Homeward Run (8 crossings) returns three parcels to Dispatch. The deck now shows its position out of six, and all new contracts share the same existing ranks, ordinary wages, wallet caps and save format. A final zero-crossing delivery at Dispatch remains legal when the crossing budget is exactly exhausted. The ROM route table grows by 486 bytes. Host checks cover six complete controller routes, a full-budget Homeward Run, 936 planner states and 2,772 bag/pin/stop cases. Build and packaging verification pending.

## EP4 longer Rival Circuit competitions

The three existing three-bout cards retain their original rival order and rules. Comeback Cup adds five distinct rivals (win three) and a final 25-versus-100-HP challenge; Grand Circuit adds all nine rivals in a new order (win five). Each bout uses the existing actual Arcade or BALLZ controller. The display reports bout and score totals and identifies the comeback handicap before play. Cancelling a bout retains its place, and replaying either card grants no career, mission, championship or duplicate save reward. No persistent fields. The expanded controller fixture exercises all 1,136 win/loss patterns in both modes, plus the existing cancellation, practice and fitting routes. Native and standard builds are required before promotion.

## Six-contract replay correction

The native candidate failed its controller replay at the original 2,400-frame limit. The old Night Mail walking fixture selected Up from the first entry, which now selects the sixth contract rather than Night Mail. Select the third entry explicitly and retain the original route, walking, manifest and quit/resume assertions. Add timeout diagnostics with replay name and HUD. The standard GBA build passed; native rerun is required. Do not relax the frame limit.

## EP7 Lantern Dash

The handheld now has eight games. Lantern Dash is a five-round, three-lane obstacle challenge: each approaching gate blocks two lanes, the top LCD row previews the next gate, and Left/Right moves one lane. The five rounds contain 4–8 gates (30 total), progressively faster and mirrored using the existing RNG. Collision is judged from the final visible lane. Three or more round wins use the original play/happiness/weight/mission rules; cancellation grants nothing. No saved fields, new static buffers or replacement of the active pet. The host suite adds all win/loss and cancellation routes, reward checks, 324 exact gate/preview/runner combinations, and mirrored full-win/full-loss replays. Native compilation and timing remain gated.

## EP6 all-season Royal Dispatch commissions

Royal Dispatch now has eight commissions instead of four, retaining the original four and adding Ferry Repairs (wood and planks, 900), Camp Supplies (wool and wood, 875), Beacon Glass (crystal and stone, 1,600), and Bridge Stones (cut stone and stone, 1,375). Each asks for ten of each good at its exact premium-window price. Every one of the eight premium goods now has a matching commission over the 64-day caravan cycle. The existing confirmed sale, partial receipt, purse limit, ledger and duplicate refusal rules are unchanged. Tests cover the complete premium calendar and 3,872 complete/partial combinations. No new saved flags or extra cash grant. Await hosted verification.

## EP5 mirrored warehouse practice

L on the bay selection screen switches between the original shift and a mirrored practice deck containing all 30 existing bays. The preview, movement, collision, authored path, one/two-push guidance, retry, undo and par are reflected consistently. The practice deck has a separate visit-local set of best scores and medals. Only the original deck is copied to the linked player save or eligible for wages; the active resident remains the worker in both. No new save fields or static RAM. Tests replay all 30 reflected authored paths, follow their actual guide, undo them and check separate medal records. Native and pinned-overlay packaging still require verification.

## EP8 Reverse Watch practice

Left/Right inside the Watch Journal switches the selected deck between Gold Watch and Reverse Watch; L/R still pages through titles. A enters the selected board, and cancelling retains the active puzzle and its history. All 26 reverse boards turn linked hands counterclockwise, with exact mode-specific par and hints obtained by reflecting dial states about their targets in the existing ROM lookup. A separate visit-local 26-score array tracks reverse medals. Only the normal deck is written to the existing player record; no extra rewards or saved fields. Regression coverage includes independent reverse-graph searches for every authored dial state, real controller solves of all 26 reverse boards, and cancellation without resetting a normal puzzle. Native and standard build gates remain pending.

## EP9 playable Jo's Cafe Table Service

Jo's Cafe retains instant Work, Talk and Cook. A fourth entry opens a three-difficulty Table Service shift with the active resident walking in a perspective room between a counter and three tables. A collects a fresh meal at the counter and delivers it at the highlighted table; wrong actions cost time and expired orders give no credit. Three authored order schedules rotate with the saved trip timetable; Easy/Normal/Expert serve 6/8/10 tickets at increasing urgency. Great means every ticket served; Clear requires at least two-thirds. Pay is the existing challenge wage and capped wallet, with no story rank or automatic relationship credit. Failed and cancelled shifts do not advance time or cash. The same-course retry and normal save format remain unchanged. The host fixture covers 36 full and three partial controller shifts, wrong-station rejection, cancellation, capped-pay quotes and actual cafe-menu payout. Native compilation and memory gates remain pending.

Cafe replay preflight: retain a released frame after the explicit start press. Independent keypad sampling reproduced all 36 perfect routes and the one-missed-ticket recovery at each difficulty with this gap. Keep the original courier five-second warning; label the foreground table above the HUD and draw the tray in the resident's depth layer. Native execution remains the authoritative gate.

## EP8 dirty-region clock rendering

Both Watch decks keep their stable heading, portrait and control strip on dial selection and moves. Cursor updates transfer 236×67×2 = 31,624 bytes instead of 76,800 (58.8% less transfer); turn, undo and reset updates transfer 236×107×2 = 50,504 bytes (34.2% less). Board changes and returning from the journal still force full redraws. Repeated hints already at the selected dial and empty undo/reset do no transfer. No added persistent RAM or save changes. Host framebuffer fixture compares cursor and solve transitions in both decks against a complete redraw using deterministic drawing primitives. Native link and actual hardware frame timing remain to be checked.

## EP9 Cafe interaction and depth polish

Table Service now buffers A only in the last two ticks of the current walking step, then resolves it against the exact arrival cell. Early taps do not carry across cells, and expired tickets clear a buffered action. Adds brief pickup, service, wrong-station and expiry feedback and seated customers with the waiting customer's raised hand, drawn behind the table top. No change to score thresholds, wages, trip clock, story ranks or save format. Tests add 36 full buffered controller shifts to the previous 39 replays and exercise all adjacent-cell arrival directions, early presses and expiry boundaries. New native and standard builds are required; real frame-rate impact is not yet measured.

## EP4 opponent decision recovery and range

Both fighter modes now avoid choosing attacks while the existing combat state is locked by attack recovery, hit/block stun or a throw. Cooldowns still elapse and the opponent may use its one legal airborne attack when in reach. On the ground, a selected attack outside its actual reach becomes a short approach rather than an empty swing; damage, collision, animation, move list, ladder and persistent records remain unchanged. Host tests exercise locked frames without RNG calls, per-move reach boundaries, both landing/airborne guards, and actual BALLZ attack selection. The existing AI fight simulations remain enabled. This is a gameplay and avoidable-computation change, not a measured FPS improvement; new builds and difficulty feel still need verification.

## EP4 BALLZ shadow clipping

Shadow ellipse projection, shading and immutable width lookup are unchanged. Reject wholly invisible shadow bounds and visit only rows intersecting the current clip; a row outside the horizontal clip also skips its rectangle call. No extra saved or static data. Adds 5,145 framebuffer comparisons with independent scalar ellipse widths across three clip rectangles, seven heights and five widths, including the large-radius fallback. Actual cartridge frame timing remains unmeasured.
