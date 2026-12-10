#!/usr/bin/env python3
"""gfx_nibbles.py - read and write 32-byte chunky 4bpp tile rows as an index map.

Stage rows (patches/gfx_*.tsv) are offset + old-hex + new-hex of one 16x8 tile row
in 4bpp chunky order, plane-major: bytes 0-15 = plane0 (row r = bytes 2r,2r+1),
bytes 16-31 = plane1 (row r = bytes 16+2r,16+2r+1); pixel (row, col), col 0-15,
takes index bit0 from plane0 row byte (c//8) at bit 7-(c%8) and bit1 from plane1.
The 16-wide row spans two 8-px cells side by side. Ink on the options plate is
index 1; index 2/3 are the plate's dither greys. Decoding a row by hand is the
trap that cost passes 119-127, so the map is printed here instead:

    python3 tools/gfx_nibbles.py --tsv patches/gfx_labels.tsv 3942404
    python3 tools/gfx_nibbles.py --hex 00111100... --set 7,7=0   # patched hex

--set takes row,col=index pairs (col 0 = left, 0-15) and prints the patched row.
"""
from __future__ import annotations

import argparse
import sys


def decode(hexrow: str) -> list[list[int]]:
    b = bytes.fromhex(hexrow)
    if len(b) != 32:
        raise ValueError("a stage row is 32 bytes, got %d" % len(b))
    grid = []
    for r in range(8):
        row = []
        for c in range(16):
            p0 = b[2 * r + c // 8]
            p1 = b[16 + 2 * r + c // 8]
            bit = 7 - (c % 8)
            row.append(((p0 >> bit) & 1) | (((p1 >> bit) & 1) << 1))
        grid.append(row)
    return grid


def encode(grid: list[list[int]]) -> str:
    b = bytearray(32)
    for r in range(8):
        for c in range(16):
            v = grid[r][c]
            bit = 7 - (c % 8)
            byte = 2 * r + c // 8
            if v & 1:
                b[byte] |= 1 << bit
            if v & 2:
                b[16 + byte] |= 1 << bit
    return bytes(b).hex()


def show(grid: list[list[int]]) -> str:
    out = []
    for r in range(8):
        out.append("%d %s" % (r, " ".join("%d" % v for v in grid[r])))
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--hex", help="64-hex tile row")
    ap.add_argument("--tsv", help="stage TSV to read OFF's new column from")
    ap.add_argument("off", nargs="?", type=lambda s: int(s, 0), help="row offset")
    ap.add_argument("--set", action="append", default=[],
                    help="row,col=index to override (repeatable)")
    a = ap.parse_args(argv)
    hexrow = a.hex
    if a.tsv:
        hexrow = None
        for line in open(a.tsv, encoding="utf-8"):
            f = line.rstrip("\n").split("\t")
            if f[0].startswith("#") or len(f) < 3:
                continue
            if int(f[0], 0) == a.off:
                hexrow = f[2]
                break
        if hexrow is None:
            raise SystemExit("no row %s in %s" % (a.off, a.tsv))
    if not hexrow:
        raise SystemExit("give --hex or --tsv + off")
    grid = decode(hexrow)
    for spec in a.set:
        rc, idx = spec.split("=")
        r, c = (int(x) for x in rc.split(","))
        grid[r][c] = int(idx)
    print(show(grid))
    if a.set:
        print(encode(grid))
    return 0


if __name__ == "__main__":
    sys.exit(main())