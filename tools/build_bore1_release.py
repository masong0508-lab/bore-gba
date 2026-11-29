#!/usr/bin/env python3
"""Build M40 and reproduce M35-M39 without modifying historical sources."""
import argparse
import hashlib
import json
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECOVERED = ROOT / "snes/bore1/milestone35"
EARLIER = ROOT / "snes/bore1/milestone36"
PREVIOUS = ROOT / "snes/bore1/milestone37"
LAST = ROOT / "snes/bore1/milestone38"
FINDER = ROOT / "snes/bore1/milestone39"
CURRENT = ROOT / "snes/bore1/milestone40"
M35_MANIFEST_SHA256 = "bbd328e189a8358e058140d425b81131bf18744376884b0c978188ccc28c54f6"
ORIGINAL = {
    "stock": "ae8da99dd38ad0c18bd5417624b400acde4e78fbe8a448e76a1d8eb55de158e0",
    "sa1": "7ce654281e3e8238c8b96bbc166f570609f33caca0f6f885d6943af79c3c366b",
}
M36 = {
    "stock": "b25ba80d31c87494a9200529f2b3241fbe0dd0eb657452aa67f5f4139fdacd97",
    "sa1": "1917cb952e991d33fbb3d878f54c4ce19450d4d5369166708c6c0da2da5d5409",
}
M37 = {
    "stock": "6f6c002b5dc699e39b5db17f928a874c294c8579ebadcf76f2ad67f27ed0256d",
    "sa1": "4aea34386da976cfe7e6bbc573600fb3f0cee016ae3e840e294e0565bd493c39",
}
M38 = {
    "stock": "bed3dcc731682b04f9b96ab43237d0927548b7616dc0f69c7a75db7ee95c3347",
    "sa1": "01500b0be5df3948abc324cfac099bdf92e61d74b2760680d7a0b927631afa84",
}
M39 = {
    "stock": "ed470f682cd4ab4cdd805480b0ac2d082ddfb415ebc55fe4b5f3db0c355535f8",
    "sa1": "6a3ec3af06c2eda5c93cb466ca5037c78e4b97571af443aa0290a6613edf1b16",
}
RELOCATION_START, RELOCATION_END = 0x200000, 0x200a00
# Physical source offsets from the two pinned M39 cartridges, in M40 order.
RELOCATED_TABLES = (
    ("goal_table", 1024, 0x7051, 0x7362),
    ("light_palettes", 512, 0x6141, 0x6452),
    ("material_light_palettes", 512, 0x6341, 0x6652),
    ("furniture_light_palettes", 512, 0x6545, 0x6856),
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify_sources():
    raw = (RECOVERED / "recovery-source-manifest.json").read_bytes()
    require(sha(raw) == M35_MANIFEST_SHA256, "Original 401-file M35 inventory was changed")
    manifest = json.loads(raw)
    for name, expected in manifest["files"].items():
        path = RECOVERED / name
        require(path.is_file(), f"Missing recovered file: {name}")
        data = path.read_bytes()
        require(len(data) == expected["bytes"] and sha(data) == expected["sha256"],
                f"Recovered M35 file changed: {name}; extend milestone40 instead")
    return len(manifest["files"])


def run(command, cwd, log):
    print("Running " + " ".join(map(str, command)), flush=True)
    with log.open("w") as stream:
        subprocess.run(list(map(str, command)), cwd=cwd, stdout=stream,
                       stderr=subprocess.STDOUT, check=True)


def cartridge(data, name):
    require(len(data) == (4 if name == "stock" else 8) * 1024 * 1024,
            f"Wrong {name} cartridge length")
    inverse, checksum = struct.unpack_from("<HH", data, 0x7fdc)
    require(inverse ^ checksum == 0xffff and sum(data) & 0xffff == checksum,
            f"Invalid {name} cartridge checksum")


def verify_relocation(name, baseline, current):
    require(current[0x8000:RELOCATION_START] == baseline[0x8000:RELOCATION_START]
            and current[RELOCATION_END:] == baseline[RELOCATION_END:],
            f"M40 changed {name} ROM bytes outside bank zero and the relocation interval")
    require(not any(baseline[RELOCATION_START:RELOCATION_START + 0x8000]),
            f"M39 {name} relocation page was not empty")
    destination = RELOCATION_START
    tables = {}
    for table, length, stock, sa1 in RELOCATED_TABLES:
        source = stock if name == "stock" else sa1
        payload = baseline[source:source + length]
        require(current[destination:destination + length] == payload,
                f"M40 relocated {name} {table} differs from M39")
        tables[table] = {"m39_offset": source, "m40_offset": destination, "bytes": length,
                         "sha256": sha(payload)}
        destination += length
    require(destination == RELOCATION_END, "Incomplete verification of M40 relocation interval")
    return tables


def source_kit(path):
    files = [ROOT / "AGENTS.md", ROOT / "CURRENT_BUILD.md",
             ROOT / "docs/BORE1_MILESTONE_INVENTORY.md",
             ROOT / "docs/superpowers/specs/2026-11-29-bore1-m38-design.md",
             ROOT / "docs/superpowers/plans/2026-11-29-bore1-m38.md",
             ROOT / "docs/superpowers/specs/2026-11-29-bore1-m39-design.md",
             ROOT / "docs/superpowers/plans/2026-11-29-bore1-m39.md",
             ROOT / "docs/superpowers/specs/2026-11-29-bore1-m40-design.md",
             ROOT / "docs/superpowers/plans/2026-11-29-bore1-m40.md",
             Path(__file__).resolve()]
    for directory in (RECOVERED, EARLIER, PREVIOUS, LAST, FINDER, CURRENT):
        files.extend(p for p in directory.rglob("*") if p.is_file()
                     and "__pycache__" not in p.parts and p.suffix not in (".sfc", ".pyc"))
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for file in sorted(set(files)):
            info = zipfile.ZipInfo(file.relative_to(ROOT).as_posix(), (2026, 11, 29, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, file.read_bytes())
    with zipfile.ZipFile(path) as archive:
        corrupt = archive.testzip()
        require(corrupt is None, f"Source kit failed CRC check at {corrupt}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "build/bore1-release")
    parser.add_argument("--build-only", action="store_true",
                        help="verify content and build; omit the lengthy inherited model suites")
    args = parser.parse_args()
    output = args.output.resolve()
    require(not output.exists() or not any(output.iterdir()), "Output must be a new or empty directory")
    (output / "current").mkdir(parents=True, exist_ok=True)
    (output / "original").mkdir()
    (output / "earlier").mkdir()
    (output / "previous").mkdir()
    (output / "m38").mkdir()
    (output / "m39").mkdir()
    logs = output / "current/verification"
    logs.mkdir()
    count = verify_sources()
    print(f"Preserved all {count} original M35 source-kit files", flush=True)
    report = {"milestone": 40, "preserved_m35_files": count,
              "model_tests": "omitted (--build-only)" if args.build_only else "passed", "cartridges": {}}
    try:
        git_root = subprocess.check_output(["git", "rev-parse", "--show-toplevel"],
                                           cwd=ROOT, text=True).strip()
        require(Path(git_root).resolve() == ROOT, "Source kit is inside an unrelated Git checkout")
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        dirty = bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True))
        report["source_commit"] = head
        report["source_tree_dirty"] = dirty
        report["source_attribution"] = f"working tree based on {head}" if dirty else head
    except (OSError, subprocess.CalledProcessError, ValueError):
        report["source_commit"] = "source-kit rebuild"
    with tempfile.TemporaryDirectory(prefix="bore1-release-") as temporary:
        work = Path(temporary)
        old = work / "milestone35"
        earlier = work / "milestone36"
        previous = work / "milestone37"
        last = work / "milestone38"
        finder = work / "milestone39"
        new = work / "milestone40"
        ignore = shutil.ignore_patterns("__pycache__", "*.pyc", "*.sfc")
        shutil.copytree(RECOVERED, old, ignore=ignore)
        shutil.copytree(EARLIER, earlier, ignore=ignore)
        shutil.copytree(PREVIOUS, previous, ignore=ignore)
        shutil.copytree(LAST, last, ignore=ignore)
        shutil.copytree(FINDER, finder, ignore=ignore)
        shutil.copytree(CURRENT, new, ignore=ignore)
        old_source = old / "source/snes"
        run([sys.executable, "build_milestone35.py"], old_source, logs / "original-build.log")
        run([sys.executable, "build_milestone36.py", "--out-dir", output / "earlier"],
            earlier, logs / "m36-build.log")
        run([sys.executable, "build_milestone37.py", "--out-dir", output / "previous"],
            previous, logs / "m37-build.log")
        run([sys.executable, "build_milestone38.py", "--out-dir", output / "m38"],
            last, logs / "m38-build.log")
        run([sys.executable, "build_milestone39.py", "--out-dir", output / "m39"],
            finder, logs / "m39-build.log")
        run([sys.executable, "build_milestone40.py", "--out-dir", output / "current"],
            new, logs / "current-build.log")
        for name in ORIGINAL:
            original = (old_source / f"bore1-m35-{name}.sfc").read_bytes()
            m36 = (output / f"earlier/bore1-m36-{name}.sfc").read_bytes()
            m37 = (output / f"previous/bore1-m37-{name}.sfc").read_bytes()
            m38 = (output / f"m38/bore1-m38-{name}.sfc").read_bytes()
            baseline = (output / f"m39/bore1-m39-{name}.sfc").read_bytes()
            current = (output / f"current/bore1-m40-{name}.sfc").read_bytes()
            require(sha(original) == ORIGINAL[name], f"Original M35 {name} did not reproduce")
            require(sha(m36) == M36[name], f"Previous M36 {name} did not reproduce")
            require(sha(m37) == M37[name], f"Previous M37 {name} did not reproduce")
            require(sha(m38) == M38[name], f"Previous M38 {name} did not reproduce")
            require(sha(baseline) == M39[name], f"Previous M39 {name} did not reproduce")
            for rom in (original, m36, m37, m38, baseline, current):
                cartridge(rom, name)
            require(baseline[0x8000:] == m38[0x8000:] == m37[0x8000:]
                    == m36[0x8000:] == original[0x8000:],
                    f"M39 changed a preserved {name} asset bank")
            require(current[0x7fd5:0x7fdc] == original[0x7fd5:0x7fdc],
                    f"M40 changed mapper, SRAM or region fields for {name}")
            tables = verify_relocation(name, baseline, current)
            changed_banks = [n // 32768 for n in range(0, len(current), 32768)
                             if current[n:n + 32768] != baseline[n:n + 32768]]
            require(changed_banks == [0, 64], f"Unexpected {name} changed banks: {changed_banks}")
            (output / f"original/bore1-m35-{name}.sfc").write_bytes(original)
            report["cartridges"][name] = {
                "bytes": len(current), "sha256": sha(current),
                "m35_sha256": sha(original), "m36_sha256": sha(m36),
                "m37_sha256": sha(m37), "m38_sha256": sha(m38), "m39_sha256": sha(baseline),
                "changed_banks": changed_banks, "outside_bank_zero_and_relocation_identical": True,
                "relocation_file_range": [RELOCATION_START, RELOCATION_END],
                "relocated_tables": tables,
                "mapper_save_and_region_unchanged": True,
            }
        run([sys.executable, "test_milestone36.py", "-v"], earlier,
            logs / "m36-menu-regression.log")
        run([sys.executable, "test_milestone37.py", "-v"], previous,
            logs / "m37-construction-regression.log")
        run([sys.executable, "test_milestone38.py", "-v"], last,
            logs / "m38-construction-regression.log")
        run([sys.executable, "test_milestone39.py", "-v"], finder,
            logs / "m39-construction-regression.log")
        run([sys.executable, "test_milestone40.py", "-v"], new,
            logs / "growth-regression.log")
        run([sys.executable, "test_m40_tables.py", "-v"], new,
            logs / "relocation-regression.log")
        if not args.build_only:
            run([sys.executable, "verify_m40.py", "all", "--out-dir", logs],
                new, logs / "inherited-regression.log")
    # Verify again after all build/test processes to guard the preserved source.
    require(verify_sources() == count, "Recovered source inventory changed during the build")
    (logs / "release.json").write_text(json.dumps(report, indent=2) + "\n")
    for folder in ("current", "original", "earlier", "previous", "m38", "m39"):
        lines = [f"{sha(p.read_bytes())}  {p.name}\n" for p in sorted((output / folder).glob("*.sfc"))]
        (output / folder / "SHA256SUMS.txt").write_text("".join(lines))
    for file in (ROOT / "CURRENT_BUILD.md", CURRENT / "README.md",
                 ROOT / "docs/BORE1_MILESTONE_INVENTORY.md"):
        shutil.copy2(file, output / "current" / file.name)
    shutil.copy2(RECOVERED / "docs/BORE1_M35_DEVELOPMENT_HANDOFF.md", output / "original")
    shutil.copy2(EARLIER / "README.md", output / "earlier")
    shutil.copy2(PREVIOUS / "README.md", output / "previous")
    shutil.copy2(LAST / "README.md", output / "m38")
    shutil.copy2(FINDER / "README.md", output / "m39")
    source_kit(output / "current/BORE1_M40_Source_Kit.zip")
    print(json.dumps(report, indent=2), flush=True)


if __name__ == "__main__":
    main()
