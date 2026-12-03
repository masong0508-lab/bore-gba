# Bore 1 builds

Start from the current main branch of the recovered isometric SNES line. Its M61 entry point is `snes/bore1/milestone61/`. Read CURRENT_BUILD.md, docs/BORE1_CODEX_HANDOFF.md, docs/BORE1_BUILD_STATUS.json and docs/BORE1_MILESTONE_INVENTORY.md for exact revisions, release evidence and reproduction. Preserve all historical builders, source kits and manifests, including the independent native M5–M10 line.

M61 moved the three venue graphics tables to physical ROM [$220000,$220228). Keep the 15-byte bank-zero readers, mapper-specific far addresses and relocated code fixups together. M61 uses transient WRAM $01FB for a pending Jukebox choice. The sparse venue effects table occupies [$2D8000,$2D85C0), and the new receipt and Jukebox rows occupy text bank 30:$F480–$F53F and $F600–$F73F. Both editions have 1,161 stock / 376 SA-1 bytes before $FFC0. Test the M61 packages and their legacy-battery routes when changing these areas.

Preserve the two historical GBA variants, 14 matching expansion patches and all 54 original GBA voices. Build current GBA from root. SNES: preserve 11 visible M59 songs, title-only THE DIPPER MAN (ID 1), 30 voices, original fast Tree-Age and exact improved native M55 AIM AND SHOOT. EXCUSES (ID 13) stays removed from active ROMs; ID 14 reserved for CYNICAL. No Earth, Sunman Sunrise or streamed audio in SNES. Preserve historical assets including excluded tracks.

GBA save records share a small address range. Run `tools/test_skategoals_save.py`, `tools/test_skategap.py` and `tools/test_lineage_save.py` after changes to goals, save-chip detection, household import or lineage. Check the actual neighboring record bounds, the full 48-lot neighborhood limit and older household formats before allocating bytes that appear unused in current saves.

Run `tools/test_neighborhood_integrity.py` after changing neighborhood storage, automatic venue placement, venue load policy or travel returns. Valid authored venue rooms take precedence over automatic size/template upgrades. Save the active live lot after travel, preserve roads using the existing manual vacancy rule, and use free lot indices during district growth. Preserve the bounded HOUSE/TOWN retry bindings and their slot-identity/context guards; a save failure test must also cover clearing the fault, retrying and reloading the latest state.

Construction-space searches preserve Chebyshev distance with row/column tie order. GBA tests also cover the first destination preview before a second A places the lot, bounded legal-candidate work and unchanged terrain on failure. SNES SELECT+A only finds space; ordinary A keeps its placement/rejection behavior. Multi-cell preview jumps must clear the complete old footprint, including gold-to-gold jumps after construction. M39 uses transient WRAM `$0183`–`$018B`; do not allocate over it or assume packed text uploads retain the old DMA register effects without checking the call sites.

M40 SELECT+X grows compact Blank Town to 24×24 in the editor. Preserve the
16-lot limit, all 705 bytes of the terrain record and the explicit-save
policy. Verify compact M39 batteries and expanded M40 batteries in fresh
Snes9x processes on stock NTSC/PAL and SA-1 NTSC. The four relocated immutable
tables occupy physical ROM `[$200000,$200A00)`, visible to stock through CPU
bank `$40` and to SA-1 through `$80`. Keep executable code below `$FFC0` in
bank zero and remeasure the remaining space before adding another port.

Start Bore 1 GBA, SNES and expansion work from a freshly fetched `origin/main`. Check open pull requests for Bore 1 changes and compare their commits with `main` before building. Include outstanding Bore 1 content in the integrated build. Pull requests for other games and ports belong to their respective projects.

Run the relevant GBA and SNES checks, then push completed Bore 1 changes to `main` unless the user specifies another destination. Verify the workflows for the pushed commit and use their artifacts when sharing a build.

Update CURRENT_BUILD.md at each completed checkpoint with source paths, tests, limits and next work. Account for saved and remote milestones before calling a baseline current. Preserve recovery checkpoints in Git before lengthy work and verify their exact commit IDs. Milestone numbers alone are not enough to identify the current game.

The remaining milestone paragraphs are historical allocation/implementation checkpoints. Their then-current candidate/fallback labels are superseded by the opening status; preserve actual constraints.

M42 uses transient WRAM $018C for directory return selection, and ROM [$200A00,$200B80) for contextual hint text. Preserve this allocation and M40's relocated tables. Check M42's menu, relocation, growth, inherited and real-emulator suites before changing the baseline.

M43 Options uses WRAM $018D–$01A0 and physical ROM [$201000,$20687C). Preserve optional eight-byte per-slot settings at offset 264, the existing camera/furniture fallback, and title/combat save lock. Verify every setting and older batteries on both mappers. Do not add options that lack native behavior.

M44 reserves transient WRAM $01A1–$01A2 for reset confirmation and deferred save notice. Do not clear battery RAM on reset; only the documented seven preferences reset. Verify the notice after the normal frame wait in real Snes9x before promotion.

M45 direction: no separate house hub, no playable prison; chance-based event/results pop-ups only. Hard maximum of ten people visible on any screen (existing eight-member household remains). Preserve the nine-byte optional life extension at offset 272 and WRAM $01A3–$01AC. Preserve relocated exact clock/hint data at physical ROM $208000. Do not claim individual autonomy until implemented and tested.

M46 adds optional household save bytes [281,319) per neighborhood slot and WRAM $01AD–$01DA. Preserve individual values, checksum bindings, explicit save, M45 extension and slot-index restoration before venue loading. Bank-zero space stock 1912/SA-1 1127; reclaim capacity before large systems. Keep ten-person visible cap and no house hub or playable prison.

M47 relocates exact goal/campaign text and precomputed route data into physical ROM [$210000,$214300), stock $42 / SA-1 $82, and uses transient WRAM $01DB–$01F9. Do not overlap the prior roster, saves or ROM tables. Preserve deferred four-byte OAM movement upload, bounded candidate checks, time settings and care only on arrival in the owned home. M46 is verified fallback; test M47 on stock NTSC/PAL and SA-1 NTSC before promotion.

M48 adds immutable pose lookup at [$214300,$214400); preserve existing routing scratch, save fields, max actor count and one deferred four-byte OAM update. GBA nbFree new construction checks terrain once and then visible nonempty lot rectangles; skip>=0 retains nbAt first-match resize semantics. Run test_nbfree_rectangles.py and test_neighborhood_integrity.py on GBA changes.

M49 uses a ten-byte row lookup at [$214400,$21440A), no new WRAM or SRAM. Preserve reciprocal occupancy checks and reset only transient companion paths on departure. GBA New Lot fit must be recalculated after changes to terrain/lot footprint/dimensions and modal edits, and before confirmation; share the same result with the panel and ghost. Test stationary clear/blocked, resize and previous nearest/shrink cases. Verify all M49 gates before promotion.

M50 reuses SEL only in household flow 20 to distinguish direct entry from My Sim. Preserve door/fixture priority, owned-home restriction, bounded actor scans and Back semantics. The walking span is max(3, active companions), still one actor per eligible frame. GBA thumbnail owners are two local diagonal rows; never overwrite nbScr.t. Run tools/test_nbthumb.py for exact pixel and source-town preservation checks. Verify M50 hosted gates before promotion.

M51 uses physical ROM $218000–$21FFFF for graphical Options assets and replaces only the existing Options map/value windows. Temporary glyphs at VRAM $2000 and menu graphics at $2800 must be restored on exit. Preserve bounded live DMA, save/reset behavior and actual GBA-inspired visuals. Verify M51 emulator and GBA gates before promotion.

M52 retains M51's Options physical ROM page and VRAM allocation; palette and tile refinements only. Keep opaque glyph paper consistent across row/help surfaces and the actual bounded slider value indices. Export m35 for inherited verify_m40 adapter; never promote after just local focused tests. Preserve all historical M51 builder bytes.

M54 exact revision 4b490499b0318d9da8c6a2b6e6e6118938cd8d84 passed the four hosted workflows including all three targeted Snes9x music routes at 128/192 bytes per frame. Preserve it as a soundtrack fallback. M55 is a development candidate, not a verified release: exact M54 hashes must reproduce, the AIM fidelity gate must pass, and all 12 songs plus the voice mode must be tested on both mappers. Reserve physical ROM $230000-$29FFFF for its old and new native assets; text bank 30 $E000 is the expanded soundtrack table. Do not write other assets into those ranges. All original 401 recovery sources, save layouts and earlier milestones are immutable. M52 remains the inherited full-system regression baseline until the expanded candidate completes those gates. Continue from freshly fetched main.

M55 b1f6538 passed all 11 targeted audio workflow jobs and the GBA/native workflows; exact M55 fast/safe ROM hashes are recorded in M56. M56 uses physical $2A0000-$2BFFFF for two additional native songs; reserve $230000-$2BFFFF and the expanded text tables. Retain M55 AIM byte-for-byte. The shared IPL send helper preserves X, carry from apu_ack, original finite waits and per-frame cap; check real Snes9x timing and the >=64-byte bank-zero reserve. Test every track/voice and inherited non-audio groups before promotion. Keep all save data, historical source and prior assets intact.

M57 curation: remove EXCUSES from new SNES ROMs (ID 13 retired, physical $290000 cleared after verifying M55); hide THE DIPPER MAN (ID 1) in Jukebox only; keep native title music and archived versions. HOT DAMN is ID 15 at $2B0000, ID 14 remains reserved for failed CYNICAL conversion. Fast Jukebox-only cap 240, otherwise 192; balanced 192, safe 128. Verify exact M55 retained payloads, measured timing on all three Snes9x configurations, and inherited gates before promotion. No GBA catalog deletion or save changes.

M57 exact 9b8bf158af8f85e04295ab81b7c9ea23e9babd0f passed all 21 targeted/inherited jobs, plus GBA and native workflows. Keep its fast/safe artifacts and exact hashes as fallback. M58 reserves transient WRAM $01FA, initialized on Jukebox entry, and text bank 30 $EA00 for loading status. Keep all M57 payloads and hidden/retired IDs unchanged. Standard 240 cap, optional experimental two 160-byte chunks in Jukebox state 2 only, other screens 192, safe 128. Check finite waits, actual emulator timing, controller responsiveness, status updates and inherited regressions before promotion. Preserve all historical files and saves.

M58 initial run 47147698388 failed on the status cache's unsupported $CD comparison. Use supported absolute EOR and recalculate status only on change, without modifying preserved harnesses. Voice mode is READY/VOICE MODE, not continuous music; same-track reselect may retry a failed load but cannot guarantee APU recovery. Full Snes9x gameplay gates now run both standard/turbo on all three target configurations using M42 fixture. Preserve prior headers, saves, native audio and M57 fallback.

M58 repair 9c33788 passed the complete targeted and inherited CI suite (19 jobs), plus GBA/native workflows. M59 uses exact M58 turbo and safe ROM hashes. New native venue action records live in text bank 30 $EC00; retain original bank 38 action table, all original records, bank justice handling and existing save schema. Eight records per venue, at most six displayed; the complete index is 16-bit and uses existing $0135 menu scratch. Preserve >=64 bytes bank-zero reserve. 448-byte mode is experimental Jukebox-only; verify actual timing and every old/new venue action and all full gameplay routes before promotion. Keep hidden Dipper and retired EXCUSES unchanged.

M59 repair: M58's exact action routine is already 16-bit; do not infer an active 8-bit overflow from older source. Keep the 33-byte instruction window and $0135 scratch; six ASL for the venue stride, three ASL for masked SEL (guaranteed clear carry before ADC). No extra bank-zero allocation. Validate every venue/slot with both incoming carry values and all four new service routes, with GBA source comparison and authentic old battery. M58 remains fallback until M59 passes.

M59 77e1277 passed all gates; use its exact 448 and 128 ROMs as M60 baselines. M60 adds two GBA VF_NIGHT actions (record byte 6 flag 2), checked before action effects using clock 88, ticks 135..179/0..29. Preserve all prior records and old world hint table; new world messages at bank 30 $F200. Small bounded gate leaves 53 free SA-1 code bytes; M60 minimum 48, reclaim before further executable growth. No added SRAM or audio changes. Verify all 180 clock ticks, all prior and new services, audio timing and full gameplay gates before promotion.

M60 repair e24e906de99285e49822608f25ffc824aeb55c02 explicitly matches M33's edited world-message rows 2 and 3 (A VISIT / X VENUES / Y LAND; MOVE IN / Y BUILD LAND), retaining exact M59 SHA and per-row guards. M59 fast code reserve stock/SA-1 866/81 bytes; safe 912/127. M60 planned 28-byte night gate leaves 838/53 fast, minimum 48. Verify actual capacity and reclaim space before more features. Keep 448-byte tested native rate, no gapless or hardware claim. Query exact repaired CI before promotion.
