# BORE 1 M61

M61 builds the recovered isometric game on the verified M60 cartridges. The standard and safe packages each contain a 4 MiB stock LoROM and an 8 MiB experimental SA-1 ROM, their label maps, SHA-256 sums and the source commit. The source kit includes the pinned build inputs and the M42 battery-fixture cartridges. [Release status and hashes](../../../docs/BORE1_BUILD_STATUS.json)

## Playing

**Jukebox.** Press A on another selection during a load. The status shows QUEUED and that selection starts when the active transfer finishes. A on a third selection replaces the queued choice. A on the song already loading clears the queue. D-pad movement alone leaves the request in place. B exits and clears the queue while the current transfer continues. X previews a clip in voice mode. The 11 public songs, title-only Dipper Man, original fast Tree-Age, improved AIM AND SHOOT and 30 voice clips use the M60 audio payloads.

**Career.** Eight existing GBA-derived venue actions now give their source Logic points to the saved SNES Study stat. Play a Cabinet, Fix the Machines, Work the Teller, Darts, Use a Computer, Shelve Books and Mission Control Shift give one point each. Flight Simulator gives two. Library Study retains its one-point credit. Study caps at 99. The skill learned on a paid shift counts toward that shift’s promotion. At ten shifts and two Study the wage is 12 Jenes, and at twenty shifts and four Study it is 16. An action rejected for price or fatigue earns no skill credit.

**Household.** At the grocery counter, choose GROCERIES FOR HOME for 40 Jenes. The purchase adds two food points for the player and three for each active companion, up to eight food points each. The source action feeds the household on GBA. This adaptation uses the SNES need scale and the existing seven companion records. Save Game persists the result through the existing checksummed records.

## Memory and transfer budgets

Three 184-byte venue graphics tables moved from bank zero to physical ROM [$220000,$220228), mapped at $44:8000 on stock and $84:8000 on SA-1. Four original indexed loads call three short readers. The vacated table area holds the repacked M57–M60 executable tail. Before new features this recovered 500 contiguous bytes on standard and 454 on safe, giving both editions 1,338 bytes on stock and 553 on SA-1. The new music and gameplay code consumes 177 bytes. Final space before $FFC0 is **1,161 stock / 376 SA-1** in both editions.

The Jukebox uses transient WRAM $01FB for the pending track and text bank 30:$F600–$F73F for status. Venue effects use physical ROM [$2D8000,$2D85C0) and text bank 30:$F480–$F53F. All payload, battery and cartridge sizes remain those of M60. The Jukebox starts one bounded chunk on the frame the IPL handshake succeeds, then uses the existing 448-byte standard or 128-byte safe transfer budget. Outside the Jukebox the existing limits are 192 or 128 bytes per frame.

## Native music measurements

Each pair below is the sum of the first-audible frame across the 11 songs, measured from the A press for each song. The four inputs tested during an active upload each registered within one emulated video frame. Individual-song results and input timings are in the audio artifacts.

| Snes9x configuration | Standard M60 → M61 | Safe M60 → M61 |
| --- | ---: | ---: |
| Stock NTSC | 1,431 → 1,426 | 4,708 → 4,697 |
| Stock PAL | 1,415 → 1,410 | 4,692 → 4,681 |
| SA-1 NTSC | 1,431 → 1,426 | 4,708 → 4,697 |

The complete resident bank still loads between songs. The Jukebox queue lets the player confirm another choice during that interval.

## Reproduce

Use Python 3.11 from the repository root. Skip the three GitHub downloads if using the M61 source kit with its included inputs.

```sh
python -m pip install Pillow==13.0.0 numpy==2.4.6 scipy==1.17.1
gh run download 47154707785 -R masong0508-lab/bore-gba -n m59-turbo-experimental -D build/baseline/standard
gh run download 47154707785 -R masong0508-lab/bore-gba -n m59-safe-candidate -D build/baseline/safe
gh run download 47021394524 -R masong0508-lab/bore-gba -n bore1-m42-reference -D build/m42
(cd build/m42 && sha256sum -c SHA256SUMS.txt)
python -c 'import sys;sys.path.insert(0,"tools");import build_bore1_release as b;assert b.verify_sources()==401'
for speed in standard safe; do
  (cd "build/baseline/$speed" && sha256sum -c SHA256SUMS.txt) || exit 1
  for m in 60 61; do
    python "snes/bore1/milestone$m/build_milestone$m.py" --baseline build/baseline --speed "$speed" --out-dir "build/m$m-$speed" || exit 1
  done
done
```

The M61 builder checks the ROM and canonical label map against the M60 release before changing either. It checks each feature's changed ranges and the previous audio banks, then updates the cartridge title and checksum. If the M59 download expires, use the archived source kit or reproduce the verified inputs using the [M59 emitter](../milestone59/).

## Regression suite

From the same directory, use the pinned Snes9x core for all system tests. The model reports exercise the emitted cartridge instructions. The emulator routes include real controller input, old-battery import, explicit saves and cold Continue, the 12-entry Jukebox route, and a separate first-audible comparison across 11 songs. The PCM test counts emulated video frames from A to the first peak above 100 after at least eight quiet upload frames. Voice mode has a separate clip-playback check. Physical hardware timing is unmeasured.

```sh
set -e
m61=snes/bore1/milestone61
python "$m61/test_capacity.py" --baseline build/baseline --out-dir build/model
for speed in standard safe; do
  for suite in transitions gameplay; do
    python "$m61/test_$suite.py" --rom-dir "build/m61-$speed" --out-dir "build/model/$speed"
  done
done
python "$m61/verify_models.py" --baseline build/baseline --out-dir build/model
for group in growth flow geometry legacy zoom pan dense towns saves; do
  python "$m61/verify_inherited.py" "$group" --rom-dir build/m61-safe --out-dir build/inherited
done
git clone https://github.com/snes9xgit/snes9x.git build/snes9x
git -C build/snes9x checkout --detach 204ea1c0b851f960cbf223075eb1c25641cb483c
make -C build/snes9x/libretro -j2
core=build/snes9x/libretro/snes9x_libretro.so
for target in stock-ntsc stock-pal sa1-ntsc; do
  python "$m61/verify_system.py" audio --core "$core" --target "$target" --output "build/audio/$target"
  for speed in standard safe; do
    python "$m61/verify_system.py" gameplay --core "$core" --target "$target" --speed "$speed" --output "build/full/$target/$speed"
  done
done
```

The regular GBA and native SNES workflows cover the current GBA cartridges and expansion packs, the recovered GBA variants and the historical SNES lines. [M61 workflow](../../../.github/workflows/bore1-m61.yml) · [GBA workflow](../../../.github/workflows/build.yml) · [Native regression](../../../.github/workflows/bore1-snes.yml)
