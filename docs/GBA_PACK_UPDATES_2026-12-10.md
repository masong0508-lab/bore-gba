# Optional GBA updates for EP4 through EP8

Use the extracted GBA directory from the December 9 Borezies / World War
complete set. Baseline commit `f5f84638c1bb99205d2cbb5703d7a1089afe533d`.
The standard build and the existing published set stay in place.

## Install

Back up the battery save and open the offline updater locally in Chrome.
Select the December 9 base, full game or a partially patched copy. Download
the new ROM and import a copy of the battery save under the new name.
Avoid cross-build emulator save states. The updater verifies every region
by SHA-256 and leaves untouched packs in their installed or absent state.

Alternatively apply the five new BPS files to one copy in succession.
Keep the original base and EP1 through EP3. The five updates commute.
Reapplying the historical EP4 patch overwrites EP5. In that case apply
both revised packs again. Do not use these on Creator or a different set.

* EP4 Bortua Fighter has nine rebalanced rivals, clearer special cues,
  updated outfit colors, move lists, a throw range fix and ten new pages.
* EP5 Night Shift is an original puzzle game for the previously missing
  number. Use Expansion Packs → Bortua Fighter → Fight Modes → EP5 Night
  Shift or boot the standalone ROM. Left/Right selects any of 12 bays.
  Press A to start or undo, R to retry, Start for help and B to return.
  Move crates onto the pads with the D-pad. Match par for gold. Awards
  last for the session. No battery storage is allocated.
* EP6 The Land Borefore Time has 32 story cards, revised mission briefs
  and new map details. Two bridge tasks were unreachable on land. Deliver
  four cut stone for the landing in mission 8 and twelve cloth for the
  sails in mission 12. The 47 saved task positions are unchanged.
* EP7 BOREagotchi adds five rounds of Star Catch, poses, directional
  cues, guidance for all 15 missions and twelve extra story pages.
* EP8 Borepilogue adds progress-sensitive hints for 54 objectives and
  twenty more closing pages. Original tasks and rewards remain intact.

## Reproduce

Use Python 3.11+, Unicorn 2.1.4, host GCC with ASan and UBSan, and
arm-none-eabi GCC 14.2.1 with binutils 2.44. Supply a new output path.

```sh
python3 tools/build_pack_updates.py /path/to/GBA /tmp/pack-updates
```

The builder pins the SHA-256 of both input ROMs and all seven patches.
It generates five BPS files, the standalone EP5, a self-contained HTML
updater and verification.json. Optionally pass `--test-rom /tmp/check.gba`
for local emulator checks. Keep that combined file out of the update ZIP.
The standard workflow builds the earlier set and publishes it on pushes
to main. This isolated builder uses the frozen files directly.

The seven legacy headers stay fixed. EP4 occupies [0x18E0000,0x19EB000)
and EP5 takes unused space [0x19EB000,0x1A20000) in the same legacy slot.
Keep both regions independently CRC-neutral. The eight logical pack
regions and prefix have independent SHA-256 checks. ROM length remains
28,704,768 bytes. All supported installations share CRC32 f38ed581.
The updated full test ROM has SHA-256
`49fa1d07f6dacc13ade00bcfe400a313bb9e58c993c1cde590c8e95480c385b3`.

## Verification and limits

Two builds produced identical BPS files, standalone ROM and combined
test ROM. Local checks included 30 existing host suites and all 128
original configurations upgraded with the five new BPS files. The builder
verified 1,296 mixed layouts by CRC, three orders, repeated application,
the original seven headers, protected bytes and independent BPS bounds.
Chromium produced the expected ROM bytes on base, full, partial and updated
inputs. Altered files and Creator were rejected.

Gameplay checks included 60 AI matches, 31 fighter menu routes, all 12
gold solutions in both EP5 versions in mGBA, three 16-chapter kingdom
simulations, all 32 Star Catch win patterns and 10,240 journal hint lines.
The pet save and kingdom save were read across versions. The mGBA libretro
core 0.11-199-0756cfb failed on the third kingdom save on both original
and updated builds. Repeated kingdom saves worked on gpSP. Keep backups
and use gpSP for that mode. Physical hardware and full manual playthroughs
of every campaign remain untested.
