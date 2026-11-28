# BORE 1 SNES milestone 6 — development candidate

This is a native 65816/PPU/SPC700 continuation of the GBA port, not a complete
conversion of the GBA game. M5 remains the rollback baseline.

## Candidate changes

- At nominal 60 Hz, 43,200 frames per life day (12 minutes versus M5's
  240-frame day). Four independent need timers: food 75 s, rest 60 s,
  wash 90 s, fun 60 s per visible bar segment. No wrap below zero.
  Existing eight-segment need bars, day counter, SRAM and controls are retained.
  These are SNES-specific approximations of the slower GBA pacing, not
  identical internal 100-point GBA rates. PAL timing is not yet compensated.
- Home and town have shaded 16x16 tile props and a diamond-pattern ground.
  Pre-baked 4bpp art uses the original tilemap, palette and collision anchors.
  No per-frame software renderer, extra DMA layer or expanded live object
  table. This is isometric-style art, not a true isometric camera.
- Four resident native songs: The Dipper Man and The Ticking Bomb (unchanged
  original GBA conversions), plus two new original SPC700 instrumental loops
  Porch Lights and Park After Dark. L/R cycles backward/forward; no additional
  external audio or MSU-1 media required. The two new tracks use a three-voice
  sequencer and tiny looped BRR samples rather than streaming PCM.
- 512 KiB LoROM candidate, fixed slots for four songs; upload remains capped
  at 128 bytes per frame and old save record layout is preserved.
  Sub-day timers reset on load; day and visible needs persist as before.

## Verification and release gate

Build from this directory with Python 3 and numpy/scipy:
```
python test_milestone5.py
python test_milestone6.py
python build_milestone6.py bore1-m6.sfc
```
The new workflow publishes a candidate only after both instruction-model
tests pass. These are not cycle-accurate, visual, or hardware tests.
Full-system SNES testing, actual SPC listening, PAL timing, and actual
frame-budget measurements remain required before a stable release.

## Next GBA-to-SNES parity work

1. Real logical isometric projection, camera and depth ordering with larger
   animated character sprites; preserve interaction and collision coordinates.
2. Named autonomous household members, relationships, individual needs,
   jobs and baby/pet care, with budgeted AI and save migration.
3. Skating physics, ramps, tricks, builder and larger neighborhoods.
4. Port additional authentic GBA soundtrack tracks from the verified
   immutable V14 source using the native_audio converter, prioritizing
   accurate instruments, eight-voice scheduling and ARAM budgets.
5. Port complete story missions and expansions; test on a full-system
   emulator and SNES hardware. Keep GBA and SNES artifacts separately labeled.

Do not claim feature parity or merge on a successful host test alone.
