# BORE 1 SNES M41 relocation candidate

M41 extends the M40 isometric line. In the neighborhood atlas, select a residential lot, hold SELECT and tap X to make it the primary home. The fee is 10 Jenes (a deliberately simplified SNES economy). The atlas displays available cash and the relocation shortcut. A visits without changing ownership or money; X alone opens the venue directory. Initial home selection with A is free. Choosing the existing primary home does not charge a fee. The neighborhood editor still uses SELECT+X to grow Blank Town.

Only the single primary home index changes; this does not implement multiple property deeds, selling, mortgages or cross-town moves. Old and new houses retain their individual layouts. Save Game is explicit, with no new save fields. Stock and experimental SA-1 keep the M40 cartridge sizes and all bytes outside bank zero, including music, voices, art and relocated tables. The candidate uses 175 extra bank-zero bytes (3,836 stock and 3,051 SA-1 bytes remain).

## Build and test
From the repository root, with Python 3, Pillow, NumPy and SciPy:

```sh
python snes/bore1/milestone41/build_milestone41.py --out-dir build/m41
python snes/bore1/milestone41/test_milestone41.py -v
python snes/bore1/milestone41/verify_m41.py all --out-dir build/m41/verification
```

The focused tests execute the emitted instructions on both mappers. The negative `--red` run against M40 is expected to fail the new behavior. The inherited adapter runs M40 growth and all nine prior regression groups on M41. The system route `smoke_snes9x.py` uses a genuine M40 growth battery and validates controller relocation, insufficient funds and a fresh-process Continue with stock NTSC/PAL and SA-1 NTSC. Run via the candidate CI workflow; no claim of a real-emulator pass until that gate is green.

M40 remains the latest fully verified release until the new candidate completes every gate. Physical hardware remains unverified. Read the roadmap and M41 plan before adding larger ownership or storage features.
