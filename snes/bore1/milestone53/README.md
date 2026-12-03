# M53 development candidate — cleaner menus and native music work

Baseline: verified M52, 5db52cb4aee79931ffbb0f0923f900b6d42e6f22. M52 remains the verified release. No historic build sources are changed.

The standard candidate reduces repeated Options headings, redundant descriptions and persistent three-line controls; keeps contextual descriptions, notices, all input, reset, save functionality and the full How to Play screen. Matching ordinary menu navigation footers become shorter. No HUD functionality, save or existing song data is removed.

The separately labeled fast experimental build increases the existing byte-sized bounded SPC upload counter from 128 to 192. The instruction-model test compares complete payloads and transfer-frame counts across all existing tracks on stock and SA-1. This is not evidence of hardware timing or an emulator pass. Before promotion, run all inherited M52 groups and real Snes9x NTSC/PAL/SA-1 tests with audio/visual timing verification. Do not distribute the experimental variant as verified.

Three standalone native SPC conversions are queued from the actual GBA Toukebox bank: AIM AND SHOOT (priority, C# Hijaz), AMIGA MUSIC and EMERGENCY ON THE DANCE FLOOR. The converter preserves the full source duration, demands at least 90% event retention and verifies playback through libgme. These tracks are not yet integrated into M53's Jukebox or ROM. Next step: inspect conversion reports, allocate non-overlapping physical ROM banks, extend the native dispatch and playlist, and test all track switches and save compatibility. Earth and Sunman Sunrise remain excluded.

The workflow packages candidate ROMs only after its focused model tests pass; standalone track artifacts are independent. No claims of a completed release before CI and full-system gates.
