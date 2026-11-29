# BORE 1 — Super Nintendo cartridge blueprint

**Revision 2 — soundtrack-first | 2026-11-27 | Design and budget proposal, not a compiled SNES port**

## 1. Hardware targets

Primary enhanced edition: **8 MiB (64 Mbit) SA-1 cartridge** with up to 256 KiB BW-RAM, and an optional MSU-1 media extension on compatible hardware. The SA-1 is a 65C816-family coprocessor rated at 10.74 MHz; memory contention means the game must not assume that speed is available continuously. Its native mapping supports up to 8 MiB ROM without additional custom mapping logic. Reserve fast internal RAM for worker kernels and use BW-RAM for shared simulation jobs, not direct access to the SNES PPU. The main CPU handles PPU, audio commands, controllers, save management and DMA scheduling.

Portable fallback: 8 MiB-class ExHiROM cartridge without SA-1 (usable windows are mapping-dependent), with a leaner simulation and sprite-based combat. Validate bank boundaries and header placement separately. Do not claim that an SA-1 binary can simply run on a plain cartridge.

Premium media edition: FXPAK Pro-class flash cartridge (specific revision/firmware must be validated for simultaneous SA-1/MSU-1). MSU-1 provides a 32-bit addressed data stream (up to 4 GB) and 44.1 kHz, 16-bit stereo PCM tracks. Keep the executable and all essential gameplay in the native ROM; put high-quality music, optional cinematics and supplemental art in the media files. An MSU-1 file is external read-only content, not extra directly mapped ROM, RAM or compute power. Detect support and wait for busy flags. Prefer a real hardware test of concurrent streams, not merely emulator detection. A 12 MiB custom mapping is an experiment only, not the SA-1 shipping target.

Hardware constraints: 128 KiB system WRAM, 64 KiB VRAM, 64 KiB audio RAM, eight S-DSP voices. The GBA executable (ARM) and its direct sound buffers cannot be copied to an SNES ROM; port gameplay/data and replace the hardware backend with native 65816/SA-1/SPC700 code.

## 2. Consolidate seven expansions into four

Current GBA pack names and slots are documented in `source/packslots.h` and `tools/make_packs.py`. The source and the supplied earlier full-package archive contain seven expansion entries, even though some older README wording says six. The following order implements the requested consolidation; content and story remain distinct inside shared engines.

| SNES pack (provisional name) | GBA packs retained | Shared systems and access |
|---|---|---|
| **1 — Life & Prehistory** | BOREagotchi! + The Land BOREFORE Time | Pets, handheld companions, prehistoric exploration and kingdom simulation; shared life-state, inhabitants and region systems. |
| **2 — Bore in Crisis** | BOREZIES! + World War Bore | Common arena streaming, encounter AI, wave scheduler, mission objectives, perks and faction behavior. Preserve both original campaigns. |
| **3 — Bortua Fighter** | BORTUA FIGHTER | Arcade and Ballz modes, dojo, fighting ladders. Tile/sprite fighters with shared art and animation definitions. |
| **4 — Life, Legacy & Beyond** | BOREpilogue, legacy content + BORE-OUT MAN! | Retirement, legacy, spaceport, travel and spacewalk. Connect late-life goals and new horizons without forcing their stories into one linear mission chain. |

Names are provisional; the composition and order above follow the requested lineup. Retain every original mission ID through a versioned mapping. All four are intended to ship in the full edition, sharing assets and systems rather than copying engine code. Legacy content is grouped in pack four; its exact mission count and asset inventory still require verification.

## 3. Native ROM budget (8 MiB ceiling)

These are **design allocations**, not measured port sizes. V12 GBA ROM is 32,282,868 bytes (~30.79 MiB) and is not a valid basis for assuming any particular compression ratio. The native port must be redesigned to fit; simply applying ZIP/LZ compression to the GBA ROM will not make it playable on SNES. Do not spend the reserve until measured build artifacts fit.

| Region | KiB cap | Contents |
|---|---:|---|
| Engine, loader, manifest and hardware backends | 768 | 65816/SA-1 code, reset/header, input, save, events, asset directory |
| Base visuals | 1,536 | Shared 4bpp tiles, body parts, portraits, UI, sprite animation and cutscene data |
| Base simulation, story and world data | 832 | Neighborhood recipes, household data, careers, activities, dialogue, missions |
| Shared native music and sound effects | 2,048 | Pattern/event streams, deduplicated BRR banks, selected vocal phrases, SPC700 driver |
| Pack 1 — Life & Prehistory | 832 | Companions, prehistoric regions and campaigns |
| Pack 2 — Bore in Crisis | 512 | Enemies, factions, arenas and campaign events |
| Pack 3 — Bortua Fighter | 832 | Fighter components, animations, arenas and mode data |
| Pack 4 — Life, Legacy & Beyond | 448 | Late-life, legacy and space campaign assets |
| Free space and contingency | 384 | Alignment, measured growth and contingency |
| **Total** | **8,192** | **8 MiB (64 Mbit)** |

Revision 2 increases the native audio allocation by 640 KiB over Revision 1. This is a target rather than an assurance that all content will fit; the smaller art/world/pack budgets must be verified before freezing the cartridge layout. Never remove content silently or reduce audio quality just to satisfy an untested allocation.

Budget enforcement: build emits a manifest with logical category, bank number, offset, compressed length, decoded length, codec, CRC32 and alignment. Reject asset overruns, invalid destination lengths, unmapped ROM addresses and any total above the native mapping's addressable capacity. Assign actual bank addresses only after linker and mapper selection. Include checksum/complement and verify vector/header location for each mapper.

## 4. Compression and performance design

- **Graphics:** convert GBA raster art into SNES 4bpp tile sets and palette groups; canonicalize exact duplicate tiles including supported H/V flips; use delta tilemaps and shared body-part components. Rebuild pre-rendered 3D fighters from modular animation cels and silhouette-friendly sprites, not raw GBA framebuffers. Compare raw/RLE/LZSS on each asset and choose smallest fast-decoding representation; chunk by 2–8 KiB destination tiles so VBlank uploads are bounded. Keep all decoder bounds checked. No loss of detail solely for a nominal compression target.
- **World:** store terrain/lot seeds, shared object dictionaries and sparse modifications rather than full maps per neighborhood. Stream only visible chunks into WRAM. Use seeded generation with versioned deterministic inputs; preserve mission-critical authored locations. Shared object and dialogue IDs across all four packs.
- **Animation and story:** indexed reusable cel sheets, key poses plus delta frames, timed event streams, small string dictionaries, region/scene-local banks. Preserve mission ordering and key dialogue. Optional MSU-1 cinematics may contain the full high-quality video, but native scenes must tell the same story.
- **Audio:** first remove duplicate PCM and samples; do not reduce the quality of studio masters to save game ROM. Native audio uses eight DSP voices with priority/voice stealing, BRR sample banks, instrument loops, envelope/gain and DSP echo. BRR is 9 bytes per 16 PCM samples, so a minute at 32 kHz mono costs ~1.03 MiB before sharing; full stereo PCM for every song cannot fit in the 2,048 KiB budget. Keep all 44 soundtrack table entries (including title music and hidden originals) as a content target, with per-song native sequence reductions and authentic short vocal slices where possible. For music with extensive sung parts use MSU-1 lossless-quality masters (converted to 44.1 kHz stereo PCM). Preserve hidden originals and track IDs. Do not imply the native SPC fallback can play the same full studio vocals with unchanged fidelity. Track load transitions must fade at zero crossings, honor busy flags, maintain gain headroom and avoid gaps. Native SFX stay on the SPC DSP so gameplay sounds can coexist with streamed music.
- **Jukebox:** native SPC levels derived from channel energy/sequence metadata; no fake claim of true post-DSP spectrum. Enhanced PCM tracks have precomputed 14-band meter frames stored in `.msu` media data (30 Hz analysis and 60 Hz interpolated animation target). Prevent higher bands from saturating by using calibrated band gain, adaptive full-band reference, per-band decay and real audio timing. Stream meter chunks only when safe, otherwise coast on interpolation. No audio interrupt work for the animation. Use a small tile region, dirty-bar updates and tile DMA, not a full screen upload.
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

## 8. Soundtrack-first measured inventory and prototypes

The V12 song table contains **44 entries**, 42 trackers and two streamed Winner arrangements. The tracker extraction found 761 references to 569 distinct PCM byte sequences. Exact shared sample equality and the longest used note-gated prefix give the following estimates at the existing sample rates:

| Estimate | Bytes |
|---|---:|
| BRR, each reference stored separately | 5,111,667 |
| BRR after exact sample sharing | 4,158,162 |
| BRR after sharing and unused tail trimming | 4,091,103 |
| Total estimated savings | 1,020,564 |

The remaining samples alone exceed the new 2 MiB budget. The 243,446 tracker events also require compact storage. Do not describe the initial ROM allocation as measured fit. These figures exclude the streamed Winner recordings and any SPC driver/metadata. BRR will itself introduce quantization; deduplication and removal of unreachable tails do not introduce additional resampling.

### Audio design

- **Enhanced music:** use MSU-1 for complete 44.1 kHz 16-bit stereo masters on compatible hardware. Preserve the latest full V9 Winner and V3 Duck & Cover, original versions, and their musical timing, vocals and stereo ambience. Build masters for the remaining tracks from their original projects where available or high-quality tracker renders. There are currently two enhanced masters prepared as MP3 auditions, not a full MSU-1 distribution.
- **Native music:** use a shared curated BRR instrument library, with special samples for signature instruments and vocal chops. Allocate 8 voices in jukebox mode and reserve at least one SFX voice during gameplay; avoid stealing the lead vocal or bass for a secondary echo. Prioritize phrase banks loaded before playback, low-frequency loops with seamless boundaries, and reuse of repeated patterns. Long vocals and orchestral suites need per-section banks or authored native variants; do not indiscriminately downsample the whole soundtrack. Preserve all 44 track identities, with native arrangements as a target. No full native conversion fits yet.
- **Mix quality:** per-song headroom, center kick/sub, carefully chosen stereo placement, S-DSP echo with 96 ms starting budget, smooth release before key-off and explicit silence boundaries. Measure transitions, late-section vocal drift, stereo clipping and sound effect contention. Keep the mastered originals outside the ROM during development.
- **Soundtrack use:** location-specific radio, dynamically selected contextual themes and story motifs, pack-specific variations, and uninterrupted full-song jukebox listening. Preserve the original secret-song convention. Avoid repeatedly restarting the music when changing rooms.
- **Jukebox meter:** the new BV14 prototype stores 14 calibrated bands at 30 Hz, 4 bits per band. Use timestamp-based interpolation to the 60 Hz display rather than performing expensive FFTs during playback. It analyzes left and right energy separately, so wide stereo mixes do not cancel; the reference is full spectrum, not recent bass alone. Validate the final decoder and sync on hardware.

| BV14 asset | Frames | Bytes |
|---|---:|---:|
| duck_cover.bv14 | 3,346 | 23,438 |
| winner.bv14 | 11,455 | 80,201 |

### Listening prototypes

The native examples were generated from the V12 tracker samples using BRR encoding with an independent decoder check, eight-voice scheduling, quantized pitch and a simulated stereo echo. Each excerpt's resident BRR sample bank is at most 42 KiB, with 8 KiB driver, 1 KiB directory and 12 KiB echo reserves. These are **host-side auditions**, not cycle-accurate S-DSP captures. Actual SPC700 sequencing, exact interpolation, phrase uploads, audio RAM scheduling and hardware performance remain unimplemented. The title arrangement has an almost complete 170-second audition and a resident bank below 27 KiB. The longer Duck & Cover vocal/phrase bank must be streamed or rearranged sectionally; its excerpt banks do not prove full-song residency. A Missy's Song excerpt exceeded the 42 KiB bank and is not included; it needs a purpose-built native orchestration, not arbitrary missing notes.

The accompanying soundtrack prototype kit includes BRR sample banks, the conversion and voice-allocation code, per-excerpt reports, a full source inventory, and meter test assets. The two enhanced MP3s are user-listenable representations of the full-quality masters, not the final MSU-1 media files.
