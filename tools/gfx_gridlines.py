#!/usr/bin/env python3
"""Pass 108: de-stray the options-screen grid lines over the WHOLE BG2 sheet.

The options background grid is BG2 (8 bpp, charBase 0). Its tilemap is runtime-written
(pass 105) but sequentially: cell (bx,by) at VRAM 0xF000 holds tile number 32+bx+32*by
for rows 0-18 (the bottom row points at spare tiles of rows 15-17), and every tile is
DMA'd verbatim from ROM: tile n lives at VRAM 64n and comes from 0x5E90C0+64*(n-32)
(verified 0/638 mismatch against the VRAM at the options frame f5300). So the grid IS
stage-reachable through the tile graphics even though the tilemap is not.

The strays are two 8 bpp indices inside the sheet, both absent from any clean ramp:
byte 49 (line pixels too dark, 521 of them, never on the face) and byte 52 (831 dark
face stripes at columns 2/6 of scattered blocks, plus ~300 on the bright side of lines
where the highlight breaks). Pass 88 cleaned byte 52 only inside 0x5E90C0-0x5EC080
(rows 0-5); rows 6-19 kept both stray classes - the user-visible too-dark/too-light
line edges.

Fix, per stray pixel:
 - on a line (x%18 in 11/12 or y%18 in 7/8): the value linearly interpolated from the
   clean values of the same line column/row (the lines are smooth diagonal ramps, so
   interp lands on the ramp; crossing pixels get the mean of both interps);
 - 52 on the face: the tile's majority non-stray byte (the pass-88 rule).

NOTE (pass 109): the shipped TSV is TRIMMED to the 4 row-0 tiles. The 140 rows
6-19 rewrite the bytes the board preview (match setup / komi / hcap) reads as
4bpp line ink, so they turn board line segments into white ticks; do not ship
them again (tests/test_gfx_gridlines.py pins the boundary). docs/re/board-ticks.md.

    python3 tools/gfx_gridlines.py ROM VRAM out.tsv

ROM must be the post-`gfx_plategrid` image (the stage applies after it in build.py);
VRAM is a 0x18000 dump at the options frame (mgba_run.py --dump vram:0:98304=...).
"""
import sys
from collections import Counter
from bisect import bisect_left

DEF_BASE = 0x5E90C0
MAP_VRAM = 0xF000
STRAY = (49, 52)


def _interp(vals, stray_idx):
    """Linear interpolation of vals at stray_idx from clean values; edge = nearest clean."""
    clean = [i for i in range(len(vals)) if i not in stray_idx]
    out = {}
    for i in stray_idx:
        j = bisect_left(clean, i)
        if j == 0:
            out[i] = vals[clean[0]]
        elif j == len(clean):
            out[i] = vals[clean[-1]]
        else:
            x0, x1 = clean[j - 1], clean[j]
            y0, y1 = vals[x0], vals[x1]
            out[i] = int(round(y0 + (y1 - y0) * (i - x0) / (x1 - x0)))
    return out


def grid_screen(rom, vram, base=DEF_BASE):
    """screen[y][x] = (tile_offset, byte) for the BG2 grid, via the runtime map."""
    grid = [[None] * 240 for _ in range(160)]
    for by in range(20):
        for bx in range(30):
            o = MAP_VRAM + by * 64 + bx * 2
            v = (vram[o] | (vram[o + 1] << 8)) & 0x3FF
            off = base + 64 * (v - 32)
            tb = rom[off:off + 64]
            for r in range(8):
                for c in range(8):
                    grid[8 * by + r][8 * bx + c] = (off, tb[r * 8 + c])
    return grid


def stray_rows(rom, vram, base=DEF_BASE):
    grid = grid_screen(rom, vram, base)
    new = {}   # tile_offset -> bytearray
    def patch(off, r, c, val):
        if off not in new:
            new[off] = bytearray(rom[off:off + 64])
        new[off][r * 8 + c] = val
    vset = set()   # screen pixels already replaced by the vertical-line pass

    def col_vals(x):
        return [grid[y][x][1] for y in range(160)]

    def row_vals(y):
        return [grid[y][x][1] for x in range(240)]

    for x in range(11, 240, 18):          # vertical lines: dark col, bright col
        for dx in (0, 1):
            vals = col_vals(x + dx)
            si = {y for y, v in enumerate(vals) if v in STRAY}
            ip = _interp(vals, si)
            for y in si:
                patch(grid[y][x + dx][0], y % 8, (x + dx) % 8, ip[y])
                vset.add((y, x + dx))
    for y in range(7, 160, 18):           # horizontal lines: dark row, bright row
        for dy in (0, 1):
            vals = row_vals(y + dy)
            si = {x for x, v in enumerate(vals) if v in STRAY}
            ip = _interp(vals, si)
            for x in si:
                off, r, c = grid[y + dy][x][0], (y + dy) % 8, x % 8
                val = ip[x]
                if (y + dy, x) in vset:   # crossing: mean of both line interps
                    val = int(round((new[off][r * 8 + c] + val) / 2))
                patch(off, r, c, val)
    for by in range(20):                  # 52 left on the face -> tile majority face
        for bx in range(30):
            off = grid[8 * by + 4][8 * bx + 4][0]
            tb = rom[off:off + 64]
            if 52 not in tb:
                continue
            face = Counter(b for b in tb if b not in STRAY).most_common(1)[0][0]
            for r in range(8):
                for c in range(8):
                    x, y = 8 * bx + c, 8 * by + r
                    on_line = x % 18 in (11, 12) or y % 18 in (7, 8)
                    if tb[r * 8 + c] == 52 and not on_line:
                        patch(off, r, c, face)
    rows = []
    for off in sorted(new):
        old = rom[off:off + 64]
        nb = bytes(new[off])
        if nb != old:
            rows.append("%d\t%s\t%s" % (off, old.hex(), nb.hex()))
    return rows


def main():
    rom = open(sys.argv[1], "rb").read()
    vram = open(sys.argv[2], "rb").read()
    out = sys.argv[3] if len(sys.argv) > 3 else "work/gridlines.tsv"
    rr = stray_rows(rom, vram)
    open(out, "w").write("\n".join(rr) + "\n")
    print("%d tile rows -> %s" % (len(rr), out))


if __name__ == "__main__":
    main()