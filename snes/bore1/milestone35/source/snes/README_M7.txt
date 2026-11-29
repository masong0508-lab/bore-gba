BORE 1 SNES Milestone 7 — November 27, 2026
Native 65816 LoROM, 512 KiB. This is a playable foundation/prototype, not the finished port or eventual SA-1 release.

ROM: BORE1_SNES_Milestone7.sfc
SHA256 bb74d0a3875dbc25cefd75591d1248cdb877b7b07da4a5f58b008d9c3194f610

CONTROLS
D-pad move; A interact/strike; B remove household member/leave arena;
Y add household member; SELECT next expansion group; X switch campaign;
START save outside combat; R next track; L previous track; L+R hidden
Tree-Age original. During upload, movement/interactions continue, but
additional track changes are ignored until the current transfer finishes.
Follow the goal shown on the HUD and report to the mission desk.

CHANGES FROM M5
58 mission slots with 232 rotating chapter objectives, not fully authored
story chapters. Activities only credit the matching active campaign.
Immediate direction changes, opposing input cancellation, and forced
blank during map/OBJ/HUD transitions. Long HUD text uses DMA. SRAM
layout is preserved; legacy in-progress activity flags may still count
once under the new objective rules. Four shared arenas, eight household
members, no dojos. Arcade removal selection remains pending.

Four native SPC700 arrangements: Dipper Man, Ticking Bomb, Sunman Sunrise,
and hidden Tree-Age in Action (Fast) Original. Original source recordings
remain intact in the GBA V14 baseline. The SNES arrangements use an
8-voice limit and BRR compression; they are not lossless copies. Additional
tracks fit in resident audio RAM without extra spectral downsampling;
40 other catalog entries require future paging/arrangement work. Bounded
IPL loader transfers at most 128 bytes per modeled frame. Full uploads
can take several seconds. Optional MSU fallback was modeled, not hardware tested.

REBUILD AND TEST (Python 3; no external assembler required)
  cd snes
  python build_milestone7.py ../BORE1_SNES_Milestone7.sfc
  python test_prototype.py
  python test_milestone4.py
  python test_milestone5.py
  python test_milestone6.py
  python test_milestone7.py
  python -c "import test_milestone6 as t,build_milestone7 as b; print(t.test(b))"
  python verify_m7_audio.py  # requires libgme.so.0, numpy, soundfile
The final ROM was reproducibly rebuilt from this source. Test JSONs
include ROM hashes, results and actual modeled instruction counts.
The CPU/PPU/IPL tests are from a custom instruction/register harness, not
a full-system emulator. SPC images are independently played in libgme.
Real console timing, flicker elimination, and SRAM hardware persistence
are not certified. Save backups before testing.

GBA
Existing V14 full ROM SHA256 adc952e998e08ec112164d68fc454d207d3b40a0083e52fe64fae54db1406493
is unchanged. Seven expansion patches and 44 catalog entries remain.
The accompanying GBA source stereo meter correction is on PR #101,
commit 9222d1592c86dab3c293dc7dd055d8a0f5df9fc4. Host test, ASan/UBSan
and isolated ARMv4T compilation passed. Full source rebuild not yet verified.
The SNES source in this kit is local, not asserted to be in GitHub.
