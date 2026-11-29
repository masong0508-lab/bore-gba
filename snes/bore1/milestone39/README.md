# BORE 1 SNES M39

From the neighborhood atlas, press **Y** to open the land editor and **L/R**
to select **Build Home** or **Build Park**. Hold **SELECT** and tap **A** to
find the nearest clear plot of the selected size. Gold marks the complete
footprint. Release **A** and press it again without **SELECT** to build there.

| Control | Action |
| --- | --- |
| D-pad | Move the cursor |
| SELECT + LEFT / RIGHT | Decrease / increase plot width (3–10 cells) |
| SELECT + UP / DOWN | Decrease / increase plot depth (3–10 cells) |
| SELECT + A | Find construction space |
| A | Paint with a terrain brush or build with a construction brush |
| X | Visit the lot at the cursor |
| B, Y or START | Return to the atlas |

The finder keeps a clear selection in place. It compares fitting sites by
the larger of their horizontal and vertical distances from the cursor. Ties
go to the topmost row, then the leftmost column. Lots, water and roads block
construction. Decorations on buildable terrain remain eligible. A full
16-lot table keeps the cursor in place and shows the lot-limit message. If
no rectangle fits, the status reads `NO SPACE FOR THIS PLOT / X VISIT`.

## Build and verify

From the repository root, with Pillow, NumPy and SciPy installed:

```sh
python snes/bore1/milestone39/build_milestone39.py --out-dir build/bore1-m39
python snes/bore1/milestone39/test_milestone39.py -v
python snes/bore1/milestone39/verify_m39.py all --out-dir build/m39-inherited
```

The builder produces a 4 MiB stock LoROM and an 8 MiB experimental SA-1
cartridge. M39 changes only bank zero. The historical builders, cartridge
configuration, six songs, 30 voices and 705-byte land save record are preserved.
The focused test suite runs the emitted S-CPU instructions on both cartridges.
Use `--red` to run the same expectations against M38. The inherited verifier
exercises gameplay, audio, atlas rendering, save recovery and the SA-1 worker.

## Search and rendering

Only distinct legal origins that can improve the current best distance need
a terrain check. The selected site is validated first. Each alternate check
uses the existing cell classifier and returns on its first blocker. The
displayed obstruction reasons retain the existing full-priority validation.
A relocation clears the whole last-drawn rectangle before painting the new
one. Ordinary adjacent movement retains M38's strip redraw.

| M39 scratch (S-CPU WRAM) | Purpose |
| --- | --- |
| `$0183–$0184` | Original cursor (x, y) |
| `$0185–$0186` | Best clear origin (x, y) |
| `$0187–$0188` | Last fitting origin on each axis |
| `$0189–$018B` | Best distance, row distance and candidate distance |

These nine bytes follow M38's last drawing byte at `$0182`. The checksummed
land record occupies `$0800–$0AC0`. The editor stores each status/footer glyph
in one code-bank byte and reconstructs its 16-bit tilemap word during forced
blank. Both text paths also restore DMA channel 0's ROM bank for later menus.
M39 ends at `$F901` on stock and `$FC12` on SA-1 (first unused byte),
leaving 1,727 and 942 bytes respectively before the cartridge header.

In the instruction model, a 24-cell all-road town with a 10×10 plot at the
origin checks all 224 alternate origins once. The selected plot uses 100
cell classifications and every alternate requires just one. The draw writes
the 32 status words. These counts describe that search fixture. Physical
console timing and SA-1 hardware validation remain open.
