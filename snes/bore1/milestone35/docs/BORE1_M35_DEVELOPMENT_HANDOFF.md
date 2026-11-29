# BORE 1 — M35 development handoff (2026-11-28)

## Release scope
SNES-only upgrade of M34. Both GBA variants and all 14 BPS expansion patches are identical to M34. No BORE 2. Standard 4 MiB LoROM and experimental 8 MiB SA-1 remain separate. Six native SNES songs (fast original Tree-Age in Action only, no Sunman Sunrise), 30 SNES voice clips, and all 54 original GBA voices are preserved. No changes to audio encoding, life timing, save schema, venues, household or SA-1 worker.

## New normal-player flow
From the live isometric neighborhood: UP/DOWN selects a lot, A visits or moves in, X opens the venue directory, Y opens land editing. **R** switches to a 2x close-up; **L** returns to the overview, preserving selection. The close-up follows the selected property automatically. Hold **SELECT** and tap a direction to pan the view by one source tile (16 screen pixels at 2x); SELECT alone recenters on the selected lot. Free camera movement is bounded and does not select another property. The selected marker can be off-screen while panning. In the editor, L/R still change brush, A paints/builds, X visits, B returns. The land and residence data remain persistent; camera zoom is intentionally not saved.

The close-up displays native 32x32 building, park, skate park, plaza, lounge and old-town marker artwork. They are more detailed than the old 16x16 icons but still simplified visual models, not fully rendered houses. If eight or more lot icons are visible, the renderer uses centered 16x16 markers for all lots and the selection frame. With at most 16 lots, the worst-case total for compact mode is 17 sprites x two tiles = 34 sprite tiles per line; large mode allows at most seven lot models plus one cursor = 32 tiles per line. Unused OAM entries have safe Y positions and small sizes outside the atlas. The normal overview and scene controls are unchanged. The close-up uses exact nearest-neighbor 2x terrain enlargement, not more underlying terrain detail.

## Rendering and storage
- `m35_zoom_art.py`: native planar bit-doubling; 4 quadrants per source tile; exact starter raster expansion; 32px model art; separate close-up/overview maps and focus tables.
- `build_milestone35.py`: wraps M34 emitter, shares terrain owner gather and fragment composition. Runtime state $015a-$0168. The viewport is 12 x 6 source tiles out of 24 x 12 projected source tiles; bounds (0..12,0..6). Six 1,536-byte row DMAs (9,216 bytes) load the visible starter region, then only edited source tiles in that viewport are recomposed and expanded with two 256-byte nibble lookup tables. No redraw on idle or selection movement within the same viewport; a pan/changed window still reloads all six rows. No cycle or measured FPS claim. Actual hardware forced-blank duration remains unmeasured.
- Bank 29 $b800: close-up map, $c000/$c100 expansion LUTs, $c200/$c300 focus tables, $c400-$d3ff large OBJ art, $d800 overview map. Existing bank 29 M34 art and metadata untouched. Banks 40..54 $d000-$ffff each contain four expanded source rows (60 total, 184,320 bytes); original venue art before $d000 remains byte-identical. Existing stock 4 MiB and SA-1 8 MiB mapping and SRAM header unchanged. Large OBJ art occupies the second name page at VRAM word $7400. Existing room sprite artwork is unaffected. Code space remaining (as previously reported from chapter table end): stock 3,374 B, SA-1 2,589 B.

## Rebuild and verification
Run from source/snes with Python and Pillow:
```
python build_milestone35.py
python test_m35_zoom.py
python test_m35_pan.py
python test_m35_dense.py
python test_m35_all_towns.py
python verify_m35_saves.py
python verify_m35.py flow community hud residences land
python verify_m35.py geometry sa1
python verify_m35.py legacy
python verify_m35.py audio
python verify_m35_release.py /path/to/BORE1_M34_GBA_SNES_Full_Package.zip
```
`test_m35_zoom.py --red` deliberately runs M34 and must fail on absent zoom. Release-only comparison requires previous full archive and preserved GBA folders. `verification/M35_FINAL_REGRESSION.json` records the final tests against the exact M35 ROMs. Model tests execute actual emitted 65c816 instructions and track PPU memory, APU uploads and SA-1 mailbox execution. Previews reconstruct modeled PPU state, not full-system emulator captures. A first image review caught a 32px OAM wrap caused by the old 240px hidden Y; fixed by hiding at 224px and clearing unused size bits. Dense-layout test uses a valid nonoverlapping 14-lot fixture seeded in modeled WRAM; existing controller tests cover actual painting and creation. Full-system emulator and physical hardware testing remain outstanding. No additional SA-1 acceleration or audio quality improvement claimed.

Final verification: 19/19 inherited groups on stock; 10/10 flow/community/HUD/residences/land groups across both builds; 184 venue views and 12,144 collision cells; 1,028 SA-1 worker cases and 48 matched render cases; 66 original lot selections at each scale across both builds; 23 distinct close-up windows per build; free pan, dense fixture, exact live-edit raster and save migration on both; six music selections and 30 voice preview checks per build, 128-byte audio upload cap. Both builds reproduced byte-for-byte in separate build processes. All 21 GBA folder files byte-identical. Dense fixture has ten visible buildings and a peak of eight OBJ tiles per scanline in compact mode.

## Final ROM hashes
- stock 4194304 bytes: `ae8da99dd38ad0c18bd5417624b400acde4e78fbe8a448e76a1d8eb55de158e0`
- SA-1 8388608 bytes: `7ce654281e3e8238c8b96bbc166f570609f33caca0f6f885d6943af79c3c366b`

## Next priorities
Larger actual towns (24-64 cells), more accurate terrain and independent lot/building geometry, incremental camera streaming instead of full-window reload, multi-house building construction, households and relationships, careers/skills, move-in economy, skate physics, deeper venue actions, more native songs and simultaneous music/voice playback. Keep GBA original audio intact and preserve existing SNES music/voice data. Native SA-1 remains experimental until full-system testing; no claim of full GBA parity.
