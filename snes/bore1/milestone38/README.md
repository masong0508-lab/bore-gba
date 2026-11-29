# BORE 1 SNES M38

Open the land editor with **Y** from the neighborhood atlas. Move the cursor
with the D-pad and use **L/R** to switch brushes. Select **Build Home** or
**Build Park** to see the outdoor plot and its dimensions. Hold **SELECT** and
press **LEFT/RIGHT** to decrease or increase width. Hold **SELECT** and press
**UP/DOWN** to decrease or increase depth. Width and depth each range from 3 to
10 cells. They start at 3×3 on entry and stay selected when you switch brushes.

Gold marks a clear plot. A red outline indicates a blocked plot. The status
line checks the town lot limit first, then the town edge, occupied lots,
water, and roads. Press **A** to build on a clear plot. Press **X** to visit
a lot, or **B**, **Y**, or **START** to return to the previous atlas selection,
zoom and free-pan position. Residence interiors use their existing layout system.

Building updates only the selected terrain cells and one lot record. Existing
save records already store width and depth, so the same save schema supports
rectangular plots. For adjacent moves with the same preview color, a full 3×3
plot writes six terrain tilemap words and a full 10×10 plot writes twenty. Those
counts cover both horizontal and vertical moves. Status and dimension text use
the two rows under the map. M38 retains the six native songs and 30 voices
from M35, plus the M36 menu fix and M37 editor return behavior.

## Build and verify

From the repository root, install the Python dependencies with
`python -m pip install Pillow numpy scipy`. To reproduce the historical ROMs
and build the complete M38 release, use the release builder.

```sh
python tools/build_bore1_release.py --output build/bore1-release
```

The builder and model checks can also run separately.

```sh
python snes/bore1/milestone38/build_milestone38.py --out-dir build/bore1-m38
python snes/bore1/milestone38/test_milestone38.py -v
python snes/bore1/milestone38/verify_m38.py all --out-dir build/m38-model-reports
```

The builder emits a 4 MiB stock LoROM and an 8 MiB experimental SA-1 cartridge.
Only code bank 0 differs from M37. Focused tests execute the emitted SNES
instructions and trace every tilemap write. Adding `--red` to the test command
runs the M38 expectations against M37. The inherited suites cover existing
play, both atlas scales, audio, saves and the SA-1 worker.

## Editor WRAM

| Addresses | Use |
| --- | --- |
| `$0169–$016A` | Existing displayed placement status and scan reason |
| `$016B–$0172` | Existing drawing palette, dimensions and row iteration scratch |
| `$0173–$0174` | Selected plot width and depth |
| `$0175–$0178` | Last drawn clipped rectangle |
| `$0179–$017C` | Next clipped rectangle |
| `$017D–$0180` | Clipped rectangle or strip being drawn |
| `$0181–$0182` | Last drawn palette and moving axis |

The rectangles store the left, top, exclusive right and exclusive bottom
coordinates. Terrain rows retain their 24-cell WRAM stride in both town sizes.
The editor uses these addresses as transient state. The existing checksummed
land save continues to serialize only the terrain, lot table and lot count.
