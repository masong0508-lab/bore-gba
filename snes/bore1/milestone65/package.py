"""Build the player ZIP and a small reproducible M65 source kit."""

from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from argparse import ArgumentParser
import json, struct

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ART = HERE.parent / "milestone35/source/snes"
MODULES = (
    "build_prototype",
    "iso_art",
    "live_furniture_art",
    "light_palettes",
    "gba_materials",
    "m21_art",
    "m28_flow_art",
)
NAMES = {"fx2": "BORE-FX2.sfc", "stock": "BORE.sfc", "sa1": "BORE-SA1.sfc"}


def archive(path, files):
    checks = "".join(
        f"{sha256(data).hexdigest()}  {name}\n" for name, data in sorted(files.items())
    )
    files["SHA256SUMS.txt"] = checks.encode()
    with ZipFile(path, "w") as out:
        for name, data in sorted(files.items()):
            info = ZipInfo(name, (2026, 12, 13, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            out.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(path) as out:
        assert not out.testzip()
        for key, expected in files.items():
            assert out.read(key) == expected
    print(path, sha256(path.read_bytes()).hexdigest())


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=Path("build/player"))
    p.add_argument("--build", type=Path, default=Path("build"))
    args = p.parse_args()
    dest = args.out
    dest.mkdir(exist_ok=True, parents=True)
    inputs = json.loads((HERE.parent / "milestone62" / "inputs.json").read_text())
    player = {"START HERE.txt": (HERE / "START_HERE.txt").read_bytes()}
    files = [ART / (m + ".py") for m in MODULES]
    files.extend(
        HERE.parent / "milestone62" / key
        for key in (
            "build_milestone62.py",
            "boardwalk.py",
            "native.py",
            "simulation.py",
            "panels.py",
            "inputs.json",
        )
    )
    files.extend(ROOT / "source" / key for key in ("fontdata.h", "titleimg.h", "titlelogo.h"))
    files.extend(
        HERE.parent / "milestone63" / key
        for key in (
            "art.py",
            "town.vox",
            "tiles.py",
            "menus.py",
            "build_milestone63.py",
        )
    )
    files.extend(
        HERE / key
        for key in (
            "build_milestone65.py",
            "studio.py",
            "clean_run.py",
            "superfx.py",
            "package.py",
            "START_HERE.txt",
            "README.md",
        )
    )
    kit = {f.relative_to(ROOT).as_posix(): f.read_bytes() for f in files}
    kit["BUILD.txt"] = ("""BORE / Super NES M65

From this folder use Python 3.11 or 3.12 and run
  python -m pip install Pillow==13.0.0
  python snes/bore1/milestone65/build_milestone65.py
  python snes/bore1/milestone65/package.py

The images are in build/m65-standard and build/m65-safe.
The player ZIP is in build/player. All four M61 starting cartridges
and label maps are included. Pillow is the only build dependency.
This is the source for the changes on top of M61. For the full history,
historical builders and emulator tests see the repository
https://github.com/masong0508-lab/bore-gba/tree/main/snes/bore1
""").encode()
    for speed, prefix in [("standard", ""), ("safe", "Conservative/")]:
        for variant, out in NAMES.items():
            f = args.build / f"m65-{speed}" / f"bore1-m65-{variant}.sfc"
            data = f.read_bytes()
            assert len(data) == (8 if variant == "sa1" else 4) * 1024**2
            assert b"M65" in data[0x7FC0:0x7FD5]
            inv, cs = struct.unpack_from("<HH", data, 0x7FDC)
            assert inv ^ cs == 65535 and sum(data) & 65535 == cs
            player[prefix + out] = data
            if not prefix:
                (dest / out).write_bytes(data)
            if variant == "fx2":
                assert data[0x7FD5:0x7FD7] == bytes([0x20, 0x15])
                continue  # built from the same stock M61 input
            base = Path(f"m61-{speed}") / f"bore1-m61-{variant}"
            for ext, key in ((".sfc", "rom"), (".labels.json", "labels")):
                rel = base.with_suffix(ext)
                raw = (args.build / rel).read_bytes()
                norm = (
                    json.dumps(json.loads(raw), sort_keys=True).encode() if key == "labels" else raw
                )
                assert sha256(norm).hexdigest() == inputs["variants"][speed][variant][key]
                kit["build/" + rel.as_posix()] = raw
    archive(dest / "BORE-SNES.zip", player)
    archive(dest / "BORE-SNES-Source.zip", kit)


if __name__ == "__main__":
    main()
