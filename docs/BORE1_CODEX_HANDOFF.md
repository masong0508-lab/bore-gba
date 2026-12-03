# BORE 1 — Codex handoff (2026-12-03)

**Repair checkpoint:** code revision `e24e906de99285e49822608f25ffc824aeb55c02`, [M60 verification run](https://github.com/masong0508-lab/bore-gba/actions/runs/47197930564). As of documentation preparation, its candidate job was running model tests. The subsequent documentation changes do not alter emitted game code. Recheck the latest exact source revision and gate results before reporting a new verified build.


Read AGENTS.md, CURRENT_BUILD.md, BORE1_MILESTONE_INVENTORY.md and BORE1_SNES_ROADMAP.md. Fetch origin/main first; check the exact head and CI, not just a milestone number. Work directly on main with non-forced fast-forward commits, preserving all previous work. Do not modify unrelated projects in this repository.

## Verified baseline and candidate

**M59 is the latest fully emulator-tested SNES build.** Exact source commit: 77e127798db5db8f09cf8bb42e803f7421fd0783. All 19 M59 candidate workflow jobs, GBA and native regression passed. [Verification](https://github.com/masong0508-lab/bore-gba/actions/runs/47154707785). Physical hardware remains untested.

- [M59 448-byte stock and SA-1 ROMs](https://github.com/masong0508-lab/bore-gba/actions/runs/47154707785/artifacts/15749203848) (artifact m59-turbo-experimental).
- [M59 320-byte edition](https://github.com/masong0508-lab/bore-gba/actions/runs/47154707785/artifacts/15751646802).
- [M59 conservative 128-byte edition](https://github.com/masong0508-lab/bore-gba/actions/runs/47154707785/artifacts/15751816506).
- [Latest verified GBA at initial M60 revision](https://github.com/masong0508-lab/bore-gba/actions/runs/47172086435/artifacts/15759223524).

M60 initial revision 3b83846c5d6052821b5b8cec372a9179c181fc59 failed [run 47172086412](https://github.com/masong0508-lab/bore-gba/actions/runs/47172086412), job 144487880095, before ROM creation. The original M31 world-message expectation omitted the M33 changes to rows 2 and 3. This handoff repairs the guard to expect those exact newer rows: A VISIT / X VENUES / Y LAND and MOVE IN / Y BUILD LAND. Keep the actual table byte-for-byte and append the new hint. The original M60 GBA and native regression passed. The repaired M60 is NOT verified yet; inspect current main's exact run and finish all tests before promotion.

M60 ports FOURTH MEAL at Taco Bore and DJ A SET at Nightclub, with source-accurate 18:00–03:59 availability (clock 88; eight-minute ticks 135–179 and 0–29). Closed actions cannot spend money, drain needs or credit work. Simplifies all 23 counter footers. Keep all original services; verify 64 ordinary actions plus bank justice. No save changes. Exhaustive night-clock model tests and controller routes are configured. M59 remains fallback until all gates pass.

## Reproduce the candidate

From root, with GitHub CLI authenticated (or manually extract the same artifacts):

```sh
git fetch origin
git switch main
git pull --ff-only
git rev-parse HEAD
gh pr list --state open
python -m pip install Pillow==13.0.0 numpy==2.4.6 scipy==1.17.1
mkdir -p build/baseline/standard build/baseline/safe
gh run download 47154707785 -n m59-turbo-experimental -D build/baseline/standard
gh run download 47154707785 -n m59-safe-candidate -D build/baseline/safe
(cd build/baseline/standard && sha256sum -c SHA256SUMS.txt)
(cd build/baseline/safe && sha256sum -c SHA256SUMS.txt)
python -c 'import sys;sys.path.insert(0,"tools");import build_bore1_release as b;assert b.verify_sources()==401'
python snes/bore1/milestone60/test_milestone60.py --baseline build/baseline --out-dir build/m60-model
python snes/bore1/milestone60/test_venues.py --baseline build/baseline --out-dir build/m60-model
for speed in standard safe; do
  python snes/bore1/milestone60/build_milestone60.py --baseline build/baseline --out-dir "build/m60-$speed" --speed "$speed"
  (cd "build/m60-$speed" && sha256sum *.sfc > SHA256SUMS.txt)
done
```

The standard input means M59's **448-byte** artifact, NOT the artifact called m59-standard-candidate. Both input ROMs and labels JSON are required. Exact hashes are in build_milestone60.py and the status JSON. If artifacts expire, reproduce exact M59 from M58, M58 from M57, M57 from M55 and earlier verified source conversions. Never substitute a different ROM under a known milestone number. Historical tools/build_bore1_release.py reproduces M40 and the 401-file manifest; it is not the current builder.

Use .github/workflows/bore1-m60.yml: candidate model tests, three pinned Snes9x audio configurations, nine inherited model groups, six full gameplay/battery jobs. Plus regular GBA/native workflows. Snes9x revision 204ea1c0b851f960cbf223075eb1c25641cb483c; stock NTSC/PAL and SA-1 NTSC. Old M42 battery fixture from run 47021394524 artifact 15679189046. Preserve exact hashes and untouched ROM regions; use actual controller routes. Check model and real-emulator results, not just successful ROM creation. For GBA install devkitARM and run make from root; original GBA sources are distinct.

## Native SNES player state

Editable 16–24-cell towns, 16 lots, 705-byte terrain records, 3–10-cell plot rectangles. D-pad moves, A uses objects, X rotates, START pauses; atlas X venues, L/R zoom, Y editor, SELECT+D-pad pan/size, SELECT+A find nearest fit, SELECT+X grow Blank Town. Eight graphical Options tabs, explicit save/reset, direct housemate interactions, need-driven walking with care only on arrival. Household max eight, hard limit ten visible people. No separate house hub or playable prison; abstract justice outcomes only. Preserve actual career wages, needs, skill/bond progression, legacy saves and all campaign ledgers. M59 added THE MUNCHIES BOX, WORK THE DRIVE-THRU, PERSONAL TRAINER, OPEN MIC. M59 tests covered 368 index cases, 62 ordinary actions and 41 rejected actions per mapper. No claim of complete GBA parity.

Jukebox: UP/DOWN select, A play/retry, X voice preview, B back. Same ready track avoids reload; actual state feedback LOADING, PLAYING, VOICE MODE, AUDIO UNAVAILABLE. Native audio/voice modes alternate. Current visible IDs:
| ID | Track |
| --- | --- |
| 2 | THE TICKING BOMB |
| 3 | WHISTLER MAN |
| 6 | GOTTCHO BARRACHO |
| 7 | AN ODE TO SPANISH FLEXICODE |
| 4 | TREE-AGE IN ACTION (original fast) |
| 8 | AIM AND SHOOT |
| 9 | AMIGA MUSIC |
| 10 | EMERGENCY ON THE DANCE FLOOR |
| 11 | MELTDOWN IN MARS |
| 12 | MI CORA ZONE |
| 15 | HOT DAMN |
| 5 | GAMEPLAY VOICES (30 clips) |

THE DIPPER MAN ID 1 remains title music but hidden from Jukebox. EXCUSES ID 13 removed from active SNES ROM; ID 14 CYNICAL reserved after full sequence failed to fit SPC RAM. No Earth, Sunman Sunrise or streamed music in SNES. Preserve original GBA catalog and 54 voices; preserve archived excluded material. M55 AIM payload 51257 bytes, SHA 10934a85f702855b93f86650fc815b92eedef379253c2e6f757b0f666bdb108f, full 171.85 s. Actual emitted starts 2929→3057, lead 1031→1078, simultaneous overwritten 201→0, voice steals 276→140, weighted resampling error .17529→.14139, no clipping; weighted note-duration fraction .89238→.87268. Proxy metrics are not end-to-end waveform parity.

| Jukebox cap | AIM wait after tap, NTSC frames | Total curated 12-entry waits, NTSC |
| --- | ---: | ---: |
| 128 | 388 | 4864 |
| 192 | 254 | 3173 |
| 240 | 201 | 2495 |
| 320 | 148 | 1822 |
| 448 | 102 | 1243 |

M59 PAL total 1229 at 448. Stock/SA-1 NTSC equal. 73.7% AIM wait reduction vs 128, NOT gapless audio or hardware timing. The native 64 KiB ARAM engine still reloads a full resident song bank. Keep tested 448 cap (two bounded 224-byte chunks only during Jukebox transfer state 2); non-Jukebox 192 and safe 128. Do not keep increasing caps without measured frame/input/audio checks. True seamless switching requires a resident driver/shared sample or segmented sequence architecture within ARAM.

## Memory and preservation

- Stock 4 MiB LoROM, experimental 8 MiB SA-1. Bank zero executable code ends before $FFC0. M59 fast stock/SA-1 free 866/81 bytes; safe 912/127. M60 planned gate 28 bytes, expected fast 838/53, minimum 48; verify actual result. Reclaim capacity before substantial features.
- ROM physical $200000–$200B80 M40 tables/M42 hints; $201000–$20687C M43 options; $208000 M45 clock/hints/life; $210000–$21440A M47–49 tables; $218000–$21FFFF graphical Options; preserve these.
- Audio slots $230000–$2BFFFF: old AIM $230000, AMIGA $240000, EMERGENCY $250000, improved AIM $260000, MELTDOWN $270000, MI CORA $280000, retired EXCUSES $290000 empty, CYNICAL reserved $2A0000, HOT DAMN $2B0000.
- Text bank 30 $E000–$E9FF title tables, $EA00–$EA8F status, $EC00–$F1BF 23×64 action records, $F200–$F47F planned copied world messages. Keep old bank-38 tables. M59 index scratch $0135, M58 status scratch $012A, cache $01FA.
- WRAM $0183–$01FA allocated per AGENTS; per-slot optional SRAM options [264,272), life [272,281), household [281,319). Preserve core and terrain checksums, migration and explicit-save policy. No new M60 WRAM/SRAM.
- Keep 401 original M35 files, recovery manifests, older GBA V15/PR102 packages and 14 matching BPS files, separate native M5–M10 line. Do not rewrite historical builders. Current GBA 48-lot cap, save retry context, room/town precedence; run tools/test_neighborhood_integrity.py, test_nbfree_rectangles.py, test_nbthumb.py, test_skategoals_save.py, test_skategap.py and test_lineage_save.py when relevant.

## Next work in order

1. Verify the repaired M60 exact commit; fix any failures, retain M59 until fully green; deliver exact ROMs.
2. Recover executable memory via exact relocation/consolidation with mapper-safe addresses and measured reserve, not by overwriting tables or save fields.
3. Improve audio transitions beyond cap increases, profile first audible PCM and input/frame timing. Native music and all curation remain mandatory.
4. Resume substantive GBA parity: real venue services/flags, careers/skills, individual housemate schedules and relationships; then independent residence construction, landscaping, actual skating/goal physics and larger campaign content. Reference separate native M10 without claiming integration. Larger 32–64-cell towns and >16 lots require versioned save/migration design first.
5. Keep all ports and existing gameplay intact. No house hub, playable prison, or >10 people visible. Verify GBA, stock NTSC/PAL, SA-1 NTSC and old/new saves. Record exact commit, hashes, tests, limits and artifact links each time.

Open PR search at handoff returned no open results; recheck on starting work.
