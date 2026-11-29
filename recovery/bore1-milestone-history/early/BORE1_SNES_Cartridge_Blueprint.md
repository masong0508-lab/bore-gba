# BORE 1 — Super Nintendo cartridge blueprint

**Revision 1 | 2026-11-27 | Design and budget proposal, not a compiled SNES port**

## 1. Hardware targets

Primary enhanced edition: **8 MiB (64 Mbit) SA-1 cartridge** with up to 256 KiB BW-RAM, and an optional MSU-1 media extension on compatible hardware. The SA-1 is a 65C816-family coprocessor rated at 10.74 MHz; memory contention means the game must not assume that speed is available continuously. Its native mapping supports up to 8 MiB ROM without additional custom mapping logic. Reserve fast internal RAM for worker kernels and use BW-RAM for shared simulation jobs, not direct access to the SNES PPU. The main CPU handles PPU, audio commands, controllers, save management and DMA scheduling.

Portable fallback: 8 MiB-class ExHiROM cartridge without SA-1 (usable windows are mapping-dependent), with a leaner simulation and sprite-based combat. Validate bank boundaries and header placement separately. Do not claim that an SA-1 binary can simply run on a plain cartridge.

Premium media edition: FXPAK Pro-class flash cartridge (specific revision/firmware must be validated for simultaneous SA-1/MSU-1). MSU-1 provides a 32-bit addressed data stream (up to 4 GB) and 44.1 kHz, 16-bit stereo PCM tracks. Keep the executable and all essential gameplay in the native ROM; put high-quality music, optional cinematics and supplemental art in the media files. An MSU-1 file is external read-only content, not extra directly mapped ROM, RAM or compute power. Detect support and wait for busy flags. Prefer a real hardware test of concurrent streams, not merely emulator detection. A 12 MiB custom mapping is an experiment only, not the SA-1 shipping target.

Hardware constraints: 128 KiB system WRAM, 64 KiB VRAM, 64 KiB audio RAM, eight S-DSP voices. The GBA executable (ARM) and its direct sound buffers cannot be copied to an SNES ROM; port gameplay/data and replace the hardware backend with native 65816/SA-1/SPC700 code.

## 2. Consolidate seven expansions into four

Current GBA pack names and slots are documented in `source/packslots.h` and `tools/make_packs.py`. The source and the supplied earlier full-package archive contain seven expansion entries, even though some older README wording says six. The following is an initial consolidation; content and story remain distinct inside shared engines.

| SNES pack (provisional name) | GBA packs retained | Shared systems and access |
|---|---|---|
| **Life & Legacy** | BOREagotchi! + BOREpilogue | Pets, handheld companion, aging, retirement, legacy, household/career consequences. Access through homes, family and life events. |
| **Bore in Crisis** | BOREZIES! + World War Bore | Common arena streaming, encounter AI, wave scheduler, mission objectives, perks, faction behavior. Preserve the horde and front-line campaigns as separate branches; use one combat engine. |
| **Bortua Fighter** | BORTUA FIGHTER | Arcade and Ballz modes, dojo, fighting ladders. Tile/sprite fighting engine with shared fighter parts and animation definitions, SA-1-assisted transformation where profiling permits. |
| **Beyond Bore** | BORE-OUT MAN! + The Land BOREFORE Time | Spaceport, travel, spacewalk and prehistoric kingdom/exploration systems. Shared world-transition code, compact region maps and objective logic. |

If five packs are preferred, separate Beyond Bore into Space & Beyond and Borefore Time. This preserves the themes without introducing a fifth engine. A four-pack shelf is the default. Existing mission IDs and save flags get a versioned migration table; every original mission should have a traceable new ID. Consolidation is about content sharing, not arbitrarily deleting campaigns. All four are designed to be available in a single full edition; optional unlocking can be data-driven.

## 3. Native ROM budget (8 MiB ceiling)

These are **design allocations**, not measured port sizes. V12 GBA ROM is 32,282,868 bytes (~30.79 MiB) and is not a valid basis for assuming any particular compression ratio. The native port must be redesigned to fit; simply applying ZIP/LZ compression to the GBA ROM will not make it playable on SNES. Do not spend the reserve until measured build artifacts fit.

| Region | KiB cap | Contents |
|---|---:|---|
| Engine, loader, manifest and hardware backends | 768 | 65816/SA-1 code, reset/header, input, save, events, asset directory |
| Base visuals | 1,600 | Shared 4bpp tiles, body parts, portraits, UI, sprite animation and cutscene data |
| Base simulation, story and world data | 864 | Neighborhood recipes, household data, careers, activities, dialogue, missions |
| Shared native music and sound effects | 1,408 | Pattern/event streams, deduplicated BRR sound banks, selected vocal phrases, SPC700 driver |
| Life & Legacy | 448 | Pack-specific mission data, companions and legacy art |
| Bore in Crisis | 512 | Enemy/faction variations, arenas, campaign events |
| Bortua Fighter | 896 | Fighter components, animations, arenas, mode data |
| Beyond Bore | 896 | Space/prehistoric region and campaign assets |
| Free space and contingency | 800 | Alignment, future measured growth and contingency |
| **Total** | **8,192** | **8 MiB (64 Mbit)** |

Budget enforcement: build emits a manifest with logical category, bank number, offset, compressed length, decoded length, codec, CRC32 and alignment. Reject asset overruns, invalid destination lengths, unmapped ROM addresses and any total above the native mapping's addressable capacity. Assign actual bank addresses only after linker and mapper selection. Include checksum/complement and verify vector/header location for each mapper.

## 4. Compression and performance design

- **Graphics:** convert GBA raster art into SNES 4bpp tile sets and palette groups; canonicalize exact duplicate tiles including supported H/V flips; use delta tilemaps and shared body-part components. Rebuild pre-rendered 3D fighters from modular animation cels and silhouette-friendly sprites, not raw GBA framebuffers. Compare raw/RLE/LZSS on each asset and choose smallest fast-decoding representation; chunk by 2–8 KiB destination tiles so VBlank uploads are bounded. Keep all decoder bounds checked. No loss of detail solely for a nominal compression target.
- **World:** store terrain/lot seeds, shared object dictionaries and sparse modifications rather than full maps per neighborhood. Stream only visible chunks into WRAM. Use seeded generation with versioned deterministic inputs; preserve mission-critical authored locations. Shared object and dialogue IDs across all four packs.
- **Animation and story:** indexed reusable cel sheets, key poses plus delta frames, timed event streams, small string dictionaries, region/scene-local banks. Preserve mission ordering and key dialogue. Optional MSU-1 cinematics may contain the full high-quality video, but native scenes must tell the same story.
- **Audio:** first remove duplicate PCM and samples; do not reduce the quality of studio masters to save game ROM. Native audio uses eight DSP voices with priority/voice stealing, BRR sample banks, instrument loops, envelope/gain and DSP echo. BRR is 9 bytes per 16 PCM samples, so a minute at 32 kHz mono costs ~1.03 MiB before sharing; full stereo PCM for every song cannot fit in the 1,408 KiB budget. Keep all 44 jukebox entries as a content target, with per-song native sequence reductions and authentic short vocal slices where possible. For music with extensive sung parts use MSU-1 lossless-quality masters (converted to 44.1 kHz stereo PCM). Preserve hidden originals and track IDs. Do not imply the native SPC fallback can play the same full studio vocals with unchanged fidelity. Track load transitions must fade at zero crossings, honor busy flags, maintain gain headroom and avoid gaps. Native SFX stay on the SPC DSP so gameplay sounds can coexist with streamed music.
- **Jukebox:** native SPC levels derived from channel energy/sequence metadata; no fake claim of true post-DSP spectrum. Enhanced PCM tracks have precomputed 14-band meter frames stored in `.msu` media data (20–30 Hz analysis and 60 Hz interpolated animation target). Prevent higher bands from saturating by using calibrated band gain, adaptive full-band reference, per-band decay and real audio timing. Stream meter chunks only when safe, otherwise coast on interpolation. No audio interrupt work for the animation. Use a small tile region, dirty-bar updates and tile DMA, not a full screen upload.
- **Save data:** versioned compact serialization of persistent world deltas and campaign progress. Test battery-backed BW-RAM/flashcard persistence, reset recovery, corruption detection, and region portability before allowing writeback. Budget actual installed RAM on chosen board; never assume every cartridge has 256 KiB.

## 5. Native memory working set (initial allocation)

128 KiB WRAM: 32 KiB scene/chunk buffers, 24 KiB simulation data, 24 KiB decompression/asset staging, 16 KiB UI/input/event state, 16 KiB stack/engine scratch, 16 KiB reserve. 64 KiB VRAM: 32 KiB BG tiles, 16 KiB OBJ tiles, 8 KiB tilemaps, 8 KiB staging/alternate scene budget; profile sprite and per-line limits independently. SA-1 BW-RAM: use a bounded job queue and double-buffered shared results (exact installed size after hardware selection). 64 KiB ARAM: reserve driver, sequencer, directory and echo buffer before assigning sample space. Start with a 12 KiB echo ring (96 ms at 32 kHz stereo 16-bit), not maximum echo. Each area's final allocator must enforce these limits.

## 6. Initial implementation milestones and acceptance checks

1. Inventory GBA assets and pack dependencies; hash raw and decoded asset content; record first-use and sharing counts. Build a reproducible manifest with all original mission and song IDs. Measure actual SNES conversions rather than extrapolating from GBA patch sizes.
2. Boot 65816 native skeleton with controller, PPU tile scene, save test, 60 Hz interrupt scheduler and bank validation. Bring up SA-1 mailbox and decompressor independently. Measure PPU/DMA and coprocessor contention.
3. Port one playable lot: movement, collisions, doors, inventory, needs, world transition, creator preview, save/reload. Add the tile-streaming and asset cache backend. 60 Hz input/UI and 30 Hz simulation are targets, not measured results.
4. Port the 4 consolidated packs as vertical slices sharing the same save and mission systems. Verify every original mission is mapped, compare content counts, stress-test combat and transitions. Benchmark busiest arenas and creator separately.
5. Native audio vertical slice: one sequenced song with vocals and effects, eight-voice priority regression, no clipping or stuck notes. Add MSU-1 detection, track switching and fallbacks; test long sessions with data streaming and saves. Build calibrated meter envelope data. Verify all original/hidden track IDs, audio timing and transitions.
6. Compile and test on a cycle-conscious emulator and hardware/flashcart. Report ROM size, actual decoded peak allocation, worst-frame timing, music transition artifacts, save round trips, pack completion and mapper/bank boundary tests. Do not publish a `.sfc` until it boots and plays the slice. Keep the GBA edition separate.

## 7. Prototype media asset

`BORE1_SNES_Duck_Cover_MSU1_Prototype.pcm` is a separately delivered **format prototype**, generated from the V3 studio master. Header `MSU1`, little-endian loop point 0, followed by 44,100 Hz 16-bit interleaved stereo samples. Its length is 19,676,520 bytes including the 8-byte header. It is not a complete MSU-1 pack or a bootable game, and no track number is assigned yet. Give it the final `<ROM basename>-<track number>.pcm` filename when the SNES driver and track manifest exist. This demonstrates why keeping high-quality music in optional media files matters.

## References

- BORE 1 repository: `tools/make_packs.py`, `source/packslots.h`, README expansion descriptions: https://github.com/masong0508-lab/bore-gba
- Local V12 optimization kit: `verification.json` (native GBA image size and 44 retained song entries).
- SNESdev memory map: https://snes.nesdev.org/wiki/Memory_map
- SA-1 documentation: https://github.com/VitorVilela7/SNES-SA-1-doc and https://wiki.superfamicom.org/sa-1
- SPC700/S-DSP overview: https://k0b3n4irb.github.io/opensnes/hardware_apu.html
- MSU-1 registers and capacity: https://www.sneslab.net/wiki/MSU1
- Flashcart firmware and caveats: https://sd2snes.de/blog/archives/1336 and https://sd2snes.ludufre.com/?lang=en
