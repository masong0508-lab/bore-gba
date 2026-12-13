# BORE for Super NES • M62

Play the standard 4 MiB LoROM first. The 8 MiB SA-1 build is experimental. Each mapper has standard (448) and conservative (128) transfer variants with the same gameplay. See [the controller guide](START_HERE.txt) for a first day and how to continue a battery save.

## What changed

- The title, Play, character presets, town picker, story selection, story detail, Pause, exit confirmation and Help use new 256 × 224 tilemaps. The Continue notice reads the active save status. Existing map, in-world, Options, Jukebox and service renderers retain their native controls.
- START then Y opens My Sim. L/R browse Life, Jobs, Skills and Skate. The household page connects to the existing resident list, food, social and movement systems. Each companion gets a routine preference. Existing care requests and urgent needs take priority over that preference.
- Nine career tracks have individual pay and skill requirements. Career shifts share one daily limit even across transfers. Training affects the same needs and money as the rest of the game. Successful community activities can raise skills. Logic uses the existing Study counter.
- START then X at the active home opens Room Studio. Preview four finishes and four camera angles. Apply, return without applying or continue into furniture placement.
- Boardwalk Jam has three increasingly fast laps, jumps, flips, grinds, bails, chain bonuses, skill progression and saved personal bests. Reach 12 to qualify for Pro Skater. The Skate Park counter in Green Suburb also opens the game with X. The two original counter actions remain available.

## Build from the repository root

Use Python 3.11 or 3.12 and Pillow 13.0.0. An extracted M62 source kit already includes both M61 inputs. Otherwise obtain them from the two artifacts recorded in inputs.json, or rebuild M61 following its own README. The M62 builder checks each ROM and the canonical label map before touching any bytes.

```sh
m=snes/bore1/milestone62
for speed in standard safe; do
  gh run download 47201745134 -R masong0508-lab/bore-gba -n m61-$speed -D build/m61-$speed
done
python "$m/build_milestone62.py"
python "$m/package.py"
```

The four images and labels go in build/m62-standard and build/m62-safe. The player and source archives go in build/player. The source kit builds on the supplied M61 binaries. The full repository contains older emitters and the test harnesses.

## Validation from the full checkout

Follow the M61 README to obtain M59 inputs under build/baseline, M60 sound references under build/m60-{standard,safe}, and the M42 battery fixture under build/m42. Use the Snes9x libretro core at 204ea1c0b851f960cbf223075eb1c25641cb483c. Set CORE to the shared library. The model tests also use NumPy and SciPy.

```sh
m=snes/bore1/milestone62
python "$m/verify_models.py" --baseline build/baseline --out-dir build/model
for g in growth flow geometry legacy zoom pan dense towns saves; do
  python "$m/verify_inherited.py" "$g" --rom-dir build/m62-safe --out-dir build/inherited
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

M61 is pinned to c9751fb40bb33208db7cdcc743e56ab0cd7a12e7. The bank-zero hooks end 996 bytes below $FFC0 on stock and 211 bytes below it on SA-1. The S-CPU calls the new code with JSL through CPU bank $60 or $A0 respectively. The new code starts at physical $300000 and has 15,525 bytes left in its 32 KiB window. The art and skate lookup windows occupy parts of [$2E0000,$300000) and [$308000,$380000). The builder verifies vacant space, original hook instructions, bank lengths and the final SNES checksum.

WRAM $1C00–$1C63 holds new live values, scratch, and validation staging. The optional 23-byte battery records start at relative offsets $0E00 and $0E40. Each consists of a version byte, 20 bytes of progress and two checks bound to the original slot. Save Game clears the version first and writes it last. A missing, damaged or out-of-range record leaves the new fields at defaults. Existing terrain, household and preference layouts are unchanged.

Towns retain the 16-lot and 24 × 24 limits, eight household members and ten visible people. The existing room footprints, six character looks and eight story choices are retained. Story selection does not load GBA patches. There is no separate house hub or playable prison. No streamed music or new voice banks. The 11 selectable songs, title-only track and 30 voices remain native. Hardware testing, independent room footprints, deeper story objectives and further skating courses remain open.
