# GodGuy Recovery Implementation Plan

> **For agentic workers:** Use superpowers:executing-plans to implement this plan task by task. Steps use checkbox syntax for tracking.

**Goal:** Recover the outstanding GodGuy work into current main and deliver freshly verified ports without losing newer content.

**Architecture:** Retain the existing shared C simulation and renderer, with DS/DSi and New3DS platform layouts. Reconcile #97 into #100's newer implementation and validate the real shared code.

**Tech Stack:** C11, Python asset tools, devkitARM, libctru, direct-hardware Nintendo DS runtime, GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-11-28-godguy-recovery-design.md`

## Global Constraints

- Preserve DS, DS-mode DSi, and New3DS-family ports and all existing content.
- Preserve save versions 11–14 and saved record sizes.
- Keep #100's 576-entry bestiary, empty-world simulation, reconstruction,
  relief logic, and DS globe memory reduction.
- Integrate into current main without force-pushing or replacing unrelated
  BORE changes. Preserve original PR ancestry.

## Review Focus

- WORLD-preview pixels must not overlap active row/button bounds.
- All supported globe radii must stay inside allocated tables.
- Empty or fully occupied towns must not produce phantom recovery events.
- Save/load and ordinary world progression must remain compatible.
- A newer remote main must be fetched and retained before the final push.

## Task 1: Recover PR #97 on current source

**Files:** `godguy/source/main.c`, `godguy/source/ggmenu.h`,
`godguy/pc_title_globe.c`, and continuation documentation.

**Interfaces:** Existing `uiWorld()`, `uiWorldPreview(int,int,int)`, and
`globeTables(int)` remain unchanged.

- [x] Add the original WORLD-tab pixel regression and native table checks
  to the current `pc_title_globe.c`, retaining its living-world tests.
- [x] Run the DS regression before production edits; expect the WORLD
  preview assertion to fail.
- [x] Merge #97 while keeping newer main logic, recover the WORLD globe,
  and use the checked integer squared radius for the preview radicand.
- [x] Run the globe/shared regression with undefined-behavior and bounds
  checking for DS, DSi16 and New3DS; expect all three to pass.
- [x] Inspect source-rendered WORLD/title captures at native resolution.

## Task 2: Correct scheduled civic recovery and empty-world announcements

**Files:** `godguy/source/main.c`, `godguy/pc_civic_events.c`, the existing
test runner and native/cinematic workflows.

**Interfaces:** Keep `eventTick()`, `eventDo(int)` and
`rebuildCaravan(void)` unchanged; share the existing 1,500-tick event
interval internally.

- [x] Reproduce three scheduled reconstruction events at ticks 1500,
  3000, and 4500 with four eligible towns. Expected beneficiaries are
  towns 1, 2, and 3; the baseline repeatedly repairs town 0.
- [x] Derive the reconstruction candidate rank from the event ordinal,
  retaining bounded scans, supplies, protected plots, RNG, and saves.
- [x] Exercise 40 scheduled events with four eligible towns on sparse
  maps; expect exactly ten deliveries per town on every layout.
- [x] Reproduce harvest, munchies, festival and golden-age announcements
  on an empty world. Require no civic notification without beneficiaries,
  while a cold snap still changes weather and reaches the journal.
- [x] Return from those civic handlers before notification when there
  are no eligible beneficiaries; preserve populated-world behavior.
- [x] Repeat civic events after the last resident dies both before and
  after the next census; expect no notification, sound cue or journal.
- [x] Run real-event regressions on DS, DSi16 and New3DS with bounds and
  undefined-behavior checking and add them to both build workflows.

## Task 3: Verify, integrate, and deliver

**Files:** Existing game test/build workflows and the release manifest.

**Interfaces:** Existing SDK build jobs and `package_port_candidates.py`.

- [x] Run `bash -o pipefail godguy/tools/run_tests.sh` and resolve concrete
  failures; record skipped optional probes honestly.
- [x] Run relevant cinematic, interaction and release-format checks.
- [x] Obtain an independent code review and resolve important findings.
- [x] Fetch main again, preserve any newer changes, and push verified
  commits to main with an ordinary fast-forward update.
- [x] Verify exact-revision native DS/DSi and independent New3DS jobs,
  reproducible New3DS bytes, and checksummed package creation.
- [x] Deliver the new package and record source, tests, audit result,
  and remaining hardware/runtime gates in the continuation notes.

## Additional failures found during verification

- [x] Reproduce the baseline monolith save rejection and visible-render
  invalid village index; preserve the legitimate monument sentinel while
  rejecting it on ordinary structures.
- [x] Verify real Raise Monolith, rendering, round-trip saves and corrupt
  ownership on DS, DSi16 and New3DS with sanitizers; obtain a narrow
  independent review of the save reader.
- [x] Isolate the pan fixture from story dialogue and rerun all four
  unchanged control assertions.

## Completion

Delivered build `65cd376c93497850037f83ca33a8b6df63b0df2f`; all three
native/package jobs passed in workflow `46222841575`. The final DS ROM is
byte-identical to the actual emulator-tested image, including cold-save
continuation and the 6,000-frame live run. See
`docs/GODGUY_CONTINUATION_2026-11-28.md` for source, package digests,
recovery decisions, verification evidence and remaining hardware limits.
