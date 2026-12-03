# BORE 1 milestone inventory

The recovered isometric SNES line reaches M35. M36 continues that source with a neighborhood page-transition fix, and M37 adds construction previews, placement explanations, bounded construction redraws and atlas context retention. M38 ports independently adjustable 3–10-cell plot width/depth and updates adjacent preview strips. M39 adds SELECT+A nearest-space selection and compacts status/footer glyph storage. M40 adds Blank Town growth from 16×16 to 24×24 and moves four immutable tables out of bank zero. The 127-record recovery catalog ends at M35. M36–M61 are documented continuations in this repository. M41 adds same-town primary-home relocation; M42 is the menu usability candidate with contextual hints and preserved atlas browsing. The independent Git-native SNES line reaches M10 and carries its own flight, household and skating systems. GBA V15 identifies a different historical cartridge with locally enhanced stereo music and pacing.

| Build or archive | Entry point |
| --- | --- |
| Current isometric SNES | [M61 builder, controls and tests](../snes/bore1/milestone61/) · [Release record](BORE1_BUILD_STATUS.json) |
| Verified M60 | [Night venues](../snes/bore1/milestone60/) · [M60 suite](https://github.com/masong0508-lab/bore-gba/actions/runs/47198223825) · [standard ROMs](https://github.com/masong0508-lab/bore-gba/actions/runs/47198223825/artifacts/15769754348) · [safe ROMs](https://github.com/masong0508-lab/bore-gba/actions/runs/47198223825/artifacts/15770994479) |
| Verified M59 | [M59 builder](../snes/bore1/milestone59/) · [ROM](https://github.com/masong0508-lab/bore-gba/actions/runs/47154707785/artifacts/15749203848) |
| Verified M58 | [M58 builder](../snes/bore1/milestone58/) |
| Verified M57 | [M57 builder](../snes/bore1/milestone57/) |
| Verified historical M52 | [M52 Options](../snes/bore1/milestone52/) |
| Preserved M51 graphical Options | [M51 graphical Options builder and tests](../snes/bore1/milestone51/) |
| Preserved M50 direct social | [M50 direct social builder and tests](../snes/bore1/milestone50/) |
| Verified M49 SNES | [M49 collision and preview builder and tests](../snes/bore1/milestone49/) |
| Verified SNES M48 | [M48 cross-port builder and tests](../snes/bore1/milestone48/) |
| Preserved M47 navigation | [M47 household navigation builder and tests](../snes/bore1/milestone47/) |
| Verified SNES release | [M46 individual household builder and tests](../snes/bore1/milestone46/) |
| Preserved M45 life candidate | [M45 life simulation builder and tests](../snes/bore1/milestone45/) |
| Preserved M44 | [M44 reliability and reset builder and tests](../snes/bore1/milestone44/) |
| Preserved M43 Options candidate | [M43 Options builder and tests](../snes/bore1/milestone43/) |
| Verified SNES release | [M42 menu builder and tests](../snes/bore1/milestone42/) |
| Preserved M41 relocation | [M41 relocation builder and tests](../snes/bore1/milestone41/) |
| Preserved M40 growth | [M40 builder and tests](../snes/bore1/milestone40/) |
| Preserved nearest-space construction continuation | [M39 builder and tests](../snes/bore1/milestone39/) |
| Preserved rectangular construction continuation | [M38 builder and tests](../snes/bore1/milestone38/) |
| Preserved construction continuation | [M37 builder and tests](../snes/bore1/milestone37/) |
| Preserved first recovery continuation | [M36 builder and tests](../snes/bore1/milestone36/) |
| Historical isometric SNES | [M35 recovery source](../snes/bore1/milestone35/) |
| Native Git SNES line | [M5–M10 source](../snes/bore1/milestone5/) |
| Latest GBA and seven expansion patches | [Build GBA ROM workflow](../.github/workflows/build.yml), artifact `bore-gba` |
| Original GBA V15 and PR102 builds and 14 matching patches | [Historical GBA extraction and checks](../recovery/bore1-m35-gba/) |
| Original source kits, handoffs and member differences | [Recovery archive](../recovery/bore1-milestone-history/) |
| Historical cartridge, soundtrack and optimization kits | [Early source kits](../recovery/bore1-milestone-history/early/) |
| Earlier playable ROMs, full packages, previews and duplicate copies | [127-entry archive catalog](../recovery/bore1-milestone-history/artifact-catalog.json) |

## Recovered isometric SNES line

The original [builder directory](../snes/bore1/milestone35/source/snes/) contains every emitter listed below. The home prototype precedes numbered M2 and is indexed here as M1. The source audit confirmed all 35 builders. A builder listing documents recoverable source. A hardware test or byte match to a contemporary release requires its own evidence.

| Stage | Historical builder | Change |
| --- | --- | --- |
| Prototype (M1) | `build_prototype.py` | Native home LoROM, controller input and optional MSU-1. |
| M2 | `build_milestone2.py` | Home and town, life simulation, missions and dual-record SRAM. |
| M3 | `build_milestone3.py` | Native SPC700 title music. |
| M4 | `build_milestone4.py` | Four melee arenas and independent campaign ledgers. |
| M5 | `build_milestone5.py` | Two resident songs, eight campaign ledgers and 128-byte incremental audio uploads. |
| M6 | `build_milestone6.py` | Rotating chapter goals, DMA HUD text, responsive controls and atomic scene transitions. |
| M7 | `build_milestone7.py` | Four resident songs, song titles and a hidden original arrangement. |
| M8 | `build_milestone8.py` | Adjacent interaction, native 16×16 sprite art and distinct map features. |
| M9 | `build_milestone9.py` | Named mission arcs, progress text, clinic behavior and slower life pacing. |
| M10 | `build_milestone10.py` | Twelve-minute default day, independent need timers and recovery grace periods. |
| M11 | `build_milestone11.py` | Adjustable pacing, clock HUD and backwards-readable SRAM timing settings. |
| M12 | `build_milestone12.py` | Isometric environments, four camera views and projected sprites. |
| M13 | `build_milestone13.py` | Camera-relative furniture editing, collision and saved placement. |
| M14 | `build_milestone14.py` | Seven-object depth sorting, larger native sprites, room materials and colored need states. |
| M15 | `build_milestone15.py` | Interpolated motion and four time-of-day palette phases. |
| M16 | `build_milestone16.py` | Town buildings with foreground depth, solid footprints and contextual actions. |
| M17 | `build_milestone17.py` | GBA material texels, multiple 4bpp palettes and mirrored tile deduplication. |
| M18 | `build_milestone18.py` | GBA starter voxel geometry, directional character poses and per-camera art caching. |
| M19 | `build_milestone19.py` | GBA-derived HUD panels and independent need and text updates. |
| M20 | `build_milestone20.py` | GBA furniture art, four material palettes, table rotation and solid fixtures. |
| M21 | `build_milestone21.py` | Café, library and fitness services, cross-bank mission titles and numeric HUD updates. |
| M22 | `build_milestone22.py` | Six appearance presets using GBA colors, independently saved, and smaller camera transfers. |
| M23 | `build_milestone23.py` | Native paused options menu, edge-triggered navigation and high-contrast HUD. |
| M24 | `build_milestone24.py` | Four cached camera views per scene and packed native audio storage. |
| M25 | `build_milestone25.py` | 4 MiB stock cartridge and a separate SPC mode with 30 BRR voice clips. |
| M26 | `build_milestone26_sa1.py` | Experimental 8 MiB SA-1 build with 256 KiB BW-RAM and an I-RAM depth-sort worker. Paired with M25 stock. |
| M27 | `build_milestone27.py` | Cached geometry and depth, additional home décor and overlapped SA-1 work. |
| M28 | `build_milestone28.py` | GBA-style menu flow and normal Start pause. Seven historical song choices including two Tree-Age arrangements. |
| M29 | `build_milestone29.py` | Six public songs, sole original fast Tree-Age arrangement, location-aware Continue and separate expansion browsing. |
| M30 | `build_milestone30.py` | GBA-derived neighborhoods, move-in and venue travel. |
| M31 | `build_milestone31.py` | Walkable community destinations, venue-specific activities, return and Continue. |
| M32 | `build_milestone32.py` | Independent residence layouts and furnishings with exact venue-back navigation. |
| M33 | `build_milestone33.py` | Editable neighborhood terrain, construction of 3×3 lots, and two checksummed terrain copies. |
| M34 | `build_milestone34.py` | Live isometric travel map with tiles baked into the ROM and redraws of edited areas. |
| M35 | `build_milestone35.py` | Neighborhood overview, scrollable 2× close-up, and saved lot and terrain edits in both views. |
| M36 | [build_milestone36.py](../snes/bore1/milestone36/build_milestone36.py) | Continues the M35 stock and SA-1 images. Corrects control flow after the neighborhood menu palette upload changes graphics banks. |
| M37 | [build_milestone37.py](../snes/bore1/milestone37/build_milestone37.py) | Shows valid/blocked 3×3 construction footprints and reasons, redraws nine terrain cells after construction, and preserves atlas selection, zoom and free pan when leaving the editor. Keeps M36's menu fix and all non-code banks. |
| M38 | [build_milestone38.py](../snes/bore1/milestone38/build_milestone38.py) | Ports SELECT+D-pad plot sizing from 3×3 through 10×10, validates/saves full rectangles, and updates entering/departing preview strips. Keeps the M36/M37 fixes and all non-code banks. |
| M39 | [build_milestone39.py](../snes/bore1/milestone39/build_milestone39.py) | SELECT+A finds the nearest valid plot without construction, with deterministic tie order and full preview cleanup. Packed status/footer glyphs recover enough space that code is 23 bytes smaller than M38. All non-code banks and earlier builders remain unchanged. |
| M40 | [build_milestone40.py](../snes/bore1/milestone40/build_milestone40.py) | SELECT+X grows Blank Town from 16×16 to 24×24, adding 320 cells with the 16-lot limit. Compact and expanded towns share the 705-byte saved record. Four exact M39 tables move to physical ROM `[$200000,$200A00)`, leaving stock 4,011 bytes and SA-1 3,226 bytes in bank zero before `$FFC0`. |

## M52–M60 continuation status (December 3, 2026)

| Stage | Scope | Evidence | Status |
| --- | --- | --- | --- |
| [M52](../snes/bore1/milestone52/) | Graphical Options refinement | [CI](https://github.com/masong0508-lab/bore-gba/actions/runs/47021394524) | All 3 workflows passed |
| [M53](../snes/bore1/milestone53/) | Menu cleanup and standalone audio conversion | [CI](https://github.com/masong0508-lab/bore-gba/actions/runs/47024047683) | UI gate failed; superseded by M54 |
| [M54](../snes/bore1/milestone54/) | Nine songs and compact Jukebox | [CI](https://github.com/masong0508-lab/bore-gba/actions/runs/47034709838) | All 4 workflows passed |
| [M55](../snes/bore1/milestone55/) | AIM fidelity; twelve songs at the time | [CI](https://github.com/masong0508-lab/bore-gba/actions/runs/47037925766) | All 11 targeted jobs passed; GBA/native green |
| [M56](../snes/bore1/milestone56/) | Shared transfer helper; CYNICAL attempt | [CI](https://github.com/masong0508-lab/bore-gba/actions/runs/47118080101) | CYNICAL exceeded SPC RAM; no integrated ROM |
| [M57](../snes/bore1/milestone57/) | EXCUSES removed, Dipper hidden, HOT DAMN, 240 cap | [CI](https://github.com/masong0508-lab/bore-gba/actions/runs/47121955669) | All 21 jobs passed; GBA/native green |
| [M58](../snes/bore1/milestone58/) | Status/retry, 320 cap, full gameplay routes | [CI](https://github.com/masong0508-lab/bore-gba/actions/runs/47148516480) | All 19 jobs passed after repair; GBA/native green |
| [M59](../snes/bore1/milestone59/) | Eight action records and four new services, 448 cap | [CI](https://github.com/masong0508-lab/bore-gba/actions/runs/47154707785) | All 19 jobs passed after repair; GBA/native green |
| [M60](../snes/bore1/milestone60/) | Nighttime meal and DJ shift; counter polish | [CI](https://github.com/masong0508-lab/bore-gba/actions/runs/47197930564) | Initial failure repaired; verification pending |

[Codex handoff](BORE1_CODEX_HANDOFF.md) records exact hashes and reproduction instructions.

## Native Git line and later commits

The two source trees carry byte-identical prototype and M2–M4 builders. Git M5 added a source-transform hook and preserves the original M5 ROM SHA-256 `f712f0dc7241ad9f3af4d084ca06f74091defda6d7872c8437b84d3f965eba95`. From M6 onward the matching numbers identify different implementations.

| Native stage | Source or commit | Contents |
| --- | --- | --- |
| M5 | [Baseline](../snes/bore1/milestone5/README.txt) | Two native songs, campaigns and the shared M5 ROM baseline. |
| M6 | [M6 notes](../snes/bore1/milestone5/M6_README.md) | Slower day and need timers, shaded home and town props, and two additional cues. |
| M7 | [M7 notes](../snes/bore1/milestone5/M7_README.md), `fce74cb5` | Region-aware clock, household simulation, directional motion and native Toukebox playback. |
| M8 | [M8 notes](../snes/bore1/milestone5/M8_README.md), `2397b400` | BORE-OUT MAN flight missions. The same commit adds safer GBA expansion saves. |
| M9 | [M9 notes](../snes/bore1/milestone5/M9_README.md), `9dba331d` | Homecoming and a saved visitor; the GBA game counts guests at home. |
| M10 | [M10 notes](../snes/bore1/milestone5/M10_README.md), `f3bd85b4` | Native free skate plus corrected GBA gap and goal award displays. |

Integration commit `ed1b4374d42ccd34dbb8e511fb37c669162ac164` includes the original-session Winner mix (#83), GBA stereo meter (#101), GBA household pacing (#102), and native SNES candidate (#103). The Duck & Cover change (#98) also reached main. The two extra-song converter commits on the branch ending at `d153adf5ee8ee34825643ec904a4140bb341b25d` remain in that branch’s history. At M35 the recovered program kept six songs and the original fast Tree-Age. M59 now retains 11 selectable songs, title-only Dipper and separate voice mode; keep original fast Tree-Age.

## GBA, audio and pre-port records

| Sequence | Evidence |
| --- | --- |
| Early GBA builds | Catalog entries cover Koala, vocal shuffle, arrangement, stem-aligned and story builds, the tracker preview and emulator screenshots. |
| Winner V3–V9 | Original V3, V4, V5, V6, V7 and V9 source ZIPs are in the early archive. The V8 stereo GBA cartridge has a catalog entry. The M23 package also contains byte-identical copies of the standalone V7 and V9 kits. |
| Duck & Cover | Original remix, V2 vocal and V3 studio source kits retain separate arrangements. |
| GBA V10–V14 | V10 storage, V11 responsive jukebox, V12 optimization, V13 cartridge optimization and V14 vocal-clarity/cross-platform kits are archived with the V13 and V14 reports. Large historical packages and playable ROMs have catalog entries. |
| GBA V15 | Local enhanced Winner stereo audio and a version-locked V14 pacing patch. The seven expansion patches match base CRC32 `BAE23FCB`. |
| Native GBA PR102 and current main | PR102's seven patches match base CRC32 `D3310FB7`. Current GBA builds include the later fixes listed above. All 54 original voice clips were independently found byte-for-byte in all four historical ROMs and the published full/base pair at `f3bd85b4`. |
| SNES planning and prototypes | Three cartridge blueprints, the soundtrack prototype, two M5 development packages and the M7 development package are stored as original files. |

## Period source kits

The comparison reads each original ZIP member and hashes its contents at its exact archive-relative path against the original M35 source ZIP. The [manifest](../recovery/bore1-milestone-history/manifest.json) gives the historical path and both digests for every difference. All nine original ZIPs and nine standalone handoffs were preserved intact. CRC checks passed for every ZIP member.

| Kit | Files | Same path and bytes in M35 | Same path, changed bytes | Path absent from M35 |
| --- | ---: | ---: | ---: | ---: |
| M19 | 149 | 119 | 5 | 25 |
| M20 | 155 | 127 | 4 | 24 |
| M23 | 186 | 141 | 4 | 41 |
| M26 | 180 | 172 | 5 | 3 |
| M28 | 249 | 243 | 6 | 0 |
| M31 | 299 | 291 | 6 | 2 |
| M33 | 330 | 322 | 5 | 3 |
| M34 | 378 | 366 | 3 | 9 |
| M35 | 401 | 401 | 0 | 0 |

The M19 and M23 kits include period SNES ROMs. The M26 kit includes the original M25 stock cartridge and M26 SA-1 cartridge. The early archive adds 23 original source kits, blueprints and reports with a separate [SHA-256 manifest](../recovery/bore1-milestone-history/early/manifest.json). The catalog lists 113 earlier records and 14 M35-era records, including repeated exports in different locations. Large full packages listed by name, timestamp and byte length retain their original storage location. Catalog metadata alone establishes neither a byte match nor a tested rebuild.
