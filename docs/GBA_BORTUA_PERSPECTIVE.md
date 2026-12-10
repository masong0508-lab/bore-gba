# Bortua Fighter • GBA EP4 perspective update

This optional update replaces the EP4 region from 0x18E0000 up to, but
excluding, 0x19EB000. It keeps the December 10 Night Shift menu and any
installed EP5. The December 9 full game, base game and partial installs
are supported, as are copies with the first December 10 updates.

Use the offline updater with **EP4 only** selected. It creates a new ROM.
Back up your regular battery save and use a copy with the new ROM name.
Start the new build from its title screen. Emulator save states may
contain code or graphics data from the previous build. The original
December 9 EP4 patch covers the later EP5 area, so use the new patch
when installing or reinstalling EP4.

## Play

Open Expansion Packs → Bortua Fighter → Fight Modes. Press Start in
either mode to pause and open the move list.

* **Arcade** keeps the side view. A stone pier narrows toward the horizon.
  The edges of the fighting surface line up with the ring-out thresholds.
  Each of nine rivals has a different pair of distant landmarks. Pennants,
  boats and birds move independently. Shadows follow the pose of each foot.
* **BALLZ** uses Select to switch between Side, Chase and High. Side pulls
  back for jumps and wide spacing. Chase shifts sideways as fighters
  close in. High centers the ring even when both fighters are at the rim.
  The compass and perimeter lights turn with the arena. Blue and red gloves
  distinguish the fighters, including opponents with similar shirt colors.
  L jumps and R guards.

## Reproduce

Use the original GBA directory from the December 9 complete set at
`f5f84638c1bb99205d2cbb5703d7a1089afe533d`. Use a fresh output path.
The local builds used Python 3.12, NumPy 2.3.5, Unicorn 2.1.4, host GCC
with ASan and UBSan, ARM GCC 14.2.1 and binutils 2.44.

```sh
python3 tools/build_pack_updates.py /path/to/GBA /tmp/bortua --test-rom /tmp/bortua-check.gba
bash tools/test_bortua3d.sh
python3 tools/test_bortua_expansion.py
```

The new patch is `packs/BORE-EP4-BORTUA-FIGHTER.bps`. The combined test
ROM is local test material. Keep the normal release builder, main game,
Creator and historical release assets in place. The normal push workflow
publishes a complete legacy set and does not run this separate builder.

## Implementation

* `tools/pack_updates/arcade_view.py` shares 776 distinct compressed streams
  among 837 frame references. Every original stream compares byte for byte.
  This freed 73,972 bytes for both renderers. `arcade_view.c` uses the original
  fighter coordinates and animation clocks. The additional sprites are
  hidden during the special cutaway.
* `ballz_view.py` builds the patched pose tables and shaded tiles.
  `ballz_view.c` projects the fighters, shadows and circular mat through one
  camera, using fixed-point arithmetic. It reuses the original draw list,
  the old disc table and the reloadable code overlay. Live play uses sprite
  layers and reuses the background for near-stationary views. Intro and
  result screens use software drawing to keep the banners in front.
  The match step still lasts 1,097 timer ticks. A slow redraw may now catch
  up by seven steps, up from three. The collision and damage tables are the
  same as in the first December 10 update.
* The builder checks both the prior EP4 region and the complete prior
  installed layout by SHA-256. It checks the BPS write boundaries, the
  previous-to-current upgrade, 128 original installation layouts, 1,728
  mixed-layout CRCs, three patch orders and repeated application.
* The two local builds produced identical BPS, HTML, standalone Night Shift
  and combined ROM bytes. EP5–8 and standalone EP5 also matched the earlier
  December 10 files. Only the second test report adds native 3D hook counts.

## Checks and limitations

The host view test exercised 18,456 settled cameras, 36,912 switches,
4,608 jumps, 768 crossings and 864 software renders. The Thumb tests
checked the 837 mirrored pose pairs, nine stage transfers, platform edges,
48 live 3D frames and 24 cached draws. The native 3D test emulates DMA
and stubs the external rectangle fill and vertical wait. The emulator
runs exercise those routines in the game.

Controller replays in mGBA reached the Arcade champion screen, recorded
nine wins and the champion flag in BALLZ, switched cameras during a match,
paused, viewed the moves, resumed, quit to the shelf and entered Arcade.
A battery save with the champion record retained the same eight record
bytes on booting the earlier and updated builds. All 12 Night Shift bays
awarded gold through the updated menu. Local Chromium tests included the
earlier updates, partial installs, repeated installs and altered inputs.

Each cell below compares distinct images in rows 27–159 of 360 emulator
frames (6.03 seconds) on matching controller input. The earlier December 10
image count is on the left. New scenery can change that count, and a
different hit or ring-out can change the course of the fight. These are
short visual comparisons, not frame-rate guarantees.

| Input sequence | Arcade | Side | Chase | High |
| --- | ---: | ---: | ---: | ---: |
| Stage 1, mixed moves | 260 → 283 | 88 → 111 | 82 → 94 | 95 → 119 |
| Stage 1, jumps | 255 → 287 | 86 → 150 | 85 → 126 | 95 → 144 |
| Stage 2, mixed moves | 221 → 274 | 78 → 100 | 76 → 80 | 84 → 97 |

Physical GBA timing, every third-party emulator and full campaigns in
the other packs remain untested in this pass. Check response during camera
switches and the busiest close-up attack poses on hardware next. The
earlier [kingdom save caveat](GBA_PACK_UPDATES_2026-12-10.md) still applies.

## SHA-256

| File | Digest |
| --- | --- |
| EP4 patch | `d79aa077debe0487cada14171d4e97e8fce59f458f674ddf4671881ccf8827a3` |
| Updater | `f2e262e17cba501e2655bc868fc6c184769fa842a56e5b5daf5f826343a82354` |
| Combined test ROM with all packs updated | `e516696fee84c48667b6b6d58ea9b2bce2dd6955ba8b792af84a248e53d41575` |
