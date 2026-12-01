# BORE 1 SNES M44 — Options reliability and safe reset

M44 continues M43 at 2948646 (both regular GBA/SNES workflows and all 11 candidate build/model jobs passed, all three new Options system jobs failed at the save confirmation). M42 is the last fully verified release. M44 repairs the suspected timing hazard: after a long SRAM save, the notice is scheduled for the following normal menu frame, rather than writing its VRAM row after the save has potentially exhausted vblank. The new real-emulator workflow must verify the correction; the instruction model alone cannot prove PPU timing.

## Controls

Open Options from title or pause. L/R page, Up/Down row, Left/Right or A edit, SELECT resets the highlighted setting, B/START back. Data now has two distinct actions:

- **SAVE GAME:** A explicitly saves life and settings in a non-combat paused game. Confirmation is drawn on the following synchronized frame. Title and combat remain blocked.
- **RESET PREFS:** A opens confirmation; release and press A again to reset. Navigation or leaving the page cancels confirmation; holding A does not confirm. Resets day duration, camera, passive needs, lighting, menu repeat, clock display and default plot size to defaults. It does not reset appearance, room style, music selection, cash, ownership, terrain, household or any save record. Reset is not a save; use Save Game separately.

No new SRAM fields or modifications to M43's optional eight-byte extension. Transient bytes $01A1 and $01A2 hold reset confirmation and deferred save notice. The Options UI data is rearranged within the existing M43 ROM page; all non-UI banks, M40 tables, six songs and 30 voices remain byte-identical. Stock 4 MiB and experimental SA-1 8 MiB; final code-bank free space 1,928 and 1,143 bytes, respectively. No Earth or Sunman Sunrise. Independent volume controls still require native SPC mixer work and are not represented by fake sliders.

## Build / validate

    python -m pip install Pillow numpy scipy
    python snes/bore1/milestone44/build_milestone44.py --out-dir build/m44
    python snes/bore1/milestone44/test_milestone44.py -v
    for g in growth flow geometry legacy audio zoom pan dense towns saves; do
      python snes/bore1/milestone44/verify_m44.py "$g" --out-dir build/m44/verification || exit 1
    done

The M44 candidate workflow also runs the preserved growth, relocation, M42 menu, and M43 Options routes on M44, then uses the battery from the Options route to test the new reset controls, no auto-save and fresh-process Continue on stock NTSC/PAL and SA-1 NTSC. Do not label M44 fully verified until all hosted gates pass. Physical console validation remains outstanding.
