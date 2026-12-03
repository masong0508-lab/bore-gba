# GBA final improvement pass — development checkpoint

Base: d3bbd12378ec8b42adb8a543558178c3be662758 (M61 documentation/cover plan; GBA and player-pack publish green). No open PRs found. This pass is **GBA only**, preserving M61 SNES and every previous game asset and save.

- Thumbnail scan: replace per-pixel signed projection divides with exact integer quotient/remainder steps. Keep current diagonal ownership, first-lot priority and shared scratch preservation; existing 770 framebuffer comparisons still required. No new persistent buffer.
- All seven expansion packs and base story: active mission resumes instead of restarting progress; SELECT reads accessible mission story briefing, and the closing story when already completed, without triggering objectives or changing SRAM. Respect pack installed/open checks. Preserve existing mission IDs, bit allocation and all story text.
- EP1 spacewalk: restore HUD when the old/new astronaut region overlaps the top, keep progress bar readable near the tether, and skip stable fixed panels unless overwritten. Original physics and O2 unchanged.
- EP7: COPY CAT memory activity, five rounds with increasing pattern length, original WHICH WAY retained; cancellation returns no reward. Existing GA_PLAY event and happiness logic reused. Validate imported pet form before indexing art, no save format changes.
- Base arcade: ORBIT SIGNAL, three lanes, 30-second run, three lives, incoming signals/debris, original ticket/logic progression and payment/refund rules.
- Packaging: keep full ROM/base/seven matching BPS, creator demo and original cover; EP1 scene cover based on actual station/spacewalk gameplay rather than a photo portrait. Do not replace supplied original art.

Verification: run test_gba_final_pass.py, test_nbthumb.py, test_expansion_menu.py, all original GBA suites, devkitARM size checks, original 54 voices, and all seven pack split/CRC combinations. Inspect hosted build and mGBA visuals before treating it as verified. Host arithmetic checks are not device FPS measurements. No new mission IDs or save schema changes.
