# BORE 1 current build and continuation

## Start here

The current SNES development line is **M37**, continuing M36 and the recovered M35 source. The current GBA game is built from the repository root and includes the 48-lot goal and family-lineage persistence fixes below. Read [the milestone inventory](docs/BORE1_MILESTONE_INVENTORY.md) before selecting another baseline.

The previous Git-only view stopped at a separately numbered native M10. Saved M35 packages contained substantial later work. This recovery restores the full source history and preserves both lines, with explicit entry points below. The extra-song M11 detour is excluded by the user's Earth and Sunman Sunrise instructions.

| Target | Source | Workflow artifact |
| --- | --- | --- |
| Current GBA, including later fixes | Root `source/` and `Makefile` | `bore-gba` from Build GBA ROM |
| Current SNES M37, stock and experimental SA-1 | `snes/bore1/milestone37/` | `bore1-snes-m37` |
| Preserved SNES M36 continuation | `snes/bore1/milestone36/` | `bore1-snes-m36` |
| Original recovered SNES M35 | `snes/bore1/milestone35/source/snes/` | `bore1-snes-m35-original` |
| Historical GBA V15 and native PR102 | `recovery/bore1-m35-gba/` | `bore1-gba-recovered-variants` |
| Separately developed native SNES M5–M10 | `snes/bore1/milestone5/` | Existing `bore1-snes-m6-candidate` through `bore1-snes-m10` |
| Original earlier milestone and audio kits | `recovery/bore1-milestone-history/` | Tracked original archives and manifests |

## What is preserved

The 401 original M35 source-kit files remain byte-for-byte unchanged and are checked by `snes/bore1/milestone35/recovery-source-manifest.json`. The recovered chain contains the prototype and every numbered emitter through M35, including separate stock and SA-1 configurations. Original earlier kits retain historical versions that were changed or omitted from the later combined kit.

The original GBA V15 and PR102 packages are preserved as 21 verified files: two full/base cartridge pairs, all 14 matching BPS expansions, their READMEs and original verification data. They preserve distinct audio and period behavior. Their version-locked patches cannot be applied to the current game. The current GBA source retains the later expansion-save, home guest-count and skate gap/goal fixes from main.

The main-branch reconciliation started at `f3bd85b4f8057882f7cb33582f328048d4e0c06c`. The audit examined all 85 Git branches, 104 pull-request heads and 21 tags. Relevant work in PRs #83, #98 and #101–#104 was already integrated. Earlier closed-unmerged BORE PRs #61, #62, #64 and #65 were consolidated into merged #66. The final integration starts from refreshed main `039b9ee2751cea188940df77d088f5f93016c261`, which also includes GodGuy PR #97 and its subsequent fixes and handover. There are no open pull requests at this checkpoint. The recovered BORE source tip is available on GitHub as `9f188c479896e0883e9463009c40a3a2f7173266`, with the exact tree of original local checkpoint `00402cd334f8cc9e5a0dfea58cd501be5e8d3850`. The [import map](recovery/IMPORTED_COMMITS.json) preserves all five local-to-GitHub commit identities and their verified tree hashes. The integration preserves the newer GodGuy tree, current GBA gameplay sources and the separate native SNES M5–M10 line unchanged. The inventory records the separately retained historical audio experiments.

M37 continues the recovered isometric game. The separately developed Git-native M6–M10 builds retain their own household, flight, homecoming/visitor and free-skate implementations. Those later features have not all been ported into M37; both source lines and their separate ROM builds are preserved. Do not describe this integration as one cartridge containing every feature of both lines.

## M37 construction and continuity update

This pass starts from the completed recovery merge `5fa83381b6f721ef0f0929ba8d74718f6706bfda`.
The land editor now highlights the full 3×3 home or park footprint before
placement. Gold means the site is clear; red comes with a reason: town lot
limit, boundary, existing lot, water or road. A rejected placement does not
change the terrain or lot table. Changing the brush or cursor clears the old
highlight. The preview clips at both 16-cell and 24-cell town boundaries.

Successful construction updates nine terrain tilemap words instead of the
previous 577, plus its separate status line. This is an observed reduction in
PPU writes, not a measured FPS claim. B, Y and START return to the same atlas
selection, zoom and free-pan coordinates. The earlier M36 palette fix remains.
Only bank 0 changes; the existing artwork, six songs, 30 voices, mapper and
save layout remain identical to M35/M36. The release builder reproduces both
older milestones against their recorded hashes before accepting M37.

| Cartridge | Bytes | SHA-256 |
| --- | ---: | --- |
| M37 stock | 4,194,304 | `6f6c002b5dc699e39b5db17f928a874c294c8579ebadcf76f2ad67f27ed0256d` |
| M37 SA-1 | 8,388,608 | `4aea34386da976cfe7e6bbc573600fb3f0cee016ae3e840e294e0565bd493c39` |

## GBA goals and family-history continuity

The four skating goals, gap reward, town totals and once-per-session flyover
now address all 48 neighborhood lots. Three independently tracked towns remain
available in each saved ledger. Valid older 16-lot records are imported, and
an already completed goal does not pay again after revisiting or restarting.

The old goal record occupied the SRAM boot-probe backup. Goal writes could
destroy the backup, and reboot could invalidate goals and alter the two save
slot bytes used for chip detection. The backup now has its own space, with
validated legacy handling. The new goal and gap blocks also leave the old
family-age compatibility annex untouched.

The full 12-entry family lineage previously crossed into stash and expansion
records. Its new version fits before those records, imports valid original
lineage, and retains the family key and existing oldest-entry eviction rule.
Startup imports it before Continue can write the old ledger's shared tail.
Clearing a lineage stays cleared after restart. Recognized damaged current
records do not silently reimport stale historical data. Independent migration
markers distinguish current records from stale bytes of an older household.

Older household formats can extend into the newly allocated area. Active
legacy households are decoded before compacting them into the established
current format, and household slots, player-family chunks and household-bank
imports decode from their source rather than copying oversized old bytes over
the goal or lineage blocks. Floor assignments and relationships follow the
existing household conversion. Bank switches preserve those floors through
their final save, with the multifloor option on or off. Bank input is fully
validated before changing the active save or removing the backup. Authentic
PR26 family-life households and their banked family-age trailers remain readable.
Bytes already destroyed by an earlier save
collision cannot be reconstructed by this migration. Direct SRAM writes still
use the existing save policy; interruption-safe migration is not claimed.

The exact storage boundaries and migration regression commands are recorded
in [the persistence notes](docs/BORE1_PERSISTENCE_2026-11-29.md).

## M36 update

Full-system testing exposed a black screen after choosing a premade player: the town selector and some venue menus did not finish drawing after a graphics-bank change. M36 fixes that palette-upload fallthrough, with a regression that fails on both original M35 cartridges and passes on both M36 cartridges. Only bank 0 changes. All artwork, audio data, zoomable neighborhoods, live terrain/construction, independent residences and furnishings, save layouts and SA-1 worker data are preserved.

| Cartridge | Bytes | SHA-256 |
| --- | --- | --- |
| M35 original stock | 4,194,304 | `ae8da99dd38ad0c18bd5417624b400acde4e78fbe8a448e76a1d8eb55de158e0` |
| M35 original SA-1 | 8,388,608 | `7ce654281e3e8238c8b96bbc166f570609f33caca0f6f885d6943af79c3c366b` |
| M36 stock | 4,194,304 | `b25ba80d31c87494a9200529f2b3241fbe0dd0eb657452aa67f5f4139fdacd97` |
| M36 SA-1 | 8,388,608 | `1917cb952e991d33fbb3d878f54c4ce19450d4d5369166708c6c0da2da5d5409` |

## Reproduce and verify

```sh
python -m pip install Pillow numpy scipy
python tools/build_bore1_release.py --output build/bore1-release
python tools/verify_bore1_recovered_gba.py --output build/bore1-m35-gba
```

The SNES release builder runs in temporary copies, preserves all original files, and produces fresh checksums and reports. `snes/bore1/milestone37/verify_m37.py` can also run individual inherited groups: flow, geometry, legacy, audio, zoom, pan, dense, towns and saves. Original M35 and preserved M36 reproduction are checked against their saved cartridge hashes. The GBA archive verifier checks every original file, all 54 voice clips in each cartridge, seven individual patches per variant, all 128 subset CRCs and both full application orders.

The BORE 1 SNES native regression workflow builds a pinned Snes9x core and tests M37 stock NTSC/PAL and SA-1 NTSC. This checks visible menu screens, room movement, atlas zoom and pan, all three editor return buttons, road/occupied/edge construction rejection, the exact nine-cell new residence, save/Continue after a fresh process, native stereo sound and the SA-1 worker. The save check uses appearance preset 2 and the newly constructed second residence, then compares the scene, town, owned home, current lot, appearance, lot count, painted terrain, built lot and player position after restarting. The committed instruction regression also reruns M36's menu-visibility cases against both M37 cartridges. Inherited instruction-model verification covers the broader campaign, geometry, audio upload and save migration cases. Physical-console tests remain outstanding, and SA-1 remains experimental.

The current GBA build runs `tools/verify_bore1_current_gba.py` after linking. It pins the 54 original voice names, bytes and order, then checks the actual ELF symbols and playable sound-table pointers in both full and base cartridges. Appending new voices is allowed; replacing or redirecting an original voice fails the build. Historical cartridge checks use the same original list. The normal expansion builder verifies all 128 subsets and multiple application orders of the seven matching BPS patches.

At the M36 recovery checkpoint, local GBA verification ran all 18 workflow test executions and 31 additional host suites. Three stale host fixtures were repaired to parse multiline flash functions and the current expansion mission macro. Those full, base and creator ROMs each ran for 960 frames with input in mGBA 0.10.5; that is historical boot/menu/input evidence, not a new M37 gameplay claim or a complete campaign playthrough. The current workflow additionally runs the production-code goal/boot/household-import and lineage regressions. New GBA cartridges must pass the exact pushed commit's devkitARM workflow and voice/expansion checks.

Use artifacts from the successful workflow for the exact pushed commit. The current GBA workflow publishes `bore.gba`, `bore-base.gba` and matching patches; use those names or the `bore-gba` artifact. An older `bore-complete.gba` release asset is not this workflow's current output.

## Continue from this checkpoint

Fetch origin/main, read this file and the milestone inventory, compare relevant open BORE PRs and saved milestones, and retain this restored source chain. Extend `snes/bore1/milestone37` or a clearly documented successor. Preserve the original source archives and manifests.

The saved M35 priorities remain: larger actual neighborhoods, independent building geometry, incremental camera updates, richer house construction, households and relationships, careers/skills, move-in economy, skate physics and venue actions. Start a bounded improvement from the current verified build and preserve its existing content. Do not add Earth or Sunman Sunrise. Music and voice playback are still mutually exclusive in the recovered native SNES implementation. The SNES game has not reached full GBA feature parity.
