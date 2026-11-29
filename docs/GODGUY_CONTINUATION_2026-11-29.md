# GodGuy continuation: 29 November 2026

## Continue from main

The user requests continued GodGuy improvement and direct pushes to **main**
from this point onward. Use fresh `origin/main`, preserve unrelated BORE work,
and publish through a non-forced expected-head update. Do not restore an old
download over the current source or create another PR for this standing task.

This pass started at `d681466ce4334a42e0f0b77f10bbe43b49c71952`. The previous
GodGuy release is `65cd376c93497850037f83ca33a8b6df63b0df2f`; its recovery and
content audit remain in [the November 28 note](GODGUY_CONTINUATION_2026-11-28.md).
New BORE M39 work at `6db089eb824dcb881a930a024fbd7375a531a505` arrived during
implementation and was retained. No GodGuy source changed in that commit.

## Implemented scope

- The existing Cities tab links to the city's live kingdom and adds Issue
  Rations and Request Relief. Kings links to its valid current capital and
  Culture Tree. The Culture screen has a key/touch action back to the
  currently selected kingdom, including when live kingdom slots are sparse.
- Rations reuse the map field action: up to eight eligible local residents,
  +35 food and one stock per person, one successful power-use/sound event.
  Relief transfers actual nearby donor surplus, capped at 32 and the
  destination's shortage below 64. The Relief Routes law, living residents,
  reciprocal alliances, wars, and route range remain binding.
- Ledger success/failure feedback appears on screen and clears with context.
  Existing rows, six tabs, all touch sizes, menu return, and Survey pause
  restoration remain. Globe Survey retains its camera; Go There intentionally
  switches to the selected city's map view.
- Detailed close/micro creature draws skip the 64 legacy sprite samples they
  do not use. Small sprites and animal fallback rendering retain their samples.
- New 3DS textured fragments share an exact reciprocal for their U/V quotient.
  Fixed raster state grows by 10,924 bytes, confined to the 3DS renderer.
  Positive inverse depths through 2730 use corrected multiply-high; larger
  depths retain ordinary division. Negative UVs retain truncation toward zero.

The independent preservation audit confirmed all 576 bestiary entries,
81 powers and favorite indices, films/audio and their generators,
construction, all four field modes, and prior civic, reconstruction, and
globe corrections remain. No files were deleted or moved. Save write version
remains 14 and read versions remain 11–14; the record layouts are unchanged.

## Verified source

The implementation was pushed directly to main as
[`96238cf156b4bbcc3cdbc4904283145f7e65bb0f`](https://github.com/masong0508-lab/bore-gba/commit/96238cf156b4bbcc3cdbc4904283145f7e65bb0f),
on top of BORE M39. Its tree is `d91483477d1a2bf63ae52103270389b36a47bcbe`.
All native and runtime evidence below belongs to that exact source and its
released binaries. The final continuation update changes documentation only.

Completed host and local native checks:

- The civic ledger passed real key/stylus routing and UB/bounds checks in
  the shipping 12,000-creature DS host layout, DSi16, and New 3DS, including
  globe Survey, explicit Go There, and consuming the opening touch through
  release. Normal and huge input-target captures were visually reviewed.
  Civic events, save round-trip/safety, laws, touch, and map panning passed.
- The shared renderer matched 768 complete framebuffer fixtures in each of
  DS, DSi16, big-map, and New 3DS host layouts. Detailed draws changed from
  18,432 legacy samples to zero; the remaining draws retained 30,720 samples.
  Original terrain, VRAM upload, and save-zoom checks remain in the harness.
- Exact raster math passed 1,604,914 comparisons, including every table
  divisor, signed extrema, correction cases, and out-of-table fallbacks.
  RGB/depth comparisons passed with sanitizers at both native detail levels.
- All 91 existing capture images and 56 deterministic CSV rows matched the
  original source. The art tour covered 912 guarded frames. Both devkitARM
  GCC 14.1 and 16.1 lower eligible UV quotients to shared-load/UMULL sequences
  with software division only in the fallback.
- Deterministic 12,000-tick worlds retain seed 777 hash `d0ba88cfb1074830`
  and seed 7 hash `9ad2ba7c8c366e05`.
- The final local DS hardware link passed with full regenerated vocal banks
  and film cels. The reserved-stack guard passed; the voice image check
  confirmed all streams fit within the standard 4 MiB DS memory layout.
- Independent rendering reviews and the combined final review passed after
  fixing one discovered bitmap-camera issue: Go There now leaves bitmap or
  globe mode before assigning the destination, so camera synchronization
  cannot overwrite the selected city. Close, Micro, and globe regressions
  pass. No important review findings remain.

The aggregate local runner was stopped during untouched audio QC; it was
not reported as a completed suite. The focused checks above and all required
native CI gates completed successfully.

### Performance limits

The measured high-detail x86 host median increased from 3.9883 to 4.1740
ms/frame (+4.7%) in the same uninstrumented art tour. The host has hardware
division; ARM11 uses software division. The evidence establishes removal of
two software divisions for each eligible textured fragment, not a measured
physical New 3DS frame-rate improvement. Physical console timing, cold
lookup initialization latency, and full campaign playthrough remain unmeasured.

## Build and delivery

| Exact-source workflow | Result |
| --- | --- |
| [Native DS/DSi/New 3DS, independent SDK/playback, and release packaging](https://github.com/masong0508-lab/bore-gba/actions/runs/46285355230) | All three jobs succeeded |
| [Standalone 3DS cinematic regression](https://github.com/masong0508-lab/bore-gba/actions/runs/46285355224) | Succeeded |
| [Automatically triggered BORE GBA build and visual smoke](https://github.com/masong0508-lab/bore-gba/actions/runs/46285355286) | Succeeded; this is not a GodGuy GBA port |

Both independent New 3DS SDK jobs produced byte-identical game binaries.
The [published candidate release](https://github.com/masong0508-lab/bore-gba/releases/tag/godguy-ports-ci-96238cf156b4bbcc3cdbc4904283145f7e65bb0f)
contains three playable and seven experimental binaries. Every binary passed
upstream SHA-256, size, format, and ZIP integrity checks. The combined download
preserves all upstream manifests, checksum lists, and port readmes unchanged.

### Actual released DS ROM and save upgrade

The released `playable/godguy_hw.nds` has SHA-256
`57f3ba256d652941aa481fa9cf71203833cc12ef73ec3eb90091827abd8a4f0d`.
It was exercised with the pinned DeSmuME source
`95b4d798731caa809125b6c3c11d17cc332ff6ef` and core SHA-256
`54924cc7aa184326bbd188f2d840472445fc25f1fc1e96abdcc9228909cc6815`.
The headless JIT build used built-in BIOS/firmware and no emulator savestates.

Two separate scenarios passed:

1. A new world in the released ROM completed explicit in-game save, Save &
   Title, same-session Continue, process exit, and cold Continue. The cold
   save snapshot was byte-identical to the saved archive. The game then ran
   for 6,000 more emulated frames and produced a new autosave.
2. An actual cartridge save created by the previous released ROM at
   `65cd376c93497850037f83ca33a8b6df63b0df2f` was cold-loaded by the new ROM.
   Its bytes were identical immediately after Continue, its world identity
   and chapter progress survived, and it ran for another 6,000 frames. Its
   resulting autosave was byte-identical to the fresh-test autosave.

Each continued run produced 5,765 changed video frames, 8,839,888 nonzero
stereo samples, and zero stale SPI command errors. The autosave advanced
from year 1/tick 2504 to year 3/tick 6145 while retaining seed 4007740993,
chapter index 0, story mode, and one power use. The final save SHA-256 is
`d15603a7fa6c239238d7960874c78e4f373f22487a7e6b45f7162bbe2201852e`.

The actual painted world, SAVED confirmation, saved/cold title screens,
cold-reloaded world, and later year-3 world were visually inspected. The
upgrade capture also retained the same island arrangement and chapter
progress. Contact sheets and the full runtime JSON are included in the
download's `verification/` directory.

### Delivered bundle

`GodGuy-2026-11-29-All-Ports-96238cf156.zip` was created and saved for delivery:

- Size: 14,113,842 bytes; 28 files, including all 10 ROM/homebrew binaries.
- SHA-256: `0558db18faabcfcd6101f0f9d11261562ea30d5b09bb0d091df5905ca617e47e`.
- The archive CRC and every root checksum passed after packaging.
- `README_START_HERE.txt` describes port selection, improvements, save
  continuity, verification, and measured limits.
- Recommended DS build: `playable/godguy_hw.nds`. The DSi-compatible
  `godguy_dsi.nds` runs in DS mode. `godguy.3dsx` requires New 3DS,
  New 3DS XL, or New 2DS XL.

Experimental Calico, DSi16, GPU-probe, and diagnostic builds remain explicitly
labeled. The Calico path's previous DeSmuME white-screen/no-audio failure is
not claimed fixed. Physical-console/flashcart runtime and New 3DS frame-rate
certification remain outside this pass.

The final repository check found zero open pull requests and no newer main
commits to reconcile. All source changes, review fixes, and continuation
records are on main; no new PR was created. Future work should start from
fresh main, retain these release and save-continuity records, and follow the
user's standing direct-to-main instruction.
