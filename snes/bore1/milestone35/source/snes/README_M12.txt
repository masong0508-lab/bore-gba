BORE 1 SNES M12 — isometric renderer foundation
Build: python3 build_milestone12.py output.sfc (Python 3 + Pillow).
Verification: python3 verify_m12.py (optional argument: path to the built ROM).
PPU model preview: python3 render_m12_preview.py output_directory

Controls: D-pad moves relative to the camera. A interacts or strikes. START saves.
SELECT changes expansion group; X changes campaign within the group.
SELECT+X simultaneously rotates the camera 90 degrees, including in arenas.
Y+SELECT simultaneously cycles 12/24/48-minute days and paused clock outside arenas.
Y adds a household member, B removes one (or exits a combat arena).
L/R cycle three normal songs; L+R selects the hidden original fourth track.
Yellow floor diamonds mark interaction positions; face labels identify each activity.

Native 4bpp Mode 1 tile graphics use a shared 2:1 world projection, four angles
per scene, geometry palette, shaded voxel-style actors, camera-relative movement,
cutaway walls and OAM depth order. 24 unique scene/view combinations live in
six unused LoROM banks; no growth in 512 KiB cartridge. Only needed unique tile
bytes are transferred while blanked (3712–6528 per view, plus 960 map bytes).
No geometry uploads during ordinary actor movement. Audio banks are byte exact.

M12 retains all M11 day speed modes and the SRAM timing extension. Camera angle
starts at default on power on; it is not saved. All 10 modeled suites passed.
Current geometry is compiled at build time. Movable actors use live projection;
this is not the full GBA software renderer or a dynamic editable 3D world.
Furniture occlusion/collision, build/buy, broader environments, additional sprites,
complete GBA campaign/content parity and the remaining soundtrack are outstanding.
The preview PNGs reconstruct PPU tile and OAM data from the instruction-level model;
not screenshots from a full system emulator. Hardware and integrated SNES emulator
verification remain outstanding. Back up saves before trying a new build.
