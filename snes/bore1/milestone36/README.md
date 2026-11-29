# BORE 1 SNES M36

M36 continues the recovered M35 game. It fixes a black screen in the neighborhood selector and venue menus when their graphics bank changes. The original palette upload fell through into an unrelated returning helper before the page map was drawn and the PPU unblanked. M36 jumps to the existing page-drawing routine after the upload.

Play `bore1-m36-stock.sfc` for the standard 4 MiB LoROM. `bore1-m36-sa1.sfc` is the separate experimental 8 MiB SA-1 cartridge. The ROM title and code change; all other 32 KiB banks, the mapper configuration, SRAM layout and audio payloads remain identical to M35. Six native songs and 30 native voices are preserved. Earth and Sunman Sunrise are not added. SNES remains a developing native port, with less simulation content than the current GBA game.

## Playing

START opens the title menu. Choose Play, New Player, and a player style, then a neighborhood and home. In a room, use the D-pad to move, A to interact, X to rotate the view, and START to pause and save. Use the town exit to open the live neighborhood atlas.

In the atlas, UP/DOWN selects a lot, A enters it, X opens the venue directory, and Y opens land editing. R opens the 2× close-up; L returns to the overview. Hold SELECT and tap a direction to pan, or press SELECT alone to recenter on the selected property. In the editor, D-pad moves, L/R chooses the brush, A paints or builds, X visits, and B returns. Terrain, lots and independent furnishings remain persistent; camera zoom is intentionally not saved.

## Build and verify

From the repository root, install Python dependencies with `python -m pip install Pillow numpy scipy`, then run:

```sh
python tools/build_bore1_release.py --output build/bore1-release
```

The command checks all 401 original M35 files, reproduces both original cartridges, builds M36 in a temporary copy, checks that only the code bank changed, runs the menu regression and inherited suites, and writes ROMs, checksums, reports and a recovery source kit. `--build-only` omits the lengthy inherited suites and labels the report accordingly.

The original M35 menu bug can be reproduced with `python snes/bore1/milestone36/test_milestone36.py --red`; this command is expected to fail on both original cartridges. The same command without `--red` must pass on M36.

Full-system CI builds Snes9x at commit `204ea1c0b851f960cbf223075eb1c25641cb483c` and runs stock NTSC, stock PAL and SA-1 NTSC through actual controller inputs, fresh-process save reload and native audio playback. The portable command is:

```sh
python snes/bore1/milestone36/smoke_snes9x.py --core /path/to/snes9x_libretro.so --rom build/bore1-release/current/bore1-m36-stock.sfc --output /tmp/bore1-system-check --region ntsc
```

Physical SNES testing remains outstanding. SA-1 is still experimental; no hardware speedup or full GBA parity is claimed.
