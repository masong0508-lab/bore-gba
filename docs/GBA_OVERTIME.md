# BORE Overtime · GBA expansions 4–9

## Verified depth edition and next update candidate

The complete EP1–9 depth edition at revision `d4a8799` [passed all configured hosted gates](https://github.com/masong0508-lab/bore-gba/actions/runs/48712227923). [Complete GBA cartridge](https://github.com/masong0508-lab/bore-gba/actions/runs/48712227923/artifacts/16486534496) · [six separate EP4–9 patches](https://github.com/masong0508-lab/bore-gba/actions/runs/48712227923/artifacts/16485489236). The numbered patches still require the December 9 input. The cartridge includes the earlier resident improvements and the slim BALLZ, warehouse depth and waterfront art changes.

The next candidate uses the spare high bits of the first travel-code symbol to record your current stop. On the waterfront, open Notes to see the eight-character code and return destination. Resume restores that stop; older codes still load at the apartment. Native visits continue to import the active Bore's appearance. This is not an automatic battery-save integration. New location codes require the new candidate; old editions will reject them. The source candidate also prepares a separate direct BPS refresh from the verified depth edition, installing EP4–9 while preserving whether EP1–3 were installed. Back up your .sav separately. A native base-source room-scoring optimization is being tested independently and is not retroactively included in the December 9 binary overlay.

## Earlier verified resident set

The six-patch resident build at revision `d4b18da` [passed all configured hosted gates](https://github.com/masong0508-lab/bore-gba/actions/runs/48710754544). [Download those patches](https://github.com/masong0508-lab/bore-gba/actions/runs/48710754544/artifacts/16486750553). It includes the live appearance handoff, route guidance, kingdom market calendar, Fruit Trail undo and full Gold Watch undo. The native bridge restored the base framebuffer and palette and preserved 16,384 sprite-memory bytes in its fixture. Physical cartridge timing remains unmeasured.

The subsequent depth candidate tapers BALLZ joint radii without changing native combat geometry, shades warehouse tiles with oblique faces, and bakes building sidewalls and paving seams into Last Tram's existing background allocation. It requires another hosted verification. The workflow also assembles a separate complete GBA cartridge after the candidate gates pass; the six numbered BPS files remain a separate download.

The kingdom's Royal Dispatch now defaults to the active premium order or the closest upcoming premium window. In Fruit Trail, **Select** undoes a move and restores any fruit collected by that move; A still resets. The Gold Watch retains all 99 turns for undo, instead of only the most recent 64. These changes are source candidates until the native regression suite passes.

On the Last Tram waterfront, **Up/Down** cycles between no tracking, Move In, On Tour, and Key Run. The active story objective appears below the street, with the destination and shortest shoulder-button direction. It directs you to the cafe to earn money if you cannot afford the first apartment upgrade. Once requirements are met it points to the tram. Completed Waterfront Run shifts now qualify toward Key Run; express deliveries earn rank 2 and ordinary deliveries rank 1, without lowering an existing rank 3. The legacy travel code retains this rank. Tracking itself is temporary and does not change the save format.

The new candidate keeps your controlled Bore's appearance for both stories. Load your life first, open **Pause → Story → Expansion Packs**, select EP5 for the warehouse, or press **Select** on that shelf for EP9. The warehouse has no embedded locker. Last Tram replaces the apartment creator with a read-only check-in. The title's old EP9 shortcut can still resume legacy travel codes; starting a new trip requires a live life. An existing travel code preserves its episode progress, while the live resident overrides its appearance when resumed from Story.

The native appearance is a reduced sprite projection of skin, hair, headwear, face, build and clothing; the base game's household and battery are not altered. Episode time, cash and other progress still use the existing travel code, not the base save. The standalone EP5 cartridge retains its own optional wardrobe because no native resident exists there. Fighter creation remains unchanged. The previous verified download continues to use the routes described below. Do not treat this candidate as released until its build and controller checks pass.

## Install EP4 through EP9

Extract the six BPS files. Start with a copy of the December 9 **BORE** GBA base or full ROM. In your BPS patcher, apply EP4 through EP9 in numbered order, using the output of each patch as the input for the next. Your installed EP1–3 carry over.

## Bortua Fighter · Rival Circuit

Open **Expansions → 4 → Fight Modes → Rival Circuit**. Choose Arcade 2D or BALLZ 3D, then **Local Open**, **Club Cup** or **Masters**. Each card draws three different fighters from the nine-rival roster. You start every bout at full health. Two wins take the card, and winning all three earns a sweep. Before each bout, the Rival Scout names your opponent and gives a tip for that matchup. The score carries across the three bouts. After the final result you can replay the card or choose another one.

## Bore 1.5 · Waterfront Run

Press **Select** at the BORE title to enter EP9. From the waterfront, go to **Dispatch → Waterfront Run**. Choose **First Service**, **Show Call** or **Night Mail**. Each manifest lists three parcels, their senders and their recipients. Your bag holds two. Walk with Left/Right or use L/R to travel one stop. Press **A** at a listed address to exchange parcels and **Start** to check the manifest. Use **Up/Down** to highlight an unfinished parcel and **A** to track it. On the street, gold marks its next stop, mint marks yours, and the directions give the number of L/R hops. If your bag is full, the map points to the nearest recipient you can deliver to. Free a slot and it points back to your pinned pickup. Deliver the tracked parcel to return to automatic guidance. Choosing **Auto Guidance** also clears the pin. **B** closes the list without applying a change. Return to Dispatch and press **A** to sign off. First Service pays express for eight stop crossings, Show Call for ten, and Night Mail for six. Each allows four extra crossings for ordinary pay.

## Play EP5 · Doin' BorverTime

In BORE, open **Expansions**, select tile **5** and press **A**. EP5 installs its own tile and requires **EP4 Bortua Fighter** to play. Press **B** on the bay list to return to tile 5.

![Doin' BorverTime selected as tile 5 on the Expansion Packs screen](ep5-borvertime-shelf.png)

The new **Annex** is the fifth zone. Press Up from the Docks preview to jump straight there. Its six bays have minimum push counts of **19, 21, 23, 25, 27 and 29**. Gold means reaching par. A **Clean Shift** also requires finishing the attempt without the guide or undo. Restarting begins a fresh attempt. The bay preview and play screen show your best completed push count for that bay. The result tells you when you set or tie a record. Medals and records last until you leave EP5.

| Button | During a bay |
| --- | --- |
| D-pad | Walk, or push the crate in front of you. |
| L | Toggle the guide. Follow the dots and push the marked crate. After a detour, **REJOIN** marks a push that leads back to a verified route. **OFF ROUTE** means the guide could not find a one-push correction. |
| A | Undo one step. |
| Select | Rewind to just before the last recorded push, including any walking after it. |
| R | Restart the bay. |
| Start / B | Open help / leave the bay. Closing help returns to the screen that opened it. |

## More challenges

| Pack | Where to go | What to do |
| --- | --- | --- |
| **EP4 · Bortua Fighter** | Fight Modes → Rival Practice → Arcade Comeback or BALLZ Comeback | Beat any of the nine rivals from **25 HP against 100**. The roster shows the guard button for your mode. After a result, choose a rematch, a new rival or the exit. |
| **EP6 · The Land Borefore Time** | Press Select on chapter **1, 4, 8 or 14** and advance past Pip’s survey | Read the Royal Dispatch order, check the seasonal WANTED good, then take ten units of each requested good to the first storehouse’s wagon. Use HAND with empty hands and press A to sell. Before closing the wagon, choose **Royal Dispatch** to check the sale. Left/Right switches orders. Each row shows how many of that good you sold during this visit and how many you still have. When both quantities and payout match, the checklist shows **ORDER MATCHED**. Return to the wagon and press **B** to close the receipt. Your next visit starts a fresh checklist. |
| **EP7 · BOREagotchi!** | Handheld → Play → Firefly Flip | Light all nine fireflies within the flip allowance. Move with the D-pad and press A to toggle the chosen light and its orthogonal neighbors. Tap **R** to mark a lamp on a shortest solution. **NEED** gives the minimum flips still required, next to your remaining allowance. If you have too few flips left, Select retries the board. B or Start leaves. |
| **EP8 · BOREpilogue** | Hold R in an active mission journal to enter the Gold Watch | The six Appointments follow the 20 chapter watches. Match each hand to its own mint mark. L/R browses, L+R hints, A turns, Up undoes, and Down retries. **Min Left** shows how many turns the hands still need. If par or the 99-turn limit is out of reach, the display tells you when to undo or retry. Hold **R** and tap **Down** to switch between chapter watches and Appointments. Switching back returns to the last board you visited in that set. |
| **EP9 · Bore 1.5** | Press Select at the BORE title, take the waterfront to the Last Tram desk and choose Signal Box | Read the destination, use Up to flip the main turnout and Left/Right to flip the branches. Press A to dispatch early or let the timer send the train. Two errors end the shift. The desk also shows the next requirement for each ending. |

The EP6 challenge is scored by comparing the caravan receipt to the order on the survey card. Regular chapter progress and rewards still use the original tasks.
