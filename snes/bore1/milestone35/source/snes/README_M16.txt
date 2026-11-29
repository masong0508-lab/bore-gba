BORE 1 M16 — source and verification

Requires Python 3, Pillow, NumPy and libgme for separate native audio playback verification.
From this directory:
  python build_milestone16.py ../../SNES/BORE1_SNES_Milestone16_Isometric.sfc
  python verify_m16.py ../../SNES/BORE1_SNES_Milestone16_Isometric.sfc
  python verify_m7_audio.py
  python render_m16_preview.py ../../previews

M13 adds a furniture layout editor, save extension, live coordinates and native sorting.
M14 adds the 8 KiB native OBJ tile page, four camera-dependent fixtures, and a needs HUD.
M15 interpolates movement and switches CGRAM lighting phases at game-time thresholds.
M16 adds four town foreground building sprites and two trees in a camera-dependent
OBJ page. Building footprint collision is evaluated in world coordinates. Action hint
text is cached and updated using a small 32-byte DMA only when the action changes.
The town graphics page is transferred only while the scene is blank, not while walking.
The tallest roofs are dimensioned to keep all opaque pixels below the upper HUD.

M16 preserves the 512 KiB cartridge size, M11 time settings, 58 missions, eight ledgers,
all four resident native soundtracks and the previous save format with optional layout extension.
Verification runs emitted 65816 CPU instructions against a deterministic PPU/DMA/SRAM/IPL
model. Native audio is verified separately with libgme. This does not establish cycle-accurate
frame timing, full-system emulator compatibility, or console compatibility.
