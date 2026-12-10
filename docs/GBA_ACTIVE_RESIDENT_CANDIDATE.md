# BORE 1.5 — active-resident / depth candidate

This source branch is intentionally separate from the verified `52c1299` release. Do not publish a ROM until the full ARM link, native render tests, two complete ladder replays, all 24 bays, and save compatibility checks pass.

- EP4: keep the five-choice fixed screen; rename the optional editor Fighter Creator. It is never required. BALLZ uses tapered radii and eight shared affine axes for limb capsules. The original 837 sprite references, portraits, AI, hitboxes and physics remain.
- EP5: remove the Shift Locker. The embedded game uses the active main-game resident's existing look, original skin/hair/clothing palettes and standard tone sliders. The standalone cartridge uses the starter appearance. The depth view uses raised crate and shelf silhouettes and a consistent projection. Select during a bay toggles to the original overhead view. Keep all 24 bay layouts, undo, hints and medals.
- EP9: enter through Pause → Story → EP9 / The Last Tram in the active life. The original title only advertises the new route. There is no separate appearance editor. The existing eight-character travel codes remain readable; their older cosmetic fields no longer override the active resident.
- EP9's new 54×36 district uses BORE 2's 18-tile blocks, 5-tile street strips, kerbs, and eight exact outdoor texture palettes/patterns from the sequel, resampled for GBA mode 4. Six accessible lots have doors, volume, and collision. L/R fast travel and the previous venue actions and minigames are retained.
- The new builder keeps the earlier EP9 shared rendering and flash fixes, adds one guarded Stories and Packs menu hook, and retains all original pack boundaries. The two browser updaters recognize the previous 1.5 slots; an optional matching prior-EP9 upgrade BPS can be generated from the pinned previous patch.

The household wallet is now linked at source level to the pinned game’s live 64-bit purse. Normal game saving owns persistence: EP9 does not write flash or change save records. The next larger phase is world streaming, household simulation, and persistent district furnishings and relationships. This is not a completed port of the entire sequel.

Source provenance: BORE GBA `tools/make_bortua.py` and `source/main.c`; BORE 2 `src/bigmap.h` and `src/world.c` blob `0266b421537544afd15b3115421dd4bd2c426984`. The portable header includes the sequel's road classification and district dimensions for the next EP9 pass.

## Local checks performed

The exact three Git blobs for active_bore.h, bore_depth.h and test_depth_models.c were copied into the local container and their Git hashes matched the candidate. GCC ASan/UBSan, warnings-as-errors, passed:

- 15,552 comparisons against the sequel's road rectangle rules.
- All six district entrances reachable; 1,734 walkable cells connected.
- 216 saved skin swatch/tone cases; 140 warehouse projections.
- All eight affine axes checked separately (axial inverse scale approximately 160/256; transverse scale approximately 256/256).
- Both original December 9 ROMs matched the new hook's exact instruction bytes and string pointer. The title/Story assembly entry layout was independently linked with clang/LLD for ARM7TDMI, with stub functions; the Story entry landed at 0x09b60020 and retained the original cancel and selection targets. This checks the entry layout, not a complete game execution.

No new ROM, emulator measurement, or real-hardware result is claimed for this candidate yet. Full devkitARM/GCC build, native hooks, and emulator playthrough remain required. Standard authored appearance is inherited; the small character renderers approximate parts and do not yet reproduce every custom hand-built voxel body or debug slider. EP9 episode progression and wallet remain separate from the main household's save.

## Household-linked district jobs — continuation

- EP9 opens only with a loaded saved Bore. The money adapter reads the real `simMoney` at 0x0203d068, checks the game’s existing 999,999,999,999 cap, and sets `sgDirty` at 0x02023660 only when a transaction actually changes the purse. The build checks the pinned original ROM's debit, credit and save instruction/literal sequences. No forced save or SRAM write; normal Save Game / autosave / discard behavior remains the owner's responsibility.
- Café wages, challenge rewards, furniture, cooking and adoption use the same household wallet. Declined/unaffordable purchases leave balance and progress unchanged. Travel codes keep their old 32-bit layout; their obsolete purse/cosmetic fields are cleared on actual resume, and never credit money.
- Dispatch offers the existing arcade or a two-, three-, or four-address walking job. Fifteen route combinations rotate by day/phase, paying 60/100/140 on completion. Wrong or repeated destinations do not advance it; fast travel is disabled during the job; cancellation pays nothing. Progress of an unfinished delivery is session-only. Completed routes count toward the existing Key Run condition.
- Select opens the six-stop map; the current job's destination and progress are highlighted. Start opens the old travel notes; save the main game after returning.

Local tests in this continuation: GCC ASan/UBSan and warnings-as-errors executed 842,802 wallet transaction checks, six guarded live-write cases, 10,002 balance formatting cases, 1,095 route starts and 3,285 deliveries. The exact portable header and test were hashed as Git blobs `0eaf1750e4996b042367f2bb75595d0884123fd1` and `5e7b7ff901ff2630469290b836020d073a153aa6`. Clang compiled the wallet/format/delivery wrappers to ARM7TDMI Thumb without undefined symbols. The actual original base ROM matches the new hook and wallet guards. These are focused policy and binary-inspection checks, **not** an integrated ROM/emulator test.

## Night Shift — rotating depth view and bounded redraw

This candidate replaces the previous single oblique view with four cardinal oblique views plus Plan. SELECT cycles the view without resetting the puzzle, R retries while retaining the camera, A undoes, and L toggles the guide. Screen-relative movement and the hint arrows are mapped to unchanged world directions. Undo records world-facing direction as well as moves. The worker remains the active Bore (standalone preview uses the starter appearance), with front/back/side poses and alternating stride. No separate creator.

Local ASan/UBSan tests: all 24 original gold solutions in all five views (120 combinations), 4,395 route steps, 4,395 guided steps, 21,537 full-vs-incremental framebuffer comparisons, 12,747 hinted comparisons, 192,000 mixed actions and 8,086 blocked checks. Ordinary depth move/undo comparisons (7,032): 56,860,542 partial vs 744,467,126 full pixel writes, 92.36% fewer. This is a host work-count comparison, not hardware frame rate. Native Clang ARM7TDMI compilation and linking produced 16,800-byte standalone and 16,912-byte embedded code with no writable globals. The preview BPS patches install the previously verified 52c1299 Fighter region with only the embedded Night Shift interval and CRC adjustment changed. They are not a build of the newer unverified BALLZ or EP9 code. Eight patch applications on pinned original/pre-EP9 and expanded inputs passed. No emulator or physical-hardware execution has been performed for this preview.
