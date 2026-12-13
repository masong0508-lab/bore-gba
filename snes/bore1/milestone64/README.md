# BORE for Super NES • M64

Open **BORE-FX2.sfc** in Snes9x. Select Create a Bore from the main menu. Y turns the model a quarter turn. The [player guide](START_HERE.txt) covers all four tabs, jobs, moving in and continuing a life. BORE.sfc runs on the stock mapper. BORE-SA1.sfc is a separate experimental target. All three share the same game rules and playable towns. The numbered BPS packs and Danny Steel remain on GBA.

## Super FX 2

The FX2 build targets the Snes9x 4 MiB Super FX mapping. It uses the GSU for the character portrait in Create a Bore. The game world and simulation still run on the S-CPU. The four projections are authored at build time in studio.py. Each becomes a stream of IBT, COLOR and PLOT instructions. At runtime the S-CPU selects a view and copies its program to aligned cartridge RAM on first use, then starts the GSU with CLSR=1. The GSU plots 6,144 pixels into 4bpp tiles and stops. The S-CPU checks completion, returns bus ownership, transfers the tiles to VRAM and sets the palette. Tint changes reuse the rendered tiles. The other cartridges use prepacked tiles for the same four views. This release has no free camera or real-time polygon engine.

superfx.py relocates high ROM data and code. The low 2 MiB keep their LoROM mapping. The upper 2 MiB use S-CPU banks E0–FF, including F0:8000 for the extended code. Old stock/SA-1 table positions remain unchanged in those builds. FX2 keeps the same physical offsets for the four immutable terrain tables with CPU reads through E0. The first 4 KiB of cartridge RAM hold the battery. Screen data starts at 70:1000 and transient programs start at 70:4000. This assumes Snes9x provides working RAM beyond the saved prefix. The bsnes libretro core at 11fa5e7608b6cc887d900541feef38a5947a8c6f only exposes 2 MiB through its GSU board and showed a black screen on FX2. Use BORE.sfc with bsnes. It reached the creator and the first home there. Other emulator memory maps, flash carts and original hardware are unverified.

## Create a Bore

Use presets or choose independent skin, hair, shirt and trouser colors. The sprite palette follows the time of day. Each new life can start in one of eight careers. Pro Skater still requires a qualifying run. Pause and My Sim show the six-character player name. Create a Bore edits a draft. B cancels and Start accepts, with the original explicit Save command still required to persist a life.

WRAM 1C64–1C87 holds the live profile, draft, view and program cache state. Each save slot uses eleven bytes starting at battery offset E18 + 64 × slot. The optional version, bounded fields and rotating check bind the record to the underlying save. A missing or damaged name and tint record falls back to the original preset. M62 skills and employment remain independent. The S-CPU has 957 bytes free before FFC0 in stock and FX2, and 172 in SA-1.

## Build and verify

The offline source archive includes all four pinned M61 cartridge and label inputs. From the archive root with Python 3.11 or 3.12 run

```sh
python -m pip install Pillow==13.0.0
m=snes/bore1/milestone64
python "$m/build_milestone64.py"
python "$m/package.py"
```

In a full checkout supply the M61 inputs recorded in ../milestone62/inputs.json. See .github/workflows/bore1-m64.yml for the M42 save fixture, the M60 audio reference and the pinned Snes9x build. verify_system.py runs stock NTSC/PAL, SA-1 NTSC and FX2 NTSC/PAL. The new controller route checks four distinct VRAM hashes and a cached turn, complete images on every transition frame, the GSU stop signature, cancel, custom job, name, tint, explicit saves, cold Continue and a damaged record. Stock and SA-1 also run the inherited instruction models. Keep M63 as a fallback and use cold starts when switching cartridges.
