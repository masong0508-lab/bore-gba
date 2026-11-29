# GodGuy continuation and content recovery

## Intent and authority

The user requested continuing GodGuy from the newest commits and build,
integrating outstanding pull requests into main, improving the game, and
preserving forgotten additions. This is an execution of that continuation,
not a replacement game design.

## Current baseline

Start at main `f3bd85b4f8057882f7cb33582f328048d4e0c06c`. GodGuy's last
gameplay change is PR #100, merged as `7ad9acc6a84f585aaededbc177e14dc1eaf37bda`.
The 37 subsequent repository commits do not change GodGuy. The November 27
delivered package predates #100; it must not replace the newer source.

## Constraints

- Preserve shared DS, DS-mode DSi, and New 3DS-family gameplay, saves,
  soundtrack, films, creatures, powers, and world generation.
- Keep the New-series-only 3DS target. The repository's GBA/SNES games
  are BORE, not GodGuy.
- Preserve the smaller DS globe tables and every #100 living-world change.
- Preserve legacy save versions 11–14 and existing saved record sizes.
- Keep DSi extended mode, the GPU probe, and diagnostic builds separately
  identified; native builds do not certify physical-console performance.
- Work from current main and integrate verified work directly into main,
  retaining original PR ancestry and without force-pushing.

## Recovery approach

PR #97 is the only open PR. Its table-size optimization already exists in
#100, but its WORLD-tab globe and bounded sphere-edge calculation remain
unique. Merge its history while resolving the overlapping code in favor
of current behavior plus those unique additions. Blindly checking out the
old branch would lose #100; copying only its final files has the same risk.

Older PRs #58, #67–69, #72, #74, #94–96, #99 and #100 are already merged
or superseded with their content integrated. The old continuous-flight
renderer was deliberately superseded by the later cinematic recut; it
must not overwrite that recut. Recover visual evidence using the current
renderer rather than reviving obsolete renderers.

Further improvements must address demonstrated gameplay or performance
problems, with focused regressions and no removal of existing content.

## Demonstrated civic corrections

At the natural 1,500-tick event cadence, `tick % VIL_N` revisits only
two starting slots in the New3DS 200-town layout. Use the event ordinal
to rotate reconstruction across towns with eligible work, retaining
all existing eligibility, supply and plot-protection rules. This is a
scheduling correction; no saved cursor or new random draw is needed.

The newly enabled empty-world simulation also emits harvest, munchies,
festival and golden-age notifications without beneficiaries. Gate those
notifications on real eligible towns/creatures (including checking for
living folk after a town's last resident dies), preserving physical
weather and disaster events on empty planets and ordinary inhabited
behavior.

## Acceptance

The recovered WORLD preview must render in its free gutter without
changing controls. All native-layout globe/living-world regressions,
relevant existing tests, native DS/DSi/New3DS builds and packaging gates
must pass for the delivered revision. Record exact source SHA, native
build evidence, package hashes, and any remaining runtime limitations.
