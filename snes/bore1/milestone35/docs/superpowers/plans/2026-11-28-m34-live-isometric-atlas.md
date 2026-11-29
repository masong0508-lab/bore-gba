# M34 implementation record

- Red: `test_m34.py --red` fails on M33's static atlas map tile IDs.
- Green: banked 2:1 isometric starter rasters, seven disjoint pixel-ownership fragments per 8x8 tile; compose only affected tiles on atlas entry; runtime lot markers from saved coordinates.
- Check every starter map, all lot markers, modified terrain, construction travel, OAM cleanup, saves/older-save migration, and all inherited regression groups. Fix accidental editor-brush retention; keep M33 reset behavior. Correct initially stale regression-runner import; discard preliminary M33 results and rerun M34.
- Release: verify both emitted cartridge images reproducibly, compare unchanged banks and GBA payloads, package documentation and tests.
