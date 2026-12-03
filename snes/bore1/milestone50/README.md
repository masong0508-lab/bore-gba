# BORE 1 M50 — direct housemate interactions and faster town thumbnails

Continues verified M49 at ff4f5d48f142ac1875b3dc7bf609650e1b7bc5a0. All 14 M49 candidate jobs, regular native SNES regression and GBA build passed. M49 remains the verified fallback until the M50 hosted gates pass.

## SNES stock and experimental SA-1

Walk beside a companion in the owned home and press A to open the existing individual-housemate screen with that companion selected. Use A to chat or X to share a meal, and B/START to return directly to play at the same location. The original pause > My Sim > X route and its Back behavior remain. Doors and fixture interactions retain priority; if several residents are adjacent the lowest active roster slot wins. Unspawned companions and other lots do not trigger the interaction.

The walking scheduler uses max(3, active companions) turns instead of always seven. A single companion is eligible every third turn rather than every seventh; seven companions retain their existing cadence. One actor per eligible frame, existing idle fast path, collision protection, need rates and deferred OAM updates remain. No new actors, SRAM, WRAM fields or art. All bytes beyond the code bank match M49. Both prior hashes reproduce. ROM sizes are unchanged (stock 4 MiB, experimental SA-1 8 MiB); free bank-zero bytes 2002/1217. No separate house hub or playable prison.

## GBA

Town thumbnail rows sample at most two world diagonals. Compute two 64-byte lot-owner rows per distinct projected row sum, scanning in reverse so the lowest visible lot index still wins overlaps. Reuse the two rows for all pixels on that diagonal. Local stack scratch is independent of nbScr.t, which can be the town being rendered. Exact pixel-equivalence test extracted from production C passes under UBSan across 770 renders with variable dimensions, seasons, decorated terrain, irregular towns, overlaps and hidden moonbase lots. Source town stays byte-identical. In an empty 64x64 town, lot-slot inspections for a 72x45 thumbnail fall from 78,384 to 2,160 (97.2% fewer); a 40x18 thumbnail falls from 17,280 to 864 (95% fewer). These are lookup-work counts, not hardware FPS measurements. The full GBA toolchain and other regressions are hosted gates.

## Verification

Five M50 focused groups and inherited gameplay flow passed locally on both emitted-instruction models, including direct controller interaction, priority/selection, adaptive cadence, exact M49 hashes, unchanged assets, previous collision and navigation behavior. Original 401-file recovery manifest passed. Added a real Snes9x direct-interaction controller route to existing growth, relocation, menu, Options, reset, life and walking routes. All ten inherited groups and stock NTSC/PAL and SA-1 NTSC system tests are hosted gates; physical hardware untested.

```sh
python snes/bore1/milestone50/build_milestone50.py --out-dir build/m50
python snes/bore1/milestone50/test_milestone50.py -v
python snes/bore1/milestone50/verify_m50.py flow --out-dir build/verification
python tools/test_nbthumb.py
```

ROM SHA-256:
- stock: fff0d56f20e7dd87b0d38fec620a6a9908879612855a72d6248884461e8bfdea
- SA-1: acc781f336a4548ff986ee5628e1011ca9292b1efbbaa98dcdbc83676e1fa6d4

Next: directional art and depth ordering, personal schedules/aging, further career/family/skating mechanics and measured GBA optimization. Preserve existing saves, all prior milestone source, ordinary life gameplay, the ten-person visible ceiling and original soundtrack.
