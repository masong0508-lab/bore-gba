# GodGuy civic ledger and rendering pass — 2026-11-29

## Goal and authority

Continue the existing GodGuy game on current main, expand useful in-game actions, and reduce rendering work without losing content or changing save layouts. The user explicitly requests continued autonomous improvement and that everything be pushed directly to main. The starting revision is `d681466ce4334a42e0f0b77f10bbe43b49c71952`; changes since the previous GodGuy delivery concern BORE only.

## Chosen scope

### Connected city and kingdom ledgers

Extend the existing six-tab World interface. Retain all existing rows and controls. Cities gain **Kingdom**, **Issue Rations**, and **Request Relief** actions; Kings gain **Capital** and **Culture Tree** actions. Culture offers an explicit button/key action back to the selected kingdom. Links use actual live entity identities, including sparse kingdom slots, and guard independent cities, fallen kingdoms, missing capitals, and transferred capitals.

Survey remains a temporary paused inspection. Following any ledger link must retain its original return state. B, Start, and the existing footer return to play with the original paused/running state, camera, selected power, and story state. Existing Go There retains its intentional camera move. Standard menu entry continues to return to its menu. X/Y tabs, L/R extra pages, stylus controls, and the native 3DS control strip retain their behavior.

Rations reuse the existing field action: at most eight eligible hungry citizens belonging to the selected city, one stock each, +35 food, with exactly one successful power-use/sound event. Relief uses existing real donor stock and alliance/war/distance checks, only while Relief Routes is enabled and the destination has living residents and low stock. Each shipment is capped at 32. Neither action creates new free resources. Show clear success and failure feedback within the ledger and discard stale feedback when the selection, tab, or target changes.

Keep the existing 256×192 shared layout. At most eight city rows and nine kingdom rows fit above their summaries and description area. Support normal/large/huge touch targets without overlapping row actions with the restored globe. Do not add another tab or save field.

### Shared citizen rendering

The close/micro renderer currently builds 64 legacy sprite samples and then ignores them when it uses detailed citizen art. Compute the citizen race once and prepare legacy samples only when consumed. Preserve every output pixel, clipping, movement, decorations, shadow, palette, and non-citizen rendering across zoom sizes and all three logical layouts.

### New 3DS texture-coordinate division

The native art tour baseline passed 912 guarded frames; the rasterizer accounts for 62% of its sampled host CPU time. Detailed captured frames issue roughly 133,000–180,000 signed UV divisions. Replace eligible divisions with an exact reciprocal lookup and corrected unsigned multiply, preserving C truncation toward zero for negative coordinates. Cover inverse depths 1 through 2730 with approximately 10.7 KiB of 3DS-only state. Keep exact division fallback outside the table and preserve standalone raster invocation safety. The table is initialized outside the per-fragment path and must not consume DS/DSi memory.

Output must remain byte-identical for framebuffer color and depth, including clipped geometry, transparent materials, negative UVs, both quality levels, and near-depth boundaries. Do not change framebuffer resolution, art, material sampling, geometry, or simulation. Host measurements are not a physical-console frame-rate claim.

## Preservation and delivery

Preserve all 576 bestiary entries, 81 powers/favorites, construction and field tools, current films/music, globe, civic event/reconstruction fixes, world presets, and save compatibility. Leave root BORE projects and unrelated newer commits untouched. Keep the recommended DS, DSi compatibility, and New 3DS ports and clearly labeled experimental ports.

Publish the reviewed source directly to fresh main with a non-forced expected-head check. Build the native ports and standalone cinematic workflow at the exact source commit. Deliver a verified all-ports ZIP with upstream manifests/checksums, concise release notes, and evidence. Record the pass in repository continuity notes so future work can resume from verified source and artifacts.
