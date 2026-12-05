#!/usr/bin/env python3
"""gfx_barprobe.py - dump which tiles of the options-label record carry the JP underline.

The options screen's three underlines (palette 8/9/10) are JP art kept byte-identical
(graphics.md "Options labels"). This probe decodes the record as 32-byte chunky 4bpp
tiles (one byte per pixel pair, low nibble left) and prints, per tile, its offset and
an 8x8 grid of palette indices, so a clean redraw can be staged against the right cells.

    python3 tools/gfx_barprobe.py ROM [--rec 0x3C2044 0x3C2F84] [--ink 8,9,10]
"""
import argparse


def decode_tile(b):
    """chunky 4bpp 8x8 (gbagfx fmt) -> 64 indices, row-major."""
    return [v for y in range(8) for byte in b[y * 8:y * 8 + 8]
            for v in (byte & 15, byte >> 4)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--rec", nargs=2, type=lambda x: int(x, 0), default=[0x3C2044, 0x3C2F84])
    ap.add_argument("--ink", default="8,9,10")
    a = ap.parse_args()
    ink = {int(x, 0) for x in a.ink.split(",")}
    rom = open(a.rom, "rb").read()
    for off in range(a.rec[0], a.rec[1], 32):
        idx = decode_tile(rom[off:off + 32])
        if not (set(idx) & ink):
            continue
        print("tile 0x%X" % off)
        for r in range(8):
            print("   %s" % "".join("%01X" % v if v in ink else "." for v in idx[r * 8:r * 8 + 8]))


if __name__ == "__main__":
    main()
