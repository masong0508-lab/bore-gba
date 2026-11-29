# BORE 1 — cross-platform fit and performance gate (V13 / SNES prototype 3)

## GBA preservation baseline

- V13: 28,704,768 bytes, 3,578,100 fewer bytes than V12. Cartridge headroom 4,849,664 bytes under the standard 32 MiB limit. The saved ROM space is not a measured increase in CPU speed.
- 44 song entries, 185,722 stored tracker events and 3,745 live audio regions audited. Winner stereo blocks and history bytes match V12, no re-encoding. The corrected Duck & Cover V2 in V12 is kept; the separate V3 studio mix has not been imported into the GBA ROM.
- The V12 equalizer implementation is unchanged. Seven expansion slots are unchanged. The V13 base and the newly rebased matching BPS patches pass all 128 subset CRC tests and two complete application orders. Do not use the old BPS patches on the new base.
- `v13_content_lock.json` plus `regression_guard.py` explicitly fail on any deviation from the V13 binary baseline. Keep a separate reviewed manifest for intentional changes; do not overwrite a known-good baseline. A new source build needs its own symbol-aware content audit.
- Version-specific local binary relocation, not a fresh source compilation. No emulator/hardware boot, save round-trip, cycle, frame-rate, or audio-underrun measurement has been performed. Keep V12 as rollback until those tests pass.

## SNES native fit: measured, not assumed

Compiler input is the exact V13 hash. 44 IDs are retained in the catalog; 42 tracker arrangements have actual packed events and instrument assets. Two streamed Winner tracks are marked pending for native adaptation, rather than silently being discarded. Their existing enhanced stereo masters remain separate.

| Measured prototype asset | Bytes |
|---|---:|
| BRR if all 761 sample references stored separately | 5,111,667 |
| BRR after exact sample sharing | 4,158,162 |
| BRR after guarded selective rate reductions | 4,126,806 |
| Shared sample bank, independently compressed | 3,865,162 |
| Packed pattern bank | 531,808 |
| Binary catalog | 69,616 |
| **Total prototype** | **4,466,586** |

569 unique sample byte sequences. Only 11 are resampled: conservative 38 dB minimum round-trip SNR, <0.05% estimated out-of-band energy, and no blanket downsampling of vocal-heavy songs or short transients. BRR itself is lossy; these are source-GBA-derived SNES assets, not the untouched studio masters. Lossless LZ4/raw packaging after conversion; every one of 3,738 blocks decodes exactly to the encoder output, verified by a separate bounded C decoder and CRC. The block decoder rejects invalid offsets, unknown codecs, output overflows and truncated block endings. 4 KiB decoded working buffer. The runtime SNES mapper and bank-boundary-safe reader still need implementation; no cycle measurements yet.

**Fit constraint:** actual prototype uses 4.260 MiB, leaving 3.740 MiB of a proposed 8 MiB cartridge for everything else, before the two native arrangements, sound effects and driver. Against the earlier 2 MiB native audio budget it is 2.260 MiB over. Do not advertise a complete 8 MiB fit. Only 2 complete tracker sample banks fit the 42 KiB sample-resident target; 40 need paging or authored short sample/loop alternatives.

### Next measured engineering gates

1. Keep critical assets native: compact BRR loops for genuinely steady pitched sounds after phase/loop error tests, shared percussion and tonal instruments, phrase-level vocal reuse. Avoid using lossy downsampling simply to hit a number. Preserve signatures of both Winner editions and Duck & Cover. Long phrases require BRR-continuous chunking or preloaded independently encoded phrases, with measured SPC transfer rate, prefetch margin, and no voice cuts. Keep the studio masters untouched.
2. Author a native 65816/SA-1/SPC test program: block reader carries across ROM banks, no >4 KiB decode buffer, bounded transfer bursts, 8 DSP voices (reserve gameplay SFX capacity), controlled key-offs and echo. Test the biggest sample banks before setting a firm cartridge budget. Do not treat the host C decoder as a cycle-accurate 65816 benchmark.
3. Compile shared 4bpp tile/sprite dictionary, map delta chunks, animation pose data, and deterministic world-state serialization. Measure compressed ROM size AND maximum decoded RAM/VRAM working set. Rebuild the gameplay engine, not GBA ARM instructions. Preserve every mission/area ID and all expansion-specific interactions. Profile worst-case encounters, creator, builder, transitions, and music concurrently; optimize only measured bottlenecks.
4. Four pack order is locked: **1 BOREagotchi! + The Land BOREFORE Time; 2 BOREZIES! + World War Bore; 3 Bortua Fighter; 4 BOREpilogue + legacy content + BORE-OUT MAN!** All intended on one full cartridge, with shared engines and data. Keep mission IDs distinct; exact legacy inventory remains to be audited.
5. Before claiming full game fit or better performance: native link fits actual mapper and memory, hardware/emulator boot and save tests, completion of all four packs, no regressions in jukebox or audio, measured frame pacing and audio buffer health. GBA and SNES builds stay distinct. Enhanced MSU-1 music is optional, not a substitute for native playable soundtrack.

## Reproduce

From the included SNES prototype folder: `python compile_assets.py /path/to/BORE1_V13_Lossless_Cartridge.gba build` (Python, NumPy, SciPy, lz4, gcc). `build/catalog.json` is the detailed host-side reference; `catalog.bin`, `score.bank` and `sample.bank` are the binary asset prototype. They are not a bootable ROM.

For the GBA: the included patch and audit scripts require the exact earlier ROMs. The new standalone full-package ZIP contains a ready-to-use V13 full image and matching patch files. Preserve prior versions.
