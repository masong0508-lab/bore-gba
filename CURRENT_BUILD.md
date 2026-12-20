# BORE 1 current build and continuation

## December 19, 2026 • BOREagotchi! on Game Boy Advance

Starting revision `6f7df4187cd8f52e20d1c29c7d7139a84dae4601` already includes the head of PR 106. EP7 has two editions. The linked version starts at `source/gotchi.h`. The separate December 9 update starts at `tools/pack_updates/ep7_handheld.c` and uses the original row pointers patched by `ep7.py`. Both use `source/gotchi_case.h` for the shaded case, hatch progress and hunger and happiness meters. The linked game also restores the sleepy eyes, gives the two direction games clear arrow cues, improves dark-screen readability and clears timed prompts on return. No changes to the 20-byte pet record, pack IDs, UI key bindings or SNES builders.

Local checks cover 4,608 scene and palette combinations, 200 meter and icon states, 62,208 costume and facing pairs, 290 game routes and 32,000 care states in `tools/test_gotchi_games.py`. The December 9 Thumb overlay passed 256 game routes and 42 exact direction poses in `ep7.verify_gameplay`. In mGBA 0.10.5, open Expansions, go left twice, press A, then Up and A for The Handheld. Both versions hatched the egg, opened Pocket Parts, applied an outfit and returned to the pack menu. Local builds used GCC 14.2.1 with the devkitPro GBA startup object, gbafix and a separate four-byte EWRAM definition of the startup library's `fake_heap_end` for Debian newlib. Check the hosted package workflows and physical cartridge timing before release. The December 9 BPS stays separate from the linked cartridge.

## December 13, 2026 • BORE for Super NES M65

Parent d4c25d5ba5f6528989eab61ef521dbbeedbc7af5 contains M64 and the GBA Pier Mix. [M65](snes/bore1/milestone65/README.md) leaves GBA, the older builders and M61 input hashes untouched. Use the M65 Actions run for the standard and conservative cartridges. The publish job checks the exact player manifest after the gameplay, inherited and audio jobs, adds versioned downloads to the existing latest release and compares the downloaded bytes.

In Create a Bore, Y rotates by 45 degrees, Select undoes or redoes the last edit and Job shows starting pay and skill. studio.py uses a compact GSU plot loop, eight 4 KiB rendered pages in 70:1000–8FFF and a scratch record at 70:9000. Preserve the battery prefix, the version 0x64 optional profile, WRAM 1C64–1C9E and clean_run.py scratch 1CA0–1CA3. In Boardwalk Jam land a flip and grind without bailing on each lap. X retries at the finish for one Rest.

Build with build_milestone65.py and package.py in the milestone folder. smoke_port.py checks eight VRAM hashes, two complete rotations, GSU completion, reversible edits, cold saves, perfect and missed laps and the retry gate. See .github/workflows/bore1-m65.yml for offline reproduction, save fixtures, instruction models, Snes9x NTSC and PAL routes and audio. Use Snes9x for the 4 MiB Super FX map, stock for bsnes. SA-1 remains experimental. Next investigate a 2 MiB compatible FX layout and test cartridge resets and real hardware. Keep M64 as a fallback.

## December 13, 2026 • BORE for Super NES M64 and the Pier Mix ride on GBA

Parent de0bd52a09eabcdeae3a6229fede475970d4fd0f includes PR 106. Keep the previous M63 release and the four M61 input hashes in milestone62/inputs.json. [M64](snes/bore1/milestone64/README.md) builds BORE-FX2.sfc, BORE.sfc and BORE-SA1.sfc in standard and conservative versions. The new Super FX 2 target is for Snes9x. superfx.py relocates the upper 2 MiB and studio.py generates programs for four character views. The GSU plots each turn. The main processor handles the simulation, drawing the rest of the game and changing the palette. Hardware compatibility needs testing, particularly the high ROM mapping and scratch RAM beyond the 4 KiB battery. The stock edition remains available.

Create a Bore adds independent colors, a six-letter name and eight starting jobs. Preserve WRAM 1C64–1C87 and the optional 11 bytes at E18 + 64 × slot. Snes9x passed all 13 gameplay routes at both speeds for stock NTSC/PAL, FX2 NTSC/PAL and SA-1 NTSC, plus the music and transition suites. smoke_port.py verifies GSU completion, VRAM against all four expected views, cancel, save, cold Continue, damage fallback and skating. Stock and SA-1 also passed the inherited model suites. The offline kit reproduced the player ZIP byte for byte. Use .github/workflows/bore1-m64.yml to repeat these checks. The follow-up to 6d9abec6ae080373bcb98d5178f060b1c888e151 keeps the old view visible until the next tiles are ready, then updates only the portrait at the start of vertical blank. A frame-by-frame check in smoke_port.py caught blank or partial images on the earlier build. It passed on all five targets after the change. The first three turns hold the old view for three frames each on NTSC FX2, then cached angles take one. The revised offline kit reproduces the new player ZIP. The bsnes libretro GSU map exposes only 2 MiB and showed a black screen on the 4 MiB FX2 cartridge. Use BORE.sfc for bsnes and BORE-FX2.sfc for Snes9x. Next investigate a 2 MiB layout with compressed assets before a physical GSU-2 target.

GBA [EP9](docs/GBA_OVERTIME.md) now takes a custom guest to Danny's stop. Up on the Direct ticket adds Jo's three-stop Pier Mix run. Start after the closing film returns to the pier with an ending-specific message. See tools/pack_updates/ep9_guest.h, ep9_trip.h, ep9_steel.h, danny.py and danny/station.h. The Danny input remains 4fcefee497a5ebf8a0e085f9dbe46e598aae95db. The title route still owns the working memory for the crossover. EP5 adds a sixth Precision Shift card, Night Owl (bays 04, M11, 16, M22, par 41, 44 pushes). EP8 adds four Lockstep boards (pars 9, 11, 12 and 12) and two Watch Relay routes, Late Shift and Homecoming. EP4, EP6 and EP7 retain their previous gameplay. Applying the six BPS patches to either December 9 input preserves EP1–3. The full result is f3c567941a5260e394f2f133612281d813e6be84ec49bf92b80508ff8a728606. mGBA passed guest editing, the three pickups, return, session isolation, full intro, persistent files, reset and Continue. A separate controller recording reached the good ending and returned to Jo. Storage and sanitizer tests passed. Next test the other two ending messages and long-lived saves on hardware.

## December 13, 2026 • BORE on Super NES M63 and the GBA tram stop

Integrated base 226267c491274787446b7d87144d32b748a97697 includes the head of PR 106. Use [milestone63](snes/bore1/milestone63/README.md) for the SNES port and [the travel guide](docs/GBA_OVERTIME.md) for the separate handheld patches.

- M63 reuses BORE’s GBA title, logo, glyphs, town and character art. The SNES menu, player picker, eight-story shelf, Pause grid, My Sim and Room Studio use native selectable maps. The original HUD font and save layout remain intact. Standard stock ROM SHA-256 is ed3c7147c354748f74a20c06757eb20f0c39b569d4703c5b5ec6135c0d4a173c. Bank zero retains 965 bytes on stock and 180 on SA-1. The offline source kit rebuilt all four cartridges. Checks cover 401 recovery inputs, nine inherited groups, the venue and music models, 13 controller routes per speed and target, and the audio and transition routes. Snes9x covers stock NTSC, stock PAL and SA-1 NTSC. Real hardware timing, especially audio and forced blank transitions, remains to be checked.
- GBA EP9 removes the title and shelf shortcut labels. Start at Last Tram on a guest trip opens the platform. Direct continues the first usable Danny story or starts on the street, with a marked return stop by Potheads. The optional opening, file menu, ticket, stamps and waterfront pay remain. See tools/pack_updates/ep9_steel.h, danny.py and danny/station.h. The full December 9 cartridge after applying EP4 through EP9 has SHA-256 762392797b272a25dca8181cfe3b1c9fa566fa462ab14b7ddf2b825fc2bf71de. Both base and full patch chains preserve EP1–3. The mGBA controller replay covers a direct session, the film, persistent save, reset, Continue and return. Storage and sanitizer checks cover guest saves, the EP9 challenges, warehouse and room scoring. The two engines still share only tickets and checkpoints. Active households must save and begin a title trip to take the train. Next verify the stop on handheld hardware, including long-lived story files.

## December 13, 2026 • BORE on Super NES, M62

Continue the original isometric SNES game in [milestone62](snes/bore1/milestone62/README.md). The integrated source base is main `2029b598f3402f0d7b20ed7d970ec26574fff738`. The cartridge inputs retain M61 `c9751fb40bb33208db7cdcc743e56ab0cd7a12e7`, workflow 47201745134. [inputs.json](snes/bore1/milestone62/inputs.json) fixes their ROM and label hashes independently of the historical release status. Preserve M61 as a fallback. GBA game and patch content is unchanged.

Use [the player guide](snes/bore1/milestone62/START_HERE.txt) for the new menus. START then Y opens My Sim, including nine careers, eight skills, household routines and Boardwalk Jam. START then X opens Room Studio at home. The Skate Park counter also launches the run. The standard stock ROM SHA-256 is `6055b3385efef7b7f24122bbd9545b45efacf4da478c8ed23f3ca32a1ffd3b00`. The player archive includes both stock and experimental SA-1 with two audio transfer speeds.

Local verification covered 401 recovery inputs, nine inherited groups, the venue and music models, 13 gameplay routes for each of six speed/target combinations and four audio routes on each of three targets. Snes9x stock NTSC, stock PAL and SA-1 NTSC passed migration, damaged optional records, room editing, promotion, household and skate routes. A clean source kit rebuild reproduced all four binaries. Real hardware timing remains unverified. The 16-lot, 24-cell, eight-member, ten-visible limits remain. Keep WRAM $1C00–$1C63 and relative battery records $0E00 and $0E40 reserved. Respect the new bank windows and remaining 996 stock / 211 SA-1 bytes before $FFC0. Next work includes independent house geometry, story-specific goals and more skate courses.

## December 13, 2026 • A round trip to Danny Steel in BORE EP9

Started from main `42ae7e46658fd7cafb3e2a40701549eff304e0f6`. The player deliverable is the **six numbered BPS patches** from the expansion workflow. Apply EP4–9 in order to a December 9 base or full cartridge. With all packs present the result is 32,702,464 bytes, SHA-256 `5e4135bc31b8e419f04f02796bb372dcd26c1998557155b64948bff7c604e416`. [Controls, install order and save guidance](docs/GBA_OVERTIME.md).

- EP4 adds Crossover Cup, a six-bout contest across both engines. EP5 keeps its own Doin' BorverTime tile and Fighter dependency. Stockroom has six new five-crate bays and their mirror layouts. EP6 adds Crown Run, EP7 adds Treat Tower and EP8 adds Lockstep. The TIP2 shelf exposes two tip pages and retains old-pack detection.
- EP9 adds six Night Line puzzles plus The Last Days of Danny Steel at the Last Tram desk on a guest trip. A new letter or Potheads shift stamps the ticket for up to 30 waterfront cash. Resident trips keep their live household intact and cannot replace RAM with Danny. The independent source-linked build gets Night Line. The Danny connection is specific to the December 9 patch family.
- Use `tools/build_ep9.py --resident-candidate --danny-source <checkout>` with the other arguments in the expansion workflow. Pin `masong0508-lab/danny-steel-sprite-intro` at `4fcefee497a5ebf8a0e085f9dbe46e598aae95db`. The adapter builds temporary copies of all campaign sources with the opening, arena and a reduced pose cache that keeps the sidestep and knockback guard poses and the Park Shed ring stances. The game's own painters draw streets and uncached poses on demand. Check timing on hardware before claiming equivalent performance.
- The guest program occupies unused space starting at file offset `0x1113000` below EP1 and an additional bank beginning at `0x1BA0000`. The handoff at `0x0203FF00` holds a volatile ticket, options and validated chip capacity. A return restores the travel code, then restarts BORE when leaving the waterfront. The flash driver uses eight waits. Danny saves alternate two checksummed copies of both story files in erased space. A full or unsupported device falls back to session play.
- Flips 1.98 rebuilt the December 9 base and full, Circuit, Encore and Closing inputs with unchanged EP1–3. The compatibility suite passed 128 old layouts and 577,368 mixed checks. All 256 optional layouts passed EP9 slot and original-voice checks. The standard complete set and 401 SNES source pins passed. Native wrappers, linked travel and the simulated SRAM and flash interruption tests passed.
- mGBA 0.10.5 ran both Cup starts (7 and 9 points), 12 Stockroom solutions, Crown Run receipts, Treat Tower, all six Lockstep boards using a journal fixture, Last Call and the Danny round trip. A new story found the letter and returned to Jo for 30. The emulator regression covers the film, session-only mode, two alternating saves, reboot and Continue. Remaining checks include physical cartridges, end-to-end Danny endings, late-game performance and every household and mission route.

## December 12, 2026 • Survival and Last Call for BORE EP4–9

Started on freshly fetched main `74552fff7d0f3500dc38ad4b62ae4e377de368c6`. The remaining original BORE PR #106 through `1cac1846dd446e6f533efcc6a85e10346eacc303` was already an ancestor. See [the controls and patch order](docs/GBA_OVERTIME.md). The numbered set contains six BPS files. Apply them to December 9 base or full, EP9 last. The full-input result is 28,966,912 bytes with SHA-256 `8e295a736cf224590a64666a098cf3e12d09f692f3906832ad0305456d78ae9b`.

- In `tools/pack_updates/`, `practice.c` adds separate Arcade and BALLZ Survival scores for this visit. `ep9_last_call.h` and `ep9_trip.h` add three Last Tram job routes with one retry and a single capped payout. EP9 takes 213,710 bytes before padding.
- `night_shift.c` adds four Precision Shift cards. `ep6_dispatch.c` offers three load sizes for eight seasonal orders. `ep7_handheld.c` adds Lantern Rush. `watch.c` adds three Watch Relay routes. No save fields changed.
- `ep5_shelf.c` adds challenge hints on Up or Down. `tools/build_pack_updates.py` tags EP4–8 with TIP1 just before their final CRC adjustments so older packs keep their original details. The EP5 tile still accepts the original Fighter header. The installer checks include the previous unextended five-pack image.
- Flips 1.98 rebuilt the exact targets on December 9 base and full plus Circuit and Encore before EP9. EP1–3 matched their inputs. Passed 128 old install upgrades, 327,680 mixed CRC combinations, 256 layouts after EP9, 54 original voice offsets, complete-set packaging, 86 shelf routes, 108 Last Call shifts in both host configurations and the 401 SNES recovery source checks.
- mGBA cleared Survival in both modes (15 and 18 points), replayed Comeback Cup and Grand Circuit, solved the five Precision cards at par, cleared 40 Rush gates and paid out Last Call after a final-job retry. The 24 wagon receipts used seeded dates and inventory. Relay golds used an active mission fixture. Guest replays checked all three tram endings, six waterfront express routes and Soundcheck. Physical GBA timing and a full natural campaign remain unmeasured.

Check the GitHub Actions player artifact against all six local payloads before distribution. Keep the shared shelf version and the independently installable slot tags in sync for future challenges.

## December 12, 2026 • Dispatch route label and final EP4–9 reference

Follow-up to `3405a0d520e5c1c5f3fde4ce9db93c9e19fb8c6d`. mGBA showed the correct minimum crossing count on all six waterfront cards but the label was missing. GCC reused r1 after a Thumb-1 return had replaced it with the link address. `tools/build_ep9.py` and the native EP9 target in `Makefile` now use the normal caller-saved register convention with `-fno-ipa-ra`. `tools/pack_updates/test_ep9_bridge.py` drives the guest through the actual Dispatch menu and reads all six cards from GBA video memory. It reproduced the missing text on the prior build and passed with the correction.

The new December 9 full-input reference is **28,966,912 bytes**, SHA-256 `3a19463e6408a2cab569099894e090abeb2fe9f8fdc11676f7444031dc0683d4`. The EP4–8 patches are byte-identical to the preceding checkpoint. All six files passed Flips on base, full and Circuit copies. Episode 9 remains 210,198 bytes before cartridge padding. mGBA displayed each label and minimum, cleared all six express routes, delivered the final Homeward Run parcel on the last ordinary crossing, checked an expired shift and replayed Soundcheck. All 131,072 battery bytes after the initial BORE startup were unchanged through the visit. The December 9 original and updated ROMs initialized identical batteries. The guide below still applies. Check hosted player patch hashes against this reference. Real cartridge timings remain open.

## December 12, 2026 • BORE expansion packs 4–9

Started from freshly fetched main `2ca8fb2f30c4fff5ccbe297d53be7e9a014e7f47`. Integration checkpoint `0001f13990bc0db2147ce36194fb00a0f6c4a9ff` contains the outstanding original BORE work through #117 `b6e15ac3bd7869d1ceae451f360b0b0985f2afca` and #107 `6ff5ac01871c68f978e8e8a5b98d97062641117c`. The original game stays BORE. The ninth expansion is Bore 1.5.

The [six-patch player guide](docs/GBA_OVERTIME.md) targets the December 9 GBA base or full ROM. Build with `tools/build_pack_updates.py --no-installer`, followed by `tools/build_ep9.py --resident-candidate --player-patches` as in the expansion workflow. The numbered player directory contains only EP4 through EP9. Keep the linked native build and its persistent record formats separate. No changes to the December 9 EP1–3 slots or to the original save format.

- `tools/pack_updates/ep5_shelf.c` and `ep9.c` provide guest and active-life entry for the warehouse and waterfront. The ninth tile needs a valid EP9 bridge. Tile five needs EP4 installed to play.
- `practice.c` shares the five card definitions in `source/rival_circuit.h` and adds the bout results strip, scouting reports and final-bout handicap. Separate source-engine AI improvements belong to the linked builds.
- `night_shift.c` adds a three-bay Precision Shift alongside Mirror play. `ep6_dispatch.c` confirms remaining quantities for eight orders. `ep7_handheld.c` adds Lantern Dash and shortest Fruit Trail moves. `watch.c` adds the reverse deck and notebook. `ep9_soundcheck.h` adds a three-cue stage puzzle to the six manifests, rotating courses and playable café.
- The local full-ROM reference is **28,966,912 bytes**, SHA-256 `4c25d21f98bc7502d43483738e4fa8870429dd7d9ed4c730cd8640c337b933a7`. The pre-EP9 patch build is `9c342af654d5b035b53d466b433d13e03647de788153a30cd9a05ca28df79db2`. The local tests cover 128 old layouts, 172,872 mixed CRC checks, all eight EP1–3 combinations after each player patch, all 59 shelf paths and both bridge returns. Flips 1.98 applied the actual files to the base, full and earlier Circuit input with byte-for-byte comparisons. The complete package check and save, household, neighborhood, budget, transfer, fighter, kingdom and native directory regressions passed locally.
- The final ROM passed 970 Fighter menu routes, 184 EP7 routes, eight confirmed dispatches and all 26 reverse boards. mGBA played the 2D Comeback Cup and 3D Grand Circuit, entered both new title-shelf visits, checked returns, and cleared all three Soundcheck cues for 120. Those replays preserved the battery. Separate overlay runs exercised all ten circuit combinations, the 81-push shift and both new handheld paths. Physical hardware timing remains unmeasured.

Hosted evidence is recorded against the exact pushed commit by GitHub Actions. Check the six BPS payloads against the local reference before distribution. Future work includes hardware frame pacing on longer fights and linking remaining guest-overlay conveniences to the current source engine without introducing extra save bytes.

## EP9 cross-game objective — Legacy Transfer

EP9 remains part of the original BORE, not a separate BORE 1.5 product. Add original-character export and compatible stats/effects transfer to the actual sequel according to [the shared Legacy Transfer plan](docs/LEGACY_TRANSFER.md). Resident and household export are implemented in the candidate branch; the original share-code behavior and verified release artifacts remain unchanged. Sequel relationship reconstruction and additional effect mappings are still outstanding.

## December 11, 2026 • Fighter preview palette continuity

The optional fighter preview camera/framing candidate is extended to keep custom skin tones consistent across existing skin-colored top/bottom regions while retaining explicit gear overrides and age restrictions. Added 112 age/skin/gear cases to the existing actual palette and preview tests. The preceding frame-only native run 48925183263 was superseded; current source checkpoint f0bb15ecf7cf078446add94e4bd798133e73093d has native run 48926220226 and standard GBA run 48926220240 queued. Main remains the verified 2ca8fb2f30c4fff5ccbe297d53be7e9a014e7f47; no new ROM or hardware timing claim. Sequel's idle-cache household regression passed; PS1 transfer rendering is relocated to the existing CREATE overlay on its separate integration branch, with the unchanged memory gate pending.

## December 11, 2026 • Rotating Last Tram and native cosmetic checkpoint promoted

Fast-forwarded main from 4e598327e4e1c57b53f54d4283b1bc33248da006 to 2ca8fb2f30c4fff5ccbe297d53be7e9a014e7f47, after source-equivalent native run 48922575940 and original overlay run 48922575898 passed, together with full standard GBA run 48922657221 and all four SNES regression jobs in 48922656959. [Native nine-episode artifact 16593977745](https://github.com/masong0508-lab/bore-gba/actions/runs/48922575940/artifacts/16593977745), [complete standard set 16595831129](https://github.com/masong0508-lab/bore-gba/actions/runs/48922657221/artifacts/16595831129), [older nine-pack compatibility cartridge 16594457988](https://github.com/masong0508-lab/bore-gba/actions/runs/48922575898/artifacts/16594457988). The two later commits beyond the native/overlay tested source changed documentation only. Tests include 108 rotating EP9 controller routes, all 36 courier replays graded GREAT, 18,432 wage combinations and 27 venue previews, 62,208 pet outfit/stage/facing checks, all 42 portrait choices, and retained save gates. Native EWRAM 5,016 bytes free, IWRAM 640 free. Do not mix patch families.

The sequel's transfer regression 48923774365 passed the v56/v57/v58/v59 migration, 24 native relationship permutations and actual family companion matching and confirmation. Its PS1 resident-memory gate is still unresolved. Candidate recipient was synced with main and now caches only validated archive indices during paused matching; final confirmation repeats exact packet and identity checks. New idle/corrupt-confirmation regression awaits CI.

New original BORE follow-up: the optional Fighter fitting room frames the actual projected spheres inside the left preview, keeps existing depth/material order and uses Start to cycle front, Arcade 2D, both sides and back. No battle geometry or save data changes. Added actual projection bounds checks across 2,304 body/style/view combinations and controller cycling. This source revision requires its own hosted verification.

## December 11, 2026 • Verified persistent EP8 checkpoint promoted; rotating EP9 course candidate

Fast-forwarded original BORE main from 42857734a9caf0efdeefbfa69b2de989dbd2129c to 4e598327e4e1c57b53f54d4283b1bc33248da006, after the exact source-equivalent native run 48919348974, complete standard GBA run 48919402672 (including visual smoke), and full SNES run 48919402701 passed. Standard complete set artifact 16593781198: https://github.com/masong0508-lab/bore-gba/actions/runs/48919402672/artifacts/16593781198 . Native follow-up artifact 16593152256 remains separately available; do not mix standard and native patch families. Follow-up branch native-expansion-records-next is based on this promoted main.

The previous cosmetic host tests on jobs 150460341131 and 150460590231 passed 62,208 Pocket Parts costume/stage/bob facing-pair comparisons and all 42 original Watch portrait options. Native memory budget passed with 5,016 EWRAM and 640 IWRAM bytes remaining; standard 5,128 and 640. Subsequent changes superseded full package verification; do not claim a new cosmetic ROM artifact yet.

EP9 now rotates three authored charts/courses/routes using the existing trip day and phase, keeping timetable zero exact. The three difficulty selections display the current course and wallet-capped clear/great wages, and the receipt uses the same payout helper. No changes to the existing travel code or active resident. Independent bounded route simulations for nine authored courier course/difficulty combinations cleared with all deliveries and real traffic penalties; shortest scripted routes use 17–56 intersections. New host fixtures cover 108 full controller replays across all twelve timetable positions, 18,432 wage combinations, and 27 actual menu quote previews. Native, standard GBA, SNES and old overlay verification are configured on the follow-up branch. Current full gameplay builds remain pending; physical hardware performance is unmeasured.

## December 11, 2026 • Verified native record package; Pocket Parts and Watch portrait candidate

The native [persistent-score run 48919348974](https://github.com/masong0508-lab/bore-gba/actions/runs/48919348974) passed and published [artifact 16593038865](https://github.com/masong0508-lab/bore-gba/actions/runs/48919348974/artifacts/16593038865). The exact follow-up revision 4d9b5aeb8338b3f6871bd97de2f2292619b7a006 also passed [native run 48919924922](https://github.com/masong0508-lab/bore-gba/actions/runs/48919924922), publishing [nine-episode artifact 16593152256](https://github.com/masong0508-lab/bore-gba/actions/runs/48919924922/artifacts/16593152256); its wire run 48919921158 passed. These verify 3,072 directory routes, 26 actual Watch controller solves, 4,928 exact puzzle states, all 16 archive layouts, five-zone warehouse review, real player slot parsing/writing, and owner isolation. Remaining native memory: 5,016 EWRAM and 640 IWRAM bytes. Prior standard GBA build job 150454526024 passed; full package and full SNES checks remain pending at this checkpoint. Keep the existing main verified checkpoint until complete gates pass.

New follow-up adds native EP7 Pocket Parts (five rows, six choices each, original stamp art, current resident seed, apply/cancel/remove, hatch/dark sleep gating) and EP8's original six-row portrait (Start in Watch, apply/cancel, two render scales). Both are visit-local, use existing framebuffer/dirty redraw routines, and never replace the player's appearance or create new save fields. Regression fixtures cover all 7,776 pet outfit combinations across stages and both facing directions, each of the 42 portrait options, and the actual editors. Their hosted tests remain pending; no physical hardware or performance claim is made. New development continues on PR 106 while the preceding checkpoint's pending tests run separately.

## December 11, 2026 • Expansion record review follow-up

The persistent Gold Watch checkpoint `4e598327e4e1c57b53f54d4283b1bc33248da006` remains unchanged on legacy-household-transfer-candidate so queued native, standard and SNES runs can finish. Follow-up changes live on `native-expansion-records-next`, based on that checkpoint. Native scope-3 expansion history optionally includes the checked 27-byte Watch record (175-byte maximum; eight pages); old layouts unchanged. Read-only archive review separates global mission history from player records, and shows each Watch score. EP5 saved shifts offer five-zone best pushes, medals and remaining one-time wages without launching the shift or changing money. A full-card encoding problem no longer blocks shorter valid resident-card choices. New tests cover all sixteen archive layouts, old field order, corrupt Watch records, actual review navigation and warehouse review isolation. No new player save chunk beyond the prior checkpoint. These follow-ups await their own build gates; preserve both the native and pinned overlay fallbacks.

## December 11, 2026 • Persistent native EP8 records and recipient transfer regression

The source-linked native [run 48917045725](https://github.com/masong0508-lab/bore-gba/actions/runs/48917045725) and older [overlay run 48917049950](https://github.com/masong0508-lab/bore-gba/actions/runs/48917049950) both passed, publishing [native artifact 16591043609](https://github.com/masong0508-lab/bore-gba/actions/runs/48917045725/artifacts/16591043609) and [overlay artifact 16592250374](https://github.com/masong0508-lab/bore-gba/actions/runs/48917049950/artifacts/16592250374). The full SNES regression 48917103873 subsequently passed. Standard GBA verification on that candidate was superseded by further commits; main stays on the earlier fully checked revision.

The recipient [wire/adapter run 48918955205](https://github.com/masong0508-lab/bore2/actions/runs/48918955205) passed all 24 card permutations, quiet mastery baseline, existing card I/O and controller routes after correcting duplicate-slot classification. That helper still requires the actual household controller and save integration. The independent sequel PS1 build 48918955149 failed the stock resident-memory gate (resident end 0x2004f4, -1,268 bytes available, required 16,384). Its host regression also omitted traits.c from the updated test link; the latter workflow correction is committed separately. Do not weaken the memory gate.

The next original BORE candidate adds a native EP8 'J' player-file chunk (27 bytes) for monotonic best scores in all 26 Gold Watch puzzles. The validator lives in the base so records survive removing EP8; source-linked gameplay only records completed boards and uses the player's existing save policy. New player, deletion, cold reload, malformed/duplicate chunk, late failed load and full-slot scenarios extend the actual production slot fixture. The directory reports Watch solves and Gold medals only for the current owner and an installed EP8. A new actual controller regression drives all 26 boards, checks replay and owner-switch isolation, and verifies par against the immutable deck. This newest candidate awaits hosted verification; no new ROM or physical hardware timing is claimed.

## December 11, 2026 • Unified original BORE native release candidate and build repairs

The promoted main native [run 48915646554](https://github.com/masong0508-lab/bore-gba/actions/runs/48915646554) passed, [artifact 16590946272](https://github.com/masong0508-lab/bore-gba/actions/runs/48915646554/artifacts/16590946272). The newer fitting-room native run 48915543394 failed a host fixture when a local `tiles` pointer shadowed the fixture's OBJ VRAM array; renamed the pointer in production. The independent pinned overlay workflow 48915646569 failed because its temporary EP4 test embedded the core but not the new visual header; now embeds both. Both corrections are pending their own CI, not claims of successful current builds.

Native EP1–9 now share the original Story > Expansion Packs directory, retaining the classic shelf and current legacy menus. Episode progress includes EP5 Gold/Clean totals and EP9 saved day/encore state; the new read-only passport menu displays the exact existing eight-symbol card and decoded progress, with no changes to save fields or the wire. Native packaging independently checks the exact base, slot headers, individual/idempotent and forward/reverse BPS reconstruction before publishing a manifest of all nine episodes and hashes. The candidate workflow now runs the directory and packaging gates and pinned overlay compatibility separately. Main remains at the verified source revision; latest native customization, watch, directory, and packaging changes require verification before promotion.

## December 11, 2026 • Verified checkpoint promoted and optional native fighter fitting room

Promoted exact revision `42857734a9caf0efdeefbfa69b2de989dbd2129c` to `main` by fast-forward, preserving all 79 candidate commits after the previous main. [Complete GBA workflow 48912808118](https://github.com/masong0508-lab/bore-gba/actions/runs/48912808118) passed compilation, real mGBA hospital visual smoke and complete-set packaging; [standard set artifact 16589598666](https://github.com/masong0508-lab/bore-gba/actions/runs/48912808118/artifacts/16589598666). [SNES regression 48912808120](https://github.com/masong0508-lab/bore-gba/actions/runs/48912808120) passed all four jobs including stock NTSC/PAL and SA-1. [Native run 48912721999](https://github.com/masong0508-lab/bore-gba/actions/runs/48912721999) passed the equivalent source revision (only two documentation files changed between those heads), [source-linked native artifact 16589341439](https://github.com/masong0508-lab/bore-gba/actions/runs/48912721999/artifacts/16589341439). That native run verified 67 fighter menu routes, 93 match routes and 144 Royal Dispatch scenarios, with 5,064 EWRAM and 640 IWRAM bytes free. This promotion preserves the separate pinned nine-pack overlay fallback; it is not a complete BORE 2 import implementation or a claim of physical hardware validation.

The next candidate adds optional native fighter-only customization with actual 2D sprite and 3D model previews, ten fields, distinct rival head/hair silhouettes and reset/cancel isolation. EP8 now has direct shelf access, visit-local medal records, next-goal navigation and immutable exact hint/distance tables for all 4,928 states. New fixtures check palette choices, preview/cancel isolation, 576 BALLZ visual projections, EP8 story/credits gating and session records. These changes await their own full build and emulator checks. No new source save chunks. The candidate remains separate from the promoted main.

## December 11, 2026 • Native Rival Circuit and Royal Dispatch candidate

Native source-linked [run 48910708635](https://github.com/masong0508-lab/bore-gba/actions/runs/48910708635) passed, publishing [artifact 16587859119](https://github.com/masong0508-lab/bore-gba/actions/runs/48910708635/artifacts/16587859119). It verified all seven handheld games (254 complete/wrong/cancel routes and 345 Fruit Trail move/boundary cases), 15 selected-card review panels, household preflight and the original expansion archives. The exact native build retained 5,064 EWRAM and 640 IWRAM bytes. [Legacy run 48910702444](https://github.com/masong0508-lab/bore-gba/actions/runs/48910702444) passed. The independent standard and full SNES emulator runs were cancelled by newer branch pushes; historical SNES preservation jobs passed, not the full emulator gate.

New EP4 source changes port the three authored Rival Circuits, scout reports, 25-versus-100-HP comeback challenges and rematch flow in both native fighter modes. The normal ladder remains best-of-three with unchanged record awards. EP6 now has the four original Royal Dispatch commissions and real session receipts, exact premium-day quotes, shortages and wallet capacity checks. Both additions use bounded local state, no new save fields, and fixed pack placement. The actual native and standard build tests for these changes have been requested, not yet passed at this checkpoint. Keep the previous verified native artifact and pinned full nine-pack cartridge. Do not apply pinned overlay patches to the new source-linked ROM.

## December 11, 2026 • Seven-game handheld and household preflight candidate

The earlier source-linked native run [48908039303](https://github.com/masong0508-lab/bore-gba/actions/runs/48908039303) completed successfully and published [artifact 16588530803](https://github.com/masong0508-lab/bore-gba/actions/runs/48908039303/artifacts/16588530803). Legacy archive tests passed all 256 installation states and eight optional layouts; the five-game controller fixture passed 182 routes and Firefly's 512 configurations. It retained 5,064 bytes EWRAM and 640 bytes IWRAM headroom. Standard GBA build job 150416288671 passed after splitting the watch UI; its later visual/complete-package jobs were cancelled by a new revision. SNES preserved historical build gates passed, but the full Snes9x run had not completed at this checkpoint.

This next candidate ports Moon Hop and Fruit Trail into native EP7. The five authored Fruit Trail boards have independently found shortest routes of 8, 13, 20, 22 and 23 steps against limits 14, 18, 24, 24 and 24. The source now uses all seven game selections, existing LCD dirty-dot drawing and one shared puzzle message buffer. Resident export Select opens five exact review panels; the household plan helper validates ordered card matching, representable family graphs and fresh UID binding without changing the wire or save layouts. The new regression fixtures and production builds must pass before promotion. The portable household preflight does not yet create or save imported residents in BORE 2.

## December 11, 2026 • Expansion history and native Firefly Flip

The previous source-linked [native expansion run 48906918656](https://github.com/masong0508-lab/bore-gba/actions/runs/48906918656) succeeded, publishing [artifact 16587106955](https://github.com/masong0508-lab/bore-gba/actions/runs/48906918656/artifacts/16587106955). It passed all 128 native patch combinations, all 54 original voice checks, the 4,928 Gold Watch states, and linked EP5/EP9 fixtures. It used 248,848/253,952 EWRAM and 31,872/32,512 IWRAM. The independent full GBA run 48906918783 failed when the isolated EP8 guidance harness included the new watch UI without controller declarations. Split field notes and watch UI into separate headers while retaining both in the EP8 pack. Do not suppress the existing test.

The new source-only candidate adds scope-3 expansion history cards, binding optional player-file records to the exact active full card and explicitly distinguishing cartridge-wide mission masks. Native EP7 now also includes Firefly Flip using the original five boards, exact minimum/hints and unchanged save and reward paths. New host tests are wired into the regular, native and legacy workflows. These changes still require their own complete hosted verification; no final expansion release or sequel history importer is claimed.

## December 11, 2026 • Original BORE expansion and transfer candidate

The previous household-export revision passed [the complete GBA build](https://github.com/masong0508-lab/bore-gba/actions/runs/48904080238) and [household codec tests](https://github.com/masong0508-lab/bore-gba/actions/runs/48904002441). PR #105 now carries the next source-linked candidate: EP4 nine-rival practice in 2D and 3D without career rewards; EP5 next outstanding clear/Gold/Clean selection; EP6 capacity-safe exact batch sales; EP7 native Star Catch; EP8 all 26 authored Gold Watch layouts with bounded exact hints and 99-turn undo; EP9 partial cafe wages and an integrated EP4–9/Legacy directory. Transfer pages show their actual counts and four-symbol set identifiers; household entries are numbered. No new save chunks or fixed save addresses were introduced by this pass. New test fixtures and native workflow gates are included. Current revision requires full CI, native ROM and emulator verification; no promotion to main or replacement of the pinned complete EP1–9 release is implied.

## December 11, 2026 • Native fighter RAM and market continuation

Revision `924c7125703938609f2ce17efa0f4a2e293fe197` passed
[the fixed nine-pack expansion workflow](https://github.com/masong0508-lab/bore-gba/actions/runs/48811659738).
The verified [complete cartridge](https://github.com/masong0508-lab/bore-gba/actions/runs/48811659738/artifacts/16537524585),
[Depth upgrade](https://github.com/masong0508-lab/bore-gba/actions/runs/48811659738/artifacts/16536133835)
and [six patches](https://github.com/masong0508-lab/bore-gba/actions/runs/48811659738/artifacts/16535744169)
remain the playable fallback.

[Native run 48811659931](https://github.com/masong0508-lab/bore-gba/actions/runs/48811659931)
passed the actual production player-slot fixture for both EP5 and EP9,
all codec/wrapper/wage tests and inherited save/lineage/neighborhood
checks. ARM compilation and linking completed, with 250,888 / 253,952
EWRAM bytes (3,064 free) and 31,872 / 32,512 IWRAM bytes (640 free).
The redundant IWRAM AWK Makefile recipe still had unescaped dollar
references and blocked packaging. Removed both duplicate native checks
and made tools/budget.sh enforce all three ceilings directly, including
ROM load addresses for initialized RAM and overlays. Exact committed
script and regression copied locally with Git blob hashes matching;
all eight synthetic budget cases passed. No native ROM artifact was
published by that failed run.

EP4 native BALLZ now stores the original circle half-widths as a
1,035-byte triangular immutable table in its pack instead of a
2,025-byte EWRAM array and initialization flag. Every width matches
the old integer-square-root expression. The native renderer uses the
same tapered visual joint scale as the upgraded overlay, without
changing pose centers, movement, hitboxes, or collision maths.
A local C sanitizer fixture used the exact committed header
(blob hash matched) and the original integer square root, passing
1,035 width comparisons and 10,773 radius cases. The production host
fighter suite now also checks every width and three body types at
16 headings. Actual linked RAM totals and frame timing remain pending.

EP6 native caravan now shows actual proceeds for min(stock,10),
including wanted-good premiums, and offers a read-only calendar of
the next premium visit for each of eight commodities. It reuses
the original payment routine and does not change the sale ledger
or prices. Extracted C calculations passed 1,536 calendar comparisons
against brute force and 32,256 batch quote checks under ASan/UBSan,
including unsigned day wraparound. The full native tests include the
new calendar and quotes. This is a partial native port, not the full
Royal Dispatch contracts or receipt interface from the overlay.

All new source changes need hosted verification. Native EP5/EP9
save logic is now host-verified, but compiled entry, whole-game
power-cycle QA, and the remaining updated EP4/EP6–8 integration are
still outstanding. The pinned complete cartridge above is unchanged
and is not the new source-linked candidate.


## December 11, 2026 • Persistent native warehouse scores and wages

At revision `22ed7a465a124df2fd8232dc3f0c2acb73a2ceb5`, the
[expansion overlay workflow](https://github.com/masong0508-lab/bore-gba/actions/runs/48808797828)
passed. The [complete EP1–9 cartridge](https://github.com/masong0508-lab/bore-gba/actions/runs/48808797828/artifacts/16535244617),
[direct Depth refresh](https://github.com/masong0508-lab/bore-gba/actions/runs/48808797828/artifacts/16537485041)
and [numbered patches](https://github.com/masong0508-lab/bore-gba/actions/runs/48808797828/artifacts/16537356898)
are verified fallback downloads. The separate
[native run 48808797954](https://github.com/masong0508-lab/bore-gba/actions/runs/48808797954)
passed its passport and wrapper checks but stopped in the new full-bank
host fixture. The fixture's dry run had omitted the household block
staged by the production writer; its setup now stages the same life
and household bytes before calculating remaining slot capacity. The
corrected combined production slot fixture still needs to run in CI.

The native candidate now persists Night Shift's 30 best push scores,
Gold and Clean medals in an optional 69-byte versioned 'N' player chunk
(72 bytes including its chunk header). No fixed SRAM address or second
framebuffer is used. New/legacy players begin with empty records; saved
player changes restore only that player's own progress. Both records
are restored on a late household-load failure, not a full native-state
rollback. The warehouse receives the active player record on entry and
returns updated progress on exit. Its bests only improve; medals cannot
be lost by replay. Each newly cleared bay pays 50 native simoleons and
new Gold/Clean each pay 25. The total is bounded at 3,000 per player;
the wallet uses the normal capped native money API and normal save flow.
Keep both purse and progress saved together; older editions may discard
the optional record when rewriting a file.

Exact committed codec and wrapper source (Git blob hashes checked locally)
passed GCC ASan/UBSan: 2,048 record round trips, 8,192 malformed records,
all 90 payable milestones, 3,000 total reward, replay without payment,
and the native wrapper's purse updates, owner guard and display return.
The wrapper test uses a deterministic episode boundary, not hardware.
CI also tests the real production slot routines, then the linked ARM
warehouse's actual four-push first bay and preserved previous results.
Those whole-candidate gates, current memory budget and real power-cycle
QA are still pending. This is source-linked EP5/EP9 work; the fixed
December 9 overlay and its release remain unchanged. Updated EP4,
EP6–8 binary content has not yet been merged into this native candidate.


## December 11, 2026 • Native EP5 linkage and player-slot regression candidate

Revision `2b5164530875e2db57d22f6c061eecf957b687c0` passed
[ordinary GBA](https://github.com/masong0508-lab/bore-gba/actions/runs/48796207323),
[all-nine expansion build](https://github.com/masong0508-lab/bore-gba/actions/runs/48796207421)
and [SNES regression](https://github.com/masong0508-lab/bore-gba/actions/runs/48796207415).
The complete verified EP1–9 fallback is
[artifact 16529061222](https://github.com/masong0508-lab/bore-gba/actions/runs/48796207421/artifacts/16529061222).

The separate [native candidate run](https://github.com/masong0508-lab/bore-gba/actions/runs/48796207428)
passed its host card, wrapper, linked gameplay and inherited save tests.
It compiled and linked successfully; memory budget reported 250,848 /
253,952 EWRAM bytes (3,104 free) and 31,872 / 32,512 IWRAM bytes
(640 free). The subsequent Makefile AWK recipe failed because field
references and the regex end anchor needed escaped dollars. Corrected
recipes passed local make/awk synthetic section-size checks for valid
budgets and deliberately over-budget EWRAM and IWRAM. No native cartridge
artifact was published from that run.

This follow-up links the actual EP5 warehouse in the separate native
candidate, with the original 30 bays, active resident, EP4 guard,
native input/audio/framebuffer interfaces and display-mode restoration.
It does not allocate another screen buffer, add a character creator, or
change the fixed December 9 EP5 payload path. Shift medals remain
session-local. The linked EP5 ARM entry test exercises title → bay →
title → exit with resident and framebuffer guard checks.

The new `tools/test_ep9_player_slots.py` extracts actual slot writer,
header, checksum, scan, player allocation, chunk parser and loader
routines into a host battery fixture. It covers simulated reboot,
multiple players, legacy files, write failure/retry, malformed and
duplicate travel chunks, failed late household load, deletion and a
full-bank slot-growth refusal. The native load restores the outgoing
passport on a late failure. These new tests have not run locally;
whole-game power-cycle QA and general native load rollback remain
outstanding. Also fixed a compiler-reported Dojo black-belt menu
buffer overflow with a 40-byte local buffer.

The new native candidate needs hosted verification, and is not yet
the fully updated EP1–9 ROM. The EP4, EP6–8 binary upgrades and
shared episode/household economics remain separate development work.


## December 11, 2026 • Location Continuity verified; native player-save candidate

Revision `5d5638bd5033e8ae3d637d379c9d50d2ef33ec6d` passed
[the expansion workflow](https://github.com/masong0508-lab/bore-gba/actions/runs/48717937306),
[ordinary GBA](https://github.com/masong0508-lab/bore-gba/actions/runs/48717937330)
and [SNES regression](https://github.com/masong0508-lab/bore-gba/actions/runs/48717937402).
The verified full EP1–9 cartridge is
[artifact 16489755152](https://github.com/masong0508-lab/bore-gba/actions/runs/48717937306/artifacts/16489755152).
The [direct upgrade from Depth](https://github.com/masong0508-lab/bore-gba/actions/runs/48717937306/artifacts/16488881460)
and [individual patches](https://github.com/masong0508-lab/bore-gba/actions/runs/48717937306/artifacts/16488403749)
also passed their configured gates. These are the verified fallback.

The next candidate introduces the first actual source-linked player-save
integration for Last Tram, separately from the pinned December 9 patch
cartridge. `source/ep9_passport.h` owns a checked, player-bound travel
card. `source/savegame.h` stores it as an optional versioned 'V' chunk
through the normal player-save allocation and validation. New players and
old files without a card start clean. Switching the controlled resident
within the same player keeps the card. The episode's normal exit through
Notes updates the live player state and marks it dirty for SAVE GAME.
`source/ep9link.h` and `tools/pack_updates/ep9.c` use a compiled interface
for native input, VBlank and framebuffer rather than pinned ROM addresses.

The exact committed passport header and test were copied locally and
verified by Git blob hashes before GCC ASan/UBSan. 7,168 valid chunks and
64,512 mutated-chunk cases passed, including legacy cards and owner
isolation. The exact committed native wrapper and its fixture also
passed local ASan/UBSan for menu cancellation, new/resumed visits,
restart confirmation, replacement, dirty flags and player isolation.
Additional tests exercise linked continuation, compiled ARM display
return, inherited save/lineage
and neighborhood routes, native memory limits and all 54 original voices.
These additional tests are pending hosted verification. Full power-cycle
save/reload of the new native chunk is still outstanding.

A separate `make native-ep9` target and `gba-native-ep9.yml` workflow
keep ordinary GBA, creator and historical patch builds intact. This native
candidate contains the seven original native pack slots and linked EP9;
it is not a replacement for the all-nine-pack patched cartridge and does
not yet contain the updated EP4–8 binaries. Episode economy, Jo/Rex
relationships and native household economy remain separate. See
`docs/NATIVE_EP9.md` for controls and compatibility limits.

## December 11, 2026 • Complete depth cartridge verified; location and direct upgrade candidate

Exact revision `d4a87993112867c429a585e1c8a36a8b695fff0c` passed
[expansion run 48712227923](https://github.com/masong0508-lab/bore-gba/actions/runs/48712227923),
[ordinary GBA run 48712227844](https://github.com/masong0508-lab/bore-gba/actions/runs/48712227844)
and [SNES regression run 48712227874](https://github.com/masong0508-lab/bore-gba/actions/runs/48712227874).
The complete playable EP1–9 GBA is
[artifact 16486534496](https://github.com/masong0508-lab/bore-gba/actions/runs/48712227923/artifacts/16486534496);
the [six numbered patches](https://github.com/masong0508-lab/bore-gba/actions/runs/48712227923/artifacts/16485489236)
and [verification manifests](https://github.com/masong0508-lab/bore-gba/actions/runs/48712227923/artifacts/16485384616)
are separate. Full combined SHA-256:
`a5bdfc7945430173462e263318a1d5c4ce6c689c1cc951bcb06c0c659ffdabad`.
The 24,000-layout compatibility matrix and compiled resident-entry checks
passed. Physical GBA timing and household-save integration are still
unverified.

New candidate work:
* `source/roomscore.h` and `source/sims.h`: native life room scoring
  clips the scan once, decodes furniture with a constant table, and stops
  at five distinct item classes (the original cap of 100). No mutable
  cache or saved data changes. The real native map is 40x40 with a 41-byte
  row stride; a larger fixture checks the same row layout. Locally copied
  production helper and independent reference passed 59,584 and 88,256
  comparisons under ASan/UBSan, respectively. These source changes target
  the regular native GBA build, not the pinned December 9 binary overlay.
* `tools/pack_updates/ep9_trip.h`: the same eight-symbol travel card now
  encodes the current waterfront stop in the previously unused leading
  symbol bits. Legacy cards continue to resume at home, newer location
  cards require the updated build. Notes displays the saved destination.
  Extracted C encoder/decoder passed 6,144 location round trips and 49,152
  single-symbol mutation checks locally under ASan/UBSan. Full hosted
  controller and cartridge checks are pending. No automatic battery
  write or shared household progression has been added.
* `tools/pack_updates/resident_refresh.py`: the new CI route downloads
  and checks the exact verified depth cartridge, creates a direct
  EP4–9 refresh BPS, tests all 256 installed/absent slot layouts, and
  leaves EP1–3 unchanged. It explicitly installs all EP4–9 and never
  touches a battery file. The actual old-to-new ROM tests are pending.
  The new native room test also runs before the full patch rebuild.

The verified depth package above is the fallback until this candidate
passes. The broader household bridge and full 3D environments are still
outstanding.

## December 11, 2026 • Resident build passed; slimmer fighters and depth candidate

The previous resident checkpoint, exact main revision
`d4b18da2fffa09a1854bb4cf60d90accaa788922`, completed all configured
[expansion workflow gates](https://github.com/masong0508-lab/bore-gba/actions/runs/48710754544).
The [six-patch artifact](https://github.com/masong0508-lab/bore-gba/actions/runs/48710754544/artifacts/16486750553)
and [verification manifests](https://github.com/masong0508-lab/bore-gba/actions/runs/48710754544/artifacts/16486411125)
are the current verified resident fallback. Combined EP1–9 SHA-256:
`0aa8f6639faa2d445d04f1a2ccbb859f4fc8038eda31106d245645ca5a76db85`.
The native checks passed 45 shelf routes and 257 crane frames; the real
compiled bridge fixture restored 76,800 framebuffer bytes, preserved
16,384 sprite bytes and left the 25-byte resident snapshot untouched.
The 24,000-layout matrix and all EP6–8 additions passed. No physical
hardware timing or full household migration is claimed.

This follow-up is a new unverified source candidate. EP4 tapers visual
joint radii across all three body types (approximately 3–13% reductions
depending on the joint, with fists and shoes unchanged), leaving combat
geometry and animation centers untouched. Both preview and live rendering
use the same taper. The builder still reconstructs the previous renderer
and requires its exact native pixel hash. It separately verifies the new
OAM/palette/transfer invariants and measures the projected joint area.
EP5's crates and shelves have shaded oblique faces, tested for isolation
within their original 16x16 footprints; puzzle layouts are unchanged.
EP9 adds baked waterfront sidewalls and receding paving within its existing
960x116 image allocation, without introducing runtime layers. The new
art is intentionally scoped to the resident candidate; legacy art remains
the default for historical builders.

The workflow additionally packages the complete all-packs candidate GBA
with SHA256SUMS and verification data only after the existing gates pass.
The original numbered six-patch artifact remains separate. The new source
changes have not completed hosted checks yet. Actual 3D scenery and broader
household/base-game integration remain outstanding.

## December 11, 2026 • Kingdom, pet and legacy playability follow-up

[Expansion run 48709850043](https://github.com/masong0508-lab/bore-gba/actions/runs/48709850043)
passed the focused host gates and the 24,000-layout compatibility matrix.
Its shelf fixture recorded the EP9 entry and then faulted in the native
mission-count routine at 0x08037640 during the shelf redraw. The new
fixture initializes native IWRAM helpers, supplies display-only mission
counts for its deliberately unloaded player state, and asserts both counts
are requested for EP4 after the return. It retains the real shelf control
flow and the separate compiled EP9 display-bridge test. Both native checks
now run immediately after the pinned cartridge download.

EP6 Royal Dispatch opens the active premium order, or the nearest upcoming
premium window when none is active. A native calendar regression covers
128 days. EP7 Fruit Trail adds Select undo: the 24-entry stack records the
previous cell and whether a fruit was collected, restoring both fruit and
the move allowance. The native test checks pickup, undo, re-pickup and
reset using actual LCD rows. EP8 Gold Watch retains all 99 legal turns
instead of a 64-turn ring; native tests rewind the complete sequence.
The original mission IDs, reward paths and battery layouts remain unchanged.

These are unverified source changes, not newly released cartridges.
The older expansion package remains the fallback. BALLZ geometry and the
larger base-game/household integration are still outstanding.

## December 11, 2026 • Stable resident bridge and waterfront story tracking

The ordinary GBA build at `f08192275441b19bcd47d83790df65d979d97913`
[passed](https://github.com/masong0508-lab/bore-gba/actions/runs/48707456127).
Its separate [expansion workflow](https://github.com/masong0508-lab/bore-gba/actions/runs/48707456053)
passed focused host gameplay gates (30 solved warehouse bays, 722 rejoins,
240,000 mixed actions, 8,192 trip round trips, 65,536 single-symbol typo
checks, and 1,386 courier bag/pin/stop cases) and the 24,000 mixed-layout
CRC matrix. The native shelf fixture still failed with an unmapped read,
so there is no verified resident-continuity cartridge yet.

The new candidate replaces the indirect EP9 target with a fixed Thumb entry
and version-2 signature. It rejects missing, legacy and incorrect headers;
the build checks the actual stub and its branch destination. A separate
native ARM bridge fixture exercises the valid-mode title entry and return,
checks display and palette restoration, and compares the 76,800-byte base
framebuffer, native sprite region and resident look. Those new native checks
and the new story guide remain pending hosted verification.

Last Tram gains Up/Down story tracking for all three boarding routes and
a shared map destination/requirement function. Move In directs broke players
to a paid shift before purchasing a sofa. Completing Waterfront Run counts
as a courier qualification without reducing higher ranks. No battery
format, inventory or household writes were added. The prior six-patch
artifact remains the verified fallback. This is not a new full ROM release.
The expanded story and rendering changes still require real mGBA controller
and hardware checks; no 3D or frame-rate claim is made.


## December 11, 2026 • EP5 and EP9 resident continuity candidate

The embedded warehouse now uses a read-only resident projection and no longer
offers its shift locker. EP5 requires entry from the active life’s Story shelf
after EP4 and EP5 are installed. Its independent cartridge keeps its optional
wardrobe. The live Story shelf exposes Select for EP9 only when a versioned
native entry is present. Last Tram snapshots the active look, draws a reduced
resident-specific silhouette and skin tone, and replaces apartment character
creation with check-in. The title entry preserves old travel-code resumes but
directs new visits to the live shelf.

The candidate does not change the battery schema, native player inventory,
household data, or the old 32-bit trip code. Its separate episode progression
remains travel-code based. Native color/shape fidelity is approximate and the
mode-3 to mode-4 transition and return still require real emulator checks.
No physical-console performance claim is made. The old six-patch artifact is
still the verified fallback. This is a source candidate, not a new ROM release.

A locally extracted resident projection passed 65,536 deterministic,
bounds-checked and read-only C fixtures under ASan/UBSan. The full candidate
adds 1,024 resident fixtures across all 30 warehouse bays (30,720 loads),
1,024 EP9 appearance/code round trips, a read-only apartment check-in and
native shelf entry guards to the hosted gates. These newly added integration
tests have not run locally. The candidate builder checks its versioned entry
and compiles the appended episode twice to require identical bytes; it reports
fresh hashes rather than declaring the previous EP9 tail hash to be current.
The dedicated expansion workflow publishes six numbered candidate patches
and a separate verification manifest only after all configured gates pass.


## December 11, 2026 • EP4–9 regression and installation checkpoint

The last verified six-patch download remains [BORE-EP4-9-Patches](https://github.com/masong0508-lab/bore-gba/actions/runs/48697845023/artifacts/16480175665) (successful main workflow at `05ec15485eaed053a8df98b24fd43b2a00a9a915`). Apply to a copy of the pinned December 9 GBA cartridge, EP4 through EP9, with EP9 last. Keep the original battery save and a backup. This is not a new compiled ROM checkpoint.

This follow-up adds 1,386 courier state/stop/pin regression cases to the existing
EP9 host travel suite, covering every legal three-parcel bag configuration, every
stop, rerouting a full bag, pin restoration, and idempotent exchanges. The independent state-transition model covered the 1,386 cases; the new C
matrix and integrated hosted suite had not yet rerun at that checkpoint.
The numbered player-patch builder now also checks ten independent installs and
repeat applications (EP4–8 on both base and full), plus four alternate
installation sequences with EP9 last. No ROM payload, save offset or pinned
release hash was changed. A fresh optional expansion workflow is required to
verify these additional packaging checks.

**Outstanding EP9 integration:** Last Tram still starts as an isolated title-screen
visit with a travel code and an optional apartment creator. It does not import
the active base-game household or character, and the shared engine changes are
limited to the guarded December 9 renderer and flash-save routines plus the
shared pack-entry hooks. The requested BORE 1.5 overhaul should instead connect
the active life save to Night Shift and Last Tram, preserve the seven original
mission IDs and all older battery formats, remove separate creator entry points
from those stories (fighter creation remains optional), and make expanded
sequel-inspired scenarios and base-game improvements available through EP9.
Implement this in source with a verified build and explicit migration tests;
do not infer character fields from an unverified cartridge layout. SNES parity
and physical GBA performance remain unverified.


## December 11, 2026 • Fighter, waterfront and expansion play improvements

This six-patch GBA set builds on `32271672e8bdbb725706e16149628a5d06279fe3`.
Rival Circuit shows a scouting tip for each of its nine opponents. The revised
Arcade loader reproduced all 837 poses in both actor banks and took 14.6% fewer
timer cycles across those loads in mGBA. The BALLZ draw routine took about 7%
fewer cycles across 36 fresh scenes and 36 repeats.

In Bore 1.5, a tracked waybill follows its parcel from sender to recipient.
A full bag directs the player to the nearest carried parcel’s recipient
until a slot is free, then the original pin resumes.
The renderer now reuses scenery on both physical video pages. On the same
96-frame courier walk, drawing took 15,161,216 cycles, down from 36,412,224.
The six reference workloads matched the previous build's framebuffer and
palette hashes for all 576 frames. Run `tools/pack_updates/test_ep9_render.py`
with an EP9 ROM and an mGBA libretro core to repeat the comparison.

Doin' BorverTime can guide a one-push recovery after a detour. Royal Dispatch
shows per-good sales. Firefly Flip shows the minimum flips left to solve.
Gold Watch can switch sets and redraw just the dials that change.
The six installed BPS files passed Floating IPS checks on the December 9 base,
full and prior unexpanded Circuit cartridges. The complete EP1–9 test ROM is
28,966,912 bytes with SHA-256
`061866e0672ed62657c9a5df4b9b0462b4dd4f92351c6f563df50c28f452eb43`.
The pack layout checks cover all 256 installation combinations and all 54
original voices. Physical GBA timing remains unmeasured.
[Controls and install instructions](docs/GBA_OVERTIME.md)

## December 11, 2026 • Rival Circuit and Waterfront Run

The six numbered BPS patches build on `a4064853312a80ea342cd4de564862ec56e1bd1a`.
Bortua Fighter has three full-health fight cards in both Arcade and BALLZ.
Bore 1.5 adds three waterfront delivery runs with a two-parcel bag and express
routes. EP5 tracks session push records, EP6 shows caravan stock, EP7 can mark
a Firefly Flip move, and EP8 reports turns needed on Appointment watches.
The EP6 patch carries its guarded caravan hook. EP5 still carries its own shelf
entry. Each installs with a standard BPS patcher on the December 9 cartridge.
The complete EP1–9 test ROM has SHA-256
`b549b28fdffe99525fcd70cf2c989731d47a84312316c98c0cb6818ef02fb4c9`.
The circuit and delivery runs passed mGBA controller replays. Hardware
timing remains unverified.
[Controls and challenge routes](docs/GBA_OVERTIME.md)

## December 11, 2026 • BORE expansions 4 through 9

The player download contains six standard BPS patches, one each for EP4–EP9.
Apply them in numbered order to a copy of the December 9 BORE base or full ROM.
EP5 includes its Expansion Packs menu tile and requires EP4 to play. EP9 is
**Bore 1.5** and includes the Last Tram episode. The patch builder checks all
eight possible EP1–3 installation states through the full sequence.
[Player guide](docs/GBA_OVERTIME.md)

## December 11, 2026 • Doin' BorverTime on the GBA Expansion Packs menu

The main Expansion Packs shelf shows tiles 1 through 8. Selecting 5 opens
**Doin' BorverTime** when the cartridge has both Bortua Fighter (EP4) and the
separate EP5 payload. B on the bay list returns to the selected crate.
EP5 has 30 bays, six expert Annex puzzles and session medals. The two
offline updaters have a **Select EP4 + EP5** button. [Player guide](docs/GBA_OVERTIME.md)

The downloadable set includes the tested full cartridge as `BORE-Expansion-Set.gba`,
the two offline updaters and the individual BPS files. The full cartridge has
SHA-256 `2d49b623e0efb2c085166e2a18c7c3fbe2faba343eb84733c9dd1a9727596a4a`.

The previous Overtime checkpoint is `ddc074d681cfc8f418d8770897c281b6d3b1088b`.
The native menu is in `tools/pack_updates/ep5_shelf.c`. Both original shelf
callers use a shared entry hook. The display order keeps the seven native
mission identifiers, pack headers and save locations. The previous Overtime
and original Last Tram are migration fixtures. The optional-update workflow
reconstructs both and checks browser downloads, native menu routes and BPS
compatibility. The controller replay covers the title-menu route in mGBA.
Physical cartridge testing remains open.

## December 10, 2026 • Overtime for GBA packs 4–9

The [player guide](docs/GBA_OVERTIME.md) covers the standalone Night Shift
cartridge, the two offline updaters, optional BPS files and all six challenges.
The source starts at `52c1299992d4a5cdf9ecf84047ccc68b2ddad01e`. The
isolated builders are `tools/build_pack_updates.py` and `tools/build_ep9.py`.

Night Shift adds the six-bay Annex, Clean Shift medals, push rewind and
walking directions. Fighter adds 25-HP Comeback rounds in both modes.
Four kingdom surveys add optional cargo orders for the caravan. The pet
gains Firefly Flip. The Gold Watch gains six Appointments and optimal
turn hints. The Last Tram gains Signal Box and individual boarding hints.

The standalone cartridge SHA-256 is
`bed39d56f182e10396a90500eb77a3a66f8472f30c3a92d1338c9c83ddf330e5`.
The full test installation with both Night Shift copies has SHA-256
`740fb3de13f0dabac979509bf0cf33c13c5a87822dd83e0f62cf412babe21fa2`.

The pinned December 9 cartridges, original seven pack gates and previous
Last Tram build are the compatibility fixtures. Verification covers 128
legacy installations, 256 EP9 layouts, mixed pack upgrades, repeat installs,
the 54 original voice offsets, previous travel codes and browser downloads
compared byte for byte. Gameplay coverage includes independent minimum-push
checks for the Annex, native controller tests and mGBA play from the menus.
Physical flash-cartridge timing and a complete human playthrough of every
difficulty remain open. Use the optional-update workflow for this package.

## December 10, 2026 • BORE 1.5 and Fighter with built-in EP5

[The Last Tram guide, compatibility and checks](docs/GBA_LAST_TRAM.md)
covers the isolated `tools/build_pack_updates.py` and `tools/build_ep9.py`
builders. EP4 alone launches the new Night Shift and a fixed-page
fighter editor. EP9 adds the title episode, shared drawing optimizations
and realm-save repair. The EP9 installer defaults to leaving every pack
alone. Two local builds matched. The complete seven-slot package check
passed with the original Creator. The next check is physical hardware,
particularly repeated realm writes and the new title detour. The
legacy release workflow would replace the existing uploads and remains
outside this update.

## December 10, 2026 • GBA expansion updates for EP4 through EP8

[Install, controls, tests and hashes](docs/GBA_PACKS_PLUS.md) cover the
latest isolated builds from `tools/build_pack_updates.py` and
`tools/pack_updates/`. The updater now selects all five packs. EP4 adds
practice and edge cues, EP5 has 24 bays, EP6 has 16 surveys, EP7 has six
games and EP8 has 20 optional watch puzzles. The main build, EP1–3,
Creator, SNES and published assets stay unchanged.

Two local builds matched. Both ladders reached champion and all 24 bays
cleared in both editions. The third realm save failed on the mGBA
libretro core with the earlier and current versions. gpSP saved twice
and the resulting realm loaded in mGBA. Next compare the existing flash
driver on hardware and test the warning cues on a physical GBA screen.
The full release workflow republishes existing games, so keep this
separate update on the isolated build path.

## December 10, 2026 • Bortua Fighter perspective update

[EP4 gameplay, builder and checks](docs/GBA_BORTUA_PERSPECTIVE.md) cover
the new 2D Arcade pier and three 3D BALLZ views. Use the isolated
`tools/build_pack_updates.py` with the December 9 inputs. The updater
recognizes the first December 10 set and selects EP4 alone by default.
The combined test ROM matched across two local builds. EP5–8, the base
and all other regions matched the first December 10 installation.
Both ladders reached champion in mGBA. Next measure camera transitions
and close-up attacks on hardware. Keep the original releases intact.

## December 10, 2026 • Optional GBA expansion updates

[EP4 through EP8](docs/GBA_PACK_UPDATES_2026-12-10.md) are built separately
with `tools/build_pack_updates.py` from the December 9 release. The base ROM,
Creator, first three expansions, seven shelf IDs, existing save layouts,
standard build and SNES stay unchanged. Night Shift is a new optional EP5
inside the updated Bortua Fighter menu, also playable standalone. Keep
these five BPS files separate from the historical seven-file release.

Two local builds matched. The compatibility matrix, pack tests, emulator
routes and browser checks are recorded in the linked notes. The mGBA
libretro kingdom save issue remains reproducible on the old and new ROMs.
Next check repeated kingdom saves on hardware and preserve the split
EP4/EP5 regions in any future pack rebuild.

## Original seven-pack baseline — December 9, 2026

**Current GBA BOREZIES / WORLD WAR BORE checkpoint:** root `source/` continues
freshly fetched `98fe55c4f9b1b3010357a909faa4c629bd3fce57`, with no open Bore 1
pull requests to integrate. The user requested one major content/improvement
pass specifically on EP2 and EP3, followed by the updated ROM set. All seven
packs and earlier improvements remain. SNES and other games are untouched.
See [release notes](docs/GBA_BOREZIES_WAR_PASS_2026-12-09.md) and the
[twelve-scenario guide](docs/BATTLE_SCENARIOS.md).

**Last delivered and verified GBA set:**
`98fe55c4f9b1b3010357a909faa4c629bd3fce57`,
[all four GBA jobs passed](https://github.com/masong0508-lab/bore-gba/actions/runs/47951381231),
[complete set](https://github.com/masong0508-lab/bore-gba/actions/runs/47951381231/artifacts/16118922328).
Full ROM SHA-256:
`0b33a36bf595bd4fb0cd37be775f87dad5fd5e852837ec44078e40410d42ffa9`.
Delivered inner ZIP SHA-256:
`b04e9c749d103e8c81cf7a5cedf1b87e3529174300d8f478b637d37aa0362271`.
Git checkpoint `checkpoint/borezies-war-base-98fe55c` preserves that source.

- `source/horde.h`: six new Outbreaks and six Front Line Operations; rules
  review, fixed presets, finite wave/cure/surrender/clean objectives, alternating
  themes, finale bosses, live HUD and transient A/B result grades. Original
  contracts, six medal bits, fourteen options and normal records remain intact.
- `tools/make_arenas.py`, `source/arenas.h`, `source/arena.h`: six new maps
  appended as IDs 7–12, scrolling map picker, exact row-span thumbnails, and
  active-visitor-safe scatter. All original six authored maps are pinned to
  their prior content. The own-lot backup still uses existing prison scratch.
- `source/expand.h`: blocked-melee detours use existing BFS scratch and the
  one-plan-per-step budget; interruptible Screamer/General support; safe Bloater
  cures and final-life handling; squad surrender openings while objectives
  remain. `source/main.c` records actual Front Line player damage for clean waves.
- `source/exfieldguide.h`, `exboreziesguide.h`, `exwarguide.h`: twenty manual
  pages and all fifteen campaign chapter hints. Per-pack tables live in the
  appropriate fixed slot, shared readers check presence before accessing them.
- New production-source host suites `test_expansion_arenas.py`,
  `test_horde_operations.py`, `test_borezies_war_combat.py` and
  `test_battle_fieldguide.py` join all inherited GBA CI gates. Review covers
  failed start/abandon/death/no-route cleanup, old settings/medals, separate
  pack entry, map restoration, actual font widths and timed combat interactions.
- `tools/package_bore_gba.py`: current notes and scenario guide included;
  the preceding remaining-expansion, sidegame and content notes are retained,
  along with exact original cover assets and the unchanged song guide.

**Memory/save constraints:** no SRAM records or offsets grow. The scenario
engine adds five transient bytes; maps and guide text are immutable. The
previous exact ARM link used 250,824 / 253,952 bytes of EWRAM (3,128 free after
the 8 KiB stack reserve) and 31,872 / 32,512 bytes of IWRAM (640 free).
Remeasure the new full link. Preserve `exTk` bit 3's day-255 anchor, low three
task bits and bit 7's old guest flag; all original mission counts/IDs and seven
slot boundaries remain unchanged. Host preview work drops from 19,200 to
4,264 rectangle calls across twelve maps with equal pixels, not measured FPS.

**Release gate/next:** check the exact pushed commit's complete four-job GBA
workflow, including all 128 BPS subsets, order/duplicate applications, runtime
pack/save checks, 54 original voices and the mGBA cinematic routes. Deliver
that artifact's matching full/base/creator and seven-patch set only after it
passes. Record linked memory and downloaded artifact identities in the handoff.
The focused host suites do not certify a complete controller playthrough of
every campaign and all eighteen finite runs, or physical GBA performance.
Continue expansion-only work when the user asks; keep songs tied to the
[existing exact completion rules](docs/EXPANSION_SONG_REWARDS.md).

### Previous remaining-expansions checkpoint — delivered at 98fe55c

The original pre-build checkpoint below is retained as history. Its release
completed successfully as recorded above.

**Current GBA remaining-expansions checkpoint:** root `source/` continues the
freshly fetched `21877e5ed6b34cdd57a2a5d3cba59022e62b169d`. No open pull requests
required integration; the other games and SNES history remain untouched. This
pass concentrates on EP1 BORE-OUT MAN!, EP3 WORLD WAR BORE, EP4 BORTUA FIGHTER
and EP8 BOREPILOGUE. See the [release notes](docs/GBA_REMAINING_EXPANSIONS_2026-12-07.md).
All seven expansions, including the preceding pet/kingdom/Borezies work and
the [existing song assignments](docs/EXPANSION_SONG_REWARDS.md), are included.

**Last delivered and verified GBA set:**
`21877e5ed6b34cdd57a2a5d3cba59022e62b169d`,
[all four GBA jobs passed](https://github.com/masong0508-lab/bore-gba/actions/runs/47726815717),
[complete set](https://github.com/masong0508-lab/bore-gba/actions/runs/47726815717/artifacts/16020133354).
Its full ROM SHA-256 is
`66ea8f6cff4fcbc7c320fe8462ebdbe060eab8ef518bca8118f63354540b42ce`.

- `source/space.h`, `source/lunrado.h`: visible-position repair judging,
  per-system lamps, partial cancellation, spacewalk braking/symmetric drag,
  cleared stale repair counts, bounded console updates and fitting help text.
- `source/horde.h`, `source/expand.h`: eligible recruit promotion, useful-only
  Command purchases, Squad Report, responsive orders and stale FOLLOW routes.
  Keep the shared one-path-per-step limit and both Horde/Front Line gates.
- `source/bortua.h`, `source/bortua3dcore.h`, `source/bortua3d.h`: fresh
  best-of-three scores, pause move lists, correct limb mirroring and sphere
  order, continued gravity after airborne hit/KO, and cache-aware BALLZ HUD
  redraws using existing storage.
- `source/expilogue.h`, `source/expand.h`: all twenty chapter hints, read-only
  earnings previews, an actual grocery-purchase goal, next-action travel,
  correct day-255 anchors, and one validation per completion-ledger count.
  EP8 hint code/tables are in its fixed slot and called after the pack gate.
- `tools/test_space_expansion.py`, `test_frontline.py`, `test_bortua3d.sh`,
  `test_bortua_expansion.py`, `test_expansion_guidance.py` run in the GBA
  workflow alongside the inherited save, pack, music, voice and kingdom suites.
  Independent review and production-source sanitizer fixtures cover the fixes;
  the exact pushed revision's four-job GBA workflow remains the release gate.

**Save and memory constraints:** no records or offsets grow. `exTk` bit 3 now
marks a day-255 anchor stored as `exDay=254`; low three bits are still tasks and
bit 7 remains the legacy guest flag. Preserve this distinction in saves/imports.
The previous linked set used 250,992 / 253,952 EWRAM bytes and 31,872 / 32,512
IWRAM bytes after stack allowances. This pass removes 164 bytes of explicit
Command EWRAM scratch; remeasure the complete ARM link. The prior full/base
ROM size is 28,704,768 bytes and all seven fixed slots must remain in bounds.
Host operation counts show reduced work; they are not physical-console FPS.

**Next:** verify the exact pushed CI and deliver its matching full/base/creator
and seven-patch set. Continue expansion-only work until the user changes scope,
extending actual controller/mission coverage incrementally. Full launch/descent
and every expansion's complete controller playthrough are not certified by
the focused host fixtures. Preserve all prior release files and original covers.

### Previous expansion side-game checkpoint — delivered at 21877e5

The original pre-build checkpoint below is retained as history. Its GBA release
completed successfully as recorded above.

**Current GBA expansion-only pass:** root `source/` starts from freshly fetched
`af9474d7dcc9df4f5776911d7e4c16d943fd551e`. Its two GodGuy commits are preserved;
no open pull requests needed reconciliation. This pass focuses on BOREagotchi,
THE LAND BOREFORE TIME and BOREZIES, and implements the user's earlier named
expansion song rewards. See [release notes](docs/GBA_EXPANSION_PASS_2026-12-06.md)
and the [exact seven-pack song table](docs/EXPANSION_SONG_REWARDS.md).

**Last delivered GBA set:** `5e3b4bb772ce0aa9032f52380452ede0377579e1`,
[all four GBA jobs passed](https://github.com/masong0508-lab/bore-gba/actions/runs/47709086800),
[complete set](https://github.com/masong0508-lab/bore-gba/actions/runs/47709086800/artifacts/16013331892).
The subsequent af9474d7 run stopped in the unchanged venue host sanitizer
fixture before ROM compilation. It is not a newer verified GBA release.

- `source/gotchi.h`: HEARTBEAT, consistent game cancellation, corrected adult
  sprite and replacement egg, packed/differential LCD rendering. The 20-byte
  pet save and missing-pack time suspension are preserved.
- `source/king*.h`: direct free-worker assignment, carried-worker reservations,
  advisor footprint/quota corrections, saturated-hauler early exit and a
  storehouse route-cache ownership fix. No realm format or memory layout change.
- `source/expand.h` and `source/horde.h`: survivor cure assistance, friendly
  recruit scoring/loss guards, and an exact attack-delay cache using an existing
  per-visitor byte. All six contract medals and the HZ record remain intact.
- `source/unlocks.h`, `source/sims.h`, `source/main.c`, `source/expand.h`:
  the four remaining bits of the existing Jukebox unlock byte implement EP2,
  EP6, EP7 and EP8 rewards. Valid old completed saves are reconciled even with
  packs removed; original arrangements and TV's alternate Missy reward remain.
- `source/expcredits.h`: EP8's full-song CORPORATIONS / WORTHLESS CLOUDS closing
  rolls, B/START exit, completed-pack replay entry and music-owner restoration.
- New focused suites: `test_gotchi_games.py`, `test_horde_survivors.py`,
  `test_kingwork.sh`, `test_expansion_music.py`. The existing music suite now
  checks all 256 unlock-byte combinations. CI runs all 23 kingdom runtime
  suites alongside the inherited GBA, pack, save and voice gates.

**Validation and limits:** the release workflow must pass on the exact pushed
revision before its artifact is delivered. It rebuilds full/base/creator and
all seven BPS files together, checks all 128 subsets/order/repeat application,
pack headers, original 54 voices and inherited mGBA hospital/awakening routes.
Host side-game fixtures check state, pixels and operation counts; they do not
certify a complete expansion controller playthrough or physical-console FPS.
The last linked baseline had 640 bytes of IWRAM and 2,584 bytes of EWRAM free
after the reserved stack allowance; remeasure the new ARM build before release.
No SRAM record expands. All seven IDs, original mission counts, saved forms,
realm schemas, cover assets and prior archives remain. SNES and other projects
are outside this pass. Next: verify exact CI, deliver its matching set, and keep
subsequent work focused on the expansions until the user changes scope.

### Previous content, music and HUD pass — completed

This pass was delivered at `5e3b4bb772ce0aa9032f52380452ede0377579e1`; its
original pre-build checkpoint below is retained as history.

**Previous GBA content, music and HUD pass:** root `source/` continues verified
`586f5e07adfcd5342e8da233f7adcf1b7dfc79ac`, whose [four GBA jobs passed](https://github.com/masong0508-lab/bore-gba/actions/runs/47706659274)
and [complete set was produced](https://github.com/masong0508-lab/bore-gba/actions/runs/47706659274/artifacts/16012265516).
The source was freshly fetched from `main`; no open PRs required reconciliation.
See [player-facing release notes](docs/GBA_CONTENT_PASS_2026-12-06.md).

- `source/venues.h`: eight repeatable base-game activities at existing counters;
  all 97 older action rows and their mission IDs are preserved. `VA_LUN` stays
  fixed at 84 as appended rows are added.
- `source/main.c` and `source/story.h`: preserve song identity across unlock-list
  rebuilds, avoid immediate shuffle repeats after manual/history playback, and
  limit the three HERE TODAY versions notice to the TV Show & Tell finale.
- `source/horde.h` and `source/hud.h`: bounded Horde/Front Line status, live
  contract objectives in the idle center, and one status-formatting pass per HUD
  update. Prompt, notification, combo and floor/switch priorities are preserved.
- `.github/workflows/build.yml`: run the new production-source host suites
  `test_venue_activities.py`, `test_music_selection.py`, and `test_horde_hud.py`
  alongside the existing regression and release gates. The complete set now
  includes the player release notes and six-contract guide.

**Validation checkpoint:** local venue, music, Horde HUD, expansion-menu, BOREZIES,
pack-presence/suspended-save, neighborhood, story, personality, life pacing,
flash, skating and lineage checks passed. The exact pushed revision must pass
the four-job GBA workflow before its complete-set artifact is shared. That
workflow rebuilds full/base/creator and all seven patches together, verifies all
128 patch subsets, ordering, duplicate application, runtime headers and 54
original voices, and runs the mGBA hospital/awakening checks. The downloadable
set records its exact source in `SOURCE_COMMIT.txt` and its file hashes in
`MANIFEST.json` and `SHA256SUMS.txt`.

**Limits and continuation:** no new save fields; all seven pack IDs and the
preceding six Horde Contracts remain intact. The new activities and HUD are
covered by host fixtures, not a complete controller playthrough of every
expansion. Real-hardware performance remains unmeasured. SNES M61 and all
historical source, audio and ROM archives are unchanged. Next: check the exact
commit's workflow and deliver its matching complete set before further feature
work.

### Previous GBA checkpoints (historical)

**Verified BOREZIES! GBA baseline:** `0b7156397001c90c2af579ae3663df3c204926ca`, [all four GBA jobs passed](https://github.com/masong0508-lab/bore-gba/actions/runs/47258193656), [complete set](https://github.com/masong0508-lab/bore-gba/actions/runs/47258193656/artifacts/15805759064). The December 6 candidate adds six finite Horde Contracts, saved medals, mission-abandon confirmation and pre-payment pack gates / pet suspension. See [EP2 Horde Contracts](docs/EP2_HORDE_CONTRACTS.md); verify exact new CI before promotion. SNES M61 untouched.

**Verified GBA baseline:** `47acfa45b864c3f98148f859f80c1b028bd77dd5`, [all four GBA jobs](https://github.com/masong0508-lab/bore-gba/actions/runs/47215657696) and native SNES regression passed; [complete GBA set](https://github.com/masong0508-lab/bore-gba/actions/runs/47215657696/artifacts/15780131941). New BOREZIES! / all-pack functionality candidate extends that exact source, not the older M61 GBA archive. It preserves SNES M61 and all expansion save IDs. See [EP2 plan](docs/superpowers/plans/2026-12-03-borezies-expansion-functionality.md). New verification pending.

**Original GBA improvement candidate:** initial pass 21366216aa912863b959d61b02c13f3a852e97e8 added arcade/handheld activities, all-pack non-destructive story review/resume, native spacewalk dirty rendering and exact thumbnail projection. Initial CI 47214975870 stopped at the thumbnail brace check before build; repair restores the missing closing brace. Cover job preserves the original main cover and renders an EP1 game-action proof; complete-set job verifies exact patch roundtrips after GBA/mGBA gates. See [pass plan](docs/superpowers/plans/2026-12-03-bore-gba-final-pass.md). M61 SNES stays unchanged; new GBA verification pending until exact CI passes.

The M61 builder extends the repaired M60 cartridge. Use the release record for verified revisions, cartridge hashes and downloads. [Release and downloads](docs/BORE1_CODEX_HANDOFF.md#m61-release) · [M61 controls and reproduction](snes/bore1/milestone61/README.md)

Repaired M60 passed all 19 milestone gates on `2050853b52ba99c79a134239a846194fcbe35719`. All four locally rebuilt ROMs and their label maps matched the hosted artifacts byte for byte. [M60 suite](https://github.com/masong0508-lab/bore-gba/actions/runs/47198223825) · [standard ROMs](https://github.com/masong0508-lab/bore-gba/actions/runs/47198223825/artifacts/15769754348) · [safe ROMs](https://github.com/masong0508-lab/bore-gba/actions/runs/47198223825/artifacts/15770994479)

[Codex handoff](docs/BORE1_CODEX_HANDOFF.md) · [Machine-readable status and hashes](docs/BORE1_BUILD_STATUS.json)

| Target | Verified package |
| --- | --- |
| Repaired M60 standard and safe | [M60 suite](https://github.com/masong0508-lab/bore-gba/actions/runs/47198223825) · [standard ROMs](https://github.com/masong0508-lab/bore-gba/actions/runs/47198223825/artifacts/15769754348) · [safe ROMs](https://github.com/masong0508-lab/bore-gba/actions/runs/47198223825/artifacts/15770994479) |
| GBA on the M60 verification revision | [GBA release](https://github.com/masong0508-lab/bore-gba/actions/runs/47198223679/artifacts/15771532507) |
| SNES M59 448-byte | [ROMs](https://github.com/masong0508-lab/bore-gba/actions/runs/47154707785/artifacts/15749203848) |
| SNES M59 320-byte | [ROMs](https://github.com/masong0508-lab/bore-gba/actions/runs/47154707785/artifacts/15751646802) |
| SNES M59 128-byte | [ROMs](https://github.com/masong0508-lab/bore-gba/actions/runs/47154707785/artifacts/15751816506) |
| GBA at initial M60 SHA | [ROMs](https://github.com/masong0508-lab/bore-gba/actions/runs/47172086435/artifacts/15759223524) |

M61 adds a pending Jukebox choice, Logic credit at eight venue activities and household groceries. Both transfer editions have 1,161 bytes of free executable space on stock SNES and 376 on SA-1. The tests compare first audible PCM against repaired M60 and exercise spending, training and cold Continue through the normal controller routes. [Build, controls and regression commands](snes/bore1/milestone61/)

The following entries are historical checkpoints; their older pending/fallback language is not the current instruction.

## M60 development checkpoint

M59 77e1277 passed all 19 targeted/full-system/inherited jobs and GBA/native workflows. 448-byte package run 47154707785 artifact 15749203848 is verified in emulation. M60 adds GBA nighttime FOURTH MEAL and DJ A SET with actual game-clock gating, concise 23 counter footers, and keeps 448-byte audio unchanged. See M60 README and workflow. M59 remains the latest verified build until M60 passes.

## M59 development checkpoint

Initial M59 run 47152827202 stopped at its guarded old index byte pattern; the actual M58 routine is already 16-bit. The repaired M59 uses a length-preserving 64-byte-stride patch and original $0135 scratch, tests both initial carry flags and all four GBA service controller routes. No additional executable allocation. Retain M58 until the repaired candidate passes.

M58 repair 9c33788 passed all 19 soundtrack workflow jobs, including full gameplay emulator routes, plus the GBA/native workflows. M58 turbo verified package: run 47148516480 artifact 15747158171. M59 is a new guarded candidate extending exact M58 turbo/safe ROMs with a 16-bit venue action lookup, four GBA venue services/jobs and optional 448-byte native Jukebox transfer. Preserve M58 fallback and all prior sources, saves and audio. See M59 README for verification limits.

## M58 development checkpoint

Initial M58 workflow 47147698388 failed at the status cache comparison because the preserved instruction model does not support absolute CMP $CD. Repair uses equivalent supported EOR equality, adds voice-mode status and explicit same-track retry after timeout. Full real-system gameplay routes for both standard and experimental turbo variants are added to the completion gate. M57 remains the last tested soundtrack build until repaired M58 gates pass.

M57 9b8bf15 passed all 21 soundtrack workflow jobs, including nine inherited model groups, three real Snes9x playback configurations and focused Options tests. Verified M57 fast package is run 47121955669 artifact 15731878153 (safe 15731002553). M58 at `snes/bore1/milestone58/` is a separate unverified candidate with truthful loading status and optional 320-byte transfer in Jukebox only. Retain the exact M57 audio, curation and all prior content. See M58 README for the verification limits.

## M57 development checkpoint

M56 f894f8c failed the CYNICAL conversion due to SPC RAM overflow; HOT DAMN independently passed. M57 at `snes/bore1/milestone57/` uses exact verified M55 as baseline, removes EXCUSES from new SNES ROMs, hides THE DIPPER MAN from Jukebox but retains title music, ports HOT DAMN and tests adaptive 240-byte Jukebox-only uploads. M55 remains the targeted-tested fallback. Preserve all previous source, save layouts and original GBA catalog. See M57 README for gate status.

## M56 development checkpoint

M55 b1f6538 passed all three hosted workflows, including all 11 targeted soundtrack jobs. Its exact fast ROM package is workflow 47037925766 artifact 15686404506; safe package artifact 15688090503. M56 is an unverified additive candidate at `snes/bore1/milestone56/` with two more original GBA songs, compact shared upload code, full-width track status and inherited non-audio gameplay checks. Preserve all M55 payload bytes and hashes. See M56 README; the full inherited real-system regression gate is still required.

## M55 development checkpoint

M54 4b49049 passed all four hosted workflows, with both native upload variants and all three real-emulator target configurations. M55 at `snes/bore1/milestone55/` is an unverified candidate for instrument-aware AIM AND SHOOT fidelity, three more native Toukebox tracks, and further menu cleanup. Its builder verifies the four exact M54 ROM hashes and preserves the old AIM payload. See the new README and workflow; do not promote before the fidelity, model, system and inherited gates are green.

## Latest development checkpoint: M54

M52's three hosted workflows passed; it is the verified rollback baseline. M53's save/reset test and three standalone song conversions passed, but its old-heading assertion failed; the M53 adapter now checks the intentional new layout. M54 is a separate unverified integration candidate at `snes/bore1/milestone54/`: nine native songs plus original voice mode, with exact payload hashes and guarded additive ROM patches. See its README and `.github/workflows/bore1-m54.yml`. Do not promote or deliver as verified until its model, emulator and inherited gates pass.

## Start here

The current isometric SNES development line is M61. Build it from the pinned M59 inputs through the verified M60 emitter. Current GBA development uses the root source and Makefile, including the 48-lot neighborhood, goal persistence and family-lineage fixes. [Milestone inventory](docs/BORE1_MILESTONE_INVENTORY.md)

The previous Git-only view stopped at a separately numbered native M10. Saved M35 packages contained substantial later work. This recovery restores the full source history and preserves both lines, with explicit entry points below. The extra-song M11 detour is excluded by the user's Earth and Sunman Sunrise instructions.

| Target | Source | Workflow artifact |
| --- | --- | --- |
| Current GBA, including later fixes | Root `source/` and `Makefile` | `bore-gba` from Build GBA ROM |
| Current M61 | [Builder and controls](snes/bore1/milestone61/) | [Release record](docs/BORE1_BUILD_STATUS.json) |
| Verified M60 | `snes/bore1/milestone60/` | [M60 suite](https://github.com/masong0508-lab/bore-gba/actions/runs/47198223825) · [standard ROMs](https://github.com/masong0508-lab/bore-gba/actions/runs/47198223825/artifacts/15769754348) · [safe ROMs](https://github.com/masong0508-lab/bore-gba/actions/runs/47198223825/artifacts/15770994479) |
| Verified M59 stock and SA-1 | `snes/bore1/milestone59/` | [m59-turbo-experimental](https://github.com/masong0508-lab/bore-gba/actions/runs/47154707785/artifacts/15749203848) |
| Preserved M52 refined Options | `snes/bore1/milestone52/` | `bore1-snes-m52-candidate` |
| Preserved M51 graphical Options | `snes/bore1/milestone51/` | `bore1-snes-m51-candidate` |
| Preserved M50 direct social | `snes/bore1/milestone50/` | `bore1-snes-m50-candidate` |
| Verified M49 collision and preview | `snes/bore1/milestone49/` | `bore1-snes-m49-candidate` |
| Verified M48 cross-port build | `snes/bore1/milestone48/` | `bore1-snes-m48-candidate` |
| Preserved M47 household navigation | `snes/bore1/milestone47/` | `bore1-snes-m47-candidate` |
| Verified M46 household | `snes/bore1/milestone46/` | `bore1-snes-m46-candidate` |
| Preserved SNES M40, stock and experimental SA-1 | `snes/bore1/milestone40/` | `bore1-snes-m40` |
| Preserved SNES M39 nearest-space search | `snes/bore1/milestone39/` | `bore1-snes-m39` |
| Preserved SNES M38 rectangular plots | `snes/bore1/milestone38/` | `bore1-snes-m38` |
| Preserved SNES M37 continuation | `snes/bore1/milestone37/` | `bore1-snes-m37` |
| Preserved SNES M36 continuation | `snes/bore1/milestone36/` | `bore1-snes-m36` |
| Original recovered SNES M35 | `snes/bore1/milestone35/source/snes/` | `bore1-snes-m35-original` |
| Historical GBA V15 and native PR102 | `recovery/bore1-m35-gba/` | `bore1-gba-recovered-variants` |
| Separately developed native SNES M5–M10 | `snes/bore1/milestone5/` | Existing `bore1-snes-m6-candidate` through `bore1-snes-m10` |
| Original earlier milestone and audio kits | `recovery/bore1-milestone-history/` | Tracked original archives and manifests |

## What is preserved

The 401 original M35 source-kit files remain byte-for-byte unchanged and are checked by `snes/bore1/milestone35/recovery-source-manifest.json`. The recovered chain contains the prototype and every numbered emitter through M35, including separate stock and SA-1 configurations. Original earlier kits retain historical versions that were changed or omitted from the later combined kit.

The original GBA V15 and PR102 packages are preserved as 21 verified files: two full/base cartridge pairs, all 14 matching BPS expansions, their READMEs and original verification data. They preserve distinct audio and period behavior. Their version-locked patches cannot be applied to the current game. The current GBA source retains the later expansion-save, home guest-count and skate gap/goal fixes from main.

The main-branch reconciliation started at `f3bd85b4f8057882f7cb33582f328048d4e0c06c`. The audit examined all 85 Git branches, 104 pull-request heads and 21 tags. Relevant work in PRs #83, #98 and #101–#104 was already integrated. Earlier closed-unmerged BORE PRs #61, #62, #64 and #65 were consolidated into merged #66. The final integration starts from refreshed main `039b9ee2751cea188940df77d088f5f93016c261`, which also includes GodGuy PR #97 and its subsequent fixes and handover. There are no open pull requests at this checkpoint. The recovered BORE source tip is available on GitHub as `9f188c479896e0883e9463009c40a3a2f7173266`, with the exact tree of original local checkpoint `00402cd334f8cc9e5a0dfea58cd501be5e8d3850`. The [import map](recovery/IMPORTED_COMMITS.json) preserves all five local-to-GitHub commit identities and their verified tree hashes. The integration preserves the newer GodGuy tree, current GBA gameplay sources and the separate native SNES M5–M10 line unchanged. The inventory records the separately retained historical audio experiments.

M40 continues the recovered isometric game. The separately developed Git-native M6–M10 builds retain their own household, flight, homecoming/visitor and free-skate implementations. Both source lines and their separate ROM builds are preserved.

## M40 Blank Town growth and bank-zero capacity

This pass continues main `b263263b6557ea841b4f587e1a1b8f703e44cc18`. In the
Blank Town editor, hold **SELECT** and press **X** to grow once from 16×16 to
24×24. The sidebar changes from `SEL&X / GROW` to `24X24 / MAX`. The 320 new
cells take bare dirt or sand from the old southeast corner when eligible, or
grass otherwise. Roads and avenues extend from the old east and south edges.
All 256 original terrain cells, all lot bytes and the current brush and plot
settings survive growth. The editor supports coordinates through (23,23),
plots from 3×3 through 10×10 and up to 16 lots. SELECT+A still finds
construction space, A paints or builds, and X alone visits.

Use the existing **Save Game** action to retain expanded land. The loader
first validates the existing 705-byte terrain record. It restores Blank Town
to size 24 when the last saved terrain cell is below 112. Compact saves keep
the void code 112 at (23,23) and open at size 16. There is no new save field.
An invalid selected terrain snapshot falls back to the town seed with valid
core life. An invalid newest core can fall back to the previous matched
core and terrain snapshot.

The goal, background/object light, material light and furniture light tables
occupy physical ROM offsets `[$200000,$200A00)` and are byte-identical to M39.
Five long-indexed readers use CPU addresses `$40:8000`–`$40:89FF` on stock and
`$80:8000`–`$80:89FF` on SA-1. All executable code remains in bank zero.
Growth reuses direct-page `$13` and the existing renderer scratch. The M39
finder retains its separate workspace at `$0183–$018B`.
All bytes outside bank zero and the relocation interval match M39, including
the six songs and 30 voices. Mapper, SRAM and region header fields match
M39 as well.

| Cartridge | Bytes | SHA-256 | First unused address | Bytes before `$FFC0` |
| --- | ---: | --- | --- | ---: |
| M40 stock | 4,194,304 | `d42bfd67af648ed9939dcd8a0293a6cc9047b6ed2a99018273c1261cf79fa520` | `$F015` | 4,011 |
| M40 SA-1 | 8,388,608 | `a1ca87c7561ce90dd53463db703a1ce1c8c715d56999b249058f6b88962c5cf2` | `$F326` | 3,226 |

Relocation frees 2,555 bytes and the new growth, sidebar and restore code uses
271 bytes, for a net gain of 2,284 bytes over M39 on each mapper. Physical
console testing remains outstanding and SA-1 remains experimental.

## M39 construction-space search and GBA preview correction

This pass continues verified main `d681466ce4334a42e0f0b77f10bbe43b49c71952`.
In the SNES Build Home or Build Park tools, hold SELECT and press A to find the
nearest valid space for the currently selected width/depth. Search uses
Chebyshev distance, with ties resolved by ascending row then column, matching
the GBA rule. The shortcut never builds; release it and press A separately to
construct. A clear current site remains selected, a full lot table retains its
existing explanation, and a town with no fitting rectangle reports no space
without moving the cursor or changing terrain, lots or battery RAM. Normal A
continues to reject blocked placement. The footer explains both SELECT controls.

Search checks only legal origins and rejects a candidate at its first blocked
cell. A distant jump clears the entire old highlight, including the gold
highlight immediately after construction, before displaying the new footprint.
The existing 3–10-cell sizing, partial adjacent preview updates, atlas context,
interior behavior, saved dimensions and ordinary painting controls remain.

Packing the status/footer glyph tables removes their zero high bytes. A bounded
upload restores the same tilemap words under forced blank. Despite the new
search and no-space message, M39's bank-0 code ends 23 bytes earlier than M38:
stock ends at `$F901` with 1,727 bytes free, and SA-1 at `$FC12` with 942 bytes
free before `$FFC0`. Transient search state uses `$0183`–`$018B`; save schemas
and all non-code ROM banks remain unchanged.

| Cartridge | Bytes | SHA-256 |
| --- | ---: | --- |
| M39 stock | 4,194,304 | `ed470f682cd4ab4cdd805480b0ac2d082ddfb415ebc55fe4b5f3db0c355535f8` |
| M39 SA-1 | 8,388,608 | `6a3ec3af06c2eda5c93cb466ca5037c78e4b97571af443aa0290a6613edf1b16` |

On GBA, nearest-space search now visits clipped ring edges in the original
order. It uses scalar locals and no new persistent buffers. In the measured
64×64 all-blocked town with a 10×10 footprint from (0,0), vacancy calls fall
from 16,128 to 3,024, eliminating 13,104 out-of-bounds calls. When (54,54) is
the only fitting origin, calls fall from 11,880 to 3,024. Candidate visits have
no duplicates and preserve exact distance/row/column tie behavior. These are
host operation counts, not physical-console timing or FPS measurements.

The first frame after a successful GBA search now receives the destination's
validity. Previously the panel said the location fit while the footprint was
still red. The regression observes the first presented destination frame,
before any second A press; the established find-then-confirm flow remains.
Returning from the Town menu rechecks the footprint after any town resize and
cursor clamping, including simultaneous find/menu input. The neighborhood suite
now has 66 UBSan cases, including the existing 60 storage/placement/venue/travel
cases and new search/preview/menu-resize checks.

## M38 adjustable plots and preview work

This pass continues verified main `edcd6a83b14bc9edb32955780b630ae5b20f7c14`.
The SNES land editor ports the GBA construction-size controls: in Build Home
or Build Park, hold SELECT and use LEFT/RIGHT for width or UP/DOWN for depth.
Each dimension ranges from 3 to 10. Resizing keeps the cursor in place and
changes no terrain. The size starts at 3×3 when entering the editor and stays
selected across brush changes during that visit. The footer shows the size.

Construction validates the complete rectangle before changing any cell or
lot record. The reason priority remains town lot limit, boundary, occupied
lot, water, then road. A successful 4×3 build changes exactly 12 terrain cells
and records width 4/depth 3 in the existing saved lot fields. Both 16-cell and
24-cell towns clip previews safely. These dimensions describe the outdoor
plot; the existing interior system is retained.

Adjacent moves of a fully visible, same-color preview redraw only the entering
and departing strips. A 3×3 move uses six terrain tilemap writes, compared
with M37's 18. A 10×10 move uses 20 instead of the 200 needed to erase and
redraw both rectangles. Color changes and resizing refresh the affected
rectangles. These counts describe measured PPU work; they do not establish an
FPS improvement. Compact loops replace the fixed construction scan/stores.

M38 retains the M37 atlas context and M36 menu fixes. Only code bank 0 changes;
all non-code banks, six songs, 30 voices, cartridge mappings and SRAM layout
remain identical to the recovered build. The release builder reproduces
M35, M36 and M37 against their recorded hashes and packages their full source
chain with M38.

| Cartridge | Bytes | SHA-256 |
| --- | ---: | --- |
| M38 stock | 4,194,304 | `bed3dcc731682b04f9b96ab43237d0927548b7616dc0f69c7a75db7ee95c3347` |
| M38 SA-1 | 8,388,608 | `01500b0be5df3948abc324cfac099bdf92e61d74b2760680d7a0b927631afa84` |

The complete feature adds 547 bytes to code bank 0 compared with M37. The
stock build leaves 1,704 bytes before the header and SA-1 leaves 919 bytes.
Further porting must account for that code-space limit; ROM sizes and asset
banks have not grown.

## GBA neighborhood preservation

Automatic ordinary venues, prison and arms shop now use the manual
construction vacancy rule. They skip water, occupied lots, roads and avenues,
including signs encoded with those road cells. Existing search order, size
preferences and no-space fallbacks remain. Ordinary decorations on otherwise
buildable ground remain eligible, as with manual construction.

Returning to Town after a cab journey saves the actual active destination
lot. The departure save keeps the origin intact; edits made after traveling
stay with the destination. Visit and Play Household use the same guarded
active-lot storage path. Building still synchronizes the lot's flags before
saving. A missing destination HOUSE reference is detached before departure
can reuse its slot or publish an intermediate town record. Automatic town
expansion fills genuinely free lot entries, including gaps left by deleted
lots, and preserves the other lots' records, roofs and HOUSE references.

When a HOUSE needs a larger save run, full or fragmented capacity preserves
its previous usable copy. A replacement is verified and its town reference
is saved before the old HOUSE is retired. Temporary write failures retain
bounded recovery metadata in memory so an explicit retry can reuse that
verified replacement, include the latest edits, and avoid a stale town copy
shadowing the successful save. Delayed cleanup checks the recorded slot
identity and town/lot context. Visit, Play Household and Build report storage
errors on return. Unresolved cleanup can block further allocation until it
can be settled; these session-local bindings are not a persistent journal or
a guarantee of recovery after power loss during a write.

A valid saved venue interior is authoritative. Moving a default corner bush
or retaining a smaller custom room no longer triggers automatic deletion and
replacement. Missing or invalid saved rooms still receive the existing
size/template fallback, and an explicit reset still regenerates the room.
This changes load policy without changing the save format.

The neighborhood loop calculates a construction footprint only while the
New Lot tool is active. Other tools avoid that unused scan. The new
`tools/test_neighborhood_integrity.py` runs 60 production-policy cases under
UBSan and is included in the GBA workflow. A 14-pass fixture with a 10×10
selection measures zero footprint scans outside New Lot, down from 14 scans
and 1,400 cell visits. Capacity, fault-clear retry, repurposed-slot guards and
real town packing/slot verification/active-load paths run against explicit
host boundaries. This is host policy evidence; it does not establish physical
flash timing or a complete emulator playthrough of those GBA scenarios.

## Preserved M37 construction and continuity update

The M37 pass starts from the completed recovery merge `5fa83381b6f721ef0f0929ba8d74718f6706bfda`.
The land editor now highlights the full 3×3 home or park footprint before
placement. Gold means the site is clear; red comes with a reason: town lot
limit, boundary, existing lot, water or road. A rejected placement does not
change the terrain or lot table. Changing the brush or cursor clears the old
highlight. The preview clips at both 16-cell and 24-cell town boundaries.

Successful construction updates nine terrain tilemap words instead of the
previous 577, plus its separate status line. This is an observed reduction in
PPU writes, not a measured FPS claim. B, Y and START return to the same atlas
selection, zoom and free-pan coordinates. The earlier M36 palette fix remains.
Only bank 0 changes; the existing artwork, six songs, 30 voices, mapper and
save layout remain identical to M35/M36. The release builder reproduces both
older milestones against their recorded hashes before accepting M37.

| Cartridge | Bytes | SHA-256 |
| --- | ---: | --- |
| M37 stock | 4,194,304 | `6f6c002b5dc699e39b5db17f928a874c294c8579ebadcf76f2ad67f27ed0256d` |
| M37 SA-1 | 8,388,608 | `4aea34386da976cfe7e6bbc573600fb3f0cee016ae3e840e294e0565bd493c39` |

## GBA goals and family-history continuity

The four skating goals, gap reward, town totals and once-per-session flyover
now address all 48 neighborhood lots. Three independently tracked towns remain
available in each saved ledger. Valid older 16-lot records are imported, and
an already completed goal does not pay again after revisiting or restarting.

The old goal record occupied the SRAM boot-probe backup. Goal writes could
destroy the backup, and reboot could invalidate goals and alter the two save
slot bytes used for chip detection. The backup now has its own space, with
validated legacy handling. The new goal and gap blocks also leave the old
family-age compatibility annex untouched.

The full 12-entry family lineage previously crossed into stash and expansion
records. Its new version fits before those records, imports valid original
lineage, and retains the family key and existing oldest-entry eviction rule.
Startup imports it before Continue can write the old ledger's shared tail.
Clearing a lineage stays cleared after restart. Recognized damaged current
records do not silently reimport stale historical data. Independent migration
markers distinguish current records from stale bytes of an older household.

Older household formats can extend into the newly allocated area. Active
legacy households are decoded before compacting them into the established
current format, and household slots, player-family chunks and household-bank
imports decode from their source rather than copying oversized old bytes over
the goal or lineage blocks. Floor assignments and relationships follow the
existing household conversion. Bank switches preserve those floors through
their final save, with the multifloor option on or off. Bank input is fully
validated before changing the active save or removing the backup. Authentic
PR26 family-life households and their banked family-age trailers remain readable.
Bytes already destroyed by an earlier save
collision cannot be reconstructed by this migration. Direct SRAM writes still
use the existing save policy; interruption-safe migration is not claimed.

The exact storage boundaries and migration regression commands are recorded
in [the persistence notes](docs/BORE1_PERSISTENCE_2026-11-29.md).

## M36 update

Full-system testing exposed a black screen after choosing a premade player: the town selector and some venue menus did not finish drawing after a graphics-bank change. M36 fixes that palette-upload fallthrough, with a regression that fails on both original M35 cartridges and passes on both M36 cartridges. Only bank 0 changes. All artwork, audio data, zoomable neighborhoods, live terrain/construction, independent residences and furnishings, save layouts and SA-1 worker data are preserved.

| Cartridge | Bytes | SHA-256 |
| --- | --- | --- |
| M35 original stock | 4,194,304 | `ae8da99dd38ad0c18bd5417624b400acde4e78fbe8a448e76a1d8eb55de158e0` |
| M35 original SA-1 | 8,388,608 | `7ce654281e3e8238c8b96bbc166f570609f33caca0f6f885d6943af79c3c366b` |
| M36 stock | 4,194,304 | `b25ba80d31c87494a9200529f2b3241fbe0dd0eb657452aa67f5f4139fdacd97` |
| M36 SA-1 | 8,388,608 | `1917cb952e991d33fbb3d878f54c4ce19450d4d5369166708c6c0da2da5d5409` |

## Reproduce and verify

```sh
python -m pip install Pillow numpy scipy
python tools/build_bore1_release.py --output build/bore1-release
python tools/verify_bore1_recovered_gba.py --output build/bore1-m35-gba
```

The SNES release builder runs in temporary copies. It verifies the 401-file
M35 manifest, reproduces M35–M39 against pinned hashes and checks both M40
cartridge sizes, header fields, checksums and relocated table bytes. It
packages the full source chain in `BORE1_M40_Source_Kit.zip` and produces
per-milestone SHA-256 sums. The default gate runs the historical M36–M39
focused suites, both M40 focused suites and all nine inherited groups on M40.
`snes/bore1/milestone40/verify_m40.py` can also run individual groups named
`flow`, `geometry`, `legacy`, `audio`, `zoom`, `pan`, `dense`, `towns` and
`saves`. Logs and structured results are in `bore1-m40-instruction-evidence`.
The GBA archive verifier checks every original file, all 54 voice clips in each
cartridge, seven individual patches per variant, all 128 subset CRCs and both
full application orders.

The BORE 1 SNES native regression workflow uses Snes9x commit
`204ea1c0b851f960cbf223075eb1c25641cb483c` for M40 stock NTSC, stock PAL and
SA-1 NTSC. In each configuration the growth route checks the complete
terrain and lot record, readable editor labels, road extension and painting, a
4×3 home wholly outside the old boundary, both atlas views and the existing
Save Game action. A fresh emulator process continues in that home with the
same 705-byte record, dimensions, scene, town, owned home, current lot,
appearance and position. It then edits (23,23) and checks the updated atlas
and unchanged battery. A separate process imports an authentic M39 battery
generated by its controller route on the matching mapper. The restored town
clamps at (15,15) and retains its complete terrain, old road, lot records and
saved life. Screenshots and JSON are in `bore1-m40-system-evidence`.

Each configuration also runs both preserved M39 controller routes and their
cold Continues on the M40 cartridge. They cover camera pan and editor returns,
placement rejection, plot sizing, three nearest-space probes, direct
find-then-build at (1,0), native stereo output and the SA-1 worker. The
original nested JSON names the M39 harness. The enclosing report records the
actual cartridge milestone and SHA-256. The historical evidence artifacts
`bore1-m39-instruction-evidence` and `bore1-m39-system-evidence` contain the
preserved M39 build and focused checks, and compact-save fixture runs
respectively.

The current GBA build runs `tools/verify_bore1_current_gba.py` after linking. It pins the 54 original voice names, bytes and order, then checks the actual ELF symbols and playable sound-table pointers in both full and base cartridges. Appending new voices is allowed; replacing or redirecting an original voice fails the build. Historical cartridge checks use the same original list. The normal expansion builder verifies all 128 subsets and multiple application orders of the seven matching BPS patches.

At the M36 recovery checkpoint, local GBA verification ran all 18 workflow test executions and 31 additional host suites. Three stale host fixtures were repaired to parse multiline flash functions and the current expansion mission macro. Those full, base and creator ROMs each ran for 960 frames with input in mGBA 0.10.5; that is historical boot/menu/input evidence, not a new M38 gameplay claim or a complete campaign playthrough. The current workflow additionally runs production-code neighborhood, goal/boot/household-import and lineage regressions. New GBA cartridges must pass the exact pushed commit's devkitARM workflow and voice/expansion checks.

Use artifacts from the successful workflow for the exact pushed commit. The current GBA workflow publishes `bore.gba`, `bore-base.gba` and matching patches; use those names or the `bore-gba` artifact. An older `bore-complete.gba` release asset is not this workflow's current output.


## M41 development candidate (30 November 2026)

The [M41 source and tests](snes/bore1/milestone41/) implement the first same-town relocation slice without altering the M40 save layout. In the atlas, SELECT+X changes the primary home for 10 Jenes; A remains a free visit and initial move-in is free. The existing home incurs no fee. Multiple property deeds and cross-town ownership are deferred. This is a development candidate, not the verified release. Local emitted-instruction tests passed on stock and SA-1 (five focused groups; eight M40 growth tests; inherited flow, geometry and legacy). Both pinned M40 hashes reproduced; 401 recovered source files and all bytes outside bank zero match. The candidate has 3,836 stock and 3,051 SA-1 bytes free before the header. The remaining inherited and Snes9x gates must pass before promotion. The [candidate workflow](.github/workflows/bore1-m41.yml) builds the full source kit and runs these checks independently of the M40 release workflow.

## M42 menu usability candidate — December 1, 2026

M41 is now fully verified: all 14 [candidate jobs](https://github.com/masong0508-lab/bore-gba/actions/runs/46568305796), [native SNES](https://github.com/masong0508-lab/bore-gba/actions/runs/46568305822) and [GBA](https://github.com/masong0508-lab/bore-gba/actions/runs/46568305807) passed at 9355c5d. [Verified M41 ROM/source archive](https://github.com/masong0508-lab/bore-gba/actions/runs/46568305796/artifacts/15448178932).

M42 is a separately reproducible menu usability candidate, not a hardware-verified release. See [M42 controls, constraints and build steps](snes/bore1/milestone42/README.md). It adds context-sensitive atlas prompts, bright labels, preservation of selection and free-pan position when returning from venue browsing, and a complete home/atlas/construction help page. Local five focused groups, eight inherited growth tests, all nine inherited groups, M41 hash comparison and original 401-file verification passed. No persistent storage changes. Bank-zero free bytes: stock 3784, SA-1 2999. Local ROM SHA-256: stock 7b6ac75c923546ec3554a74b8f263f89869f7075276e51fb4fc855b68311bd76; SA-1 5c823e61492c9e0917b1512c7bf193487d43bf2e07a7d28c1a5d32b3535bfc4e. [M42 candidate CI](.github/workflows/bore1-m42.yml) must pass before promotion. M41 is the verified fallback.

Next: after reviewing M42 hosted results, continue independent residence interiors and property economy from the [roadmap](docs/BORE1_SNES_ROADMAP.md); this UI pass precedes that feature. Keep prior source and audio intact.

## M43 advanced Options candidate — December 1, 2026

M42 completed [candidate](https://github.com/masong0508-lab/bore-gba/actions/runs/46645315556), [GBA](https://github.com/masong0508-lab/bore-gba/actions/runs/46645315551) and [native SNES](https://github.com/masong0508-lab/bore-gba/actions/runs/46645315600) checks on 107918b. [Verified M42 artifact](https://github.com/masong0508-lab/bore-gba/actions/runs/46645315556/artifacts/15487402309).

M43 brings eight working Options pages with tab/row navigation, reverse editing, reset, help, need drain, lighting, repeat, HUD clock, plot size, native track selection and explicit save. Read [controls and storage details](snes/bore1/milestone43/README.md) and [plan](docs/superpowers/plans/2026-12-01-bore1-m43-options.md). New optional 8-byte extension defaults independently; existing camera stays in legacy furniture record. Original data and audio preserved. Local build hashes stock f80700f9b8d2cff7870985d1f7854d2e379c9ad53c33455d576cd1e3ca8e4c75, SA-1 3c59f3656e359beb558f8ef2a9a129aba9e05c0dbbe1f0e3d2f7c11886b70280. Free bank-zero bytes 2054/1269. M43 candidate CI must pass before promotion; physical hardware not verified. Next gameplay work remains independent residence geometry and property economy.

## M44 Options reliability and safe reset — December 1, 2026

M43 hosted full-system jobs failed at the save confirmation despite passing the regular GBA/SNES builds and all 11 candidate build/model jobs. M44 defers the notice DMA until the next normal synchronized frame and adds a two-press, non-destructive Reset Prefs action. Save format unchanged. Both locally built ROMs reproduce the prior M43 hashes and preserve non-UI banks. New reset, cold-save and title protection tests plus inherited non-audio Options tests passed on both instruction models. Full-system timing remains unverified. Stock SHA-256 6de67b7fcf6c655e127a87043fde400ae79b3259a9c9e42179e05bd39571a1a4, SA-1 1e75e94b9dcc76eb4ee80190f94c54550c854c4d73823b40eed51d2c89188d51. Free code-bank bytes 1928/1143. See [controls](snes/bore1/milestone44/README.md), [plan](docs/superpowers/plans/2026-12-01-bore1-m44-reset.md), and [workflow](.github/workflows/bore1-m44.yml). M42 remains verified fallback.

## M45 life simulation candidate — December 1, 2026

M44 is verified at a3d7b22; [all 14 jobs](https://github.com/masong0508-lab/bore-gba/actions/runs/46715421465) passed. M45 adds paid shift tiers with study requirements, social bonds, bounded housemates, and abstract chance-based justice pop-ups without any prison scene or house hub. See [controls and limits](snes/bore1/milestone45/README.md) and [plan](docs/superpowers/plans/2026-12-01-bore1-m45-life.md). Five local focused groups passed on stock and SA-1; original 401 source files and M44 hashes preserved. M45 hosted gates must pass before promotion.

## M46 individual household candidate — December 2, 2026

M45 passed 11 build/model jobs and regular GBA/SNES workflows; three emulator routes failed at the bank counter because the test stopped two cells away. M46 fixes that route, checks both interaction boundaries and adds persistent individual needs/friendship, bounded self-care and selected companion chat/meal. See [controls and storage](snes/bore1/milestone46/README.md) and [plan](docs/superpowers/plans/2026-12-02-bore1-m46-household.md). Local five focused groups plus growth/flow/geometry/legacy passed; six inherited groups not completed locally. All 401 source files and M45 hashes preserved. Free bank-zero bytes stock 1912, SA-1 1127. Hosted verification pending; M44 verified fallback. No new actors, house hub or playable prison.

## M47 autonomous household navigation — December 2, 2026

M46 verified all 14 [candidate jobs](https://github.com/masong0508-lab/bore-gba/actions/runs/46889048942) and both regular workflows at e9a2d37. [Verified M46 package](https://github.com/masong0508-lab/bore-gba/actions/runs/46889048942/artifacts/15606248791). M47 reconstructs the uncommitted walking experiment from M46: companion movement toward urgent needs, collision-aware alternate route choices, care on arrival, and pending task UI. No new SRAM fields, no house hub or playable prison, eight-member household under the ten-person screen ceiling. Six focused groups and all ten inherited groups passed locally, both M46 hashes and 401 recovery files verified. Relocated exact text plus precomputed routes in ROM [$210000,$214300); WRAM $01DB–$01F9. Bank-zero free bytes 2310/1525. Final ROM hashes and limitations in [README](snes/bore1/milestone47/README.md), [plan](docs/superpowers/plans/2026-12-02-bore1-m47-navigation.md). M47 remains a candidate until the exact-revision hosted workflow passes.

## M48 cross-port improvement candidate — December 2, 2026

M48 continues M47 at f0efbed; M47's GBA build passed, SNES hosted gates were still pending at publication. Stock and SA-1 now choose the lowest depleted companion need below three, keep an existing request until care or cancellation, and alternate existing native idle/stride tiles while walking. The 256-byte pose lookup is in physical ROM [$214300,$214400), with no new saved fields or actors. Both M47 hashes reproduce; non-code assets outside the lookup remain byte-identical. Four focused suites and inherited gameplay flow passed locally on both mappers; remaining model and Snes9x gates run in M48 CI. The recovered 401-file manifest passed. Stock SHA-256 fa4385f3df70f92709fc0a4df8c66821d7085778dd4e26a208a26b99748a1cb6; SA-1 59737a8c6698fbe90398a83b3fa091ce6b25d34a454aeeaa708fd50ce3a511c9. GBA new-lot vacancy checks now scan terrain once then inspect at most 48 lot rectangles, preserving existing resize and hidden-lot behavior. Host UBSan comparison against the old rule passed 64,005 cases (clear 10x10: 4,800 to 48 lot probes). The full GBA devkitARM build and integrated regression are hosted gates, not local results. See [M48 documentation](snes/bore1/milestone48/README.md) and [plan](docs/superpowers/plans/2026-12-02-bore1-m48-cross-port.md).

## M49 collision and idle-preview candidate — December 2, 2026

M48 passed [all 14 SNES candidate jobs](https://github.com/masong0508-lab/bore-gba/actions/runs/47000212550), the [GBA build](https://github.com/masong0508-lab/bore-gba/actions/runs/47000212514) and [native SNES workflow](https://github.com/masong0508-lab/bore-gba/actions/runs/47000212697) at 3b4a6fd. [Verified SNES package](https://github.com/masong0508-lab/bore-gba/actions/runs/47000212550/artifacts/15670380419), [verified GBA package](https://github.com/masong0508-lab/bore-gba/actions/runs/47000212514/artifacts/15670101163). M49 adds reciprocal player/furniture occupancy, transient navigation reset on departure, and an idle-route shortcut reducing 70 turns from 16,110 to 4,980 modeled instructions. No new persistent state or assets apart from ten row-offset bytes. Stock/SA-1 bank-zero headroom 2114/1329. Local six focused groups, flow, M48 hash reproduction and all 401 recovery files passed. GBA New Lot fit now persists across idle passes, with revalidation on edits and confirmation; the panel uses the same fit as the ghost. Added actual integrated UBSan screen cases; GBA build and other inherited/Snes9x gates pending. Exact ROM hashes and limits in [M49 README](snes/bore1/milestone49/README.md); see [plan](docs/superpowers/plans/2026-12-02-bore1-m49-collision-preview.md).

## M50 direct social and thumbnail candidate — December 2, 2026

M49 passed [all 14 SNES candidate jobs](https://github.com/masong0508-lab/bore-gba/actions/runs/47002692434), [GBA](https://github.com/masong0508-lab/bore-gba/actions/runs/47002692444) and [native SNES](https://github.com/masong0508-lab/bore-gba/actions/runs/47002692484) at ff4f5d4. [Verified M49 SNES](https://github.com/masong0508-lab/bore-gba/actions/runs/47002692434/artifacts/15671170814), [verified M49 GBA](https://github.com/masong0508-lab/bore-gba/actions/runs/47002692444/artifacts/15669369001). M50 adds direct adjacent-housemate interaction, direct Back, and adaptive walking cadence with a three-turn minimum. Five focused groups and inherited flow passed locally on both mappers, exact M49 hashes, unchanged non-code assets and 401 recovery files verified. No new saved fields or actors. Stock/SA-1 bank-zero space 2002/1217. GBA town thumbnail lot lookup uses two local diagonal rows; 770 pixel-exact UBSan comparisons, unchanged source town, 78384→2160 lot-slot inspections on the large empty-town preview. Full hosted GBA build and M50 emulator gates remain pending. See [README](snes/bore1/milestone50/README.md) and [plan](docs/superpowers/plans/2026-12-02-bore1-m50-direct-social.md).

## M51 graphical Options candidate — December 2, 2026

M50 build and ten model groups passed; two Snes9x walking routes failed at the sampled care-on-arrival frame, and GBA compilation failed at an undeclared memset in thumbnail initialization. M51 ports the GBA Options icon/panel art to native SNES 4bpp tiles, green active tabs/rows, light value wells and working position indicators. Settings, saves, audio and gameplay unchanged. All three focused groups passed locally on both mappers, including all eight tabs, live edits, original font/palette restoration, explicit save/cold Continue, safe reset, exact M50 hashes and changed-asset boundaries. Stock and SA-1 headroom 1568/783. GBA bounded-loop initialization passes the 770 pixel-equivalence cases; controller walking test now samples each frame. Hosted gates pending, M49 remains verified fallback. See [M51 README](snes/bore1/milestone51/README.md) and [plan](docs/superpowers/plans/2026-12-02-bore1-m51-options-art.md).

## M52 refined Options candidate — December 2, 2026

M51 [GBA build](https://github.com/masong0508-lab/bore-gba/actions/runs/47018776119), [native SNES](https://github.com/masong0508-lab/bore-gba/actions/runs/47018776022), all three Snes9x configurations, focused build and growth passed; nine inherited jobs failed in the adapter (missing m35 export). M52 refines rounded panels, softly shaded icons and font, continuous slider tracks, unified text surfaces and action graphics. No changed save fields, new scenes or audio changes. Restores m35 export; three local focused groups and inherited flow/geometry passed on both models, 401 recovered files verified, M51 exact hashes and non-Options regions preserved. Remaining local groups not completed (execution limit). Code-bank headroom unchanged 1568/783. [M52 README](snes/bore1/milestone52/README.md), [plan](docs/superpowers/plans/2026-12-02-bore1-m52-ui-refine.md). M52 hosted gates pending; M49 remains fully verified fallback. GBA unchanged and M51 GBA verified.

## Continue from this checkpoint

Continue from the latest verified revision in the build record. Priorities after M61 include individual household schedules and relationships, independent residence construction, and skating. Larger neighborhoods require versioned save migration. [Codex handoff](docs/BORE1_CODEX_HANDOFF.md) · [Ordered roadmap](docs/BORE1_SNES_ROADMAP.md)


### Legacy copy-guide follow-up

Source checkpoint 1cac1846dd446e6f533efcc6a85e10346eacc303 retains the native fighter build verified by run 48926220226, artifact 16595783377. Its ordinary GBA/SNES release gates remain separate. The new legacy-transfer-copy-guide-next line adds a temporary page-marking guide (Down mark/unmark, Up next unmarked) to all legacy password displays; navigation, group checksum, contents review and source data are unchanged. The family companion now accurately indicates that an updated family-import build is required. The source export regression covers all three resident card sizes, mark clearing, wraparound, completed sets and exact packet round trips. Candidate validation is pending; do not confuse marked pages with successful imports.
