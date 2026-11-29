# BORE 1 continuation: construction and save continuity

## Intent and authority

Continue the user's existing BORE 1 improvement work directly from refreshed
`origin/main` (`5fa83381b6f721ef0f0929ba8d74718f6706bfda`). The user has already
requested continued development and verified direct-to-main integration across
GBA and SNES. This is a bounded continuation of `CURRENT_BUILD.md`, not a new
game direction or a replacement baseline.

## Goals

1. Make the current SNES land editor explain whether a 3 by 3 residence or
   community lot fits, show the affected footprint before construction, and
   return to the same selected property and zoom/pan position. Avoid a complete
   576-cell map redraw after placing a nine-cell lot.
2. Correct verified GBA skating-goal persistence defects without damaging save
   chip detection, household compatibility records, or prior goal progress.
   Investigate the 16-bit ledgers against the actual 48-lot neighborhood limit.
3. Build, review, test and push the completed changes to main, then verify the
   GitHub workflows for the exact resulting commit.

## Constraints

- Scope is BORE 1 in `masong0508-lab/bore-gba`; preserve the GodGuy subtree.
- Preserve all 401 M35 source-kit files and all archived variants and patches.
- M37 extends M36; never replace the recovered chain with native M5–M10.
- Retain six current SNES songs, 30 SNES voices and all 54 original GBA voices.
- Do not import Earth or Sunman Sunrise.
- Keep SNES stock 4 MiB and experimental SA-1 8 MiB, their mapper fields and
  save schema; existing graphics and audio banks remain byte-identical.
- Keep GBA seven-expansion combinations and legacy save compatibility.
- Validate on emitted SNES instructions and Snes9x stock NTSC/PAL and SA-1;
  do not claim physical hardware testing or measured FPS improvement.

## Approach and decisions

The implementation uses the established native 65816 emitter and Python build
pipeline for SNES, plus the existing GBA C save/goal code. A new M37 wrapper
keeps historical builders intact. Replacing the renderer or merging the
independent M10 game into M36 would widen the change and obscure the recovered
baseline; neither is needed for this construction pass.

Construction validation and preview share the same footprint rules. Reasons
are checked in this order: town lot capacity, town edge, occupied lot, water,
road. Failed placement changes no terrain or lots. Ordinary terrain painting
and X-to-visit retain their controls. Leaving with B, Y or START preserves atlas
selection and camera; entering a venue keeps its established entry flow.

GBA storage decisions must follow executable reproductions using the actual
save map. The observed current overlap is the goal ledger at 4825–4863 with the
SRAM boot-probe backup at 4840–4843. The gap ledger at 4976 also overlaps a
read-only historical family-age annex, not the current household writer. Do
not describe that legacy overlap as corruption from ordinary current saves.
Any relocation must have explicit bounds, legacy import, corruption handling
and retained one-time rewards. Record the exact chosen storage in the plan
before implementing the migration.

## Completion evidence

Failing regressions must reproduce the original relevant behavior, then pass
against the new implementation. Re-run relevant existing GBA host tests, all
nine inherited SNES groups and real-emulator smoke. Preserve hashes and include
the exact main commit and any remaining limitations in `CURRENT_BUILD.md`.
