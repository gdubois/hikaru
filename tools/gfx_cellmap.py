#!/usr/bin/env python3
"""gfx_cellmap.py - map screen cells to ROM tile offsets through one marker shot.

The zero-sweep atlas map only ever sees tiles with visible JP ink, so a canvas
cell the JP art left blank (the apex row over DATA's A on the options plate) is
absent from every `--tiles-map` built on it, and a stamp silently drops that ink.
bgcells cannot help either: the runtime-written tilemaps decode to nothing that
matches the screen (docs/re/options-tilemap.md).

This tool gets the missing link empirically, in one shot:

  write mode tags every 32-byte block of a candidate ROM run with a unique
  2-row palette-index marker (row 0 = b&15+1, row 7 = b>>4+1), so one scratch
  build + one emulator shot shows, in each displayed cell, which block feeds it:

    python3 tools/gfx_cellmap.py write ROM --out SCRATCH --from 0x3C2500 --to 0x3C2E00
    (boot SCRATCH through the route, screenshot the frame)
    python3 tools/gfx_cellmap.py read SHOT --pal PAL.BIN --from 0x3C2500 --to 0x3C2E00 \
        --band 56,44,160,32 [--palblk N] > cells.tsv

  read mode samples the two marker rows of every 8x8 cell in the band, decodes
  the block index, and prints `x y 0xOFF` rows - the full cell->offset map, blank
  cells included. --palblk picks the palette block (auto-scanned for the best
  marker count when omitted); --phase DX,DY forces the cell-grid phase
  (auto-detected from marker runs). Rows feed gfx_bandtext.py --tiles-map directly.
"""
from __future__ import annotations

import argparse
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gfx_bandtext import encode  # noqa: E402


def marker_bytes(b):
    """4bpp tile: row 0 all (b&15)+1, row 7 all (b>>4)+1, else index 0"""
    px = [0] * 64
    for c in range(8):
        px[c] = (b & 15) + 1
        px[56 + c] = ((b >> 4) & 15) + 1
    return encode(px, 2)


def full_bytes(b, which):
    """Whole tile one index: pass 1 carries b&15, pass 2 the (b>>4) nibble."""
    i = (b & 15) + 1 if which == 1 else ((b >> 4) & 15) + 1
    return encode([i] * 64, 2)


def read_full(img, cols, band, phase=(0, 0)):
    """Per 8-aligned cell rect, the dominant palette index (1-15) or None.
    Modal over all 64 px so a 1-px plate grid line crossing the cell cannot win."""
    idx_of = {}
    for i, col in enumerate(cols):
        idx_of.setdefault(col, i)
    px = img.load()
    x0, y0, w, h = band
    out = []
    for sy in range(y0 - y0 % 8 + phase[1], y0 + h, 8):
        for sx in range(x0 - x0 % 8 + phase[0], x0 + w, 8):
            if not (0 <= sx < img.width and 0 <= sy < img.height):
                continue
            votes = {}
            for ry in range(8):
                for rx in range(8):
                    if not (0 <= sx + rx < img.width and 0 <= sy + ry < img.height):
                        continue
                    i = idx_of.get(px[sx + rx, sy + ry])
                    if i:
                        votes[i] = votes.get(i, 0) + 1
            best = max(votes.items(), key=lambda kv: kv[1], default=(0, 0))
            out.append((sx, sy, best[0] if best[1] >= 32 else None))
    return out


def read_cells(img, cols, lo, hi, band, phase=(0, 0)):
    """Screen cells whose 8x8 tile is exactly a marker: uniform rows 0 and 7 at
    indices 1-15. Anything else (plate art, word ink) is skipped.
    phase = grid offset from the band-aligned origin (see marker_phase)."""
    idx_of = {}
    for i, col in enumerate(cols):
        idx_of.setdefault(col, i)
    px = img.load()
    x0, y0, w, h = band
    out = []
    for sy in range(y0 - y0 % 8 + phase[1], y0 + h, 8):
        for sx in range(x0 - x0 % 8 + phase[0], x0 + w, 8):
            if not (0 <= sx + 7 < img.width and 0 <= sy + 7 < img.height):
                continue
            row = [idx_of.get(px[sx + c, sy]) for c in range(8)]
            row7 = [idx_of.get(px[sx + c, sy + 7]) for c in range(8)]
            if not (row == row[:1] * 8 and row7 == row7[:1] * 8):
                continue  # marker rows are uniform
            if row[0] is None or row7[0] is None or not (1 <= row[0] <= 15 and 1 <= row7[0] <= 15):
                continue
            b = ((row7[0] - 1) << 4) | (row[0] - 1)
            off = lo + b * 32
            if lo <= off < hi:
                out.append((sx, sy, off))
    return out


def marker_phase(img, cols, band, span=8):
    """Candidate (dx, dy) grid offsets: a detected uniform run of a marker index
    (1-15) spanning >= span px is a cell top (row 0) or a cell bottom (row 7),
    so both alignments of each detected row/column are offered."""
    idx_of = {}
    for i, col in enumerate(cols):
        idx_of.setdefault(col, i)
    px = img.load()
    x0, y0, w, h = band
    ys, xs = {}, {}
    for sy in range(y0, min(y0 + h, img.height)):
        cur, run, start = None, 0, x0
        for sx in range(x0, min(x0 + w, img.width)):
            i = idx_of.get(px[sx, sy])
            if i is not None and i == cur:
                run += 1
                continue
            if cur is not None and 1 <= cur <= 15 and run >= span:
                ys[sy] = ys.get(sy, 0) + 1
                xs[start] = xs.get(start, 0) + 1
            cur, run, start = i, 1, sx
        if cur is not None and 1 <= cur <= 15 and run >= span:
            ys[sy] = ys.get(sy, 0) + 1
            xs[start] = xs.get(start, 0) + 1
    by, bx = y0 - y0 % 8, x0 - x0 % 8
    dys = sorted({(y - by) % 8 for y in ys} | {((y - 7) - by) % 8 for y in ys})
    dxs = sorted({(x - bx) % 8 for x in xs} | {((x - 7) - bx) % 8 for x in xs})
    return [(dx, dy) for dy in (dys or [0]) for dx in (dxs or [0])]


def pal_table(pal_raw, blk):
    """16 BGR555 colours of palette block `blk`, expanded the way the PPU shows them."""
    out = []
    for i in range(16):
        c = int.from_bytes(pal_raw[blk * 32 + i * 2:blk * 32 + i * 2 + 2], "little")
        r, g, b = c & 31, (c >> 5) & 31, (c >> 10) & 31
        out.append(((r << 3) | (r >> 2), (g << 3) | (g >> 2), (b << 3) | (b >> 2)))
    return out


def best_block(img, pal_raw, lo, hi, band):
    """(block, phase, count): the palette block and grid phase decoding the most
    marker cells. The plate's cell grid need not align with the band origin
    (pass 119: the options record's rows start at y47, the band said y48), so the
    phase is searched, not assumed."""
    best, counts = (0, (0, 0)), -1
    for blk in range(16):
        cols = pal_table(pal_raw, blk)
        for phase in marker_phase(img, cols, band):
            n = len(read_cells(img, cols, lo, hi, band, phase))
            if n > counts:
                best, counts = (blk, phase), n
    return best[0], best[1], counts


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("write")
    w.add_argument("rom")
    w.add_argument("--out", required=True)
    w.add_argument("--full", type=int, choices=(1, 2), help="solid-index pass; immune to row sampling")
    w.add_argument("--from", dest="lo", type=lambda v: int(v, 0), required=True)
    w.add_argument("--to", dest="hi", type=lambda v: int(v, 0), required=True)
    r = sub.add_parser("read")
    r.add_argument("--full", action="store_true", help="read centre-pixel indices, not marker rows")
    r.add_argument("--phase", help="force grid phase DX,DY; auto-search when omitted")
    r.add_argument("shot")
    r.add_argument("--pal", required=True)
    r.add_argument("--from", dest="lo", type=lambda v: int(v, 0), required=True)
    r.add_argument("--to", dest="hi", type=lambda v: int(v, 0), required=True)
    r.add_argument("--band", required=True, help="x,y,w,h screen px")
    r.add_argument("--palblk", type=int, help="palette block; auto-scan when omitted")
    a = ap.parse_args(argv)

    if a.cmd == "write":
        rom = bytearray(open(a.rom, "rb").read())
        assert (a.hi - a.lo) % 32 == 0 and a.hi > a.lo
        for i, off in enumerate(range(a.lo, a.hi, 32)):
            rom[off:off + 32] = full_bytes(i, a.full) if a.full else marker_bytes(i)
        open(a.out, "wb").write(rom)
        print(f"marked {(a.hi - a.lo) // 32} blocks 0x{a.lo:06X}..0x{a.hi:06X} -> {a.out}")
        return 0
    img = Image.open(a.shot)
    pal_raw = open(a.pal, "rb").read()
    band = tuple(int(v) for v in a.band.split(","))
    blk = a.palblk
    phase = tuple(int(v) for v in a.phase.split(",")) if a.phase else None
    if phase is None:
        if blk is None:
            blk, phase, n = best_block(img, pal_raw, a.lo, a.hi, band)
            print(f"# auto palette block {blk} phase {phase[0]},{phase[1]}: {n} cells", file=sys.stderr)
        else:
            cols = pal_table(pal_raw, blk)
            phase = max(marker_phase(img, cols, band),
                        key=lambda ph: len(read_cells(img, cols, a.lo, a.hi, band, ph)))
    if a.full:
        cols = pal_table(pal_raw, blk)
        for sx, sy, i in read_full(img, cols, band, phase):
            print(sx, sy, i if i is not None else "-")
        return 0
    for sx, sy, off in read_cells(img, pal_table(pal_raw, blk), a.lo, a.hi, band, phase):
        print(sx, sy, hex(off))
    return 0


if __name__ == "__main__":
    sys.exit(main())
