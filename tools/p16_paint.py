#!/usr/bin/env python3
"""p16_paint.py - repaint one in-match SELECT-bar word block with English text.

The six bar words (パス 終局 投了 中断 待った 初手) are NOT composed from a glyph
atlas: each word is a baked 0x380-byte 4bpp strip at 0x4F5D4C + 0x380*k that the
game copies verbatim into OBJ VRAM slot 0x10500 and paints with four OBJ cells.
The byte order of the strip (measured per-tile by tools/mgba_sweep.py --step 0x20
on the freeplay route, shot f13850) is cells stored right-to-left, each cell's
tiles row-major:

    cell A  x160 w16  -> tiles 0..3      (ROM +0x000)
    cell B  x128 w32  -> tiles 4..11     (ROM +0x080)
    cell C  x96  w32  -> tiles 12..19    (ROM +0x100)
    cell D  x64  w32  -> tiles 20..27    (ROM +0x180)

so the visible canvas is x64-176 (112 px) x y61-77 (16 px). This tool writes a
5x7 capitals string (tools/gfx5x7.py) into that canvas so the repaint can be
proved end to end. Index 0 = transparent, ink ramp = 1..7 (7 = brightest stroke).

    python3 tools/p16_paint.py IN.gba OUT.gba --word 0 --text PASS [--fg 7]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gfx5x7 import GLYPHS  # noqa: E402

WORD0 = 0x4F5D4C               # first word block (パス); stride 0x380
CELLS = ((160, 16), (128, 32), (96, 32), (64, 32))   # OBJ cells, strip order
ORIGIN = (64, 61)               # canvas top-left on screen

def strip_tiles():
    """Canvas tile (screen x, y) -> tile index in the strip, for every tile."""
    order = []
    for x, w in CELLS:
        for y in range(ORIGIN[1], ORIGIN[1] + 16, 8):
            order += [(x + dx, y) for dx in range(0, w, 8)]
    return order


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("out")
    ap.add_argument("--word", type=int, required=True, help="0..5 = パス 終局 投了 中断 待った 初手")
    ap.add_argument("--text", required=True)
    ap.add_argument("--fg", type=int, default=7)
    ap.add_argument("--off", type=lambda v: int(v, 0), help="override block offset")
    a = ap.parse_args()

    rom = bytearray(open(a.rom, "rb").read())
    base = a.off if a.off is not None else WORD0 + 0x380 * a.word
    text = a.text.upper()
    px, py = 16, 4                     # centre-ish: 5 px glyphs + 1 px gap
    canvas = [[0] * 112 for _ in range(16)]
    for ch in text:
        if ch not in GLYPHS:
            sys.exit("no glyph %r in gfx5x7" % ch)
        for row, bits in enumerate(GLYPHS[ch]):
            for col, bit in enumerate(bits):
                if bit == "#":
                    canvas[py + row][px + col] = a.fg
        px += 6
        if px > 106:
            sys.exit("text too long for the 112 px canvas")
    tile_of = {(x - ORIGIN[0], y - ORIGIN[1]): i for i, (x, y) in enumerate(strip_tiles())}
    for (tx, ty), idx in tile_of.items():
        tile = bytearray(32)
        for y in range(8):
            for x in range(8):
                v = canvas[ty + y][tx + x]
                p = y * 4 + x // 2
                if x & 1:
                    tile[p] |= v << 4          # low nibble = left pixel
                else:
                    tile[p] |= v
        rom[base + idx * 0x20: base + idx * 0x20 + 32] = tile
    open(a.out, "wb").write(rom)
    print("wrote %s (%r at 0x%06X, canvas %dx%d from x%d y%d)"
          % (a.out, text, base, 112, 16, ORIGIN[0], ORIGIN[1]))


if __name__ == "__main__":
    main()
