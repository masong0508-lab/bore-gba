BORE 1 SNES — Milestone 10 (2026-11-27)
512 KiB native 65816 LoROM; M9 controls, maps, 58 mission slots, household and
all four native audio banks preserved. New timers are separate from movement,
combat and audio transfers. Nominal day at 60 Hz: 12 minutes (43,200 processed
frames); need decay per one of eight segments: hunger 120 sec, rest 180 sec,
hygiene 240 sec, fun 96 sec. Refilling a need resets its individual timer.
Existing SRAM format retained; sub-day timing phase is not persisted, as in M9.

Rebuild: python build_milestone10.py ../../SNES/BORE1_SNES_Milestone10.sfc
New regression: python test_milestone10.py (M9 baseline fails expected check).
Other M9/M8/M7/M6 regression functions were run against M10; the old timing
assertions are superseded by M10. The independent continuous-day test executes
43,200 frames without skipping timer quanta. All of these are CPU/PPU/APU-model
checks, not full-system emulator or real-console verification. See
verification/M10_RELEASE.json for scope. Back up saves. Full port unfinished.
