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

No save-layout, bestiary, power/favorite index, media, world-generation,
simulation, or content-catalog change is intended. Preserve all 576 bestiary
entries, 81 powers, films/audio, construction, field tools, and prior civic
and globe corrections.

## Verification checkpoint

The native CI and released-ROM verification for this source pass must be
recorded below after publication. The prior release's native results must
not be reported as tests of this new source.

Completed local checks so far:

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
- A real cartridge save was created using the previous released DS ROM to
  verify upgrade continuity against the new release. Its v14 archive has
  seed 4007740993, tick 2504, year 1, chapter index 0, and one power use.

### Performance limits

The measured high-detail x86 host median increased from 3.9883 to 4.1740
ms/frame (+4.7%) in the same uninstrumented art tour. The host has hardware
division; ARM11 uses software division. The evidence establishes removal of
two software divisions for each eligible textured fragment, not a measured
physical New 3DS frame-rate improvement. Physical console timing, cold
lookup initialization latency, and full campaign playthrough remain unmeasured.

## Build and delivery

Pending exact-source native workflows, archive inspection, new-ROM cold
save/reload, previous-release save upgrade, and updated all-ports delivery.
Root owns this final step; finish it before calling this pass complete.
