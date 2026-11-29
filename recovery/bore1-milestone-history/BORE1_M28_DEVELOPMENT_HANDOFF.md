# BORE 1 — M28 Player Flow and Native Music checkpoint

## Scope and priority
Continue BORE 1 only, not BORE 2. The user wants a real console game resembling the GBA version, NOT a debug-oriented prototype. Prioritize the actual GBA title/Play/create/save/options/expansions progression, visual clarity, audio quality and stable gameplay. Preserve both existing GBA build sets, 54 GBA voices, expansion patches and source references. Remove Sunman Sunrise only from active SNES music. Use both the 4 MiB stock and 8 MiB experimental SA-1 targets. Keep the 30 compressed SNES gameplay voice clips.

## Release images
- `BORE1_SNES_M28_Stock_32Mbit.sfc`: 4,194,304 bytes. SHA-256 `0dcddd421314bbd03b6cf84f399e1fa63a72d879c031e5c1986d48433fd3b557`.
- `BORE1_SNES_M28_SA1_64Mbit_Experimental.sfc`: 8,388,608 bytes. SHA-256 `25012afdf43a12bcfb519dc2f3608dd6dddd3df6cd0ecab23a8d07a78ddb879e`.
- Both reproduced exactly and passed checksum/header tests. Stock is the recommended compatibility candidate; the enhanced image requires actual 8 MiB SA-1 mapper support. Neither was tested in a full-system emulator or on hardware. No FPS claim. Back up saves first.
- GBA_V15 and GBA_Native_PR102 are byte-identical to the previous release, including their respective BPS expansion patches; do not mix bases. No new GBA build or repository change in this milestone. GBA reference commit `899950681bfc4ab324ed4e110522c6a59e3285cc`.

## Player-facing controls and flow
1. Boot to a title screen and press START. Main menu: Play, Create a Bore, Jukebox, Options, Expansions, How to Play.
2. Play offers Continue (valid saved life required), New Player and Visit Town. New Player offers Create a Bore, pre-made Bore, random Bore and Story Mode. Six existing appearance presets are supported. New lives do not destroy saved data until the player explicitly saves. This is **one logical player save with two fallback records**, not GBA multi-player slots or full household generation.
3. D-pad moves, A interacts, X rotates the isometric camera, START opens the pause menu. B leaves combat or backs out of a menu. Pause: Resume, Save Game, Build/Buy (home only), Story/Expansions, Options, Jukebox and Main Menu. Leaving a life offers Save and Exit, Exit Without Save, or Back. Options includes day length, camera, appearance and room style. Build/Buy currently opens the existing movable sofa/table editor, not a full GBA construction system.
4. The original 58 prototype goals/eight campaign ledgers remain. Story selection launches those existing objectives, NOT fully replicated GBA narrative stories. The legacy developer controls are accessible only after the title-screen debug code (Up Up Down Down Left Right Left Right B A, then START); ordinary gameplay no longer shows or depends on them. Do not reintroduce debug shortcuts as standard controls.
5. Menus pause life simulation, retain APU service, and avoid accidental life ticks for one frame on resume. The original GBA logo pixels and RGB555 colors were reconstructed from `source/titlelogo.h` at the reference commit; exact decoded logo FNV-1a 0x0d4b5a0d, 140x56. Menu styling follows the GBA six-destination hierarchy and blue pill buttons over an isometric town background. Native 4bpp tiles share flip variants; 762 resident tiles (24,384 bytes), 11 maps (22,528 bytes), 128-byte menu palette. Transfers are split into <=4 KiB bursts under forced blank; idle menus send no new tiles, cursor moves only update selector glyphs. Resume restores borrowed meter/material palettes, invalidates scene tile-cache state, redraws gameplay. Menu art is not a full pixel-for-pixel port of every GBA menu. Screenshots in previews/ are reconstructed from modeled SNES PPU state, not full-system emulator captures.

## Soundtrack and audio quality
Seven native music tracks: The Dipper Man, The Ticking Bomb, Whistler Man (new), Gottcho Barracho (new), An Ode to the Spanish Flexicode (new), Tree-Age in Action (new), Tree-Age in Action (Fast) (Original; hidden L+R chord in Jukebox). Sunman Sunrise payload is zeroed in both active ROMs and removed from active song selection. Historical Sunman source assets are retained only to reproduce older milestones. The three surviving native song payloads are byte-identical to M27. The four new tracks derive from actual GBA V15 scores and samples rather than invented note transcriptions; native BRR, stereo panning and 2 KiB echo RAM. Adaptive per-instrument sample rate reduction is allowed only with measured reconstruction relative squared error <=0.0015 (>=28.2 dB for this conversion step) and stored rate >=2,200 Hz; this is not a claim of a lossless final BRR mix. Source durations and intended pitches are preserved, but eight-channel scheduling causes dropped/stealed notes and same-tick collisions; see individual reports. Gottcho has only 108 bytes of free SPC RAM and Tree-Age's source score has a 37-second silent interval in the modeled playback. All four tracks were played through independent SPC700/S-DSP emulation and their full resident payloads transmitted by the modeled S-CPU on both ROM configurations. Separate voice mode retains the same 30 BRR voice clips, 8:1 compression, +22% speed. Select Gameplay Voices in the Jukebox, wait for upload, then X previews each clip. Music and gameplay voices cannot yet play together; SA-1 does not increase 64 KiB audio RAM. Optional MSU-1 mapping only retains previous track IDs 1,2,4; new music is native, no stale Sunman PCM lookup.

## Performance and memory
M27 fixed projection tables, depth-order caching, overlapping SA-1 worker and contextual hint work, and three selectable decor styles remain intact. The prior equivalent-case modeled main-CPU instruction reductions were 27.19% stock and 34.05% SA-1 (not measured FPS). M28 keeps the original scene pixel data and 12 new theme views; it leaves 1,807 bytes of bank-zero headroom on stock and 1,017 bytes on SA-1 (these are free bytes, not total used). Future menu code must be relocated/banked before exceeding bank zero. SA-1 I-RAM worker still sorts actual seven-object keys; 1,028 tests, 48 stock/SA-1 equivalent cases, timeout fallback. Existing upper-ROM tracks remain in original windows except removed Sunman; four new native track payloads use bank pairs 22–29. Menu maps bank 20, menu art/palette bank 21, dynamic texts bank 30. The large ROM capacities are mostly reserves, not full GBA content. See historical M26 handoff for mapper/worker details.

## Rebuild / verify
Run from `source/snes` with Python 3, Pillow, NumPy, SciPy, SoundFile and libgme; C compiler only needed to regenerate music. The packaged native music binary assets are sufficient to rebuild the ROMs without regenerating them.

```sh
python build_milestone28.py
python verify_m28.py flow
python test_m28_normal_life.py
python verify_m28.py geometry
python verify_m28.py sa1
python verify_m28.py legacy
python verify_m28.py audio
python verify_m28_spc.py
# Optional: rebuild native tracks from the exact unchanged GBA V15 ROM.
python rebuild_m28_music.py ../../GBA_V15/bore.gba
```

Fresh final regression reports and logs are in verification/. All 19 inherited gameplay groups pass, including clock/needs, save recovery, editor, campaign and HUD. New player flow, normal gameplay, 36 scene/view checks on each target, 1,028 worker cases/48 equivalent renders, and eight APU modes (seven songs/one voice mode) pass. Both model paths uploaded all song bytes with the 128-byte per-frame bound and previewed all 30 voices. Legacy checks enter through the real hidden title code; explicit adaptations update obsolete HUD caption and prior bank-headroom milestone, preserve original assertions about behavior. Full-system emulator/hardware testing remains outstanding; these are actual emitted instructions executed in cooperative CPU/PPU/APU handshake models, not a complete console emulator. Do not claim hardware stability or a full GBA port.

## Next priorities (not completed)
- Make Play truly equivalent to GBA: multiple player slots, neighborhood and lot selection, real family/household setup, richer voxel creature creator with preview, full story-led introductions and transitions, more user-readable settings/help, distinct feedback for every activity. Continue replacing any leftover prototype presentation, not just adding decorative themes.
- Validate exact stock/SA-1 images on integrated emulator; profile real frame times, forced-blank transitions, SA-1 bus contention, controller/PPU/APU/mapper/saves and 8 MiB support. Maintain stock fallback and retain old saves separately. Real hardware only after emulator checks.
- Bank more code to use cartridge reserve, move larger projection/culling/OAM workloads to SA-1 I-RAM/BW-RAM, profile before adding DMA/math hardware acceleration. Maintain gameplay equivalence and bounded fallback. GBA-scale scrolling maps, dynamic walls and furniture, all actual story progression.
- Add the rest of the GBA soundtrack using lossless event compression and validated sample/score paging; preserve pitches and stereo, add reserved resident voices/streaming with real SPC scheduling and independent integrated tests. Never downsample GBA music or modify GBA voices to save SNES space. Keep Sunman out of active SNES playlist. Verify sound quality and the Tree-Age silent interval against GBA source before further music expansion.
