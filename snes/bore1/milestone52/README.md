# BORE 1 SNES M52 — softer graphical Options

M52 extends M51 (dbfcbb8ecc0c3f97f294341c6b5e8a9db0048298). M51 passed its build, focused Options, growth and all three Snes9x system jobs, plus GBA and native SNES workflows; nine inherited jobs failed in the adapter because M51 did not export m35. M52 exposes that attribute and restores inherited model compatibility. M49 remains the last revision with every hosted gate green until M52 verification completes.

## Visual refinements

The eight GBA-inspired category icons retain their identity. Softer pale-blue and sage-green palettes, thin rounded capsules, continuous label/value surfaces, softened six-pixel glyphs with a middle coverage shade, smaller softened category icons, a continuous track with rounded position knob and discrete ticks, and a separate A-button action indicator replace M51's heavy segmented rectangles. Shared paper colors remove the severe seams under the live text. The help and controller footer use matching dark surfaces. Native 256x224 4bpp tile UI, no upscaling trick. Settings, row order, input, live feedback, save/reset semantics, old readers, gameplay, audio and screen ceiling unchanged. No new WRAM or SRAM allocation. M52 retains M51's forced-blank artwork entry, bounded row/value transfers, font and palette restoration, and cartridge sizes. Stock/SA-1 code-bank free bytes 1568/783, identical to M51. Non-Options asset regions are byte-identical. M51 ROMs reproduce exactly.

## Verification

Three focused local test groups passed on both instruction models, including every page, row selection, selector changes, reset, explicit save/cold Continue and prior reader compatibility, restoration of original UI font and palettes, exact M51 hashes and preservation outside permitted intervals. Local inherited flow and geometry passed through the repaired adapter; the longer batch hit the execution limit during legacy, so other inherited groups remain hosted gates. 401 recovered files verified. Model previews are reconstructed from emitted-ROM VRAM/CGRAM, not captured on hardware. M52 uses the same three real Snes9x configurations and preserved controller routes (including the M51 walking correction); M52 system testing remains pending. No physical hardware FPS claim. GBA code is unchanged in this milestone; exact M51 GBA build was green.

```sh
python -m pip install Pillow numpy scipy
python snes/bore1/milestone52/build_milestone52.py --out-dir build/m52
python snes/bore1/milestone52/test_milestone52.py -v
python snes/bore1/milestone52/verify_m52.py flow --out-dir build/verification
```

ROM SHA-256:
- stock: 1feaa04e76930e0ce0ca6b49e1428934b94052f38522edd304e5099108fcaddf
- SA-1: b6f8de5534616296480dbad7f875a8c868dcc70ffa98660f69e33df0754ef61c

Continue to improve actual graphical quality and native gameplay, no separate house hub or playable prison, ten-person visible ceiling, preserve prior songs, voices and all saved fields.
