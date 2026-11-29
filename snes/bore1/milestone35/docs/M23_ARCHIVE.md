# BORE 1 development handoff — M23

**Scope:** BORE 1 and its ports only. BORE 2 excluded until the user explicitly changes direction. Current ROM is `SNES/BORE1_SNES_Milestone23_Interface.sfc`, SHA-256 `41bc5bbacb712775c970888abacca1d435c8f556400341f7bed4180b82368720`, 524288 bytes. Latest complete package: `BORE1_M23_GBA_SNES_Full_Package.zip`. Recovery: `BORE1_M23_Recovery_Source_Kit.zip`.

## M21–M23 changes and release evidence

- M21: three optional activities at town markers (cafe costs 2 jenes and increases food/rest; library free fun; fitness consumes rest/wash and increases fun), original GBA-derived wallpaper textures, dirty numeric/time HUD keys, relocated mission titles. Activities don't advance the campaign without a real goal. Existing save schema retained.
- M22: six original-swatch presets (classic, red, gold, green, blue, violet) saved in a checksummed extension; appearance palette bank 14 offset $7000. Camera rotation avoids 832 bytes of redundant HUD map transfer. Compact icons replace overlapping venue signs. Full GBA creator is not ported.
- M23: START+SELECT opens a native paused interface, up/down navigates, A confirms, B/START resumes. Eight rows: resume, save, day length, camera, appearance, music, furniture, campaign. Simulation pauses while native audio continues; furniture only at home; no saving, day/appearance/campaign changes during combat. Four tile-port writes for selection movement, zero idle writes/transfers. Darker HUD retains original meter palette semantics. The menu data lives at bank 15 $E600. Status table relocated to bank 14 $F300 (47x64 bytes), below the bank boundary, after appearance palettes; bank selector explicitly restored to 0 following status DMA. Bank zero now has 5080 bytes free (M22 2920; first M23 attempt 2084). The first M23 verifier correctly rejected that loss of space; relocation fixed it without weakening tests.
- Full verification: 23/23 modeled suites passed; 12,607 modeled frames; 20,213,158 modeled instructions; SHA match to deterministic build, SNES checksum, unchanged resident audio and all 18 GBA cartridge/patch files byte-for-byte checked against M20. Four SPC files independently played in libgme; no SNES full-system boot/hardware verification. See `verification/M23_VERIFICATION.json`, `M23_TEST_LOG.txt`, `M23_SPC_PLAYBACK.txt`, `M23_CONTINUITY.json` and `ROM_SHA256.txt`.
- Rebuild from `source/snes`: `python build_milestone23.py ../../SNES/BORE1_SNES_Milestone23_Interface.sfc`; `python verify_m23.py ../../SNES/BORE1_SNES_Milestone23_Interface.sfc`; `python verify_m7_audio.py`; `python render_m23_preview.py ../../previews`. New single-feature tests: `test_m21_expansion.py`, `test_m22_appearance.py`, `test_m22_venue_art.py`, `test_m23_interface.py`. The full verifier checks current candidate against all previous regression expectations. Retain source and art/audio inputs; no external download required for SNES build.

## Winner V9 audio project

The latest studio render is `Winner_Studio_Rebuild_V9_Drum_Depth.flac` (6:21.841, 127.5651245 BPM, swing 0.6202292). Original project `Winner(2).koala` SHA-256 `98ab503f5e2ff1c0712c5c8a7ffd67bbf56e9f6f79e65b75a045685afbc62b5b` is preserved. V9 source kit `BORE1_Winner_V9_Stereo_Source_Kit.zip`, V7 source kit `BORE1_Winner_V7_Source_Kit.zip`, and V9 instrumental MP3 are available in the user's Library. The V9 version is a rendered studio arrangement, not a saved V9 Koala note-level project. `source/winner/export_koala.py` produces the V9 editable sectional clip version using its exact full mix and matched instrumental. Lead/mix difference is not a clean isolated vocal stem. Verify actual in-app loading with Koala; no claim of tested playback or original individual note editability. Never overwrite original project or claim the export is the source build of either GBA cartridge. No new GBA soundtrack patch made in M23.

## Remaining priorities

Port full dynamic walls/build-and-buy mode, larger explorable environments, full character creator and household simulation. Revisit gameplay UI for a GBA-like map, portrait and context menu, and verify SNES performance on a full emulator before reporting FPS. Resolve GBA branch integration only after audio parity and build tests; preserve the two verified variants and BPS patch pairing. Improve music from authentic source; do not confuse V9 studio master and ROM versions. Carry this handoff through each chat and save the next checkpoint.

---

## Previous M20 handoff (historical; superseded where the above differs)

# BORE 1 development handoff — M20

**Date:** November 27, 2026 (US Central). **Scope:** BORE 1 and its ports ONLY until the user changes that direction. Do not modify or package BORE 2. This handoff is a factual checkpoint, not a claim that all port features have shipped.

## Resume in a new chat

1. Retrieve `BORE1_M20_Recovery_Source_Kit.zip` from the ChatGPT Library (or extract `source/`, `docs/`, and `verification/` from `BORE1_M20_GBA_SNES_Full_Package.zip`). Do not rely on `/tmp` or prior chat state. The source kit includes all SNES build modules and resident music inputs. Extract into a fresh working folder and keep the previous package intact.
2. Read this document, `ENGINE_ARCHITECTURE.md`, `NEXT_STEPS.md`, `BUILD_AND_TEST.md`, and `verification/M20_VERIFICATION.json`. Review `verification/ROM_SHA256.txt` before replacing any ROM. The full package contains the two separate GBA variants with their matching seven BPS expansion patches. The smaller source kit is not a full ROM package.
3. Rebuild M20, compare its SHA-256, and run its full regression suite before editing. Preserve the previous milestone builder as a reproducible baseline; create the next numbered module. Prefer using a fresh working copy of the package.
4. The user wants ongoing substantive improvements, not just planning or status reports. Deliver the ROMs only after verification, clearly distinguish actual results from outstanding checks, and include an updated handoff in each package. Use Superpowers test-first/debug/verification workflow. The visual target is the existing GBA game, not a new unrelated pixel-art style.

## Current deliverables and GitHub state

- SNES: `BORE1_SNES_Milestone20_GBA_Furniture.sfc`, 524,288 bytes, SHA-256 `6bc93f242750c192a29e0c436776907eb9cb2539d3ce2b821e162fdf0af468f5`. M19 baseline SHA `596f6bba3e70df6a2d0e1ee4e28591454901d54185977e7eaa447e251abc502e`.
- GBA V15 soundtrack-preserving ROM: `GBA_V15/bore.gba`, 28,704,768 bytes, SHA-256 `bd42c952b939e311da9d9f454d640a7b096c0eb41217e55ec254aa0b212f4545`; full/base cartridges and seven patches. Binary timing patch, not a source rebuild. Preserves V14's enhanced songs/meter. See the content-lock manifests and pacing tools.
- GBA native source build: `GBA_Native_PR102/bore.gba`, same cartridge length, SHA-256 `aba8e3d30ab1851428e1a942159fe56bf22580f681cdf036ddd9bafdb6a58cfe`; source commit `899950681bfc4ab324ed4e110522c6a59e3285cc` in `masong0508-lab/bore-gba`; [PR #102](https://github.com/masong0508-lab/bore-gba/pull/102); [CI run 46091754489](https://github.com/masong0508-lab/bore-gba/actions/runs/46091754489) passed as checked in the prior turn. Full GBA native soundtrack equivalence with V15 is NOT established. Both variants are deliberately kept.
- [PR #101](https://github.com/masong0508-lab/bore-gba/pull/101) head `9222d1592c86dab3c293dc7dd055d8a0f5df9fc4` contained balanced stereo jukebox meter work; previous exact-head CI run 46084152005 passed; at last inspection branch had conflicts with main. Refresh status before trying to integrate. Do not merge unrelated work or claim a local ROM is reproducible from GitHub if it is not.
- SNES M20 runtime is distributed here as source and generated ROM. It is not assumed to exist on GitHub. GBA repository also contains GodGuy; avoid mixing its changes with BORE.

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

| M20 | Original GBA textured box furniture rasterizer and source geometry for fridge, bed, shower, sofa, table; four additional RGB555 OBJ palettes, 20 source-derived views, table camera rotation, four fixed furniture collision cells. 17/17 original source sprite payloads match each of both GBA ROMs. All 19 model suites pass; 684 furniture placement/view bounds checks. |

## M20 exact verification and choices

- `gba_furniture_art.py` ports the source texture, face raster, painter ordering and outline logic from GBA `source/itembake.h`, `simart.h`, `decorart.h`, `itemids.h` at PR102 commit. `verify_gba_furniture_source.py` independently finds the complete opaque-span payload for the 17 originally baked rotations in each of the two GBA ROMs (34 matches). The GBA only bakes a single table view; the other three are derived rotations, not copied original assets. Source payload matches occur before SNES scaling; no pixel-for-pixel screen equivalence claim.
- Source projected sprites are 21×38; SNES uses 3/4 nearest-neighbor scaling (GBA 8:4 → SNES 6:3). Scale and front-foot anchoring are intentional adaptations. Existing fixed fixtures remain at `(6,9)`, `(23,9)`, `(6,18)`, `(22,18)` and now block movement at those logical cells. Existing adjacent-action marker cells and save layout stay unchanged. Pet art is unchanged; it becomes a solid object cell. Existing saves on an occupied cell can move out; future save normalization is a possible follow-up.
- Four OBJ palettes 3–6: fridge, shower, bed, combined sofa/table. The editor highlights sofa and table with palette 2 using corresponding index colors. Table slots 110/72/74/76 by camera; they use previously unused home OBJ tile slots. GBA source RGB555 reference: 2,118 of 2,355 nontransparent scaled pixels represented exactly; weighted quantization error 90,316 → 1,045 when mapping the *same source pixels* to the old scenery palette versus new palettes. This is not a whole-scene image similarity or FPS metric. Native OBJ page stays 8 KiB and no large upload on normal movement; 128 extra CGRAM bytes written only at lighting changes. No new save fields.
- `build_milestone20.py` preserves the M19 builder, uses a transform and replaces the home OBJ art page; all GBA builds, BPS patches and SNES resident audio are unchanged. M20 bank-0 code/data end `$FDAA` (next safe work should relocate data/code to another bank before expanding).
- Tests: `verify_m20.py` 19/19 suites, 12,231 modeled frames and 19,876,066 CPU instructions; 264 home collision cells; 684 furniture-placement bounds combinations; 24 scene perspectives; 4 native soundtrack transfers; independent rebuild identical. `verify_m7_audio.py` independently played the four unchanged SPC files using libgme; not integrated console audio evidence. See reports and SHA256.

## Limits and evidence

Read the included verification report for exact suite outcomes. CPU instructions, modeled frame counts, geometry-transfer sizes and PPU previews are **model evidence**, not measured FPS or full-system SNES emulator/hardware compatibility. Native audio SPC images were independently emulated using libgme in prior milestones; M20 does not modify their bytes. M20 reruns cartridge loader/transfer/combat tests and independent libgme SPC checks. No actual console test performed. GBA PR102 native CI includes a real mGBA Missy cutscene smoke, not a complete game playthrough. The SNES remains a playable prototype, not the complete GBA engine. Structural art is precompiled, some objects are live, the editor is limited, full creator/world/household/constructive gameplay and most music are not ported. Do not promote draft work as final or claim all checks everywhere passed.
