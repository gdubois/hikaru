#!/usr/bin/env python3
"""Render raw ROM tile windows from two carts as grayscale sheets, one block per ROM
top-to-bottom, so a shape hit can be looked at instead of argued about. Grayscale is
deliberate: the hunt matches class layout only, so class layout is what has to compare.

  python3 -X utf8 tools/raw_sheet.py OUT --lo LO --hi HI [ROM ...] [--fmt raw8] [--cols N]
  python3 -X utf8 tools/raw_sheet.py OUT --sel OFFSETS.txt [ROM ...]   # just those tiles

OUT.png gets one block per ROM (default: this cart's JP base, then the built EN), tiles
4x-scaled, `--cols` wide. OFFSETS.txt is one hex tile offset per line - the shape hunt
dumps one per stage under work/gfx/g1hunt/survivors.*.hex.

  python3 -X utf8 tools/raw_sheet.py work/gfx/g1hunt/rank --lo 0x4ffb04 --hi 0x502aa4
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "tools", "shared", "tools"))
from atlas_codec import dec as chunky_dec  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def pixels(blob, off, fmt):
    raw = blob[off:off + (64 if fmt == "raw8" else 32)]
    if fmt == "raw8":
        return bytes(raw)
    return bytes(v * 16 for v in (v for row in chunky_dec(raw) for v in row))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--lo", type=lambda v: int(v, 0))
    ap.add_argument("--hi", type=lambda v: int(v, 0))
    ap.add_argument("roms", nargs="*", default=[os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba"),
                                                os.path.join(ROOT, "build", "Hikaru no Go (English).gba")])
    ap.add_argument("--fmt", default="chunky4", choices=("chunky4", "raw8"))
    ap.add_argument("--cols", type=int, default=24)
    ap.add_argument("--sel", help="file of hex tile offsets instead of a range")
    a = ap.parse_args()

    tile = 64 if a.fmt == "raw8" else 32
    offs = ([int(v, 0) for v in open(a.sel).read().split()] if a.sel
            else list(range(a.lo, a.hi - tile + 1, tile)))
    cols, n = a.cols, len(offs)
    rows = (n + cols - 1) // cols
    sheet = Image.new("L", (cols * 8, ((rows + 1) * len(a.roms) - 1) * 8), 0)
    for k, path in enumerate(a.roms):
        blob = open(path, "rb").read()
        y0 = k * (rows + 1) * 8
        for i, off in enumerate(offs):
            sheet.paste(Image.frombytes("L", (8, 8), pixels(blob, off, a.fmt)),
                        ((i % cols) * 8, y0 + (i // cols) * 8))
        print(f"{path}: {n} tiles of 0x{offs[0]:06x}-0x{offs[-1] + tile:06x} as {a.fmt}, block {k}")
    sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save(a.out + ".png")
    print(a.out + ".png: blocks in ROM order " + ", ".join(a.roms))


if __name__ == "__main__":
    main()
