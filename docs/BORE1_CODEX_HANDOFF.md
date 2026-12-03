# BORE 1 — Codex handoff

## Start from main

GBA-specific final improvement candidate: see [pass plan](superpowers/plans/2026-12-03-bore-gba-final-pass.md). Preserve the seven fixed pack IDs, base save layouts and original cover. New gameplay includes ORBIT SIGNAL, COPY CAT and safe all-pack mission review/resume. Build GBA ROM now produces `BORE-GBA-Complete-Set` after build, mGBA smoke and cover jobs. Initial candidate failed a thumbnail function brace guard; repair restores it. Do not claim new verified release until exact CI passes. SNES M61 is unchanged.

Fetch main, read AGENTS.md, CURRENT_BUILD.md, the build status, inventory and roadmap, then inspect open BORE 1 PRs and the workflows for the exact revision. M61 continues the recovered M35 line through repaired M60. Build and push fast-forward commits to main. [Current release record](BORE1_BUILD_STATUS.json) · [Inventory](BORE1_MILESTONE_INVENTORY.md) · [Roadmap](BORE1_SNES_ROADMAP.md)

The M60 repair at `e24e906de99285e49822608f25ffc824aeb55c02` guarded the two M33 world-message rows. Its 19 jobs passed. The later documentation revision `2050853b52ba99c79a134239a846194fcbe35719` produced identical cartridge code and passed all 19 again. Local reproduction matched the four M60 ROMs and their label maps from that revision. [M60 suite](https://github.com/masong0508-lab/bore-gba/actions/runs/47198223825) · [standard ROMs](https://github.com/masong0508-lab/bore-gba/actions/runs/47198223825/artifacts/15769754348) · [safe ROMs](https://github.com/masong0508-lab/bore-gba/actions/runs/47198223825/artifacts/15770994479) · [GBA release](https://github.com/masong0508-lab/bore-gba/actions/runs/47198223679/artifacts/15771532507)

## M61 release

M61 was built and verified at `c9751fb40bb33208db7cdcc743e56ab0cd7a12e7`. All 20 milestone jobs passed, including the pinned emulator build, all nine inherited groups, three audio configurations and six old-battery gameplay configurations. The GBA and historical native workflows also passed. The release-record commit updates documentation only. [M61 tests](https://github.com/masong0508-lab/bore-gba/actions/runs/47201745134) · [GBA tests](https://github.com/masong0508-lab/bore-gba/actions/runs/47201745370) · [Historical regressions](https://github.com/masong0508-lab/bore-gba/actions/runs/47201744810)

| Download | Contents |
| --- | --- |
| [Standard SNES](https://github.com/masong0508-lab/bore-gba/actions/runs/47201745134/artifacts/15773742056) | Stock and SA-1, 448-byte Jukebox budget |
| [Conservative SNES](https://github.com/masong0508-lab/bore-gba/actions/runs/47201745134/artifacts/15773347483) | Stock and SA-1, 128-byte budget |
| [Source kit](https://github.com/masong0508-lab/bore-gba/actions/runs/47201745134/artifacts/15774090225) | Source snapshot, pinned M59 inputs and M42 save fixtures |
| [GBA and expansions](https://github.com/masong0508-lab/bore-gba/actions/runs/47201745370/artifacts/15771348504) | Current GBA cartridges and matching expansion packs |

The [release record](BORE1_BUILD_STATUS.json) includes the four ROM hashes. Both transfer editions retain 1,161 bytes of executable space on stock and 376 on SA-1. Local verification included all 401 recovery-file digests and 736 venue-render comparisons. GBA's 54 original voices and the seven matching expansion patches passed the regular build. Physical-console validation is outstanding.

## Reproduce M61

Use the M61 instructions for both current cartridges, checksums, emulator core, authentic M42 battery fixture and the full regression matrix. The standard baseline input is M59's 448-byte artifact from run 47154707785. The conservative input is its 128-byte artifact. The M61 builder runs the M60 emitter, pins both the repaired output ROM and its label map, and then extends it. The status record retains M59 and M60 as reproducible checkpoints. [Build and test commands](../snes/bore1/milestone61/README.md) · [Workflow](../.github/workflows/bore1-m61.yml)

## Native SNES player state

Editable 16–24-cell towns, 16 lots, 705-byte terrain records, 3–10-cell plot rectangles. D-pad moves, A uses objects, X rotates, START pauses; atlas X venues, L/R zoom, Y editor, SELECT+D-pad pan/size, SELECT+A find nearest fit, SELECT+X grow Blank Town. Eight graphical Options tabs, explicit save/reset, direct housemate interactions, need-driven walking with care only on arrival. Household max eight, hard limit ten visible people. No separate house hub or playable prison; abstract justice outcomes only. Preserve actual career wages, needs, skill/bond progression, legacy saves and all campaign ledgers. M59 added THE MUNCHIES BOX, WORK THE DRIVE-THRU, PERSONAL TRAINER, OPEN MIC. M59 tests covered 368 index cases, 62 ordinary actions and 41 rejected actions per mapper. No claim of complete GBA parity.

M61 credits eight more GBA Logic activities to saved Study, including two points for Flight Simulator. Logic is awarded before the existing shift wage is computed, including a promotion on the qualifying shift. The 40-Jene grocery service feeds the player and active companions. Cooking XP and the wider GBA skill tree remain future work. Both features use existing SNES save fields.

In the Jukebox use UP/DOWN to select, A to play or queue, X for voice preview and B to return. A different confirmed choice replaces the queued song, choosing the active song cancels it and B clears it. Same ready track avoids reload; actual state feedback LOADING, PLAYING, VOICE MODE, AUDIO UNAVAILABLE. Native audio/voice modes alternate. Current visible IDs:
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

- Stock 4 MiB LoROM, experimental 8 MiB SA-1. Bank zero executable code ends before $FFC0. M59 fast stock/SA-1 free 866/81 bytes; safe 912/127. M60 gate used 28 bytes. Verified free space on stock/SA-1 is 838/53 standard and 884/99 safe. Reclaim capacity before substantial features.
- ROM physical $200000–$200B80 M40 tables/M42 hints; $201000–$20687C M43 options; $208000 M45 clock/hints/life; $210000–$21440A M47–49 tables; $218000–$21FFFF graphical Options; preserve these.
- Audio slots $230000–$2BFFFF: old AIM $230000, AMIGA $240000, EMERGENCY $250000, improved AIM $260000, MELTDOWN $270000, MI CORA $280000, retired EXCUSES $290000 empty, CYNICAL reserved $2A0000, HOT DAMN $2B0000.
- Text bank 30 $E000–$E9FF title tables, $EA00–$EA8F status, $EC00–$F1BF 23×64 action records, $F200–$F47F M60 copied world messages. Keep old bank-38 tables. M59 index scratch $0135, M58 status scratch $012A, cache $01FA.
- M61 moves 552 venue lookup bytes to [$220000,$220228), uses [$2D8000,$2D85C0) for venue effects, and writes new text to bank 30:$F480–$F53F and $F600–$F73F. Music uses transient WRAM $01FB. Both editions end at 1,161 stock / 376 SA-1 bytes free.
- WRAM $0183–$01FA allocated per AGENTS; per-slot optional SRAM options [264,272), life [272,281), household [281,319). Preserve core and terrain checksums, migration and explicit-save policy. No new M60 WRAM/SRAM.
- Keep 401 original M35 files, recovery manifests, older GBA V15/PR102 packages and 14 matching BPS files, separate native M5–M10 line. Do not rewrite historical builders. Current GBA 48-lot cap, save retry context, room/town precedence; run tools/test_neighborhood_integrity.py, test_nbfree_rectangles.py, test_nbthumb.py, test_skategoals_save.py, test_skategap.py and test_lineage_save.py when relevant.

## Next work in order

1. Follow M61 release evidence and exact checksums in the build status.
2. Continue GBA household schedules, relationships and careers. Use existing venue, household and explicit-save entry points. Preserve old battery readers and rejected-action behavior.
3. Continue independent residence geometry, landscaping and actual skating and campaign work. The separate native M10 prototype remains a reference. More than 16 lots or 24×24 cells requires a versioned migration.
4. Keep the two transfer editions, native songs, voice clips and bounded control response. A resident driver or segmented sequence architecture is needed for seamless song switches. Test changes on stock NTSC/PAL and SA-1 NTSC, and run both regular workflows.
