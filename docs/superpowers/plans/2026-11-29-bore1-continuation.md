# BORE 1 Construction and Save Continuity Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox syntax for tracking.

**Goal:** Continue BORE 1 with a coherent SNES construction workflow and verified GBA goal persistence.

**Architecture:** Add M37 as a wrapper over the immutable M36/M35 builders.
Use the existing emitted-instruction and Snes9x harnesses. Keep GBA save changes
within the existing C architecture with explicit legacy handling.

**Tech Stack:** Python, native 65816 emitters, C, GCC host tests, Snes9x and GitHub Actions/devkitARM.

**Spec:** `docs/superpowers/specs/2026-11-29-bore1-continuation-design.md`

## Global Constraints

- Scope is BORE 1; preserve GodGuy and the recovered 401-file M35 source kit.
- Push verified work directly to main; no force updates or branch deletion.
- Preserve six SNES songs, 30 SNES voices, 54 original GBA voices and seven expansions.
- Do not import Earth or Sunman Sunrise.
- SNES stock remains 4 MiB and SA-1 8 MiB; mapper, SRAM and non-code banks unchanged.
- Preserve earlier save compatibility and current earned progress.

## Review Focus

- Leaving construction after free panning must not run the automatic focus path.
- A blocked footprint must change neither terrain nor the lot table.
- Moving a footprint at the 16-cell and 24-cell town boundaries must not write outside the map.
- SRAM startup and goal writes must preserve each other's records and legacy family data.
- Lots 15, 16, 31, 32 and 47 must not alias or invoke oversized shifts in goal logic.

## Task 1: SNES M37 construction feedback and continuity

**Files:** Create `snes/bore1/milestone37/build_milestone37.py`, `test_milestone37.py`, `verify_m37.py`, `README.md`.

**Interfaces:** `Stock.build()` and `Enhanced.build()` return `(rom, labels)`;
builder `--out-dir DIR` writes `bore1-m37-stock.sfc` and `bore1-m37-sa1.sfc`.
Verifier accepts the existing nine group names and `--out-dir`, writing
`m37_<group>.json`. WRAM construction status at `$0169` uses 0 ordinary,
1 valid footprint, 2 full town, 3 edge, 4 occupied, 5 water, 6 road, 7 built.

- [x] Write controller/emitted-instruction tests for preserved atlas selection,
  zoom and pan after B/Y/START; footprint preview and reasons; failed placement
  immutability; valid nine-cell placement; no stale preview after brush/move.
- [x] Run tests against M36 (`--red`) and record the expected failures.
- [x] Implement shared placement validation, a bounded 3 by 3 preview, a visible
  status row, and nine-cell redraw on construction. Ordinary cursor initialization
  remains (0,0)/grass. M36 palette-transition fix remains applied.
- [x] Run new tests and all nine inherited groups for stock and SA-1. Confirm
  original asset banks, save format, mapper and original file hashes unchanged.

## Task 2: GBA persistence defects

**Files:** `source/goals.h`, verified save-layout dependencies as needed,
`tools/test_skategap.py`, focused save/goal regression coverage.

**Interfaces:** Existing `tgSeen`, `tgDone`, `tgGap`, `gpDone` and goal-screen
callers keep their behavior and payouts. Move the SRAM boot-probe backup to
4880–4883 (after settings and before options), retaining valid legacy `SK`
backup compatibility. Use 48-bit byte masks (six bytes each) for all 48 lots,
retaining three towns per ledger and independent LRU order: new goal block
6800–6898 (99 bytes), gap block 6899–6925 (27 bytes). Import valid original
`GV`/`G2` blocks without writing over their bytes or the `FY` compatibility
annex. Use explicit new version tags and bounds/checksum checks. Independent
provenance at 4884–4887 distinguishes published new ledgers from stale bytes
left by a larger household that an earlier game already resaved as `HD`.

Current `HD` household maximum ends before 6800, but some valid historical
households are larger. They must be decoded from their source and emitted as
the existing current format before writing these new ledgers. No raw legacy
household import may overwrite 6800–6925: cover active startup, household-slot
load, player-family chunk load and backup restoration. Reuse the existing
household conversion semantics; do not add a new reduction of household
content. Add compile-time bounds between current household maximum, both goal
blocks and relocated lineage at 7000. Changes to `source/house.h`, `source/slots.h`,
`source/savegame.h` and the actual backup owner are allowed only for this
import/compatibility requirement.

Bank restore must validate the complete source, including member fields,
before writing live look/save bytes or removing the source record. Preserve
loaded floor assignments through the final bank-switch save and a restart,
with the multifloor option both on and off.

- [x] Reproduce boot-backup/goal overlap and high-lot reward loss with production
  functions and the real 48-lot limit; document exact safe storage and migration.
- [x] Add regressions for first/last lots, duplicate reward suppression, old save
  import, checksum rejection, boot-probe backup preservation and family annex.
- [x] Implement the smallest compatible storage fix and bounded mask operations.
- [x] Run gap/UI tests and the GBA workflow's relevant host suites.
- [ ] Use exact-commit GitHub devkitARM builds to verify full/base/creator ROM
  and original voice integrity as part of Task 4's delivery gate.

## Task 3: Preserve full family lineage without crossing neighboring records

**Files:** `source/famtree.h`, shared `SL_LN_OFF` definition in `source/slots.h`,
new `tools/test_lineage_save.py`.

**Interfaces:** `lnLoad`, `lnSave`, `lnClear` retain all 12 records and existing
family behavior. Relocate the 389-byte maximum record from 7100–7488 to
7000–7388, below the stash at 7440 and above the expanded gap ledger. Keep
valid legacy LN records readable; load into existing RAM before writing the
overlapping destination. A new record version and the independent marker at
7389–7390 prevent ambiguous imports. Load lineage during startup after active
household conversion and before ordinary Continue can write the old tail.

- [x] Reproduce a full 12-record save overwriting the neighboring stash and
  expansion bytes using the real production lineage functions.
- [x] Add tests for valid legacy migration and reboot, current corruption,
  persistent new-player clear, all 12 records and untouched neighboring data.
- [x] Implement bounded relocation and import. Avoid reimporting stale legacy
  records after clearing or corrupting a recognized current ledger. Use the
  actual stash boundary, not the later life-statistics boundary, in assertions.
- [x] Run the new production-code regression and integrate with Task 2's safe
  household imports.

## Task 4: Integration, emulator evidence and main delivery

**Files:** `tools/build_bore1_release.py`, `.github/workflows/bore1-snes.yml`,
`.github/workflows/build.yml` as needed, `CURRENT_BUILD.md`, `AGENTS.md`,
`docs/BORE1_MILESTONE_INVENTORY.md`, M37 Snes9x smoke extension.

- [x] Integrate M37 release output while retaining original M35 reproduction and
  M36 code dependency in source kits; run new and inherited regressions.
- [x] Exercise visible construction feedback, return context and save continuity
  in pinned Snes9x for stock NTSC/PAL and experimental SA-1 NTSC.
- [x] Review combined diff independently; fix actionable findings and verify.
- [x] Update handoff with local test evidence, hashes and remaining work.
- [ ] Commit and fast-forward push to freshly checked main.
- [ ] Confirm exact-commit GBA and SNES workflow results and provide build links.

## Execution record

- Baseline main: `5fa83381b6f721ef0f0929ba8d74718f6706bfda`; no open PRs.
- Baseline M36 visible-menu regression: 2 tests passed (stock and SA-1).
- Existing remote GBA and SNES workflows passed for the baseline.
- Implementation proceeds under the user's standing continuation/main policy.
- Independent GBA and SNES file ownership permits parallel work; root owns
  shared release/workflow/handoff files and the final integration.
- GBA reproduction executes production `flCmd`, `svInit`, `svBk` and goal code:
  tape completion destroys the old `SK` tag, reboot changes probe bytes and
  invalidates the goal checksum. Lots 16/31 repeat payouts; lot 32 triggers
  undefined-shift detection. The earlier family overlap is a legacy-read path.
- GBA storage ruling: protect large legacy imports before using 6800–6925;
  unchecked placement in an apparently free current-household gap is unsafe.
- Additional proven collision: the 12-record lineage exceeded its actual free
  range and entered stash/expansion storage. Relocate it to 7000–7388 with a
  versioned legacy import; Task 2's shared constant is the only shared edit.
- SNES final local verification: seven focused tests, all nine inherited groups,
  and pinned Snes9x stock NTSC, stock PAL and SA-1 NTSC passed. A fresh process
  continued the newly constructed residence in all three configurations.
- Independent SNES review closed two regression gaps: observe every PPU write
  before bounds checks, and execute inherited menu cases against M37 itself.
- Whole-change review reproduced additional migration hazards in ordinary
  Continue, stale large-household tails and the bank's final save/rejection
  paths. The GBA tasks include these repairs before direct-to-main delivery.
- Final source review accepted those repairs and authentic PR26 family-life
  household/bank compatibility, verified against the historical writer.
- Final combined local regression passed for gap/UI, 48-lot goals, boot
  migration, real bank restore, all eight lineage scenarios, flash polling,
  life pacing, personality saves and expansion journaling. Normal and creator
  host syntax checks passed. Hosted cartridge and release checks are the
  remaining delivery gate and must be verified on the pushed commit.
