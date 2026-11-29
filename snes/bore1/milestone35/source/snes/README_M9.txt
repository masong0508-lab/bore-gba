BORE 1 SNES — Milestone 9 (2026-11-27)
Native 65816 LoROM, 512 KiB. Playable port prototype, not a full port.

M9 CHANGES
- 58 distinct draft mission names across all eight campaign ledgers.
- Mission and chapter counters start at 01 and display their totals; a
  completed campaign explicitly reads ALL MISSIONS CLEARED.
- Added a town clinic at the middle of the top row of stations. Press A
  on or cardinally adjacent to it. Rest and wash refill for 5 jenes;
  insufficient funds leave the state unchanged. The clinic does not grant
  unrelated campaign credit.
- Feedback when no station is in reach or a rival is outside strike range.
- Needs decay once per 720 processed game frames rather than every 240.
  A day advances every 3600 processed frames rather than every 240
  (nominally 12 seconds and 60 seconds at 60Hz, not wall-clock guarantees).
- Added a bounded 40-byte DMA for the mission title. The normal HUD still
  needs 100 modeled direct tile writes. Existing SRAM format, all four
  native audio banks, adjacent interaction and larger sprites are retained.

CONTROLS
D-pad move; A interact/strike; Y/B add/remove a household member outside
combat; B exit an arena; SELECT next expansion group; X switch campaign;
START save outside combat; L/R switch public music; L+R hidden original.
Follow the objective and report back at the mission desk. Music changes
are ignored during the currently active transfer.

REBUILD AND VERIFY (Python 3)
cd source/snes
python build_milestone9.py ../../SNES/BORE1_SNES_Milestone9.sfc
python test_milestone9.py
python test_m9_clinic.py
python -c 'import test_milestone6 as t,build_milestone9 as b; print(t.test(b))'
python -c 'import test_milestone7 as t,build_milestone9 as b; print(t.test(b))'
python -c 'import test_milestone8 as t,build_milestone9 as b; print(t.test(b))'
python -c 'import test_m8_save_and_audio as t,build_milestone9 as b; t.b=b; print(t.test())'

VERIFICATION
Six targeted regression suites passed on the exact distributed build:
5,863 modeled frames and 16,223,827 executed CPU instructions combined.
The new tests failed before implementation and passed afterward. Tests
cover all 58 mission title slots and the completion display; they do not
constitute a full story playthrough. All four native song payloads are
byte-identical to M7, and the M9 integrated upload protocol was modeled.
The source was rebuilt and the ROM checksum validated. Full-system SNES
emulator, real-console rendering/timing and hardware save tests are still
outstanding. The mission names are draft labels for the existing chapter
activity framework, not 58 newly written campaigns. Back up your saves.

SNES SHA256: 847ccbcab31d1de017bf7cbf5303a90670a4d2c2279bc223be15450a023fd7f8
GBA V14 remains unchanged; seven expansion patches and the prior content
lock report are preserved. PR #101's newer native GBA source build was
still pending at the start of this pass. SNES M9 source is local, in this
archive; not yet integrated into GitHub.
