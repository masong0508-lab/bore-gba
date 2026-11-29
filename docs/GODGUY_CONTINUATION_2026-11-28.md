# GodGuy continuation: 28 November 2026

## Source to continue from

Use freshly fetched `origin/main`, including the commit that adds this
note. Do not replace `godguy/` with a previous downloadable package or
an old development branch. This pass started at
`f3bd85b4f8057882f7cb33582f328048d4e0c06c`; its latest prior GodGuy build
was #100's merge `7ad9acc6a84f585aaededbc177e14dc1eaf37bda`.

## Completed build and delivery

The completed playable/experimental build is
`65cd376c93497850037f83ca33a8b6df63b0df2f`. The later completion-note
commit changes documentation only; continue from current main.

- [Native build and packaging](https://github.com/masong0508-lab/bore-gba/actions/runs/46222841575)
  passed all three jobs: DS/DSi, independent New3DS and packaging. The two
  SDK jobs produced byte-identical New3DS game executables.
- [Published port packages](https://github.com/masong0508-lab/bore-gba/releases/tag/godguy-ports-ci-65cd376c93497850037f83ca33a8b6df63b0df2f)
  passed ROM-header, manifest, ZIP CRC and SHA-256 verification for all ten
  binaries. The complete delivered archive is
  `GodGuy-2026-11-28-All-Ports-65cd376c93.zip` (14,015,823 bytes), SHA-256
  `8f2ebb972df774445db96e376fcc343b9c3491f1d832ce955cef8320e2bbcbed`.
  Its playable and experimental ROMs are already in separate folders;
  verification data and actual DS screenshots are included.
- [Cinematic regression](https://github.com/masong0508-lab/bore-gba/actions/runs/46222107253)
  passed on game revision `044943e6608946c4dc53023eee1f4de08d297233`.
  The final test-maintenance revision did not change production source,
  assets or platform builds. All ten final images were also directly
  compared with that revision and are byte-identical.
- The exact final `godguy_hw.nds` digest is
  `092d5f4e2760576b70f870025fb5dce4d4729902ac615abe8f633cd8a4463080`.
  That binary passed actual DeSmuME in-game save, process exit, cold
  Continue and 6,000 additional frames. The persisted archive matched
  byte for byte at cold Continue; the world advanced from year 1 to year 3
  and autosaved. There were 5,766 changed frames, 8,839,963 nonzero stereo
  samples and zero stale SPI errors. All six required captures were
  visually reviewed. No emulator savestate was used for cold restart.
- PR #97 is merged as `044943e6608946c4dc53023eee1f4de08d297233`, with its
  original head retained as a parent. The repository had zero open pull
  requests when delivery was verified on 28 November 2026.

Physical-console performance and a complete campaign playthrough remain
unverified. Keep the experimental builds labeled as such.

## Recovery audit

- The only outstanding repository PR was #97, head
  `4391394d181948b0101301ba8dd31e28eb76941c`. Its original history is
  retained as a merge parent by this recovery, alongside current main's
  content and tests. Use the published history rather than local-only IDs.
- Recovered the WORLD-tab globe and integer-bounded sphere radicand.
  The DS table-size change was already present in #100 and is retained.
- #58, #67–69, #72, #74, #94–96, #99 and #100 are integrated or
  superseded with their content in main. The closed #95 screenshot
  idea is implemented against today's renderer, including all three
  native UI layouts.
- The November 27 delivered All-Ports archive predates #100. Its size
  and creation time match #99's candidate, but no byte-identity claim
  was made. GitHub has a newer verified #100 package.
- The old continuous-flight renderer was intentionally superseded by
  the later cinematic recut. Do not resurrect it over the current film.

## New corrections

Natural events are evaluated every 1,500 ticks. Starting reconstruction
at `tick % VIL_N` restricted New3DS to two starting town slots and could
repeatedly favor the same town. The starting slot now uses the event
ordinal among towns with actual eligible repairs. Rotating over every
storage slot still favored the first town on sparsely populated maps;
the full-cycle regression catches that case. The candidate list uses at
most 200 transient stack bytes. No cursor is saved and no extra randomness
is consumed.

The empty-world simulation is preserved. Civic handlers stop before
announcing harvests, munchies, festivals or golden ages with no eligible
beneficiaries. Weather, populated-world civic effects, supplies, property
protection and the Growth law retain their existing behavior.

## Review decisions

Independent review identified three important edge cases, each reproduced
before its fix: expanded touch targets reaching the globe, recent total
abandonment with surviving city records, and sparse-town reconstruction
bias. The globe now fits beyond the HUGE touch margin; a live-folk check
does not trust a stale census; and reconstruction ranks eligible towns
instead of unused slots. These add no saved data. The live-folk scan runs
only for rare civic events, and the candidate scan remains bounded by
town count and each town's 9-by-9 repair area.

The existing behavior of harvests at full stores and festivals in peaceful
inhabited communities is retained. Hardware performance certification and
full campaign completion remain separate acceptance work.

## Monolith save recovery

The full legacy suite exposed a pre-existing failure in `pc_wild.c`:
Raise Monolith writes `B_STATUE` with owner 255, but the structural save
validator rejected that legitimate sentinel. Visible monuments also
indexed village 254 while selecting their palette. Both failures were
reproduced before correction. Saved building and owner rows are now
validated together; only a statue at the same coordinate admits 255.
The renderer uses a bounded neutral-palette fallback. No save bytes or
record versions change. Existing ownership-corruption rejection remains.

`pc_wild` now passes its achievement and ruler-history save round trips.
The real power, visible rendering, save/load and invalid house ownership
are covered by `pc_save_safety.c` with undefined-behavior and bounds checks
on DS, DSi16 and New3DS. An independent review verified row alignment,
version 11–14 compatibility and bounded scratch usage.

The pan regression's story setup triggered chapter dialogue during the
scripted drag. Its fixture now uses a sandbox world; all four original
input assertions pass without changing production input behavior.

## Legacy test maintenance

The 12,000-tick simulation references predated earlier world-generation
and settlement changes. Seeds 777 and 7 were run against archived
pre-recovery main `f3bd85b` and this recovery: both outputs matched exactly
(`d0ba88cfb1074830` and `9ad2ba7c8c366e05`). The obsolete expected constants
are refreshed; cache and village-index assertions remain intact.

The host RAM proxy tried to assemble ARM-only cache instructions with the
host compiler. Its estimate now omits that hardware instruction flag;
the production ARM build retains `HW_CACHE` and the real linker limit.
The test runner also enables `pipefail` so a failing test is not hidden by
its output-shortening pipeline.

The boat compatibility fixture now locates the actual pre-boat boundary.
It verifies rejection of an incomplete modern v14 file, then identifies
the same supported prefix as v11 and verifies restored world state with
no boats. Modern boat position, race, destination and route survive the
round trip. The old 80-power catalogue ceiling was also obsolete after
Construction became power 81: the test now saves and reloads every power
favorite. These changes affect tests only. The no-tier benchmark control also keeps
its save/replay and group-membership checks, while the deferred-battle
notable assertion remains enabled for the normal game where that system
is active.

## Regression evidence and reproduction

- `pc_title_globe.c` first failed because the WORLD globe was absent.
  After recovery it passed DS, DSi16 and New3DS builds with undefined-
  behavior and bounds checks, retaining all #100 tests.
- `pc_civic_events.c` first failed seven assertions on all three layouts:
  four empty-world messages and three wrong reconstruction recipients.
  Positive civic events, cold snaps, Growth-off, occupied/foreign ruins
  and the 40-supply reserve already passed. Keep all those protections.
- The cinematic and native ROM workflows now run the civic regression.
  The existing full host suite also includes it.
- Asset inputs and generation tools are unchanged. Fresh tests/builds
  require `tools/gm_vox.py` (normal, `GM_FULL=1`, `GM_HQ=1`),
  `tools/make_story_fmv.py` and `tools/make_story_hq.py`. The compact
  vocal header is generated, not an excuse to disable an audio test.

Run the full host suite from `godguy/` with
`bash -o pipefail tools/run_tests.sh`. For each exact release commit,
check both the native DS/DSi job and independent New3DS job in
`godguy-nds.yml`, their byte-identical New3DS gate, packaging, and the
cinematic workflow. Use the resulting source-addressed candidate ZIPs.

## Host verification status

The legacy host suite was completed in sections, rerunning every corrected
case. Save safety, capacities, world/war replay, population and world laws,
plague/traits/weather, map/zoom/input, audio, cinematic geometry, current
and legacy boats, all power favorites, disasters and civic regressions
passed. The local optional Unicorn DSi16 boot probe was skipped because
its emulator/build prerequisites were unavailable. The separate optional
`GG_BIGWAR=1` extended war run was not requested by this pass. Authoritative
native ARM links and console-specific packaging remain the CI gates.

## Port and runtime boundaries

Playables are `godguy_hw.nds`, `godguy_dsi.nds` (DS compatibility mode)
and `godguy.3dsx` (New 3DS, New 3DS XL, New 2DS XL). Experimental
DSi 16 MiB mode, the separate GPU probe and troubleshooting builds stay
identified separately. GBA and SNES builds in this repository are BORE.

Use `tools/ds_emu/run_persistence.py` for the actual DS ROM, including
audio, in-game save, a new emulator process, cold Continue and live
simulation. Record its exact ROM hash. Host performance and DS emulator
checks do not certify physical New3DS/DSi/DS frame rates or a full
campaign playthrough.
