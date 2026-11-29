# BORE 1 for SNES · Milestone 10

## Free skate

Leave home through the town door. Find the **BOARD** rack beside **PARK**, stand on it and press **A**. Practice uses a loaner board. The original park still restores Fun and counts toward park objectives.

| Control | In practice |
|---|---|
| Hold Right | Push along the lane. Release to coast and slow down. |
| Tap A while rolling | Ollie. Jump again soon after landing to link the tricks. |
| Hold X while descending onto the rail | Lock into a grind. Hold X through the end or tap A to ollie off. |
| Press B | Return to the board rack. |

Try jumping a few board lengths before the left end of the rail. A clean ollie earns five points. Holding the grind earns points along the rail. After a clean landing, the combo stays live briefly before it moves into **BANKED**. Missing the catch or letting go mid-grind sends you back to the start and costs the live combo. Cross the finish to loop the course with your banked score. Practice tracks up to 999 points per visit. Leaving ends the session. Household cash and campaign progress are separate.

## Home, town and saves

Walk with the D-pad and press **A** to interact. **Start** saves at home or in town. M9 saves carry over, including the five-mission BORE-OUT MAN campaign. See the [homecoming](M9_README.md) and [flight controls](M8_README.md) for that campaign.

## Build

Use the [music setup](M7_README.md#build-and-verify), then run the following from this directory.

```sh
python test_milestone10.py -v
python build_milestone10.py bore1-m10.sfc
```

The `bore1-snes-m10` Actions artifact contains the ROM, controls and SHA-256 checksum.
