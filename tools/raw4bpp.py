#!/usr/bin/env python3
"""Render a ROM range as raw 4bpp tiles (no header, no palette).

Rows of `--cols` tiles of `--tw`x`--th` pixels, bytes in order:
tile r,c at lo + (r*cols+c)*tw*th/2, each row of the tile tw/2 bytes
(low nibble = left), rendered with a brightness ramp.

    python3 tools/raw4bpp.py ROM out.png --start 0x339a00 --count 64 --cols 8
"""
import argparse

from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("rom")
ap.add_argument("out")
ap.add_argument("--start", default="0x0")
ap.add_argument("--count", type=int, default=64, help="number of tiles")
ap.add_argument("--cols", type=int, default=8)
ap.add_argument("--tw", type=int, default=16)
ap.add_argument("--th", type=int, default=16)
a = ap.parse_args()

rom = open(a.rom, "rb").read()
lo = int(a.start, 0)
nb = a.tw * a.th // 2
rows = (a.count + a.cols - 1) // a.cols
im = Image.new("L", (a.cols * a.tw, rows * a.th))
px = im.load()
for n in range(a.count):
    off = lo + n * nb
    blk = rom[off:off + nb]
    if len(blk) < nb:
        break
    tx, ty = (n % a.cols) * a.tw, (n // a.cols) * a.th
    for y in range(a.th):
        row = blk[y * a.tw // 2:(y + 1) * a.tw // 2]
        for x in range(a.tw):
            v = row[x // 2] >> (4 * (x % 2)) & 0xF
            px[tx + x, ty + y] = v * 17
im.save(a.out)
print("%s: %d tiles of %dx%d from %s -> %dx%d" % (a.out, a.count, a.tw,
                                                  a.th, hex(lo), im.width, im.height))
