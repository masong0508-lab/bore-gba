# BORE 1 — M25 stock / M26 SA-1 recovery checkpoint

## Scope and current build
- Work on BORE 1 only (GBA and SNES). BORE 2 is excluded. All 54 GBA gameplay voice clips, GBA ROMs, expansions and audio are preserved. The rejected GBA voice experiment is not in this package.
- Stock SNES: M25, 32 Mbit (4 MiB) LoROM, no enhancement chip, 2 KiB SRAM. SHA-256 `2996678eb9e8207eea87ad0c2738dfb5281442e555c4e02d6cbbfeab5f24bd0c`.
- Enhanced SNES: M26, 64 Mbit (8 MiB) SA-1, map/type `$23/$35`, 256 KiB BW-RAM declared in header, 2 KiB shared I-RAM. SHA-256 `23fc55c137a2a5facb5a4e2bec8631af6274654db14a0fec181c2dec756ca25c`. **Experimental**, not validated in an integrated emulator or on physical hardware. A compatible emulator/cart must actually support an 8 MiB SA-1 image; do not use the enhanced ROM as a drop-in stock LoROM replacement.
- Standard LoROM retains a conservative 3,520 KiB outside reserved asset ranges. SA-1 retains 7,360 KiB outside reserved ranges. These are addressable, zero-filled capacity reserves, NOT a claim of filled playable content. The original four songs and gameplay voice data are placed in real upper banks of the enhanced ROM, rather than only modifying a size header. Existing graphical assets and gameplay remain intact.

## Audio
- Four existing native SPC songs preserved byte-for-byte; 30 SNES gameplay clips use a strong 8:1 compressor above -23 dB, trimming, 22% speed-up, then native BRR. Voice BRR payload: 60,039 bytes, stored at 3,000 samples/s. This is a deliberate fidelity tradeoff for the 64 KiB SPC700 RAM limit; no extra changes to music samples.
- Select START+SELECT, highlight MUSIC and cycle to VOICES ONLY; allow the transfer to finish, then X on the music row previews all 30 clips in sequence. Resume to hear mapped gameplay reactions; cycle back to music when desired. Music and voices do not play together in this milestone. SA-1 does not enlarge the SPC700's audio RAM.
- Source `build_voice_bank.py`, `gameplay_voices.brrbank` and `gameplay_voices.json` preserve the exact inputs and settings. It reads a GBA ROM as source; it does not modify the cartridge.

## SA-1 architecture (read before extending)
- Main 65816 still owns the PPU, controller, SPC700 upload protocol and WRAM simulation. SA-1 cannot directly operate the SNES PPU/APU registers or main WRAM. It has its own 65C816 core, nominal 10.74 MHz, memory-mapped Super MMC, internal RAM and BW-RAM.
- S-CPU writes Super MMC `$2220..$2223 = 4,5,6,7` (bit 7 clear so lower bank code/graphics remain in their original ROM locations). Four complete music payloads are fetched at `$C1:0000`, `$D1:0000`, `$E1:0000`, `$F1:0000`, physical offsets 0x410000, 0x510000, 0x610000, 0x710000. Voice header at physical 0x7F0000 and payload at `$FF:0200` (physical 0x7F0200), no sample re-encoding in the enhanced variant.
- `build_milestone26_sa1.py`: 552-byte executable worker copied into SA-1 I-RAM at `$3000`, reset vector `$2203/4` points there. Worker sets its own write-enable bits and direct page `$0400`. Ready `$3400`, command `$3401`, seven depth inputs `$3408..$340E`, seven record offsets `$3410..$3416`. The worker executes the original 16-comparator seven-object depth network, preserving tie order. S-CPU submits the seven keys and reads the ordered offsets. Bounded wait (512 polls); on timeout, disable offload and run original software sorter. This is actual worker code but no verified speedup; waiting and contention may make offloading small jobs slower.
- Save record offsets are unchanged, redirected to the first BW-RAM window `$00:6000..7FFF`; main CPU write enable initialized. The old 2 KiB save layout is retained; the rest of BW-RAM is reserved for future scene/streaming workspace. Back up saves before trying SA-1. The model checks cross-load of save data, not emulator-specific save-file size conventions.
- References: https://sneslab.net/wiki/SA-1 ; https://github.com/VitorVilela7/SNES-SA-1-doc/ ; https://snes.nesdev.org/wiki/User:Zathrontria/SA-1 ; https://wiki.superfamicom.org/sa-1 .

## Build and verification commands
From `source/snes` in the recovery kit, Python 3 with Pillow, NumPy, SciPy, SoundFile, and libgme for independent audio playback:

```sh
python build_milestone25.py bore1-m25.sfc
python build_milestone26_sa1.py bore1-m26.sfc
python verify_m25_stock.py bore1-m25.sfc
python test_m26_sa1.py
python test_m26_runtime.py
python verify_m26_extra.py
python verify_m25_brr.py
python verify_m7_audio.py
```

Both ROMs rebuilt byte-identically in this session. Stock main 20/20 suites plus 3 supplemental groups; SA-1 runtime header/mapping, 1,028 network cases, 48 stock/enhanced visual comparisons, forced fallback, cross-save load, all high-bank music/voice transfers, and three additional gameplay/UI/editor groups passed. 30/30 voice test SPCs and 4/4 original native songs sounded in libgme. `verification/` contains reports and raw logs. No cycle-accurate/full-system test or physical hardware test; don't claim FPS, hardware stability or a completed SA-1 port.

## Next prioritized work (not completed)
1. Obtain integrated emulator validation for both exact hashes; verify actual SA-1 reset/vector/permissions, 8 MiB mapper, BW-RAM write/read, input, VBlank and PPU and real SPC handshake, audio mixing and save behavior. Test real SA-1 board/compatible flashcart only after emulator pass. Profile worker wait time and bus contention versus stock; retain software fallback. If 8 MiB board/emulator fails, keep 4 MiB stock as compatibility fallback and build a separate 4 MiB SA-1 variant before retesting.
2. Batch projection/culling, object ordering and OAM assembly into larger SA-1 jobs so CPU can work in parallel, rather than wait on many short tasks. Measure actual frame time, move hot routines into I-RAM, use BW-RAM for transient sprite/scene caching, keep saves disjoint. Consider character-conversion DMA for genuinely dynamic graphics, hardware math for larger geometric jobs, and bit reader for lossless compressed assets only where profiling justifies them; none of these is implemented yet. Avoid offloading operations that cost more in transfers than they save.
3. Native audio paging: retain 30 voices, music sample fidelity and stereo, design reserved voice channels, dynamic sample residency and bounded upload requests. Test real music and voice concurrency; a larger ROM/SA-1 does not change SPC700's RAM. Add more soundtrack data only when resident/page boundaries are validated. Do not downsample the songs to fit.
4. Prioritize GBA graphical parity: live walls and occlusion, larger and scrolling environments, more furniture, full creature creator, fuller story/expansions and interfaces. Use upper ROM banks for real assets/content; reserve is not completion.
5. Keep GBA V15 and PR102 unchanged until a new independently verified build. GBA source PR #102 passed earlier CI; PR #101 is the separate jukebox-meter candidate. SNES M26 source has not been integrated on GitHub. Latest recoverable checkpoint is this kit and combined ROM package. Preserve older M23 as rollback.
