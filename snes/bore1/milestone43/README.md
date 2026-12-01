# BORE 1 SNES M43 — advanced Options

M43 extends M42 (all hosted jobs green at 107918b) with eight native Options pages inspired by the GBA's categorized Options interface. Reach Options from the title menu or pause. L/R cycles pages; up/down chooses a row; left/right or A changes a value in either direction; SELECT resets the selected value; B/START returns. Each page remembers its highlighted row within the menu session. Settings describe their effect below the value rows.

| Page | Settings |
| --- | --- |
| Life | Day length, camera, appearance, current room style |
| Time | 12/24/48-minute or paused day; normal/slow/fast/off passive need drain |
| Video | Camera, appearance, room style; auto/daylight/night lighting |
| Audio | Six native songs or voices-only; X previews a voice in voice mode |
| Input | Off/slow/normal/fast held up/down repeat inside Options |
| HUD | 24-hour/12-hour (A/P)/hidden clock |
| Rooms | Room style and starting 3x3 through 10x10 construction plot |
| Data | Explicit Save Game from pause, not title or combat |

Changes affect actual native code immediately. Time paused also pauses passive needs, as in earlier builds. Audio selection is session-only: native music and voice playback alternate, not simultaneous, and no misleading GBA-style volume sliders have been added. Title changes are temporary unless subsequently saved during play. Per-page rows reset on Options re-entry. Save Game persists five new settings (needs, lighting, repeat, clock, plot size) with a validated optional 8-byte extension at offset 264 within each alternating 64-byte neighborhood snapshot. The original camera, appearance, room, day and life save formats stay unchanged. Extension sum/XOR is bound to the selected core checksums; missing or damaged extensions default independently. New batteries retain backward-readable core records. The existing 16-lot and 705-byte terrain limits remain.

WRAM $018D–$01A0; additional ROM data in physical [$201000,$20687C), stock bank $40 / SA-1 bank $80; previous immutable table allocations preserved. Executable remains bank zero. Stock free bank-zero bytes 2054, SA-1 1269. All six songs and 30 original voices remain byte-identical. No Earth/Sunman Sunrise. More GBA options (volume mixing, autonomy, careers, weather, graphics presets, build economy, data management) need corresponding native subsystems before they can be enabled. Physical-console and M43 real-system validation remain outstanding until CI passes.

## Build and validate

```sh
python -m pip install Pillow numpy scipy
python snes/bore1/milestone43/build_milestone43.py --out-dir build/m43
python snes/bore1/milestone43/test_milestone43.py -v
for g in growth flow geometry legacy audio zoom pan dense towns saves; do
  python snes/bore1/milestone43/verify_m43.py "$g" --out-dir build/m43/verification || exit 1
done
```

The separate M43 CI workflow runs these suites and pinned Snes9x stock NTSC/PAL and SA-1 NTSC, with previous growth/relocation/menu routes plus controller-only Options edits and cold Continue. Do not promote M43 until those gates pass. M42 remains the verified fallback. Keep all historical builders and recovery files intact. Next gameplay work: independent interiors and property economy; add real audio controls only after native mixing behavior has been implemented and tested.
