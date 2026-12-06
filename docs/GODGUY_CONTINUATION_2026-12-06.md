# GodGuy continuation: 6 December 2026

## Continue from main

The standing user instruction is to improve GodGuy, preserve existing
content and saves, and publish reviewed work directly to **main**. Begin
from fresh `origin/main`, retain unrelated BORE changes, and use a
non-forced expected-head update. Do not replace current source with an old
download or open a new PR for this continuation.

This pass started at `586f5e07adfcd5342e8da233f7adcf1b7dfc79ac`. GodGuy had
not changed since the previous source release,
`96238cf156b4bbcc3cdbc4904283145f7e65bb0f`; intervening main commits expanded
BORE. Concurrent commit `5e3b4bb772ce0aa9032f52380452ede0377579e1` adds
BORE town activities, music selection and Horde status; it does not alter
GodGuy and will be retained. The initial repository check found no open pull
requests. The
[November 29 continuation](GODGUY_CONTINUATION_2026-11-29.md) retains the
previous exact-source build and cartridge-save evidence.

## Scope and intended behavior

Field Hospitals extend the existing Build power and city simulation:

- One appended building ID and one appended construction choice preserve
  existing saved IDs and the fifteen prior construction choices.
- A ward, well, farm and paved access form a rotatable compound. Building
  costs 48 supplies and protects a 40-supply reserve. Both a live town and
  one of its actual residents are required. The complete site, town identity
  and stores are checked again when the stylus is released.
- Each town turn, intact owned wards on usable ground treat at most three
  distinct nearby residents, charging two supplies per person actually
  helped while retaining the reserve. Treatment cures the same conditions
  as Clinic and adds up to 12 HP, capped by maximum health. Existing
  unrelated status bits and healthy residents are untouched.
- Care runs on the existing 640-tick city rotation even with City Growth
  off, uses no random draws, and stops while paused. Destroying, flooding
  or removing ownership from a ward disables service. Capture transfers
  the intact facility to its current town and residents.
- Cities shows a live count of active plague among nearest-city residents
  and the town's intact ward count. A ward on flooded or otherwise unusable
  ground remains in the count but supplies no care. The original free
  Clinic and eight city actions remain.
- Ward art is part of the shared map renderer and the New 3DS settlement
  renderer. Existing building art is retained.

Close and Micro terrain expansion reuses completed identical rows before
boats, creatures and construction ghosts are drawn. For 168 in-map display
rows, the source-art expansion counts become 84 and 42. No persistent
cache, render buffer, save field, palette or screen cadence is added.

The [design](superpowers/specs/2026-12-06-godguy-hospitals-and-zoom-design.md)
and [implementation plan](superpowers/plans/2026-12-06-godguy-hospitals-and-zoom.md)
record exact limits and review cases.

## Save and content preservation

The source audit found all 323 baseline GodGuy files still present. It
confirmed all 1,624 species, 576 bestiary entries, 81 powers and favorite
indices, 432 generated items in the existing 600-slot capacity, 46
achievements, four field modes, six civic tabs, story films, dialogue, music,
exploration, courier jobs and Reign expeditions. All 41 matched film paths
and 36 audio paths were byte-identical. The full save writer and existing
narrative/film playback sections were also byte-identical. Save writes stay at v14 and reads at v11–14; raw creature
and village layouts and existing trailers are unchanged. The new ward uses
an appended map-building ID. A save containing it requires this release or
newer; older binaries reject the unknown building rather than erase it.

## Verified hospital source

The independent feature review approved spec compliance and code quality
with no blocking findings. The hospital, existing Field Tools/civic input,
save safety and map-art suites passed undefined-behavior/bounds checks in
shipping DS (12,000 creatures), DSi16 and New 3DS host layouts. Checks include
held stylus/release/cancellation, every rotation and Auto, city/kingdom
replacement and conquest, reserve and membership changes, blocked plots,
public paving, overlapping wards, disease/status bits, every terrain type,
legacy ward-free v11–13 loads and v14 care resumption.

The City Ledger tests compare the actual rendered glyphs after free Clinic
use and after loading with Growth off. The existing simulation sickness
cache remains unchanged. All twelve ward-free day/night/Close/Micro image
comparisons matched the baseline. The New 3DS settlement mesh
passed host geometry, render, bounds and collision checks at both detail
levels; the shared and 3D captures were visually reviewed.

Ward-free 12,000-tick reference worlds retained seed 777 hash
`d0ba88cfb1074830` and seed 7 hash `9ad2ba7c8c366e05`. These use the established
host fingerprint configuration, separate from the shipping-DS layout gates.

## Verified detailed-view optimization

The work-count regression failed on the original loop at 168 expansions in
both detailed views, then passed at 84 in Close and 42 in Micro. The final
renderer passed 2,192 full framebuffer comparisons and 768 creature
comparisons per layout in DS, DSi16, big-map and New 3DS host builds under
fail-fast undefined-behavior/bounds checks. Fixtures cover partial camera
offsets, map edges, artificial clipping, wards and other buildings, boats,
creatures and construction ghosts. Existing citizen-sampling, terrain-cache
and upload checks remain in place.

The uninstrumented desktop benchmark alternated old and new `zDraw` over
11 batches of 2,048 frames, with 1,024 exact framebuffer comparisons before
timing. Median CPU time per composition:

| Fixture | Previous loop | Row reuse | Reduction |
| --- | ---: | ---: | ---: |
| Close, sparse | 54.105 µs | 24.584 µs | 54.6% |
| Micro, sparse | 35.435 µs | 10.483 µs | 70.4% |
| Close, dense | 176.151 µs | 148.763 µs | 15.5% |
| Micro, dense | 82.403 µs | 57.302 µs | 30.5% |

These are x86_64 CPU measurements of one renderer function, not complete
frame times, native-console FPS or VRAM transfer timing. Release builds
contain no work counter, extra framebuffer or persistent row cache.

## Verification and delivery record

Implementation, independent review and exact-source native build evidence
will be recorded here before this continuation is marked complete. No
physical-console frame-rate or whole-campaign claim follows from host
renderer timings or a limited emulator scenario.

The previous released `godguy_hw.nds` was recovered from its verified
candidate artifact with SHA-256
`57f3ba256d652941aa481fa9cf71203833cc12ef73ec3eb90091827abd8a4f0d`.
Using the pinned DeSmuME core, it created a real v14 cartridge save with
seed 4007740993, one power use and 334 creatures at year 1/tick 2504. This
archive will be cold-loaded by the newly built ROM; emulator savestates
are not used. Previous release evidence is not evidence for this source.
