# BORE 1 M33 development handoff — 2026-11-28

## Scope and continuity
SNES-only development. Preserve both GBA builds, 54 GBA voice clips, all 14 corresponding BPS patches, and soundtrack byte-for-byte. Do not mix expansion bases. BORE 2 excluded. Stock LoROM 4 MiB is the primary build; SA-1 8 MiB remains experimental. Keep six native SNES songs, public fast original Tree-Age in Action only, no Sunman, 30 compressed sped-up gameplay voice clips.

## M32–33 changes
Independent residence furniture and décor records within the selected neighborhood. All 19 starter residences across five styles have distinct initial choices; 16 records per neighborhood (not 16 player slots). Fixed walls, fixtures and base room geometry still shared. Atlas travel now preserves prior venue and player position when canceled. Save from venue stores the residence records too.

In the atlas, Y opens the live overhead land editor. D-pad moves, L/R cycles 18 brushes: grass, dirt, sand, water, plaza, road, avenue; tree, pine, bush, flowers, rock, lamp, bench, fountain; clear decor; build home; build park. A applies brush, X enters lot (initial move-in requires residential), B/Y/START returns to atlas. New 3x3 lots cannot overlap existing lots, water, roads or out-of-bounds cells. Up to 16 lots total per neighborhood. Normal isometric atlas still uses original static artwork; the live overhead editor is authoritative for modified terrain. New lots appear in navigation and can be entered. 24x24 starter maps and 16x16 blank town; not yet arbitrary sizes. One logical player/town save with two fallback snapshots; no multiple simultaneous towns.

## Native implementation / memory
M32 build_milestone32.py: LOT=$0139 distinct from owned HOME=$0131; TOWN=$0130, VEN=$0132. Residence working memory $0600–$067f, 16x8 bytes (theme, sofa x/y, table x/y, three reserved); independent redundant records at life-save base+768/+1024; magic $c7, checksum sum and XOR, magic written last. M33 build_milestone33.py and m33_land_art.py: FLOW=17 editor; $0800–$0ac0 live terrain/lot state, 576 tiles at 24 stride, up to 16x8 lot descriptors and count (705 bytes). Invalid cells outside blank 16x16. Two land snapshots at $70:0710/$70:0b10 (stock), $00:6710/$00:6b10 (SA-1); checksum seeded by town style. Stock SRAM header raised from 2 KiB to 4 KiB. Back up old saves before use; model migration zero-extends older saves; emulator may require padding. SA-1 256 KiB header unchanged; SCPU save window uses first 4 KiB. No new SA-1 acceleration claimed; native worker and timeout fallback retained.

Six fixed HUD tilemaps (832 bytes each) relocated to bank 63; 4,992 bytes relocated losslessly. Net primary-bank free space increased by 3,230 bytes: stock 3,041 to 6,271; SA-1 2,256 to 5,486. Cursor changes update two tile words, brush changes transfer one 64-byte row; new lot creation redraws map. All banks except 0,31,38,63 identical to M31; audio assets unchanged. Both GBA packages all 21 files identical.

## Verification and reproduction
From source/snes, use Python with Pillow (see earlier handoffs for original audio tooling):
```
python build_milestone33.py
python verify_m33.py flow community hud residences land geometry sa1 legacy audio
python verify_m33_saves.py
python verify_m33_release.py /path/to/BORE1_M31_GBA_SNES_Full_Package.zip
```
The final release verification needs the prior full M31 package and the current preserved GBA directories. Source-only recovery kit can rebuild SNES ROMs; use a full package for comparative GBA verification. All 19 inherited groups passed on corrected rerun, after updating the outdated assertion for redundant residence recovery. Both models passed new residence, flow, community, HUD, land, audio and save integrity/migration checks, 184 venue views, 12,144 collision cells, 1,028 worker cases and 48 rendering comparisons. Audio modeled transfers cover six songs and 30 voice previews per build. Full-system emulator, hardware, actual timing and perceptual audio/graphics testing remain outstanding. PPU previews are reconstructed from modeled graphics state, not emulator captures. No FPS claim.

## ROM checksums
Stock 4194304 bytes: 4e1b36ffc1785939f282020396f465103cad0a2c8ebf120a17ff7d11e6c2a69f
SA-1 8388608 bytes: 9ad21ac915523e148d387b0d73c8c07e50d4efe473339a8f0f57f843b247ddf3

## Next priorities
Live isometric rendering from modified terrain and scrolling larger towns; lot resize, rename, delete and true room/floor/wall/fixture construction per lot; move-in/economy and multiple independently saved towns/players; original GBA creator, skills, careers, household, relationships, skating, full venue and expansion progression. Preserve graphics/audio clarity, music payloads, stock and enhanced compatibility. Validate on full-system emulator and hardware before declaring parity.
