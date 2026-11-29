# BORE 1 development handoff — M19

**Date:** November 27, 2026 (US Central). **Scope:** BORE 1 and its ports ONLY until the user changes that direction. Do not modify or package BORE 2. This handoff is a factual checkpoint, not a claim that all port features have shipped.

## Resume in a new chat

1. Retrieve `BORE1_M19_Recovery_Source_Kit.zip` from the ChatGPT Library (or extract `source/`, `docs/`, and `verification/` from `BORE1_M19_GBA_SNES_Full_Package.zip`). Do not rely on `/tmp` or prior chat state. The source kit includes all SNES build modules and resident music inputs. Extract into a fresh working folder and keep the previous package intact.
2. Read this document, `ENGINE_ARCHITECTURE.md`, `NEXT_STEPS.md`, `BUILD_AND_TEST.md`, and `verification/M19_VERIFICATION.json`. Review `verification/ROM_SHA256.txt` before replacing any ROM. The full package contains the two separate GBA variants with their matching seven BPS expansion patches. The smaller source kit is not a full ROM package.
3. Rebuild M19, compare its SHA-256, and run its full regression suite before editing. Preserve the previous milestone builder as a reproducible baseline; create the next numbered module. Prefer using a fresh working copy of the package.
4. The user wants ongoing substantive improvements, not just planning or status reports. Deliver the ROMs only after verification, clearly distinguish actual results from outstanding checks, and include an updated handoff in each package. Use Superpowers test-first/debug/verification workflow. The visual target is the existing GBA game, not a new unrelated pixel-art style.

## Current deliverables and GitHub state

- SNES: `BORE1_SNES_Milestone19_GBA_HUD.sfc`, 524,288 bytes, SHA-256 `596f6bba3e70df6a2d0e1ee4e28591454901d54185977e7eaa447e251abc502e`. M18 baseline SHA `2473dc1a238ce4d0e19eaa2d0ba74d5c9eb560af42171c6b4bc2c60b6e9e7c48`.
- GBA V15 soundtrack-preserving ROM: `GBA_V15/bore.gba`, 28,704,768 bytes, SHA-256 `bd42c952b939e311da9d9f454d640a7b096c0eb41217e55ec254aa0b212f4545`; full/base cartridges and seven patches. Binary timing patch, not a source rebuild. Preserves V14's enhanced songs/meter. See the content-lock manifests and pacing tools.
- GBA native source build: `GBA_Native_PR102/bore.gba`, same cartridge length, SHA-256 `aba8e3d30ab1851428e1a942159fe56bf22580f681cdf036ddd9bafdb6a58cfe`; source commit `899950681bfc4ab324ed4e110522c6a59e3285cc` in `masong0508-lab/bore-gba`; [PR #102](https://github.com/masong0508-lab/bore-gba/pull/102); [CI run 46091754489](https://github.com/masong0508-lab/bore-gba/actions/runs/46091754489) passed as checked in the prior turn. Full GBA native soundtrack equivalence with V15 is NOT established. Both variants are deliberately kept.
- [PR #101](https://github.com/masong0508-lab/bore-gba/pull/101) head `9222d1592c86dab3c293dc7dd055d8a0f5df9fc4` contained balanced stereo jukebox meter work; previous exact-head CI run 46084152005 passed; at last inspection branch had conflicts with main. Refresh status before trying to integrate. Do not merge unrelated work or claim a local ROM is reproducible from GitHub if it is not.
- SNES M19 runtime is distributed here as source and generated ROM. It is not assumed to exist on GitHub. GBA repository also contains GodGuy; avoid mixing its changes with BORE.

## Requirements preserved

- BORE 1 full GBA game and seven expansions: BORE-OUT MAN, BOREZIES, WORLD WAR BORE, BORTUA FIGHTER, BOREFORE TIME, BOREAGOTCHI, BOREPILOGUE. Keep each BPS patch with its own base ROM; full `bore.gba` already includes all seven. Back up existing saves.
- SNES 8 campaigns, 58 named mission slots, 232 chapter slots, shared four arenas, up to eight household members. Mission framework is not finished bespoke narrative or full GBA simulation; household cap is not equivalent to eight fully simulated GBA characters. Scope file `source/snes/scope.json` is an old design, not current implementation status. Keep the 44-track soundtrack target and hidden original arrangements. Current native SNES tracks: The Dipper Man, The Ticking Bomb, Sunman Sunrise, Tree-Age in Action (Fast) — Original (hidden). Do not claim all 44 are on SNES. No dojos; original design mentions removing weak arcade titles, exact selection unresolved.
- User wants much slower life progression. Normal day 12 real minutes nominal at 60 Hz; GBA short/normal/long/epic/stopped 6/12/24/48 minutes or stopped. SNES modes 12/24/48/stopped. Keep individual food/rest/wash/fun timers and save migration. Don't slow music, controls, animations, or input to fix the calendar. Hunger/WC intervals tripled on V15; native source build has additional household, need and boredom changes. Preserve accelerated activities where applicable.
- Visual fidelity: GBA 2:1 isometric rooms, raised geometry, cutaway walls, original materials, voxel figures, recognizable furnishings, four perspectives, responsive life gameplay. Avoid overhead-only maps, monotonous checkerboards, simplistic unrelated assets, flicker and clipping. Optimize using native hardware rather than attempting to copy the GBA framebuffer renderer unmodified.
- User also previously asked to keep music crisp, preserve and hide original arrangements, improve EQ responsiveness, fix Missy hospital visuals/story, and make skating career optional. These are existing GBA priorities; do not overwrite the latest approved audio/art while working on SNES.

## Milestone ledger

| Milestone | Implemented change |
|---|---|
| M5–M7 | Native SPC700 resident playback; eight campaign ledgers; transactional SRAM; four songs and bounded 128-byte transfers. |
| M8–M9 | Adjacent interaction, larger sprites, clinics, mission titles and clearer chapter progress; timing improved from a four-second day to one minute. |
| M10–M11 | Twelve-minute default day, independent need timers, adjustable day length and saved preferences with fallback. |
| M12 | Six precompiled isometric environments, four camera angles, camera-relative movement and projected sprites. |
| M13–M14 | Movable sofa/table, collision and saved placement; 7-object depth queue, native 16/32 px OBJ art and needs color states. |
| M15–M16 | Interpolated screen movement, four lighting phases, town foreground buildings and trees, solid building footprints and context prompts. |
| M17–M18 | Eight GBA material textures and RGB555 palettes, mirrored tile deduplication, directional starter 6×4×8 voxel adaptation and actor page cache. Aggregate geometry art DMA 109,312 → 92,608 bytes across 24 views; not a measured FPS gain. |
| M19 | GBA HUD navy/blue palette, inset continuous green/amber/red needs bars, panel rails, separate dirty keys for each need and objective/campaign/status/song/mission title. Redundant HUD refresh: 100 → 36 direct tile port writes; 290 → 24 DMA bytes. One changed need: 52 direct writes, 24 DMA bytes. Scene reload invalidates caches; text IDs and SRAM layout unchanged. |

## Limits and evidence

Read the included verification report for exact suite outcomes. CPU instructions, modeled frame counts, geometry-transfer sizes and PPU previews are **model evidence**, not measured FPS or full-system SNES emulator/hardware compatibility. Native audio SPC images were independently emulated using libgme in prior milestones; M19 does not modify their bytes. M19 reruns cartridge loader/transfer/combat tests. No actual console test performed. GBA PR102 native CI includes a real mGBA Missy cutscene smoke, not a complete game playthrough. The SNES remains a playable prototype, not the complete GBA engine. Structural art is precompiled, some objects are live, the editor is limited, full creator/world/household/constructive gameplay and most music are not ported. Do not promote draft work as final or claim all checks everywhere passed.
