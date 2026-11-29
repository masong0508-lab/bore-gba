# M35 native neighborhood zoom and free camera

- Rebuild M34 and preserve its hashes. Add controller regression for R zoom (red on M34).
- Keep the original mutable 24x24/16x16 terrain source, exact 2:1 map raster and all lot/save routes. Add a 2x view with native 32px model art, a camera centered on the selection, and L to return to overview.
- Precompute seed tile expansion into unused 12KiB tails of venue banks 40..54. Share existing fragment gather/composition for edited cells; double nibble bits through lookup tables. Only rebuild on viewport change.
- Add free pan with SELECT+D-pad, and SELECT alone recenters. Check all five towns, travel, lot selection, edit and reload, and four pan boundaries. Fix unused OAM size/position wrap exposed by the preview.
- Adapt to dense neighborhoods: if eight or more models are in the viewport, use 16px markers throughout that view. Test a valid 14-lot layout. Keep conservative maximum 34 tiles/scanline (including cursor).
- Preserve GBA ROMs/patches, native soundtrack and voice data, SA-1 worker, SRAM mapping, and existing game behavior. Run full model regressions and deterministic build checks.

Decision: nearest-neighbor terrain zoom, not a new high-detail terrain mesh or larger world. New 32px building artwork is separate. The zoom window redraws six seed rows on each pan; no measured FPS claim. Free camera does not change selection and may move it off-screen; recenter using SELECT. No SRAM changes.
