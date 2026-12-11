#!/usr/bin/env python3
"""gfx_nibbles.py - read and write 32-byte tile rows as an 8x8 index map.

Stage rows (patches/gfx_*.tsv) are offset + old-hex + new-hex of one 8x8 4bpp
tile cell: byte 4r + c//2 holds pixels (r, 2*(c//2)) and (r, 2*(c//2)+1),
low nibble = even column (GBA 4bpp convention). Ink on the options plate is
index 1; the other indices are the plate's dither greys. Decoding a row by
hand is the trap that cost passes 119-127, so the map is printed here instead:

    python3 tools/gfx_nibbles.py --tsv patches/gfx_labels.tsv 3943716
    python3 tools/gfx_nibbles.py --hex 00111100... --set 7,7=0   # patched hex

--set takes row,col=index pairs (row/col 0-7) and prints the patched row.
The 2bpp plane-major 16x8 model this tool shipped with was wrong for the
word band (pass 131 calibration: 4bpp decode of 3943716 reproduces the
on-screen apex fragment, 2bpp decode is noise); a single-nibble screen probe
is the authority if the nibble order is ever doubted.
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
        for c in range(8):
            byte = b[4 * r + c // 2]
            row.append(byte & 0xF if c % 2 == 0 else (byte >> 4) & 0xF)
        grid.append(row)
    return grid


def encode(grid: list[list[int]]) -> str:
    b = bytearray(32)
    for r in range(8):
        for c in range(8):
            v = grid[r][c] & 0xF
            byte = 4 * r + c // 2
            if c % 2 == 0:
                b[byte] = (b[byte] & 0xF0) | v
            else:
                b[byte] = (b[byte] & 0x0F) | (v << 4)
    return bytes(b).hex()


def show(grid: list[list[int]]) -> str:
    out = []
    for r in range(8):
        out.append("%d %s" % (r, " ".join("%2d" % v for v in grid[r])))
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