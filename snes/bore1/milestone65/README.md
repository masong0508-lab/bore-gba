# BORE for Super NES • M65

Open **BORE-FX2.sfc** in Snes9x. Select Create a Bore from the main menu. Y turns the model 45 degrees. The [player guide](START_HERE.txt) covers all four tabs, jobs, moving in and continuing a life. BORE.sfc runs on the stock mapper. BORE-SA1.sfc is a separate experimental target. All three share the same game rules and playable towns. The numbered BPS packs and Danny Steel remain on GBA.

## Super FX 2

The FX2 build targets the Snes9x 4 MiB Super FX mapping. It uses the GSU for the character portrait in Create a Bore. The game world and simulation still run on the S-CPU. The eight projections come from studio.py. Each is a packed 64 × 96 indexed image with two pixels per byte. A 65816 block move copies one 3,112-byte record into cartridge RAM on first use. The GSU uses a small loop with opaque dithering, one color load per pair and two PLOTs to unpack the pixels into tiles. The S-CPU checks completion, restores bus ownership and transfers the result to VRAM. Later turns reuse the page for that angle. Tint edits only need palette changes. Together the eight records take 24,896 bytes, down from about 42.5 kB for the four unrolled M64 programs. Stock and SA-1 use prepacked tiles for the same eight views.

superfx.py relocates high ROM data and code. The low 2 MiB keep their LoROM mapping. The upper 2 MiB use S-CPU banks E0–FF, including F0:8000 for the extended code. Old stock/SA-1 table positions remain unchanged in those builds. FX2 keeps the same physical offsets for the four immutable terrain tables with CPU reads through E0. The first 4 KiB of cartridge RAM hold the battery. The eight rendered pages occupy 70:1000–70:8FFF and the scratch record starts at 70:9000. This assumes Snes9x provides working RAM beyond the saved prefix. The bsnes libretro core at 11fa5e7608b6cc887d900541feef38a5947a8c6f only exposes 2 MiB through its GSU board and showed a black screen on FX2. Use BORE.sfc with bsnes. It reached the creator and the first home there. Other emulator memory maps, flash carts and original hardware are unverified.

## Create a Bore

Use presets or choose independent skin, hair, shirt and trouser colors. Select swaps the most recent edit with the previous value, including its tab and focus. Check starting pay and the training skill in Job. A blank name becomes BORE. The sprite palette follows the time of day. Each new life can start in one of eight careers. Pro Skater still requires a qualifying run. Pause and My Sim show the six-character player name. Create a Bore edits a draft. B cancels and Start accepts, with the original explicit Save command still required to persist a life.

WRAM 1C64–1C9E holds the live profile, draft, view and program cache state. Each save slot uses eleven bytes starting at battery offset E18 + 64 × slot. The optional version, bounded fields and rotating check bind the record to the underlying save. A missing or damaged name and tint record falls back to the original preset. M62 skills and employment remain independent. The S-CPU has 957 bytes free before FFC0 in stock and FX2, and 172 in SA-1.

## Boardwalk Jam

From play press Start, Y, L, A. Land a flip and grind without bailing for a clean lap. Get all three for PERFECT 3/3. Press X at the finish to try again for one Rest. A and B return to My Sim. A qualifying 12-point score still opens Pro Skater. The clean count and hints live in WRAM 1CA0–1CA3 for this run only. The profile format stays at version 0x64 and best scores use the existing save record.

## Build and verify

The offline source archive includes all four pinned M61 cartridge and label inputs. From the archive root with Python 3.11 or 3.12 run

```sh
python -m pip install Pillow==13.0.0
m=snes/bore1/milestone65
python "$m/build_milestone65.py"
python "$m/package.py"
```

In a full checkout supply the M61 inputs recorded in ../milestone62/inputs.json. See .github/workflows/bore1-m65.yml for the M42 save fixture, the M60 audio reference and the pinned Snes9x build. verify_system.py runs stock NTSC/PAL, SA-1 NTSC and FX2 NTSC/PAL. The new controller route checks eight independent VRAM hashes across two rotations, complete images on every transition frame, the GSU stop signature, cancel, custom job, name, tint, explicit saves, cold Continue, undo and redo, a damaged record, clean and missed tricks, retry and the zero-Rest gate. Stock and SA-1 also run the inherited instruction models. Keep M64 as a fallback and use cold starts when switching cartridges.
