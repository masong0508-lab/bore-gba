# BORE 1 current build and continuation

## Start here

The current SNES development line is **M36**, continuing the recovered M35 source. The current GBA game is built from the repository root. Read [the milestone inventory](docs/BORE1_MILESTONE_INVENTORY.md) before selecting another baseline.

The previous Git-only view stopped at a separately numbered native M10. Saved M35 packages contained substantial later work. This recovery restores the full source history and preserves both lines, with explicit entry points below. The extra-song M11 detour is excluded by the user's Earth and Sunman Sunrise instructions.

| Target | Source | Workflow artifact |
| --- | --- | --- |
| Current GBA, including later fixes | Root `source/` and `Makefile` | `bore-gba` from Build GBA ROM |
| Current SNES M36, stock and experimental SA-1 | `snes/bore1/milestone36/` | `bore1-snes-m36` |
| Original recovered SNES M35 | `snes/bore1/milestone35/source/snes/` | `bore1-snes-m35-original` |
| Historical GBA V15 and native PR102 | `recovery/bore1-m35-gba/` | `bore1-gba-recovered-variants` |
| Separately developed native SNES M5–M10 | `snes/bore1/milestone5/` | Existing `bore1-snes-m6-candidate` through `bore1-snes-m10` |
| Original earlier milestone and audio kits | `recovery/bore1-milestone-history/` | Tracked original archives and manifests |

## What is preserved

The 401 original M35 source-kit files remain byte-for-byte unchanged and are checked by `snes/bore1/milestone35/recovery-source-manifest.json`. The recovered chain contains the prototype and every numbered emitter through M35, including separate stock and SA-1 configurations. Original earlier kits retain historical versions that were changed or omitted from the later combined kit.

The original GBA V15 and PR102 packages are preserved as 21 verified files: two full/base cartridge pairs, all 14 matching BPS expansions, their READMEs and original verification data. They preserve distinct audio and period behavior. Their version-locked patches cannot be applied to the current game. The current GBA source retains the later expansion-save, home guest-count and skate gap/goal fixes from main.

The main-branch reconciliation started at `f3bd85b4f8057882f7cb33582f328048d4e0c06c`. The audit examined all 85 Git branches, 104 pull-request heads and 21 tags. Relevant work in PRs #83, #98 and #101–#104 was already integrated. Earlier closed-unmerged BORE PRs #61, #62, #64 and #65 were consolidated into merged #66. The final integration starts from refreshed main `039b9ee2751cea188940df77d088f5f93016c261`, which also includes GodGuy PR #97 and its subsequent fixes and handover. There are no open pull requests at this checkpoint. The recovered BORE source tip is available on GitHub as `9f188c479896e0883e9463009c40a3a2f7173266`, with the exact tree of original local checkpoint `00402cd334f8cc9e5a0dfea58cd501be5e8d3850`. The [import map](recovery/IMPORTED_COMMITS.json) preserves all five local-to-GitHub commit identities and their verified tree hashes. The integration preserves the newer GodGuy tree, current GBA gameplay sources and the separate native SNES M5–M10 line unchanged. The inventory records the separately retained historical audio experiments.

M36 continues the recovered isometric game. The separately developed Git-native M6–M10 builds retain their own household, flight, homecoming/visitor and free-skate implementations. Those later features have not all been ported into M36; both source lines and their separate ROM builds are preserved. Do not describe this integration as one cartridge containing every feature of both lines.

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

The SNES release builder runs in temporary copies, preserves all original files, and produces fresh checksums and reports. `verify_m36.py` can also run individual inherited groups: flow, geometry, legacy, audio, zoom, pan, dense, towns and saves. Original M35 reproduction is checked against its saved cartridge hashes. The GBA archive verifier checks every original file, all 54 voice clips in each cartridge, seven individual patches per variant, all 128 subset CRCs and both full application orders.

The BORE 1 SNES native regression workflow also builds a pinned Snes9x core and tests M36 stock NTSC/PAL and SA-1 NTSC. This checks visible menu screens, room movement, atlas zoom/pan/recenter, land editing, save/Continue after a fresh process, native stereo sound and the SA-1 worker. The save check uses appearance preset 2 and a newly constructed second residence, then compares the scene, town, owned home, current lot, appearance, lot count, painted terrain, built lot and player position after restarting. Negative runs with an incorrect expected home or appearance must fail. Inherited instruction-model verification covers the broader campaign, geometry, audio upload and save migration cases. Physical-console tests remain outstanding, and SA-1 remains experimental.

The current GBA build runs `tools/verify_bore1_current_gba.py` after linking. It pins the 54 original voice names, bytes and order, then checks the actual ELF symbols and playable sound-table pointers in both full and base cartridges. Appending new voices is allowed; replacing or redirecting an original voice fails the build. Historical cartridge checks use the same original list. The normal expansion builder verifies all 128 subsets and multiple application orders of the seven matching BPS patches.

Fresh local GBA verification ran all 18 workflow test executions and 31 additional host suites. Three stale host fixtures were repaired to parse multiline flash functions and the current expansion mission macro. Full, base and creator ROMs each ran for 960 frames with input in mGBA 0.10.5. This is boot/menu/input verification, not a complete campaign playthrough.

Use artifacts from the successful workflow for the exact pushed commit. The current GBA workflow publishes `bore.gba`, `bore-base.gba` and matching patches; use those names or the `bore-gba` artifact. An older `bore-complete.gba` release asset is not this workflow's current output.

## Continue from this checkpoint

Fetch origin/main, read this file and the milestone inventory, compare relevant open BORE PRs and saved milestones, and retain this restored source chain. Extend `snes/bore1/milestone36` or a clearly documented successor. Preserve the original source archives and manifests.

The saved M35 priorities remain: larger actual neighborhoods, independent building geometry, incremental camera updates, richer house construction, households and relationships, careers/skills, move-in economy, skate physics and venue actions. Start a bounded improvement from the current verified build and preserve its existing content. Do not add Earth or Sunman Sunrise. Music and voice playback are still mutually exclusive in the recovered native SNES implementation. The SNES game has not reached full GBA feature parity.
