# BORE 1 SNES M40

M40 adds one growth step to the neighborhood editor. In **Blank Town**, hold **SELECT** and press **X** to expand from 16×16 to 24×24. The editor displays `SEL&X / GROW` while the town is compact and `24X24 / MAX` at full size. The shortcut works with paint and construction brushes. B, Y and START return to the atlas. A still paints or builds, SELECT+A still finds a construction site, and X alone still visits the lot under the cursor.

The 320 new cells inherit bare dirt or sand from the old southeast corner when present, with grass as the default. Roads and avenues on the old east and south edges extend straight for eight cells. Extensions use bare terrain, and the new southeast square stays ground. All 256 old cells and all 16 lot slots keep their bytes. The expanded boundary supports cursor coordinates through (23,23), plots from 3×3 through 10×10 and the same 16-lot limit.

## Saving and restoring town size

Use the existing **Save Game** action to keep growth. An earlier compact save still opens at 16×16. Each verified Blank Town record identifies its size through the last terrain cell, at `LAND+575`. Production compact saves contain the void code 112 there. Growth replaces all new cells, and later paint and construction produce values below 112. The loader restores 24×24 only after the existing magic, sum, XOR and lot-count checks pass, the full record has been copied, and this last cell is below 112.

The two alternating snapshots keep the existing 705-byte terrain record, comprising 576 terrain cells, 128 lot bytes and one count. A damaged selected terrain record restores the town seed while preserving valid core life. A damaged newest core can recover the previous matched life and terrain snapshot.

## Bank-zero capacity

M40 moves four read-only tables out of the program. The five readers use 65816 long-indexed loads. All executable routines remain in their original bank.

| Table | Bytes | Physical ROM offset | S-CPU low address |
| --- | ---: | --- | --- |
| Campaign goals | 1,024 | `$200000` | `$8000` |
| Background and object lighting | 512 | `$200400` | `$8400` |
| Material lighting | 512 | `$200600` | `$8600` |
| Furniture lighting | 512 | `$200800` | `$8800` |

The stock 4 MiB LoROM reads this page through bank `$40`. The experimental 8 MiB SA-1 cartridge reads it through bank `$80`. The builder checks the complete 32 KiB page before writing. The four tables occupy the half-open physical interval `[$200000, $200A00)`. All four exported table labels carry full 24-bit S-CPU addresses.

Relocation releases 2,555 bytes, and the growth, sidebar and restore path use 271 bytes. The first unused addresses are `$F015` on stock and `$F326` on SA-1, leaving **4,011 bytes** and **3,226 bytes** respectively before `$FFC0`. The growth loops reuse the engine's synchronous direct-page `TMP` byte at `$13` for base ground until the last new cell is written. The existing map and brush renderers then use their regular scratch. Growth allocates zero new WRAM or SRAM bytes and leaves M39 finder storage at `$0183–$018B` untouched.

## Build and verify

Run from the repository root with Python and Pillow.

```sh
python snes/bore1/milestone40/build_milestone40.py --out-dir /tmp/bore1-m40
python snes/bore1/milestone40/test_milestone40.py -v
python snes/bore1/milestone40/test_m40_tables.py -v
python snes/bore1/milestone40/verify_m40.py all --out-dir /tmp/bore1-m40/reports
```

The builder writes `bore1-m40-stock.sfc` and `bore1-m40-sa1.sfc`. The growth tests exercise controller priority, every terrain cell and lot byte, rectangular previews, both atlas views and save recovery on both cartridges. They generate compact fixtures with the preserved M39 builder and its native save routine. The table tests execute both cartridges' goal and lighting routines, compare the complete CGRAM results and all 1,024 goal slots, and check the relocated bytes against hash-pinned M39 ROMs. The inherited verifier accepts an individual group name in place of `all`. These checks use instruction models. Physical-console validation is outstanding.
