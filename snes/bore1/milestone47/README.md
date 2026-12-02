# M47 — independent household navigation and care-on-arrival

Continues verified M46 (`e9a2d37445a93f6d3b651ad7e125db2ff30cca56`). All 14 M46 candidate jobs and both regular workflows passed. The earlier uncommitted walking experiment was unavailable, so this implementation was reconstructed from the verified M46 source.

Housemates in the owned home now request an urgent need, navigate to an adjacent free fixture cell, perform the care there and return toward their own idle station. The four target groups are the fridge, bed, bath and pet. Each of the seven companions has its own idle destination. There are 216 traversable cells and 11 routing goals. The ROM compiler precomputes up to four ordered neighbor choices for every start/goal pair. Runtime tests player, sofa, table and other active companion cells. It tries alternate neighbors and avoids immediate reversals, waiting/retrying if blocked. Routes are bounded local choices, not a guaranteed dynamic pathfinder in every possible arrangement. The player can still walk through companions; companions never deliberately step onto the player. Sprites use the existing native poses and layer ordering, not a new depth-sorted crowd renderer.

START, Y (My Sim), X (Housemates) shows current requested activity (`GOING TO`) and last completed self-care separately. A chats; X shares a meal. Feeding a companion cancels an outstanding meal request, not unrelated requests. Need care raises the selected need to at least six only when reaching a valid target. Paused time, disabled needs, menus and editing suspend walking. Off-home care remains the M46 statistical simulation. No separate house hub or playable prison. Household limit remains eight (player plus seven), below the global ten-visible-person limit. No additional actors in other scenes.

## Optimizations and compatibility

One companion slot is scheduled every two gameplay frames (one opportunity per slot per 14 frames). One movement step checks at most four candidates with seven active-slot occupancy comparisons each; no runtime BFS. Movement calculation performs zero OAM writes; the next synchronized game frame updates the changed sprite's four OAM bytes. Normal scene/player redraws still refresh all active companion sprites. Four-camera projections are precomputed. Actual FPS/cycle speed is not measured.

Relocate 640 bytes of goal text and 512 bytes of campaign text byte-for-byte to physical ROM $210000. Route/coordinate/projection tables occupy the remainder of [$210000,$214300), a previously zero page (CPU bank $42 stock, $82 SA-1). Only the new page, one household label row, and bank-zero code change. All other original data, including audio, remains byte-identical. Both M46 hashes reproduce. The final stock/SA-1 code-bank headroom is 2310/1525 bytes (+398 each); cartridge capacities remain 4/8 MiB. Transient WRAM $01DB–$01F9. Existing M46 38-byte household record is unchanged; coordinates, requested activity and routing scratch are transient and reset on new game/cold Continue. No new SRAM fields.

## Build and verify

```
python -m pip install Pillow numpy scipy
python snes/bore1/milestone47/build_milestone47.py --out-dir build/m47
python snes/bore1/milestone47/test_milestone47.py -v
for g in growth flow geometry legacy audio zoom pan dense towns saves; do
  python snes/bore1/milestone47/verify_m47.py "$g" --out-dir build/verification || exit 1
done
```

Six focused groups passed locally across split runs on both mappings: all 2,376 graph starts/goals, deferred care, four-byte OAM update, four views, seven-actor mixed and contested destinations, dynamic blockers, time settings, sharing food, save migration, M46 social and M45 career/justice regressions, prior hashes and asset invariance. All ten inherited groups passed, including eight growth cases. The original 401 recovered files verified. The hosted workflow repeats all ten inherited groups, M40–M46 controller routes, and a new controller-only natural-care route on stock NTSC/PAL and SA-1 NTSC. Do not promote M47 until all exact-revision hosted gates pass. Physical hardware remains unverified.

Final ROM SHA-256:
- Stock: db28dba5c788950f9ac7970caf7a55b61932a75af80ac14d8a736b446461a961
- SA-1: 19e070e1007ac347fc2d859fef74bf9f2811436129d3369326c2dd1ba57c025b

Next: improve walk animation and depth ordering, then household schedules, aging, deeper career/relationship systems and skating. Preserve the ten-person maximum, the abstract justice results and the six-song/30-voice selection; no Earth or Sunman Sunrise.
