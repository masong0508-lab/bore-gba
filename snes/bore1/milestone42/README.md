# BORE 1 SNES M42 — menu usability candidate

Continues the verified M41 relocation build (`9355c5d821bea0b685fd0e3cc2e262b88e565b7d`). The atlas now shows context-specific guidance for initial free home selection, own home, affordable relocation, insufficient cash, and community venues. Move fee remains 10 Jenes; normal A visits are free. X opens the venue directory after move-in; B or START restores the selected atlas lot and its overview or free-panned zoom position. Y opens construction. The help page now covers home, atlas and construction controls. Atlas labels receive a deterministic bright palette, and old help glyphs at the right margin are cleared.

No changes to saved records, campaign, audio, terrain or lot capacity. The only new transient RAM byte is $018C. New hint rows occupy physical ROM $200A00–$200B7F (stock CPU bank $40, SA-1 bank $80), after M40's relocated tables. Other non-code changes are restricted to help/atlas text tiles. Both M41 hashes and all 401 recovered source files reproduced; all five focused test groups, eight inherited growth tests and nine inherited model groups passed locally. Stock 4 MiB has 3,784 free bank-zero bytes; experimental SA-1 8 MiB has 2,999. Physical console and M42 full-system emulator verification remain outstanding; M41 remains the verified release until hosted gates pass.

## Reproduce

```sh
python -m pip install Pillow numpy scipy
python snes/bore1/milestone42/build_milestone42.py --out-dir build/m42
python snes/bore1/milestone42/test_milestone42.py -v
for g in growth flow geometry legacy audio zoom pan dense towns saves; do
  python snes/bore1/milestone42/verify_m42.py "$g" --out-dir build/m42/verification || exit 1
done
```

The candidate workflow also exercises the older growth and relocation routes on M42 and the new menu-specific Snes9x route for stock NTSC/PAL and SA-1 NTSC. Do not promote the candidate without reviewing those results. Next gameplay priority: independent interior geometry and property ownership; this menu pass deliberately precedes that larger port.
