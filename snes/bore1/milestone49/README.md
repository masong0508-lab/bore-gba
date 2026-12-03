# BORE 1 M49 — reciprocal household collision and idle-preview optimization

The parent is verified M48 at 3b4a6fd3cf84067e67be375badf2aced40c4b213. All 14 M48 candidate jobs and both regular builds passed, including the three Snes9x configurations. M48 is the verified fallback until the M49 gates pass.

## SNES

- Player movement and furniture placement now reject an occupied companion node in the owned residence, using the same live roster positions as companion routing. Inactive roster entries and other scenes do not block movement. The collision query checks at most seven companion slots.
- Departure from the owned residence clears transient route state and requests; returning respawns companions at valid cells in the current layout. Saved needs, friendship and last completed self-care are not reset.
- A companion at its exact idle destination without a request returns from its scheduled turn before route-table access and collision checks. Walking pace, active-request priority, off-home statistical care and four-byte deferred sprite updates are unchanged.
- No new saved fields, actors, prison maps, house hub or soundtrack changes. Ten-byte row-offset lookup at physical ROM $214400–$214409; no additional WRAM. Original M48 ROM hashes and every other non-code byte are preserved. Both ROM sizes unchanged: stock 4 MiB, experimental SA-1 8 MiB. Remaining bank-zero space 2114/1329 bytes.

## GBA

The New Lot tool retains the already calculated plot fit across idle passes and shares it with the map preview and panel. Revalidate after movement, changing the tool/dimensions, terrain undo, modal town edits or confirmation; nearest-space search refreshes the moved ghost immediately. The ordinary paint tool no longer scans the lot list on idle passes. No persistent state or shared-scratch lifetime changes. Integrated production-code regression adds clear/blocked stationary preview cases and a resize-invalidates-preview case, and requires one vacancy check on entering New Lot. The new GBA tests/build are hosted gates, not locally executed results.

## Verification

Local SNES: all six focused groups passed on both instruction models. The occupied-node query covers 325 positions per mapper, movement and furniture commit paths, travel reset, old-reader saves, prior hashes, inherited urgency/stride/care/crowd behavior, and exact idle work. For 70 turns in a seven-companion stationary household, each model executes 16,110 instructions before and 4,980 after (69.1% fewer); route-table reads 70 to zero. These are instruction-model counts, not emulator/hardware frame rates. The inherited flow group passed, including community visits, independent residences and terrain/save roundtrips. All 401 recovered source files verified. Remaining groups and real Snes9x gates run through M49 CI. Physical hardware untested.

```sh
python snes/bore1/milestone49/build_milestone49.py --out-dir build/m49
python snes/bore1/milestone49/test_milestone49.py -v
python snes/bore1/milestone49/verify_m49.py flow --out-dir build/verification
python tools/test_neighborhood_integrity.py
python tools/test_nbfree_rectangles.py
```

ROM SHA-256:
- stock: dad3b131fcc671328b20772a19cb7a2abefc81655c88fa334e0ff85799902c4e
- SA-1: c7d58344dde7ac7f27978704c539a3fd2361c1da45070b2e2fa3a6739dfa92f1

Next: improve actual directional character art and depth ordering, personal schedules/aging, and port more career and skating mechanics. Preserve all previous milestones, ordinary life simulation, the ten-visible-person ceiling, no playable prison and the original six-song selection.
