# BORE: full technical notes (the long README)

**Scope update — December 3, 2026.** These extensive GBA notes retain period-specific implementation and design history, including older expansion counts, ROM/RAM figures and job defaults. For the current GBA build use [root README](../README.md) and production source. For SNES read [current build](../CURRENT_BUILD.md), [Codex handoff](BORE1_CODEX_HANDOFF.md) and [milestone inventory](BORE1_MILESTONE_INVENTORY.md). M59 is the latest fully emulator-tested SNES release; M60 is a repaired development candidate. The repaired code revision e24e906de99285e49822608f25ffc824aeb55c02 has [workflow 47197930564](https://github.com/masong0508-lab/bore-gba/actions/runs/47197930564); verify exact results before promotion. The GBA and native SNES architectures, saves and controls differ; do not apply GBA addresses or streamed-music instructions to SNES.


GBA voxel creature creator, the seed of a later life sim. Pseudo-3D isometric view, humanoid-friendly build space:
**6 wide × 4 long × 8 high** blocks. Parts: HEAD, TORSO, ARM, LEG, EYE, MOUTH, EAR, HAIR, each in 3 sizes (S/M/L = 1×/2×/3× blocks).

## Boot logo
At power on the game plays the **DippInn Productions** logo, about 8 s long. It comes from `source/logo.c`, taken from the danny-steel project. It draws a dusk scene with parallax, then a grey scan line, then the text with a rope underline. All of it is drawn in code with tiled mode 0 and HBlank DMA, so it needs no image files. Its tables live in EWRAM. Press A or START to skip it. Afterwards the game resets the display registers and goes to the title screen.

## Controls
| Key | Action |
|---|---|
| D-pad | move cursor (left/right = X, up/down = Z) |
| L / R | cursor down / up |
| A / B | place / erase part |
| Start | cycle size S, M, L |
| Select (tap) | next part |
| Select + L/R | previous / next part |
| Select + Left/Right | turn the view 90° (D-pad then moves relative to the screen) |
| Select + A / B | cycle skin / hair colour (recolours everything) |

Arm, leg, eye and ear are mirrored automatically across the body.

## Build
Push to GitHub: the **Build GBA ROM** workflow produces `bore.gba` as an artifact (every push to main also updates the *Latest build* release; tag a commit for a release of its own).
Locally with devkitARM and Python 3 installed: `make`. Run in mGBA or on hardware.

**The ROMs.** `bore.gba` is the **whole game**, all six expansion packs in: the one to play, so nothing ever looks missing. `bore-base.gba` is the base game alone (every pack's slot blank) and `packs/` has one BPS patch per pack (BORE-EP1-BORE-OUT-MAN, EP2-BOREZIES, EP3-WORLD-WAR-BORE, EP4-BORTUA-FIGHTER, EP7-BOREAGOTCHI, EP8-BOREPILOGUE). The patches go onto `bore-base.gba` in any order, alone or together; patching all six gives `bore.gba` byte for byte.
- *The slots* (`tools/make_packs.py`, `tools/bore.ld`, `tools/packs.ld` and `source/packslots.h` written by `make_packs.py ld`): each pack owns a fixed slot at the top of the ROM (0x09BC0000 up: the last 4.25 MB of the 32 MB ROM, so the base game may use everything below 27.75 MB; BORTUA FIGHTER's art needs 4 MB, the others 512 KB or 1 MB). The link puts the pack's header (`XP_HD`: 'BXPK', the pack, a version) first in its slot, then its code and tables, by section name. `xpHave(p)` reads the header; every way into a pack checks it first, and a pack that is not in says NOT INSTALLED (`exNotIn`).
- *Any order* (`make_packs.py split`): a BPS patch checks the CRC32 of the ROM it is given, so the last word of every slot is solved (over GF(2)) to cancel that slot out of the CRC32: the ROM's CRC32 is the same with any set of packs in it, every patch sees the checksum it expects, and each writes only its own slot. The split checks all 64 sets of packs, seven orders of all six, and a pack patched twice.
- The CREATOR DEMO (`make creator`) leaves the slots out of its ROM altogether.

## Life stages (BABY, CHILD, TEEN, ADULT, ELDER)
The creature has an **AGE**: pick it on the BODY tab of the creator (first row), or, in the classic creator, on the AGE entry of the list (A or Left/Right). The creative space grows with the age (and an elder is a little stooped):
| Stage | Build box (W x D x H) | Biggest block | Looks on offer |
|---|---|---|---|
| BABY | 4 x 4 x 5 | M | BIG HEAD / STUBBY, no big ears, CROP or BALD, 4 colours per row |
| CHILD | 4 x 4 x 6 | M | no BROAD, no LONG hair, 6 colours |
| TEEN | 6 x 4 x 7 | L | everything but BROAD, 8 colours |
| ADULT | 6 x 4 x 8 | L | everything (old people and saves are adults) |
| ELDER | 6 x 4 x 7 | L | everything |
The picker rows skip what a stage cannot have, the block builder only places inside the stage's box (its grid shows the box) and greys out sizes that do not fit. A look-built creature is rebuilt for the new stage; hand-built blocks stay (and are cut to the box if you go to a smaller stage, after asking).

In the life: the **BABY cannot be steered**: it toddles about by itself and a caretaker keeps its needs up. Child, teen and elder walk slower than an adult; the career (shifts, quota, bills) is for TEEN and ADULT only (an elder is retired). At midnight the days in the stage count up and the creature grows to the next stage (a "NOW A CHILD" note, and its sprites are re-baked). ELDER is the last stage.

**OPTIONS > TIME > AGES** (a section of the TIME page): **AGING** (OFF / SLOW / NORMAL / FAST: slow doubles the days of every stage, fast halves them, off keeps the age you picked) and how many game days each stage lasts: **BABY** (default 2), **CHILD** (3), **TEEN** (3), **ADULT** (7, or FOREVER to never grow old); each is 1, 2, 3, 5, 7, 10, 14, 21, 30 or 60 days. The stage is saved in the person (room slot format 2; format 1 slots load as adults) and also in SRAM at 5008 so growth survives a power cycle.

## Main menu, room builder, settings
Boot goes title -> **main menu** (PLAY, CREATE A BORE, BUILD ROOM, JUKEBOX, SETTINGS, HOW TO PLAY). "MAIN MENU" is the last entry in the creature part list and in the pause menu.

**Build Room** tools (Select taps to the next tool): ROOM (A corner, A again = walls + floor + doorway, min 3x3), WALL (straight line), FLOOR (fill area), ITEM (single tiles), ERASE (clear area). L/R picks floor (or item); Select+L/R picks wallpaper. 14 wallpapers and 14 floors, 90s house (floral, peach stripe, Memphis, wood panel, gingham, teal carpet, checker lino...) and factory (corrugated, red brick, cinder block, hazard, steel plate, grate, oil-stained concrete...). Floors, wallpaper and tiles are saved to SRAM.

**Settings** (saved to SRAM; open from the main menu or the pause menu). Rows are colour-coded green (fast) / yellow (mid) / red (slow), and a live **DRAW COST** meter measures how long a frame really takes to draw on your device, with 60 / 30 / 20 marks showing which frame rate it can hold (it warns when your frame rate is too high).
- PRESET: LOOKS / BALANCED / SPEED / BATTERY (CUSTOM once you change anything)
- AUTO TUNE (press A): measures your screen and picks the prettiest preset that stays smooth
- FRAME RATE 60 / 30 / 20 / 15 (logic always runs at 60 steps/s, only the redraw rate drops)
- WALLS full / cutaway / low, WALLPAPER and FLOORS patterns or plain, SHADOWS on/off
- INFO ON SCREEN full / slim / off (alerts always show), SOUND on/off
- ROM SPEED fast / safe (safe = power-on waits, for fussy flash carts)
- PERFORMANCE INFO off / FPS / DETAIL (FPS + LOAD, 100 = a frame is just fitting)
- RESET ALL

## Options (the SETTINGS screen, rebuilt)
Main menu -> **OPTIONS** (also in the pause menu and the map menu). Eight pages: **VIDEO** (the old settings: preset, auto tune, frame rate, walls, wallpaper, floors, shadows, performance info, ROM speed), **PLAY**, **TIME**, **AUDIO**, **INPUT**, **HUD**, **ROOMS**, **DATA**.
| Key | Action |
|---|---|
| L / R | change page |
| Up / Down | pick a row |
| Left / Right (or A) | change it |
| Select | put the row back to its normal value |
| B / Start | back (everything is saved) |
A gold dot marks a row that is not at its normal value. The row under the cursor explains itself in two lines.
- **PLAY**: NEEDS (off to brutal), FOOD AND WC, CAREER on/off (off = no shifts, quota or bills), JOB QUOTA, BILLS, SCORE multiplier (x0.5 to x3), TOP SPEED (80 to 150 %), MOOD EFFECTS, HURT (normal / gentle / no death), AUTO SAVE LIFE, FREE WILL. (PIPE AGE moved to TIME > AGES.)
- **TIME**: everything about time, in three sections. UP from the top row (or DOWN from the last row) puts the cursor on the section strip, LEFT / RIGHT (or A) switch section, DOWN or UP goes back to the rows. A gold dot on a section tab means a row inside it is not at its normal value. **DAY**: DAY LENGTH (3 / 6 / 12 / 24 min or stopped), CLOCK (24 h / 12 h / hidden). **AGES**: AGING plus BABY / CHILD / TEEN / ADULT LASTS (see Life stages) and PIPE AGE. **TIMERS**: COMBO WINDOW (1.5 to 6 s) and MESSAGE TIME.
- **AUDIO**: SOUND, SFX VOLUME, MUSIC VOLUME, **GAME MUSIC** (off by default: random checked jukebox songs play while you play, another starts when one ends, it fades to half volume while the pause menu (or anything opened from it) is up, and sound effects play over the music; mixing runs in an interrupt, so it costs some speed on slow devices), TITLE MUSIC, **MENU MUSIC** (on by default: a random checked jukebox song plays in the main menus, see **Jukebox**).
- **INPUT**: BUTTONS (swap A/B, L/R or both, on every screen), CURSOR REPEAT speed of the editor, BUTTON TEST (shows the keys the game sees).
- **HUD**: INFO ON SCREEN, THOUGHT BUBBLE, WANTS AND FEARS, ACTION CAM, ACCENT COLOUR (gold, mint, sky, pink, orange, lilac).
- **ROOMS**: EDITOR MINIMAP, SAVE ON EXIT, ASK BEFORE RESET, SLOTS SAVE (room / room + person / all three), ASK IN SLOTS, SAVE MAP TO SLOT, BOOT LOADS PERSON.
- **DATA**: SAVE LIFE NOW, ERASE LIFE, ERASE SAVED MAP, ERASE ALL SLOTS, ERASE EVERYTHING (main menu only, asks twice), SAVE MEMORY TEST (checks the cart or emulator keeps saves), RESET ALL OPTIONS.

**Adding an option** takes four small steps (written at the top of `source/opts.h`): add a name at the *end* of the `XO_` enum, add its choice count and default to `xoCnt[]` / `xoDef[]`, read `xo[XO_X]` where the game uses it, and add an `XR(...)` row to a page table in `source/optscreen.h`. Options are one byte each, saved with a checksum and a range check per value, so an older save simply gets the defaults for options it does not have.

## Room slots
Main menu (or pause menu, or map menu) -> **ROOM SLOTS**. Twelve named saves (the list scrolls); each holds any of a **room** (walls, floors, wallpaper, items), the **person** (the creature, including hand built blocks) and the **life** (needs, cash, job, clock, skill). What a save stores is the SLOTS SAVE option.
| Key | Action |
|---|---|
| Up / Down | pick a slot (the room is previewed on the right) |
| A | the slot's list: SAVE HERE / SAVE OVER IT, LOAD ALL, LOAD ROOM ONLY, LOAD PERSON ONLY, RENAME, COPY TO, INFO, DELETE |
| Select | help |
| B / Start | back |
The slot you saved to or loaded last is the **active slot**. With SAVE MAP TO SLOT on, the editor's SAVE MAP also writes it; with BOOT LOADS PERSON on (default) the person of the active slot comes back at power on. Loading is checked first (checksum, map size, every value) and only then applied, a save only touches its own slot, and a damaged slot is shown as DAMAGED instead of being loaded.

**Format** (all in `source/slots.h`, made so a whole house can be added later without breaking any save): a 32 byte header (magic, version, kind ROOM or HOUSE, span = how many consecutive slots it covers, what it holds, payload length and checksum, map size, save counter, name) and then a list of tagged chunks (`R` room as run-length packed tiles, `C` person, `L` life, `H` reserved for the house plan). Readers skip tags they do not know. A house is KIND 1 with a span of several slots; the slot screen already lists, protects and deletes those. To add houses: write `houseSave()` / `houseLoad()` and set `SLOT_HOUSE_READY` to 1.

## Walls (The Sims style) and 103 wallpapers
Walls are drawn like The Sims: a wall tile is a **thin, tall panel** (24 px, 3 blocks) through the middle of the tile, joined to its neighbours into lines and corners, with the room's floor running under it. Only the face the camera sees is drawn, with the wallpaper on it and a light trim along the top. **Cutaway** (OPTIONS > VIDEO > WALLS): a wall segment that hides the inside of a room drops to a low stub, back walls stay full height. "Inside" is any floor you cannot reach from the edge of the map without crossing a full wall or a doorway (a one-tile gap in a wall); low walls ('w') are fences and never close a room. Collision is unchanged (a wall still fills its tile).
- **Cheaper to draw**: a full wall tile now writes about 290 pixels (with the floor under it) against about 408 for the old wall block, a cut-away one about 118 against 272.
- **Wallpapers**: the 14 old patterns plus **89 wallpapers converted from a Sims 2 custom-content set by KHLVH** (ModTheSims, 2005). `tools/make_wallpapers.py FOLDER` reads the `.package` files (DBPF, QFS decompression and the DXT textures in `tools/sims2tex.py`), shrinks each to one tile of wall (8 x 24), pre-shades it for both visible faces and writes `source/wallart.h` (66 KB, ROM only: **no RAM**), and a preview sheet `assets/preview/wallpapers.png`. The room editor's WALL tool (L/R, or SELECT+L/R in other tools) cycles through all 103 and shows the name. The default house uses PARLOR, OCEANIC and METAL DECK (reset the map to see them).
- Saves: the map in SRAM already kept a byte per tile; room slots now use room format 2 (a byte for the floor and one for the wallpaper; format 1 slots still load).
- **Credits**: the converted wallpapers are KHLVH's work (the "KHLVH 06162005" wallpaper set on ModTheSims); they are in this repo only as the shrunk 8 x 24 versions. Check the creator's terms before you distribute a ROM with them.

## Chill pack (the PUFF PUFF PASS side of BORE)
- **New furniture** in the room editor's ITEM tool and in the starter lounge's chill corner, baked like every item (ROM only):
  - **WATER PIPE** ('G'): a green glass pipe.
  - **LAVA LAMP** ('V'): purple fluid with orange blobs. It counts toward a nicer room.
  - **BEANBAG** ('U'): four turns. It works as a sofa for COMFY, for you and for free will.
- **Using the pipe** (R next to it):
  - **Who can use it:** grown-ups, and late teens when **OPTIONS > TIME > AGES > PIPE AGE** is LATE TEENS (the default; ADULTS ONLY turns it off). "Late" is the last quarter of the teen stage in whole days, so it follows OPTIONS > TIME > AGES (TEEN LASTS) and the AGING speed. For example, a 7-day teen stage at NORMAL opens it on days 6 and 7; with aging OFF or FOREVER a teen never gets there. A teen who is too young sees "NOT OLD ENOUGH YET", children "GROWN-UPS ONLY". The rule also covers the want and PUFF PUFF PASS. Household members keep no day count, so they still need to be adults.
  - **CHILLED OUT** for two game hours: a mood boost (M_CHILL) and +1 STYLE, so tricks score more.
  - **The munchies:** hunger drains twice as fast until it wears off.
- **PUFF PUFF PASS:** a new social interaction for two grown-ups when the house has a water pipe. Free will uses it too. If you are in it, you chill out as well.
- **4:20:** at 16:20 the HUD says "IT IS 4:20". The grown-ups in the house drift over to the pipe for the next hour, and PASS is what they pick when they talk.
- **New want:** "PUFF PUFF PASS" (leaf icon) for grown-ups in a house with a pipe.

## Households (up to 14 Sims)
**Pause menu -> HOUSEHOLD** moves in a premade family (original characters: THE GRINDERS, a skater family of three; THE MIDNIGHTS, a pale night-owl family; THE FRESHLYS, a young couple; THE NOVAS, a mother and her teen) or moves everyone out. A household is you plus up to 13 more Sims (`source/house.h`, `HH_MAX`). Only the Sims in view hold a hardware sprite: OBJ VRAM (16 KB in the bitmap modes) and the OBJ palettes make 16 slots, a slot is 24 tiles (768 B, the 32x48 a Sim really fills, drawn as a 32x32 plus a 32x16 sprite) and its own palette, and `hhObjUpdate` hands slots out each frame, nearest the middle of the screen first, and takes them back when a Sim leaves the view, goes to work or school, or a passer-by walks off. So the number of Sims living in the house is limited by EWRAM (about 5.8 KB a member) and the SRAM block, not by sprites; if more than 16 are in view at once the farthest wait. A fresh sprite upload is limited to 5 per vblank, so a view turn shows the old view for a frame or two instead of overrunning vblank. Sims are in OAM in depth order, so the nearer one is drawn over the one behind. Only one Sim plans a path per step, so fourteen cost no more CPU per frame than eight. The RELATIONSHIPS screen scrolls with UP and DOWN when more than seven live there.
- **Create-A-Family:**
  - **In the creator:** the DONE tab's **ADD TO FAMILY** puts a Sim with the look and persona on screen into the household and gives them a name. Change the look and add the next one, up to 10. **FAMILY** lists them: **EDIT** swaps one into the creator, so you become them and the Sim you were takes their place, and **MOVE OUT** removes one.
  - **In play:** the pause menu's **HOUSEHOLD** has **INVITE A NEW SIM** (a made-up Sim) and **MOVE SOMEONE OUT**, and **SELECT on the RELATIONSHIPS screen** invites someone too.
  - New members arrive as family: they already like everyone at home.
- **A living day:**
  - **Work and school.** On weekdays the adults leave for work around 08:30 and the children and teens for school around 07:45. Each walks to the nearest way off the lot (a reachable tile on the map's border, or the spawn point if there is none) and is gone: no sprite, needs still draining. They walk back in at the end of the day (about 15:00 from school, 17:00 to 17:30 from work), hungry and tired, and the HUD says who left or came home.
  - **Night.** From 22:00 to 06:00, bed comes first, and a night in bed lasts until the night is over.
  - **Passers-by.** Two made-up townies (their own hardware sprites, OAM 9 and 10, with new looks every time the life game starts) walk from one way off the map to another in the daytime.
  - **Switching.** SELECT skips Sims who are out. Elders and babies stay home.
- **SELECT** (a tap, not SELECT+START) switches who you control: position, needs, look, persona and sprites trade places, and the camera jumps to the new Sim. Hand-built (block builder) creatures cannot switch yet.
- **Free will**: the Sims you do not control look after themselves. Each kind of furniture advertises a need (fridge FOOD, toilet WC, bed REST, shower CLEAN, sofa COMFY) and wandering about gives FUN. A Sim scores them (how low the need is, squared, tilted by its traits: neat Sims shower sooner, lazy ones sit, playful ones roam), picks one of the two best, finds a path (breadth-first search on the 40x40 tiles, one Sim plans per step), walks there and uses it. **OPTIONS > PLAY > FREE WILL**: OFF / LOW (waits until needs are lower, thinks half as often) / HIGH.
- **Walking animation.** Every Sim has a second, mid-stride frame for each view: legs half a block forward and back, arms swinging the other way. It alternates with the standing frame every 8 frames while the Sim walks (your Sim on foot, members following a path, passers-by), each one a little out of step.
  - Claws and pincers swing with the hand they hang from.
  - It works for both creators: legs are the leg-shaped blocks and arms the arm-shaped ones, whether built from a look or by hand in the classic block builder.
  - Household sprites keep only the part that changes: OBJ tile rows 1..5, 640 bytes per view. Your Sim keeps a full second set (`spr4s`).
- **Hardware sprites**: the other Sims are GBA sprites (OBJ, 32x64, 16 colours each with their own palette), so their moving costs no drawing; the CPU only draws their shadows and talk balloons into the room. Their four views are baked like yours, cut down to 15 colours (closest colours merged, the common ones kept exact), and only the view on show sits in sprite memory (1 KB each, copied in vblank). A window keeps them inside the room view (never over the HUD), menus and other screens hide them. Sprites always sit on top of the picture, so a Sim standing behind a full-height wall is drawn see-through (an x-ray blend) instead of in front of it. You stay drawn by the CPU (furniture in front of you covers you, the action cam can zoom you); SELECT swaps sprites both ways.
- **Social life** (Sims 2 style). A SOCIAL need (HUD bar, a LONELY alert; outgoing Sims get lonely faster). Every pair of Sims has a one-way DAILY and LIFETIME relationship (-100..100): daily changes fast and drifts back to lifetime every game hour, lifetime moves a third as much. Statuses: STRANGER, ACQUAINTANCE, FRIEND (daily 50+), BEST FRIEND (daily and lifetime 70+), DISLIKE, ENEMY (daily -50 or less), and the romance steps CRUSH, IN LOVE, STEADY.
  - **R next to a household Sim** opens the social menu (the furniture you stand at is offered first): TALK, JOKE, COMPLIMENT, HIGH FIVE, HUG, SHOW A TRICK, FLIRT, KISS, GO STEADY, APOLOGIZE, ARGUE, INSULT, SLAP. What is on offer depends on the relationship (a hug needs daily 35, a kiss a crush, going steady being in love), age (romance only teen with teen or adult with adult/elder; no slapping for children) and mood.
  - **Acceptance** = the interaction's base chance + half of how the other feels about you + their matching trait (playful for jokes, nice for compliments and hugs, outgoing for flirts) + their mood; shy Sims are wary of people they hardly know, and a Sim going steady with someone else turns flirts down. Accepted: both like each other more and fill SOCIAL (jokes and tricks also FUN). Rejected: you are embarrassed and like them a little less. Mean ones always land.
  - **Free will socials**: lonely Sims (and idle ones, outgoing ones most) go and see someone: friends, crushes and partners first, strangers to say hello, and you. Grouchy Sims go looking for trouble. What they do follows the relationship: friends joke and hug, crushes flirt and kiss, couples in love ask to go steady, enemies argue and slap. They do it to you too.
  - Balloons over heads show what is said (a word over yours, an icon over theirs), and the note line says what happened ("REX LAUGHED").
  - Wants: TALK TO SOMEONE, MAKE A FRIEND, BEST FRIENDS, FIRST KISS, FALL IN LOVE, GO STEADY, GET A HUG, SHARE A LAUGH. Fears: BEING REJECTED, GETTING SLAPPED, A FIGHT, MAKING AN ENEMY, BEING LONELY.
  - **Pause menu > HOUSEHOLD > RELATIONSHIPS**: how you feel about everyone and how they feel about you, daily and lifetime. A family that moves in already knows each other, and its first two adults are a couple.
- **The thought bubble** only shows when you stand still (nothing flashes over your head while you walk), and by default only for urgent needs (OPTIONS > HUD > THOUGHT BUBBLE: ALL brings the wants back).
- **For now** the aspiration meter, wants, job, cash and skill belong to the household (whoever you control uses them), and the household is saved in SRAM at 5216 (one household, not per room slot).
- RAM: each member's baked sprites are 11 KB (EWRAM), the free will state about 150 bytes a Sim.

**No more Sims on top of each other:**
- A Sim never picks a spot (furniture, a wander target, a spawn point) that another Sim stands on or is walking to.
- An idle Sim that someone walks onto steps aside.
- Household Sims go see-through when tall furniture (a fridge, a shower) or the player stands in front of them, as they already did behind full-height walls.

## RAM budget (work RAM, not saves)
The GBA has 256 KB of EWRAM and 32 KB of IWRAM. Every GitHub build prints the numbers in the job summary (`make size` does the same locally). By hand: `arm-none-eabi-size -A` on the object or ELF: `.sbss` is EWRAM, `.bss` + `.data` + `.iwram` are IWRAM (the stack shares what is left of IWRAM).
| | EWRAM | IWRAM |
|---|---|---|
| before the audio rework | 237,000 B (90%) | 24,436 B |
| after the audio rework | 113,000 B (43%) | 24,812 B |
| with the 8-Sim household | 211,180 B (81%) | 25,452 B |
| household on hardware sprites | 168,348 B (64%) | 25,096 B |
| boot logo + face parts, before the IWRAM diet | 172,812 B (66%) | 26,060 B |
| after the IWRAM diet | 174,980 B (67%) | 20,496 B (12 KB left for the stack) |
| 10-Sim household | 183,548 B (70%) | 20,752 B |
| + routines, passers-by, Spore parts, walk frames | 240,800 B (92%) | 20,964 B |
| 14-Sim household, 24-tile sprites, OBJ slots (`make size`) | 247,352 B (94%) | 22,324 B |
| big users now | household sprite tiles `hhObj` 28 KB + bake buffer 11 KB, screen back buffer `fb` 76.8 KB, creature sprites `spr4` 11 KB, floor tiles `flTab` 8.6 KB, overlay `ovBuf` 5 KB, BFS queue + wall map 4.8 KB (wallpaper textures: ROM only) | mixer buffers, `irqStack` 1 KB, IWRAM code 14 KB |

**IWRAM diet** (5.5 KB freed, the per-pixel hot paths untouched):
- **Cold buffers moved to EWRAM.** These are the save screens' decode and list buffers (`slTmp`, `slI`, `slLn`, `slCopyNm`), the creator's cursor preview and face-sprite grids (`ghost`, `gdec`, `dec`, each read once per voxel), and the want names (`simWTxt`).
- **Taken out of the IWRAM `drawScene`.** The ears, face sprites, body plan and creator room are now ROM functions instead of being inlined into it.
- **Compiled as Thumb.** `drawScene`, `wedgeCube`, `text` and `line` are still in IWRAM but compiled as Thumb (`IWRAM_THUMB`), which is about 2/3 the size of ARM.
- **Kept as ARM IWRAM.** The mixer, `cube`, walls, floors and blits, and the mixer buffers stay as they were.

**Audio driver.** Sound effects used to be decoded whole into a 124 KB buffer (the longest clip is 15 s) and played on their own, pausing the music. Now an effect is one more voice in the interrupt-driven music mixer: it is decoded a few samples at a time straight from the ROM and resampled from 6554 Hz to the mixer's 18157 Hz (`sfxMix`), so it needs no buffer and plays over the game music. When nothing plays, the mixer switches itself off (`audStart` / `audStop`). The title screen used to borrow that buffer for a whole-screen copy of its backdrop; it now keeps only the two areas it repaints (the smoke and PRESS START), about 10 KB, inside `spr4` before any sprite is baked.

**Room for more characters.** One baked character (4 views of 32 x 44 at 16 bits) is 11 KB, so the freed 124 KB holds about ten more at that size, or around twenty at 8 bits per pixel with a palette.

## Save memory: 128 KB flash, 32 KB SRAM as the fallback (`source/save.h`)
The ROM asks for **FLASH1M** (128 KB). At power on `svInit` sends the flash ID command first (mGBA picks the save type from the first access), and a
64 KB answer is asked to switch to bank 1 and back, which turns mGBA's 64 KB flash into 128 KB. A known flash ID means flash; anything else is
treated as **32 KB SRAM**, which works exactly as before. (Asking writes two bytes of an SRAM chip, at 0x2AAA and 0x5555; `svWr` keeps a copy of
them at 4840 and `svInit` puts them back.)
- Flash bytes can only be **programmed** from 0xFF, and only whole 4 KB sectors can be **erased**. So **sector 0** (0..4095) holds only the head of the
  room being played, and `mapSave` rewrites it when the room changed. **Sector 1** (4096..8191, the small blocks below) lives in RAM (`svLow`, 4 KB).
  All the old `SRAM_BASE+offset` code reaches it unchanged, and `svCommit` writes it back when it differs. `svTick`, called from `vsync`, compares 128
  bytes a frame, so a change reaches the chip within half a second even without a commit.
- **Slots** (8192 up) are erased (`slOpen` / `svErase`), then written byte by byte (`svWr`), header last. Two slots share a sector, so erasing one
  first copies its neighbour to the **scratch sector** (the last 4 KB) and back. Deleting a slot only clears bits, so no erase is needed. A save
  spanning several slots never crosses the 64 KB bank line (`slFits`), so read pointers (`svPtr`) stay valid.
- **Slots per chip:** 58 on 128 KB, 26 on 64 KB, 12 on SRAM. **Old saves carry over**: on mGBA a 32 KB SRAM save becomes the first 32 KB of the flash,
  so every block and slot is where the game expects it (tested).
- **Tested in mGBA:**
  - 128 KB detected; save, copy and save-over on two slots sharing a sector (the scratch sector used, the neighbour intact).
  - A slot in bank 1 (slot 58) works.
  - The active slot and the other cached blocks survive a power cycle.
  - An old 32 KB save opens with its slot intact.
  - Every slot header and checksum was checked straight from the `.sav`.
- **Not supported:** Atmel 64 KB flash chips, which use page writes.

## Save memory map (32 KB SRAM), layout 2
| Offset | What |
|---|---|
| 0 | the room being played, "BM3" (4803 bytes; older 14 x 14 saves still load) |
| 4808 | layout marker `LY2` (set once the upgrade below has run) |
| 4864 | settings (16 bytes) |
| 4896 | extended options (`opts.h`) |
| 4992 | active room slot |
| 5008 | life stage and days in it |
| 5024 | persona: aspiration, lifetime want, traits, DNA, unlocked parts |
| 5056 | jukebox song on / off flags (check boxes), unlock bits (5072), play mode (5076) |
| 5136 | the life (`sims.h`) |
| 5200 | 16 spare bytes for SAVE MEMORY TEST |
| 5216 | the household (up to 13 more Sims, `house.h`, format 'H6'; 2048 bytes reserved; 'H5' households load too) |
| 8192 | room slots of 2048 bytes: **twelve** on SRAM, **58** on 128 KB flash (to 126975; the last 4 KB are the scratch sector) |

The full map, with the compile-time checks that keep the blocks from overlapping, is at the top of `source/slots.h`.

**Upgrading a layout 1 save.** Layout 1 had six slots from 20480 and the small blocks in between. The first start of this version copies the small blocks down (`slMigrate`, `slots.h`), moves the active-slot number on by six, writes the marker and only then clears the old blocks, so a power cut at any point loses nothing. The six old slots are never touched: their bytes are now **slots 7 to 12**, with the same names and contents.

**Room format 3.** New saves store the tiles, floors and wallpapers as three separate runs lists (floors and wallpapers change far less often than furniture), about a quarter smaller than the old combined runs on a furnished room. Formats 1 and 2 still load. The default 40 x 40 map takes about 1.4 KB of a slot's 2 KB; a room covered in scattered furniture can still be too big (the game says TOO BIG FOR A SLOT and leaves the slot as it was). The slot screen preview now draws every room format (it used to draw only the oldest).

## Combos and the action cam
Clean tricks (spins, kickflips) and rail grinds now **chain**: each one adds to the chain and the chain multiplier equals the number of tricks. Land the next trick within 2.5 s (grinding keeps it alive) or the chain banks its bonus (points x (tricks - 1)). A bail or a hit loses the chain. The HUD shows `COMBO X5 2500` while it runs.
When a chain banks for more than the **ACTION CAM** threshold (Settings: OFF / over 10000 / over 5000 / over 2000, default 10000) the game holds still while the camera zooms in 1.3x on the skater and swings through all 4 sides of the room, then eases back. SELECT skips it. For reference, 14 kickflips in a row banks 19600.

## Big map, camera and minimap
The play map is now **40 x 40 tiles** (was 14 x 14), about 8x the floor space. The default map has a house (carpet, lino kitchen, pink-tile bathroom), a brick-and-steel factory with hazard lanes, and a rail park with long rails and crate boxes, joined by concrete roads and ringed by a low wall. The middle of the rail park is an open plaza.
- **Camera**: in play the view follows the skater, eased so it stays steady, and stops at the map edges. The action cam still spins round the skater.
- **Speed**: only the tiles on screen are drawn, so the bigger map costs far less than drawing all 1600 tiles. Use SETTINGS (AUTO TUNE) if your device needs it.
- **Map editor**: a dead-zone camera scrolls only when the cursor nears the edge of the screen, and a **minimap** (top right) shows the whole map, the area on screen and the blinking cursor.
- **Saves**: new maps save in a bigger SRAM block (settings moved, now at offset 4864). Older 14 x 14 saves and settings still load; an old room is placed into the plaza of the new map and re-saves in the new format.

## Skate objects and ramps
New skate-park pieces, all in the room editor's ITEM tool (L/R to pick, **Select+A turns a ramp** to face S / E / N / W):
| Item | Height | Notes |
|---|---|---|
| RAIL | 6 px | grind (links up with neighbouring rails) |
| LEDGE | 6 px | concrete box with steel edges, grind it; runs along its neighbours like a rail |
| BENCH | 6 px | slatted seat on legs, grind it |
| KICKER | 0 to 8 px | wedge ramp; the lip is on the side opposite the direction it faces |
| Q PIPE | 0 to 14 px | quarter pipe, steel coping on the lip |
Ramps have a real slope: ride up a kicker or quarter pipe on the board and you are launched off the lip, harder the faster you were going. Walking up one just works. Tuning is at the top of `source/ramps.h` (`F_SLOPE`, `F_LIP_K`, `F_QP_LIFT`, `F_RAMP_TOL`: see **Skating 2** below). Saved maps keep working; to see the new pieces in the default park, reset the map (the default plaza now has two kickers facing each other, two quarter pipes under the wall, a ledge and a bench).

The sprite art is authored in `tools/make_skate_items.py`, which writes `source/skateart.h` (sprites), `source/rampdata.h` (matching physics heights) and a preview sheet `assets/preview/skate_items.png`. Edit the art there and re-run `python3 tools/make_skate_items.py`.

## Skate pack 2 (more objects)
Eight more pieces in the room editor's ITEM tool (the palette bar now scrolls, 25 entries). **Select+A turns the LAUNCH ramp** like the kicker. Tuning: `LAUNCH_H` in `source/rampdata.h`, the heights in `tileH()` in `main.c`.
| Item | Tile | Height | Notes |
|---|---|---|---|
| LAUNCH | `9 : ; <` (S E N W) | 0 to 12 px | taller blue wedge; launches harder than a kicker |
| FUNBOX | `X` | 10 px | solid platform: ollie onto it, land on top |
| BARREL | `O` | 8 px | oil drum, solid (bumping at speed hurts) |
| TRASH CAN | `Y` | 10 px | solid |
| PLANTER | `Z` | 6 px | brick box, **grinds** |
| PICNIC | `K` | 6 px | table top, **grinds** |
| JERSEY | `J` | 6 px | concrete barrier with red/white top, **grinds**, links up with neighbours like the ledge |
| MANUAL PAD | `M` | 3 px | low painted pad, rolls straight on with no jump (the spot for a future manual mechanic) |
The default plaza now has a funbox with two launch ramps in line with the rail above it, barrels, jersey barriers, planters, a picnic table, trash cans and a manual pad (they only go on empty floor). A map you saved earlier keeps its layout: place them yourself or RESET MAP. Art is in `tools/make_skate_items.py` (pack 2 section), preview sheet `assets/preview/skate_items2.png`.

## Mood meters (FUN and HAPPY)
Two new HUD bars under FOOD and WC, plus a face and a mood word (SAD, BORED, OK, HAPPY, STOKED). All the logic is in `source/mood.h`, with every tuning number in the MOOD block at the top.
- **FUN** is fast: tricks, combos, grinds, air time and ramp launches fill it; it drains by itself, and twice as fast after 15 s of nothing fun (that is the BORE in BORE). Cruising on the board only slows the drain.
- **HAPPY** is slow: it drifts toward a target made of comfort (fed, bladder ok) and fun, falls faster than it rises, and takes instant knocks from bails, hurts, accidents and fainting.
- **Effects so far:** SAD cuts top speed by 15%, STOKED adds 6%; trick points are +25% when STOKED and -25% when BORED. The skater announces it when they slip into SAD, BORED or STOKED.
- **Adding a mechanic:** add a name to `MoodEv` and a row to `moodTab`, call `moodEvent(M_X)` where it happens; per-step things go in `moodTick()`; things the mood changes go in the effect functions (`moodTop`, `moodPts`) at the bottom, or read `moodState()`.
Meters are not saved to SRAM yet.

## Health (HP) and fighting
**Glossary: WC** is short for *water closet*, the toilet. The **WC bar** in the HUD is the bladder need: a full bar is good (empty bladder), an empty bar means you are about to have an ACCIDENT. In the code the player's bladder is `lbl` (100 = bursting, so the bar shows `100-lbl`); a household Sim's `need[HN_WC]` is the other way round (100 = empty bladder, like every other need). The over-head bubble says NEED THE TOILET when it is nearly full.

**Health meter.** `lhp` (0..100, `HP_MAX` in main.c) is the life meter, shown as a **2 px bar under the face** in the bottom panel (green, yellow, red). `hurt()` takes `sev` HP for a wall hit and 1.5 x `sev` for a fall or bad landing (a 40+ fall takes it all); at 0 HP you die. OPTIONS > HURT still applies (GENTLE halves it, NO DEATH keeps 1 HP). It heals +1 every 1.5 s while fed and on your feet, +5 for a meal, +40 for a night in bed. Not saved to SRAM. SELECT swaps HP with the household Sim.

**Fighting.** Next to a household Sim press **R**: teens and up get **PUNCH** (when the Sim feels neutral or worse about you). 14 to 26 damage (more from active Sims); the target hits back 20 to 70% of the time. Free-will Sims that dislike someone (daily score under -30) punch too. Nobody dies in a fight: at 0 HP a household Sim is knocked out for 10 s and wakes at 30, you are out for 4 s and wake at 25. Code: `PUNCH` row and `fightHit()` in house.h, `HhSim.hp` (not saved), `fightHurt()` in main.c, the bar in hud.h (`HK_HP`).

**Creator parts in a fight.** What a Sim is made of decides how it fights, for you and for every household Sim (`fkAtk`, `fkTaken`, `fkDodge`, `fkMove` in house.h read the Sim's own look): HITS HARDER with HORNS (+6, the blow is a HEADBUTT; NUBS +2), PINCERS (+6, a PINCH; CLAWS +2), a LONG tail (+3), a heavy build (WEIGHT slider, up to +4) and big hands (HAND SIZE, up to +3). TAKES LESS with SPIKES (-30%, and the one who hits you loses 4 HP), a helmet (-15%), a thick skull (HORNS, -10%) and a heavy build (1% a notch, never below 30%). DODGES with EYE STALKS (20%), WINGS (15%) and a LONG tail (5%). The menu entry reads HEADBUTT or PINCH when you have those parts.

## Creator chiptunes, played live (`tools/chip_synth.py`)
The 12 creator loops used to be 1,519 KB of ADPCM recordings. They are now **152 KB**: the note data that `make_chiptunes.py` voices plus shared
tables, and `chipMix` (main.c) renders them live.
- **What the 152 KB holds:**
  - 256-step wave tables for the two pulses and the triangle, one per harmonic count, so a note has exactly the harmonics below 7.5 kHz (the band
    the recordings were cut to).
  - A band-limited recording of the NES noise for each drum.
  - Two tables for the APU's non-linear mixer.
- **How `chipMix` renders:** a 40 Hz low cut, then the loop's gain. The creator loops are now **23 % quieter** (`VOL = 0.77`). The data is a flags
  byte per 1/120 s step, 4 to 7 KB per loop.
- **Checks:**
  - `chip_synth.py` holds an exact integer twin of `chipMix`. A test build (`-DCS_TEST=n`) renders 100 frames on the GBA, and they match the twin
    byte for byte.
  - Matched by spectrum, the melody and harmony voices sit closer to the approved renders than the old ADPCM did. The drums are noise, so they are
    compared by ear.
- **Cost:** 18 % of a frame while a loop plays, 4.5 % of it the pseudo-stereo that the ADPCM loops paid too. `chipMix` is 1.6 KB of IWRAM.
- **Remake:** `python3 tools/chip_synth.py [preview_dir]`.

## Tree Swaying Action
- **TREE-AGE IN ACTION** (renamed from TREE SWAYING ACTION; the jukebox hashes it by its old name, so checkmarks stay) is the ambient version (`make_tree_eno`, xm2gba.py): a semitone down and Eno-like, all generated from the song's own pad,
  pluck and bass.
  - Swells, wandering 2-4 note phrases that sometimes come back changed, rare bass and bells, chords that drift.
  - About 11 minutes, then a 1.5-minute fade.
  - Every note has a **reverb trail** of quieter, spaced repeats. An allocator gives each note the channel whose tail has died away, using the real
    sample envelopes; only 12 of 1,213 notes take over a tail louder than -30 dB.
- **TREE-AGE IN ACTION (ORIGINAL)**, hidden, is the drum rework. Its breeze pad uses a smooth echo in the calm parts and a gated stutter echo in the
  drops and risers (`TREE_ECHO = 'mix'`).

## Condensed Music (`tools/make_condensed_rework.py`)
- **CONDENSED MUSIC** (Sk9m) reworks The Dipper Man's 58-second, two-channel PixiTracker sketch (`tools/the_dipper_man_condensed_music.xm`) into
  3:10 of 2-step UK garage at 132 BPM.
- **Kept, read straight out of the sketch:** the 3-3-2 riff (Db E . Db E . D), hook A (F Ab Db | C Bb G) answered by the riff, hook B
  (Db . . . . Db F G | Ab G F Eb | C) with its turnaround and C/E - Db/F sting, the drumless F Eb C break, the tapped Eb F G run and the
  ending (a low F with a dying snare roll).
  - The sketch's lead sample sounds a semitone under its written notes, so everything is taken down one: you hear F minor in both.
- **New:** the harmony (Dbmaj7 C7 | Fm, then Dbmaj7 Eb | Fm and Abmaj7 / C7b9), the form, and every sound:
  - drums: 2-step kicks and swung 16ths (every second 16th is one 1/64-bar row late), four on the floor in the last choruses;
  - an organ stab on the riff, Rhodes chords, a garage sub bass;
  - a vowel lead with a dotted-8th echo, a glass pluck, strings, bells, blips and fx.
- **Mix:** levelled against SUNMAN SUNRISE; a hand-made stereo plan (`condensed_pan` in xm2gba.py). 205 KB of samples.
- **Remake:** `python3 tools/make_condensed_rework.py`, then `python3 tools/xm2gba.py`.

## Cocaine Cola (`tools/make_cocaine_cola_rework.py`)
- Committed on Oct 3 with its script and the stem transcription (`tools/cocaine_cola.xm`), but never added to `songs.h`, so it was not in the game.
- **COCAINE COLA** is the rework (`tools/cocaine_cola_ii.xm`, 7:22). **COCAINE COLA (ORIGINAL)**, the transcription, is hidden.
- Levels: GAIN 1.8 (rework) and 3.0 (original). No artist set yet (`source/artists.h`).

## Room builder HUD
- The text at the top and bottom of BUILD ROOM sits on the room shaded to a quarter brightness (`edShadeBand`), so it reads on any floor.

## Neighborhood (`source/neighborhood.h`)
- **The town** is a 24 x 24 grid. Each cell has a terrain (grass, dirt, sand, water, plaza, road) and a decoration (tree, pine, bush, flowers, rock,
  lamp, bench, fountain).
- **Lots:** up to 16, from 4 to 10 cells a side. A cell is 4 x 4 room tiles, so lots run from 16 x 16 to 40 x 40.
  - **Residential**, one of which is your HOME, or **community**: park, skate park, plaza, lounge, or old town (the default map).
- **The live room always belongs to one lot.** Going to another lot stores this one as a HOUSE slot with all its floors, named after the lot. It then
  loads the other lot's slot, or builds that lot's starting layout.
- **The room builder** keeps its cursor inside the lot, and RESET rebuilds the lot's layout.
- **MOVE IN** pays the lot's value (land plus everything built on it) and gets back your old home's value, from the life's cash.
- **Tools** (L / R): LOTS, PAINT, ROADS, DECOR, NEW LOT. SELECT picks the kind, A applies, and holding A paints. B goes back.
- **START** opens the town menu: zoom, season, time of day, rename, help, a new town.
- **Saved** in a TOWN slot (kind 3). The first town is BOREVILLE: your place, four empty lots and five community lots.
- **Hook:** `nbDrawLotModel()` draws each lot's building as an icon. The real house can be drawn there later.
- **Tested in mGBA:** the town draws in both zooms; visiting another lot saved YOUR PLACE as a 2-slot house and wrote the town slot.

## Undo and redo (`source/undo.h`)
- **Keys:** SELECT + B = UNDO, SELECT + START = REDO (in the room builder). The MAP MENU lists UNDO n and REDO n too, and the builder shows `UNDO n  REDO n` at the top right when there is something to step through.
- **A step** = everything between pressing A / B and letting go (`udEnd` runs when both are up, before a menu, before a floor change and when the builder closes). A tile put back exactly as it was is not a step.
- **How:** before a tile changes, `udRec(x, y)` stores its three bytes (item char, floor, wallpaper) packed in a u32 (11 bits position, 4 floor, 8 wallpaper, 8 item). UNDO swaps the stored tiles with the live ones, in reverse order; REDO swaps them again, in order. Only recorded tiles are touched, so a play test in between cannot corrupt the history. Callers: `mapPlace` (BUY / SELL, including the old board / spawn tile it clears), `eApply` through `edSet` (ROOM, WALL, FLOOR, SELL area).
- **Money:** `edPay` adds what it charged to `udCashD`; the step keeps it. UNDO refunds it, REDO charges it. A step that cannot be paid for is refused (`NOT ENOUGH CASH TO UNDO / REDO`). No purse (the builder is free) means nothing to settle.
- **Floors:** a step remembers its floor; UNDO / REDO on another floor goes there first (`flGo`), and refuses if the floor pool cannot hold the change.
- **Limits:** `UD_ACT` 3 steps (you can undo three times), `UD_REC` 1,000 tiles. The oldest steps fall off. One step bigger than `UD_REC` (a 40 x 40 fill) clears the history and shows TOO BIG TO UNDO. Cleared on RESET MAP, after a blueprint loads, and when the builder opens.
- **Memory:** about 4.2 KB EWRAM (`udR` 4,000 B, `udA` 136 B, a few bytes of flags and two 12 B menu labels). No IWRAM. The last measured build had about 6.6 KB of EWRAM free: run `make size` and lower `UD_REC` if it is tight.
- **Tested:** the logic (steps, redo cut-off, cash refunds, refused undo, repeated tiles, the 16-step and 1,000-tile limits, floors) in a host-side C harness. **Not run on the GBA or in an emulator.**

## Community lots: visiting and building
- **The rule:** while the live room is a community lot, nothing may build it except the town view. `nbBarred()` (`neighborhood.h`) is true when the town is loaded, the live lot (`nbT.cur`) is a community lot and `nbEditPass` is not set. The town view's BUILD sets `nbEditPass` around its `mapEditor()` call; nothing else does.
- **What it blocks** (all with the toast COMMUNITY LOT BUILD IN THE TOWN, `edGate()` in `main.c`): the pause menu's BUILD > EDIT MAP, BUILD ROOM in the main menu, the creator's BUILD button and its BUILD ROOM row. Loading a room or a house slot over the lot says NO BUILDING WHILE VISITING (`SLE_VISIT` in `slLoad`; loading a Sim only is still fine, and BLUEPRINTS can still save). The pause panel shows PAUSED VISITING and the BUILD tile reads NO BUILDING WHILE VISITING.
- **Staying on a community lot:** after VISIT the live lot stays the community lot until you play another one (as before), so BUILD ROOM in the main menu keeps saying no until you PLAY your home from the neighborhood. A later version could send you home when the visit ends.
- **MAKE COMMUNITY / MAKE RESIDENTIAL** (lot menu): any lot that is not your HOME and has no household. Making one a community lot asks for the kind (park, skate park, plaza, lounge, old town). An empty live lot gets the starting layout of its new kind; a lot with something built keeps it. Saved with the town.
- **Not done:** per-lot opening hours, community lots with their own rules, an automatic walk home. **Untested on hardware.**

## Choose a neighborhood (the screen before the town)
- **The screen:** main menu NEIGHBORHOOD opens a chooser with a panel of town thumbnails. Each thumbnail is an aerial view drawn from the town's save.
  The picked town is drawn darkened behind the panel.
  - A plays the town, LEFT / RIGHT choose, SELECT makes a new town, START renames or deletes one.
- **Every town is its own TOWN slot.** One of them is yours (`pad[0]`): the live room is a lot there. Picking another town first stores your lot
  there as a house slot, then opens the new town on its last lot (or its home lot).
- **The first visit** makes three towns: BOREVILLE (where the room you already had becomes YOUR PLACE), MESA FLATS (desert) and PINE COVE (lakeside).
  On a 32 KB SRAM chip it makes BOREVILLE only.
  - SELECT makes a new town from a style: suburb, desert, lakeside, or empty land to build up yourself.
- **Delete** removes a town and its house slots. It is refused for the town you live in.
- **Test build:** `-DSV_FORCE_SRAM` makes the game use plain 32 KB SRAM, to test the fallback in an emulator.

## DeadSet 3Thousand VYBE (item `Q`)
- **What it is:** a parody VR headset shown on a display bust. The sprite is hand-traced pixel art, not boxes (`dsArt` in `itembake.h`): a bearded
  mannequin with the headset strapped over its eyes, a blue light and a green shirt. A mirrored copy covers the other facing.
- **Price:** **5000**. Placing one in the room builder takes it from the life's cash (free before any life is saved); removing it sells it back.
  It also counts 5000 toward a lot's value in the neighborhood.
- **In play:** stand next to it and press **R** to JACK IN. You are frozen in VR for a few seconds, with a big FUN boost.
- **Room score:** it counts as its own kind of item for the ROOM need.
- **Where to find one:** the default house has one in the chill corner.
- **Fix that came with it:** item sprites are set up at power on (`itemSpanInit`). The room builder showed no furniture until you had played once.

## Music data format (compact, lossless)
`python3 tools/xm2gba.py` writes two files: `source/musicdata.h` (about 80 KB of text: per song the order list, pattern lengths, voice table, pitch anchors and the XmSong struct, plus the `.incbin` lines) and `source/music/xmdata.bin` (every song's note events and every sample byte). Note events are a byte stream: runs of empty rows cost one byte, a row with notes is a count byte plus 3 bytes per note (voice index into a per-song table of channel / instrument / pan bus, note, volume). Each instrument stores one 32-bit pitch anchor instead of 96 playback steps; `xmStep()` in `main.c` rebuilds every step with integer maths and the converter checks that it equals the old table exactly (and keeps a fix-up list for the rare note that would differ; none do today). The samples are stored as they always were. This cut the ROM by about 500 KB and `musicdata.h` from 7.4 MB to 80 KB **with identical audio**: the old and new ROMs were run in an emulator and every mixed audio buffer of all 23 songs, one pass plus the loop point, hashed to the same values.

## Title music
The title screen plays "The Dipper Man" (tools/the_dipper_man.xm). `python3 tools/xm2gba.py` converts the XM (and every other `SONG_XM` song listed in `source/songs.h`) to `source/musicdata.h`: note events per pattern (with per-note volume) plus the instrument samples that are actually used (8-bit, band-limited, down-sampled to the lowest rate that keeps them clean; the title song is about 70 KB in the ROM). A 10-voice mixer with linear interpolation plays it through Direct Sound B at 18157 Hz (exactly 304 samples per frame). The 7.7 s intro plays once, then the song loops from order 4; voices are never cut at the jump, so the last notes ring into the first ones. Music stops when you press START.

**Sunman Sunrise**: `tools/make_sunman_rework.py` builds `tools/sunman_sunrise.xm`, a sunrise nu-disco rework of "The Dipper Man - Sunman" (the original is kept as `tools/the_dipper_man_sunman.xm`). The hook (both voices, note for note, an octave lower), its rhythm, the walking bass and the counter-line are the original's; the harmony (D/F# Gmaj7 Bbmaj7/A C | D C Bbmaj7#11 Gmaj7), the arrangement (bell intro, four-on-the-floor groove with pumping pads, arp, breakdown, last chorus a whole tone up) and every sound are new. 116 BPM, 3:04, 12 channels. Re-run the script, then `python3 tools/xm2gba.py`.

**An Ode to the Spanish Flexicode**: `tools/make_flexicode_rework.py` builds `tools/spanish_flexicode.xm`, a soft, wide rework of "The Dipper Man - An Ode to Mexicode" (the original is kept as `tools/the_dipper_man_ode_to_mexicode.xm`). It keeps the nylon stab figure, the F Dorian progression and its Db bridge, the bass riff, the melody, both counter-lines and the ending on F major from the original. New: a 12/8 bembe groove, a breathy flute with a ping-pong echo on its own channel, pads that breathe on every dotted beat, marimba, vibes and glass bells. It uses all 16 mixer voices, each one hand-panned (`flexicode_pan` in xm2gba.py). 112 BPM, 2:27.

**Gottcho Barracho (rework)**: `tools/make_barracho_rework.py` builds `tools/gottcho_barracho_ii.xm`, the sister song of the Flexicode rework. It reads the bass line, the lead line and the piano harmony straight out of the original `tools/gottcho_barracho.xm` bar by bar, so the tune, the B-major riff and the changes are the original's, and plays them with the Flexicode palette: nylon, flute with a ping-pong echo, marimba, vibes, glass bells and breathing pads. Its bell call (B D# F# A C#) sits a tritone from Flexicode's (F Ab C Eb G). A soft 4/4 groove at 32nd-note resolution adds hat ratchets, flams and ghost notes, across all 16 voices hand-panned. 80 BPM, 3:04. The original transcription is still in the game as the secret song **GOTTCHO BARRACHO (ORIGINAL)**, which the title-screen code (UP UP DOWN DOWN LEFT LEFT RIGHT B A START) reveals in the jukebox.

**Mi Cora Zone**: `tools/mi_cora_zone.xm`, a rework of "The Dipper Man - Mi Cora Zone", built from the original's own samples. It runs intro, drop, hook, breakdown, second drop, half-time bridge, a final section lifted 2 semitones, and outro. 133 BPM, 2:50. The generator is not in the repo.

**Emergency On The Dance Floor (hi-tech)**: `tools/make_emergency_rework.py` builds `tools/emergency_hitech.xm`. It reads the bass riff and lead line straight from the original at the original 181 BPM. The sounds are all new: an FM growl bass over a sine sub, a supersaw pluck lead with an octave shadow and a ping-pong echo, glassy FM arps, digital stabs, a vowel pad, a ring-modulated hat, glitch ticks, data blips, zaps, lasers and risers. It runs at 32nd-note resolution for ratchets and stutters, uses all 16 voices hand-panned (`hitech_pan`), and lasts 1:28. The earlier rework is now the secret song **EMERGENCY (ORIGINAL)**, which shows up after the title-screen code.

**Excuses (house)**: `tools/make_excuses_rework.py` builds `tools/excuses_house.xm` from "The Dipper Man - Excuses", an expansive house / ambient track. It runs 6:47 at 124 BPM.
- **Kept from the original:** the F, Dm, Bb and C chord pairs, the climbing bass and the melody.
- **New:**
  - Deep house drums with offbeat open hats, a rolling bass and organ stabs.
  - Pads that open from dark to bright over the song (three baked pad colours).
  - A chiptune sine lead (a 4-bit stepped sine) and a glass-bell lead with ping-pong echoes.
  - FM arps, an air texture, risers, swells and two long ambient breakdowns.
- **Technical:** 32nd-note rows, all 16 voices (`excuses_pan`).

**Whistler Man (shuffle)**: `tools/make_whistler_rework.py` builds `tools/whistler_shuffle.xm` from "The Dipper Man - Whistler Man", a steely jazz-rock take. It runs 5:37 at 100 BPM.
- **Kept from the original:** the bass walk, horn dyads, arp, whistled tune and trill lick, with their straight 16ths swung into triplets.
- **The groove is the Purdie shuffle:** hats on the first and third triplet of each beat, the snare on 3 in half time, ghost notes on the middle triplets, kick on 1 plus pickups, and triplet fills.
- **Harmony and band:** Gm9 | C9 | Fadd9 | D9 on Rhodes, plus clav, a swelling horn section, a breathy whistle with an echo or a harmony a third under it, jazz-guitar licks, and a bridge of D9 hits.
- **Technical:** all 16 voices, panned like a live band (`whistler_pan`).
- **Secret:** the first version is still in the game as **WHISTLER MAN (ORIGINAL)** (`tools/whistler_shuffle_old.xm`), shown in the jukebox after the title-screen code.
- **Smoother take:** the bridge's band hits now follow the bass walk (Gm9, C9, Fadd9, D9) instead of hitting D over it, and the tune after the bridge stays in its own octave (an octave up it went shrill). The whistle, horns and hats are rounder and darker. The first version is still the secret **WHISTLER MAN (ORIGINAL)**.

**Worthless Clouds**: rebuilt at load time by `make_clouds` in `tools/xm2gba.py` from `tools/worthless_clouds.xm`. It is a swung funk / house arrangement at 115 BPM over all 16 voices (`clouds_pan`) and runs 11:24.
- **Second act:** after the original arrangement comes a build into a FINALE, where the lead is doubled an octave up on a free voice.
- **Expanded ending:** the run-in plays first. The outro riff follows four times, stepping down from house to funk to groove to hats only. Then come a soft afterglow, the original coda, and a last hit that rings out.

**The Cynical Syndication (drum & bass)**: `tools/make_cynicaller_rework.py` builds `tools/cynicaller_dnb.xm` from "The Dipper Man - Cynicaller Madness" (`tools/cynicaller_madness.xm`), a liquid / tech drum & bass track. It runs 4:06 at 172.5 BPM.
- **From the original:** the Bm / F#m / Am / Em changes, the B F# A E bass walk, the lead, the falling counter-line and the echoing E of the outro.
- **New:** a two-step break with flams, ghosts a 64th late and 64th hat ratchets; a reese bass over a sine sub; 32nd-note arps with 64th flurries; and snare rolls that speed up to 64ths.
- **Arrangement:** two drops, a breakdown, a third drop with the lead an octave up in thirds, a glitch section that stutters the lead, and a final drop.
- **Technical:** it uses 64th-note rows (speed 1, XM BPM 115, 16 rows a beat), all 16 voices (`cynic_pan`) and 88 KB of samples.

**Hot Damn (90s rave / IDM)**: `tools/make_hotdamn_rework.py` reads the Caustic project `tools/hotdamn_v050.caustic` directly and builds `tools/hotdamn_rave.xm`. The reader parses the SPAT pattern chunks and the SEQN song sequence. The track runs 3:48 at 135 BPM.
- **From the original:** the organ's F# minor riff with its 64th-note chromatic runs, its long and doubled takes, and its chord fall; the modular lead; and its octave pumps (B C# | D E | A B).
- **Prodigy:** an Amen-style break over a four-to-the-floor kick, and the riff as a 303 acid line (closed, long and accented samples, picked per note). It also has a hoover and organ stabs.
- **Moby:** a piano / strings / "ahh" breakdown on the pumps.
- **Aphex Twin:** a drill'n'bass section where every beat of the break is cut up (pitched snare ratchets, kick 32nds, 64th hat rolls, gaps, reverse swells), with the lead's licks stuttered on a bell.
- **Technical:** it uses 64th-note rows (speed 1, XM BPM 90) and all 16 voices (`hotdamn_pan`).
- **Second take:** less busy and more syncopated, ending in a long fade as the band plays off one by one (the drums and acid first, then the bass and lead, the strings and piano last). The first take is still in the game as the secret **HOT DAMN (ORIGINAL)**. The break is a sparse two-step with the kicks off the beat and hats only on the offbeats. The organ stabs land on the a of 1 and the and of 3, and the acid line keeps its 64th runs for the ends of phrases. The IDM licks play every other beat, and a soft string bed under the drops keeps the space wide.

**Aim and Shoot**: `tools/make_aimandshoot_rework.py` reads the Caustic sketch `tools/aimandshoot_v11.caustic` (81 BPM, 53 seconds) and builds `tools/aim_and_shoot.xm`, a complete 2:52 piece.
- **From the sketch:** the pulsing ostinato (moved up a semitone to sit on the FM part's C#), the FM tune, its descending progression (C# B A G# | F# G# A B | E B E A D G#), its second line and its beatbox pattern.
- **The colour:** Damascus, kept understated. The C# Hijaz mode is already in the sketch, so it is left to speak. A small takht plays it: oud, qanun, ney and a string section in unison and octaves. The oud and qanun ornament the tune a 64th ahead (heterophony), with tremolo on the long notes.
- **The groove:** a modern half-time beat, with a quiet maqsum on the darbuka underneath. The ending resolves to C# major.
- **Technical:** 64th-note rows at 81 BPM (speed 2, XM BPM 108) and all 16 voices (`aim_pan`).

**The Magic Act**: `tools/make_magicact_rework.py` reworks "The Dipper Man - The Magic Act" (`tools/the_dipper_man_the_magic_act.xm`: F minor, 125 BPM, 2:31) into `tools/magic_act.xm`, a 6:47 suite credited to Singhs.
- **From the original:** the arpeggio F G Ab C F C Ab G (the "Wheel"), the hook (Ab Ab G G F | Eb Eb D D C | Db Db Eb Eb F | Eb Eb F F G | E E F G), the stab rhythm, the bridge's two voices in thirds (Fm Cm Bb Eb), the four-on-the-floor drive and the lone F at the end.
- **How it travels:** the Wheel is always degrees 1-2-3-5 of the scale it sits in, and the hook is stored as scale degrees, so both change colour with the mode: F Nahawand, C Hijaz (E E Db Db C ...), Db Lydian, A Hijaz, G Nahawand, and at the very end F major.
- **The form (Brian Wilson-style modules, nothing played the same way twice):** Curtain (a free-time ney taqsim over a tanpura; the Wheel speeds up until it becomes the tempo) | Wheel I and II (the original A section, then everything moved) | Ladder (the bridge thirds climbing Eb, F, Ab) | Bazaar (7/8: the Wheel without its last note is one bar) | Duet (oud and ney; the ney's last Db becomes the next key) | Floating (12/8 Db Lydian: the hook at half speed on an ondes-like voice, the Wheel 8-against-12 on a metallophone) | Sleight of Hand (fast A Hijaz on pizzicato, a trill, a bar of silence, a gong for the reveal) | Voices (a cappella in seven parts) | Return (F minor, then lifted to G) | Procession (9/8: the Wheel plus its tonic is one bar) | Climb (the thirds with the band, Bb then C) | Reveal (C7(b9) to F major, the hook in major, a sung tag, a lone F).
- **The colour:** the Singhs takht (oud, qanun, ney, duduk, strings, frame drum, a quiet darbuka, riq) with an otherworldly layer (choir, glass bowl, an ondes-like sine, gong, tanpura, metallophone, crystal), and no music-box twinkle.
- **Technical:** 0.04 s rows (speed 2, XM BPM 125), with a pulse of 8, 12, 16 or 24 rows for the metric changes; all 16 voices (`magic_pan`); 29 instruments, of which the drums and bass are Aim and Shoot's own samples (stored once in ROM). Every build checks that each pitched note belongs to its bar's scale or chord. Re-running the script gives a byte-identical file.

**Nursery Time**: `tools/make_nursery_rework.py` builds `tools/nursery_time.xm` (a Singhs track, about 6 minutes, 16 channels, all synthesised): the original music-box ditty is a chalkboard techno-diddy that turns into hard rock, thrash, nu-groove, a Hijaz break, a solo, an anthem and false endings, all from the original tune. Listed in `source/songs.h`; `python3 tools/xm2gba.py` bakes it.

**Meltdown in Mars (90s house mix)**: `tools/make_meltdown_house.py` builds `tools/meltdown_in_mars_house.xm` (126 BPM, about 6 minutes, 10 channels, all sounds synthesised), it is listed in `source/songs.h`, and `python3 tools/xm2gba.py` bakes it into `source/musicdata.h`. `python3 tools/preview_xm.py meltdown_in_mars_house tools/meltdown_in_mars_house.xm out.wav` renders it the way the GBA mixer will play it.

## Extended font
The game font (`assets/font/bore_font.png`, built into `source/fontdata.h` by `tools/make_font.py`) holds A-Z, 0-9, the ASCII punctuation (`! + - . , : ; ' ? / ( ) = > % & @ # * " _ ~ $ < [ ] ^ { } | \``  and backslash) and a-z, and now also, in all three sizes:
- **Latin-1 and Latin Extended-A letters with their marks, capitals and lowercase**: acute, grave, circumflex, diaeresis, tilde, ring, caron, breve, dot, double acute, macron, ogonek, cedilla and comma below, plus the apostrophe of d', l', t'. That covers French, Spanish, Portuguese, German, the Nordic languages, Polish, Czech, Slovak, Hungarian, Romanian, Turkish, Croatian and the Baltic ones (`Å Ç É Ñ Ö Ü ą ć ę ł ń ś ź ż č ď ě ň ř š ť ů ž ő ű ğ ı İ ș ț` ...).
- `ß æ Æ œ Œ ø Ø ł Ł đ Đ ¿ ¡ « » ‹ › ° ± × ÷ £ € ¥ ¢ § • … – —`.
- Anything else with a mark (for example `Ĉ` or `Ŭ`) falls back to its plain letter, curly quotes to `'` and `"`; characters with no look-alike leave a gap.

Strings in C may hold the characters directly (UTF-8): `text()` decodes them, and `tw()` measures them. A capital with a mark has its accent in extra rows above the capitals (`FTOP_s/m/l`, 2 / 4 / 8 rows): `text(x,y,...)` still means "the top of the capitals is at y", so nothing else on screen moved; glyphs with no ink up there skip those rows, so plain text costs what it always did. An accent on a capital at the very top of the screen is simply clipped.

To change or add glyphs: edit the mark shapes, the glyph lists (`MARKED`, `LIGS`, `SMALL`) in `tools/font_ext.py`, run `python3 tools/make_font.py --extend` (it rebuilds every non-ASCII glyph from the plain ones, so the original glyphs are never touched) and commit `assets/font/` and `source/fontdata.h`. The `{code point, letter}` fallback table is generated from Unicode.

## Jukebox
The **MUSIC PLAYER** (main menu -> JUKEBOX) is one screen: a title bar (how many songs are checked, volume), a **NOW PLAYING card** (state, play mode, song, artist, elapsed / total time, progress bar, equalizer) and one song list. Each row shows a **check box**, the song name, its artist and its **length** (m:ss). **Only checked songs are ever picked at random**: when the jukebox opens, in the main menus (MENU MUSIC), for GAME MUSIC, and in SHUFFLE mode when a song ends. With nothing checked every song counts.

**Opening the jukebox plays ONE random checked song** (never the one picked last) and puts the cursor on it. A name too long for its column is cut with `..` and scrolls on the cursor row. Volume is the MUSIC VOLUME option (LEFT / RIGHT change it here too).
| Key | Action |
|---|---|
| Up / Down | move the cursor (hold to scroll a long list) |
| A | play the song under the cursor; A on the song that is playing stops it |
| L / R | previous song (the ones played before, else the one above) / next song (by the mode) |
| Select | check / uncheck the song (the check box) |
| Start | play mode: **SHUFFLE** (random checked song) -> **IN ORDER** (next checked song down the list) -> **REPEAT** (same song) |
| Left / Right | music volume: quieter / louder |
| B | back to the menu |

The play mode is saved in SRAM at 5076 (`'M'`, mode, mode xor 0x5A, inside the 80-byte jukebox block). **Song lengths** are worked out from the song data, never stored: a tracker song is the rows of its whole order list x samples per row, a streamed song is its sample count (x 3/2 when stored at 2/3 rate), all at 18157 Hz, rounded to the nearest second (`jbSecs()` in main.c). The elapsed time uses the same maths on the main deck's position.

**Menu music.** Whenever a main menu is open one random checked song plays (OPTIONS > AUDIO > MENU MUSIC, on by default). It carries on through the quiet screens (OPTIONS, ROOM SLOTS, HOW TO PLAY) and stops when PLAY, CREATE A BORE, BUILD ROOM or the jukebox opens; back at the menu a NEW random song starts. When a song ends, another random one follows.

**Locked songs (`source/unlocks.h`).** `UNLOCK("SONG NAME",bit)` keeps a song out of the jukebox, the menu music and the game music until its bit is set. The bits live in SRAM at 5072 (`'U' 'L'`, the bits, the bits xor 0x5A, inside the 80-byte jukebox block, so an old save just reads as all locked) and are set by `jbUnlock(bit)`, which rebuilds the list at once. WORTHLESS CLOUDS (`UL_CLOUDS`, defined in `sims.h`) unlocks when `simLtwCheck()` sees the lifetime want met: the HUD shows LIFETIME WANT MET, then SONG UNLOCKED. A life saved with its want already met unlocks it on the next check. ERASE EVERYTHING locks it again; the title-screen code shows it.

The check boxes are saved in SRAM (offset 5056, 14 bytes): one bit per entry of `songs[]`, plus a hash of the song names. **Songs added at the end of `songs.h` come in checked**; the saved boxes are reset (everything checked) only if the songs in front of them were reordered, renamed or removed. The jukebox holds up to 64 songs (secret ones included) and scrolls. The artist of a song lives in `source/artists.h` (`ARTIST("SONG NAME","Artist")`, the name as written in `songs.h`); a song with no line there shows no artist. Titles and artists may hold punctuation and real UTF-8 letters (see **Extended font** below).

**Adding a tracker song (.xm):** copy it into `tools/`, add `SONG_XM(my_id,"MY SONG","tools/my_song.xm")` to `source/songs.h`, then run `python3 tools/xm2gba.py` (needs numpy + scipy) and commit the new `source/musicdata.h` **and `source/music/xmdata.bin`** (the note events and samples of every song, pulled into the ROM with `.incbin`). A tracker song costs about 30 to 250 KB of ROM, mostly its samples. The player handles up to 10 channels, 32 instruments, any pattern length, notes and the volume column; it ignores effects, panning, envelopes and note-off (the script warns if a song uses them). Speed/BPM must stay fixed in the song. `GAIN` in `tools/xm2gba.py` sets a song's loudness.

**Adding streamed songs:** `python3 tools/encode_song.py "my song.mp3"` (needs ffmpeg + numpy). It writes `source/music/<id>.adp` and adds a `SONG_ADP(...)` line to `source/songs.h`. Song spec: 4-bit IMA-ADPCM, mono, 18157 Hz, about 9 KB per second, up to 64 songs. Song titles use capitals, digits and spaces (the font has no punctuation). The three `PLACEHOLDER` songs and the tracker songs (`SONG_XM`) are there so shuffle can be heard from day one: delete the placeholder lines in `songs.h` and the files in `source/music/` when you add real songs.


## Creature creator (rebuilt)
The creature screen is now a character-creator: a live preview in a little house room (the game's own wallpaper and floor) on the left, a card of numbered tabs on the right.
| Key | Action |
|---|---|
| L / R | change tab (1 BODY, 2 FACE, 3 HAIR, 4 CLOTHES, 5 PARTS, 6 ASPIRE, tick = DONE) |
| Up / Down | pick a row |
| Left / Right (or A) | change it: named options (shape, eyes, mouth, ears, hair style) or 8 colour swatches (skin, hair, top, bottom) |
| Select | turn the creature (compass bottom left) |
| Start | jump to DONE (GO LIVE LIFE, EDIT MAP, MAIN MENU) |
| B | back to the main menu |

The old BUILD tab (block builder) is gone; the classic block screen is still behind the Konami code (START+SELECT in the creator). Changing shape, ears, hair style or a part after hand-building asks before replacing your blocks.

**More looks** (all built from blocks, like the rest of the creature):
- **HAIR tab**: STYLE (CROP, BOWL, LONG, BALD, SPIKY, AFRO, FLAT TOP, SIDE TAIL, BUN; babies only CROP and BALD), COLOUR, **BEARD** (NONE, BEARD, LONG BEARD: adults and elders pick it in the dice, the mouth sits on the beard), **HAT** (NONE, CAP, BEANIE, BAND, FEZ, HELMET) and **HAT COLOUR** (as the top, as the bottom, white, black, red, gold).
- **CLOTHES tab**: TOP and BOTTOM colours, **TOP STYLE** (TEE, LONG SLEEVE, TANK, HOODIE with a hood behind the head, **BARE**), **BOTTOM STYLE** (PANTS, SHORTS, SKIRT, **BARE**) and **SHOES** (as the bottom, white, black, red, gold, as the top).
- Hats and the new hairdos add STYLE; a helmet adds STAMINA.
- **DONE tab > RANDOMIZE** (the Create-A-Bore dice): a whole new look, star sign and aspiration, only from what this life stage and your unlocked parts allow. Press it again for another.
- **More face parts and real sliders** (person save format 6, household save H4; older saves still load):
  - **FACE tab** (it scrolls) has 9 eye styles and 9 mouths, plus EYE COLOUR, BROWS, GLASSES, NOSE and CHEEKS (blush, freckles, whiskers, scar).
  - **Face sliders:** EYE SIZE, EYE SPACING, EYE HEIGHT, MOUTH WIDTH and MOUTH HEIGHT move and scale the face art on the block.
  - **Body sliders:** HEIGHT draws the legs longer or shorter, and WEIGHT makes every block below the head wider or slimmer, pushing the arms out to match. The in-game sprite eases these off a step at a time if the creature would not fit its sprite box.
  - **Ears** sit on the sides of the head in the same iso perspective as the blocks. The far ear only peeks out.
  - **Fixes:** TALL no longer pushes the eyes up onto the hair (a normal head keeps a free layer above it, and TALL now draws longer legs instead of adding a block). ATHLETIC arms hang under the front of the wide chest instead of sticking out sideways.
- Saved as person format 5 (older slots still load; the new looks start at their first option), households as 'H3' (an 'H2' household still loads).

**Creator overhaul** (person save format 8, household save H7; older saves still load):
- **Every slider notch counts:** each step moves or grows the art by at least a pixel. Before, EYE SIZE, EYE SPACING and MOUTH WIDTH needed two steps to change anything, and the FLAT mouth vanished at normal size.
- **New sliders:**
  - BODY: TORSO (longer or shorter torso), ARMS (in or out) and STANCE (feet apart or together).
  - FACE: EYE SHADE, BROW HEIGHT and NOSE HEIGHT.
  - HAIR: HAIR TONE.
  - CLOTHES: TOP TONE and BOTTOM TONE.
  - BUTT, BUTT HEIGHT and BUTT WIDTH: teens, adults and elders only; the rows are not offered to babies or children.
- **The seat:** BUTT draws two shaded, rounded cheeks on the back of the hips, with a cleft and a crease, from nearly flat to full. **They take the colour of the block they sit on**: the bottom colour in pants, shorts or a skirt, skin when the legs are bare (or a paint colour if that block is painted).
- **BARE (nudity), adults and elders only:** BARE as TOP STYLE turns the top colour to skin, BARE as BOTTOM STYLE turns the legs and hips to skin (shoes stay on if chosen); both together is an unclothed figure, a plain skin-coloured voxel body with no anatomy, and the seat is skin too. It is never offered to a BABY, CHILD or TEEN (`lkAllowed`), `fixLook()` puts clothes back when the stage goes below ADULT, and `buildLook()` ignores BARE below ADULT whatever a save or a household member's look says. The dice (RANDOMIZE) and the made-up passers-by never pick it.
- **Seventeen body types:**
  - AVERAGE, BROAD, BIG HEAD, STUBBY, SLIM, ATHLETIC and TALL were already there.
  - New: CHUBBY (soft belly), PEAR (wide hips), LANKY (long and thin, longer arms), STOCKY (short and wide), HUNCHED (head forward, a hump), POTBELLY, MUSCLE (heavy arms), PETITE, BARREL (deep chest) and DIGITIGRADE (animal legs with paws).
  - Every age gets a real choice: babies have nine bodies to pick from.
- **Furry parts (PARTS tab):**
  - ANIMAL EARS: CAT, FOX, BUNNY, BEAR, in the fur (hair) colour.
  - MUZZLE: SNOUT, MUZZLE, BEAK. The mouth moves onto its front.
  - FUR TAIL: FOX, CAT, BUNNY.
  - New PATTERNs: SOCKS (paws and hands) and MASK (a bandit band across the eyes).
  - NOSE gains ANIMAL, and CHEEKS has WHISKERS.
- **Beards and claws:**
  - Beards grow flush on the jaw (a LONG BEARD also covers the top of the chest) instead of a block sticking out of the face.
  - CLAWS are talons pointing forward out of the hand.
  - Claws and pincers follow the arm when it is drawn in against the torso and when it swings.
- **Ten-slot meters:** the ability chart is now 0 to 10 per ability, like a Sims skill bar. The body sliders add the odd points. The personality traits use the same bigger 10-slot meter.
- **Names:** DONE > FIRST NAME and LAST NAME open an on-screen keyboard with capitals, lowercase, digits and symbols (`. - ' ! ? & @ # * " _ ~ $ : ; , + / ( ) = % < [ ] ^`), up to 11 characters each.
  - The font gained lowercase letters and these symbols: `tools/make_font.py --add` adds glyphs without touching the existing ones.
  - Premade families take their surname (THE MIDNIGHTS → MIDNIGHT), and new family members take yours.

### Tab 5: PARTS (Spore style)
Like the Spore creature editor, the body decides what the creature can do. Parts are built as blocks on the model:
| Part | Options | Power |
|---|---|---|
| TAIL | NONE, STUB, LONG (furry, hair colour) | LONG = **BALANCE**: spins land clean further off straight |
| HORNS | NONE, NUBS, HORNS (ivory, out of the sides of the head) | HORNS = **CHARGE**: skating into a wall does not hurt |
| BACK | NONE, SPIKES, WINGS | SPIKES = **ARMOUR** (falls and bails hurt 30% less), WINGS = **GLIDE** (hold R in the air to float down) |
| HANDS | NONE, CLAWS (ivory talons), PINCERS (red claws) | both add GRIP; PINCERS = **CLAMP**: grinds score 2 more points every tick |
| ANTENNAE | NONE, FEELERS (a bead on each, in the paint colour), EYE STALKS | FEELERS add STYLE; EYE STALKS = **SENSE**: every DNA reward is a quarter bigger |
| PATTERN + PAINT | NONE, STRIPES, SPOTS, BELLY, TIGER, in hair, red, gold, white, black or bottom colour | body paint over the skin and shirt (never the face); any pattern adds STYLE |

The PARTS tab scrolls: three rows show above the ability chart. Saved as person format 7 and household H5; older saves still load.

Under the rows is the **ability chart**: SPEED, JUMP, GRIP, STYLE, STAMINA, 0 to 5 each (2 is normal). Shape, face, hair and parts move them (TALL is fast, BROAD tough, BIG HEAD stylish, bald is quick, wings help jumps but drag, a tail helps grip...). In play: SPEED +-5% top speed per point, JUMP +-6% ollie and hop, GRIP more grind points and faster rails, STYLE +-6% trick points, STAMINA -8% need drain per point. All of it is in `abOf()` / `abPow()` in `main.c`.

**DNA.** Big parts (LONG tail 60, HORNS 60, SPIKES 40, WINGS 120, CLAWS 30, PINCERS 90, EYE STALKS 70) are locked until bought with DNA. You can still look at a locked part (red, with a padlock): A buys it, and it comes off again when you leave the creator if you did not. DNA is earned by living: a met want pays its points, a skill level 15, a promotion 25, a birthday 50, the lifetime want 200. The Konami code makes every part free.

### Tab 6: ASPIRE (Sims 2 Create-A-Sim)
- **ASPIRATION**: FORTUNE, KNOWLEDGE, POPULARITY, PLEASURE or HOME. Babies and children always aspire to **GROW UP**; the one you pick starts when the creature becomes a teen (the row says TEEN).
- **LIFETIME**: one of two lifetime wants for that aspiration (BE A LEGEND / HAVE 3000 CASH, MAX SKATE SKILL / LAND 500 TRICKS, 20000 COMBO / GO PRO, MEET 100 WANTS / STOKED 20 MIN, 30 GOOD NIGHTS / PERFECT HOME).
- **SIGN** and **TRAITS**: NEAT, OUTGOING, ACTIVE, PLAYFUL, NICE share 25 points (0 to 10 each). A sign deals out its set of points; moving a trait shows the sign that fits best. Traits tilt which wants and fears roll and change the life: neat creatures stay clean longer, active ones need the sofa less (lazy ones sink into it), playful ones get bored faster, outgoing ones get a thrill from banked combos and shy ones are embarrassed by bails, grouchy ones (NICE 3 or less) take a fear coming true twice as hard.

## Life sim layer (Sims 2, handheld edition)
The life part of the game has a Sims 2 style loop on top of the skating. All the logic is in `source/sims.h` (art in `source/simart.h`, preview in `assets/preview/sims_furniture.png`); every tuning number is in the TUNING block at the top of `sims.h`. Everything except other people (social needs, relationships) is in.

**Furniture** (room editor, ITEM tool, 3 slots at the end of the list so old saves still load): **BED** (S), **SHOWER** (H), **SOFA** (C). They face away from the wall like the fridge. Stand next to one and press **R**; **A, B or R** gets you up early. The default house now has a shower in the bathroom, and a bed and sofa in the lounge. (A map you saved earlier keeps its old layout: place them yourself, or RESET MAP.)

**Needs.** FOOD and WC were already there. REST, CLEAN, COMFY and ROOM join them in the right-hand column. They drain on their own (REST empties in about 4 minutes awake, faster at night). Bed refills REST (~10 s), shower CLEAN (~4 s), sofa COMFY (~6 s). **ROOM** is the look of the place you stand in: it rises near furniture (fridge, toilet, bed, shower, sofa; five different kinds in 5 tiles = 100) and sags slowly in an empty place. At 0 REST the skater **passes out** (blackout, REST back to 25, a mood knock); below 20 REST top speed drops 20%. All needs feed the HAPPY meter.

**Clock.** A game day is 6 real minutes (`SIM_STEPS_MIN`), a week is MON..SUN, the game starts MON 08:00. The clock is top right and turns gold during your shift. Sleeping runs the clock fast (one game minute per step); between 22:00 and 06:00 sleep restores 25% faster and staying awake costs REST 50% faster.

**Career: pro skater**, Mon to Fri 09:00 to 17:00. Trick points you score during the shift count towards the day's quota (600 at level 0, +500 per level). At 17:00 you are paid: full quota = full pay (70, +40 per level, +30 for double the quota) and a step to promotion; half quota = half pay; less = nothing and a strike. **3 good days = promotion, 3 strikes = demotion.** Levels: NEWBIE, AMATEUR, SPONSORED, PRO, TEAM RIDER, LEGEND. A reminder shows at 08:00 and when the shift starts. **Bills** of 40 are taken every midnight; if you cannot pay you are BROKE (cash to 0, a mood knock, and it ticks the BEING BROKE fear). You start with 200.

**Skill.** SKATING skill 0 to 5 is trained by tricks, combos and grinds (12 / 35 / 70 / 120 / 200 points). Each level adds 8% to trick points. It shows as SK on the job line.

**Thought bubble.** A thought bubble over the head shows the most urgent need (WC, EAT, ZZZ, STINKY, SIT), otherwise it alternates between your wants.

**Wants and fears (The Sims 2 way).** **Four wants and three fears** are on show at the bottom right of the HUD as icon cells (green wants, red fears, a gold edge on a locked want); the line under them spotlights one at a time with its points. They roll from the creature's **aspiration** pool first, a few from anywhere, tilted by its **traits**, and wants for a need get likelier as the need runs low. A want only rolls if the map and the creature can do it (no bed, no nap want; no job, no shift wants; GO GLIDING needs wings, CHARGE A WALL needs horns). Some carry a target that is set when they roll (HAVE 450 CASH, BANK A 2500 COMBO, GAIN 12 SKILL). **A real night's sleep rerolls them**, and so do a birthday and a new aspiration; one want can be **locked** so it survives. Babies have no wants.
Wants: snack, WC, nap, get clean, sofa, land a trick, trick combo, 5 trick combo, grind, get air, bank a combo, feel stoked, feel great, finish a shift, ace a shift, get promoted, have cash, pay the bills, learn a skill, gain skill, nice room, grow up, go gliding, charge a wall. Fears: bailing, getting hurt, an accident, fainting, passing out, being broke, demotion, no pay today, being stinky, getting bored, feeling sad, dying, growing old, a shabby room.

**Aspiration meter.** A met want adds its points x5 to the meter (0 to 1000) and the same points to **reward points**; a fear coming true takes its points x5 off. The meter drains slowly by itself (twice as fast when SAD). Zones: FAILING, LOW, OK, GOOD, GOLD, PLATINUM, shown in their colours in the HUD. Higher zones slow the needs (PLATINUM halves them) and lift the mood; LOW and FAILING sink it. At 0 the creature has an **aspiration failure**: a breakdown, then a therapist puts the meter back at LOW and rolls new wants. Meeting the **lifetime want** pays 500 reward points and keeps the meter in PLATINUM for good.

**Pause menu -> ASPIRATION.** The full panel: the meter, the lifetime want and its progress, the wants (UP/DOWN and A locks one) and fears with their points, reward points, DNA, sign and abilities. **R opens the aspiration rewards**: ENERGIZER (100, REST to full), THINKING CAP (150, the next skill level), MONEY TREE (300, pays 25 every midnight), ELIXIR OF LIFE (250, resets the days in the life stage).

**Saving.** Needs, cash, the aspiration meter and reward points, the wants and fears (and the lock), clock, job level and progress, skill and the lifetime want counters are saved to SRAM (offset 5136, 52 bytes "SIM3"; an older 24 byte "SIM2" life still loads, its points become reward points) at every midnight, every payday, when you open the pause menu and when you leave the life game, with a checksum so a bad save is ignored. Dying only resets the needs: the life goes on. **Pause menu -> NEW LIFE** erases it and starts over.

**Adding things.** A want or fear: add an `SE_` name if it needs a new event, a row **at the end** of `simWants` / `simFears` (rows are saved by index: name, event, points, furniture, icon, parameter, aspirations, trait, minimum, who), and map the game event in `simsMood()` (or call `simEvent(SE_X)` yourself). A need: a variable (and in `simsSave`/`simsLoad`), a rate in `simsTick()`, a use in `simBegin()`, a bar in `simsHud()`. A piece of furniture: art in `simart.h`, a slot in `palCh`/`palNm`/`palCol` and a `drawItemTile` line.

**Not done yet:** SOCIAL need, other people to talk to, relationships.

## Household slots
**Pause menu -> ROOM SLOTS** (and the main menu's slot screen) can now keep several households. On an empty slot pick **SAVE HOUSEHOLD**; on a household slot pick **LOAD HOUSEHOLD** (replaces the Sims living with you and their relationships; your own look and life stay), **SAVE HOUSEHOLD** (overwrite it with the current one), **RENAME**, **COPY TO**, **INFO** or **DELETE**. They share the twelve room slots (slot KIND 2 in `source/slots.h`); a big household takes two neighbouring free slots. A household slot never becomes the active slot, and saving a room never overwrites one.

**CREATE-A-HOUSEHOLD** (creator > DONE tab > HOUSEHOLD, `source/hhcreate.h`): ADD THIS SIM puts the look on screen into the household, asks for a name, then who it is related to. SET A RELATION picks two Sims and what the first IS to the second: ROOMMATE, MOTHER, FATHER, DAUGHTER, SON, SISTER, BROTHER, WIFE, HUSBAND, PARTNER, then MORE KIN (grandparents, grandchildren, aunt, uncle, niece, nephew, cousin, step family, PARENT / CHILD / SIBLING); when the other side can be two or three things (a mother's child is a DAUGHTER, a SON or a CHILD) it asks that too. WHO IS WHO shows one Sim's household (LEFT RIGHT change whose); EDIT OR MOVE OUT is the old FAMILY screen; SAME LAST NAME gives everyone yours. Ages are checked (a baby cannot be a mother, a child cannot be a wife), a relation lifts the two Sims' scores to fit (never lowers them; partners and spouses start as a couple), and family never romance each other (`socAllowed`). The RELATIONSHIPS screen shows what each Sim is to you. `HC_GATE` in `hhcreate.h` makes the row need the debug code again. The old ADD TO FAMILY / FAMILY rows moved inside this hub.
- **Save format 'H?'**: the household block ('H>' before) adds `kin[HU_N][HU_N]` (u8, 64 bytes, what a is TO b, by uid) right after the relationships, before the checksum. Older blocks ('H2'..'H>') still load (no kin). Because kin lives inside the household block, household slots, the household bank and room slot copies carry it with no other change. Kin is cleared wherever the relationships are (new game, new household on a lot, MOVE EVERYONE OUT) and when a Sim moves out.

## Floors (three per house)
A house has **three floors**. The floor you are on is the live map; the other two wait in memory (packed in `flPool`, `flGo` in `source/main.c`). Stairs are two items: **STAIRS UP** (`^`) and **STAIRS DOWN** (`~`), at the end of the item list. Step on `^` to go up and on `~` to come down; step off and on again to use them once more. If the other floor has no matching stairs yet, they appear where you came from. In the map editor (BUILD and BUY) **hold L and R together, then press UP / DOWN** to change the floor you are building on (the top bar shows FLOOR n; the cursor does not move while both are held; SELECT + UP / DOWN is the zoom). The same two floor steps are in the MAP MENU as LEVEL UP / LEVEL DOWN. Upstairs the household waits on the ground floor (Sims do not use stairs yet). The room kept in SRAM, and a ROOM slot, always hold the ground floor.
**Saving:** in ROOM SLOTS an empty slot offers **SAVE HOUSE** (all three floors, 3 or 4 slots in a row, KIND 1 in `source/slots.h`); on a house slot **LOAD ALL** loads it (you start on the ground floor), **SAVE HOUSE** overwrites it. Floors upstairs that are not saved to a house slot are lost when the console is switched off. Loading a single room slot replaces the house with one floor (the upper floors are emptied).

## Sim filter (OPTIONS > PLAY)
Three on/off rows decide which kinds of Sims may be added: **PRE-MADE SIMS** (the MOVE IN families), **USER-MADE SIMS** (made in the creator, added with ADD TO FAMILY) and **MADE-UP SIMS** (INVITE A NEW SIM, SELECT on the RELATIONSHIPS screen, and the passers-by). All are ON by default, so nothing changes until you switch one off. Turning a kind off only blocks adding more of it (with a short message): Sims already in the household stay and play as before.

## Loading screen
`source/loading.h` gives `ldShow("MESSAGE", done, total)`: a full loading screen with a progress bar and percent, one frame per call. It runs while the household is baked (entering the life game, moving in, growing up: one step per Sim) and while you move between lots or towns in the neighborhood. To use it in a slow job, call it between the steps with the number of steps done so far. It cannot move *inside* one flash write, so a single big step still holds the bar for that long.

## Loading screen fix
`ldShow` now switches the display window off while it is on screen (the game runs with window 0 on, and until the first game frame sets the window registers everything outside it is black, which hid the loading screen and made the game look frozen). `ldEnd()` puts the mode back; `hhBakeAll` calls it when the last Sim is baked. If you add `ldShow` to another slow job that runs in the game, call `ldEnd()` when it is done.
`ldEnd` and the life game's start also set window 0 to the whole screen (`winFull`), so the loading screen stays up until the game's first frame replaces it (no black gap).

## Loading screen sound (the music steps aside, a tick-tock takes its place)
The music mixer runs in an interrupt and decoding a song is a big part of what slows the household bake down, so while a loading screen is up the song is simply not played.
- **First `ldShow` of a job** (`source/loading.h`, `ldBegin`): the song fades out completely (about 0.5 s) while a quiet **tick-tock** fades in over the same 0.5 s. Once the song has reached silence it is **frozen**, not decoded at all (`musMixAny` skips it), so the job gets that CPU back. The song has its own gain for this (`ldG`/`ldGT` in `main.c`), so the pause menu's half volume, the MUSIC VOLUME slider and the crossfades are untouched.
- **`ldEnd()`** (`ldBack`): the tick-tock fades out (about 0.25 s) and, `LD_GRACE` (8) frames later, the song comes back **from the exact spot it stopped at** (about 0.7 s fade in). A second loading screen inside those 8 frames cancels the comeback (PLAY from the neighbourhood loads the lot and then the household: one quiet stretch, not two dips).
- **Someone else takes the music over** (PLAY starts the game music or silence, the jukebox opens, and so on): `musBegin` / `musFadeTo` / `musFadeOut` / `musStop` call `ldDrop()`, which throws the stepped-aside song away, so no menu song blips back just before the game music.
- A job that forgets `ldEnd` is let go of after `LD_STALE` (90) normal frames without an `ldShow`. `nbGo` / `nbSwitch` (`neighborhood.h`) now call `ldEnd` on every way out.
- With **SOUND off** there is no tick-tock; with no song playing there is nothing to step aside (the tick-tock still plays, it is an effect: SFX VOLUME and MASTER VOLUME scale it).
- The tick-tock is `source/sfx/tick.adp`, made by `python3 tools/make_tick.py [preview.wav]`: one second, a TICK at 0.0 s and a lower, softer TOCK at 0.5 s, silent at both ends so it loops cleanly. The effect voice got two small features for it: **looping** (`sfxLoop`) and its **own fade** (`sfxFade`/`sfxFadeT`). `sfxStop()` never cuts a looping tick-tock, it asks it to fade out (`lifeInit` calls `sfxStop` right after the bake), and `sfxPlay` resets both, so every other effect behaves as before.
- Tuning: fade speeds are the `8`, `6`, `8` / `16` in `musMixAny` and `sfxMix` (steps of 1/256 per frame), `LD_GRACE` and `LD_STALE` are at the top of `loading.h`.

## Household changes are in the debug code
Everything that directly changes who lives in the house now needs the **hidden debug code** (title screen: UP UP DOWN DOWN LEFT LEFT RIGHT B A START, `dbgOn` in `main.c`; it lasts until power off and is never saved, the same as the secret songs):
- **Pause menu > HOUSEHOLD:** without the code it opens the **RELATIONSHIPS** screen directly (viewing is not changing). With the code you get the full menu: MOVE IN A FAMILY, INVITE A NEW SIM, TRULY RANDOM SIM, MOVE SOMEONE OUT, MOVE EVERYONE OUT.
- **SELECT on RELATIONSHIPS** (invite a Sim) works only with the code, and the hint line under the list drops "SELECT ADD A SIM" without it.
- **Creator, DONE tab:** ADD TO FAMILY and FAMILY are now the **last two rows** and are hidden (`tabRows`) without the code; `famAdd` / `famMenu` also refuse to run.
- **ROOM SLOTS:** SAVE HOUSEHOLD and LOAD HOUSEHOLD are missing from a slot's menu without the code (a household slot can still be renamed, copied, inspected and deleted).
- **Not gated:** the neighborhood's MOVE IN (it buys a lot with your cash and changes where you live, not who lives with you), SELECT to switch which household Sim you control, and the three PRE-MADE / USER-MADE / MADE-UP SIMS options (made-up Sims still walk past as passers-by). The lines above about ADD TO FAMILY, INVITE A NEW SIM and MOVE IN A FAMILY describe what the debug code unlocks.

## Faster loading (the household bake)
Entering the game bakes every Sim into sprites: the creator's renderer draws each of 4 views at full size and halves them. Measured on the GBA a draw costs about 110 ms, so the number of draws is the loading time.
- **Each view is drawn once.** The fit check (eases the HEIGHT / WEIGHT sliders off until all four views fit the capture window) used to draw the views and then draw them all again for the sprites; now a view that fits is shrunk on the spot, the probe drawing doubles as the first check, a failed round tests the view that stuck out first (one drawing, not up to four), and when nothing is left to ease off the last round is kept. 9 draws per bake became 4 for a normal Sim.
- **Only the capture window** is cleared and drawn (clip rectangle), and `cube()` works out its rim / base colours once per block.
- **Colour reduction** (`hhQuant`, `hhQuantS`): a hash table instead of list walks, and each colour matched to the palette once instead of once per pixel (2x faster).
- **Nothing is baked twice.** Each sprite set remembers a hash of everything its drawing reads (voxels, face sprites, colour tables, look, age, flags and every option, `bakeKey`); an unchanged Sim is skipped. Coming back from the editor, a slot, the pause menu, or pressing PLAY again is instant. The passers-by stay until you move to another lot or start a new life. `hhSwitch` drops the keys (the sprites move around); `hhRemove` moves them with the sprites.
- All of it is exact: a test build baked 32 random Sims (every slider and part random) with the old and the new code and every sprite, tile and palette matched byte for byte.
- Result (mGBA, fresh save): PLAY 9.2 s -> 4.4 s; PLAY again, or back from the editor: no loading screen at all.

## Long samples play to the end
The music mixer kept each voice's position and length as 16.16 numbers, so a sample longer than 65535 frames (3.6 s) wrapped to a short length and
stopped early: TREE SWAYING ACTION's pads (72 k frames) played only their first 6.7 k, which made it sound chopped, and a long sample each in
EMERGENCY ON THE DANCE FLOOR and EXCUSES was cut too. Each voice now moves its data pointer forward as it plays (`MVoice`), so pos never needs more
than 16 whole bits; shorter samples come out exactly as before. Checked in mGBA: Tree follows the preview render (envelope correlation 0.995).

## Smoother sound (declick + soft limit)
- **Declick:** a new note on a channel used to cut the old one mid-wave, and the jump is a click (Sunman Sunrise had 833 audible ones, Hot Damn
  2,702, The Cynical Syndication 6,839). The jump is now kept as an offset on the voice (`MVoice.ol / orr`) that is added to the mix and fades out
  over ~2 ms, so the wave never steps.
- **Soft limit:** the mix used to be cut flat at the 8-bit edge on loud peaks (a crackle). Past +-96 it now bends towards the edge
  (`softClip`: 96 + d*R/(d+R), slope 1 at the knee); sound effects on top of a song use it too.
- `tools/preview_xm.py` does both, so previews still match the game (mGBA capture vs preview: envelope correlation 0.98).

## Household kept on reload
`hhLoad` refused a household holding a child or teen (their GROW UP aspiration is past the pickable ones), so the whole family vanished after the editor, a slot load or a power cycle. It now accepts every aspiration; the lifetime-want lookup falls back to learning for GROW UP.

## Title logo = the cover logo
The title screen and the main menu draw the logo of the cover art (`source/titlelogo.h`, made by `tools/make_logo.py`: gold bubble letters, outline and
drop shadow, half-lidded eyes in the B and R, a leaf in the O, a lit joint on the E), full size on the title and half size in the menu (`logoSmallArt`,
the same 2x2 reduction in the generator). The generator used to write `source/logo.h`, the name the boot logo took later, so the game never showed it.
With the big "BORE" text gone the large font is no longer linked: the ROM is 186 KB smaller.

## Staged The Full Performance (`tools/make_staged_rework.py`)
- **STAGED THE FULL PERFORMANCE** (DayBar) reworks The Dipper Man's 2-minute, 12-channel shuffle into 6:28 of hi-NRG in the manner of Divine's
  "You Think You're a Man": 130 BPM four on the floor, an octave-bouncing 16th bass, claps, open hats on the offbeats, Simmons toms,
  orchestra hits, synth brass and chimes, with DayBar's things on top (an acid line and a hoover in the dub, a piano / strings / "ahh"
  breakdown, risers, reverse swells, impacts).
- **Kept, read out of the XM** (a semitone down: its samples play flat, so you hear D minor; the shuffle's triplets go to the 16ths 0, 1, 3):
  the pulse riff (D F D F | Bb D C E), the chords (Dm F Gm Am), the intro bass (D C Bb | Bb C D), melodies A and B, the breakdown climb
  (G/B C Dm C G/B) and the ending (low D under a minor-sixth chord).
- **Form:** intro, riff, verse, pre-chorus, chorus, dub, verse, pre-chorus, chorus, breakdown, two choruses a whole tone up, then the outro
  back in D minor fading out over 24 bars.
- **32nds and 64ths** (rows are 64ths): hat ratchets at phrase ends, snare rolls that speed up from 16ths to 64ths into a section, Simmons
  tom fills, the riff stuttering on the last beat of a phrase, a soft sparkle arp in the last chorus, acid flicks.
- Level matched to HOT DAMN; stereo plan `staged_pan` in xm2gba.py. Remake: `python3 tools/make_staged_rework.py`, then `python3 tools/xm2gba.py`.

## Pre-made families and the true randomizer
- Eight more pre-made families (THE STACKS, PIXELS, VOXELLS, LOWPOLYS, KICKFLIPS, BUFFERS, SPRITES, DIPPERS): the 32 random Sims the bake
  test harness uses, now with their whole look (`HhPre.look` holds all `LK_N` values). They live in the ROM: no save space is used until
  a family moves in.
- Pause > HOUSEHOLD: MOVE IN A FAMILY opens the list of all twelve families; TRULY RANDOM SIM invites a Sim of any age from child to elder
  with every slider (0-8, evenly), pick, part and colour rolled (`lookTrueRandom`; only unlocked parts, no beard on the young).
- Creator, last tab: TRUE RANDOM does the same to you (your age stays) and rolls a new personality. RANDOMIZE keeps its gentler dice.
- Passers-by keep the gentle `hhRandLook`: a fully random look bakes about three times slower.


## Main menu and PLAY (The Sims 3 look)
- The main menu is a glossy rounded panel with pill buttons (the focused one turns green), the cover logo on top, a round `?` (HOW TO PLAY)
  and an A SELECT footer. Behind it: your own town close up around a random lot (`nbDrawTown` tool -2), lit for the time of day of your
  life's clock (5-8 dawn, 8-17 day, 17-20 dusk, else night; no life yet: any). Dawn is a new light (`nbTint` tod 3), the menu only.
  Or the ACID RAINBOW (`acid.h`, a live plasma): OPTIONS > HUD > MENU BACKDROP picks RANDOM (either, a new pick each visit), TOWN or ACID.
- PLAY opens the New Game panel: the town picture, Select a Town (LEFT RIGHT / L R), a description, then CONTINUE (your life), VISIT TOWN
  (the old NEIGHBORHOOD chooser's job; SELECT makes a town, START renames or deletes one) and NEW GAME.
- NEW GAME: a fresh life (cash, job, clock) and household in the chosen town, started as CREATE A BORE (the creator, then GO LIVE LIFE),
  A PRE-MADE FAMILY (you become its first Sim; `hhMoveIn` + `hhSwap`), or A TRULY RANDOM SIM. The story mode can hook in here.

## Floors are packed in RAM (flPool)
A house's floors used to sit in `flBuf`, 3 floors x 3 planes x 1600 bytes = 14,400 bytes of EWRAM. They are now run-length packed in `flPool` (8,192 bytes): each floor is three planes (tiles, floors, wallpapers) of (count, value) runs, the same runs a house save uses, one after the other. A blank floor costs nothing, an ordinary furnished floor a few hundred bytes. EWRAM: about 6 KB freed.
- `flStoreAs(f)` packs the live map as floor `f` and returns 0 if it does not fit (the old copy stays). `flLoad(f)` unpacks it. `flGet(f, plane, i)` reads one cell of a stored floor (cheap when a plane is read in order), `flPlaneAt` reads the live map for the floor you are on.
- `FL_POOL` holds every house the save slots can hold (a house is at most 4 slots, 8,160 bytes, and the packing is the same, so a saved house always loads: a `_Static_assert` in `slots.h` guards that). Only a floor plan too crowded to ever be saved can fill it: then the stairs say TOO MUCH BUILT TO CLIMB and you stay where you are, nothing is lost. Going home (`flHome`: starting play, a new lot, loading a house) always works: if the floor you leave does not fit, it goes back to its last stored copy.
- Lowering `FL_POOL` frees more RAM but the `_Static_assert` will stop the build: a house near the 4-slot limit could then fail to load.

## Zoom (OPTIONS > VIDEO > ZOOM, SELECT + UP / DOWN while playing)
- OFF, 1.5X or 2X. Zoomed, the room is drawn only in a window in the middle (`vpX0..vpX1`, `vpY0..vpY1`; 160 x 80 or 120 x 60 with
  the panels on), so there is a half or a quarter as much to draw, and the GBA's own BG2 scaling stretches it over the room rows
  (`sbY0..sbY1`). The HUD rows stay 1:1: an HBlank DMA (DMA0) writes every line's BG2PA..PD / BG2X / BG2Y from a table
  (`source/zoomtab.h`, made by `tools/make_zoomtab.py`, copied to `zoomBuf` in EWRAM because DMA0 cannot read the cartridge); the
  vblank IRQ starts it again every frame (`zoomArm`; the IRQ is switched on for it even with the sound off, `zoomIrq`).
- Household Sims (sprites) are scaled by the hardware too: affine, double size, matrix 0 (`hhObjUpdate`), placed where their room
  pixels are shown. WIN0 keeps them to the room rows.
- Anything that is not a room picture (`present()` without `zoomKeep`: menus, messages) puts BG2 back to 1:1 at once (`zoomOff`); the
  next room frame is a whole one again. The pause menu draws the room unzoomed behind it.

## MASTER CONTROLLER (OPTIONS > SIM > MASTER, debug code only)
A nod to the Master Controller mod for The Sims. The MASTER section only shows (and only works) after the title's Konami code
(`sUnlock`) or the debug code (`dbgOn`): `mcOn()`.
- **SIZE SLIDERS: DOUBLE.** Every SIZE slider (heights, widths, sizes, lengths, colour tones: `slideEffS`) goes twice as far a notch.
  The sliders that PLACE a part (ear spread, horn height, antenna gap, arm spread, ...) keep their range, so parts never come loose.
- **BODY BOX: LIMIT BREAK.** Every age builds in the adult box, and the HEIGHT / TORSO / NECK stretch may go much further (`bxLift`),
  so an adult can stand well past the 8 block box. A stretched row is filled with a block every CC pixels, so a long stretch has no gap
  and nothing floats. In the room the sprite bake still eases a giant down to fit its 32 x 44 sprite.
- The box and the limits are read once into globals (`bxSync`, called by `buildLook` and `drawScene`): IWRAM is nearly full (code +
  .bss about 30.7 KB of 32 KB, the stack lives in the rest), and a check inlined into the drawing code was enough to crash the game.

## STORY MODE (PLAY > NEW GAME > STORY MODE; pause menu > STORY)
`source/story.h`. Three stories, each a start and six chapters the game checks by itself every second (`stTick`):
- **ROOMMATES** (romance): you and a roommate you barely know: friends, in love, steady, a promotion, a child comes home.
- **NEWLYWEDS**: you and your love (already steady): a promotion, save §1000, a child comes home, become your kid's friend, save §2500.
- **SINGLE PARENT**: you and your kid (who takes after you): a promotion, your kid's friend, save §800, have a neighbor over, a second promotion.
A chapter pays §250 and 25 jenes. The child who comes home mixes your look and your partner's (`stMixLook`). The creator opens first to
make you. Saved at `STORY_OFF` (8 bytes after the options); the household bank keeps each household's story. NEW LIFE, another NEW GAME,
a fresh pre-made family or NEW HOUSEHOLD HERE end the story (`stOff`).

## Sprites: 32 x 60, models at 0.4 size; the bubble over your head
- The Sims in the room are baked at 0.4 size (5 screen pixels to 2: `bakeShrink` keeps the top left pixel of every 2-3 pixel cell, or
  its darkest pixel when that is very dark, so eyes and outlines survive), a little smaller than the old half size.
- The sprite box grew from 32 x 44 to 32 x 60 (`SPH`, feet on row `SPF` 56): tall Sims and MASTER CONTROLLER giants have room. The bake
  draws the creature lower (`OYCB`, `oycV`) so the 80 x 150 capture window fits on the screen. Household Sims are one tall 32 x 64
  hardware sprite (32 tiles, `OBJ_B` 1024) instead of 32 x 32 over 32 x 16; 8 sprite slots (a household is 8 Sims).
- About 25 KB more EWRAM (spr4 / spr4s and the household tiles); the bake time hardly changes (the creature is drawn at full size as before).
- Over your head: no plumbob any more, and the thought bubble only when it should: an urgent need for 3 seconds when it starts (again
  every 30 seconds while it lasts), with THOUGHT BUBBLE: ALL a want for 3 seconds every 45. Talking bubbles are as before.

## THE TICKING BOMB (VanInBlack)
Latin house rework of The Dipper Man - The Ticking Bomb, built by tools/make_tickingbomb_rework.py (124 BPM). Keeps the offbeat riff, the A/D bass and the G-E-G stinger (a semitone down). Breakbeat under a house kick, congas and timbales, a low whine, and an 12-bar half-time downgroove after the fuse, then the blast back into house.

## VOICES
The Sim you control talks. 43 clips (tools/voices_src/*.wav, cleaned and trimmed) are encoded by `python3 tools/encode_voices.py` into source/sfx/v_*.adp (4-bit ADPCM stored at 4096 Hz = 10/16 of 6554 Hz, about 180 KB; the top byte of a clip's count is its stored rate in sixteenths and sfxPlay steps by it; VOICE_RC=n python3 tools/encode_voices.py picks another)
and source/voices.h (X-macro list, ROM blobs, V_<name> ids). They play on the one effect voice, so the newest sound wins. `voxPlay(V_x)` always plays, `voxNag(V_x)` only when nothing else sounds,
`voxChain(a,b,c)` plays three in a row (the pipe: lighter, inhale, cough). Who plays what: `voxEvent` (main.c, called from sims.h simEventV) for life events, `voxSoc` (house.h) for socials,
and spots in main.c: falls (shriek), bails (cry), instant death (die of shock), fights (lets fight / losing / lost / win), hunger and bladder nags, sleep (snore), new wants (thinking).

### The takes (hits, screams, cries, groans)
The old voice effects were five recording sessions played whole: a punch played all five grunts of `hit` (3.4 s), and a scream, a close call, a death and
INSTANT all played the same 15.7 s `scream` session (which `cry` and `instant` open with too). `python3 tools/chop_sfx.py` cuts the sessions
(tools/sfx_src/*_session.adp) at their silences into 23 takes and writes the ones in use as source/sfx/x_<take>.adp plus source/sfxtakes.h. `ROLES` in the tool
says what each effect plays:

| Effect | Take(s) | Plays on |
|---|---|---|
| BONK | hit1 | running into a wall |
| HIT | hit1 hit2 hit4 hit5, in turn | a punch or kick that lands (on you or a Sim), a parry, a tackle, a beating |
| YELP (new) | scr7 cry6 grn7, in turn | a Sim hit by a weapon |
| KO (new) | scr5 | a Sim knocked out |
| SCREAM | scr3 | a fall that kills you |
| NEARLY | scr6 | CLOSE CALL |
| DEATH | scr1 | killed by a wall, or worn out by hits |
| INSTANT | ins3 | |
| CRY | cry5 | an accident, the cutscenes' crying |
| GROAN | grn1 | the cutscenes' sick groan |

Spare takes (not in the ROM until a role uses one): hit3 (a low thump), scr2, scr4, cry4, grn2 to grn6. `--preview DIR` writes every take as a WAV
named by its number, take and role, to listen to. The takes in use are 56 KB of ROM; the sessions were 204 KB.

## Slider locks (roadmap #5)
Most creator sliders start locked and are bought in six packs with jenes (BODY SHAPE 40, BODY DETAIL 80, BUTT 50, FACE DETAIL 40, EAR SLIDERS 30, PART SLIDERS 60): press A on a locked slider. Free essentials: HEIGHT, WEIGHT, SKIN TONE, EYE SIZE, EYE SHADE, HAIR / TOP / BOTTOM tone. The Konami code (sUnlock) opens everything. Looks keep the values they already hold (old saves carry over); the lock only stops editing, and ROLL THE DICE / TRUE RANDOM for you leave a locked slider in the middle. Saved in the jukebox block at JB_OFF+32: 'S' 'K', the pack bits, the bits xor 0x5A (appended; nothing moved, nothing resized). Code: "SLIDER LOCKS" above the creator in main.c.
**Earning jenes** (pDna, spent on parts and slider packs): a met want pays its points, SKILL UP 15, a promotion 25, a birthday 50, a lifetime want 200, a story chapter 25, and since the slider locks: a GOOD SHIFT 8 (16 on a double-quota shift, shown on the pay note) and every 5th trick landed 1 ("+1 JENE"). Tune SIM_DNA_SHIFT / SIM_DNA_ACE / SIM_DNA_TRICKS in sims.h.
**Hidden songs and story missions** (roadmap #4): CLOSER TO THE END and TREE-AGE IN ACTION no longer come from lifetime dreams. Every story chapter you finish (5 per story, the END card is not one; any life) is counted once in the jukebox block at JB_OFF+40 ('M' 'S', 8 bytes of mission bits, check byte), and half of all of them (18 of 35 with 7 stories) unlocks both songs. `jbStoryDone()` (story.h) is called from stTick. Dreams are still recorded (jbDreamMet) but unlock nothing; songs already unlocked stay unlocked. Missions finished before this patch are not counted. Adding a story: SM_PER stays 5, the total follows STY_N.

## Sound pack: RADIO and SOUND SYSTEM (items `R` and `A`)
Two room items at the END of the item list (palette slots 32 and 33, so old rooms and saves load unchanged). Art is hand-drawn pixel art in `itembake.h` (`rdArt`, `syArt`), baked into `itemrom.h` by `tools/bake_items.sh` (V_RADIO, V_STEREO). The radio is a low grindable item (height 6 like the phone); the sound system is one block tall.
- **R next to one** (`lnear` 9 / 10, `radioTune` in main.c) tunes the next station. Stations (`radioStn`): ALL SONGS FM, DAYBAR FM, SK9M BASS RADIO, DANNY STEELE FM, BRENO FM, SINGHS RADIO. A station plays the visible (unlocked, non-secret) songs whose artist name starts with its key, at random, never the same song twice in a row; after the last station the radio goes OFF and the normal GAME MUSIC comes back. A station with no visible song is skipped.
- It rides on the game-music player: `gmPick` (instead of `pickSong`) chooses the next song while `radioSt` is set, `gmSync` leaves a tuned radio alone when the pause menu closes, `gmStop` switches it off when you leave the game. To add a station, add a row to `radioStn` and raise `RADIO_N`.
- The sound system also gives a CHILL mood event. Both count as furniture for the ROOM need (the "den" bit with the DeadSet, lamp and pipe), cost §40 / §150 in the town's house value, and show in the build room palette with a preview.
- They stand in the default house's lounge (mapGen) and, since phase 1, on the pre-made community lots (nbTemplate: LOUNGE gets both, PLAZA / PARK / SKATE PARK a radio). Lots that already have a layout keep it; RESET a lot to get them.

## Death variants
`die(snd, why)` in main.c: the dead screen's note says what killed you (`deathNote`): 0 YOU DIED, 1 DIED OF SHOCK (a bail that is 40+), 2 GRAVITY WON (a fall: also a failed life-or-death roll), 3 MET A WALL AT SPEED, 4 DIED OF HUNGER (hit points ran out while FOOD < 10), 5 ONE HIT TOO MANY. Falls play the scream. Ghosts are not in yet.

## Cameos (DAYBAR and SK9M)
After a good shift (`simCameo`, sims.h): a 1 in 6 chance, then a coin toss between DAYBAR and SK9M. Sk9m's catchphrase ("IM KIND OF A BIG DEAL" ... "YEAHHHH") fills both spare note slots (only three notes fit after the pay note); his other lines come after his name. Edit `simSk9mLn` / `simCameoLn`.

## Welcome visit (scripted arrival)
`twPick` (house.h) marks the first neighbour `twWel` and sets his wait to 3 seconds, so on every new lot or new life someone walks in soon after you arrive. The welcome ignores the night rule, says "<NAME> SAYS WELCOME" and pays a housewarming gift of §25 on arrival. Later visits are as before.


## Pie menu + scrolling menu (IWRAM safe)
- `source/pie.h`: Sims-style pie menu. Social interactions (R next to a Sim) show a ring of up to 8 chips; D-pad picks by direction (two keys = diagonal), L R step round, A confirms, B backs out. More than 8 interactions go in two levels (FRIENDLY / FUN / ROMANTIC / MEAN / USE), B steps back up.
- `menu()` now opens with a short grow animation, sizes to its longest line, scrolls long lists (scroll bar, n/m counter, L R page) and plays tick/pop sounds.
- IWRAM: pie.h is ROM code with no statics (arrays live on the EWRAM stack); the static symbol set (names + sizes) is identical to before. The Makefile now fails the build if `.bss + .data + .iwram` > `IWRAM_MAX` (32512 B), printing the figure on every build.

## Ghosts and weather (`source/fx.h`)
Both are hardware sprites on the OBJ slots the household does not use (slot 8 = tiles 768..799, OBJ palettes 8..11, OAM entries 16..58), semi-transparent like the household's x-ray sprites, clipped to the room view by the same window. They add no frame buffer and no drawing time; the cost is about 330 bytes of EWRAM (ghosts 60, particles 120, state) and about 1.3 KB of ROM for the ghost art plus 12.8 KB for the two sounds. Not drawn while the ZOOM is on, during the action cam, or upstairs. *Untested on hardware.*
- **Ghosts.** `die()` calls `fxGhostBorn(why)`: a ghost rises where you fell and stays (3 at most, the oldest goes). Its colour says how it died (plain, shock, gravity, a wall, hunger, worn out). It drifts through walls near its home tile, flickers by day and is solid at night. Close to you it says BOO (mood event `M_SPOOK`, a wail); close to a household member it puts a skull balloon over them. Saved with the life: 12 bytes at SRAM 5188..5199 (`'G'`, count, x y how x3, checksum; the 64 byte life block only used 52). Room slots do not carry ghosts. OPTIONS > SIM > BORES > GHOSTS: OFF / ON / HAUNTED (one is always around, for testing).
- **Weather.** CLEAR, CLOUDY, FOG, RAIN, STORM, SNOW. Nothing is stored: the kind is rolled from the day, the six-hour block of it and the season (the town's `nbT.season`, else the calendar), so a day always has the same weather. Rain and snow are up to 40 sprite particles that land on outdoor tiles only (`wInside`). The room view is dimmed (cloudy, rain, storm) or washed out (fog, snow) with the hardware blend (`BLDCNT` / `BLDY`), half as much when you stand indoors; a storm adds lightning (a brighten flash) and thunder. Outside in rain or snow your mood slowly drops (`M_SOAKED`). The HUD clock shows a small weather sign instead of the sun or moon. OPTIONS > TIME > DAY > WEATHER: AUTO or force one kind. Menus reset the blend registers (`objHideAll`), so nothing dims a menu.
- **Sounds** `thunder.adp` and `ghost.adp` are synthesised by `tools/make_fx_sfx.py` (no recordings) and encoded like every other effect.
- **Seeds for later:** weather could change top speed or grip outdoors (wet ground), make Sims go indoors in a storm, and let the bored ghost possess the radio. See `docs/RAM_AUDIT.md` for the RAM left for them.

## Jobs: PRO SKATER and the normal jobs
- `JT_SKATE` ("PRO SKATER", track 8 in `jobTr`) is the new default job. It is the **only** job whose quota is trick points (`shiftPts` grows with `lscore` while `simInShift()`); the OPTIONS > JOB page's **SKATER QUOTA** scales it.
- Every other track is a normal job with nothing to do with skating: `shiftPts` counts **work minutes** (`simMinute`: +1 while up and about, +2 while STOKED, 0 asleep / washing / sitting / dead). `jobQuotaOf` makes the quota a share of the shift (55% + 3% a level, times the track's `quota` %, +10% in branch B, clamped 30..90%). Pay, strikes and promotions work as before (`simShiftEnd`).
- Promotions want a skill per track (`jobSk`): SKATING for PRO SKATER, a life skill for the rest.
- Save: the track number needs 4 bits. Bits 3-5 of byte 18 keep the low three; the high bit (track 8) is bit 7 of byte 41, the lock mask byte (the mask only uses bits 0-3). Old saves read as before: their track is below 8.

## Lot flags (community and skate spawns) and the intro flyover
- **Two builder items, MISC category:** the COMMUNITY FLAG (`a`, blue) and the SKATE FLAG (`k`, orange). Drawn by code (`drawFlag`, items.h), no baked sprite, walkable, up to 4 of each count (`flgN / flgX / flgY`, found by `mapScan`). They are saved as ordinary map tiles, so older saves are untouched.
- **Town build only.** Flags can only be placed while the town view's BUILD has a free lot open (`nbFlagOk`): not in your home, not in BUILD ROOM or EDIT MAP during play ("FLAGS ARE BUILT FROM THE TOWN"). They only draw and act on a community lot (`nbFlagsOn`), so normal play never sees them.
- **They spawn the lot's crowd.** Visitors walk in from and out to a community flag (`twFar`, house.h; without a flag the old lot-edge exits are used). Each skate flag spawns one AI skater, up to 3 (`npcSkSpawn`, npc.h), even on a lot with fewer than NPC_PARK things to skate (it still needs at least one).
- **They set what kind of place the lot is.** After BUILD in the town view (`nbFlagSync`, neighborhood.h): skate flags = SKATE PARK, community flags = a community lot (a skate park turns into a PARK, any other kind stays), both = the new **PARK + SKATE** type (`CT_BOTH`). A free residential lot with flags becomes a community lot; your home and lots where a household lives keep their kind (the flags are decoration there). No flags: nothing changes. New PARK, SKATE PARK and PARK + SKATE lots start with their flags in the corner.
- **Intro flyover** (`introFly`, goals.h): when a lot opens the camera pans to the goals still open on it (hidden tape, first and last SKATE letter), then back to you. A, B or START skips it. It plays once per lot per session (`flySeen`, reset at power on). The flag items only show in the palette during town BUILD (`catCnt`).


## Mood portrait = the Sim's own face
`hudFaceDraw()` (source/hudface.h, included by hud.h) paints the creator's eye and mouth sprites (`spr[]`) onto a head in the controlled Sim's skin tone, with their hair, iris colour, brows, glasses, nose and cheeks. Each mood swaps the expression (`hudExpr`: eye sprite, mouth sprite, brows, tears): SAD = CUTE eyes, SAD brows, FROWN and tears; BORED = SLEEPY + FLAT; OK = ROUND + FLAT; HAPPY = HAPPY eyes + SMILE; STOKED = WIDE + GRIN. Edit one row of `hudExpr` to change a mood's face. The face sliders (EYE SIZE, SPACING, HEIGHT, MOUTH WIDTH, HEIGHT, BROW HEIGHT, NOSE HEIGHT and the master controller's double sliders) apply too: the sprites are sampled through the same scale and shift as `drawDeco` (`hudRng` / `hudPick`), with shifts rescaled from the block's 7x6 / 15x6 px footprints to the portrait's 9x8 / 19x8 art. Redrawn when the mood, Sim or look changes (`hudFaceKey`). The old 7x7 smiley (`faceArt` / `drawFace`) is gone.

## BROAD and SPIDER
**BROAD** is a four block wide torso with thick arms on **two** thick legs (teen and up; the legs and arms are thickened when drawn, `shpDraw` row 1). The old BROAD, whose torso stood on four thin legs side by side, is kept as **SPIDER** (shape 29, `SH_SPIDER`): it is only on offer with the debug code (the title's Konami code, `sUnlock`, like BIG HEAD). A person saved as BROAD now loads with the new body.

## Item use: household Sims and the home / sound pack (`source/house.h`, OPTIONS > SIM > BORES > SIMS USE ITEMS)
Built as ten small patch modules (`bore-items.zip`, one `apply.sh`); each leaves a marker comment `item module N` in the source. Every behaviour is behind `xo[XO_ITEMUSE]`: OFF gives exactly the old game (the five basic furniture needs, a wander for FUN).
- **The table (`iuT[]`, ROM).** One row per item: the tile char, the need it refills, how many steps a use takes, whether it needs a seat (sofa or beanbag) on the floor, what it does to the OTHER needs (`dn[]`), and the lowest value each need may have before a Sim will choose it (`gate[]`). To add an item: one enum name before `IU_N`, one row, one entry in `iuIc[]` and `iuTag[]`, and a weight in `iuWeight()`.
- **Which item.** `iuPick` takes the items for a need that are on the floor and usable (gates, seat, daytime for coffee, someone to call for the phone, not taken by another Sim, not the same thing as last time), then chooses by personality (`iuWeight`: ACTIVE runs, quiet reads, PLAYFUL and OUTGOING turn the music up, NICE feeds the fish, OUTGOING phones).
- **FUN** = TV, bookshelf, aquarium, treadmill, stereo (also a hobby now and then when nothing is pressing). **REST in the daytime** (tired, not wrecked) = the coffee maker first. **SOCIAL** = sometimes the phone: the call goes to a member who is on another floor, both get less lonely and like each other a little more. An item on another floor is reached over the stairs (SIMS ON FLOORS): `hhItemGo`, `iuFloorFor`, and the coarse offscreen step in `hhOffStep`.
- **Need chains (`iuMove`).** Items: a run costs FOOD, REST and CLEAN, coffee fills the bladder, TV on a sofa is comfy. Basics (`iuBc[]`): eating fills the bladder, a night's sleep leaves a Sim hungry, a shower feels good, a sit-down is a little fun. So one need leads to the next.
- **Showing it.** A balloon over the Sim (`iuIc[]`), `NAME IS WATCHING TV` when it is within 8 tiles of you, and a short tag after the name in the household menu (`iuTag[]`).
- **Stereo and fish (modules 12, 13).** While a Sim has the stereo on, the others awake on the floor gain FUN. Sims share your fish-fed flag: hungry fish make the aquarium far more attractive, and a Sim feeding them counts as fed today.
- **Memory.** Two bytes in each `HhSim` (`item`, `ilast`), one byte per floor (`hhCenI`), the table in ROM. Nothing is saved: after a load everyone starts fresh.
- **Not done:** Sims do not gain skills from the items (skills.h comes after house.h and the household has no skill table), Sims on a floor you are not on only use items by the trip logic (they are not drawn).

## Floors: switching to a Sim on another floor (phase 1 fix)
With SIMS ON FLOORS on, a Sim parked on another floor (the household list says GROUND / FLOOR 2 / FLOOR 3) can now be played: SELECT picks the next Sim on your floor and, when nobody else is here, one on another floor; the household menu (WHO DO YOU PLAY) lets you pick any of them. You change floor first (`flGo`; if the floors do not fit in flPool nothing changes and it says TOO MUCH BUILT TO CHANGE FLOOR) and arrive on the matching stairs, like climbing them. The Sim you leave stays on the floor you left. Sims out at work or school, and the prisoner, are still out (`hhOnOtherFloor`, house.h). Switching while FLOOR PEEK is on ends the peek first.


## Floors step 9: call the household, and work on time
- **R next to the stairs** (nothing else in reach, SIMS ON FLOORS on) shouts for the household: every Sim parked on another floor comes to your floor and steps out of the stairs (`hhCallFloors`, house.h). The note says CALLED SOMEONE DOWN, CALLED THE HOUSEHOLD or NOBODY ON OTHER FLOORS. No new RAM.
- **Work and school on time:** a Sim parked on another floor now checks its schedule too (`hhTick`, the parked branch). Before, it only left once it had drifted down to your floor.


## Floors step 10: story from the pause menu, better skaters, SKATE letters
- **STORY with no story:** PAUSE > STORY now says A PICK A STORY. It opens the same story cards as NEW GAME > STORY MODE and starts the story on the life you are living (`storyJoin`, story.h). Nobody is wiped: the housemate or kid the story needs just moves in (it refuses with a note if the house has no room). RAGS TO RICHES keeps your money here. The first chapter card shows as the journal.
- **AI skaters:** frames 2 and 3 of `npcArt` (npc.h) are redrawn with a face, hair shine, separate arms and legs, shaded shirt and pants, white shoes, a board with a graphic and wheels, and arms out and knees bent in the air. The OBJ palettes now use 16 colours (was 8); the cop art still uses the first 8. Each of the three skaters keeps its own colours.
- **SKATE letters:** the S K A T E tags (`clDraw`, main.c) draw hand-made 5 x 7 pixel letters instead of the smoothed font, with a glint on the tag.

## Inmates (prison population)
The PRISON lot now has up to 5 inmates (`source/inmates.h`). They are voxel Sims like the household, not sprite art like the cops: each lives in a free member place (the same places the neighbours use), is baked with the creator's own code and drawn as a hardware sprite. They cost no new RAM (14 bytes of EWRAM for the flags and timers); a household of 7 leaves no room, as with visitors. Their look is a hash of the inmate number, so it is the same people every visit.

Outfits (the creator has no orange, so the colours are set after `setColors`): ORANGE JUMPSUIT, OLD STRIPES (white with a black stripe every other layer on shirt and pants), WORK BLUES, ORANGE PANTS + WHITE TANK. They wander the yard and stand a few seconds; R next to one gives the neighbour menu titled INMATE (talk, joke, compliment, high five). They do not fight yet and are not saved.

## Inmates, step 2: population setting
OPTIONS > PLAY > BORES > INMATES: LOW 8, MEDIUM 16 (default), HIGH 24 (read when you enter the prison). The household has only 7 places, so the inmates are no longer household members: each is an instance in `inmS[INM_MAX]` with its own sprite id (`HH_IDS` = places + inmates; `inmSetOf` says which place's baked sprites an id shows). The baked looks live in the free member places (past the household, or members who are OUT because of the sentence), so the sprite pool holds what a full household does; with more inmates than free places some share a look. EWRAM: `inmS` is 12 x about 280 bytes plus about 100 bytes of flags. Nothing is saved. A held member is not baked while you are in the prison (it is when you go home).

## Money: a 12 digit purse and a bigger economy
- **Cap 999,999,999,999.** `simMoney` is a 64 bit `money_t` (sims.h). Always change it with `simMoneyAdd(n)` (clamps to 0 .. `MONEY_CAP`); use `simMoneyI()` where an int only compares or shows it. There is no 64 bit divide in the game: `simDigits` takes digits by subtracting powers of ten, and `simCatMoney(d,v,commas)` / `simCatShort(d,v)` (123.4K, 1.234M, 12.34B for the narrow HUD cell) are built on it.
- **Saving (still the 52 byte SIM3 block).** Bytes 8-9 keep the low 16 bits of the cash. Bits 16-39 sit in the unused high bits of other fields (`simMSeg`: minute, meter, lock byte, the four need bytes, good / bad shifts), so the block, its checksum and every copy of it (room slots, households, SAVEGAME) are unchanged. An older save has zeros there and reads the same. Needs, the minute, the meter and the shift counters are masked when read.
- **Starting cash** is 15,000 for a life with one Sim, and **+2,000 for every Sim who joins** (`hhJoinCash`, main.c, called from `hhAdd` and `hhMoveIn`: paid now in play, or into the saved life from a menu / the creator).
- **Scale.** Old money x 20 for pay and bills (shift 1,400 + 800 a level, bills 800 a day, money tree 500, welcome gift 500, bail 800 a day, cop fine 1,000), prizes and goal pay (goals 1,000-3,000, LOT MASTERED +6,000, GAP GOAL +2,400, a timed run pays 1 per 2 points, story chapters 5,000 + 1,000 each), weapons and ammo. Money goals are x 40 so they stay above the 15,000 you start with (story: 12,000 to 120,000; lifetime wants HAVE 60000 / 180000 CASH).
- **Item prices** (`palPrice`, main.c, now `u32`): wall 100, door 250, toilet 600, shower 1,100, fridge 1,200, sofa 1,400, bed 1,500, TV 1,800, sound system 2,500; the DEADSET is 75,000.
- **Lot prices.** A lot's saved `value` is in units of `NB_UNIT` = 40 simoleons (`nbPrice(L)`), so the u16 reaches 2.6 million and the SRAM layout does not change. Land is 20 a tile (a 16 x 16 lot is 5,120; 40 x 40 is 32,000) plus the catalog price of everything built on every floor (`nbItemValue` now reads `palPrice`). Old towns keep their numbers, which just scale up.
- **HAVE # CASH wants** store their goal as 3 digits and a power of ten in the 16 bit want parameter (`simCashEnc` / `simCashGoal`); an old plain number reads the same. The goal is a little above what you have (2,000-6,000 + 1/16 of your cash).
- **Left alone on purpose:** the prison's own small economy (a shift $12, cigarettes, gang dues, bully $15) and BUILD COSTS being an option. Lives saved before this keep their old small cash: start a NEW LIFE to get the 15,000.

## ALIVE tier 2: reaction pops
The Sim you control reacts to big moments with a small body move (`alvPopSet` in mood.h, drawn in `playerCalc` / `drawPlayerNow` in main.c, the picture only). A hop for joy (3 px, 18 steps) on a want met, a skill level, a paid shift, a promotion, a combo or finding the board. A head shake (a sideways jitter that settles, 24 steps) on a demotion or unpaid bills. A flinch (a quick duck and recoil, 14 steps) on a bail, a groan, a close call, a fear or a BOO. Plain landed tricks do not hop, so it stays quiet. The shadow stays put. Two bytes of EWRAM for the reaction and two for the offsets.

## ALIVE tier 3: squash and slump
The Sim you control is squashed towards the feet for a few frames: on a skate landing (harder drops squash more, then it springs back over the crouch) and at the end of a reaction hop. It is also held squashed while standing still when SAD (2 rows), worn out (1 row) or asleep at the bed or sofa (4 rows). `blitSq` in main.c drops rows evenly from the baked sprite, so no new frames and no extra RAM (one byte of EWRAM, `plSq`). Not done: tilting the sleeper to lie down, which needs a rotated blit tested against the bed's direction.

## Fighting, module 1: moves and blocking (fight.h)
Real-time fists for the Sim you control (on foot, empty hands, teen or older, not in the prison). **Hold L = GUARD**: you stand and block (a blow from in front lands at 25% and does not stun); raise it as a blow lands (first 10 steps) for a PARRY: no damage, the attacker reels and your next blow is 1.5x. The pad turns you while guarding. A TAP of L is still the board swap (it fires when L is let go; SELECT+L and R+L are untouched). **L + R** takes the fight stance (5 s, renewed by every blow you throw or take, and set by a social PUNCH on you); in it **R = JAB, CROSS, HOOK** (70 / 100 / 160%, the hook knocks back and takes its name from your creator parts), **A + R = KICK** (135%, reach 26/16 tile, ends the chain). R pressed during recovery is buffered 6 steps; the chain continues for the blow's cooldown + 16 steps; each hit of a combo adds 5% and shortens the stun. A miss costs 6 extra steps and drops the chain. With the pad let go the blow turns to the nearest Sim within 2 tiles. A Sim you hit may hit back once the combo stops (70% minus 5% per NICE point, plus 4% per combo hit): HIYAH balloon + tick, then a swing about a quarter second later that reaches 1.9 tiles. Damage, dodge, armour and crits are `fightHit` (house.h); `fgMul` scales a blow. Code: fight.h (`fgPre` first in lifeStep, `fgDraw` after wpDraw), `fgMul`/`fgMode` next to `fightHurt` in main.c. About 16 bytes of EWRAM, nothing saved. Next modules: rounds. (The health bar, special moves, hit-stop and the K.O. fanfare are in: see below.)

## YOUR ACTIONS: the self pie menu (self.h)
Press **R with nothing near you** (no furniture, no Sim in reach, on foot, not in the prison) or pick **YOUR ACTIONS** in the USE ring of any Sim's pie. It is a two-level Sims pie like the social one: the ring of categories (BODY, MIND, FUN, CARE), then that category's actions; B steps back up. BODY: STRETCH, PUSH-UPS, FLEX. MIND: MEDITATE, PRACTICE SPEECH, DOODLE, DAYDREAM (LOGIC, CHARISMA, CREATIVITY skills). FUN: DANCE, SING, AIR GUITAR, HAVE A CRY (mood events). CARE: FRESHEN UP, CAT NAP, DEEP BREATH. Each one gives or costs energy, hygiene, comfort or food, keeps you busy 50 to 200 steps (lstun) and then has a game-minute cooldown (`slfT` in self.h, TOO SOON; not saved); PUSH-UPS and DANCE need energy, PUSH-UPS needs food, CAT NAP needs you tired. To add one: a row in `slfT`, an enum name, a `case` in `slfDo`. The category footer shows ENERGY / CLEAN / COMFY. 64 bytes of EWRAM.

### YOUR ACTIONS: animations (self.h)
Every action animates while you are busy (`lstun` counts it down, `slfBusy` is the length, elapsed = `slfBusy - lstun`). `slfFx` (called at the end of the squash block in `playerCalc`) sets `plPopX`, `plPopY`, `plSq` and may turn `plV`; `slfPose` (first thing in `poseSel`, poses.h) picks WAVE / CHEER / SIT. DANCE spins through all four views and hops, PUSH-UPS dips and rises, MEDITATE sits and hovers, AIR GUITAR headbangs with arms up, CRY slumps and shakes, CAT NAP slumps like sleep, DAYDREAM looks all the way round. SING, DANCE, GUITAR, CRY, NAP, MEDITATE, SPEECH, DOODLE, DAYDREAM and PUSH-UPS also pop a word balloon (`slfBub`). A hit or the board cancels it. To animate a new action: add a `case` to `slfFx` (and `slfPose`) and a word to `slfBub`.

### Fighting: the floating health bar (house.h `hhBar*`, fight.h)
The Sim you last hit gets a small bar over its head for 150 steps (about 2.5 s), drawn with the balloon in `hhDrawBand` so the dirty-rectangle redraw handles it (`hhRc` grows the rectangle, `hhSig` changes with the foe's health and ghost). Green, yellow or red like the HUD (55 / 28). The pale **ghost** chunk keeps the health from before the combo for 24 steps, then drains 2 HP a step; hitting the same foe again keeps the ghost, so a combo reads as one big bite. A knocked out Sim shows an empty bar (its HP is held at 30 inside). A speech balloon moves up 7 px while the bar is up. `hhBarHit(m,hp0)` starts it (called from `fgAttack` on every landed blow and the K.O.), `hhBarTick()` runs first in `fgPre`. One bar at a time, 4 bytes of EWRAM, nothing saved. Not drawn for you (your HP is the HUD bar). To show it for other fights (a social PUNCH, a counter), call `hhBarHit`.

### Fighting, module 2: special moves, hit-stop, K.O. fanfare (fight.h)
**Meter.** Landed blows fill the skating SPECIAL meter (`lspec`, the bar under the score): +20 a blow (+4 per combo hit), +100 for a PARRY, +100 for a K.O. With SPECIAL full (`lspecOn`) the specials cost nothing.
**Motions** (pad, then **R** in the fight stance; `fgHist` keeps the last 6 pad states with times, `fgMove` matches them, the motion must be done within 20 steps and R pressed within 40 of its end; the side can be LEFT or RIGHT): **FIREBALL** = down, down+side, side (30%): a ball flies 8 tiles (`fbX/fbY`, 28 units twice a step), stops at walls and furniture, hits the first Sim for 150%, stun 44. **UPPERCUT** = side, down, down+side (40%): 220% at 1.5 tiles, stun 70, a big shove. **SPIN KICK** = down, let go, down (30%): every Sim within 1.6 tiles takes 110%, stun 36, shoved away; you turn on the spot for 12 steps. Not enough meter: the R is a normal blow and the note says NEED MORE SPECIAL. Hits from specials count for the health bar, relationships (-8 daily) and K.O.s like any blow (`fgLand`).
**Hit-stop.** `fgGate` (called by the main loop before each `lifeStep`) holds the game still: 1 / 2 / 3 / 4 frames for jab / cross / kick / hook, 4 for a special, 8 for a K.O. After a K.O. the game runs at a third speed for 75 frames (`fgSlow`) under a big **K.O.!** banner (84 frames, red and gold). R / A pressed while it holds still are kept for the next step (`fgPend`).
**Redraw.** The main loop (`livePatch`) asks `fgRcNow` for the box the fight overlays use (swing trail, guard, special effects, fireball, banner) and redraws it every frame while it shows and once after, so none of it leaves smears. About 30 bytes of EWRAM, nothing saved.

## SCALE: ramps and skate pieces are taller (tools/make_skate_items.py)
A Sim is about 32 px tall, so the old pieces (rail 6, kicker 8, launch 12, quarter pipe 14) looked like toys next to a skater who ollies 25 px. Now (px): **KICKER 12, LAUNCH 18, Q PIPE 24, rail / ledge / bench / planter / picnic table / jersey barrier 9 (`GRIND_H`), FUNBOX and TRASH CAN 14 (`SOLID_H`), BARREL 13 (`BARREL_H`)**; the manual pad stays 3. All of them live in `tools/make_skate_items.py`: change a number there, run `python3 tools/make_skate_items.py` then `sh tools/bake_items.sh`; `source/rampdata.h` (the physics heights) and `source/itemrom.h` follow.
- **Sprite canvas** is 21 x 38 now (was 28 tall, `IH`/`IOY` in itemids.h): ten empty rows on top. The hand-drawn art (phone, radio, DeadSet) is padded by `IPAD` in `bakePix`. Redraw margins grew to match: `bandRows` (+10 px) and the tile cull in `drawRoomRect` (34 px above the centre).
- **Grind** is `isGrindH()` in main.c: a surface of `GRIND_H` (9, a height nothing else has; furniture is 8) or the old 6 (phone, radio, counter).
- **Launch tuning** to keep lip + air under 34 px (the shriek height): `F_RAMP_MAX` 0x2A0 (was 0x300), `F_RAMP_TOL` 9 (was 6, the pipe's top eighth climbs 7 px). The pipe's launch (`qpOut`) is unchanged: it starts 10 px higher.
- Still one tile each (the grid is the limit): a 2-tile-long ramp would need segment sprites. That is the next step if these still feel small.

## Long ramps
Place two or more **KICKERs** (or **LAUNCH** ramps) in a row, all facing the same way, and they join into one long ramp (no new tile chars, so old maps and saves are unchanged). `rampChain()` in `ramps.h` looks at the tiles on the low and the lip side: the low end is chain index 0, each tile climbs `KICKER_SEG` (8 px) or `LAUNCH_SEG` (12 px) instead of the single ramp's 12 / 18 px, and after `KICKER_SEGS` (3) / `LAUNCH_SEGS` (2) climbing tiles the next ones are a flat 24 px **deck** you can roll along and drop off. Surface heights (`rampH`, `rampTop` for `tileH`) and the sprites (`V_KSEG`, `V_LSEG` in `itemids.h`, drawn in `items.h`) come from the same table in `tools/make_skate_items.py`, so the art and the physics always match. A gentler slope would give less air, so `F_RAMP_LONG` (3 = x1.5) boosts the launch off a chained ramp. Re-run `python3 tools/make_skate_items.py` and `sh tools/bake_items.sh` after changing any of the numbers.

## Memories
**PAUSE > MY SIM > MORE > MEMORIES** shows the lifetime score with its rank bar and a few totals (days, wants met, promotions), then a diary of the big moments of the Sim you control, newest first (`memlog.h`, screen in `mysim.h`). `simEventV` (sims.h) calls `memNote()` for every life event; only the ones listed in `memKinds` are kept (friends, best friends, first kiss, love, going steady, enemies, fights, promotions and demotions, aced shifts, sponsor bonuses, skills learned, growing up and old, the hidden tape, combos of 500+ points, accidents, fainting, going broke, death). The same moment twice on one day is one memory. One diary per household uid, the last 16 each, about 800 bytes of EWRAM. **It is saved** with the player: `savegame.h` writes it as an `'M'` chunk of the player's save file (`sgEncMems`; version 1, then per Sim with a diary: uid + 1, count, count x 5 bytes, oldest first; about 95 bytes for two busy Sims, at most 650) and `sgDecMems` checks the layout before anything is replaced. Files from before this have no `'M'` chunk and start with an empty diary; a loaded file or a new player calls `memReset()` first.


## Wallride, halfpipe and the decor pack
- **WALLRIDE** (skating only, `lifeStep` in main.c; `lwr`, `lwrAx`, `lwrSg`, `lwrV`, `wrEnd`): in the air (more than 5 px above the ground) hold **R** and skate into a tall thing (a wall, crate, fridge ...; not a ramp). You stick to it and run along it for up to `WR_LEN` (70) steps, +100 at the start and about +30 every 8 steps, as part of the combo and the SPECIAL meter. It ends when you let go of R, land, run out of wall or hit a corner; `wrEnd` kicks you off away from the wall and on along it, with the spin cleared so the landing is fair, and gives 40 steps of bump protection so the kick-off never hurts. Walking never wallrides.
- **Walking into walls is calm now:** on foot you slide along a wall (lose 1/6 of your speed, not 1/3), and only a flat-out run (speed 16) bonks, at most every 90 steps. Walking is silent. The long shriek only plays for a fall of 80 px or more on foot (34 px on the board). Skating into a wall still hurts, as before.
- **HALFPIPE** (BUILD > SKATE, last item): SEL+A turns it, A lays two QUARTER PIPES facing each other with two flat tiles between, 2 tiles wide (8 free tiles, `edHalf`). It is bought as four pipes. Hold-and-drag does not repeat it. The pipes keep the existing quarter pipe physics (roll back, `qpOut`), so you ride up one, fly, drop in and roll to the other.
- **LIVING AND DECOR pack** (art: `tools/make_decor_items.py` writes `source/decorart.h`, then `sh tools/bake_items.sh`): RUG `r` (flat, walkable), DINING TABLE `t`, CHAIR `h`, DESK `d` (with a computer), FLOOR LAMP `l`, HOUSEPLANT `p`, DRESSER `i`, FIREPLACE `o`, KITCHEN COUNTER `y`. Shop: SEAT (chair), HOME (table, desk, dresser, counter), DECOR (rug, lamp, plant, fireplace). All but the rug are solid like other furniture; chair, desk, dresser, fireplace and counter turn to face the open floor. They feed the ROOM need as two new kinds (cosy: rug / lamp / plant / fireplace; lived in: table / chair / desk / dresser / counter), so a decorated room scores higher. Palette numbers 47 to 56; `catItems` rows now hold up to 12 items.

## Floors: open air upstairs
An upper floor used to be a whole new lot of grass floor laid over the house. Now a tile upstairs that nobody built on is **open air** (`FL_AIR` = 15 in the floor plane; a floor value the undo steps can still hold in 4 bits). What it means:
- **You see down through it.** The floor below shows through, dimmed (`flBel`, built once when the floor changes, `flBelowBuild`), and a built room upstairs stands on a slab: its edge is drawn 6 px under the floor (`roomFloorsO`, pass A then pass B).
- **Nobody walks on it.** The player (`moveH`) and the household (`hhWalk`) stop at its edge. The stairs always floor the tile you arrive on (`flStairs`).
- **Building upstairs lays a floor.** A wall, an item or a room on air gets the floor in hand (`edSet`); SELL upstairs gives the tile back to the air.
- The minimap shows air dark, wall faces over air are not drawn, and slots and old saves carry over: an old upper floor of plain grass becomes air when it is loaded (`flMigrateAir`). The ground floor draws exactly as before.

## Pets (pets.h, petui.h, tools/make_pets.py)
Dogs and cats live with the household: up to 3, saved in the household block (version 'HC', `petPack`), so they move with their family.
- **Getting one:** PHONE > ADOPT A PET (§150) opens the PET CREATOR: a breed to start from (18: golden retriever, lab, beagle, dalmatian, husky, shiba, corgi, tuxedo, tabby, Siamese, ...), then the BODY (7 looks: dog, spotted dog, spitz, spotted spitz, cat, tabby, pointed cat), SIZE, PUPPY / KITTEN (grows to its size in a few days), COAT and ACCENT (18 colours each, from cream to PURPLE HAZE), the traits SMART / HYPER / FRIENDLY and a name. HOUSEHOLD > PETS: the card, RESTYLE, RENAME, GIVE AWAY.
- **Needs:** FOOD, BLADDER, ENERGY, FUN and LOVE, per game minute (`petMinute`).
- **Free will** (`petDecide`): wanders, follows you (friendly ones), begs at you or at the fridge (a household Sim with nothing on feeds it), sleeps on rugs and next to beds and sofas (longer at night), the zoomies (hyper ones), barks at the cops, runs to greet visitors.
- **Accidents are a roll, never automatic** (`petAccident`): a pet that has to go goes outdoors if it can reach the outdoors. If not, it MAY have an accident (about 40% untrained, down to about 10% fully house trained, more when bursting): a puddle (R next to it: MOP IT UP), or a dog next to someone may lift its leg on them (your hygiene drops). Otherwise it holds on and whines at the door.
- **R next to a pet** (pie menu): PET / SCRATCH CHIN, CUDDLE, PLAY FETCH / DANGLE A STRING, TRAIN A TRICK (5 each; SMART and LOVE set the odds, a failure is a joke), DO A TRICK, FEED §5, LET IT OUT, HOUSE TRAIN, SCOLD, SHOO, ABOUT.
- **Art:** `tools/make_pets.py` ray-marches little 3D models (spheres, ellipsoids, capsules) in the room's 2:1 view: 7 looks x 3 sizes x 2 views x 9 poses (stand, walk 1 and 2, sit, lie, sleep, eat, happy, pee), 32 x 32, 4bpp (`source/petart.h`, about 84 KB of ROM). Coat colours are not in the art: pets share OBJ palette bank 7 (outline, eyes, red, then 4 coat colours per pet) and the coat indices are moved per pet as the tiles are loaded (`petUp`).
- **Hardware:** OBJ VRAM slots 14 and 15 (pets never go to the prison, whose crowd borrows them), OAM entries merged into the household's depth order, the shadow / balloon / puddles drawn into the picture band by band like a Sim's.

## The green: grow, smoke, sell, the dispensary (weed.h)
Grown-ups; teens only with OPTIONS' teen pipe switch (`pipeOk`), and at **three times the risk** when they sell. The dispensary never serves anyone under grown-up ("21 AND UP  NICE TRY KID").
- **GROW PLANTER** ('u', BUY > HOME, §350), drawn by code. R next to it: PLANT SEEDS, WATER IT, CHECK ON IT, TALK TO IT, HARVEST, CLEAR THE POT. Every two game hours a watered plant drinks and may grow a stage (SPROUT, GROWING, FLOWERING, READY); a dry one may wither. A thirsty plant blinks a blue drop; a ready one sparkles in its strain's colour. The plant lives in the tile's wallpaper byte (`wallMap`, unused on a non-wall tile: bits 0-2 stage, 3-4 water, 5-7 strain), so rooms, slots and floors carry it with no new storage. Slots now accept any byte in that plane; wall tiles with a byte past the wallpapers are reset on load (`slWallSan`).
- **Strains** (8): BORE KUSH, PURPLE HAZE, SOUR DIESEL, GRANDDADDY BORE, NORTHERN LIGHTS, GELATO, OG BOREDOM, WEDDING CAKE: potency, yield and street price each. Harvests grow with the GROW skill.
- **Stash** (grams per strain, seed packs, GROW skill, grams sold): SRAM `WD_OFF` 7440 and the player save's 'W' chunk.
- **Smoke:** YOUR ACTIONS > FUN > ROLL ONE UP: a gram of your strongest, CHILLED OUT (longer for stronger strains), the munchies. GUMMIES from the dispensary kick in later, and hard.
- **Sell:** at the DISPENSARY (legal, 60% of street), SELL A BAG to a neighbour who drops by, or YOUR ACTIONS > FUN > SELL ON THE CORNER away from home (pays 150%, a few buyers, each one a roll that somebody calls it in: `copCrime`, and enough heat brings the cops).
- **The DISPENSARY:** a new community lot type (CT_DISP, "GREEN BORE"): green tile room, a glass counter ('&') of jars with a blinking green cross, lava lamps, beanbags, a show plant. The phone's CALL A CAB offers it, and makes one if the town has none. The counter: PRE-ROLL, AN EIGHTH of the strain of the day, SEEDS, GUMMIES, SELL YOUR HARVEST, ASK THE BUDTENDER.

## Voices are people (VOICE look, voxSay, voxDuo)
- **VOICE** (creator, under GENDER; look `LK_VOICE`, person format 17, household 'HD'): BY GENDER, MALE (the clips as recorded) or FEMALE (the same clips sped up about five semitones, the Missy Elliott trick). Share codes: a Bore whose voice is BY GENDER still gets a version 'A' code (old codes and new ones match); one with a voice set gets a 'B' code.
- **Every clip has a speaker** (`voxSay(uid, clip)`): the effect voice plays at that Sim's own pitch (`voxPitch`: VOICE or gender, age: babies squeak, elders a touch lower, a little of their own from their look, a little of their mood) and from where they stand (`voxPan`: gently left or right). The mixer's step and left / right gains are per clip now (`sfxStp`, `sfxGL`, `sfxGR`); IWRAM went down 32 bytes.
- **Both sides of a social talk** (`voxDuo`: a line, then the answer in the other Sim's voice): a joke that lands gets a laugh, one that does not (`joke_not_land`) gets a pity laugh (`laughing_small_or_not`) or a NAH; a flirt gets flirted back or shut down; BE MINE and the proposal get the serenade and then the answer; fights get the challenge and the angry reply.
- **Neighbours who drop by can say no now:** a joke lands about 55% (+ CHARISMA), a compliment 75%, a chat or high five 85%; a flat one says so (DID NOT LAUGH, LEFT YOU HANGING ...).
- **The right clip in the right place:** ROLL ONE UP is the lighter, the inhale and the cough; a gummy kicking in is laughter and then "I'm hungry"; a harvest is a yahoo; a snitch or a pet's lifted leg is a shriek; the dispensary carding you is a disagree; pets get laughs, cheers and groans.

## Non-music audio, compressed (the music is untouched)
- **Nature beds: BLOCK DPCM** (`tools/encode_ambience.py`, like the SNES's BRR): 16-frame blocks, a header byte (shift 0..5 and delta-or-plain for each side) and 4-bit samples. 1.96 MB of 8-bit stereo PCM became 1.04 MB (`source/sfx/amb_*.abd`; the `.raw` files stay as the source). Error about 0.8 of an 8-bit step RMS (wind is lossless), better than IMA ADPCM at nearly its size, and the decoder (`ambChan`, IWRAM ARM) is a few instructions a sample with no tables: one channel at a time so it stays in registers (the stack is in slow EWRAM). Snapshots every 2048 frames keep the random start of a bed. Played from the same start, the new and old beds match (correlation 0.96, same level).
- **Effects and voices: silence trimmed** (`tools/trim_sfx.py`): every clip that started late is encoded again from 24 samples before its sound (most were 10-40 ms late; DISAGREE waited half a second), long quiet tails are cut. 420 KB to 406 KB, and every reaction is immediate. Run it again after `tools/encode_voices.py` or `encode_sfx.py`.
- ROM: about 0.95 MB smaller in all.

## Big towns (SMALL to HUGE)
- **A size per town:** PLAY > NEIGHBORHOODS > SELECT (a new neighborhood) asks the style and then HOW BIG: SMALL 24 x 24, MEDIUM 32, LARGE 40, HUGE 48 cells (a cell is 4 x 4 room tiles). Up to **48 lots** a town (was 16).
- **Districts** (`nbDistricts`): the land past the first 24 x 24 gets streets every 12 cells and is filled with lots, a cell apart: homes on tree-named streets (ELM 2, BIRCH 4 ...) and, about one in four, a public place, the kinds in turn (park, dispensary, skate park, lounge, plaza, arms shop). A HUGE suburb comes out with about 45 lots.
- **The town screen:** the whole town fits at once (a big town at half scale), then the town menu's ZOOM steps to MEDIUM (big towns) and CLOSE, both following the cursor. NEW LOT offers every kind of place.
- **Saving ('TWN2'):** the header, the size, only the cells used, every lot and roof (`nbPack`): one slot for a small town, two for a big one (`nbSave` finds a run, moves the town when it grows past its slot). An old 'TWN1' town (24 x 24, 16 lots) loads as before and is saved as 'TWN2' from then on. Tested: an old town loads and draws the same; a LARGE town comes back byte for byte.

## Places with things to do (venues.h) and towns that grow
- **Fifteen new kinds of community lot**, each with its own room, counter and menu: TACO BORE (CRUNCHY TACO, BORE-RITO SUPREME, LOADED NACHOS, BAJA BLAST-OFF, THE MUNCHIES BOX, FOURTH MEAL after 6 PM, WORK THE DRIVE-THRU), GYM, ARCADE, NIGHTCLUB, GROCERY, BANK, HOSPITAL, CAFE, BAR, SALON, PET SHOP, LIBRARY, CASINO, CINEMA, POOL. About 65 actions in one table (`vAct`): a price (or pay), what it does to your needs, a skill, how long it keeps you busy, grown-ups only / after 6 PM, and a SPECIAL: munchies (food is worth three times as much while CHILLED OUT: THE MUNCHIES DEFEATED), adopt a pet, a movie (the TV clip), a bet (tickets, slots, blackjack, investing), patched up, a new hairdo (the look changes and the sprites are baked again), a shift of work (pay grows with the skill, one shift every two game hours), rob the bank (a roll: the cash and the cops, or just the cops), groceries for the house, pet food, toys and grooming.
- **The counter** is one tile ('@') drawn by code in the venue's colours with its own sign (a taco, a dumbbell, a flashing screen, a disco light, a red cross ...); the town map draws each venue as a building in its colours. `venueBuild` lays the room out (wallpaper, floor, props round the walls) when the lot opens. The shop counters ('g', '&', '@') are counters to the slot checker now, so a lot saved with one loads again.
- **Getting there:** CALL A CAB > SOMEWHERE NEW lists every kind of place the town has none of; the cab finds land for it. Big towns' districts build them in turn.
- **GROW THE TOWN** (town menu; the cab does it by itself when it needs land): 8 more cells each way, up to 48: the streets that reached the old edge go on, new districts and trees fill the new land.

## Skating 2: ramp physics that work (ramps.h, lifeStep)
Measured in the emulator before the change (a test course: one ramp across a flat strip, the skater pushing from standstill), the old ramps were broken in five ways: a quarter pipe with a wall behind it (the usual way to place one) never went vert, you slammed into the wall at the top and lay there 2.5 s; without a wall it threw you back with an eighth of your speed; a kicker launch was capped below a flat-ground ollie; ramp heights came in whole pixels, so climbing was lumpy; and a clean landing from big air still hurt. Now:
- **Exact surfaces.** `surf8` / `rampH8` give ramp heights in 8.8 px (the quarter pipe's curve runs smoothly through the middle of each eighth of `qpH`). The skater's height follows them; everything else still uses the whole-pixel `surfH`.
- **Slopes keep your energy.** Rolling, `speed^2 - F_SLOPE x height gained` (8.8 px): up a ramp you slow, down one you speed up (to `F_SPD_MAX` 620). Run out of speed going up and you roll back down. Stand still on a slope and it rolls you down. Down a ramp's face the board stays on it however steep (only off a real ledge do you drop).
- **Lips launch you.** Leaving a kicker or launch ramp over its lip: `vz = speed x lip slope x F_LIP_K / 1024` (a launch ramp's 18 px counts as 15). At top speed a kicker gives about 26 px of air above its lip, a launch ramp about 36, a 3-tile long kicker about 11 above its 24 px top. An ollie on a ramp adds the board's climb to its pop.
- **Quarter pipes go vert.** Over the lip (on the ground, or in the air: no sailing over the wall behind it) you go straight up (`F_QP_LIFT`, about 40 px above a 24 px lip at top speed); only sideways movement along the lip carries on. You come down onto the pipe facing back down it, at the speed you went up with, and the roll down gives back what the climb took. Two pipes facing each other make a halfpipe: 65, 58, 52, 44 px peaks without pushing.
- **Landings and bumps.** A clean landing on the board only hurts from a real height (over 72 px; sketchy 48); the shriek starts at 72. Falling onto a ramp catches you up to 10 px short of its top. Skating into a wall at full speed is an OOF and a stop, no longer 2.5 s down.
- **Coasting** rolls about twice as far (speed/512 a step plus 1 every 8th).
- **Walking**: the life-stage pace (a child at 80%, an elder at 70%) and the slower screen diagonals had slipped into a comment in `feelWalk`; they work again.

## Your skateboard: buy it or find it (board.h)
Nobody hands you a board on every lot any more (the old pickup beside the arrival is gone from every town lot, house lots included). You **own** one or you do not (`bdOwn`: 0 none, 1 a board, 2 a pro deck), saved in SRAM (`BD_OFF`) and in your player save (chunk `'O'`).
- **Buy one** at the new **SKATE SHOP** (a venue: A COMPLETE BOARD §120, A PRO DECK §450 for a touch more speed and pop, WATCH SKATE VIDEOS, GRIP TAPE ART, WORK THE REGISTER). New towns get one early in their districts; an older town gets one from the cab's SOMEWHERE NEW.
- **Find one**: every PARK, SKATE PARK, PLAZA and OLD TOWN hides a board in its most out-of-the-way spot: the walkable floor tile farthest from where you arrive (a breadth-first search when the lot opens). Nothing marks it until you are within two tiles, then it glints. Walk over it and it is yours. Once you own a board the hidden ones are gone.
- **Only where a board belongs**: house lots, parks, skate parks, plazas and old town. Not in the shops, restaurants, gym, bank, hospital, cinema, casino, salon, library, pool, lounge, dispensary, arms shop, spaceport, dojo, skate shop or prison: L says NO SKATING IN HERE (and without a board: THE SKATE SHOP SELLS THEM).
- **Who has one**: a new life starts without a board; SKATE LIFE starts with Dex's. A life or player save from before owned boards keeps one (it had one).

## BOREAGOTCHI!'s mode: THE HANDHELD (gotchi.h)
A keychain egg with a 32 x 16 dot LCD (each dot 4 px). Open it from EXPANSIONS > BOREAGOTCHI! > THE HANDHELD (main menu or in your life), or YOUR ACTIONS > FUN > CHECK THE BOREAGOTCHI once it has hatched.
- **The blob**: EGG, BABY (BLOBBY), CHILD (BORELET), TEEN (ANGSTY BORE, or SLOUCHY BORE after 3+ care mistakes), ADULT (SUPER BORE with few mistakes and 50% discipline, CHILL BORE when snacks outnumber meals, SLOB BORE otherwise). It hatches after 20 ticks; teen at 240, adult at 1440 more.
- **Needs**: HUNGER and HAPPY (4 hearts), DISCIPLINE, WEIGHT; it poops after eating, gets sick when the poop sits, sleeps at night (turn the LIGHT off). The ATTENTION icon lights when it needs something; 15 ticks unanswered is a CARE MISTAKE. Sometimes it calls for nothing: SCOLD is the right answer (discipline +25%). Badly neglected (no hearts, sick, 12 mistakes) it goes back to its home planet and a new egg comes.
- **Icons**: FEED (A MEAL / A SNACK), LIGHT, PLAY (WHICH WAY?: guess where it looks, 5 rounds, 3 to win), MEDICINE, CLEAN, STATS, SCOLD, ATTENTION.
- **Time**: a tick every half second in your hand and every game minute while you live your life (simMinute), so it grows while you play; a needy blob BEEPS now and then.
- **Saved** at `GO_OFF` (20 bytes) and in the player save (chunk `'H'`). The pack's missions read `goStage` and the `GA_` events.

## The base game's ten missions (expand.h, the BORE pack)
First on the EXPANSION PACKS shelf (the `B` cover) sits the base game itself: ten missions, one for each thing the game does, each staged by a scenario so it feels like an event and not a checklist. They open one after the other and pay like the packs' missions (§500 to §1500); done bits live in their own four-byte block (`BM_OFF` 7556).
1. **MOVING IN** (build and buy): a housewarming grant of §1500 lands; buy three things, make a room look great (the till fires `QE_BOUGHT`).
2. **DROP IN** (skating): a board if you have none, and a kicker and a quarter pipe set down on the first clear strip of your yard, yours to keep; catch air, land three tricks, land a combo.
3. **TACO TUESDAY** (the town): a crunchy taco, a lift at the gym, a cabinet at the arcade (the venues are placed in town if missing).
4. **ICEBREAKER** (the pie menu): three neighbours knock at once; a joke, a high five, a friend.
5. **SPARKS** (romance): the same knock; flirt, a first kiss, fall in love.
6. **NINE TO FIVE** (the career): the bills take §150; work a shift, ace one, get promoted.
7. **GOOD BOY** (pets): the pet shop, adopt, teach a trick.
8. **FIGHT NIGHT** (fights): a challenger comes (the BORTUA scenario, a purse per win); the gym, a parry, beat them.
9. **OPEN HOUSE** (the neighbours): the knock again; have one over, order food for everyone, somebody moves in.
10. **THE GREEN THUMB** (the green, grown-ups only): two seed packs in the mail; harvest, the dispensary, sell some (`QE_SOLD`).

## BORTUA FIGHTER's mode: BALLZ MODE (bortua3dcore.h, bortua3d.h, tools/test_bortua3d.sh)
The same ladder of nine, fought in real 3D, in the spirit of Ballz (1994): every fighter is 21 shaded balls (a dark rim, the body, a lit patch) hung on a small skeleton and drawn far to near into the screen buffer with plain rectangles, no sprites. EXPANSIONS > BORTUA FIGHTER > FIGHT MODES asks ARCADE MODE (2D, bortua.h) or BALLZ MODE (3D); both count wins and the champion record (`bfWins`, `bfChamp`).
- **The ring is round and the fight is too**: positions are millimetres on the ground (x, z, y up), a fighter's yaw is 0..255. Blows have a reach and an ARC, so a fighter who steps sideways is not hit by a straight jab; guard covers the front only; throws go through guard but not a jump; a blow that lands while they wind up is a COUNTER, blows that land in their stun are a COMBO; a blow can carry you over the edge (RING OUT: you fall).
- **Controls**: D-pad moves; A punch, B kick, A + B up close a throw, L jump (A / B in the air: jump kick), R guard, forward + A the BORE PALM, back + B the SPIN KICK; START pauses, SELECT changes the camera. Options (INPUT page): BALLZ CAMERA = SIDE (square on, you on the left) / CHASE (over your shoulder) / HIGH (the whole ring); BALLZ MOVEMENT = SCREEN (the pad as the screen sees it) / ORBIT (up closes in, down backs off, left and right circle them).
- **Poses**: twelve key poses (stance, guard, jab, kick, palm, spin, throw, hit, jump, win ...) blended by the move's frames, plus a walk cycle from the movement; a K.O. rolls onto its back, a throw tumbles. The AI blocks what it sees coming, circles, pokes, jumps in and throws; the ladder's `d` sets how often.
- **Speed**: the fight runs on the timer in 60 Hz steps, a picture is worked out between vblanks (about 20 a second): a slow picture costs smoothness, never fight speed. The floor is one row-pair of spans per line (every pixel written once), the balls are `discLut` (main.c, IWRAM) from a half-width table, the depth sort moves indices, projection does one division a ball.
- `tools/test_bortua3d.sh` (a PC test of the pure core): maths, reach / arc / guard / throw / K.O. / ring-out cases, and 60 AI fights with the camera projecting every ball.

## BORTUA FIGHTER's mode: ARCADE MODE (bortua.h, tools/make_bortua.py)
One on one on a ring at sunset over the sea, best of three, a ladder of eight and the chrome boss BORAL. Open it from EXPANSIONS > BORTUA FIGHTER > ARCADE MODE, or the cabinet at an arcade.
- **Pre-rendered 3D** (the Donkey Kong Country trick): `tools/make_bortua.py` builds each fighter out of capsules and ellipsoids, ray casts every frame of every move exactly (key light, rim light, a shine, three dithered shades a material, outlines), and paints the arena. 3 bodies (STANDARD, HEAVY, SLIM with a ponytail) x 3 seats x 93 frames, 64 x 128 each (`source/art/bortua_fighters.bin`, 3.4 MB of ROM); `source/bortuaart.h` says where each move starts, how far each frame reaches (the hits are measured off the renders) and where its root is. Re-run it after changing a pose or the arena; `sheet BODY ANIM ...` renders a few for a look.
- **On the GBA**: the arena is a 240 x 160 picture in ROM; each fighter is two 64 x 64 hardware sprites in its own palette, mirrored to face left, its tiles copied in only when the frame changes. See-through shadows, hit sparks (blue on a guard), a hit stop and a screen shake on big blows, a white flash and slow motion on a K.O., a draining red damage trail on the bars. The CPU only draws the HUD and the words, so it runs at 60.
- **You**: your Bore's skin, hair, top and bottom colours (bare tops and bottoms for grown-ups only, as everywhere), SLIM if a woman, HEAVY if heavy, and your seat: none if the BUTT switch is off (or a child), ROUND, or BIG at the top of BUTT + BUTT WIDTH.
- **The jiggle**: a fighter with a seat jiggles now and then: landing a jump, shaking off a hit, standing about.
- **THE MOON** (hidden; grown-up Bores only: a teen or a child never moons and is never mooned): UP UP DOWN DOWN LEFT RIGHT LEFT RIGHT B A in a fight arms it for the arcade session (a tick, nothing more; with the debug code already on it is armed from the start). From then on about one round in 128 has a moon in it (rolled at each round's start and again when the code goes in), yours or theirs: super rare on purpose, a few in a lifetime of play, the burst maybe once. The fighter turns round, drops their pants and moons the room. Bare or in underwear is a coin flip each time (white, pink, red, sky blue or gold). It ends one of four ways, a quarter each: a wiggle; a slap and a bounce; the TOOT (they freeze, it slips out, the cheeks shake, a green cloud drifts up, the screen shakes, pants up in a hurry; `tools/make_bortua_sfx.py` makes the sound, `SFX_TOOT`); or the HELIUM (side on, a little tank comes out and the hose goes to the mouth or, a coin flip, the back way; the belly balloons like a beach ball, then it all comes out in one shaking TOOT, they go red (and stay red for the rest of the match), and every voice, sound and note of music is a squeaky fifth higher for the rest of the match: `audHe` in main.c pitches the sample songs, the chip loops, the streamed songs, the effects and the voices). One helium moon in three goes too far: the belly keeps swelling (the seat with it, the head riding up on the ball) until they BURST: a flash, a bang, bits everywhere, a puddle with the head and the shoes in it (the burst frames are coloured by a blood palette). A burst fighter loses the round and the match on the spot, after the send-off: WHAT THE FUCK JUST HAPPENED??? in big wobbly comic letters (`bortuawtf.h`: 26 sprites, rainbow colours cycling, a jitter every frame) and a fade to black. When the pants come down the other fighter recoils (MOONED!, an opening; a TOOT holds them longer); hit someone mid-moon and it counts double (SPANKED). Moon a fighter and they pay you back; a fighter who wins a round once in a blue moon moons you anyway. None of it happens until the code has been put in during this arcade session.
- **Saved** at `BF_OFF` (wins, BORTUA CHAMPION) and in the player save (chunk `'A'`).

## THE CATALOG: 200 more things to buy (catalog.h, tools/make_catalog.py)
BUY has 18 new tabs after the classic ones (CHAIRS, SOFAS, BEDS, TABLES, DESKS, STORAGE, LIGHTS, PLANTS, KITCHEN, BATH, TECH, ART, OUTDOOR, KIDS,
SKATE 2, GROWN-UPS, SEASONAL, MISC): 200 items, 407 baked sprites (the ones that turn have four). The tab row scrolls so the picked tab stays
in view; GROWN-UPS (bong, hookah, keg, slot machine ...) only shows for grown-ups (pipeOk, like the green).
- A catalog item is a LOOK. The tile keeps an ordinary map character (a chair is 'h', a sofa 'C', a bed 'S', a fridge 'F' ...), so sitting,
  sleeping, eating, the room score, the AI, walking round it and every save all keep working; only the picture is new. The look rides in the
  tile's wallMap byte (the wallpaper only on wall tiles, the plant on a GROW PLANTER): CAT_WP0 (55) + id, so it is saved, undone, kept with
  the floors and put in a house slot exactly like the wallpaper, with no new save format. catIdAt(x, y) reads it (and asks the look to be an
  item of the tile's own character, so a stray byte never dresses a door as a chair); catDraw (items.h) draws it, with itemFacing for the
  ones that turn. mapPlace clears the byte on every item tile it writes (a window keeps its wall's paper).
- Prices: catTab[].price with BUILD COSTS on; selling gives half. The same character with another look is a purchase too. A look keeps the
  REWARDS lock of what it behaves as (a FOUNTAIN is an aquarium). A lot's value counts the looks' own prices (nbValueLive).
- The art: tools/make_catalog.py builds every item from textured boxes (the make_skate_items.py model: Mat textures, Box list, nsh outline)
  and writes catalogart.h (host-only), catalogbake.h (the bakeOne lines), catalogids.h (CAT_N, CAT_SPR_N) and catalog.h (catTab: name,
  character, price, sprite, turns, category, swatch colour). Then sh tools/bake_items.sh bakes source/itemrom.h as ever (V_CAT0 ..).
  drawObj's painter table grew to 40 boxes. Every item sits in one tile and keeps z1 <= 28 so its back corner stays on the 21 x 38 canvas.
- Generated houses (housegen.h hgLook) give one piece in three a catalog look, never from GROWN-UPS, so the lots differ more; the venues
  (venues.h venueLook) dress their props to fit: TACO BORE gets bar stools, a pink flamingo and a neon arrow, the arcade real cabinets, the
  casino slot machines, the gym a weight bench and a glass shower, the library tall bookshelves and computer desks, and so on.

## Crystal-clear sound: the DMA re-point that cannot click (irqMain, audStart)
The crackle came from the way the sound double buffer was turned over. At every vblank the interrupt stopped timer 0 (the sample clock) and the
two sound DMAs and started them again at the next buffer's first sample. Whatever samples the FIFO had already fetched past the buffer's end
were then fetched again, and the FIFO's fill level drifted a little with each frame's interrupt latency until a whole 16-sample chunk repeated:
a sawtooth pushed through the mixer in a test build skipped 16 samples every 0.28 s, in the title, the menus, play and the loading screens
alike. And one DMA of the whole picture (present) held the CPU, and so the interrupt, for up to 80 lines: a 100-sample click in the menus and
the builder every time it crossed the vblank.
- **Timer 0 never stops.** Timer 1 counts its overflows: the samples played. At the vblank the interrupt reads it, works out where playback
  is in the ring of the two buffers and where the FIFO will fetch next (16 a chunk, 16..32 ahead of what plays), and re-points the DMAs to
  exactly there. However late the interrupt comes, nothing is replayed or skipped. A third buffer holds a copy of the first, so the DMA reading
  on past the end of the second (the ring's wrap, before the vblank re-points it) finds the right samples.
- The clock starts 6 lines before the blank (8 samples), so a buffer's edge and the FIFO's 16-boundaries fall midway between vblanks; within 2
  samples of a boundary the interrupt waits it out before re-pointing, so the re-point never races a FIFO request.
- The full-picture copies (present, uiPresent, edPresent, edCopyRows) go 4 rows a DMA (about 2 samples of sound each).
- Proof: tools of the test rig put a 256-sample sawtooth into the mixer and record mGBA's output; every cycle must be 462.0 samples at 32768 Hz.
  Before: 3.5 bad cycles a second everywhere, 7.7 in the builder. After: 0 in the title, the menus, play, the builder and a lot load.
- The nature bed is not mixed under a loading screen (a fifth of the CPU while the Sims bake).

## Faster: the walk, the lot change, the Sims' bake (SUPER GBA pass 1)
Measured in mGBA with the game's own load counter (PERFORMANCE INFO) and time-weighted profiles (emu proft / proflr).
- **Walking indoors: 216% -> 143% of a frame** (20 -> 29 fps). The wall drawers (drawWall, wallFloorDraw, wallAtR, wInAt) run from the
  IWRAM overlay the room pass already uses; isWallCh / isWinCh / cellAt / rotXY are inlined for real; a window's columns are computed once
  per hour phase (winColT) instead of once per column per frame; the wall segment's column loop has no branch per pixel; floorTile and
  wallFloorDraw touch only the diamond rows that reach a thin strip (rowMaxT); the nature bed decodes both channels in one pass with its
  numbers in a struct (they were stack arguments GCC reloaded every sample); a long note's marquee moves 2 px every other picture.
- What a walking frame is: the camera moves 1 px a frame, so livePatch scrolls VRAM by DMA (about 58k cycles, the bitmap's own price) and
  redraws a 1-px strip plus the player's 27 x 36 rectangle; the strip alone touches 65 floor tiles, 30 wall segments and 71 band scans.
  The player stays CPU-drawn (walls and furniture in front must cover him), so 60 fps while scrolling would need a different renderer.
- **A cab ride: 12 s -> 7 s.** houseSave compares the house with what its slot holds in the same pass that counts it, and leaves the save
  chip alone when nothing changed (it erased and programmed 3-4 slots every ride); flPlaneAt / flBlankV divide by MW as a multiply;
  bakeKey hashes only the two options the drawing reads (it hashed them all, so any option change baked the whole household again on the
  next lot); drawEars steps once per run of samples on a pixel with per-row oval bounds (byte-identical sprites, 5x quicker: the ears were
  a fifth of every bake).

## The commercial (assets/trailer/bore_commercial.mp4, tools/make_trailer.py, tools/trailer/)
A 65-second late-night TV spot: "ARE YOU... BORED? GET BORE." Captured headlessly from test builds (every frame + the sound), cut with cards
in tools/make_trailer.py (the SCENES table: clip, first frame, seconds, cards), given the old-tube look (4:3, scanlines, bleed, a rolling bar,
jitter, barrel, vignette, channel-change static, the set clicking off) and muxed by ffmpeg. The scenes: the title, the acid menu, the creator
("ALL THE GENDERS. AND A BUTT SLIDER."), a day at home, THE CATALOG ("GOLD TOILET $5000. BONG $150. PRIORITIES."), the dispensary ("GROW YOUR
OWN TOMATOES* / *NOT TOMATOES"), the cab to TACO BORE ("LOADING... GO GET SNACKS"), the skate park, the pets ("ADOPT A DOG. FORGET TO FEED
IT."), the TOUKEBOX ("NOW WITH 100% LESS CRACKLE"), BORTUA FIGHTER's moon and the helium burst with the game's own WHAT THE FUCK JUST
HAPPENED??? ("RATED M FOR MUNCHIES"), and the end card ("IT'S LIKE LIFE. BUT WITH A SAVE BUTTON." / "ONLY $69.99*" / "CALL NOW
1-800-GET-BORE" / "*we don't sell it. it's free. it's a github repo."). tools/trailer/README.md has the pipeline.

## THE BUILD BATCH: 200 more build-mode things, and POOLS (floorart.h, wallpapers.h, winSt, the FLOOR tool)
- WHAT   65 floors (carpets, woods, tiles, stone, outdoor grounds, specials, the POOL EDGE and 4 waters), 37 wallpapers and 12 FENCES
         (wallpapers.h), 12 window styles, 12 doors, and 82 catalog items in 7 new BUY tabs (DOORS, WINDOWS, POOL, BEACH, GARDEN, TREES, YARD):
         282 catalog items now (tools/make_catalog.py). Plus the features below: 200-odd things, the same as the #76 batch.
- FLOORS   flTex moved to floorart.h, shared with tools/gen_fltab.c (which pre-samples them into fltab.h: no more second copy). NFL is 80.
         FL_AIR (15) stays where the saves have it: it is a placeholder entry the picker skips (flHidden / flStep). Floors past 15 broke two
         4-bit packings: undo keeps the floor in its own byte now (udRF), and the floor pieces under the walls use 8 bits a quarter (wFq is
         u32). FL_BWALL moved to NFL. The picker's 5 swatches step over the hidden ones.
- WATER    the last 8 floors are 4 waters in pairs (two frames each, PN_WAVE / PN_WAVE2); roomFloors shows the frame of the moment (wavePh,
         flipped every 32 steps with a liveInvalidate, only on a lot that has water: wHasWater from wFqBuild). The FLOOR tool with a water
         picked DIGS A POOL: the water costs POOL_COST a tile (BUILD COSTS on), walls are skipped, and the POOL EDGE is laid all round it
         (eApply). Ground floor only. SWIMMING: the player in a water tile (lswim) is slow (5/8), cannot hop or ride (the board comes off with
         a SPLASH), gets cleaner every 16 steps and a little tired, chills; the picture is clipped at the waterline 6 px lower with ripples
         (drawPlayerNow). Sims and pets never path into water (hhWalk).
- WALLPAPERS   wpTex moved to wallpapers.h with wp2Tex after it: their numbers come AFTER the KHLVH set (NWP+NWX..), so nothing saved moves.
         gen_bakedtabs.py reads both tables and bakes wp2Tab / wp2Avg. The last NFENCE are fences: colour 3 is WP_KEY, see-through, and
         wallSegO leaves those texels alone (what is behind shows). The WALL tool builds a fence style as a LOW WALL ('w'): you can see and
         talk over it, hop it, and it keeps the look. texSwatch shows the key as dark.
- WINDOWS  one table, winSt[NWIN]: wall / frame / tint colours, the glass box, bars (a column mask, a row) and flags (sill, strip, round,
         arch, stained, shutters, dark). The 3 classic chars stay; the 12 new styles are catalog items on 'E' whose look byte picks the kind
         (kind 3 + its place in the WINDOWS tab). winColT is a 6-slot cache of kinds in view instead of every kind (4.6 KB).
- DOORS    catalog items on 'D' (rot: the leaf lies along the wall by itemFacing). Classic doors unchanged.
- THE LOOK BYTE   wallMap used to keep 55 + id, which capped the catalog at 200. It keeps the item's number among the items of its character
         (catTab[].lk; catChIdx / catChFirst / catChIds decode it: catIdOf), so the catalog can hold thousands. Room format 4; a format 3
         room is converted on load (slLooksOld). Windows carry a look too (isLookCh). catFind / hgLook / venueLook return the byte.
- POOLS IN TOWN   the COMMUNITY POOL venue digs a real 10 x 5 pool in its hall with a ladder, the diving board, loungers, a beach umbrella
         and the lifeguard's chair (venueBuild). Big MODERN and MANSION lots get a 5 x 2 pool in the front yard one time in two, with a ladder
         and two loungers (hgHouse: the yard is 3 rows deeper for it).
- MEMORY   EWRAM 236 KB (was 230): wFq +3.2 KB, winColT +2.3 KB, udRF +1 KB. ROM +1 MB of sprites (549 catalog sprites).

## OHIO HOE: VaninBlack's hyperpop drum & bass (tools/make_ohio_hoe.py)
- FROM   three sketches that sat in tools/: ohio_hoe.mid (the hook: an E6/9 stack with a C# - D walk under it, 4 bars), hsu1.mid (a 12-bar
         bass line in Eb minor, played a semitone up so it sits under the hook in E) and woover.mid (a stuttering E F G# figure and a few
         melody fragments: the builds; the F is bent to F#).
- SOUND  172 BPM two-step (kick on 1 and the "a" of 2, snare on 2 and 4, 16th hats with accents, ghosts, hat rolls and 64th snare fills),
         a reese and a sub on the hsu1 line, the hook on seven detuned supersaws, a pitched-up "vocal" (a vowel synth two octaves above a
         voice) singing the hook's top notes with an echo, the HOE (a vowel sliding down an octave at the end of every phrase), bitcrushed
         808s and glitch bursts in the break and the bridge, FM plucks arpeggiating the chords, risers and snare rolls into every drop, four
         bars of halftime trap in the middle of the second drop. 112 bars, 2:38, 20 instruments, 56 patterns.
- MIX    levelled in the emulator against the songs round it (drops at 0.10-0.12 RMS, the break at 0.07); the pan plan is ohio_pan in
         xm2gba.py (supersaws fanned wide, the arp ping-ponging, the HOE right). Genres: BREAKS and HOUSE stations. tools/studio_render.py
         knows the generator for the soundtrack render.
- REMAKE python3 tools/make_ohio_hoe.py, then python3 tools/xm2gba.py.

## BOREZIES!: a combat that mingles, and HORDE MODE (expand.h, horde.h, fight.h)
**The Borezies' fight, reworked.**
- A bite is a move, not a dice roll: the Borezie closes in to the edge of its own tile (a jab reaches 1.19 tiles, `fgReach`, as far as a bite does, `EX_BITE`), faces you, GROANS (the wind-up, 16 steps: your cue) and bites. **Hold L facing it: BLOCKED** (a quarter of the fun lost). **Raise the guard as the groan starts: PARRIED** (it reels, your next blow lands half as hard again, SPECIAL +100). A blow during the wind-up staggers it and starts the wind-up again. After any bite you cannot be bitten for 45 steps (`exIF`), so two Borezies never stun-lock you; the bite shoves you back a little (`exPush`).
- A knock-out DAZES a Borezie (about 2.5 s of stars) instead of getting it up at once; a dazed one is cured by any cheerful social (and cannot be hit): punch, punch, joke.
- Visitors that are hostile now show a health bar; `fgFind` weighs how squarely a foe is in front of you (the one you face wins over one a touch nearer to the side); the crowd walks at its own pace (`exHMove`: `exHSpd`, a pace counter, never onto a tile a crowd mate stands on) and re-plans when you have moved on.
- Four more kinds besides the Borezie: a FIDGETY BOREZIE (sprinter: quick, frail), a HEAVY BOREZIE (brute: slow, soaks blows, needs two cheer-ups), PATIENT ZERO (boss: soaks nearly everything, bites hard, needs four cheer-ups). `exHSpd / exHStg / exHCdT / exHArmT / exHBite / exHNeed` are the tables. The missions bring them in: mission 2 sprinters, 3 brutes, 4 faster sprinters, 5 PATIENT ZERO on the third arrival; the crowd grows with the mission (1, 2, 2, 3, 4 at once, `exHCap`).
- `TW_N` is 6 now (visitor places) but `twLim` (2) is how many are in use: only a hostile mode opens more, and never more than the household leaves free (`HH_MAX - hhN`).
**HORDE MODE** (opens when all five missions are done; BOREZIES! pack > HORDE MODE). Pack screen row 0.
- 100 WAVES or ENDLESS on your own lot. A wave is `3 + wave x 1.5 / 2 / 3` enemies (at most 48); the crowd on the lot grows from 2 by one every three waves up to HORDE SIZE (3 / 4 / 6). Spawning is `exHPend[k]` + `twWait[k] = 0` through the same arrival code as every visitor (a HORDE comes in through the entrances 9 to 26 tiles away, at double and triple pace from far off). Between waves: a supply drop (+30 FUN, +30 HEALTH), a bonus (250 x wave, +500 for a wave without a bite), and every five waves a PERK card (eight: THICK SKIN, IRON FISTS, CHEERFUL, SECOND WIND, SLOW-MO FOES, FULL CHARGE, BIG HEART, COMBO KING). Boss waves every ten (PATIENT ZERO, and a third fewer of the rest).
- Fists AND fun: a knock-out is a kill, a cure is a cure (it cheers you up). The score counts both, with a combo multiplier. Fun at zero costs a life (the crowd reels back, Fun back to 60); no lives, the run ends: results card, records saved.
- 14 mutators on the set-up screen (`hzoNm`): HORDE SIZE, ENEMY PACE, ENEMY TOUGHNESS, BITE STRENGTH, LIVES (1 / 3 / 5 / ENDLESS), HOW A FIGHT IS WON (fists or fun / fun only / fists only), TIME OF DAY (lock the clock), SPECIAL METER (normal / always full / none), BOSS WAVES, SUPPLY DROPS, NEEDS (frozen / draining), WHO COMES, WAVES GROW, START AT WAVE (1 / 10 / 25 / 50). Changed ones show gold; SELECT puts every default back. Endless lives or a later start make a PRACTICE RUN (no record). Wave scaling: +1.2 % pace and +2 % toughness a wave (capped +60 % / +150 %).
- The faces are the same every run (a seeded pick in `twPick`), so the bakes of a first horde in a session (about a second a place: 14 s for six) are kept for the next (0.1 s). The top bar shows `W12 L3 7` (wave, lives, enemies left) where the clock was, and the score replaces the trick score. Pause > STORY > GIVE UP THE HORDE ends it; walking off the lot (the cab) ends it too.
- SAVED at `HZ_OFF` (7524, 21 bytes in the free end of the handheld's block): flags (the hundred waves beaten), best wave and score for each mode, the 14 options. Not part of the player save chunks. `HORDE MODE` is horde.h (waves, perks, cards, set-up) plus the hostile visitors in expand.h.

**ARENAS** (arena.h, arenas.h GENERATED by `tools/make_arenas.py`, previews and text bitmaps in `docs/arenas/`).
- Six BITMAPPED maps, 40 x 40, one cell per tile: the tile (a wall, a catalogue item, open floor), its floor, its wallpaper / look byte, and a flag that says a barrel or canister may land there. CUL-DE-SAC (a suburban round, four roads in), THE WINCHESTER (a pub: bar, tables, a back room of kegs), THE LAB (corridor and side rooms), THE ARCADE (cabinets round a dance floor), THE SCRAPYARD (mud, a crate fort, bunkers), THE CAR PARK (bays, lamps, the mall front). Gates are gaps in the outer wall: the Borezies come in there (`hhFindExits`). The outer wall is never a see-through fence (behind it is the empty edge of the map).
- The maps are drawn in Python with rectangle helpers (`floor`, `box`, `hline`, `gap`, `put` a catalogue item by name, `zone` for where barrels may go) and packed as a table of distinct cells (`arSym`) plus 1600 cell numbers per map (`arCell`). Edit a map there and run the tool.
- RANDOMIZED BARRELS AND CANISTERS: `arScatter` sets each arena's count (`arCount`, 12 to 24) down at random from its own kinds (`arKinds`: oil drums, rain barrels, kegs, toxic barrels, red fuel drums, gas canisters, propane tanks, crates, coolers, cones), only on flagged cells whose eight neighbours are open floor (so one never shuts a passage), clear of you, your household, your pets and the start. A horde sets them down afresh in every breather between waves.
- Four HAZARD items in the catalogue for them (a 26th BUY tab, last so no old look byte moves): TOXIC BARREL and RED FUEL DRUM (looks 4 and 5 of 'O'), GAS CANISTER and PROPANE TANK (looks 6 and 7 of 'Y'). Generated houses never pick them. NOTE: new catalogue items need `tools/bake_items.sh` after `make_catalog.py` (their sprites live in itemrom.h); without it they draw as noise.
- STANDING ONE UP never touches your lot's saves: `arLoad` puts the ground floor away in RAM (4800 bytes, kept in the prison population's room `inmS`, which nobody uses outside a prison: EWRAM is too full for its own buffer, the stack lives at the top of it) and writes the bitmap into the live map. Nothing writes the live map to the SRAM room or a lot slot while an arena stands (the room builder, blueprints, cab rides are refused) and `nbStore`, the end of the life game and `arRestore` put the lot back first. A power cut in an arena leaves your lot as it was. Verified: the lot's tiles, floors and wallpapers hash the same before and after a mission and a horde.
- The change rides the cab's lot change (main.c: `arPend` then `prGo` 4 / 5, prison.h `prTransfer`, `prLifeSwitch` keeps needs and mood), after the cards have been read. `arAfter` resets the visitors' arrival clocks once `lifeInit` has placed everybody. In an arena the needs hold (a horde has its own NEEDS option) and no skate letters or tape are laid out.
- HORDE MODE's set-up screen has a MAP row (YOUR OWN LOT or an arena; A opens CHOOSE A MAP with a picture of each, `arPick` / `arThumb`). The pick is saved in the HZ block (byte 19).

**THE STORY MISSIONS.** The five BOREZIES! missions are now a story in five chapters (`XMS`: an arena and the pages told before and after, `in` / `out`, pages split by `|`), each played on its own map:
1. NIGHT OF THE LIVING BORED (your own lot): the neighbour at the fence. Cure one, tell a joke.
2. DAWN OF THE BORED (CUL-DE-SAC): the street went grey overnight. Cure 3, a high five, parry a bite.
3. SHAUN OF THE BORED (THE WINCHESTER): a cold pint and wait for it to blow over. Cure 4, hug it out, knock one out cold.
4. 28 BONGS LATER (THE LAB): FIND THE WHITE TANK (the only white canister, set down far from the start; the lab says FREEZING / COLD / WARM / HOT / BURNING; walking up to it is `QE_TANK` and a full special), cure 4, puff puff pass.
5. BORED OF THE DEAD (THE ARCADE): Patient Zero comes with the third arrival. Cure 5, BEAT PATIENT ZERO (`QE_ZERO`, his cure).
- The story reader (`exStoryRead`): the pages typed out on a chapter card (CHAPTER 2 OF 5, the title, the place), A fills a page then turns it, B skips the lot. A mission begun in this session tells its story before its card; a finished one its ending, then the next one's beginning. Loading a save mid-chapter puts you back on its arena without the story again.

## THE WATTERSONS and the cat parts (house.h hhFams, main.c buildLook / drawPointEars, sharecode.h)
A pre-made family of five from The Amazing World of Gumball, the 13th family: GUMBALL (12, a blue cat), DARWIN (10, an orange fish who grew legs), ANAIS (4, a pink rabbit), NICOLE (the mum, a blue cat) and RICHARD (the dad, a big pink rabbit). Ported from the `claude/loving-newton` branch (which had Gumball alone, bare furred): the children are dressed, as every child is (BARE is for grown-ups only).
- **Looks by name.** `HhPre` looks can name any slot (`[LK_HIPW]=SLV(2)`; `SLV(e)` is a slider notch -4..4 as a look stores it). `HhPre.tr` sets a personality by hand (25 points, like everyone's); all zeros means the star sign's, as before.
- **Five to a family.** `HhFam` holds five members; the family bin (`famPick`) fits five faces with the name pills in two rows, and the neighbours' visits (`nrMemPick`) pick from all five.
- **Towns keep their families.** `nbFamOf` still deals the first 12 families round a town exactly as before (`HH_NFAM0`), so no lot of an old town changes hands; the Wattersons (and any later family) take the lots where a family used to come round a second time, in big towns.
- **The cat parts**, in the creator for every Bore: TOON eyes (big white ovals with a tiny pupil; sprite 30, after every saved sprite id, so no saved face moves), a CAT nose (a pink triangle), CAT WHISKERS (three a side), POINTED ears (`drawPointEars`: a tall triangle on each top corner of the head in the fur colour, a lighter inner ear and a dark outline, scaled by EAR SIZE and lifted by EAR HEIGHT; the back view keeps the head furred), a LIGHT muzzle (the jaw in the LIGHT FUR colour), a CAT FUR tail (thin, curling up, in the skin colour) and LIGHT FUR body paint. LIGHT FUR is colour slot 9, the skin lightened four notches (`setColors`); the wallpaper colours moved up to 10.
- **Share codes** (`sharecode.h`): a Bore that uses one of the new picks gets a version `C` code (the new option counts). Every other Bore still gets the `A` / `B` code it always had (`scOld` keeps the old counts for them), so codes already written down stay the same and still load.

## ROM shrink: BORTUA FIGHTER's art, packed (tools/pack_fighters.py)
- The 837 pre-rendered fighter frames (3.4 MB) are stored as one GBA BIOS LZ77 stream per frame in `source/art/bortua_fighters.lz` (0.96 MB, 28%), lossless (`--check` unpacks every frame the way the BIOS does). The `.bin` stays as the source; `tools/make_bortua.py` runs the packer after it writes it.
- `bfTiles` (bortua.h) unpacks the frame straight into OBJ VRAM with `bfUnLz` (BIOS call 0x12, LZ77UnCompReadNormalWrite16bit) instead of a DMA copy. Same moment, same place, same pixels. The packer never uses displacement 1, which the VRAM version cannot do.
- File layout: `u32 index[N+1]` (byte offset of each stream; the last is the file length), then the streams, 4-byte aligned. `bfaFighters[n]` is frame n's offset.
- BORTUA FIGHTER's slot went from 4096 KB to 1280 KB, the two slots after it moved down, and `SLOTS_END` is 0x09C40000: every ROM (bore.gba, bore-base.gba, the creator demo's input) is 2.75 MB shorter (31 MB to 28.25 MB). The link's ASSERT says so if the pack ever outgrows its slot.
- Music, voices and effects are untouched.
- The six slots moved to the top of the 32 MB ROM (`SLOTS` 0x09BC0000 to 0x0A000000 in `tools/make_packs.py`, `tools/bore.ld`: `rom` is 0x1BC0000 long and `xprom` starts at 0x09BC0000). The base game's ceiling went from 24 MB to 27.75 MB; every ROM (bore.gba, bore-base.gba) is 32 MB again, up from 28.25 MB. To get a smaller file back, move all six slots down together, keeping the sizes and the order, and set `SLOTS_END` to the end of the last one.
- The three PLACEHOLDER songs are gone from `songs.h` (173 KB of ROM). The saved jukebox shuffle is re-rolled once because the song list changed size.

## Voices: the ghost scare and the move-in reactions

Eleven new clips (45.7 KB of ROM), made from m4a recordings with `tools/prep_voice.py` (8000 Hz mono 16 bit, 70 Hz high-pass, silence trimmed, peak 29,000: the spec of the clips already in `tools/voices_src`), then encoded by `tools/encode_voices.py` like all the others (4,096 Hz 4-bit ADPCM). The 43 older clips encode byte for byte as before.

- **Ghost scare** (`ghost_scared_male_1..4`, `ghost_scared_female_1..4`): recorded in BOTH voices and already sped up. Every older clip is recorded once, as the male voice, and `voxPitch` (house.h) speeds it up for a female voice. These take no second speed-up: `voxscare.h` (`vsPick`, tested by `tools/test_voxscare.sh`) picks the female takes for a female voice (VOICE: FEMALE, or BY GENDER with a female Sim) and the male takes otherwise, a non-binary Sim by uid, half and half, and divides the gender speed-up back out of the pitch (age, mood and the Sim's own bit stay). One of the four takes at random. In fx.h the scream REPLACES the wail (SFX_GHOST) for your Sim; if only a household member is near the ghost, the first of them screams. One scream a scare.
- **ASK TO MOVE IN** (townrel.h `nrAskIn`): a no is now said by the neighbour (`move_in_rejecting`, in their voice, it was your Sim saying NAH); a yes is the asker (`move_in_welcome_asker`) and then the new housemate answering (`move_in_welcome_asked`).
- Not built with devkitARM and not heard in the game: the clips were checked as numbers (length, peak, codec SNR 14 to 19 dB, the older clips run 16 to 30), not by ear on the cart.

## Debug menu: SOUND TEST

Pause, SELECT (debug code on), SOUND TEST. MUSIC lists every song in songs.h, the secret and locked ones too; SOUND EFFECTS lists SFX_BONK to SFX_KO and the TOOT; VOICES lists the 54 clips, and its top row (A) cycles the pitch they are said at (100 = as recorded, 133 = a female Sim, 116 non-binary, 130 baby, 94 elder). A plays, B goes back, and the cursor stays on the row you were on. STOP SOUND ends whatever plays. The lists make no tick or pop of their own (`menuQuiet`, `menuInit` in main.c's menu(): a clip being listened to is not cut when the cursor moves). The voice names come from `source/voicenames.h`, which `tools/encode_voices.py` now writes next to voices.h, so a new clip shows up by itself. `sh tools/test_sndtest.sh` compiles the menu code on the PC against the real voices.h and the real SFX list.
Not in it: the nature sounds (ambience) and the creator's loops. Not run on a cart.

### SOUND TEST, part two: creator loops and nature sounds

SOUND TEST (debug menu) also lists CREATOR LOOPS (every chiptune in chips.h, the secret ones too, started like creatorMusStart does but without the fade) and NATURE SOUNDS (the four beds of ambience.h: day, night, rain, wind, or AUTOMATIC to hand it back to the weather and the hour). The nature sounds are driven by the game's own `ambTick`, which only runs in play, so the menu calls it for 120 frames after a pick (the old bed fades out and the new one in, about a second and a half) and a new `ambForce` makes it choose the bed you picked; leaving the NATURE SOUNDS list (or STOP SOUND) clears it. They obey OPTIONS > AUDIO > NATURE SOUNDS: at 0 the test says so instead of playing. Indoors a bed is still dulled, as in the game. Not run on a cart.

## EP6 THE LAND BOREFORE TIME: the art pass (16 pixel cells, crowds of Nubbins)

The realm is drawn by the GBA's hardware tile background (Plan B): a realm cell is 16 x 16 pixels = 2 x 2 tiles. Everything in `source/kingart.h` is GENERATED: run `python3 tools/make_king_art.py` (the generator is `tools/kingart/`: `pix.py` canvases and lighting, `terrain.py`, `bld.py` buildings, `spr.py` giants, Nubbins, crowds, goods, smoke, cursor) and previews land in `docs/king_art/`. Never edit kingart.h by hand.
- **Terrain** is autotiled by quarters (`kingview.h`): water draws a beach, foam and shallows against land, roads join their neighbours, bridges lie along the road; grass, meadow, forest, rock and crystal pick a look by a hash of where they are, so nothing repeats in a grid. The water waves (a second tile frame every 24 frames).
- **Buildings** are 32 x 32 pictures of their own, each with its own palette bank (14 types, a building site, five stages of the castle). The light follows the realm's day (`kvDayTint`, every 8 frames: dawn, morning, afternoon, dusk, night); the text strip is darkened by the hardware window and blend, and its small anti-aliased text is turned into tiles with three tones and an outline (`khStrip`).
- **Giants**: four 32 x 64 giants with nine frames (down, side, up x stand, step, step) and a shadow, drawn as one hardware sprite. YOUR OWN BORE (giant 4) is made from the player's baked sprite (`kpBoreGiant`, kingplay.h): the 14 most used colours plus a dark outline, scaled up as far as the 32 x 64 frame allows, the right isometric views for down, sideways and up (the player is baked in four corners: 0 and 3 face the viewer, 1 and 2 face away).
- **THE PEOPLE** (`kingfx.h`, tests `tools/test_kingfx.c`): every Nubbin the realm counts (`S->pop`, up to `KS_POPCAP` 320: 40 houses of 8) is on the map. The carriers (at most 40) and the workers are single sprites with their loads; the idle rest are shared out: the tavern from dusk, the court at the crowned castle's gate by day, the homes' people in front of their doors (a quarter at night, the rest are indoors), and the founders at their camp. A place draws its count to within one face as THRONGS (26 faces, one OAM entry), a CROWD (13), GROUPS (5) and single pacing Nubbins, so a realm of hundreds costs a few dozen sprites. The whole plan, the giant included, is sorted by the bottom of each sprite (nearer = on top), the cursor goes last.
- Sizes: the EP6 pack is 59 KB of its 768 KB slot; the art is ROM only (it is copied to VRAM when the map is shown), no EWRAM.
- Not run on a cart.

## INPUT > DIAGONALS: 8 WAY / 4 WAY

OPTIONS > INPUT has a new row, DIAGONALS (`XO_DIAG`, opts.h). 8 WAY (the default) lets two D-pad keys make a diagonal; the on-foot diagonal pace is now 7/8 (was 3/4) so a screen diagonal is as quick on the screen as walking sideways. 4 WAY never makes a diagonal: of two directions held at once, only the one pressed last counts (`padTrack` once a frame, `padFour` on the two axes). It applies to walking (`feelWalk`), aiming (`wpAim`, so the fights and weapons too), the room editor's cursor, the neighbourhood cursor and the giant in THE LAND BOREFORE TIME. Skating keeps its own steering (left and right turn, down brakes). `tools/test_diag.sh` tests the logic.

## EP6 THE LAND BOREFORE TIME: playability (goals, advisor, help, sound, sixteen missions, bigger realms)

- **START menu**: GOALS, HOW TO PLAY, BUILD MENU, SPEED, SAVE AND LEAVE, SAVE AND KEEP PLAYING, LEAVE WITHOUT SAVING, KEEP PLAYING. GOALS shows the open mission (its words, its tasks live with `n/m`, the pay) or the next mission to start, and THE ADVISOR: up to three things that are stuck, most important first (`source/kingadv.h`, tested by `tools/test_kingadv.sh`): no storehouse, no home, a building with no road beside it, a gatherer that has dug its reach bare ("QUARRY HAS NOTHING LEFT: MOVE IT"), a processor with nothing to process, more jobs than Nubbins, every home full, what the castle's lot is waiting for, a stockpile at its ceiling. The first of them also shows in the text strip every 90 seconds ("> BUILD A STOREHOUSE: ..."). HOW TO PLAY is three pages (A next, B back).
- **Sound** in the realm (there was none): a tick for a road, a pop for a site or a pickup, a till for a load handed over, a thud for a building put down, a bonk for every refusal (`kpSfx`), a bell for each castle stage and the crown, a pop for each population milestone (10, 25, 50, 100, 150, 200, 250, 320: "100 NUBBINS LIVE HERE").
- **Holding A in ROAD mode** while walking lays road on every new cell (it never lifts one).
- **The monarch** has a title and a name once the castle is crowned ("KING NOVA IS CROWNED", and on the status screen): made from the realm's seed and the game's own name list, so it is the same for ever and nothing extra is saved. The status screen also shows beds and jobs filled until then.
- **Sixteen missions** (`kingmis.h`): the ten of the first chapter, then THE ROYAL YEARS after the crown: ROYAL TASTES (a well, a tavern, 40 Nubbins), THE LONG WAY ROUND (60 road cells, a 12 cell bridge, 100 loads), A PROPER TOWN (30 buildings, 10 at work, 80 Nubbins), THE FULL LARDER (60 planks, 40 cut stone, 20 cloth), STANDING ROOM ONLY (a second tavern, 12 houses, 150 Nubbins), A REALM THAT NEVER ENDS (50 buildings, 300 Nubbins, 12 at work). They use the done bits 10 to 15 that were already reserved (`kingdone.h`, 16 bits). `tools/test_kingmis.sh` plays all sixteen with a scripted player (restocking stone and wood as a real player opens more quarries, since a quarry digs its rock away) on three seeds.
- **Bigger realms**: `KS_MAXB` 40 -> 64 buildings, `KS_MAPS` 10 -> 12 distance maps, `KS_POPCAP` 320 -> 400, `KGS_MAXSPAN` 4 -> 6 slots (the worst realm the simulation allows is now 9,119 bytes; it still saves through the cache scratch, which has 11,845). The pool use of a 128 x 128 realm is 26,008 of 30,720 bytes (`tools/test_kingmem.sh`). Old saves load unchanged.
- **Frame rate**: the text strip's redraw (`khStrip`) took about two frames and ran every time the giant crossed a cell, so the sim got 40% of the frames while walking. It now works out each row's light once, and `kpHud` skips the redraw when the two lines are unchanged: measured in the emulator, the realm sim runs at 99% of the frames standing still and 88 to 96% while walking, in a sparse realm and in a crowded one.
- Not run on a cart.


## Help and info text: the voice, and the width check
Every help screen, tutorial card, settings description, pack and story blurb is written like a person talking: plain words, second person, the odd dry aside,
specific rather than generic (the WORLD WAR BORE mission copy and the EP6 GOALS screen are the model). Controls stay exact. Sentence case for prose; headings,
labels and values stay in capitals. The font has no em dash and no curly quotes: use a full stop, a comma or a colon.
`tools/check_helptext.py` (run by `tools/test_helptext.sh`) measures every hand-wrapped line in the game's own font: the eight HOW TO PLAY tabs (206 px, headings
200), the creator demo's ABOUT page, the tutorial cards (214 px, goal hints 200), the advisor tips, the settings' two-line descriptions (214 px), the pack
shelf blurbs and the story blurbs (166 px). `tools/test_vslines.sh` also runs the kingdom's HOW TO PLAY pages through the real line breaker.
To rewrite a tab, edit the array and run the checker; or reflow a paragraph with the same widths (the checker prints the offending line and its width).

## Lots: real layouts, halls, restrooms, bigger venues (venues.h, neighborhood.h)
- Every venue kind now builds a laid out room, not a few items in a teal box. `venueBuild(x0,y0,x1,y1,ct)` frames the shell, sets the reserved band (`vL/vT/vR/vB`, counter row `vC`, door column `vX`), then calls a per-kind hall builder (`arcadeBuild`, `barBuild`, `poolBuild`, ...). LOUNGE, PLAZA and PARK have their own builders (`loungeBuild`, `plazaBuild`, `parkBuild`) called straight from `nbTemplate`.
- Big halls (arcade, restaurant, bar and the rest) get restrooms (`vRestroom`, `vHasRestrooms`) in both back corners when the room is at least 15 wide and 8 deep. The doorway and the lobby stay reserved (`vRs`) so repair never eats them.
- `vPut` refuses anything that lands in the door band or a reserved rect; `vRepair` walks the finished room from the door and removes pieces that would block a route or leave a chair facing nothing. If it removes a lot, `vRemoved` says how many.
- Sizes come from the `nbVDim` table (units of four tiles). `nbVenueUp` grows old, smaller lots to the table size when they are opened and deletes their saved slot; `nbVenueOld` spots the old bare rooms by their signature tiles and sends them through the same rebuild, once. Homes are never touched.
- `sh tools/test_lots.sh` builds every lot kind at every town shape on the PC (tools/lots_preview.py, same venues.h source), checks that every item is reachable from the door, and writes a contact sheet to /tmp/lots_test.png. It should end with "lots with problems: 0".

## YOUR SIM ALONE and LOW MOODS (selfwill.h, house.h)
- OPTIONS > SIM > YOUR SIM ALONE (OFF / LOW / HIGH, default LOW). With the pad untouched for 25 s (LOW) or 10 s (HIGH), the Sim you steer looks after itself. `swPre()` runs first in `lifeStep`: any button gives the Sim back at once (and it waits a good while before trying again); otherwise it picks the most pressing thing, plans a path with `hhPlan` on a spare `HhSim` (`swS`, only the path matters) and fakes the pad. Walking goes through `feelWalk`'s `swUx/swUy` (so 4 WAY does not matter, and it is the same body, speed and walls as when you steer). Next to the furniture it presses R like you would (`lnear` says what is in reach); next to a Sim it calls `socDo`, the call the pie menu makes. It only does friendly socials: no fights, no proposals, no babies.
- Mood changes the choice: SAD lifts comfort (a snack, the sofa) and the TV or a book, plus company; lonely goes to chat; bored goes for the TV or a book. With nothing pressing HIGH now and then walks over to say hi. It does nothing in the air, on a rail, stunned, in the tutorial, a timed run, prison, a horde or a pack scenario. A thing it cannot reach (no path, a Sim standing in reach, nothing in `lnear`) is banned for a minute so it tries something else.
- OPTIONS > SIM > LOW MOODS (ON by default): a household Sim whose needs average below 38 is glum (`hhGlum`). Unless a need is urgent (under 15) it goes for comfort first: the best friend (`hhGlumSeek`), the sofa or the TV, or it sits it out with a sad balloon. Kind, outgoing Sims who notice a glum one come over (`hhSeek`), the chat is a hug, a kind word or a talk (`socPick`), and it lifts the glum Sim's FUN and SOCIAL (`hhArrive`). FREE WILL HIGH also makes Sims go and see each other more often.
- Test: tools in the scratchpad harness boot into the starter home (xo[XO_SELFWILL]=2), poke a need low and watch swMode / the position / the need come back.

## Venue counters (venues.h venueDrawCounter)
The '@' counter is no longer a flat slab per tile. Every tile is an isometric block (`vcBox`) that joins its neighbours; the top and the trim stripe come from the lot's kind, the middle tile of a run carries the lot's sign, the others alternate two small props (taps and pints at the bar, brass bars at the bank, the prize case at the arcade, chips at the casino, popcorn at the cinema ...). To add a kind, give it a top in the `switch(ct)` at the top of the function and two props in the `else switch`.

## TV SHOW & TELL makeover (storylot.h, cutscene.h, csart.h, csbg.h, story.h)
- **The house** (`stSetHouse`, storylot.h): Missy's SET HOUSE has its own plan now: a great room (bar with stools and wine fridge, fireplace, two sofas and the TV, trophy cases, grandfather clock, chandelier), a kitchen with a marble dining table, and along the back her master suite, a gold-toilet bathroom, the studio (vanities, mannequin, awards, keyboard; only when the lot is 21+ tiles wide) and a room for Mamesy. Low garden fence with the gateway (SECURITY GATES lock it in chapter 3), a fountain, topiaries, flower beds. Pieces go against walls (`sPut` by catalog name) and stay only if `hgOk` says the house can still be walked.
- **Less repetitive animation**: `csGs` (six speaker gestures: both hands, one hand, open palms, hand on chest, hand on hip) and `csIs` (five idle stances: folded arms, clasped hands, hand on hip, hand at the chin for a listener) come from the beat number and the figure, so two lines in a row never get the same strokes. Nod and weight-shift rhythms change per beat. The automatic camera (`csVar`, cscam.h) varies the speaker's shot size and leans toward or away from the listener.
- **Plot**: a new villain, VANCE (CA_EXEC, 'V...' speaker names), the network executive who keeps her drinking for ratings and then leaks her address. Five new scenes: 12 THE REFILL (plays before THE BARS), 8 THE OFFER (opens chapter 2), 9 THE GATE (opens chapter 3: Dex traces the leak, "I will stay off the scaffolding"), 10 THE DRIVE (Mamesy on Route 9, before THE NEWS; nothing is shown), 11 THE WINGS (before HERE TODAY: Dex refuses to pull the feed, every phone becomes a light, Mamesy's napkin). `stRunModal0` plays them from the `seq` table. Planted and paid off: the two-note whistle (voicemail, hospital, the drive, the empty hall), the glass (the tab, the bottle, the two glasses of water), the phones that filmed her fall and now light the room.
- New backdrops: CB_OFFICE (the glass tower), CB_CAR (night rain, wipers, `csDash` hides her lap), and CB_HOME is the mansion's great room (awards, chandelier, fireplace). `csCurSc` / `csCurBi` live in cutscene.h now (csshot.h used to own them).
- Preview a scene: `-DCS_PREVIEW=n` plays scene n-1 forever (14 plays all); OPTIONS > SIM > CHEAT > PLAY CUTSCENES lists all thirteen.

## HERE TODAY: the memories (cutscene.h csMem5, csMemFrame)
The finale's beats are cut to the song, so they keep their length. Inside a beat, `csMem5` can swap the picture for a memory for a range of frames (`csDraw` substitutes a copy of the beat with another backdrop and figures; the caption, the sung line and the timing stay, and Missy keeps singing over it). Kind 1 = a GOOD memory (warm light, a white photo border), kind 2 = a BAD or tender one (dimmed, a grey border), kind 0 = a present-day cutaway (Dex crying in the wings, the lit house, her empty dressing room). A memory also scratches a vertical line now and then like old film. The hand-made shot list is skipped while one is on (`csMemOn`), so the automatic camera frames it. To add one, find the beat's length (about two frames a letter plus its wait) and add a row.

Cover: docs/cover.png (1280x640, also the GitHub social preview image) is a screenshot of the BORE CREATOR title, so the repo, the itch page and the demo share one look.

## BABY CARE, TODDLERS and the FAMILY tab (babycare.h)
A baby can no longer look after itself.
- **Needs.** FOOD (the bottle), WC (the nappy), CLEAN, REST, FUN and SOCIAL run down like anyone's, FOOD and WC a little faster (`bcTick`). A baby never goes to the fridge or the loo (`bcDecide` takes over `hhDecide` for babies): it cries (balloon, a note, a wail when you are within nine tiles) until `bcWant` is answered: FEED, DIAPER, BED, CUDDLE or PLAY.
- **Who answers.** An awake household Sim with free will walks to a baby that needs something (`bcCarer`: parents first, kind Sims more, children only cuddle and play, nobody who is in a bad way themselves, one carer at a time via `bcClaim`). Your own Sim, left alone (YOUR SIM ALONE), walks to a crying baby too (`bcNeedy`, `bcAuto`). And you: R next to a baby adds FEED BOTTLE / CHANGE DIAPER / CUDDLE / PLAY / PUT TO BED to the pie menu (`bcPlayerAdd`, `bcPlayer`). A sleeping baby is left alone unless it is wailing.
- **Things matter** (the FAMILY tab, 12 items, `tools/make_catalog.py`): a HIGH CHAIR near the baby makes a bottle fill 25 more, a CHANGING TABLE gives a spotless nappy, a NURSING CHAIR / PLAYPEN / BABY MOBILE / TOY BOX make a cuddle or a game worth more ("NICE SETUP"). A baby sleeps in a BASSINET, CRIB or TODDLER BED (`bcCribAt`): `hhPlan(s,'S')` uses `hhBedKind` so babies prefer nursery beds and everyone else keeps to other beds (when the house has them). STROLLER, DIAPER PAIL, BABY MONITOR and FAMILY PORTRAIT are decoration.
- **Ages.** A baby is a NEWBORN for the first half of its stage and a TODDLER for the second (`bcToddler`; it crawls about; a notice at the turn). The FAMILY panel says the stage, "CHILD IN n DAYS" (the next stage by name), and for a baby a CARE bar plus what it wants now. At midnight (`bcDay`, from `famDay`): a baby that was left hungry or wet does not grow that day ("NEGLECTED"), one that was looked after well (average need 72+) grows a day faster. A BIRTHDAY CAKE anywhere in the house turns a birthday into a party: everyone's FUN and SOCIAL jump (`bcCakeParty`).
- **Not changed:** the stages (BABY, CHILD, TEEN, ADULT, ELDER), the AGES days in OPTIONS, and every save: nothing new is stored (the new items ride in the wallMap look byte, the care state is the needs).

## WORLD WAR BORE: FRONT LINE MODE (horde.h, expand.h, fightHurt in main.c)
WORLD WAR BORE had ten missions and no mode of its own. It has one now: **FRONT LINE MODE**, the first row of its page on the EXPANSION PACKS shelf (opens when all ten war missions are done; the debug code opens it).
- **It runs on the horde engine** (`horde.h`), with `hzWar` set (main.c, next to `hzOn`) and `xPk[XP_WAR].mode = XMODE_HORDE`. Same set-up screen (100 WAVES or ENDLESS, MAP: your lot or any arena, the mutators, 8 perks every five waves, lives, a result card), with war words (`hzNmOf`, `hzChOf`, `hzDescOf`, `hzTitle`, `hzPerkDsOf`).
- **Soldiers, not Borezies.** `exHKind()` gives `XH_SOLD` when `hzWar`; each arrival keeps its rank in `exHVar`: PRIVATE (the usual), SCOUT (fast, frail, swings quickly), SERGEANT (slow, soaks blows, swings slowly), THE GENERAL (a boss every ten waves). `exHWarStats` and the cooldown in `exHStay` do the difference. They wind up (HIYAH) and swing the way the war missions' soldiers do (fight.h); hold L to guard and parry.
- **Hits cost health, a knock-out costs a life.** `fightHurt` scales a hit by HIT STRENGTH (`hzBiteMul`) in a front line, and at zero health calls `hzFunOut` (a life lost, health back to 60, the crowd falls back). Between waves a supply drop heals 60 (30 in a horde), and health creeps back while you fight (BIG HEART: faster).
- **A kind word.** With SURRENDERS on HUGS ACCEPTED (the default), a SORRY, HUG, HIGH FIVE or COMPLIMENT makes a soldier who is below half health lay down his arms (`exSoc`: it counts, and cheers you up); a fresh one says NEVER. TO THE END turns that off.
- **It no longer needs BOREZIES!.** `horde.h`, `arena.h` and `arenas.h` are in the base game now (tools/make_packs.py: the BOREZIES! slot keeps its missions only), so FRONT LINE works with only the WORLD WAR BORE patch, and a horde with only the BOREZIES! one. Each is still unlocked by its own pack.
- **Records:** the best wave of each of the four (horde 100 / endless, front line 100 / endless). The front line's two waves are saved in the two spare SRAM bytes after the ticket block (`HZW_OFF` 7550); its scores are not kept.
- **Also this pass:** five missions got scenarios (REQUISITION a 1500 grant, GREEN THUMB seeds, ONE LAST PARTY and THE REUNION guests, THE WILL a bill) with story lines to match.

### FRONT LINE: the squad (Tom Clancy meets Cannon Fodder)
FRONT LINE MODE is now an operation with a squad, orders and reinforcements, not just a wave counter. The pieces (expand.h, horde.h):
- **The squad.** Recruits (neighbours, tinted blue) walk in at the gate and fight beside you: `exAlly[k]` marks a visitor place as one of yours; `exAllyStay` is their turn (the nearest enemy that matters for the order, else follow the order), and they hit with the same `fightHit` as everyone else, so dodge, crits and armour apply. Soldiers go for the nearest of you and your squad (`exFoeAlly`, then `fightHit` on the recruit). Your own blows never land on your squad (`fgTgt`). The SQUAD mutator (the NEEDS slot): SQUAD OF THREE, FIRE TEAM (two), SOLO.
- **Orders.** SELECT cycles FOLLOW ME, HOLD THIS POSITION (the spot is where you stood), CHARGE (`hzOrder`, `hzOrderCycle`). The top bar shows the squad and the order: `W3 L2 6 S2H`.
- **Cannon fodder.** The army has a limited supply of recruits (the RECRUITS mutator, the DROP slot: 20, ENDLESS, 8). A recruit who is knocked out is FALLEN (`exAllyFall`): its name goes on the BOOT HILL (the result card lists the first three, and how many were lost) and the next recruit is on the way after a few seconds. Kills earn stripes: PVT, CPL (3 kills), SGT (7), LT (12): each stripe swings faster and hits 25% harder, and a promotion is announced.
- **Command.** Between every wave a COMMAND card (`hzCommandCard`) spends REQUISITION points (earned from kills and wave bonuses): MEDICS (heal you and the squad), TRAIN (promote the best recruit), RECRUITS (+6 reserves), AIR STRIKE (the next wave's soldiers arrive at half health). The perk card, every five waves, comes after it.
- **Operation names** (OPERATION SOGGY GNOME, `hzOpName`) on the intro card.

## BOREZIES!: more infected, INFECTION, survivors (expand.h, horde.h)
- **Two new infected.** The SCREAMER (purple, from wave 8 in a horde): every few seconds it calls for another one (`hzScreamCall`: one more for the wave, if the wave can take it), so it is the one to take out first. The BLOATER (sickly yellow, from wave 5, and in the missions from the second one on): slow, soaks blows, and when it goes down it bursts (`exBurst`): anyone within about 1.9 tiles is bored stiff for a moment (you lose Fun, a survivor loses health). Both are in the horde's "everyone" mix and carry their own points (`pt[]`), pace, armour and bite (`XH_SCREAM`, `XH_BLOAT`, the `exH*` tables are nine long now).
- **INFECTION (horde only).** Every bite also adds to a meter out of 100 (`exHInf`: a shambler 6, a sprinter 4, a brute 10, PATIENT ZERO 15, a screamer 5, a bloater 9), shown as `I42` in the top bar. It fades when nobody has bitten you for a few seconds, and curing a Borezie takes 8 off (`hzInfCure`): so cheering them up keeps you human, and FISTS ONLY is the hard way. At 100 you turn: a life is lost ("INFECTED  YOU TURNED") and it starts again.
- **Survivors.** The NEEDS mutator has two new values, FROZEN with 1 or 2 SURVIVORS: neighbours who fight beside you, with the squad code of FRONT LINE (same `exAlly`, `exAllyStay`, orders on SELECT, ranks, `hzReserves` 8). Borezies bite a survivor with `fightHit` when it is nearer than you. A survivor who falls is replaced while the reserves last.
- **Two more perks** (ten now): ANTIBODIES (infection builds at half the rate) and PACKED LUNCH (supply drops heal twice as much).

**RETRO** (catalog tab 30, `tools/make_catalog.py`): twelve seventies / eighties colourways of the shapes the shop already has (avocado and orange couches, teal and mustard armchairs, pink and mint diner stools, a purple rocker, a neon armchair, two loveseats, a brown cord sofa, a cyan sofa). It is the last category on purpose: item numbers are per category in order, so a category added at the end moves no saved item. Regenerate with `python3 tools/make_catalog.py && sh tools/bake_items.sh`.

**Measured (emulator, 2026-11):** standing in a furnished home and FRONT LINE both hold 60 fps; walking drops to 52 to 55 fps because a moving frame spends about 315k cycles in `drawRoomRect` (a scroll strip under 500 px about 99k, the actor rectangle about 216k: the cost per rectangle is mostly fixed set-up, not area). The BOREfore realm calls `vsync` once per frame (290 to 306 in 300 frames, cursor moving). Skate drift and lean checked on a running ROM (drift at speed 300, lean to +-3 while turning).

**Walking speed (2026-11):** walking in a furnished home used to give 36.9 picture updates a second (a moving frame was about 1.8 frames of work: 350k cycles drawing, 115k copying to the screen, 35k logic). Three changes bring it to about 42.7 with an identical picture: the camera now sits on even columns (`camFollow`: it steps two pixels at a time, so a strip is drawn half as often), the screen scroll (`vramScroll`) is a 32-bit DMA whenever both ends are word aligned (half the time), and `wallFloorDraw` keeps its three floor spans in registers instead of a table on the stack (the stack is slow RAM). Measure with the vsync-interval histogram (`idV` in a test ROM): `lfpsV` in the HUD counter over-reads. What is left is mostly fixed cost per redrawn rectangle (about 100k cycles for a thin scroll strip, 190k for the player's box) and the 83k-cycle vblank window the scroll copy has to fit in.

**Audio ring (2026-11):** the mixer renders in the line-0 interrupt and the buffer plays at the next vblank (line 160), so a mix that ran past 160 lines (measured: 148 to 172 lines on the heavier songs, and during crossfades; an ordinary song averages 55 to 98 of 228) replayed a stale buffer: the choppiness. The ring is now three buffers plus the wrap copy (`M_RING`, `mbufL[4]`), the mixer renders up to two buffers ahead (`mAhead`, `mW`) in play order, and the vblank interrupt works out how many buffers playback used (`mPlayI`) from the sample counter. A late mix is now caught up on the next line 0; `mUnder` counts the (now rare) times playback really caught up. Cost: about 17 ms more latency for sound effects, 800 bytes of IWRAM. The Toukebox visualizer reads the analysis of the buffer that is playing (`vzOutB[mPlayI]`), not the one just rendered.

**Toukebox visualizer:** 14 bars interpolated from the 8 real bands (bass left), LED segments, falling hold-caps and a gold beat line, drawn in its own box at 30 pictures a second (`jbPaintViz`); the head (clock, progress bar) repaints twice a second instead of 15 times.

**PERFORMANCE INFO (OPTIONS > VIDEO):** FPS = picture updates in the last second. DETAIL adds CPU: 100 minus the real idle time (time in `vsync` minus the interrupts that ran during it, in `pfWait` / `pfIsr`), so 100 means no idle time at all (the old LOAD only counted work before the vsync wait and missed the copy to the screen). FULL shows `F C A D`: fps, CPU %, audio mixer share of the frame %, and the share of updates that missed their frame; the A turns red when the mixer underran in that second.

**Drift boost:** a drift held for 24 frames (0.4 s) charges ("DRIFT CHARGED"); leaving it pays up to +36 speed (a 1.5 s drift), over the top speed it bleeds off on its own (`F_BOOST_MIN`, `F_BOOST_MAX`).

**Idle breathing (ALIVE tier 1b, `main.c` next to the tier 1 glance):** after a second of standing still the body rises one pixel for about half a second in every one and a half (picture only, no physics; the dirty-rectangle signature already covers `plPopY`).

**Cutaway wall steps (`drawWallO`):** a wall run that is cut down (OPTIONS > WALLS: CUTAWAY, or ALL LOW) now meets a full-height wall in two stages, full, `WALL_MID` (13 px), `WALL_CUT` (5 px), instead of one 19 px cliff at a corner or the end of the cut. No saved data or physics involved.

**Doors stand up (`itembake.h`, `items.h`):** a door tile ('D') used to draw only the flat welcome mat. It still draws the mat, and now also a wooden frame (two posts and a lintel) with the leaf swung open toward the room: `V_DOORFX` / `V_DOORFY`, picked from the way the wall runs (turned with the view). Regenerate sprites with `sh tools/bake_items.sh`.

**RETRO 2** (catalog tab 31): twelve more retro colourways: four tables, four lamps, four single beds (orange, teal, pink, mint, purple, neon). Last category again, so no saved item moves.

**Pose 4, HANDS ON HIPS (`poses.h`, baker in `main.c`):** after ten seconds of standing about, each arm folds at the elbow out to the hip (waiting for you). Baked with the other three at the loading screen; the pose pool grew to 4 KB of EWRAM.

**Town traffic and road tools (`neighborhood.h`):** zoomed in (TOWN > ZOOM: MEDIUM or CLOSE), up to 12 little cars (one per 8 road cells) drive the roads as hardware sprites (OAM 116..127, tile 1016, palettes 12..15), so the map is never redrawn for them. They mostly go straight, turn at junctions, U-turn at dead ends, stop at STOP SIGNS, wait for their side's green at TRAFFIC LIGHTS (the phase flips every 128 frames, the light shows it), and treat ROAD CONES as closed road. ROADS has two modes (SELECT): LAY ROAD and BULLDOZE (back to grass). New DECOR: TRAFFIC LIGHT, STOP SIGN, BUS STOP, HYDRANT, ROAD CONE (new values at the end of the list, so old towns load as they were); lights, signs and cones may stand on a road. Junctions get zebra crossings when zoomed in close.

**Town editor, round 2 (`neighborhood.h`):**
- ROADS (SELECT cycles): ROAD, AVENUE (a new land type `NT_AVENUE`, darker with a double line; cars drive it twice as fast), ONE WAY (draws road with an arrow the way you move the cursor; cars only enter a one-way cell along its arrow and leave it the same way), BULLDOZE (takes the brush). Holding A in ROADS draws a straight line: the first way you move locks the axis.
- Brush: SELECT + UP = 3 x 3, SELECT + DOWN = 1 x 1 (paint, decor, bulldoze). SELECT on its own now changes the kind when you let go of it.
- Undo: SELECT + B undoes the last stroke (a 4 KB copy of the town's cells in EWRAM, taken when A goes down).
- DECOR: PARKING (a car park with two parked cars). The arrows are not in the DECOR list (the ONE WAY road draws them).
- Traffic jams: a car waits rather than drive into the one in front going the same way, so queues build up at lights, stop signs and cones.
- Old towns load unchanged: AVENUE and the new decor values sit at the ends of their lists.

**Town, round 3:**
- NEW LOT: any size. SELECT + LEFT / RIGHT sets the width, SELECT + UP / DOWN the depth (3 to 10 cells, 12 to 40 tiles), SELECT alone steps through the old presets. The panel shows NEW EMPTY LOT W X D.
- New SUBURB towns no longer start with a 40 x 40 YOUR PLACE: it is 20 x 20, and the rest of that corner is three empty lots (ELM 1, 3, 5) of other sizes. Towns already saved keep their lots.
- Painting redraws only the cells round the cursor (it was the whole town every step) and moves one cell a step while A is held, so a stroke has no gaps.
- Traffic drives past the street lamps the town generator puts in the road line (they are plaza cells; `nbRoadOk` accepts a lamp cell with road on both sides).
- DYNAMIC MENU MUSIC (`musStemPick`, main.c): every tracker channel has its own gain gliding to a target. While the main menus' song plays (`mStemsOk`), each menu you open picks a new mix (about a third of the channels the song really uses step out, never channel 0) and closing it goes back to the mix before; in the neighborhood every tool has its own mix. Any other song (game, Toukebox) always plays whole.

**Town panel and controls (`nbPanel`, `nbTownMenu`):** the panel has the same three lines for every tool: what the tool will do (white: PAINT GRASS 3 X 3, AVENUE FASTER TRAFFIC, EMPTY LOT 24 X 20 ...), what is under the cursor or the result (dim; gold for a lot's owner and price; green IT FITS HERE / red NO ROOM HERE for a new lot), and one key hint, START TOWN MENU AND CONTROLS. The key lists moved to START > CONTROLS (two pages). `helpScreen` lines written KEY|WHAT IT DOES are drawn in two aligned columns (gold keys).

**Sharper small text (`text()` in main.c):** the small size (5 px capitals) is drawn through a contrast curve (`crisp`: coverage 0,0,2,4,6,8,8,8,8 of 8), so half-covered pixels go solid and the faint fringes go: capitals read as clean strokes instead of a blur. The medium and large sizes are unchanged.

**Build / buy controls page (`drawEditorHud`, MAP MENU in main.c):** the bottom of the build editor now says only what A, B and L R do right now, plus `START  MAP MENU AND CONTROLS`. Every key (zoom, floors, undo / redo, tools, wallpaper, categories, turning items) is on two CONTROLS pages, the first item of the MAP MENU, in the same KEY | WHAT IT DOES layout as the town map.

**Playtest fixes (town map):** cars now really drive from cell to cell (a comment had swallowed the step code, so every car slid off its road into the sky and never turned, stopped or queued). The town card counts every home lot as a house. NEW LOT: when the lot does not fit, A jumps the cursor to the nearest spot where it does (`nbNearFree`), or says to GROW THE TOWN when there is no room anywhere.

**Speed meter and AUTO TUNE use real play data (`playEst`, main.c):** the meter used to judge a whole-room redraw (about 13 frames) and showed TOO SLOW on a fresh boot, and AUTO TUNE therefore always fell to the lowest preset. Now the life loop records what a picture really costs each second (halfway between the average and the slowest picture, so walking counts, not just standing still) and at which settings; the first whole-room measure at those settings turns it into a ratio that scales every preset's cost. Before any play the meter says PLAY A WHILE TO MEASURE IT and AUTO TUNE asks you to play first. AUTO TUNE keeps 60 FPS when the settings it picks hold it.

**Goals never start met (story.h, expand.h):** a goal must ask for something done *in* its chapter or mission, never something the player may already have. Money goals count simoleons EARNED since the chapter / mission began (`stbEarned`: the cash now minus the starting cash kept at SRAM 8189, set by `stbSet` when a story starts, at every new chapter and when a mission starts); their labels say EARN. Promotions are events (`T_EV(SE_PROMO,...)`), not job levels. Running totals that cannot be measured per chapter say so (FULFIL 5 WANTS IN ALL, LAND 40 TRICKS IN ALL). TV SHOW & TELL chapter 1 asks for 100000 earned for the lawyer. Story memory (slips, the one more night) is one byte at SRAM 7471 (`stmGet`).

**TV SHOW & TELL money with a purpose:** the money goals climb and are paid out when the chapter ends: 100000 earned for the lawyer (chapter 1), none in chapter 2 (it is about a clean week), 150000 for the house (3), 175000 for the hospital (4, as Mamesy), 250000 for the comeback (5, kept). Expansion missions started inside a story share the chapter's earned count. **Toasts and part redraws:** `toastN` counts toasts; the town map draws itself whole after one (a toast used to leave black boxes behind on the map).

**Last pass:** cutscene drawing primitives (camera transforms, ellipses, limbs, gradient, vignette, glows) run from IWRAM overlay 2 (`IWRAM_OVL2`, loaded by `csPlay`; overlays 0/1 reload themselves through their wrappers). The figure drawer `csFig` (12.6 KB) is too big for the overlay and stays in ROM. One-way streets: a car that reaches the end of one (the map's edge, a bulldozed block) drives off and another comes in elsewhere, so no car ever drives against the arrows (checked: 0 wrong-way samples of 28 on a one-way row; no two cars ever overlap in a lane). Car parks are drawn as a paved cell with painted bays and, zoomed in, two parked cars.

**Expansion pack presentation pass (exart.h, expand.h, space.h, lunrado.h):**
- `exBanner(p,x,y,w,h,t,title,tag)` (exart.h, base game) draws a small animated scene per pack: BORE-OUT MAN! (stars, turning Earth rim, a rocket), the horde (zombie hands rising in a graveyard, fog, a bat), WAR (tanks, searchlights, smoke), BORTUA FIGHTER (two fighters trading punches), BOREAGOTCHI (an LCD with pets), BOREPILOGUE (an hourglass and a clock), BOREfore Time (castle, villagers, a sunrise), and a dawn street for the base game. The pack shelf, the pack list, the story / not-installed / modal / journal screens all use it. `W`, `D` and `H` are macros in main.c (6, 4, 8): never use those as identifiers or parameter names in headers included after them (the banner takes BW / BH).
- `exBannerLive` (exart.h) is the banner between redraws of a screen: the plate and lettering stay as drawn, only the scene right of the plate (`exPlateW`: title and subtitle) is worked out and only the banner's rows are copied with `vramCopy`; a whole redraw every 16th picture. Counting loop passes over 300 vblanks: the whole banner plus `present()` ran at 20 pictures a second, the live one at 53-56. (The frame-change histogram under-reads slow scenes: a twinkling star changes every 8th frame however fast the loop is. Count passes instead.) The horde intro, perk and result cards wear the banner too.
- The pack list rows are 10 px apart (EXR = 8 rows a page, L / R page), the selection bar is tinted from the pack's colour. Covers on the shelf are 30 x 46 and animate when selected.
- BORE-OUT MAN! launch (`exLaunch`, space.h) rebuilt: the pad at dawn or by floodlight at night, a service tower whose arm swings away, a shaded rocket with boosters, a countdown HUD, ignition glow, liftoff with shake and smoke, a climb through cloud, the Earth coming up. It runs on the vblank clock (`vblN`), not on a frame count, so it takes the same time however long a picture takes. It is about 22 pictures a second (it was 8): the hills and stars are worked out once, the sky is banded, and no pixel does a division. The staging prompt (press A when the ring is in the green) gives +500 on a clean separation. `swNoise` (the Earth's land and cloud in the spacewalk) used a software division per pixel and froze the spacewalk start for 3 s: it now uses shifts.
- Moon trip (lunrado.h): the approach has a mission-log panel typing out over the Moon limb and the Earth; the repair console is a cockpit with a warning bar, a picture per system and a cursor that moves by the clock; the descent is a gold-foiled lander with legs, a thruster flame, dust near the ground and a live altitude readout; hard and smooth landings are their own scenes (the flag goes up after a smooth one); the explosion is a fireball with a shock ring, debris and a white-out. The spacewalk astronaut is 11 x 14 with thruster puffs.
- LIFE GAME, MANY BORES (house.h, main.c): measured with a pv ROM that moves seven made-up Sims in 300 frames into the life loop (hhInvite), then walks the player left and right with the Sims placed around them, reading `lfpsV` (pictures a second), `lcpuV`, `ldropV` and `sPlayCost` with the emulator's peek32 (the symbol addresses move with every build: look them up with nm). Standing still the game holds 58-60 pictures a second with eight Sims; WALKING (the camera scrolls, two strips are redrawn a frame) is what costs: a lone Bore 28.6, eight Bores 20.3 at the start of this pass. Changes: `tileH` is a 256-entry table by tile character (ramps still ask `rampTop`); `hhPlan` and `hhFindExits` remember `hhWalk` for the tiles one search touched (`hhWalkM`) and find a queue entry's row with a multiply instead of `p / MW`; `drawRoomRect` asks `hhDrawBand` only for the bands that hold a member (a bitmap), not for every band; `hhUpTiles` writes a sprite's tiles to VRAM with 32-bit stores. Eight Bores walking: 20.3 -> about 23 pictures a second (the profile share of the Sims' drawing went 14% -> 5%, of the planner and tileH 25% -> 5%). Run-to-run noise is about 1.5 pictures a second (a Sim's random choices move with every code change). What is left is the room redraw itself (drawRoomRect, roomScan, floorTile) and the audio decoders (ambChan, musMix); each extra Sim costs about 0.3 of a frame.
- FAMILY TREE (famtree.h; pause menu > HOUSEHOLD > FAMILY TREE, or SELECT on the FAMILY cards): the household drawn as generations from the kin table (house.h), worked out every time it opens, nothing saved. `ftGenD` says how many rows a kin role moves a Sim from the one it is stated against (parent -1, grandparent -2, child +1 ...); the roles are followed until nothing changes, you are the middle, unrelated Sims stand in your row. Couples sit side by side with a ring (married) or heart (steady) on a bar; each child hangs from the midpoint of its parents; a row's units are ordered by where their parents stand. D-pad goes to the nearest face in that direction; the panel says who the picked one is to you (their kin role), partner, parents and kids, and how close you are (relL). FAMILY BOND (top right) is your average lifetime score with your kin. Babies and the story's kid inherit personality (`famInherit`: each trait between the parents' two, give or take one). A family under one roof grows a little closer every night (`famWarmth`, from `famDay`: +1 lifetime between kin, up to 60). Checked in a test build that moves five Sims in and sets their kin by hand (four rows, grandfather to grandchildren).
- LINEAGE (famtree.h; SRAM 7100.., 389 bytes at most, between the household block and the life stats; static asserts keep it apart from both): everyone who moves out (MOVE SOMEONE OUT / EVERYONE OUT) or passes away stays on the FAMILY TREE as a grey memorial portrait. An entry is the name, gender, stage, how they left and up to eight roles they had towards the people still living here, kept by the other Sim's name as an 8-bit hash (so the links survive uid reuse and switching who you play). 12 entries, the five latest shown; the ledger belongs to a family name (shown only while somebody living here has it) and a NEW PLAYER clears it (`lnClear`; NEW LIFE keeps it). `ftK(a,b)` is the one kin lookup the tree uses for living and remembered nodes alike (a remembered one's role to a living one is stored, the other way round comes from `kinInv`). With AGING on, an elder member passes away after 22 to 30 days as an elder (`famPassCheck`, from `famDay`): a notice with their face, kin lose 30 FUN, you take a mood hit if they were your kin, and they go into the lineage. Tested in a build that sets up kin by hand: alone, eight unrelated Sims in a row, four generations with grandparents, three kids of one parent, memorials after a move-out and a death, and a save / forget / load round trip of the ledger.
- THE TICKING BOMB: the vibes and bells play the motif on both measures of each two-bar phrase: F# D# F# on the first, G# D# G# on the second.

**BOREfore Time pass (kingamb.h, kingplay.h, kingsim.h):**
- Frame rate: `kpRun` runs the realm as fast as the picture allows. A frame that came late (`vblN` moved by more than one) cuts the sim steps allowed next frame by a quarter (`stCap`); on-time frames give one back every 20. So X16 in a big realm is "as fast as it can" and the map keeps its pictures. Counting loop passes over 600 frames at X16 in a 24-building, 76-Nubbin realm: 43.6 -> 58.5 standing, 50 -> 57.6 walking (the day clock now runs at about 70% of X16 there). The text strip follows the giant's cell every fourth frame while walking (it was the costliest thing the map drew).
- SEASONS (kingamb.h): eight realm days to a season, spring first, a 32-day year. BG palette bank 0 and the three ground greens (indices 1..3) of the building banks follow the season (`kaSeasonMix`, then the day's tint on top); the colours turn over the last two days of a season. Autumn turns the greens gold and rust, winter whitens them. A text line says when a season turns. The work follows the season only when `ksSeasonsOn` is set (KINGDOM MODE sets it; the PC tests leave it 0): winter slows a producer by a quarter (a well in reach: an eighth, a well and a tavern: none), the autumn harvest speeds it by an eighth (`ksPeriod`).
- AMBIENT LIFE: sprites made from the frame counter alone (nothing kept, nothing saved), priority 0, never over the text strip: snow in winter, falling leaves in autumn, blossom and butterflies by day in spring and summer, a flock of birds crossing now and then, fireflies on the warm nights, bats at dusk. OBJ tiles 372.., OBJ palette bank 9. kaPut keeps every sprite's bottom edge above row 144; the plan array holds 128 sprites.
- THE CARAVAN: a trader camps by the first finished storehouse on days 2 to 5 of every 8 (once a season; derived from the day, nothing saved). HAND + A within two cells of the wagon (storehouse x + 3, y + 1): with a load in the hands it sells the load; with empty hands a list of every good in the stockpile opens and A sells up to ten of the one picked (`kpTrade`). Prices in `kaPrice` (20 wood .. 220 polished crystal); the good the caravan WANTS this visit (`kaWanted`, all eight in turn) pays half as much again. The money is the life game's (`simMoneyAdd`); the goods leave the stockpile and `S->made` together, so `ksLedger` stays 0.
- THE CEREMONY (`kpCeremony`): each castle stage (and the crown) plays a real-time scene on the vblank clock: the castle as far as it has come on a dusk (a night with fireworks, bells, flags and a cheering crowd for the crown), A skips it after a moment. The map's hardware mode is left and re-entered around it; the text strip is drawn at once on return (its tiles are empty until `kpHud` runs).
- tools/test_kingamb.c (sh tools/test_kingamb.sh) covers the seasons, the colours, the sprite plan, the caravan, the books and the winter slowdown; all the other tools/test_king*.sh still pass.
