# BORE 1.5 — active-resident / depth candidate

This source branch is intentionally separate from the verified `52c1299` release. Do not publish a ROM until the full ARM link, native render tests, two complete ladder replays, all 24 bays, and save compatibility checks pass.

- EP4: keep the five-choice fixed screen; rename the optional editor Fighter Creator. It is never required. BALLZ uses tapered radii and eight shared affine axes for limb capsules. The original 837 sprite references, portraits, AI, hitboxes and physics remain.
- EP5: remove the Shift Locker. The embedded game uses the active main-game resident's existing look, original skin/hair/clothing palettes and standard tone sliders. The standalone cartridge uses the starter appearance. The depth view uses raised crate and shelf silhouettes and a consistent projection. Select during a bay toggles to the original overhead view. Keep all 24 bay layouts, undo, hints and medals.
- EP9: enter through Pause → Story → EP9 / The Last Tram in the active life. The original title only advertises the new route. There is no separate appearance editor. The existing eight-character travel codes remain readable; their older cosmetic fields no longer override the active resident.
- EP9's new 54×36 district uses BORE 2's 18-tile blocks, 5-tile street strips, kerbs, and eight exact outdoor texture palettes/patterns from the sequel, resampled for GBA mode 4. Six accessible lots have doors, volume, and collision. L/R fast travel and the previous venue actions and minigames are retained.
- The new builder keeps the earlier EP9 shared rendering and flash fixes, adds one guarded Stories and Packs menu hook, and retains all original pack boundaries. The two browser updaters recognize the previous 1.5 slots; an optional matching prior-EP9 upgrade BPS can be generated from the pinned previous patch.

The next large phase is deeper main-game integration: real home/household economy, world streaming, and persistent district state. This is a district slice and a shared engine update, not a completed port of the entire sequel. The main-game battery format is unchanged; EP9 progression still uses its travel code.

Source provenance: BORE GBA `tools/make_bortua.py` and `source/main.c`; BORE 2 `src/bigmap.h` and `src/world.c` blob `0266b421537544afd15b3115421dd4bd2c426984`. The portable header includes the sequel's road classification and district dimensions for the next EP9 pass.

No new ROM, emulator measurement, or real-hardware result is claimed for this candidate yet.
