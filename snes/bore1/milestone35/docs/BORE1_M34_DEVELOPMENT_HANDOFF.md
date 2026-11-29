# BORE 1 M34 development handoff — 2026-11-28

## Scope
SNES-only pass on top of M33; both GBA variants and all fourteen corresponding BPS patches remain unchanged. No BORE 2. Preserve six native songs (fast original Tree-Age in Action only; no Sunman), 30 SNES voices, 54 original GBA voices. Stock 4 MiB LoROM primary; experimental SA-1 8 MiB separate. The SA-1 depth-sorting worker remains unchanged, no new coprocessor acceleration or measured FPS claimed in M34.

## New playable atlas
The old fixed isometric neighborhood preview is replaced by a live 2:1 raster driven by the M33 mutable terrain and lot descriptors. All five starter styles and 33 starter footprints are retained. The map shows edits to terrain, roads, decoration, newly built houses/parks, and independent saved residence state. Existing controls remain: UP/DOWN cycles lots, A visits/moves in, X opens venue directory where allowed, Y opens land construction, B returns. The overhead editor is unchanged, including resetting brush and cursor on entry. The new selection frame is rendered at the selected lot center and updated without altering background tiles. Save/restart restores the edited map. This is a 24x24-cell map (16x16 in blank town), not full GBA neighborhood scrolling or arbitrary-sized towns. Small decorations are stylized pixel details; lot models are simplified 16x16 marker sprites. Construction still supports up to sixteen lots, including starter lots; no independent dynamic house geometry or multiple saved towns yet.

## Rendering and storage
`m34_atlas_art.py`: each 8x8 PPU tile has exactly seven disjoint fragments determined by integer inverse 2:1 projection. Each cell contributes 16 pixels. `build_milestone34.py`: bank 28 contains 7 x 128 x 32-byte precomputed native planar fragments; bank 29 panel, fragment ownership records, icons, palette and names; five unmodified starter rasters in banks 5 and 8. All were unused banks in M33. Each atlas entry uploads the appropriate starter raster (9,216 bytes total), then compares the live 576-cell terrain to its seed. If unchanged, skip all dirty tile work. Otherwise gather cell owners per 8x8 tile, XOR disjoint planar fragments only for changed tiles, write exactly 32 bytes per patched tile. A one-time scan of 288 tile records is still required when terrain differs from seed; this is not a fully incremental VRAM cache across different screens. Scene entry still loads the base map and UI; no FPS claim. The lot icons and cursor use OBJ palette 7, second OBJ name page; clear OAM entries 0–16 before leaving atlas. Runtime scratch $014c–$0159, $0b00 sentinel, $0b10–$0b3f fragment codes/buffer, $1000–$123f seed cells, $1300 void sentinel. No save layout change from M33.

## Tests and rebuilding
From source/snes with Python and Pillow:
```
python build_milestone34.py
python test_m34.py
python test_m34_all_towns.py
python verify_m34.py flow community hud residences land
python verify_m34.py geometry sa1
python verify_m34.py legacy
python verify_m34.py audio
python verify_m34_saves.py
python verify_m34_release.py /path/to/BORE1_M33_GBA_SNES_Full_Package.zip
```
Recovery-only archive can rebuild SNES and run tests; comparative release test requires M33 full archive and preserved GBA folders. `test_m34.py --red` deliberately exercises M33 and should fail. Native model tests execute emitted 65c816 instructions and model PPU memory/SA-1 mailbox/APU transfers, not a cycle-accurate emulator. Atlas previews reconstructed from modeled PPU state. The first inherited runner accidentally referenced M33 and was corrected before final checks; the original brush-reset behavior was also restored after the save test exposed unintended retention. Do not count preliminary runs. Full emulator/hardware and perceptual validation remain outstanding. Both build sizes and SRAM configuration unchanged (stock 4 KiB; SA-1 prior BW-RAM mapping). Back up saves as usual.

## Next priorities
Full town sizing/scrolling (24–64 cells), more accurate building icons and larger dynamic lot geometry, construction of walls/floors/fixtures, multiple player/town saves, real move-in economy, household and relationships, skills/careers, skateboarding, complete venue and expansion activities. Keep game flow/player-facing controls, visual clarity, native music and voice fidelity ahead of synthetic benchmark improvements. Validate real hardware and full-system emulator before claiming compatibility or parity.

## Final verified ROM checksums
- stock: 4194304 bytes; SHA-256 `6734d7b6b9a920726cc5951d0045001e0332f7b9c34c84f48f4c6dc6798a8fc4`.
- sa1: 8388608 bytes; SHA-256 `05257fe00f94ee6d0a56c031f7c0dc70bcca0ffbe118c5b4dafa0c4d9d000a49`.

Final gate: 19/19 inherited groups; 10/10 flow/community/HUD/residence/land groups; 184 venue views, 12,144 collision cells; 1,028 SA-1 worker cases and 48 matched render cases; all five starter maps per build and 66 total lot markers; 6/288 dirty atlas tiles in the controller edit scenario; older-save migration and fallback on both models; all 6 songs and all 30 voice previews per build with 128-byte per-frame upload cap. Reclaimed slow-track bank test now verifies obsolete payload absence and exact atlas data instead of requiring the bank to remain empty. Both exact emitted ROMs reproduced by a fresh builder process. All 21 GBA folder files byte-identical.
