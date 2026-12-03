# BORE 1 M54 — expanded native Jukebox candidate

Continues M53 e6144cdc4c05a3d4ba795334c21abf0cfb265ba0 and fully verified M52 5db52cb4aee79931ffbb0f0923f900b6d42e6f22. M52 remains the verified fallback; M53's initial failure was an inherited assertion expecting the old Options heading/footer, not the save/reset test. The M53 test adapter now explicitly checks the new headings, context help and compact footer. Preserve the old tests unchanged.

M53's three standalone SPC conversions passed on CI run 47024047683. AIM AND SHOOT: 171.85 seconds, 3130/3242 events, 0 clipping, 43,700-byte upload. AMIGA MUSIC: 96.19 seconds, 743/743 events, 0 clipping, 44,554-byte upload. EMERGENCY ON THE DANCE FLOOR: 88.18 seconds, 4159/4349 events, 0 clipping, 47,624-byte upload. These are sequenced SPC700/BRR conversions, not PCM streaming. Exact payload hashes are required at M54 build time. No Earth or Sunman Sunrise.

The proposed integrated M54 build uses a ten-row one-line Jukebox (nine songs and the original voice mode), with all new tracks reachable via ordinary controller navigation. Original six song IDs, voice ID 5 and payloads are untouched; new IDs 8–10. The Options soundtrack selector retains its existing seven choices and shows JUKEBOX TRACK when a new track is active; all nine songs are selected through Jukebox. No SRAM or WRAM allocations, no cartridge enlargement. New payload slots begin at physical $230000, $240000, $250000; expanded text is in bank 30 at $E000. Every placement asserts an empty target region; all code patches are guarded, and the remaining bank-zero space is checked. The standard ROM retains the 128-byte upload cap; the separate experimental ROM uses 192. Real Snes9x tests compare native completion and captured audio output on stock NTSC/PAL and experimental SA-1 NTSC. Full inherited M52 geometry/life/save/system verification must still be run before promoting M54. Never present it as verified based only on standalone conversions.

Build with the three exact M53 track binaries in a single directory:
    python snes/bore1/milestone54/build_milestone54.py --tracks build/audio --out-dir build/m54
    python snes/bore1/milestone54/test_milestone54.py --tracks build/audio --out-dir build/m54-model

Keep M52 and all historical milestones recoverable. Record any CI failures and repair them rather than weakening assertions.
