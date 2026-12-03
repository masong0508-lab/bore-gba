# BORE 1 SNES M51 — graphical GBA-style Options

Extends M50 at 85b9e2d921ae7eb6fcd8b44cd3e0f827972e11be; M49 is the verified fallback. M50 passed build/model jobs but two emulator walking tests failed, and the GBA toolchain rejected an undeclared memset. M51 replaces the GBA memset with an explicit bounded initialization loop (770 pixel-identical host UBSan renders); the newer walking route samples each frame instead of every 12, to test the exact care-on-arrival transition at the faster M50 cadence. Real-emulator confirmation remains outstanding.

## Options

Direct adaptation of the GBA `source/optscreen.h` design, including its actual eight 7×7 icon patterns in the SNES's established order. Native 4bpp art: dark-blue backdrop, light-blue rounded panel, glossy tabs, green selected row, inset light-blue values, directional chevrons, actual discrete position indicators, context/help well and action controls. The old text-only options presentation is replaced, not a new gameplay scene. Native 256×224 frame. All existing twelve setting/action rows (including repeated entries across tabs) retain their behavior, eight categories, help, controller navigation, per-page row memory, explicit save and two-press safe reset. No invented volume sliders or unsupported settings. L/R tab, Up/Down row, Left/Right/A change, SELECT default, B/START back. All existing gameplay remains intact.

New 4bpp artwork and temporary opaque glyphs are loaded only on Options entry during forced blank; original art and palette are restored on exit. New row updates use bounded 64-byte DMA transfers, value and position indicator 28-byte transfers, using existing scratch. Art upload is split into at most 4096-byte chunks. No new persistent fields or WRAM allocations. New assets in physical ROM page $218000–$21FFFF and replacement of the existing Options map/value intervals. All other non-code bytes preserved, both M50 hashes reproduced. ROMs remain stock 4 MiB and experimental SA-1 8 MiB; free code-bank bytes 1568/783. Native six songs and 30 voice clips unchanged.

## Verification

Three focused local groups passed on both emitted-instruction models: all eight pages and focus/selection, live value editing and graphics restoration, paused save/cold Continue and non-destructive reset including old-reader compatibility, and exact previous ROM hashes and changed-interval check. Rendered previews are reconstructed from actual modeled VRAM/CGRAM; not captured on a physical console. The M51 candidate workflow retains inherited tests and three full-system Snes9x configurations; includes the preserved M43 Options save route (all eight screens) and the per-frame walking route. M49 remains the verified fallback until the new hosted gates pass. Physical hardware untested. GBA's full devkitARM build has not yet been rerun at this revision.

```sh
python snes/bore1/milestone51/build_milestone51.py --out-dir build/m51
python snes/bore1/milestone51/test_milestone51.py -v
python tools/test_nbthumb.py
```

ROM SHA-256:
- stock: 51822b6393c6bec6dbf3f7614cdb0b3c8b57d5379ea19d308a0f9557781429e1
- SA-1: 7ee845a5275aaa8c4e6947cd0b8b647e4924e322f6972ee30a489a1648b928ec

Next: add only settings backed by real simulation/audio subsystems, maintain the GBA-like menu design, preserve the ten-person ceiling and no playable prison or separate house hub.
