# BORE Overtime · GBA expansions 4–9

## Open the expansion set

Extract the ZIP and open **BORE-Expansion-Set.gba** in Pizza Boy A or another GBA emulator. EP1 through EP9 are installed. To carry over a household, give a copy of your battery save the filename stem **BORE-Expansion-Set** and keep its save extension. Start the game from the title screen.

## Play EP5 · Doin' BorverTime

Open **Expansions**. The included game already has **EP4 Bortua Fighter** and **EP5 Doin' BorverTime**, the two packs required to play. On the **Expansion Packs** screen, move to **5**, the crate between tiles 4 and 6, and press **A**. Press **B** on the bay list to return to tile 5. If a required pack is missing, the tile names the pack to install.

![Doin' BorverTime selected as tile 5 on the Expansion Packs screen](ep5-borvertime-shelf.png)

The new **Annex** is the fifth zone. Press Up from the Docks preview to jump straight there. Its six bays have minimum push counts of **19, 21, 23, 25, 27 and 29**. Gold means reaching par. A **Clean Shift** also requires finishing the attempt without the guide or undo. Restarting begins a fresh attempt. Medals last for the session.

| Button | During a bay |
| --- | --- |
| D-pad | Walk, or push the crate in front of you. |
| L | Toggle the guide. Follow the walking dots, then push the marked crate in the indicated direction. |
| A | Undo one step. |
| Select | Rewind to just before the last recorded push, including any walking after it. |
| R | Restart the bay. |
| Start / B | Open help / leave the bay. Closing help returns to the screen that opened it. |

## Patch an existing BORE game

1. Extract the kit. Open **BORE-1-5-Updater.html** in a browser on your device.
2. Choose your December 9 BORE base or full GBA file, a supported partial installation, or a previous Last Tram or Overtime ROM.
3. Choose **Select EP4 + EP5** to install the two packs required for the warehouse, or select all five pack updates. Download the patched game. This updater also includes EP9. To keep your pre-EP9 game at its current size, use **manual/BORE-EP4-8-Updater.html**.
4. Cold-boot the downloaded ROM. To continue your household, copy your battery save and give the copy the new ROM’s filename stem, keeping its save extension. Existing Last Tram travel codes also work.

## Play the other five challenges

| Pack | Where to go | What to do |
| --- | --- | --- |
| **EP4 · Bortua Fighter** | Fight Modes → Rival Practice → Arcade Comeback or BALLZ Comeback | Beat any of the nine rivals from **25 HP against 100**. The roster shows the guard button for your mode. After a result, choose a rematch, a new rival or the exit. |
| **EP6 · The Land Borefore Time** | Press Select on chapter **1, 4, 8 or 14** and advance past Pip’s survey | Read the Royal Dispatch order, check the seasonal WANTED good, then take ten units of each requested good to the first storehouse’s wagon. Use HAND with empty hands, press A to sell and B to see the combined receipt. Match its quantity and price to the order. |
| **EP7 · BOREagotchi!** | Handheld → Play → Firefly Flip | Light all nine fireflies within the flip allowance. Move with the D-pad and press A to toggle the chosen light and its orthogonal neighbors. Select retries the board. B or Start leaves. |
| **EP8 · BOREpilogue** | Hold R in an active mission journal to enter the Gold Watch | The six Appointments follow the 20 chapter watches. Match each hand to its own mint mark. L/R browses, L+R hints, A turns, Up undoes, and Down retries. From watch one, go back one page to try Sunday Service. |
| **EP9 · The Last Tram** | Press Select at the BORE title, take the waterfront to the Last Tram desk and choose Signal Box | Read the destination, use Up to flip the main turnout and Left/Right to flip the branches. Press A to dispatch early or let the timer send the train. Two errors end the shift. The desk also shows the next requirement for each ending. |

The EP6 challenge is scored by comparing the caravan receipt to the order on the survey card. Regular chapter progress and rewards still use the original tasks.

## Manual BPS installation

Use the offline updater for automatic source verification. For manual patching, apply each file to the output of the preceding step.

- **Before EP9.** Apply `manual/pre-EP9/BORE-Expansion-Menu.bps`, then the EP4 and EP5 files from the same folder. Add other packs as desired. To add EP9 as well, apply `manual/BORE-EP9-1-5.bps`.
- **Original Last Tram.** Apply `manual/BORE-EP9-Overtime-from-Last-Tram.bps` to update the shelf and episode. Then apply the EP4 and EP5 files in `manual/after-ep9/`.
- **Already on EP9 Overtime.** Apply `manual/BORE-Expansion-Menu-after-EP9.bps`, then apply the EP4 and EP5 files from `manual/after-ep9/`. The menu-only patch preserves your installed packs.

## Reproduce

Use the December 9 GBA directory from revision `f5f84638c1bb99205d2cbb5703d7a1089afe533d`, GNU ARM GCC 14.2.1, binutils 2.44, host GCC, Python 3, NumPy and Unicorn 2.1.4. The source tree has a dedicated **Build optional GBA expansion updates** workflow. It also rebuilds the prior release and tests both updaters in Chromium. The two verification manifests in `checks/` record the gameplay, patch and compatibility checks for the build you downloaded.
