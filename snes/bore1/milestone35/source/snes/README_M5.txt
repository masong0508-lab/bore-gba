BORE 1 SNES M5 — campaign/audio foundation

This is a native 65816 LoROM prototype, not a full port.
Build: python build_milestone5.py bore1.sfc
Test: python test_milestone5.py
Audio tests: install numpy, soundfile and libgme; python verify_audio.py
Regenerate audio (optional): compile brr.c with cc -shared -O3 -fPIC brr.c -o brr.so; import native_audio.encode_samples and make_spc with the exact V14 ROM from the manifest, tracks 0 and 31, echo bases 0xe000 and 0xf800, respectively. No additional downsampling.
Controls: D-pad move, A interact or strike, B remove family member/exit arena, Y add family member, SELECT next expansion group, X switch campaign, START save outside combat, L/R toggle native music. Audio loads at most 128 bytes per frame.
The eight mission ledgers and chapter totals are scaffolding; missions are not fully authored. Native title and Ticking Bomb are playable as independent SPC files; the integrated upload was tested in a modeled IPL harness, not a full-system emulator. GBA V14 remains unchanged.
