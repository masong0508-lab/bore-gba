# BORE 1.5 — active-resident / depth candidate

This source branch is intentionally separate from the verified `52c1299` release. Do not publish a ROM until the full ARM link, native render tests, two complete ladder replays, all 24 bays, and save compatibility checks pass.

- EP4: keep the five-choice fixed screen; rename the optional editor Fighter Creator. It is never required. BALLZ uses tapered radii and eight shared affine axes for limb capsules. The original 837 sprite references, portraits, AI, hitboxes and physics remain.
- EP5: remove the Shift Locker. The embedded game uses the active main-game resident's existing look, original skin/hair/clothing palettes and standard tone sliders. The standalone cartridge uses the starter appearance. The depth view uses raised crate and shelf silhouettes and a consistent projection. Select during a bay toggles to the original overhead view. Keep all 24 bay layouts, undo, hints and medals.
- EP9: subsequent changes on this candidate must start from the actual active life, not a second avatar editor. Keep prior travel codes and save formats intact; do not modify published EP1–3 or Creator ROMs.

Source provenance: BORE GBA `tools/make_bortua.py` and `source/main.c`; BORE 2 `src/bigmap.h` and `src/world.c` blob `0266b421537544afd15b3115421dd4bd2c426984`. The portable header includes the sequel's road classification and district dimensions for the next EP9 pass.

No new ROM, emulator measurement, or real-hardware result is claimed for this candidate yet.
