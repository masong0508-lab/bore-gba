# GBA cartridges recovered with BORE 1 SNES M35

Download the `bore-gba` artifact from the current commit’s **Build GBA ROM** workflow for the later expansion-save, guest-count and skate award fixes. Play its `bore.gba` with all expansions, or apply its seven BPS patches to its own `bore-base.gba`.

The two older packages below came from the original SNES M35 distribution. Each has its own full cartridge, base cartridge and seven expansion patches.

| Original package | Contents | Matching base ROM CRC32 |
| --- | --- | --- |
| `GBA_V15` | Local Winner stereo arrangement, 44 song entries and V15 life pacing | `BAE23FCB` |
| `GBA_Native_PR102` | Source build of the household and life pacing changes at commit `899950681bfc4ab324ed4e110522c6a59e3285cc` | `D3310FB7` |

Keep the patches from each directory with its own base. The two archived builds and current GBA build have different checksums and expansion payloads.

From the repository root, extract both original directories into a new or empty destination with the following command.

```sh
python3 tools/verify_bore1_recovered_gba.py --output /tmp/bore1-m35-gba
```

Omit `--output` to verify without keeping the extraction. The verifier checks both archive parts, their concatenated XZ stream, all 21 original file hashes, all 54 voices in each ROM, every individual patch, all 128 expansion subset CRCs per variant and forward and reverse patch application against each full ROM.

The two ordered parts form one 18,267,540-byte XZ stream with SHA-256 `8a790d1c66d0e3eb33ad9096538e89370cdbed5ac19004851ac949bd3c7cd1dd`. Its USTAR archive uses lexicographic path order, file mode 0644, timestamp zero, UID and GID zero, and empty owner and group names. LZMA2 uses preset 3 and a 64 MiB dictionary. The 21 archived files matched the original M35 full package byte-for-byte.
