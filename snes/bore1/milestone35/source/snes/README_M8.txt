BORE 1 SNES Milestone 8 — November 27, 2026
Native 65816 LoROM, 512 KiB; a playable port prototype, not the full game.

PLAY
Use the D-pad to move, A to interact or strike, B to leave an arena or
remove a household member, Y to add one, SELECT to switch expansion group,
X to switch campaign, START to save outside combat, L/R to cycle music.
L+R opens the hidden Tree-Age original arrangement. Actions work on the
same tile or a cardinally adjacent tile; diagonal reach is not allowed.
Follow the HUD objective and return to the mission desk.

M8 CHANGES
- Adjacent action reach for all home and town stations, mission desk and door.
- Door transitions recenter the player so entry coordinates stay consistent.
- Native 16x16 player and rival OBJ art with two player walking poses.
- More detailed home furnishings, rugs, sidewalks, park accents and arena
  edge decoration. Environmental decorations are cosmetic, not solid obstacles.
- Preserves 58 mission slots, 232 chapter slots, eight campaign ledgers,
  four combat arenas, eight-member household cap and existing SRAM format.
- Preserves all four M7 native SPC700 arrangements byte-for-byte, including
  the hidden original; no audio re-encoding or cartridge capacity increase.

REPRODUCE
cd source/snes
python build_milestone8.py ../../SNES/BORE1_SNES_Milestone8.sfc
python test_milestone8.py
python test_m8_save_and_audio.py
python -c 'import build_milestone8 as b,test_milestone6 as t; print(t.test(b))'
python -c 'import build_milestone8 as b,test_milestone7 as t; print(t.test(b))'
python verify_m7_audio.py  # requires libgme.so.0, numpy, soundfile

VERIFICATION
M8 source reproduces the distributed ROM exactly. New regression first
failed on M7 and passed on M8. Four M8 modeled test suites covered 5,415
frames (16,095,511 CPU instructions) including reach, sprite layout,
campaign isolation, four complete music uploads, three-rival combat,
four arenas, SRAM roundtrip and corrupt-record recovery. All four SPC
images independently replayed in libgme. These are instruction/register
models and independent audio emulation, not a full-system emulator test
or physical console certification. Back up saves before testing.
SNES SHA256: 9b485da6779a500dac27ce95ae6ed91186cfb6964f37893be86f7591c59ccf70
The SNES changes are local source included in this ZIP; not yet on GitHub.
