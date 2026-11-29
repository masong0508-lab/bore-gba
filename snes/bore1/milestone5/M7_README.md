# BORE 1 for SNES · Milestone 7 candidate

Open `bore1-m7.sfc` in a SNES emulator. Play starts at home. Press **Y** to add a housemate and **B** to remove one. The household holds the player and up to seven companions. Walk with the D-pad, press **A** to use furniture or the town door, and press **Start** to save.

Housemates walk to the fridge, bed, bath or pet when the corresponding need falls low. Each housemate faces the direction of travel, alternates strides and stands facing the last direction on arrival. They use the same resident 16×16 tiles as the player. The simulation gives one housemate a turn every five frames. A single movement or pose change writes four bytes of sprite data. Entering a scene or changing the roster refreshes all seven companion slots.

The life clock uses the console region to count 60 NTSC frames or 50 PAL frames per nominal second. A life day lasts about 12 minutes. M5 and M6 saves carry over household size, player needs, money and campaign progress. Companions start at their home positions with full needs on load.

## Build and verify

From this directory, with Python 3, a C compiler, NumPy, SciPy, SoundFile and libgme installed, run

```sh
python toukebox_to_spc.py
python test_milestone5.py
python test_milestone6.py
python test_milestone7.py -v
python build_milestone7.py bore1-m7.sfc
```

GitHub Actions packages the ROM and its SHA-256 checksum as `bore1-snes-m7-candidate`. The instruction tests cover sprite-write counts, direction and stride, scene visibility, region timing and save compatibility. The port still uses a tile-based home and town. The GBA isometric camera and full life simulation remain future work.
