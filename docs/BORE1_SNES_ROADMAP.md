# BORE 1 SNES continuation roadmap — original November 30; updated December 3, 2026

## Current priorities (supersede historical numbering)

Repaired M60 passed all 19 gates on main at `2050853`. M61 implements the next memory, music and GBA gameplay items below. Follow the current release record before extending the cartridge. [M60 suite](https://github.com/masong0508-lab/bore-gba/actions/runs/47198223825) · [standard ROMs](https://github.com/masong0508-lab/bore-gba/actions/runs/47198223825/artifacts/15769754348) · [safe ROMs](https://github.com/masong0508-lab/bore-gba/actions/runs/47198223825/artifacts/15770994479) · [Handoff](BORE1_CODEX_HANDOFF.md)

| Order | Work | Acceptance |
| --- | --- | --- |
| 1 | Repaired M60 verified | 19 milestone jobs, GBA and historical native regressions passed. Four local ROMs and label maps matched the hosted packages. |
| 2 | M61 executable capacity | 500 standard / 454 safe bytes recovered before features. 1,161 stock / 376 SA-1 remain after the new code. |
| 3 | M61 native transitions | Queue the latest A request during upload. Compare actual first audible PCM and input frames against M60. A resident driver remains future work. |
| 4 | GBA venue, career and household systems | M61 ports Logic credit at eight existing activities and grocery delivery to active companions. Next cover individual schedules, relationships and more career skills. |
| 5 | Independent residence geometry, construction, landscaping, actual skating and campaign | Collision, doors, depth, ownership, actual trick goals; no house hub or playable prison; ten people visible max |
| 6 | Larger neighborhoods | Versioned terrain/lot migration before exceeding 16 lots or 24×24 native size |

The remaining roadmap is historical; its candidate labels do not override the current status.

## December 1 checkpoint
M41 passed all 14 candidate jobs and both regular workflows. M42 is the intervening menu usability candidate. Its local menu, relocation, growth and all nine inherited groups passed; real-emulator gate remains to be confirmed. See [M42 menu plan](superpowers/plans/2026-12-01-bore1-m42-menu.md) and [current build](../CURRENT_BUILD.md). The table below is the original gameplay roadmap; independent interiors and later gameplay milestones shift by one after the menu pass, rather than being silently dropped.

## Original M40 baseline
M40 at 1c8399540ca2a8dc926fbfd6acb433283665cef7 on main, not the independent native M10 line. Stock 4 MiB and experimental SA-1 8 MiB; 4,011 and 3,226 free bank-zero bytes respectively. Blank Town grows 16x16 to 24x24, 16 lots maximum; 705-byte terrain snapshot and explicit Save Game. Both exact-revision workflows passed.
- [M40 ROM and source kit](https://github.com/masong0508-lab/bore-gba/actions/runs/46323471363/artifacts/15335137630)
- [M40 emulator evidence](https://github.com/masong0508-lab/bore-gba/actions/runs/46323471363/artifacts/15334538970)
- [Current GBA package](https://github.com/masong0508-lab/bore-gba/actions/runs/46323471365/artifacts/15335291351)
- [Milestone inventory](BORE1_MILESTONE_INVENTORY.md)

## Ordered work (original proposed numbering)
| Milestone | Gameplay goal | Acceptance gate |
| --- | --- | --- |
| M41 | Same-town relocation economy; later property purchase and sale accounting | Initial home choice free; normal visits free; explicit move shows cost, checks funds and residential destination, preserves both layouts, saves and reloads correctly. No fee on rejected/current-home choice. |
| M42 | Independent residence geometry and house construction | Per-lot dimensions, collision, furniture, doors, camera and save compatibility; no overlap or unreachable exits. |
| M43 | Autonomous housemates and relationships | Individual needs and activities, direction/stride, bounded per-frame scheduling and readable household interactions; reference preserved native M7. |
| M44 | Careers, skills, family progression and community venues | Meaningful actions affect needs, money and progression; distinct persistent outcomes and no reward exploits. Reference GBA and preserved M8/M9 flight and visitor work. |
| M45 | Integrate skating into the isometric game | Native M10 momentum, ollies, grinds, combos and bail recovery; park entrance/exit and no accidental campaign or cash changes. |
| M46+ | Larger neighborhoods, more lots, connected destinations, fuller GBA parity | Design versioned terrain/lot storage and migration first; bounded tile rendering, navigation, save and both mapper budgets. 32–64-cell towns are a target, not a current capability. |

Reassess ordering after each measured build; do not substitute the separate native prototypes for the recovered isometric line. Do not claim GBA parity before feature-by-feature testing.

## Continuity and release gates
Read AGENTS.md, CURRENT_BUILD.md and the inventory at the freshly fetched main tip before implementation. Compare remote and saved milestones; audit relevant open PRs. Preserve the 401-file M35 manifest, historical M35–M40 cartridge hashes, separate native M5–M10 and historical GBA V15/PR102 packages. Retain 11 visible SNES songs, original fast Tree-Age, title-only Dipper, 30 SNES voices and 54 original GBA voices; do not re-add EXCUSES, Earth or Sunman Sunrise to SNES. Keep historical audio experiments rather than deleting them.
Keep all executable code below $FFC0 unless a deliberate mapper-safe banked architecture is introduced and tested; preserve M40 table mapping, SRAM bounds and existing WRAM. Measure instruction/VRAM work and distinguish it from physical FPS. Test new behavior against actual emitted instructions, all nine inherited groups, old and new batteries, stock NTSC/PAL and SA-1 NTSC in Snes9x. Hardware validation is still outstanding.
Publish reviewed changes directly to main with an expected-head lease and no force push. Do not overwrite unrelated GodGuy work. Keep previous artifacts reproducible. Record exact revision, checksums, test results, known limits and next task; package complete ROMs and source, not only patches. No untested candidate is a verified release.

Detailed first slice: [M41 relocation plan](superpowers/plans/2026-11-30-bore1-m41.md).

## M43 Options checkpoint
M42 verified all hosted workflows. M43 intervening Options pass adds eight working category tabs with native behaviors, explicit-save safety and backward-readable batteries. See [implementation plan](superpowers/plans/2026-12-01-bore1-m43-options.md). Independent interiors and property economy remain next after hosted gates.

## M44 reliability checkpoint
M43 failed its three full-system save-confirmation gates. M44 defers the notice to the next vblank and introduces a confirmed reset of seven preferences without changing life or SRAM. Keep M42 as verified fallback until M44 gates pass. See [plan](superpowers/plans/2026-12-01-bore1-m44-reset.md). This is a reliability pass; independent interiors and other original gameplay targets remain pending.

## M45 revised gameplay direction
M44 verified all hosted checks. User requires actual GBA-inspired life gameplay, no separate house hub, no playable prison (chance outcomes and pop-ups only), and at most ten visible people on any screen. M45 adds shift/skill progression, social bonds, housemates and abstract justice. Next focus on individual household needs, relationships, bounded autonomy, jobs, family and skating rather than a house hub. Read [M45 plan](superpowers/plans/2026-12-01-bore1-m45-life.md).

## M46 household checkpoint
M45 passed build/model checks but failed the bank-approach emulator route. M46 fixes the route and adds per-companion needs, friendship, round-robin self-care and selective social actions with save migration. M44 is verified fallback pending M46 hosted results. Next reclaim code-bank capacity and port real movement, individual activities, careers/family progression and skating. See [M46 plan](superpowers/plans/2026-12-02-bore1-m46-household.md).

## M47 household navigation checkpoint
M46 verified all hosted gates. M47 adds bounded native companion movement, urgent requests, care on arrival and a current-task display. Reclaims code space and leaves SRAM unchanged. No new house hub, prison scene or actor slots. Next improve movement animation/depth ordering, personal schedules, aging, career/family mechanics and skating. See [M47 plan](superpowers/plans/2026-12-02-bore1-m47-navigation.md); promote only after hosted gates pass.

## M48 cross-port checkpoint
SNES: lowest-need priority, existing native stride/idle frames, unchanged saves and cap. GBA: equivalent rectangular vacancy tests reduce lot scans in new construction; resize first-match behavior preserved. See [M48 plan](superpowers/plans/2026-12-02-bore1-m48-cross-port.md). Hosted gates remain required; no FPS claims. Next: directional and depth-aware actors, individual schedules, career/family/skating parity, and further measured GBA editor/rendering improvements.

## M49 cross-port coherence checkpoint
M48 verified all hosted gates. M49 reciprocal player/furniture collision, travel route reset and idle fast path preserve M48's life systems and saved records; GBA shares cached construction fit across the preview and panel. Six SNES focused groups and flow passed locally. Complete hosted gates before promotion. See [M49 plan](superpowers/plans/2026-12-02-bore1-m49-collision-preview.md).

## M50 direct social and thumbnail checkpoint
M49 verified all hosted gates. M50 brings contextual A-at-housemate access and population-aware walking to the existing home. GBA thumbnail diagonal ownership is pixel exact and preserves shared scratch. No save or actor expansion. See [M50 plan](superpowers/plans/2026-12-02-bore1-m50-direct-social.md); complete hosted gates before promotion. Continue directional art/depth, personal schedules and career/family/skating parity.

## M51 graphical Options checkpoint
Adapted GBA's actual tab icons, rounded pale-blue panel, selected green controls, value wells and help to native SNES tiles. No new saved fields, options semantics or gameplay scenes. Three focused groups passed both models, previous hashes exact. GBA thumbnail compile fix retains pixel-equivalence and M50+ walking test observes each frame. Hosted gates pending; M49 verified fallback. See [plan](superpowers/plans/2026-12-02-bore1-m51-options-art.md).

## M52 UI refinement checkpoint
Rounded pale-blue and sage-green surfaces, softened native glyphs/icons, single track/knob indicators, action-specific controls, cohesive help/footer. No extra save fields or settings. M51 passed all three emulator gates and regular builds; nine inherited adapter errors repaired by M52 m35 export. Local focused, flow and geometry passed; remaining hosted checks required. See [M52 plan](superpowers/plans/2026-12-02-bore1-m52-ui-refine.md). Preserve original GBA behavior and previous source.
