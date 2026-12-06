# GodGuy Field Hospital and Zoom Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox syntax for tracking.

**Goal:** Add functioning all-port Field Hospitals, accurate city health information, and exact Close/Micro scanline reuse.

**Architecture:** Reuse the existing construction preview, saved map and creature records, and village schedule. Append one building ID and one blueprint; derive service from live tiles. Optimize only repeated bitmap terrain expansion with existing pixels as oracle.

**Tech Stack:** C, integer shared simulation, DS shim host harnesses, devkitARM native CI, existing New 3DS software mesh.

**Spec:** `docs/superpowers/specs/2026-12-06-godguy-hospitals-and-zoom-design.md`

## Global Constraints

- Start at fresh main `586f5e07adfcd5342e8da233f7adcf1b7dfc79ac`; retain concurrent BORE work. Direct-to-main publication is authorized. Root owns commits/pushing/build publication.
- Retain all existing powers/favorites, 1,624 species, 576 bestiary entries, 600 item slots, 46 achievements, four field modes and six civic tabs.
- Append `B_WARD` and append FIELD HOSPITAL after the existing fifteen construction choices; do not renumber prior saved IDs or change existing construction costs.
- Keep v14 writes/v11–14 reads, all raw record layouts/trailers and previous content/media. Older binaries need not read new ward tiles; disclose that boundary.
- Hospital construction costs 48 stock and preserves 40. Treatment is at most three distinct residents per city turn, costs two per affected resident, preserves 40, reaches six tiles from a ward, and heals up to 12 HP plus existing Clinic condition cures.
- Use the existing 640-tick city schedule outside the Growth gate, no simulation RNG, no new persistent fields, dynamic allocation or planet-wide scans.
- Preserve 256×192 shared UI, original actions/input and Survey behavior, native DS stack reserve and terrain VRAM guard.
- No generated media, profiling output or ROM binaries in source commits. Root handles generated build prerequisites and final delivery.

## Review Focus

- A town is conquered, replaced, starved of supplies or loses its last resident between preview and release: no silent new payer or partial build.
- Foreign paving, a blocked landing, map-edge rotation or overlapping wards: no property overwrite, duplicate treatment or reserve violation.
- Loading a sick world with Growth off or immediately using Clinic: truthful live SICK count without changing legacy mood state.
- New ward art must reach normal/bitmap/3D render paths and load validation; original IDs/art/record sizes remain unchanged.
- Vertical clipping, camera offsets and overlays must not make scanline copies overwrite later terrain or leak creatures/ghosts into repeated rows.

### Task 1: Functional Field Hospital, health UI and native art

**Files:**
- Modify `godguy/source/building_types.h`, `construction_plans.h`, `gfx2.h`, `main.c` construction/care/UI support regions, `ggmenu.h` city status/help.
- Modify `godguy/3ds/mesh_settlement3d.h` and `explore3d.h` for ward geometry/height; touch mesh-world integration only if required.
- Create `godguy/source/settlement_care.h` if a focused shared care module keeps main integration small; include after village lookup dependencies.
- Create `godguy/pc_hospital.c`; extend existing graphics/field/save harnesses only where needed for actual integration coverage. Do not modify `zDraw` terrain expansion or `pc_zoom_perf.c`.

**Interfaces:**
- Consumes existing `ggPlanCheck`, `ggPlanCommit`, `vilAny`, `vilNear`, `maxHp`, disease macros, real input loop and save functions.
- Produces appended `B_WARD`, `GG_FIELD_HOSPITAL` recipe; `ggWardCareTick(int v)` and a live selected-city health/ward query, with return types chosen to fit existing style.
- Existing `constructionPlan` and `constructionFinish` remain the preview/release entry points. Use transient identity binding for hospital proposals only. Root's new CI calls `pc_hospital.c` in three host layouts.

- [x] **Step 1: Write behavioral regressions and demonstrate the failures.** In `pc_hospital.c`, first reproduce stale SICK after Clinic and after loading with Growth off; exercise actual ledger display/query. Add construction-choice preservation and new-project expectations before implementing. Record actual failure output, not missing-header errors.
- [x] **Step 2: Implement the exact recipe and safe funded construction.** Use the spec's five-row plan and landing, all rotations/Auto, full proposal/owner/resident/stock revalidation, unchanged old modes, once-only charge/stat/sound. Show concise cost and failure feedback. Test unchanged whole maps/stocks on each failed release, including a replacement/conquered owner and foreign reused pavement.
- [x] **Step 3: Implement bounded scheduled care and live illness information.** Test actual schedule with Growth off, three-distinct cap across overlapping wards, reserve boundaries 40/41/42/46, dead/foreign/outside/missing residents, ruined/flooded/unowned wards, healthy no-op, `maxHp` clamp, preserved unrelated status bits, and no RNG/power-use changes. Preserve Clinic's free behavior. Test save/reload and care resumption using unchanged v14 layout plus existing legacy loaders.
- [x] **Step 4: Implement and capture real ward art.** Add shared tile and zoom appearance and a grounded New 3DS mesh. Cover all eight shared race palettes, valid nonempty near/medium mesh with bounded part count and matching height/collision. Preserve previous art and existing tile cache bounds. Save actual UI/map/3D screenshots under `/tmp` for root review.
- [x] **Step 5: Verify in target host layouts and self-review.** Run hospital and relevant field/save/graphics suites with DS `-DGG_MAXC_TEST=12000`, DSi16 and New 3DS. Use UB/bounds for new mechanics, stock/save and input. Existing `pc_tick` baseline flags must retain seed 777 `d0ba88cfb1074830` and seed 7 `9ad2ba7c8c366e05` without wards. Report exact commands, failure/pass evidence, files, images and remaining limits. Root owns broad CI; do not start unrelated full audio/film suites or commit.

### Task 2: Exact scanline reuse in Close and Micro

**Files:** Modify only `godguy/source/main.c` detailed terrain loop in `zDraw` and its test-only work counter, plus `godguy/pc_zoom_perf.c`.

**Interfaces:**
- Consumes the existing completed `gbuf` row and clipping bounds, `legacyTerrain` oracle and zoom test macros.
- Produces byte-identical terrain/overlay output and test-only expansion counts of 84/42 for 168 in-map rows. Adds no runtime buffer/state.

- [x] **Step 1: Add failing work-count coverage before the optimization.** Verify the old loop expands 168 rows in both detailed zooms, then assert 84 and 42 after optimization. Extend exact framebuffer comparison to partial-tile camera offsets and all map edges, buildings including the ward, creatures, boats, construction ghosts and clipped artificial view states. Keep instrumentation out of release builds.
- [x] **Step 2: Reuse the completed row within each existing source-art row group.** Copy only to valid subsequent output rows before overlays; do not change tile resolution, tint, VRAM behavior, cadence or other zoom modes.
- [x] **Step 3: Verify all four configurations and measure.** Run `pc_zoom_perf` in DS, DSi16, big-map and New 3DS with bounds/UB checks and existing citizen/terrain/upload guards. Compare uninstrumented current and optimized `zDraw` through interleaved fixed-fixture runs; report medians, equal pixels/work counts and desktop-only scope. Do not commit.

### Task 3: Integration, preservation, review and release

**Files:** Root owns `.github/workflows/godguy-nds.yml`, `godguy/tools/run_tests.sh`, `godguy/README.md`, `godguy/PORT_RELEASE_QA.md`, and `docs/GODGUY_CONTINUATION_2026-12-06.md`, plus plan status.

- [x] **Step 1: Wire the new hospital regression into shared host/native CI.** Match existing shipping DS, DSi16 and New 3DS flags and generated assets; keep original required tests intact.
- [x] **Step 2: Complete independent task and final combined reviews.** Resolve material findings, inspect actual art captures, verify old content/media/index/layout preservation and run the remaining relevant integrated gates once.
- [x] **Step 3: Publish the reviewed source to the freshest main.** Fetch/reconcile unrelated concurrent changes, use a non-forced expected-head update, verify exact tree/source identities and retain previous release evidence.
- [x] **Step 4: Build and deliver.** Verify exact-source native and cinematic workflows, ROM formats/checksums and packaging. Where emulator setup is available, exercise the actual released DS binary and an old cartridge save. Deliver all candidates with correct platform/experimental labels; record exact results and unverified limits in continuation docs, then push that completion record to main.

Completed source: `4dae7e0c2a469bddae5cdef5adca5bf304abfd77`. Native packaging
run `47712869246` and standalone cinematic run `47712869281` passed. All ten
candidate images were verified; the actual released DS ROM passed fresh
save/cold Continue, a previous-release cartridge-save upgrade, two 6,000-frame
soaks and detailed-view/panning replay. The combined download and its exact
checksum are recorded in `docs/GODGUY_CONTINUATION_2026-12-06.md`. Completion
changes documentation only; game code and native workflow inputs are unchanged.
