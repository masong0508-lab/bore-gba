# GodGuy Field Hospitals and close-view rendering

Date: 6 December 2026. Baseline: main `586f5e07adfcd5342e8da233f7adcf1b7dfc79ac`.

## Intent and authority

The user requested continued game/content improvement and has standing
instructions to preserve existing work and push reviewed changes directly to
main. This pass adds a visible, functional settlement project on DS, DSi and
New 3DS, corrects health information, and removes measured redundant drawing
work. The detailed mechanics below are implementation choices for that
authorized continuation, not additional preferences attributed to the user.

## Approaches considered

- A Field Hospital fits the existing Build preview, saved building map,
  settlement stock, patient state and village scheduler. It makes disease
  and disaster recovery something the player can prepare for. Chosen for
  useful all-port gameplay without a new save record or global subsystem.
- Harbor convoys could make shipping more interactive, but require separate
  cargo persistence, boat capacity and interrupted-route handling. Defer.
- Elemental encounter objectives would add tactical variety, but dedicated
  species would expand a full saved catalog. Defer rather than relabel the
  existing event prototypes as new species.

The rendering choice is exact scanline reuse in Close/Micro. A scratch
prototype removed duplicate work and matched 1,024 full framebuffers. Its
desktop timing benefit is evidence for the approach, not console FPS data.

## Preservation requirements

- Retain all existing powers/favorites, 1,624 species, 576 bestiary entries,
  600 item slots, 46 achievements, four field modes and six civic tabs.
- Keep every existing numeric saved building/terrain/species/power ID.
  Append `B_WARD` immediately before `B_N`; append a construction choice
  after the existing fifteen choices. Compound recipe pseudo IDs are
  transient, not saved building IDs.
- Keep save writes at v14 and reads at v11–14, unchanged raw record layouts
  and trailers. Old saves upgrade normally. Saves containing the new ward
  tile are not compatible with older binaries that do not recognize it.
- Preserve all films, voice/music assets and generators, earlier fixes,
  unrelated BORE commits and historical files. No catalog removal or media
  regeneration is part of the source change.
- Use integer gameplay math, fixed bounded work and no new dynamic
  allocations. Do not consume simulation RNG for hospital work. Worlds
  without wards must retain the existing deterministic simulation hashes.
- Keep 256×192 shared UI and existing inputs, touch margins and Survey
  return behavior. Retain native DS stack and VRAM guards.

## Field Hospital construction

Add `FIELD HOSPITAL` to the existing BUILD selector. The existing X/Y choice,
rotation, Auto facing, held-stylus preview and lift-to-build behavior apply.
The project uses one new ward, one existing farm, one existing well, and a
walkable paved court. Its unrotated five-row recipe is:

```text
..=..
.===.
O=H=F
.===.
..=..
```

`H` is the ward at the anchor, `O` the well, `F` the farm and `=` paving;
add the existing grade-preserving landing at offset (0,3). Rotate the entire
footprint together. The paving ring gives the ward access in every rotation.
Reuse the existing full-footprint geometry, terrain, occupancy, gate and map
edge checks, including the landing.

The anchor must belong to the nearest live city within radius 10 using
`vilAny`. That city must have an actual live same-people resident assigned
by nearest `vilNear(...,10)` membership, not just a nonzero cached population.
Construction costs **48 stock**, retaining a **40-stock reserve** (at least
88 stock before construction). Charge only after final validation and once
per successful construction. Existing construction choices keep their
current cost and behavior.

Reject any footprint cell, including reused paving/landing, whose existing
nonzero owner is another city. Unowned public paving may be reused and keeps
its public ownership. The full accepted footprint must be visible before a
release can charge/build. Revalidate terrain, occupancy, owner identity,
membership and available stock on release. Bind the displayed proposal to
the city slot plus position, people/name and kingdom identity; a city
replacement or ownership change must cancel/refuse, never silently debit a
different city. Moving to a different anchor deliberately proposes a new
site. Releasing an invalid or duplicate site leaves terrain, buildings,
stock, statistics and sound unchanged except for explanatory feedback.

Use concise preview errors for no live city/residents, insufficient reserve,
foreign property and a changed proposal. Show cost/reserve in the hospital
tool help. Preserve all existing construction indices and cancellation on
panning, toolbar strokes, menus and power changes.

## Settlement care

Call `ggWardCareTick(v)` on the existing village round-robin, before ordinary
Growth-gated `vilTick(v)`. A village is visited once per 640 simulation ticks;
paused simulation does not provide treatment. Ward care continues when City
Growth is off. No new law, autonomous hospital spawning or saved timer.

Derive active wards from actual `B_WARD` tiles owned by that live city within
the radius-10 circle, on `M_LAND` terrain (grass, forest, hill, sand, desert,
swamp, jungle, snow or dirt). Water, deep water, lava, mountain and invalid
terrain disable service; valid land restored underneath an intact ward
allows service again. Do not reuse the full `vilBf` byte or
cache stale building/owner state. Razing, painting over, flooding or detaching
a ward stops it immediately. Capturing a city retains service for that city's
current residents and current stores. An abandoned city has no eligible
patients and pays nothing.

Treat at most **three distinct residents per city turn**, shared across all
of its wards. Patients must be alive, one of the eight peoples, match the
city's people, belong to it via `vilNear(...,10)`, and be within radius **6**
of an active ward. Scan in deterministic ward/row order; prevent repeated
treatment of the same resident when ward areas overlap. Each affected
resident costs **2 stock**, without dipping below **40**. Treat only when
plague/zombie infection, ash fever, cough, or actual damage can improve.
For each treated resident:

- Active plague becomes immune; zombie infection becomes healthy.
- Clear ash fever and cough, preserving all unrelated status bits.
- Restore up to **12 HP**, clamped to `maxHp`, without reducing existing HP.

No charge for healthy/no-op residents; no free supplies or global power-use
increments. The existing free Clinic field tool retains its present cure,
use-statistic and sound behavior. Reuse one condition-cure helper if needed
so the two paths preserve the same disease/status semantics.

Expose a live selected-city plague count in the existing `SICK` readout,
correct immediately after treatment and after loading with Growth off. Count
only live same-people residents assigned to that city by `vilNear(...,10)`;
neighboring cities must not both claim the same patient in this live readout.
Keep `SICK` meaning active plague only. Show intact owned ward count in the same
status area if it fits. Do not add a ninth city action or change the cached
`vilSick` values used by the existing simulation/mood logic just to fix UI.

## Art and presentation

Add distinct ward art to the actual shared 8×8 building tiles, visible at
normal and close zooms, plus a readable small-view color. Use pale walls,
green medical markings and a canopy/doorway silhouette consistent with the
existing art. Do not replace any previous building tile.

Add a modest dedicated New 3DS ward mesh through the existing settlement
renderer, with grounded foundation, roof, windows/doorway and green sign.
Keep near and medium detail recognizable, bounded by the existing part
limit; preserve collision/height agreement. A manual 3DS care interaction
is outside this pass; automatic shared care is the shipped mechanic.

## Exact Close/Micro optimization

In `zDraw`, for detailed bitmap terrain only, expand each 8×8 source-art row
once. Copy its completed 256-byte framebuffer row to the remaining identical
rows, clipped to the already-computed tile row range. Do this before boats,
creatures and construction previews. Reuse the current buffer; no extra
framebuffer, persistent cache, palette changes, cadence changes or division
math changes. Normal/Far/Planet paths remain unchanged.

On a fully in-map 168-row view this reduces horizontal expansion passes
from 168 to **84 in Close** and **42 in Micro**. Test partial tiles, shifted
camera, map edges and safe artificial clipped states against the existing
legacy pixel oracle. Instrument only host test builds. Retain the previous
citizen sample, terrain-cache and VRAM-upload guards.

## Acceptance and delivery

Use real shared input tests and UB/bounds checks in shipping-size DS,
DSi16 and New 3DS host layouts. Cover construction proposal changes,
resource conservation, actual service scheduling/laws, individual status
bits, overlap/ownership, save resume and legacy load. Render and visually
inspect hospital footprints and the actual 3DS mesh. Compare untouched
building images and ward-free deterministic worlds to baseline.

Run an independent task review and final integration review. Publish the
reviewed batch to fresh main without force, preserving concurrent BORE work.
Run exact-source native builds, packaging and cinematic checks; verify
released binaries and provide the updated ports with explicit experimental
labels. Report desktop timings as desktop timings and leave physical-console
FPS and full campaign playthrough unclaimed.
