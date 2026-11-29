# BORE 1 for SNES · Milestone 9

Open `bore1-m9.sfc` in a SNES emulator. Walk with the D-pad, press **A** to interact and press **Start** at home or in town to save. **Select** cycles campaign groups and **X** switches campaigns within the selected group.

## Planet Earth Is Blue

After the fourth BORE-OUT MAN mission, return home. Your neighbor is waiting. Stand next to them and press **A** for a hug. Use the **PHONE** between the fridge and bed to invite them over, then stand beside them and press **A** to tell the flight story. Visit the mission desk in town for the final reward. The visit works with a one-person household or a full house.

The first four missions use the [orbital station and town objectives](M8_README.md#play-bore-out-man). An M8 save that finished those missions opens the homecoming. If you save during the visit, your guest returns when you reload. Keep a copy of your earlier SRAM if you plan to return to M8, which supports four missions.

## Build

Generate the native music following the [M7 setup](M7_README.md#build-and-verify), then run from this directory

```sh
python test_milestone9.py -v
python build_milestone9.py bore1-m9.sfc
```

The `bore1-snes-m9` Actions artifact includes the ROM and its SHA-256 checksum.
