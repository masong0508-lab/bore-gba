# BORE 1 recovery checkpoint

This checkpoint preserves the original M35 source kit and both historical GBA variants before further integration. The recovered M35 source reproduced the stock and SA-1 cartridges byte-for-byte and passed the full inherited model regression. The current main GBA fixes are preserved by ancestry.

The M35 source kit SHA-256 is 55fd15ec97bcec83ee660478a6518588b9fe989c5446403e1b82f2f9e7bb76ad. The two GBA .part files concatenate in numeric order to a tar.xz with SHA-256 8a790d1c66d0e3eb33ad9096538e89370cdbed5ac19004851ac949bd3c7cd1dd. It contains all 21 original GBA_V15 and GBA_Native_PR102 files, including all 14 matching BPS patches and all 54 original voice clips in both cartridge pairs.

M36 integration is in progress. It fixes the original M35 forced-blank town and venue menus without changing any asset banks. Use the completed main-branch M36 workflow artifacts once their exact commit passes verification; this branch is an archival checkpoint.
