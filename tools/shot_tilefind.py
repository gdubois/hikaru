#!/usr/bin/env python3
"""Match a screenshot region's BG tiles against the raw ROM.

Usage: python3 tools/shot_tilefind.py SHOT.png X Y W H [--tile 8|16] [--rom ROM]
       [--flip none|h|v|hv] [--rotate 0|90|180|270]

The emulator shot is truecolor; a GBA BG tile is 4bpp. Quantize the region to its
four dominant colors, try every injective color->palette-index assignment (24) and
both nibble orders, pack each tile cell (8x8 sub-blocks, row-major) and search the
ROM for the bytes. An assignment with >=2 distinct-cell hits names the art's home.
--flip/--rotate apply a dihedral transform to each cell before packing (a tilemap
cell carries mirror/rotation flags, so the ROM copy can be flipped vs the screen);
sweeping all 8 combinations covers the whole dihedral group.
"""
import argparse
import sys
from collections import Counter
from itertools import permutations

from PIL import Image
from itertools import permutations


def transform(rows, flip, rot):
    """Dihedral transform of a square pixel grid (list of lists) before packing."""
    ts = len(rows)
    for _ in range((rot // 90) % 4):
        rows = [[rows[ts - 1 - x][y] for x in range(ts)] for y in range(ts)]
    if flip in ("h", "hv"):
        rows = [row[::-1] for row in rows]
    if flip in ("v", "hv"):
        rows = rows[::-1]
    return rows

def pack_tile(rows, assign, low_left):
    """rows: list of per-pixel color class 0..3; assign: class->palette index."""
    tile = bytearray()
    for by in range(0, len(rows), 8):
        for bx in range(0, len(rows[by]), 8):
            for y in range(8):
                row = rows[by + y]
                for xb in range(0, 8, 2):
                    left = assign[row[bx + xb]]
                    right = assign[row[bx + xb + 1]]
                    byte = (left | (right << 4)) if low_left else (right | (left << 4))
                    tile.append(byte)
    return bytes(tile)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("shot")
    ap.add_argument("x", type=int)
    ap.add_argument("y", type=int)
    ap.add_argument("w", type=int)
    ap.add_argument("h", type=int)
    ap.add_argument("--tile", type=int, default=16)
    ap.add_argument("--rom", default="rom/Hikaru no Go (Japan).gba")
    ap.add_argument("--flip", default="none", choices=("none", "h", "v", "hv"))
    ap.add_argument("--rotate", type=int, default=0, choices=(0, 90, 180, 270))
    args = ap.parse_args()

    img = Image.open(args.shot).convert("RGB").crop(
        (args.x, args.y, args.x + args.w, args.y + args.h))
    dom = [c for c, _ in Counter(img.getdata()).most_common(4)]
    rom = open(args.rom, "rb").read()

    cells = []
    ts = args.tile
    for cy in range(0, args.h, ts):
        for cx in range(0, args.w, ts):
            rows = []
            for y in range(ts):
                rows.append([min(range(4), key=lambda i: sum(
                    (a - b) ** 2 for a, b in zip(img.getpixel((cx + x, cy + y)), dom[i])))
                    for x in range(ts)])
            cells.append(rows)

    best = None
    for perm in permutations(range(4)):
        for low_left in (True, False):
            hits = []
            for gi, rows in enumerate(cells):
                blob = pack_tile(transform(rows, args.flip, args.rotate), perm, low_left)
                off = rom.find(blob)
                if off >= 0:
                    hits.append((gi, off))
            if len(hits) >= 2 and (best is None or len(hits) > len(best[2])):
                best = (perm, low_left, hits)
    if best is None:
        print("no assignment with >=2 cell hits (art is compressed or not tile art)")
        return 1
    perm, low_left, hits = best
    print("palette class->index %s, nibble %s" % (perm, "low=left" if low_left else "low=right"))
    for gi, off in hits:
        print("  cell %d (row %d col %d) -> ROM 0x%06X" % (gi, gi * 0, gi, off))
    return 0


if __name__ == "__main__":
    sys.exit(main())