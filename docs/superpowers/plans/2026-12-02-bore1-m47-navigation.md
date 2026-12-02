# M47 autonomous household navigation

Baseline: M46 at e9a2d37445a93f6d3b651ad7e125db2ff30cca56, all three workflows green. The unfinished earlier prototype was not found on main or in the recovered source kit. Rebuild in a distinct successor. No house hub, no playable prison, at most ten visible people; retain stricter eight-member household.

- Replace statistical-only at-home care with persistent-in-session urgent requests and real adjacent fixture arrival. Keep M46 off-home behavior and all save records.
- Use a precomputed graph, at most four neighbor candidates, round-robin scheduling and collision checks. Defer the one-sprite OAM write to the next synchronized frame. Preserve older renderer paths.
- Relocate immutable goal/campaign text, verify exact M46 bytes and ROM hashes, keep all original M35 files. Test all goals, crowded routes, obstruction, menus, saves and all inherited systems. Run real emulator routes before promotion.
- Display pending destination and last care. Shared meals cancel pending meal trips. Document transient memory, remaining code space and limits. Next port walk animation/depth, schedules, aging, career and family mechanics, and skating.

See [M47 implementation](../../../snes/bore1/milestone47/README.md) and the current build handoff.
