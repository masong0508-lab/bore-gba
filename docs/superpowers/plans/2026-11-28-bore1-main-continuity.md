# BORE 1 main continuity implementation plan

> **For agentic workers:** Use superpowers:executing-plans for the integration and focused independent workers for verification. Keep completed evidence here and in CURRENT_BUILD.md.

**Goal:** Put the complete recovered BORE 1 M35/M36 source chain and the latest GBA fixes on main, with reproducible builds and no lost content.

**Architecture:** Continue current GBA from main and SNES from the recovered M35 source. Preserve historical sources byte for byte, implement M36 through a separate builder, and run both instruction tests and a real SNES emulator before delivery.

**Tech stack:** Python 3, native 65816/SPC700 emitters, GBA C/devkitARM, GitHub Actions, pinned Snes9x libretro.

**Spec:** The user's instruction to continue BORE 1 and every existing port, retain all prior content, reconcile pull requests, and push verified changes directly to main; CURRENT_BUILD.md and docs/BORE1_MILESTONE_INVENTORY.md hold the recovered design.

## Global constraints

- Scope is masong0508-lab/bore-gba, BORE 1 GBA and SNES. Other games in this repository are outside this pass.
- Preserve every original M35 source-kit byte and the two historical GBA variants with their own 14 expansion patches.
- Retain 54 original GBA voice clips, six native recovered SNES songs, 30 SNES voices, and the fast original Tree-Age arrangement.
- Do not add Earth or Sunman Sunrise. Keep the separate M5–M10 native line as historical parallel work.
- Use normal fast-forward pushes to main and inspect any concurrent new commits before retrying. No force pushes or deletions of recovery branches.
- Record actual validation limits. The SNES port is not full GBA parity and SA-1 remains experimental.

## Review focus

- A new player must see the neighborhood selector after graphics-bank changes, rather than a black screen.
- Fresh-process Continue must restore the same home, town, player and saved land edits.
- The release must contain the recovered artwork/audio and retain newer GBA gameplay fixes.
- Newly built GBA full/base cartridges must retain all original voices and matching expansion patches.
- A clean checkout must contain every script and asset referenced by CI and reproduce the release; historical evidence must not be reported as a fresh run.

## Task 1: Preserve and reconcile sources

- [x] Verify live main and all open PRs; #83, #98, #101–104 are merged. GodGuy #97 subsequently merged as well; refreshed main `039b9ee` has no open PRs.
- [x] Continue main f3bd85b through existing recovery checkpoint ca84633 in an independent checkout.
- [x] Copy the unfinished recovery source tree and audit all 401 files, nine period kits and 23 early kits against the original manifests.
- [x] Commit the complete recovered source tree, inventory and entry-point instructions.

## Task 2: Complete the M36 menu fix and native verification

**Files:** snes/bore1/milestone36/build_milestone36.py, test_milestone36.py, verify_m36.py, smoke_snes9x.py; tools/build_bore1_release.py; .github/workflows/bore1-snes.yml.

- [x] Write test_milestone36.py to navigate actual emitted instructions, assert the neighborhood/venue screens are unblanked, and exercise repeat transitions.
- [x] Run the regression with --red against both original M35 cartridges; expect visible-screen failures.
- [x] Recover the existing M36 builder that jumps from palette upload to page drawing, preserving all non-code banks.
- [x] Run the menu regression and all nine inherited groups; expect no failures.
- [x] Build original M35 and M36 together, verify original hashes, mapper/SRAM fields, and all non-code banks.
- [x] Implement and run self-contained Snes9x smoke for stock NTSC, stock PAL and SA-1 NTSC, including native audio and fresh-process save reload.

## Task 3: Build GBA and guard preserved voices

**Files:** tools/verify_bore1_current_gba.py and .github/workflows/build.yml, if a current-cartridge guard is absent.

- [x] Run the existing GBA workflow's host checks and compile full/base/creator cartridges and all seven expansion patches.
- [x] Demonstrate the voice preservation guard rejects a corrupted current cartridge and accepts the actual full/base cartridges with all 54 original clips.
- [x] Verify all seven current expansion patches and their complete application orders.
- [x] Wire the guard into the GBA build workflow without changing existing audio or gameplay content.

## Task 4: Review, push and deliver

- [x] Obtain an independent review of the integration, scripts and preservation evidence; resolve material issues.
- [x] Update CURRENT_BUILD.md with actual commands, evidence, limits, exact provenance and continuation instructions.
- [ ] Re-fetch main and fast-forward the tested source onto main.
- [ ] Inspect workflows for the exact pushed SHA, fix any actual failures, and verify the final main reference.
- [ ] Package verified current GBA and SNES outputs with clear historical/experimental labels, checksums and matching patches.

## Execution record

The user has explicitly authorized direct main updates. This plan continues that instruction without introducing a new approval gate. Initial audit identified two absent M36 test scripts and a builder surviving only in the adjacent QA directory; the unfinished documentation is not accepted as proof of successful full-system testing.

The resumed integration recovered the complete committed BORE tip `00402cd` from the preserved prior checkout and merged it into freshly fetched main `039b9ee`. The 456 modified or untracked entries in the earlier recovery checkout are all accounted for; later committed workflow, build record and GBA verifier revisions supersede three unfinished copies. The BORE changes and concurrent GodGuy changes have disjoint paths. Fresh release, emulator, archive and GBA checks are run on this combined tree before publication.

Recovery originals were committed locally after rehashing every M35 file and checking all 401 were staged. Two original whitespace warnings were retained to preserve exact historical bytes. The GBA verification changes protect original sound IDs and repair stale host-test parsing; no existing gameplay/source asset was changed.

The new menu regression failed on both original M35 ROMs because INIDISP remained 128. The recovered M36 fix passes both; the first expanded test needed to choose a home before opening the venue directory, matching intentional move-in flow. Full-system negative tests on both original cartridges also produced the expected black selector.

Independent review found incomplete save identity checks. The final system test now builds residence 1 and selects appearance 2 entirely through controls, then verifies all nine saved-state fields in a fresh process. All three configurations passed; altered expected home and appearance each failed. A small historical-voice guard improvement checks the pinned original list and allows new appended clips; the appended-voice fixture passed.

All nine inherited M36 groups completed successfully: flow, geometry, legacy, audio, zoom, pan, dense, towns and saves. The complete release run reproduced original M35 hashes and the documented M36 hashes and left all 401 source files unchanged. Root independently reran all three strengthened Snes9x configurations successfully, and rechecked voices in the freshly built GBA full, base and creator ROMs.
