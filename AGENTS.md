# Bore 1 builds

Read `CURRENT_BUILD.md` and `docs/BORE1_MILESTONE_INVENTORY.md` before choosing a baseline. Current SNES is M39, extending M38, M37, M36 and the recovered M1–M35 chain at `snes/bore1/milestone35/source/snes`. Keep M35/M36/M37/M38 builders reproducible. The separately numbered native M5–M10 line at `snes/bore1/milestone5` must not replace that chain. Keep original milestone archives and hash manifests under `recovery/`.

Preserve the two historical GBA variants and their own 14 matching expansion patches. Build current GBA from the repository root and retain newer main fixes. Keep all 54 original GBA voice clips and the six native songs and 30 voices in M39. The user rejected adding Earth and Sunman Sunrise; do not import the extra-song M11 detour.

GBA save records share a small address range. Run `tools/test_skategoals_save.py`, `tools/test_skategap.py` and `tools/test_lineage_save.py` after changes to goals, save-chip detection, household import or lineage. Check the actual neighboring record bounds, the full 48-lot neighborhood limit and older household formats before allocating bytes that appear unused in current saves.

Run `tools/test_neighborhood_integrity.py` after changing neighborhood storage, automatic venue placement, venue load policy or travel returns. Valid authored venue rooms take precedence over automatic size/template upgrades. Save the active live lot after travel, preserve roads using the existing manual vacancy rule, and use free lot indices during district growth. Preserve the bounded HOUSE/TOWN retry bindings and their slot-identity/context guards; a save failure test must also cover clearing the fault, retrying and reloading the latest state.

Construction-space searches preserve Chebyshev distance with row/column tie order. GBA tests also cover the first destination preview before a second A places the lot, bounded legal-candidate work and unchanged terrain on failure. SNES SELECT+A only finds space; ordinary A keeps its placement/rejection behavior. Multi-cell preview jumps must clear the complete old footprint, including gold-to-gold jumps after construction. M39 uses transient WRAM `$0183`–`$018B`; do not allocate over it or assume packed text uploads retain the old DMA register effects without checking the call sites.

Start Bore 1 GBA, SNES and expansion work from a freshly fetched `origin/main`. Check open pull requests for Bore 1 changes and compare their commits with `main` before building. Include outstanding Bore 1 content in the integrated build. Pull requests for other games and ports belong to their respective projects.

Run the relevant GBA and SNES checks, then push completed Bore 1 changes to `main` unless the user specifies another destination. Verify the workflows for the pushed commit and use their artifacts when sharing a build.

Update CURRENT_BUILD.md at each completed checkpoint with source paths, tests, limits and next work. Account for saved and remote milestones before calling a baseline current. Preserve recovery checkpoints in Git before lengthy work and verify their exact commit IDs. Milestone numbers alone are not enough to identify the current game.
