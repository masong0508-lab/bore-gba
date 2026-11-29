# BORE 1 for SNES · Milestone 8

Start at home. Walk with the D-pad and press **A** at the door to go to town. Use **Select** to cycle campaign groups and **X** to switch campaigns within a group. The bottom of the screen names your current campaign. Press **Start** at home or in town to save. M5, M6 and M7 campaign progress carries over, including earned objectives waiting for turn-in.

## Play BORE-OUT MAN

Select **BORE OUT MAN**. The top line shows the next objective. For a shift, supplies or training, use **A** at the workplace, shop or park in town. For rest, use the bed at home. For orbital work, press **A** at the town's **PORT**, then press **A** on the indicated station console. Press **B** to land. After each objective, visit the mission desk in town to receive credit and see the next task.

The SNES adaptation has four missions with four objectives each. The other seven campaigns also show when you have earned a turn-in or completed the campaign. The GBA edition has its own mission sequence.

## Build

From this directory, follow the [M7 setup](M7_README.md#build-and-verify) to generate the music, then run

```sh
python test_milestone8.py -v
python build_milestone8.py bore1-m8.sfc
```

The `bore1-snes-m8` Actions artifact includes the ROM and its SHA-256 checksum.
