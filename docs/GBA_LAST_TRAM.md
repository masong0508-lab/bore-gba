# BORE 1.5 • EP9 • The Last Tram

## Pick the changes you want

Back up the game and its battery save. Extract the December 9 BORE GBA game or a supported December 10 update. Open the HTML file locally in a modern browser and choose the .gba file. Both updaters verify the game on your device and download a new copy. The Creator cartridge and other games have different layouts.

| Goal | What to choose |
| --- | --- |
| Base game optimizations and The Last Tram | Open the BORE 1.5 updater and leave the optional boxes clear. |
| All current updates | In the BORE 1.5 updater choose **Add all four**. EP4 already includes EP5 Night Shift. |
| Just Fighter and Night Shift on a pre-EP9 game | Use the EP4–8 updater with only EP4 checked. |
| A single pack later | On an EP9 copy, use the BORE 1.5 updater again or use a matching after-EP9 patch. |
| Night Shift by itself | Open the standalone .gba file directly in a GBA emulator. |

Launch from a cold boot. If your emulator uses filenames to find saves, give a **copy** of your battery save the new ROM's filename stem and keep its save extension. Keep old emulator save states with their original version.

## From the original title

- **Start** opens the main game. The text and panel routines and the flash write fix work here and in callers of the same shared routines.
- **Select** opens **The Last Tram**. Choose A for a new trip. To resume, press Select on the episode title and enter the eight symbols with the D-pad. A accepts and B cancels.
- A trip is independent of your regular save. On the street, press Start and write down the travel code before leaving. Press Select in those notes to return to BORE. Restoring a code starts you at the apartment with your progress intact. The code belongs to this episode and has no BORE 2 import function.

## The waterfront

Walk with Left and Right or jump one stop with L and R. A enters the highlighted stop. Use Up and Down to choose an action and B to back out. Time advances after a shift, visit, purchase, adoption or win. The day display stops at 31 and play continues.

| Stop | What you can do |
| --- | --- |
| Apartment | Change your face, jacket and color. Buy a sofa, lamp and rug in that order. The lamp increases courier pay and the rug boosts stage pay. Sleep to skip to dawn. |
| Jo's Cafe | Talk to Jo, work for 50 or cook together for 20. Cooking builds the friendship faster. |
| Neon Stage | Match Left, Up, Right or A at the line. Pick one of three difficulty levels. |
| Pier Park | Foster Rex for free or adopt him for 150. Come back for Fetch. A or Up jumps over obstacles to catch high discs. Stay low for the others. |
| Dispatch | Use the D-pad to deliver to the gold stops. Avoid traffic to protect the clock. |
| Last Tram | Choose a route once you have met its requirements. You can keep playing after the teaser and earn 50 extra per win, up to the wallet limit of 630. |

**Move In** requires the sofa, Rex and three friendship marks. **On Tour** requires meeting Jo and clearing a Stage round. **Key Run** requires clearing both Fetch and Courier. Any difficulty works. A failed or canceled round costs no cash or time.

## Fighter and the other expansions

- **EP4** has a fixed five-choice Fight Modes screen. Arcade and BALLZ are followed by EP5 Night Shift, Create a Bore and Rival Practice. All nine rivals have distinct looks. Select switches among Side, Chase and High during 3D fights.
- **Create a Bore** uses L and R for Style, Face and Gear. Use Up and Down to pick a part and Left and Right to change it. A applies, B cancels and Select resets the preview. At the end of the fight your main resident retains the original appearance. Fighter choices last for this visit.
- **EP5** has 24 bays. Press Select on the bay preview to open Shift Locker. Use L for push hints, A to undo and R to restart during a puzzle. The separate EP5 slot is optional because the new EP4 launches its own copy.
- **EP6** refreshes the four giants' faces, clothing and equipment through 36 walk frames. The smaller people have distinct outfits. The 16 chapter surveys remain available.
- **EP7** offers Pocket Parts with Select on the care screen. Change the head, eyes, mouth, body and feet.
- **EP8** offers a six-row portrait editor with Select during Gold Watch. Play all 20 puzzles with your custom look.

The pack editors keep changes local to the current session. EP6 has authored character variations, without a separate player editor. EP9's travel code includes the apartment editor choices.

## Manual patching

Use a BPS patcher on a working copy. Before EP9, use the pre-EP9 pack patches. Apply BORE-EP9-1-5.bps once to add the episode and shared fixes. The game grows from 28,704,768 to 28,901,376 bytes. After that, use only the 1.5-prefixed files in after-ep9. Apply each patch to the output of the previous step. The EP1–3 files there carry the same December 9 pack bytes in wrappers for the new ROM size. Existing installations need no replacement. Skip the separate EP5 patch unless you want a redundant copy in its old location.

## Building the isolated update

The tools use Python 3, GCC for ARM7TDMI, ARM binutils, a host C compiler and Unicorn. The input directory holds the pinned December 9 base, full game and packs. Pass the earlier combined updates for the cross-version matrix. Use fresh output paths.

```sh
python3 tools/build_pack_updates.py /path/to/GBA /tmp/crew \
  --installed /path/to/dec10-all.gba --installed /path/to/perspective.gba \
  --installed /path/to/plus.gba
python3 tools/build_ep9.py /path/to/GBA /tmp/crew /tmp/bridge \
  --installed /path/to/dec10-all.gba --installed /path/to/perspective.gba \
  --installed /path/to/plus.gba
```

The legacy release builder and upload workflow stay separate. The original seven gates and IDs remain in place. EP9 adds a title detour and a new executable after the last slot. It changes only the detour, two shared drawing routines and flash polling in the original prefix. It leaves the existing pack regions intact. The optional pack selections apply independently.

## Local verification and limits

- Independent rebuilds produced identical outputs. Both offline updaters passed Chromium checks including prior builds, mixed packs, damaged inputs and repeat installs. The builders checked all 128 legacy installation sets, 24,000 compatible combinations by region length and CRC, and 256 EP9 layouts with and without the external EP5 copy.
- The original 54 voice clips matched their pinned source digest and original ROM offsets. The complete-set packaging check passed with the unchanged Creator, covers, seven gates and internal EP5.
- The shared drawing tests matched all 205 text and 605 rectangle cases. In mGBA, text microbenchmarks took 53–58% less time and fill benchmarks took 5–23% less. These measure only the tested routines. No whole-game frame rate is inferred.
- The prior third realm save failure reproduced on mGBA. With EP9, saves 3 through 6 and cold loads passed on mGBA, gpSP and a run switching between the two. The flash fixture checked all 256 immediate and delayed values plus three timeout resets.
- Emulator runs covered both fighting modes, the embedded Night Shift entry with its separate slot blank, 20 perfect Gold Watch puzzles, all three tram endings and code reentry with an existing save unchanged. The new games passed 54 host replays. All three earned the top grade at the easiest level in the integrated mGBA run. Travel codes passed 8,192 state round trips and 65,536 single-symbol changes.
- Physical GBA and flash-cartridge timing remain untested. The final build has not had a controller playthrough of every mission, every wardrobe combination or every difficulty. Prior saves should be backed up before play.
