# BORE for Super NES • M63

Start with the 4 MiB BORE.sfc. The 8 MiB SA-1 version is experimental. The [player guide](START_HERE.txt) covers moving in, working, furnishing a room and continuing from a battery save.

## Handheld menus

The town menu uses the original BORE logo, glossy buttons and green focus. Play opens a player list with a gold frame. Changing the preset changes the voxel character on the left. Expansions has eight built-in stories. Left and Right update both the cover and mission summary. Pause has nine tiles including My Sim and Room. Y and X remain shortcuts. The original Up and Down path through the first seven commands is preserved. Move horizontally to reach the two shortcuts.

My Sim, Jobs, Skills, Skate and Household share a tab strip. Current stats, choices and records still come from the running game. Room Studio supports the existing finishes and camera angles. The original SNES HUD, service counters, Options and music players retain their own renderers. The Danny Steel crossover and numbered BPS patches are on GBA only.

## Art and memory

art.py reads the handheld glyphs, title and logo from source/fontdata.h, source/titleimg.h and source/titlelogo.h. The zlib RGB stream in town.vox is three pieces of BORE background art from mGBA on the 2029b59 cartridge (SHA-256 5e4135bc31b8e419f04f02796bb372dcd26c1998557155b64948bff7c604e416). In order these are the left and right 60 × 150 strips of the daylight Play screen at (0,0) and (180,0), then the 124 × 113 character room at (0,18) in Create a Bore.

menus.py draws each selection. tiles.py chooses one of four 16-color BG palettes per 8 × 8 tile and shares tiles across all choices on that screen. Each map uses 32 × 28 entries. The 128 low tile indices remain reserved for the live font and symbols. After the first upload a selection moves with a 1,792-byte map transfer under forced blank. Refresh the live fields before unblanking. The full GBA renderer does not run on SNES.

## Build from the repository root

Use Python 3.11 or 3.12 and Pillow 13.0.0. An extracted M63 source kit already includes both M61 inputs. Otherwise obtain them from the two artifacts recorded in ../milestone62/inputs.json, or rebuild M61 following its own README. The M63 builder checks each ROM and the canonical label map before touching any bytes.

```sh
m=snes/bore1/milestone63
for speed in standard safe; do
  gh run download 47201745134 -R masong0508-lab/bore-gba -n m61-$speed -D build/m61-$speed
done
python "$m/build_milestone63.py"
python "$m/package.py"
```

The four images and labels go in build/m63-standard and build/m63-safe. The player and source archives go in build/player. The source kit builds on the supplied M61 binaries. The full repository contains older emitters and the test harnesses.

## Validation from the full checkout

Follow the M61 README to obtain M59 inputs under build/baseline, M60 sound references under build/m60-{standard,safe}, and the M42 battery fixture under build/m42. Use the Snes9x libretro core at 204ea1c0b851f960cbf223075eb1c25641cb483c. Set CORE to the shared library. The model tests also use NumPy and SciPy.

```sh
m=snes/bore1/milestone63
python "$m/verify_models.py" --baseline build/baseline --out-dir build/model
for g in growth flow geometry legacy zoom pan dense towns saves; do
  python "$m/verify_inherited.py" "$g" --rom-dir build/m63-safe --out-dir build/inherited
done
for t in stock-ntsc stock-pal sa1-ntsc; do
  for s in standard safe; do
    python "$m/verify_system.py" gameplay --target "$t" --speed "$s" --core "$CORE" --output "build/tests/$s-$t"
  done
  python "$m/verify_system.py" audio --target "$t" --core "$CORE" --output "build/tests/audio-$t"
done
```

The smoke test uses controller input and read-only WRAM observations. It checks creation, campaign detail, room changes and cancellation, transfer confirmation, one-shift limits, invitations, routines, separate save slots, cold loads, damage to an optional extension, both skate entry routes, missed obstacles, a complete run and Pro Skater. The corrupt-save case supplies a modified copy of the battery to a fresh emulation instance. No live game state is injected.

## Allocation and limits

M61 is pinned to c9751fb40bb33208db7cdcc743e56ab0cd7a12e7. The bank-zero hooks end 965 bytes below $FFC0 on stock and 180 bytes below it on SA-1. The S-CPU calls the new code with JSL through CPU bank $60 or $A0 respectively. The new code starts at physical $300000 and has 10,675 bytes left in its 32 KiB window. Extra maps use four checked ROM windows in [$290000,$2B0000). The other art and skate lookup windows occupy parts of [$2E0000,$300000) and [$308000,$380000). The builder verifies vacant space, original hook instructions, bank lengths and the final SNES checksum.

WRAM $1C00–$1C63 holds the M62 live values, scratch, and validation staging. The optional 23-byte battery records start at relative offsets $0E00 and $0E40. Each consists of a version byte, 20 bytes of progress and two checks bound to the original slot. Save Game clears the version first and writes it last. A missing, damaged or out-of-range record leaves the new fields at defaults. Existing terrain, household and preference layouts are unchanged.

Towns retain the 16-lot and 24 × 24 limits, eight household members and ten visible people. The existing room footprints, six character looks and eight story choices are retained. Story selection does not load GBA patches. There is no separate house hub or playable prison. No streamed music or new voice banks. The 11 selectable songs, title-only track and 30 voices remain native. Hardware testing, independent room footprints, deeper story objectives and further skating courses remain open.
