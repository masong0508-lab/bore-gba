# BORE GBA • EP4–8 Plus

## Install on a copy

1. Back up your ROM and battery save. Extract the GBA file from the ZIP first.
2. Open the offline HTML updater in a browser. Select your December 9 GBA game, including a partial installation, or either December 10 update. The updater recognizes Bortua Perspective. It checks the base and each pack locally.
3. Leave all five boxes checked and choose **Download updated ROM**. The original stays in place. Load the new copy from its title screen. If your emulator matches by filename, give a copy of your battery save the new ROM's name while retaining its save extension. Avoid loading a save state made with an older ROM.

**Kingdom save warning.** Using an existing realm in the mGBA libretro core, the third save failed and the second remained intact. This also happened on the previous release. gpSP wrote the third and fourth saves, and mGBA read the fourth. Keep a backup and verify a fresh load before relying on a save. The base flash routines remain unchanged.

The first 26,083,328 bytes, including the main game and EP1–3, stay byte-identical to your input. With a base-only ROM, EP1–3 remain absent. Creator and other releases are outside the supported set.

For a manual installation, apply the five included BPS files to the same working copy, carrying each result forward. The five supplied patches work in any order. The older **December 9 EP4** patch also writes the space now used by EP5. If you apply that old patch later, reapply the new EP4 and EP5. The updater checks for a compatible EP4 menu before adding Night Shift. The separate Night Shift cartridge runs on its own.

## Play

### EP4 • Bortua Fighter

Open **Fight Modes → Rival Practice**. Pick Arcade or BALLZ and any of the nine rivals, including BORAL. One round returns you to the shelf without updating ladder results. The regular ladders still use their original record format.

- **2D Arcade** shows inward arrows near the ends of the pier. When the fighters' tops are too similar, the rival changes to a contrasting color. BORAL keeps his chrome. Up jumps, Down crouches and L or R guards.
- **3D BALLZ** uses cyan for you and red for your rival. The outside of a fighter's ring turns amber near the boundary. Select cycles through Side, Chase and High. L jumps and R guards. Start opens the pause menu with the move list.

### EP5 • Night Shift

Open **Bortua Fighter → Fight Modes → EP5 Night Shift**. The original twelve bays now lead into twelve more, for four zones of six. Left and Right change bays. Up and Down change zones. Press A to start, then push orange crates onto green pads with the D-pad.

L shows the next push along the par route. Follow the dots and push in the gold arrow's direction. A undoes a move. R restarts, Start shows help and B returns. A warning flags blocked crates. Finish at or under par for gold. Medals last for the session.

### EP6 • The Land Borefore Time

Press Select on an open chapter, then turn to the second page for Pip and Kit's survey. All 16 chapters have surveys. Chapter 9 now asks for 36 road cells. Chapter 12 requires 12 cloth and 60 deliveries in one visit. Chapters 9, 12 and 14 pay 6,500, 7,500 and 8,500 respectively. Look for four kinds of trees, animated surf, clearer roads and workshop signs, and lights on the growing castle.

### EP7 • BOREagotchi!

The handheld shows hatch progress, hunger and happiness. **Play** now has six games. In **Moon Hop**, press A just before each rock reaches your feet. In **Fruit Trail**, use the D-pad to collect every diamond before running out of steps. A restarts the current board. Both games have five rounds. The 15 missions, 45 task positions and 20-byte pet record are preserved.

### EP8 • BOREpilogue

Open **Pause → Story → Mission** during an active mission. Hold R in the journal to open **The Gold Watch**. The first puzzle corresponds to your current chapter. L and R browse all 20 watches. Use Left and Right to choose a dial. A turns every dial with a gold rim a quarter turn clockwise. Point all hands up. Up undoes a turn, Down resets, and B returns to the journal. Each solution reveals a note. Match par for a perfect mark. Marks last until you leave the watch. Story tasks and rewards stay unchanged.

## Verification

- Two local builds matched byte for byte for the combined ROM, patches and standalone cartridge. The offline updater was tested in Chromium with both December 10 installations, the December 9 inputs, mixed packs, missing dependencies and damaged inputs.
- The builder applied all five patches to each of the 128 original configurations, checked three installation orders and repeat application, and verified CRC compatibility for 7,680 layouts by composing equal-length region checks. Gameplay tests used the assembled ROMs.
- In mGBA, both Bortua ladders reached champion. Practice preserved the champion record in both modes. Side, Chase, High, pause, resume and the move list worked. The 360-frame recordings in the four views had the same visible change counts and timer transitions as Perspective.
- Integrated and standalone Night Shift completed 24 gold bays each in mGBA. Host checks included 879 moves and undos, 879 guided moves, 7,733 warning checks and 192,000 mixed actions.
- Three kingdom simulations completed 16 chapters and 48 objectives by day 43 with 311 residents each. The simulations do not exercise the flash save driver. See the save warning above.
- Both new pet games reached five wins in mGBA. The 20 watches took 126 turns at par. The replay verified all 20 notes, undo, reset, page wrap, journal return and unchanged save memory.
- These tests used emulation and host builds. Physical GBA timing and save behavior remain unverified.

## Rebuild

Use the extracted December 9 GBA directory from `f5f84638c1bb99205d2cbb5703d7a1089afe533d` and the toolchain listed in the Bortua Perspective notes. The two optional installed images enable the wider mixed-version test matrix. Use fresh output paths.

```sh
python3 tools/build_pack_updates.py /path/to/GBA /tmp/bore-plus \
  --test-rom /tmp/bore-plus.gba \
  --installed /path/to/dec10-all.gba --installed /path/to/perspective.gba
bash tools/test_bortua3d.sh
python3 tools/test_bortua_expansion.py
```

The combined test ROM is private build material. Its SHA-256 is
`e721db0a7b47f9c8b2aaf64cd41a07e380c1b80662d90c816688ec37fdd87a26`.
Standalone EP5 has SHA-256
`c8eaa4765915030f319349955411b475053a4a43d663e0a73e6b4b63953dbfe8`.
The shared ROM CRC32 is `f38ed581`. Use the region SHA-256 values in
`verification.json` to distinguish versions.
