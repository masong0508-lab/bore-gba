# BORE 1 M48 — companion behavior and GBA construction optimization

This milestone continues M47 at f0efbeda28a28aeba2e6dfed07842f39855936de. M46 is the last fully verified SNES fallback at publication; M47's regular GBA build passed, while its hosted SNES gates had not yet finished.

## SNES stock and experimental SA-1
Companions in the owned home choose the lowest of their four needs below 3 after the need-drain step. Equal values retain the original food/rest/cleanliness/fun order. Active requests are not changed until completed or explicitly cancelled by sharing food. Companion movement alternates native resident tiles 96 and 98 by cell parity, returning to the standing tile on arrival and after returning home. Care completion queues the same deferred four-byte sprite update used by walking. No new actor slots, persistent fields, scenes, songs or voices. All M47 assets outside the new 256-byte lookup at physical ROM [$214300,$214400) remain byte-identical outside bank zero. The original M47 builders and ROM hashes are preserved. Stock 4 MiB, SA-1 8 MiB, free bank-zero bytes 2255/1470.

## GBA
New construction checks terrain once and compares the proposed rectangle with at most 48 visible nonempty lot rectangles, instead of calling the lot lookup on every cell. Existing-lot resizing retains the exact first-match overlap policy through nbAt. Hidden moonbase lots, empty rectangles and decorated terrain retain their previous behavior. No new RAM or saved fields. The independent host UBSan comparison uses production functions extracted into a small test fixture: 64,005 result comparisons against the old rule passed locally. In a clear 10x10 case, lot-slot inspections fell from 4800 to 48; a first-cell water rejection performs zero lot scans rather than 48. These are work counts, not a measured frame-rate or cycle-speed claim. The integrated neighborhood fixture now includes a hidden moonbase lot and counts terrain probes in the new function.

## Verification
Both M48 cartridge builds, four focused test groups and inherited flow passed locally, including original M47 ROM hashes and 401 recovered source files. Other inherited tests were not completed locally; the M48 hosted candidate runs all ten groups and the existing real Snes9x routes on stock NTSC/PAL and SA-1 NTSC. The GBA full devkitARM build and integrated neighborhood regression remain hosted gates. Physical hardware not tested.

```sh
python -m pip install Pillow numpy scipy
python snes/bore1/milestone48/build_milestone48.py --out-dir build/m48
python snes/bore1/milestone48/test_milestone48.py -v
python tools/test_nbfree_rectangles.py
python tools/test_neighborhood_integrity.py
```

ROM SHA-256:
- stock: fa4385f3df70f92709fc0a4df8c66821d7085778dd4e26a208a26b99748a1cb6
- SA-1: 59737a8c6698fbe90398a83b3fa091ce6b25d34a454aeeaa708fd50ce3a511c9

Next: directional pose/depth ordering, schedules, family/career progression and skating. Preserve ordinary life gameplay, no separate house hub or playable prison, maximum ten people visible, original soundtrack and prior saves.
