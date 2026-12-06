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
GodGuy and was retained. The initial repository check found no open pull
requests. The
[November 29 continuation](GODGUY_CONTINUATION_2026-11-29.md) retains the
previous exact-source build and cartridge-save evidence.

## Implemented scope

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

The reviewed source was pushed directly to main as
[`4dae7e0c2a469bddae5cdef5adca5bf304abfd77`](https://github.com/masong0508-lab/bore-gba/commit/4dae7e0c2a469bddae5cdef5adca5bf304abfd77),
with exact tree `80c0637cc3e11a943e895746f10fee335aad73a8`, on top of the
concurrent BORE update. Every remote blob and the complete tree matched the
staged source; the non-forced expected-head update succeeded. The two task
reviews and final combined review found no Critical or Important issues.
A final combined shipping-DS hospital/zoom UB/bounds run also passed on this
exact tree. One optional test-isolation improvement remains: replenish funds
before repeating a hospital release to exercise its occupied-site rejection
without the reserve check returning first. Production rechecks the site and
the suite separately tests occupied releases.

### Native builds and published candidates

The exact-source [native build and packaging workflow](https://github.com/masong0508-lab/bore-gba/actions/runs/47712869246)
and [standalone cinematic regression workflow](https://github.com/masong0508-lab/bore-gba/actions/runs/47712869281)
both completed successfully. The [candidate prerelease](https://github.com/masong0508-lab/bore-gba/releases/tag/godguy-ports-ci-4dae7e0c2a469bddae5cdef5adca5bf304abfd77)
contains the eight required images and two optional diagnostics. All ten
passed the applicable format, header, size, checksum and ZIP integrity
checks; the NDS images also passed ARM segment checks.
Both independent New 3DS builds produced the same 3,792,932-byte executable,
SHA-256 `6e6c0f0e13e1b47194081d877f60819dd8c7a40c09c57bb64c20dea7b28eab7b`.

The recommended DS image, `godguy_hw.nds`, is 3,988,544 bytes with SHA-256
`048e9aaa2a046ddf82e77c5e57f1924dabb1e372b2b267b538634535a5a3ebc9`.
Its actual ARM9 startup literals put BSS end at `0x022B28DC` and the stack
top at `0x02300000`, leaving 317,220 bytes against the required 32,768-byte
reserve. The DS and DS-mode DSi images have byte-identical ARM9 and ARM7
programs and load addresses; their differences are confined to banner
bytes. This does not establish enhanced DSi or physical-device behavior.

Hosted checks passed the hospital suite in three layouts and the detailed
renderer suite in four. Native voice checks retained all 56 Corporations
phrases and 18 Duckpads with 451,128 ARM9 and 363,732 ARM7 compressed bytes.
The standalone cinematic run produced 98 PNGs and passed 912 guarded art
tour frames. The unrelated BORE GBA workflow was still running at the
GodGuy acceptance check; it is not a GodGuy release gate.

### Released-ROM persistence and detailed views

The actual released DS image above was run in a freshly built DeSmuME
libretro core pinned to commit `95b4d798731caa809125b6c3c11d17cc332ff6ef`.
Core SHA-256 is `54924cc7aa184326bbd188f2d840472445fc25f1fc1e96abdcc9228909cc6815`;
the existing persistence harness SHA-256 is
`ac18cd5852130a266912aa5e3ebcd02b543cb9e87bb289e68631acdd1e689d88`.
Tests used cartridge backup-memory files, separate cold processes, builtin
BIOS/firmware, the software renderer and no emulator savestates.

| Scenario | Input world | Result after 6,000 emulated frames |
| --- | --- | --- |
| Fresh save and cold Continue | Seed 1864587545; v14; year 1/tick 2504; 342 creatures; one power use | Same world identity and chapter state; new autosave at year 3/tick 6145 with 1,255 creatures; 5,842 changed video frames and 8,840,285 nonzero stereo samples |
| Previous-release save upgrade | Seed 4007740993; v14; year 1/tick 2504; 334 creatures; one power use | Same world identity and chapter state; new autosave at year 3/tick 6145 with 1,072 creatures; 5,763 changed video frames and 8,839,916 nonzero stereo samples |

The fresh-world run also verified an explicit in-game save and Save & Title.
The snapshots taken after cold Continue and before the next autosave
matched the pre-launch cartridge bytes exactly. Both scenarios produced
active video and audio with zero stale SPI command `0x06` errors. The fresh
post-soak save SHA-256 is
`df4dd4f87b5f72608daecbe5b173b25a56c2a3577f9ea906a98619af3c825792`;
the upgraded post-soak save SHA-256 is
`d15603a7fa6c239238d7960874c78e4f373f22487a7e6b45f7162bbe2201852e`.
These are different worlds, not duplicate fixtures.

The upgrade input was created by the real previous-release ROM from source
`96238cf156b4bbcc3cdbc4904283145f7e65bb0f`, ROM SHA-256
`57f3ba256d652941aa481fa9cf71203833cc12ef73ec3eb90091827abd8a4f0d`.
Its cartridge-file SHA-256 is
`d0baacdf2ece7e517e52b24ee4c7d09ad4ca0ab0aa3fb264c9ca116cf0cd3831`.
This is an actual prior-binary upgrade check, separate from host legacy
save-format fixtures.

A third cold process loaded the upgraded save and exercised Normal to
Close to Micro, B+stylus panning, and X+Y back to Close. All four detail
steps retained active video/audio and reported zero stale SPI command
`0x06` errors. The same four startup `0x9F` JEDEC probe messages seen with
the previous release remain; these checks do not claim warning-free logs.
The five resulting view captures and the fresh/upgrade persistence captures
were visually inspected: scale changes, labels, camera movement, saved
world geography, chapter progress and continued simulation are visible.
No screen corruption was observed in these scenarios.

### Delivery scope

The combined download preserves the upstream playable and experimental
files and their manifests, checksums and port notes unchanged. It adds a
start guide, source/host/native/runtime evidence and representative captures.
Use `playable/godguy_hw.nds` for DS, `playable/godguy_dsi.nds` for DSi in DS
compatibility mode, and `playable/godguy.3dsx` for the New 3DS family.
Enhanced DSi, Calico and diagnostic builds remain explicitly experimental;
the GPU probe is a separate renderer experiment. The Calico alternative's
previously observed DeSmuME white screens/no audio are not claimed fixed.

No physical-console frame-rate certification or whole-campaign playthrough
is claimed. Enhanced DSi and New 3DS device runtime still require their own
hardware checks. The final completion commit changes documentation only;
the game source and workflow inputs remain those of the verified release.

Delivered bundle: `GodGuy-2026-12-06-All-Ports-4dae7e0c2a.zip`, 14,611,608
bytes, SHA-256
`1053ebcc80eb7d16f9e8e657209ad1aa7f4e03f043841c08927893f61d0db6a1`.
It contains 84 files and a root checksum list covering the other 83.
Every checksum and ZIP CRC was verified after packaging, and all seventeen
upstream binary/metadata files were byte-identical to the released packages.
The delivered copy was verified again after saving. The final repository
check found no open pull requests; reviewed changes went directly to main.
