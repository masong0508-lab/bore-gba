#!/usr/bin/env python3
"""Build both M36 cartridges using the recovered M35 assets and emitters."""
import argparse
import functools
import hashlib
import sys
import threading
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "milestone35" / "source" / "snes"
sys.path.insert(0, str(SOURCE))

import build_milestone35 as m35

_build_lock = threading.Lock()


def finish_world_palette(source, enhanced):
    title = "BORE 1 SA1" if enhanced else "BORE 1 ISO"
    old_title = f"b'{title} M35'"
    palette_end = "W(0xe0,128);R(0xd0,'newflow_pal')"
    assert source.count(old_title) == source.count(palette_end) == 1
    source = source.replace(old_title, f"b'{title} M36'")
    # A new graphics bank uploads its palette before drawing the page.
    # The next label is a callable HUD helper ending in RTS.
    return source.replace(palette_end, palette_end + ";jmp('newflow_map')")


@functools.lru_cache(maxsize=2)
def build(enhanced):
    with _build_lock:
        original = m35.transform

        def transform(source, e=False):
            return finish_world_palette(original(source, e), e)

        m35.transform = transform
        try:
            # Bypass M35's public caches; its build() finalizes the checksum
            # after assembling the code and placing the stock or SA-1 graphics.
            return m35.build(enhanced)
        finally:
            m35.transform = original


class Stock:
    @staticmethod
    def build():
        return build(False)


class Enhanced:
    @staticmethod
    def build():
        return build(True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=Path.cwd())
    out = parser.parse_args().out_dir
    out.mkdir(parents=True, exist_ok=True)
    for label, builder in (("stock", Stock), ("sa1", Enhanced)):
        rom, _ = builder.build()
        path = out / f"bore1-m36-{label}.sfc"
        path.write_bytes(rom)
        print(f"{path.name}  {len(rom)} bytes  SHA-256 {hashlib.sha256(rom).hexdigest()}", flush=True)
