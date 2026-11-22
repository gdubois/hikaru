#!/usr/bin/env python3
"""Render 4bpp tiles from a sweep log as a labelled contact sheet.

Each `0xOFF +0x20 ... bbox (x0,y0,x1,y1)` line becomes one 8x8 tile drawn in index
greyscale, with the ROM offset and the reported bbox origin printed under it. Used to
see how the match-chrome tiles fit their screen cells before painting English over them.

    python3 tools/p13_tiles_png.py "build/Hikaru no Go (English).gba" work/gfx/bar_sweep.txt out.png [OFF..]
"""
import re
import sys
from PIL import Image, ImageDraw

TILE = re.compile(r"^(0x[0-9A-Fa-f]+) \+0x20\s+\d+ px\s+bbox \((\d+), ?(\d+), ?(\d+), ?(\d+)\)")
CELL, PAD, LABEL = 8, 2, 14


def main():
    rom = open(sys.argv[1], "rb").read()
    rows = [m for m in (TILE.match(l) for l in open(sys.argv[2])) if m]
    want = {int(a, 16) for a in sys.argv[4:]}
    if want:
        rows = [m for m in rows if int(m.group(1), 16) in want]
    cols = min(len(rows), 10)
    grid = (CELL + PAD)
    h = ((CELL + LABEL + PAD) * (len(rows) // cols + 1))
    im = Image.new("L", (cols * grid, h), 40)
    d = ImageDraw.Draw(im)
    for k, m in enumerate(rows):
        off = int(m.group(1), 16)
        x, y = (k % cols) * grid, (k // cols) * grid
        for r in range(8):
            for c in range(8):
                b = rom[off + r * 4 + c // 2]
                v = (b >> (4 * (c & 1))) & 15
                d.rectangle([x + c, y + r, x + c, y + r], fill=v * 17)
        d.text((x, y + CELL + 1), "%s @%s,%s" % (hex(off), m.group(2), m.group(3)), fill=255)
    im.save(sys.argv[3])
    print("%d tiles -> %s" % (len(rows), sys.argv[3]))


if __name__ == "__main__":
    main()
