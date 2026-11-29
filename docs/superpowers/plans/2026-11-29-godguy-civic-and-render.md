# GodGuy civic ledger and rendering implementation plan

Spec: `docs/superpowers/specs/2026-11-29-godguy-civic-and-render-design.md`

## Global Constraints

- Work from `d681466ce4334a42e0f0b77f10bbe43b49c71952` in the fresh main checkout. The user explicitly authorizes direct pushes to main and continued implementation; do not open another PR or pause for routine approval.
- Preserve all existing content, save layouts, deterministic simulation, and unrelated BORE work.
- Shared UI stays within 256×192, retains six World tabs, and preserves original Survey/menu return and pause behavior.
- Rendering optimizations must produce identical pixels; UV optimization must also produce identical depth and use at most approximately 11 KiB of 3DS-only table storage.
- Work areas are assigned explicitly. Use contextual patches for `main.c`; never rewrite the file wholesale while another task owns a different region.
- Do not commit generated audio/film assets or local profiling outputs. Root coordinates final staging, commits, workflows, publishing, and delivery.

## Task 1: Connected civic ledger and usable city aid

Own `godguy/source/ggmenu.h`, `main.c` UI/navigation/field-action regions (not `zCrit`), and `godguy/pc_field.c`.

1. Extend real UI harness tests before implementation for city → kingdom → culture → kingdom → capital with sparse kingdom slots. Exercise independent/invalid/fallen ownership and missing/dead/transferred capitals.
2. Append city Kingdom, Issue Rations, Request Relief rows and kingdom Capital/Culture Tree rows without reordering prior actions. Reuse existing ration and relief mechanics with explicit eligibility guards and visible feedback. Keep food/stock/stats/sound consistent between map and ledger ration use.
3. Add correct slot/ordinal mapping and Culture key/touch return. Preserve Survey context through sublinks without reopening `menuOpenPage`; consume action keys so they cannot toggle the game pause state.
4. Cover real key and touch activation, held touch, normal/large/huge target layout, feedback clearing, running/paused Survey return, no camera/power/story mutation, action eligibility/cost/caps, and existing save round-trip behavior.
5. Run the field harness in DS, DSi16, and New 3DS layouts and meaningful existing civic/save/UI gates. Report commands, red/green evidence, changed paths, and limitations in the task report. Do not commit or push.

## Task 2: Remove unused close-up sprite work

Own only `zCrit` in `godguy/source/main.c` plus `godguy/pc_zoom_perf.c`. Do not modify UI/navigation regions.

1. Before implementation, add a meaningful comparison against the old renderer and a count proving the unused legacy sampling exists. Cover all eight citizen races, gait phases, sizes 4/8/16/32, screen-edge clipping, animals, and status/decorations.
2. Compute citizen race once; skip the 64 legacy sprite samples only for the detailed citizen branch. Preserve all draw order and output.
3. Verify byte-identical output and removal of unused calls, alongside existing terrain/VRAM zoom guards in all three logical layouts. Keep test instrumentation out of release code where feasible.
4. Report red/green evidence, exact eliminated work, changed paths, and limits. Do not commit or push.

## Task 3: Exact UV division optimization

Own `godguy/3ds/mesh_raster3d.h` and a new focused `godguy/pc_3ds_mesh_division.c` harness. Root owns workflow/test-runner edits.

1. Add exact quotient and framebuffer/depth comparison tests before implementation. Include signed extrema safely, zero/negative numerators, every table divisor and representative boundaries, correction cases, larger inverse fallback, cold initialization, clipped/transparent textured triangles, and both quality levels.
2. Implement a bounded exact reciprocal lookup with multiply-high plus one-step correction, using the same divisor factor for U/V. Preserve signed division truncation and avoid signed overflow. Initialize outside the fragment loop and keep standalone call safety. Keep the state local to 3DS rendering.
3. Compare the 16 art-tour and 75 cinema-capture images to the read-only baseline directories `/tmp/godguy-render-profile.dQvSKs` and `/tmp/godguy-render-capture.7aUjTK`. Compare deterministic metrics excluding host timing. Run focused math and mesh sanitizer gates.
4. Inspect generated ARM code if available to verify the eligible pixel path avoids software division. Report table size, exact comparisons, test commands, host-only timing context, and limitations. Do not commit or push.

## Task 4: Integration, review, builds, and delivery

Root owns workflows, test-runner wiring, docs, asset setup, and final integration. Generate required assets locally, establish relevant baselines, and wire new harness into native/host CI. Review task diffs and have an independent reviewer inspect the completed combined change. Fix concrete material findings, verify preservation and clean staged scope, and publish one tested source batch to the latest main without force.

Wait for the exact native build and standalone cinematic run, inspect their outcomes, verify released binaries and manifests, and prepare the updated all-ports bundle. Where feasible run the released DS ROM in the known emulator setup to check play, sound, and saves. Record actual evidence and explicit unverified hardware limits, save the deliverable, and update continuation notes. Do not report old build results as validation of this pass.

## Review Focus

- Sparse kingdom identity versus dense Culture selection, including absent/transferred capital.
- Action-key leakage or nested navigation losing Survey's original pause/back context.
- Ration/relief resource creation, visitor feeding, disabled laws, empty cities, or duplicate touch activation.
- Signed reciprocal correction, INT_MIN handling, table initialization, inverse fallback, and framebuffer/depth equivalence.
- Citizen branch clipping, shadow/decorations, animals, and preservation of small-zoom legacy output.

## Completion — 29 November 2026

All four tasks are complete. Source and review fixes were pushed directly to
main in `96238cf156b4bbcc3cdbc4904283145f7e65bb0f`, preserving intervening
BORE M39 commit `6db089eb824dcb881a930a024fbd7375a531a505`.

- Civic navigation and aid passed real-input and UB/bounds checks in all
  three target host layouts. The final reviewer found a bitmap-camera
  overwrite in Go There; the fix and Close/Micro/globe regressions passed.
- Citizen rendering matched 768 complete framebuffer fixtures per layout
  across four layouts and eliminated 18,432 unused samples in detailed
  fixtures without changing fallback sampling.
- Raster math passed 1,604,914 signed comparisons, exact RGB/depth checks,
  91 identical images, and 56 identical deterministic CSV rows. The table
  occupies 10,924 3DS-only bytes. ARMv6K compiler inspection confirms the
  eligible software divisions are replaced; physical-console speedup is
  unmeasured and the x86 high-detail host median increased 4.7%.
- Independent task and combined reviews are approved with no important
  unresolved findings. All 81 powers, 576 bestiary entries, media, save
  layouts, and prior game corrections were preserved.
- Native workflow `46285355230` and standalone cinematic workflow
  `46285355224` succeeded. Both independent New 3DS SDK builds matched.
  All three playable and seven experimental released binaries passed
  checksum/format checks.
- The exact released DS ROM passed fresh-save cold Continue and a
  previous-release cartridge-save upgrade. Each ran 6,000 further frames
  with moving video/audio and a valid new autosave. Save bytes were identical
  at cold load; identity and chapter progress remained intact. No emulator
  savestates were used. Required game screenshots were visually inspected.
- `GodGuy-2026-11-29-All-Ports-96238cf156.zip` was saved for delivery with all
  ten binaries, upstream metadata, checksums, runtime evidence, and captures.
  Its SHA-256 is `0558db18faabcfcd6101f0f9d11261562ea30d5b09bb0d091df5905ca617e47e`.

Full build links, release identities, measured limits, and continuation
instructions are in [the continuation record](../../GODGUY_CONTINUATION_2026-11-29.md).
The final follow-up commit changes documentation only; the delivered game
remains the exact source built and tested at `96238cf156`.
