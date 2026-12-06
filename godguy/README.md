# BORE: GODGUY (Nintendo DS)

**Field Hospitals and detailed-view optimization (6 December 2026).**
The **Build** power now includes **Field Hospital**, a ward with a well,
farm and paved access. Choose it with X/Y, use B+X/Y to rotate, then hold
the stylus to preview and lift to build near a populated town. Construction
uses 48 of that town's supplies and keeps a reserve of 40, so the town
needs at least 88. Each town turn, its hospitals can treat up to three
nearby residents for two supplies each: cure plague, zombie disease,
Ash Fever or Cough, and restore up to 12 health. Care continues with City
Growth off and stops while the world is paused or supplies reach the reserve.
The city ledger shows current plague cases and its intact hospital count.
The original free Clinic remains available. Close and Micro views reuse
identical terrain rows before drawing moving objects, preserving the image
while reducing repeated terrain expansion. Existing saves still load; a
world saved with hospitals needs this version or newer to load those buildings.

**Connected civic ledger and rendering pass (29 November 2026).** Survey a
city or open **World → Cities** to inspect its kingdom, issue food from its
store, or request a nearby relief shipment. **World → Kings** links to the
kingdom's current capital and Culture Tree; the Culture screen links back
to the selected kingdom. Relief respects the Relief Routes law, living
residents, donor reserves, mutual alliances, distance, and wars. The ledger
shows the outcome of each action. Survey links preserve the original
paused/running state when returning to play. Existing city/kingdom controls,
all six tabs, powers, catalogue, movies, music, and save formats remain.
Close-up citizens avoid preparing unused legacy sprites, and the New 3DS
texture renderer uses exact integer reciprocals to reduce per-pixel
division work while retaining the original color and depth output.

**Recovery and reliability pass (28 November 2026).** The outstanding WORLD-menu globe from PR #97 is integrated without replacing the newer living-world, bestiary, or globe-memory changes. The globe stays outside enlarged touch targets, and its sphere-edge calculation uses a nonnegative integer radicand. Reconstruction rotates among towns with eligible repairs, including on sparsely populated maps. Civic announcements respect empty and recently abandoned worlds while weather still progresses. Raised monoliths now render safely and survive save/load; ordinary buildings retain strict ownership validation. Shared regressions cover these behaviors, occupied/foreign ruins, supply reserves, and the Growth law on DS, DSi and New3DS. Save formats and existing content are unchanged. The cinematic workflow retains title and WORLD-menu screenshots alongside its film captures.

**Living-world and catalogue pass (27 November 2026).** The bestiary now scrolls through all 576 monster variants; LEFT/RIGHT jumps ten rows and the header distinguishes encountered variants from unique slain variants. World laws, weather and seasonal progression continue even on empty worlds. Relief caravans skip isolated destinations when another needy town has an eligible donor. Reconstruction is a world-age event, enabled by Growth, that restores up to four unoccupied ruined plots for eight supplies each while retaining a 40-supply reserve. The shared village census uses exact clipped circle rows, achievement milestones share one census, and globe zoom uses an integer recurrence with the same depth samples as before. DS/DSi globe tables are sized for their actual maximum radius, saving 13,440 bytes of static storage. No save-format change is required.


**New 3DS 3D-world target (21 November 2026):** The 3DS homebrew
`godguy.3dsx` now requires a **New Nintendo 3DS/3DS XL or New Nintendo
2DS XL**. Original 3DS/2DS models are unsupported by this build and
receive a safe startup notice. Its real-polygon software renderer keeps
400×240 output when reducing expensive material/scenery effects during
slow frames. DS and DSi builds remain separate; this repository's GBA
workflow builds BORE, not a GodGuy GBA port. See
[`3ds/NEW3DS_TARGET.md`](3ds/NEW3DS_TARGET.md) for compatibility, test
gates, caveats, and the future hardware-GPU milestone.

**Playability and reliability pass (21 November 2026).** The New 3DS
construction tool now outlines its exact terrain target, shows a compass
heading, and explains protected buildings, inhabitants, unchanged terrain
and range limits. Aiming follows the visible hillside and stops at real
obstructions. The selected material remains visible when controlling a
citizen; walking into a wall no longer bobs the camera. Circular foliage,
clouds, animal bodies and shadows close safely, and translucent shadows
have no double-dark diagonal seams. Failed saving keeps the current world
open, malformed/truncated saves are checked before loading, and failed
archive construction is rejected before cartridge programming, and
cartridge write/readback failures are reported instead of claiming
success. Writes are in place, so a device failure or power loss during
programming can still leave a partial save. New 3DS audio allocation
failures fall back to playable silent output and release partial buffers.
See [port verification](PORT_RELEASE_QA.md) for regression coverage and
the remaining console acceptance checks.


**Shared-world graphics overhaul (21 November 2026).** DS, DSi and the
New 3DS map now use a coordinated terrain palette, calmer sea patterns,
continuous shore contours, tiered forests and redrawn settlement tiles.
Close views preserve terrain motifs and give every creature family its own
colors without recoloring roofs or toolbar swatches. The New 3DS world has
continuous ground materials, fuller tree crowns, detailed glazed facades,
steeper roofs, low wildflowers, coastal bands and a camera-anchored sky with
slow cloud movement. Its inhabitants have rebuilt directional clothing,
hair, proportions and walking poses. These are changes to the actual game
renderers. See [graphics coverage and evidence](GRAPHICS_OVERHAUL_QA.md).

A god game spun off from BORE: shape a 128 x 128 world with the stylus, drop in life, and watch it live, eat, hunt and breed.

**Starting out.** New worlds open on the six-power Kit with Grass selected. Tap the map to shape it, then use Spawn for individual creatures or Settle on clear grass for a village. Browse all other powers in Land, Life, Events and Folk. L/R moves through a tab and B+L/R switches tabs. Powers starred in the World Browser also appear in Kit.

**Riven March.** Choose **Create a Planet**, then set **Land** to **Riven March**. On New 3DS choose **1024 × 1024** for the largest map. Each new world has its own coastline, islands, river branches, and mountain ridges. Follow the valley crossings to find stone markers, ruins, and public docks. The layout also fits the smaller maps available on DS and DSi.

**3DS outdoor exploration.** From the map, press **Select+L** to walk or **Select+R** to take the viewpoint of a selected resident. Aim at a nearby feature and press **A** to interact. Tap the map to mark a waypoint. Take courier jobs between settlements, record discoveries, or ferry between connected docks. As a resident, you can also forage, share food, and use village supplies. Courier jobs carry between exploration and Reign. Save the world to keep cargo and collect payment for deliveries. Press **Start** to return to the map.

**Reign expeditions.** Clear the required story chapter, then press **Select+Y** on the map or during a walk. Returning to the map keeps your current route, squad, and supplies in a single expedition checkpoint. After defeat, press **A** to rally at camp at a cost in rations and morale. The checkpoint follows the world's seed and size. Saving a different expedition replaces it.

**Field Tools.** Use X/Y to switch modes. Survey opens a city's ledger when you tap a home or city center. Rations feeds hungry folk from the city's stores. Clinic treats disease and Restore reclaims ruins and damaged land. On the flat map B+X/Y adjusts the Clinic and Restore radius. Find optional Relief Routes and Greenbelts under **World → Laws → Care**. **World → Pins** saves three map positions for the current session.

**Story films.** Every chapter has a film of at least one minute. The siege, the Hollow King's return, and the finale each run over three minutes, with quiet reaction shots between the action. The 3DS edit adds takes to every film, native-resolution set details, and authored 20 fps camera and actor animation timing in the new sections. The brass cup, the roof goat, and Dave's couch return across the story. Press A or Start to skip straight to the following dialogue or narration. Scenes now use consistent left/right screen positions, restrained walk/hand actions, and fixed camera scale; insert shots keep objects on visible floors or tables rather than flying toward the lens. Enlarged pixel-art closeups are capped near source resolution (no digital zoom on dialogue), with lightweight 16.16 cel sampling to protect DS frame and music timing. The opening three chapters now have causal scene direction: a seed is planted before it sprouts, Mira carries the rain cup inside and places it on the sill, and Thorgrim takes a real hammer to build the same roof across consecutive shots. The DS/3DS director connects props to drawn grip points (including visible fingers and brief reach movements) and keeps the cup/hammer at their last location after release. Location labels identify scene changes, and the cast and props are present on the first frame of each shot. The storm remains visible through the porch window and puddles remain outside. DS and DSi use illustrated scenes. The 3DS camera travels through projected sets and places the 2D cast at world coordinates in the same scene. A doorway or bridge rail can pass in front of the cast. The films reuse the display buffer. The 3DS director now builds fourteen expressive native-detail 40×48 acting keys per character (versus the DS's six smaller 28×34 cels), selecting hand-contact, lift, work, speech, listening, and reaction poses; restrained location lighting and floor contact add depth without digital zoom. The film-only score is smoothly ducked for dialogue cards and foreground sound effects, panned to the action on 3DS, then restored after playback. Physical cues fire on pickup, setdown, handoff, and hammer contact rather than at arbitrary cuts. The 60-second, 20 fps host-rendered 3DS source reel now includes the game's actual stereo score and mixed effects (AAC), synchronized with the rendered frames. 3DS acting cels are generated automatically by tools/make_story_hq.py and the 3DS build scripts; the DS/DSi asset budget remains unchanged. Scenes stage complete frames before the display swaps.

**Creature-life and platform-compatibility update (18 November 2026).** The subspecies codex now has 45 traits, including desert/swamp/permafrost adaptation, thorn/bubble/whirlwind defenses, Miracle-born, Lustful, Moonchild, Nightchild, Mega Heart, Burning Feet, Grin Mark and Light Lamp. Six creature statuses can be toggled through a new STATUS divine power: Invincible, Ash Fever, Cough, Motivated, Handsome Migrant and Mindless. Disease now shares the existing `Cr.sick` byte safely with status bits (low two bits remain plague/immune/zombie state); DS creatures stay 20 bytes, while DSi/3DS wide-coordinate builds retain their 22-byte coordinate-sized record. Trait discoveries above bit 31 use a small `GGU1` save trailer (format v12); v11 saves still load. Also fixed the final sprite-table off-by-one (the finger sprite is now included), and added a shared regression test run for DS-sized, DSi-sized and 3DS-sized PC builds.

**Latest feature notes (18 November 2026).** See [`../docs/GODGUY_REMAINING_FEATURES.md`](../docs/GODGUY_REMAINING_FEATURES.md) for the bee colony queen/worker behaviour, autosave switch, SEND HOME and BORDER BRUSH powers, culture palette variants, species colour preferences, new law effects, ten age labels and version-14 captain-rout save extension. The [WorldBox gap list](WORLDBOX_GAP_LIST.md) distinguishes completed work from the remaining creature and interface items.

**World view.** DS, DSi and New 3DS offer Planet, Very Far, Far, Normal, Close and Micro views. Press X+Y to zoom out and L+R to zoom in; in Planet view B+drag spins the sphere, A toggles clouds, and Y+A enables globe walking. The New 3DS also offers its native 3D world mode. The shared globe reuses dimension-specific cloud coordinates and cached title sampling to reduce repeated division without changing terrain, lighting, or the save format.

**Relief caravans.** Peaceful, populated settlements can now share food as a world-age event. A needy town with fewer than 80 stores can receive up to 60 from a compatible surplus town; the donor keeps at least 180 and the recipient never exceeds 100 through this event. Arrivals appear in the journal. No new save data is required. Independent towns must share a people; kingdom towns must belong to the same kingdom.

**DS builds (which one to use).** Start with `godguy_hw.nds`, made by
`build_hw.sh`. It uses its own ARM9 startup and ARM7 sound/touch routines,
and saves to cartridge or emulator backup memory. DeSmuME runtime QA
verified startup, touch, world painting, audio and an in-game save loaded
after a cold process restart. Target flashcart behavior still needs
testing; this build does not save to an SD filesystem.

`godguy.nds`, made by `build_rom.sh` / `make`, is the optional libnds 2 /
Calico route with SD filesystem saving. It is in the **experimental** ZIP:
boot QA observed two white screens and no audio in DeSmuME after 900 JIT
frames and 1,800 interpreter frames. This observation does not establish
behavior on other loaders. Use `godguy_hw.nds` for the DS candidate.
The `godguy_hw_safe.nds` diagnostics disable sound and cartridge saving
to isolate startup problems. See [port verification](PORT_RELEASE_QA.md)
for the exact test scope and remaining hardware checks.

Earlier version notes below describe their original milestones, including
then-outstanding emulator checks. Use the build guidance above and
[port verification](PORT_RELEASE_QA.md) for current compatibility and evidence.

**v0.8: A CAST, WEATHER, WALKING THE GLOBE, BETTER SPRITES, A BETTER FLOW.**
- **Narrative**: a cast with portraits and typed dialogue (Wisp, Mira, Gruul, Elowen, Thorgrim, the Hollow King): a scene at the start of every chapter and an epilogue before the ending and credits. The Hollow King is the last god before you, who gave up; the story is about what to do with him.
- **Sprites**: 22 new creature shapes (each of the eight peoples now looks different; wolf, boar, sheep, cow; imp, werewolf, cyclops, demon, lich, hydra, scorpion, troll), crowns on elite and boss monsters.
- **Weather**: rain, storms (lightning strikes the land and flashes the screen), snow; it dims the light, greens dirt, kills fire and has its own music. Rain and snow are sprites.
- **Walking the globe** (3D): Y + A turns walking on; the pad moves an avatar tile by tile, the planet turns to keep it in front of the camera, A uses the current power on it. Checked on the PC (sphere: every tile faced within one tile); the cube world is not accurate enough so walking uses the sphere.
- **Flow**: START opens a pause menu (save, volume, difficulty, monsters, mode, new world, help, title) with confirmations, so a new world is never one stray button away; tool descriptions; a picker panel showing the choice before and after for spawn / gift / mutate; page dots; toast messages.

**v0.7: SUBSPECIES, A REAL INTERFACE, THE 3DS.**
- **31 original heritable subspecies traits** (venomous, thick-hided, swift, giant, tiny, fire-born, amphibious, winged, pack, regenerating, camouflaged, spitting, symbiotic...), expanded to 45 in the creature-life update above. Children inherit their parent's traits and now and then mutate; a creature can carry two. The MUTATE power (X / Y picks a trait you have met) makes a subspecies on purpose; page 5 of the top screen is the codex with live counts. These are my own design: the WorldBox wiki page could not be read from here (it sits behind a bot check), so nothing is copied from it. Monsters now also come as ELITE and BOSS ranks.
- **Interface**: the text console is gone. The top screen is a drawn interface (title screen with a spinning planet, status panels with the minimap, bars and icons, story / bestiary / codex / sculptures / debug / help windows with scroll bars), and the touch screen has a **toolbar with 10 power icons** you tap (arrows scroll; the 12 ground-painting powers show the ground they paint). The DS cannot write single bytes to VRAM, so every bitmap, tile and sprite is built in RAM and copied 16 bits at a time (the earlier build did not do this and would have drawn garbage on hardware).
- **Intro, ending and credits scenes**, a one-line narration for each chapter, tips for new players, a help page, difficulty (calm / normal / brutal), world seeds in the debug menu.
- **3DS port**: `3ds/build.sh` builds `godguy.3dsx` with devkitARM + libctru. The game runs unchanged on top of `compat/ndsshim.h`, a small stand-in for the parts of libnds it uses (tile layers, sprites, the 16 sound channels, keys, stylus). The same shim lets the real DS program run on a PC (`pc_ds.c`) with scripted input, screenshots and the sound it makes. The 3D globe is DS-only. PSP and Vita are not done: no SDK for them here.
- Tests: `tools/run_tests.sh` now also runs the real program headless.

**v0.6: THE REMIXES.** Every one of the 26 original BORE tracks gets two new versions with new, slightly familiar names (SUNMAN SUNRISE -> SUNWOMAN SUNSET and SUNMAN'S SECOND DAWN, THE TICKING BOMB -> THE TICKING CLOCK and THE DEFUSED BOMB, MISTER QUICKBULLET -> MISTER SLOWBULLET and MISS QUICKBULLET...): a REMIX (re-keyed up a fourth, new tempo, groove, bass and sounds, built from the song's other hooks) and a REBIRTH (the opposite mode, a quieter or stranger form with a neighbouring song's hooks woven in; one in three is a long minimalist piece). 52 tracks, 134 in all. They stay locked in the Aural Sculptures until the game is 100%: the story finished, all 320 monsters met and all 320 slain. Then they also join the in-game music. The debug menu can mark everything slain or set 100% directly.

**v0.5.1: AURAL SCULPTURES AND DEBUG.** The jukebox is now the *Aural Sculptures* menu (page 3 of the top screen): it unlocks by finishing story chapter 3 (or with the debug code), plays any of the 82 tracks and also tests any of the 29 sound effects (X / Y). The code UP UP DOWN DOWN LEFT LEFT RIGHT B A START on the title screen unlocks the **debug menu** (page 4): sim speed x1/2/4/8, freeze, set the year, chapter and item tier, unlock all items, monsters on/off, spawn any of the 320 monsters at the camera, kill or meet them all, heal and feed everyone, fill village stores, found a village, add stats, finish the chapter now, save / load / erase the save (B+A), play any effect, lock or open the sculptures, and a live creature / tick / seed readout. Both flags are kept in the save file (format version 2).

**v0.5: ENEMIES, STORY, SAVES, BIG PLANETS, 82 TRACKS.**
- **320 monsters** (20 kinds x 16 colours, from imps and ghouls to krakens, liches and the elder dragon; four new sprite shapes). They rise from rifts far from the villages, hunt people first, burn houses and are shot by towers; stronger kinds come as the world ages and as you finish chapters. Villagers fight back, and gifts of weapons and armour decide who wins.
- **Story**: 14 chapters (use your powers, found a people, build homes, meet and slay monsters, give gifts, grow a hall, reach years...). Each chapter you finish opens a tier of items for good, so free play only has what the story has earned (L+R+START opens everything). Page 1 of the top screen (SELECT) shows the chapter; page 2 is the **bestiary** (320 entries, ? until met, * when slain).
- **Saving**: the whole world, villages, bestiary and story go to `godguy.sav` on the SD card (libfat) every year; L+R+SELECT saves now; the title screen continues it. Tested on the PC: a loaded game runs on exactly like the unsaved one (all three planet sizes), and damaged or truncated files are refused.
- **Planets of 128, 192 and 256 tiles a side** (Y on the title screen); the 3D globe, minimap and picking scale to any size.
- **Music: 82 tracks and 29 sound effects**, amalgamated from the visible songs of BORE (tools/gm_analyze.py reads the .xm files for each song's tempo, key, mode and repeated hooks; tools/gm2_compose.py re-keys, re-modes and re-times them). 38 tracks are for places and moments (title, each biome, time of day, wars, each boss, chapter jingles, credits), 32 are full songs of 3-6 minutes (intro, verse, pre-chorus, chorus, breakdown, second verse, key-lift chorus, a bridge in the opposite mode, final chorus, outro) and 12 are long minimalist pieces of 3-10 minutes (cycling arpeggios, additive process, phasing, 3 against 4). The engine plays 10 looped wave voices (lead, ping-pong echo, counter, harmony, two detuned pads, bass, arpeggio, sparkle, and a Haas double of the lead), a synthesised sampled drum kit on four slots and the effects on a PSG pulse and the noise channel, in stereo: tested on the PC for clipping (none), left/right balance (mean 0.06) and width. Page 3 of the top screen is a **jukebox**.
- Keys: SELECT page, X+Y toggles the 3D globe, SELECT+START toggles story / free play (new world), START new world.
- Tests: `tools/run_tests.sh` (world, 3D picking, saving, story bot at three sizes, music render). The DS build itself is NOT verified in an emulator.

**v0.4: THE 3D PLANET IS PLAYABLE.** In 3D view the planet now sits on the touch screen and the stylus works on it directly: touch the globe to use the chosen power (paint, spawn, rain, fire, smite, gift, inspect, ...) on the exact tile under the pen, and drag to paint. Hold B and drag to spin the planet by hand; the D-pad still turns it, X / Y zoom, A changes shape, L / R change power. The pen is turned into a map tile by projecting the mesh exactly as the GPU does and picking the nearest front surface, so it works on the sphere, cube world and ring world. `gcc -O2 -DPCTEST -o pick_test pick_test.c -lm && ./pick_test` round-trips tiles through screen and back (not-grazing tiles come back within 1-4 tiles; on the ring world a tile hidden behind the near side of the ring returns what you see instead). Untested on real hardware or an emulator: no available emulator boots this build.

**v0.3: ITEMS, 3D PLANETS, LIGHT.** SELECT toggles a 3D planet view on the top screen (the touch screen keeps the HUD and map): D-pad turns the planet, X / Y zoom from far out to skimming the surface, A cycles the shape: SPHERE, CUBE WORLD, RING WORLD (the 128 x 128 map wrapped on each; it is re-painted every second). A 364-item catalogue (14 materials x 8 weapons, x 6 armours, 20 potions, seeds, foods, 40 relics, gems, god tools x 4 grades) is generated from tables; the GIFT power hands the picked item (X / Y cycle, with B held jumps ten) to a creature, a village or the land. Better things unlock as the world ages (years, folk, homes, level 3 halls); START + SELECT = free play, everything open. The 2D world now has a day and night cycle and shimmering water. PC previews: `gcc -O2 -DPCTEST -o pc3d pc3d.c -lm` draws the three planets.

**v0.2: VILLAGES.** Each people founds villages (a person with food and no home within 14 tiles settles). Villagers gather into a stockpile, eat from it, breed faster at home and stay close; villages build huts, houses, farms, towers and bigger halls (3 levels), raze to ruins if they die out, burn under fire / lightning / meteors. The orcs, goblins and ogres go to war with a neighbouring people; armies march, fight and raid. New powers: SETTLE, WAR, PEACE, BLESS; INSPECT on a building names the village.

**v0.1:** world generator (continents, oceans, ice caps, deserts, jungles, swamps, lava), 12 ground types as generated tiles, 392 creature kinds (8 peoples + 24 animal archetypes x 16 colour families, every one with its own name, shape, diet, habitat and speed), a living ecosystem (grazing, hunting, breeding, starvation, old age, dirt regrowing into grass), and 21 divine powers (paint the ground, spawn, rain, fire, lightning, meteor, smite, heal, feed, inspect).

Controls: stylus = use the power; D-pad = pan (B faster); L / R = power; X / Y = brush size, or species while SPAWN is picked; SELECT = +10 species; A = pause; START = new world. Top screen: HUD and the whole-planet map.

Build: `make` with devkitARM + libnds. PC test of the world and the ecosystem: `gcc -O2 -DPCTEST -o pc pc.c && ./pc <seed> <years>` (prints populations, writes /tmp/gg_world.ppm and /tmp/gg_zoom.ppm).

Roadmap: villages and civilisations that build, wars, disasters over time, 300+ items and tools, 300+ enemies, the story mode that unlocks free-play items, bigger planets (the world arrays are the limit: 256 x 256 fits the DS's 4 MB), saves, then PSP / Vita / 3DS ports.

## Story movies

Story Mode has 15 pre-rendered pixel-art films, with one for each of the 14
chapters and a finale after the Hollow King's epilogue. The films follow
Mira's first rain, the dispute at the river, Thorgrim's forge, the siege,
Elowen's growing bestiary, and the worlds the Hollow King lost. Every
chapter interlude leads into its dialogue. Press **A** or **START**, or tap
the cutscene screen, to skip the current film. Dialogue has a dedicated touch
button to skip the conversation. When gameplay resumes, the HUD highlights
the current goal for three seconds before another chapter can trigger.

The films and dialogue portraits share new 32 × 32 cast sprites. Each speaker
has a distinct silhouette, animated talking and blinking poses, and their
own role in the dialogue frame. Mira ages as the city grows.

The DS, DSi, 3DS and PC builds play the same 128 × 72 footage at 12 frames per
second over the game score. About 94 seconds of film and the portraits take
about 145 KiB. The films use the UI's existing transition buffer for decoding.

To regenerate the assets, install Pillow and run `python3 tools/make_story_fmv.py`
from `godguy/`. Edit the cast in `tools/story_art.py` and shot layouts in
`tools/story_shots.py`.

## v0.9.1 menus and loading screens
The title and pause menus are now structured with sub-menus: CONTINUE, CREATE A PLANET (size, world type, difficulty, create), OPTIONS (difficulty, music volume, monsters) and EXTRAS (Aural Sculptures, Bestiary, Subspecies, Help, Credits, Debug). The pause menu has RESUME, SAVE, OPTIONS, EXTRAS, NEW WORLD, MODE, TITLE SCREEN. START leaves an Extras page back to the menu. Making, loading or enlarging a world shows a loading screen with a growing planet and progress bar.

The CPU-cache build is now the main one: `godguy_hw.nds`. The old no-cache build is `godguy_hw_nocache.nds` (build it with `GG_NOCACHE=" " ./build_hw.sh`), and `godguy_hw_safe.nds` stays as the no-sound fallback.

## v0.9.2 create a planet and ground transitions
CREATE A PLANET now has land shape (continents / supercontinent / islands), sea level, climate, wetness, amount of starting life, seed (A rolls a new one) and a live preview map; the world behind the menu is regenerated as you choose. The map now blends where biomes meet (dithered fringes, shore foam on water edges, drawn from on-demand transition tiles) and deep water and lava animate.

Volcanoes now creep: lava spreads over nearby ground (scorching life and buildings) and cools to rock in rain.

## Chill pack
32 new items: 12 munchie snacks (eating one can give a creature a chill trait), 8 chill-plant seed bags and 12 couch-culture relics; 5 new subspecies: CHILLED, MUNCHY, GIGGLY, ENLIGHTENED, FLOATY.

Chill pack 2: Dave the Couch Wizard joins the story (chapters 4, 10 and 13), 16 more snacks/seeds/relics in total, 8 joke weapons and 8 joke armours, 3 more subspecies (COUCH-LOCKED, LUCKY, SPACED OUT) and new loading tips.

## Five great suites
Aural Sculptures gained six long medleys (the sixth, ALL OF IT, ONCE MORE, 26 min, is woven from every track including the other suites, with a newly composed sparkle line over it)
The first five: (open from the start, gold in the list): ONE LONG DAWN (7:40), THE WHOLE ROAD (11:00), A GOD'S AFTERNOON ON THE LONG COUCH (13:55), ALL THE KINGS AND ALL THE STORMS (17:10) and THE ENDLESS BORE (23:00). Each is woven by tools/gm3_compose.py from excerpts of the other tracks, time-scaled to one tempo and moved along a key plan.

Suites v2: every excerpt join has a drum fill and crash, some excerpts open drum-less, with an octave-up echo or with the lead laying out; each suite ends with a long drawn-out ending (the music slows to three times its length while the voices leave one by one, then held chords and a few bell notes) and a real master-volume fade to silence (GmSong.fade).

## Memory, and three platforms in step (v0.10)
- The music streams are now stored LZ-compressed in the ROM (tools/lz.py; 1.85 MB became 193 KB) and unpacked into one 99 KB buffer when a song starts. The transition-tile table became a small hash. The DS ROM went from 2.16 MB to 0.5 MB and the program now uses about 1.2 MB of the 3.0 MB of RAM it may use, so there is room for many more songs, bigger data and features.
- `./build_all.sh` builds all targets from the one shared source and runs the tests: `godguy_hw.nds` (DS, caches on), `godguy_hw_safe.nds` (DS, no sound), `godguy_dsi.nds` (DSi build, `-DGG_DSI`; normal header so a DSi runs it in DS mode), `godguy_dsi_mode.nds` (EXPERIMENTAL: unit code 3 so a DSi starts it in DSi mode with 16 MB RAM; untested, it may need proper DSi header fields) and `godguy.3dsx`. Every new feature goes into the shared source; anything only the DSi may use goes behind `#ifdef GG_DSI`.

## v0.10.1 features
New powers: EARTHQUAKE, TSUNAMI, BLOOM and GOOD VIBES (gives a chill trait and calms a village). Options now has GAME SPEED (1x 2x 4x). The world has its own events now and then: comet showers, bountiful harvests, the great munchies and festivals that end feuds.

## v0.11 kingdoms, wars and empires
Villages now belong to kingdoms (up to 8). Each has a ruler with a temper (warlike, peaceful, greedy, wise), gold, technology (nine techs), relations with every other kingdom, allies and wars. Relations drift with distance, race and temper; bad relations lead to declared wars, allies join in, soldiers march, and cities are captured (they change kingdom) instead of only razed. A beaten kingdom can become a vassal and pay tribute (and rebel later); a kingdom with five cities or two vassals becomes an empire; big cities send out colonies or revolt. Extras: KINGDOMS (list and details), JOURNAL (the last 24 events) and ACHIEVEMENTS (26). The minimap shows each kingdom's territory in its colour. Also: four new power icons, named elite/boss monsters (with a journal entry when a boss falls), a warm dawn/dusk light, GOOD VIBES and PEACE end kingdom wars too. Test: pc_kingdom.c. Worldbox's own wiki could not be read here, so the systems follow its general ideas (kingdoms, diplomacy, wars, alliances, vassals) rather than its exact numbers.

### Reworked from WorldBox's wiki (v0.11.1)
The wiki itself could not be fetched (Fandom returns HTTP 402 here), but search summaries of its pages gave concrete rules, now used: opinions are recomputed each turn from distance (touching borders -, far +), same species (+15/-10), same culture (+15/-15), alliance (+30), at war (-500), truce, territory (-1 per 5 more zones, capped -20), relative power and ruler tempers; wars come from plots (a kingdom plots for a few turns, then declares conquest war), spite wars (the WAR power) cannot be talked out of, peace comes from peace talks, kingdoms share wars with allies; each kingdom has a capital that never rebels, a maximum number of cities (3 plus one per governance tech), cities have loyalty that falls when over the limit or far from the capital, and a city may rebel (new kingdom, at war with the old one) when loyalty is negative, the kingdom is 15+ years old, the city has 10+ people and the kingdom has more than 6 cities or exceeds its limit; taking a capital shakes the loyalty of every other city.

### Gaps filled (v0.11.2)
Up to 40 villages (was 24; old saves still load). Kingdoms now also have religion, language and ruling houses (clans), which feed the opinions (religion +-15, language +-8, house -12 or +10), and vassals slowly take on their lord's culture, religion and language. Culture traits develop over time: XENOPHOBIC, SCHOLARLY (cheaper tech), MERCANTILE (double trade income), MARTIAL (+25% power), AGRARIAN (richer stores), PIOUS (loyal cities). Ruling houses can be overthrown at a succession. Five ages of the world (Hope, Shadows, Chaos, Wonders, Peace; twelve years each) tilt growth, monsters, loyalty, opinions and tech cost. Trade routes show on the minimap as gold dots running between trading capitals. The journal also records fallen elite monsters. Still not in: WorldBox's full culture-knowledge tree, religions with their own mechanics, languages as separate words.

### v0.12 culture tree, faiths and tongues
Culture knowledge tree (6 branches x 3 nodes): Governance (more cities), Zone control (more territory), Warfare (+10% power per node), Economy (+15% gold per node), Architecture (richer cities), Education (cheaper learning); kingdoms earn culture points and buy the next node of the branch their ruler's temper prefers. Faiths now have dogmas: SUNFAITH crusaders (+10% power, holy wars, converts neighbours), MOONFAITH peacekeepers (kinder opinions, quicker peace), STONEWAY builders (richer cities), OLD GODS mystics (creatures get odd traits). Five tongues with their own words (16 concepts each) drive the name system: kingdom names (word + ending in the founding language), city names (by the people's language), rulers (title word + name from the kingdom's current language) and faiths (the tongue's words for god and dogma). Extras: CULTURE TREE and LANGUAGES pages. Save format version 9.

### Interface pass (v0.12.1)
Inspect now opens a card on the top screen (portrait, health and hunger bars, traits and gear for creatures; kingdom, capital, loyalty, store, homes, farms, towers and war for villages). Menus show a one-line description of the highlighted item, the highlight pulses, and Extras pages have tabs: L and R switch between Kingdoms, Culture, Languages, Journal, Goals, Bestiary, Traits, Help (and Aural / Debug when open), START goes back. The toolbar slots carry a colour strip by kind of power (land, life, disaster, people, tools). The status bar shows the world age and weather.

### Menus on the touch screen, transitions, legend, browser (v0.13)
While a menu, page, dialogue or scene is open the screens swap: the interface moves to the bottom (touch) screen and the world goes up. Every control is touchable (rows, arrows, BACK, L/R page tabs, scroll buttons, YES/NO); the D-pad and buttons still work. Screens slide in and out (forward / back) or dissolve. The minimap has a kingdom legend (colour chip, name, red mark at war). New Extras page WORLD BROWSER: categories STARS (favourites), KINGS, CITY, FOLK, MOBS, ITEMS (by kind), POWER; A jumps the camera to the thing and opens its inspect card (items and powers get selected instead), X stars or unstars it; starred powers show a yellow mark on the toolbar; stars on cities, kingdoms, items and powers are saved. (Individual creatures cannot be starred: they have no permanent id.) Test: pc_touch.c.

## World generator 2 and the edge of the map
CREATE A PLANET has six land shapes (CONTINENTS, SUPERCONTINENT, ISLANDS, ARCHIPELAGO, TWO CONTINENTS, INLAND SEAS): land is built from separate plates with ocean between them, plus scattered islands. The new EDGE row picks what happens at the edge of the map: WALLS (an ocean border, creatures stop), VANISH (animals and monsters that walk off the map are gone, the peoples turn back) or WRAP (the planet is seamless and creatures walk round to the other side). The choice is saved. The camera still stops at the map edge; a creature that wraps appears on the far side of the map.

## Speed and the 3DS (step 8)
- **Kingdom answers are kept.** The cities, people and power of a kingdom, the distance between two kingdoms and a kingdom's zones are worked out once and remembered until a village or a kingdom changes (or the tick moves on), instead of walking every village each time the kingdom turn, the kingdom page or the browser asks. A redraw of the kingdom page costs about a hundredth of what it did. `-DKD_CHECK` compares every remembered answer with a fresh one (pc_speed.c does).
- **The globe is drawn only when something it shows changed**: the turn, the zoom, walking, clouds, weather, the blink of stars and city lights, a power used, or every 16 ticks. A paused or still planet costs nothing, and the picture is sent to the screen only when it was redrawn.
- **A faster shim renderer** (`shimRenderChanged` in compat/ndsshim.h): palettes as a table, map and tile lookups once per 8 pixels, and a hash of each engine's inputs so an engine that did not change is not drawn again; it says which screen changed. It gives the plain renderer's picture byte for byte (the plain one is kept as `shimRenderRef` and pc_speed.c compares them on the real program under random keys and stylus).
- **3DS**: the New 3DS speed-up is switched on (`osSetSpeedupEnable`), a screen is copied only when it changed (and for the two frames its two buffers need), the copy walks 8 x 8 blocks because the 3DS screens are stored column by column, and the sound queue is eight frames deep, filled in order. `3ds/stub/3ds.h` stands in for libctru so pc_3ds.c can test the platform file on a PC. Not run on a real 3DS: no devkitPro here.
- Crowd cost: already flat from step 3 (a bounded number of creatures walked per tick); pc_speed.c prints the cost for 1500, 6000 and 12000 creatures.

## DSi mode (step 9)
`godguy_dsi_mode.nds` (built by `build_dsi.sh`) is now a real DSi-mode build: `-DGG_DSI16` gives planets up to 768 x 768, 38,000 creatures and 128 villages in 16 MB. Its own linker script (`hw/arm9dsi.ld`) keeps the code low, puts the big arrays above the ARM7 / IPC block and ends them before a 2 MB uncached save block at `0x02C00000` (cache region 3 in `hw/crt0.s`, whole main RAM is region 1). `crt0.s` first probes the RAM (two free words 8 MB apart): on a 4 MB machine it shows a red screen and stops before anything is cleared. `tools/dsihdr.py` writes the DSi header fields (unit code 3, region flags, title id, size) and the header CRC. `godguy_dsi.nds` stays the safe DS-mode ROM with the DS sizes.
- The ARM7 now looks for the firmware touch settings at both `0x02FFFC80` (DSi mode has no 4 MB mirror) and `0x027FFC80`.
- A packed save bigger than the cartridge chip now fails ("SAVE FAILED") instead of wrapping round; `saveGameRaw` reports a failed pack.
- Tests: `pc_vilsave.c` (768 planet saves, packs, loads back identical; the packed size is printed) and `tools/dsi_emu/probe.py` (Unicorn: 16 MB gets past the probe and into `hwBoot`; 4 MB gets the red screen with the program intact).
- NOT verified: the touch screen and sound of the ARM7 in DSi mode (the DSi uses another touch / audio chip there), and the real header on a real DSi. If DSi mode misbehaves, use `godguy_dsi.nds`.

## War counting (step 10e)
Every 256 ticks the war groups are counted again from the creatures (`wgBuild`), and each soldier asked `vilNear` for its home village, which walks every village slot: 12,000 soldiers x 64 slots in one tick (and 40,000 x 128 in DSi mode). On the PC that one tick cost about 1.1 ms against a mean tick of 0.014 ms, which on a DS is a hitch of several frames every 256 ticks. Now the villages are laid on 16 x 16 tile blocks once a count (`wvBuild`, a village goes into every block its 14-tile reach touches) and a soldier reads only the few villages of its own block (`wvNear`), in the same order and with the same test, so the answer is the same tie for tie; a block with more than 8 villages falls back to `vilNear`. The war plays out exactly as before (same state hash, same casualties); the count costs 0.3 ms instead of 1.1 ms at 64 slots and 0.4 ms instead of 2.0 ms at 128. `-DGG_SLOWHOME` counts the old way. Test: `pc_home.c`.


## Near-camera wars at big sizes (step 10g)
Up to 12,000 soldiers the war around the camera matched the full per-unit run, but at 32,000 and 60,000 the near camera under-killed by 10 to 12%: an army counted as near when its centre was anywhere in the camera window, yet its soldiers stand up to 14 tiles round that centre, so many of them were outside the window and left to the slow rotation (one visit per creature every ~2,400 ticks at 32,000), where they hardly fought. The near zone is now smaller: `FAR_MARGIN` is -2 (an army is near only when its centre is 2 tiles inside the window, so a bigger share of the fighting is settled by the far-battle roll). Against 8-seed full per-unit references (`war_ref_dsi.txt`, `war_ref_big.txt`; the old 2-seed ones were too noisy) the worst checkpoint is 4.9% off at 12,000 (was 9.6%), 4.8% at 32,000 (was 12.4%) and 6.9% at 60,000 (was 10.5%), limit 10%. -6 fixed the big wars too but made the 12,000 war over-kill near (11.0%), so -2 is the value that passes all three. Two other ideas were tried and dropped: letting near-army soldiers outside the window march, and letting far armies fight a near army by roll. `GG_BIGWAR=1 tools/run_tests.sh` runs the two big wars (a few minutes); `pc_roll` is now in the suite.

## Save and load in a rolled war (fix to step 10f)
`pc_save` showed that on the 192 planet a loaded game did not go on exactly as the game that was saved ("600 ticks later equal to the unsaved run: NO"); it began with 10f and every commit before it passes. The cause: after a save the running game still had the rolled count switched on (`wgKeep` > 0, so the averages of an army came from the slices), but a loaded game started with `wgKeep` at 0 and used the exact count (`wgBuild`) until its first 256th tick, so the two used different army averages and drifted apart. `wgBuild` now sets `wgKeep` to the creature count, since an exact count leaves every `wgOf` good. `pc_save` passes on all three planet sizes, `pc_roll`, `pc_far`, `pc_ident` and the three war benchmarks are unchanged or better (12,000 war: 4.6% off). The old "damaged header refused: NO" line was not a bug: `saveGame` keeps a `.bak` and `loadGame` falls back to it, so a damaged save still loads from the previous one. `pc_save` now checks that the loader itself refuses the damaged header, that `loadGame` then recovers from the `.bak`, that a damaged file with no backup is refused, and that a truncated file is refused; it also returns a failure status for them.

## Rulers, pan and speed (v0.13.1)
- **Ruler stats (Pack A1 of docs/GODGUY_NEXT_ADDENDUM.md).** Every ruler has STEWARDSHIP, WARFARE, DIPLOMACY and INTELLIGENCE (1 to 10), worked out from the ruler's name seed and years of rule (`kdRStat`), so nothing is saved and old saves load unchanged. Stewardship: +1 city cap per 6 points and loyalty target +2 per point over 5. Warfare: power +3% per point over 5. Diplomacy: opinion of every kingdom +1 per point over 5. Intelligence: tech cost -2% per point over 5. The kingdom card shows the four; a coronation goes to the journal. Test: `pc_rulers.c`.
- **B + stylus drag pans the 2D map** (normal and zoomed view); nothing is painted while B is held. Test: `pc_pan.c`.
- **B + A cycles the game speed** 1x / 2x / 4x.

**v0.30: VOICES AND HIDDEN TRACKS.** The music player has a vocal chop kit (`tools/gm_vox.py` builds `source/gmvox.h`, 4-bit ADPCM unpacked into a small buffer when struck): 52 chops. 24 are cut from the GBA game's voice clips and pushed hard (12 tonal chops from the sung "serenade" clip retuned to every note, 12 textures: laughter clouds, a backwards yahoo, a stuttered yeha ...); 28 are the songs' OWN voices, cut by `tools/extract_song_vox.py` from the CORPORATIONS vocal stem and the DUCK & COVER Koala project and given ten treatments (raw, cloud, backwards, stutter, low crush, squeak gate, shuffle, robot, ghost, tape stop). They play from the drum-B stream (ids 16 and up) and borrow a cymbal channel while they sound. CORPORATIONS (riff and bass brought up an octave so the DS speaker can play them, notes held to the next onset, the lead echoed) and DUCK & COVER (half-time, 88 bpm, dark mood) are in the jukebox, read from their MIDI files. 26 hidden tracks (`tools/gm4_compose.py`) retell the original BORE songs close to how they were (own key, mode, tempo and hooks; intro, verse, pre-chorus, chorus, verse, chorus, bridge, last chorus, outro) with voices; they show as "?? HIDDEN TRACK ??" in the jukebox until the story opens them: chapters 1 to 14 one each, then every 4 achievements, the end of the story, 100%.

**v0.31: LYRICS ON DUCK & COVER, WAR MUSIC THAT FOLLOWS THE BATTLE.** DUCK & COVER now carries the original lyric phrases from the Koala project (`tools/duckcover/lyrics`, `lyric_events.json`), time-stretched onto the 88 bpm grid, lowpassed, wrapped in a plate-reverb tail and sounded dry on one side with a quieter stereo echo copy a sixteenth later on the other (stream-B ids `GM_VOX_LYR0` and the `GM_VOXE0` echo ids). The chop data now lives in the ARM7 binary (`hw/arm7vox.s`, 0x02390000) so the DS builds keep their RAM; decode buffers are at 0x023D0000. WAR DRUMS plays only while blows are really being struck near the camera (`warHeat`, fed by `ntHit`), not merely during a declared war, and opens up with the size of the crowd (`gmCrowd` 0..400): bass and pads alone for a skirmish, then lead, counter-line, harmony, arpeggio and glitter, cymbals and chops, then run-time timpani, crashes, tom fills and noise-and-pitch risers and falls (`gmWarExtras`, `gmSwoop`). `GMCROWD=<0..400|-1 for a ramp> ./pc_music 22 out.wav 89` renders it.

**Duck & Cover vocals, second pass.** The lyric chops are now tuned to what the song itself plays under them (`tools/duck_lyric_notes.json`, written by `gm4_compose.py`): the hook phrase is moved so its top note is the song's top note (F#4 in "from the lover that you have loved"), the rest snap to the notes the melody and bass play there; stretching is WSOLA. They sound at full level (the melody voices duck under them) (the repeat pass of that version was dropped in the third pass below).

**Duck & Cover vocals, third pass.** The first extraction had missed pads 6 and 7 of the Koala project: pad 6 is the 20 s sung verse ("to where you're loved by the gods", "hallelujah every day" ...), played once from beat 34, and pad 7 a looped syllable used for long hits and stabs. `tools/extract_lyrics2.py` cuts the verse at its silences into six phrases and adds pad 7, and every phrase now sits at the project's own bar and beat (its 145 bpm becomes 88, same length in beats): 18 lyric chops, no repeat pass. Two phrases that overlap in the project play dry (no echo copies). The packed chops grew to 309 KB; the ARM7 blob region is 0x02390000-0x023DD000 and the two decode buffers (38 KB each) sit at 0x023DD000.

**v0.32: THE 3DS SOUND (and a third Duck & Cover pass).** The 3DS build mixes the same 16 channels through a richer mixer (`SHIM_HQ` in `compat/ndsshim.h`, on a New 3DS; an old 3DS keeps the plain mixer, see `plat_isNew3DS`): cubic (Hermite) interpolation instead of nearest-neighbour (no more aliasing grit on the waves, no hiss on the drums), every melodic voice played as three slightly detuned copies spread across the stereo field (a unison chorus), volume and pan smoothed over 1.5 ms (no clicks) with an equal-power pan law, a band-limited PSG square, a Freeverb-style stereo reverb and a soft-knee limiter instead of a hard clip (denormals kept out of the reverb tails: they are very slow on an ARM11). The lyric phrases of Duck & Cover are a 16 kHz set there (`GM_HQ=1 python3.13 tools/gm_vox.py` writes `source/gmvox_hq.h`; built with `-DGG_HQVOX`; the phrases are re-cut from the Koala project at its own 48 kHz). `pc_hq.c` plays one song through that mixer (`./pc_hq out.wav <track> <seconds>`, `GMCROWD=-1` ramps the war crowd); the test suite renders three songs through it and checks for clipping.

**v0.33: QUALITY CONTROL FOR EVERY TRACK.** All 168 tracks now go through `tools/gm_up.py` (repairs, variation of repeated bars, phrase-end fills, an arc through the piece) and get a measured loudness trim (`tools/gm_loud.json`); `tools/gm_qc.py` reports before and after, see MUSIC_QC.md. The 3DS also feeds its sound for the real time elapsed and unpacks the vocal chops once at start-up.

**v0.34: CORPORATIONS' OWN VOICE, THE SAMPLED RISERS, AND THE VOCALS-CUT-OFF BUG.** (1) All 56 sung phrases of CORPORATIONS (`tools/extract_corp_lyrics.py` cuts them from the isolated vocal stem, `tools/corporations/lyrics`) now sound on the sixteenth the song sang them, at the song's own 131 bpm and pitch (the voice was 4 cents off the 12-tone grid: left alone), with a light plate tail, placed alternately left and right of centre, over the manipulated chops of the same voice and the MIDI band, which steps back 22% under each line. Measured on the 3DS mixer: each phrase correlates with the stem at 0.88 (median) and lands within 5 ms of the same offset. The 3DS has all 56 (12 kHz); the DS holds the 7 loudest (21 s, 4.5 kHz: the ARM7 blob now starts at 0x02382000, right after the ARM7 code, which gave 57 KB more room, and is full); DSi mode holds all 56 as an array in the ARM9 program (`GM_FULL=1`, `source/gmvox_full.h`). `GM_VOX_N` is 112 now, which is every id the drum-B stream has, so the Duck & Cover echo copy is the lyric's own id with the soft bit set. (2) THE BUG behind "the vocals are still not right": a cymbal channel was killed by its old id even after its sample had ended, and the id (a channel number) had meanwhile been given to ANOTHER sound, so the next hat cut the vocal phrase short (on the DS and 3DS too). `gb_hit` now kills only while the hit is still sounding (`ghEnd`). (3) The WAR DRUMS swoops are samples now (a reversed-cymbal riser with a low swell under it, and a sub-boom impact with a falling tail: `gm_kit.py` `mk_riser`, `mk_impact`) instead of PSG sweeps. (4) `pc_fix` now mixes the sound it makes so finished samples free their channels.

**v0.35: CORPORATIONS ON THE GRID, DUCK & COVER IN TUNE, AND THE 3DS PUSHED.** (1) The CORPORATIONS phrases were placed against the wrong beat zero (the timing list's first beat, 0.344 s, instead of the MIDI grid's 0.152 s from `tools/corporations/notes.json`: 190 ms early against the band) and the recording is tuned to A = 430 Hz (40 cents flat against the MIDI): both fixed. The band is now remixed on top of the MIDI (never changing its notes): a third below the lead on the harmony voice, a rising sparkle, phrase-end fills, and a riser, impact and crash into every eighth bar (`remix=True`, `gm_up.py`). (2) The Duck & Cover lyrics all share one transposition now: the Koala project is a whole tone above the new song (its hook tops out on G#4 where the song has F#4), so every phrase moves down 2.0 semitones and then onto the song's notes (before, each phrase searched for its own offset, which put "from the heavens up above" in the wrong place). (3) The 3DS mixer (`SHIM_HQ`) has 24 channels (vocals, drums, music and effects each keep their own), a VOCAL BUS (the lyrics get a ping-pong echo of a dotted eighth at the song's tempo and a bigger room than the band), a KICK SIDECHAIN (every kick ducks the melodic voices by up to 32% and lets them swell back), tape-style drive on bass voices (harmonics a small speaker can play) and a master compressor in front of the soft limiter.

**v0.36: THE ROSTER, THE TERRAFORMERS, EVOLUTION AND THE REST OF THE GAP LIST.** (Most of the old gap list had in fact been built already; `WORLDBOX_GAP_LIST.md` was out of date. What was missing, now done:) **29 new kinds** (archetypes 44..72, so the monsters start at `ARCH_A` 73 now; 1,624 species): CAT, DOG, CHICKEN, GOAT, ARMADILLO, OSTRICH, SEAL, PIRANHA, BUTTERFLY, GRASSHOPPER, FLY (insects), FAIRY, UNICORN, WHITE MAGE, DRUID, FLOWER BUD, CRYSTAL SWORD, BITBA, GARL, SMORE, ACID BLOB, and eight **terraformers** (diet 6, harmless, 24 new 8 x 8 shapes): GOD FINGER (raises and lowers the land in turns), BLACK ANT (digs: grass to dirt, hills down), RED ANT (builds mounds and mountains), BLUE ANT (floods the shore: land within two tiles of water becomes water), GREEN ANT (plants: dirt to grass to forest), WORM (eats the vegetation in a line), SAND SPIDER (turns land to sand, sand to desert), PRINTER (stamps a 3 x 3 patch of the ground it stands on four tiles ahead). They never work on a tile with a building or a creature on it, and they are rare in a new world (one in eight of the animals placed). The magical animals act: the FAIRY, UNICORN and WHITE MAGE heal (and cure the plague), the DRUID and FLOWER BUD plant, the BUTTERFLY pollinates, the ACID BLOB corrodes. **Evolved forms** (law EVOLUTION): an animal can evolve into its own named form (CAT -> MEOWMORPH, DOG -> BARKFOLK, WOLF -> FANGKIN ... 57 names in `evNm`): sapient, half again the health and years, +3 damage, a crown (`FL_EVOLVED`). **Spawner monsters** now spawn: the TUMOR MONSTER makes BIOBLOBs, a BIOBLOB makes more and leaves swamp, the LIL PUMPKIN makes pumpkins, a kill by an ASSIMILATOR becomes a BIOBLOB (all limited by the world's monster count). **Captain down:** when a fallen war hero (a notable with ten kills, or five) dies, his people within ten tiles are routed for about eleven seconds and run for home (`routed`, `rz[]`; nothing saved). Interface: OPTIONS > MAP TINT has a CITY mode (every city its own colour) next to kingdom, culture, faith, language and relations; OPTIONS > MAP DOTS shows every kind of creature on the minimap by kind; EXTRAS > POPULATION counts the people under each people, culture, faith and tongue; the WORLD BROWSER remembers eight jumps (SELECT goes back to where the camera was); the save carries the zoom level (save version 11: older saves no longer load). `pc_roster.c` tests all of it.

**Sapient animals do more (v0.36.1).** Around a den, sapient animals now make simple gear (a weapon and armour of the first tier), their tribe grows (a child of a sapient animal inherits the mind while fewer than a hundred live: `sapNow`), they raise more huts (up to four in a den's reach), and they fight any monster within two tiles. Five of the new sprites were redrawn (piranha, fly, druid, garl, worm).
## 19 November 2026 — special-entity event prototypes

The SPECIAL EVENT power now cycles six encounters (Navy Seals, Planes, Hypercube, Ghost Civilization, Cybercore and Super Pumpkin). FIRE ELEM. cycles five saved elemental variants. These reuse existing units and the fixed-size hazard records; they are gameplay prototypes, not a claim that each is a finished standalone species. See [`docs/GODGUY_SPECIAL_ENTITY_BATCH.md`](../docs/GODGUY_SPECIAL_ENTITY_BATCH.md) and the updated gap list for the exact scope and remaining art/kingdom work.
