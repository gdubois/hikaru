#!/usr/bin/env python3
"""Stamp a bold TTF label into the options-screen label bands, and align a bar.

gfx_labelbands.py re-typesets through shot/ink heuristics that assume a JP-base
run with `--bar`; its tile crop silently drops the mask (pass 87 forensics).
This tool does the one job with no heuristics: the cell map (--tiles-map, from
atlasgrid over a zero-sweep) says which 8x8 tile draws which screen box, the
palette index classes are known (kanji ink cleared, bar and plate kept), and
line_mask() supplies the proven glyph bitmap.

`--thicken` is the pass-90 fake bold: no font at all. It reads the shipped thin
ink out of the mapped cells and ORs each ink pixel into its right neighbour, so
the bold footprint is exactly the thin footprint shifted 1 px - never a
re-typeset width that would drift glyphs into unmapped atlas gaps.

Rows are written as OFF<TAB>old<TAB>new hex, old = the bytes on the base JP
ROM, so they merge into patches/gfx_labels.tsv one row per offset.
"""
import argparse
import collections
import os
import sys
from PIL import Image, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gfx_labelbands import line_mask # noqa: E402

BAR_IDX = {8, 9, 10}


def decode(b, bpp=2):
    if bpp == 8:
        return list(b)
    return [(b[y * 4 + x // 2] & 15 if x % 2 == 0 else b[y * 4 + x // 2] >> 4)
            for y in range(8) for x in range(8)]


def encode(px, bpp=2):
    if bpp == 8:
        return bytes(px)
    out = bytearray(32)
    for i, v in enumerate(px):
        r, c = divmod(i, 8)
        if c % 2 == 0:
            out[r * 4 + c // 2] = v & 15
        else:
            out[r * 4 + c // 2] |= (v & 15) << 4
    return bytes(out)


def stamp(mask, bw, bh, x, y, im):
    px = im.load()
    for j in range(im.height):
        for i in range(im.width):
            if px[i, j] > 110 and 0 <= x + i < bw and 0 <= y + j < bh:
                mask[(y + j) * bw + x + i] = 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--box", required=True, help="bx:by:bw:bh screen box")
    ap.add_argument("--text", help="label text (not needed with --thicken)")
    ap.add_argument("--font", default="tools/fonts/DotGothic16-Regular.ttf")
    ap.add_argument("--size", type=int, default=16)
    ap.add_argument("--tracking", type=int, default=2)
    ap.add_argument("--bold", action="store_true")
    ap.add_argument("--thicken", action="store_true",
                    help="fake bold in place: dilate the shipped ink 1 px right, no font")
    ap.add_argument("--ink", default="1", help="palette indices that count as word ink")
    ap.add_argument("--fg", type=int, default=1)
    ap.add_argument("--bpp", type=int, default=2, choices=(2, 8),
                    help="tile depth of the target record (chrome blocks are 8bpp)")
    ap.add_argument("--clear", default="1,2,6,7",
                    help="source indices the old text owns (kanji ink classes)")
    ap.add_argument("--yoff", type=int, default=2, help="glyph top inside the box")
    ap.add_argument("--tiles-map", required=True, help="OFF<TAB>x<TAB>y rows")
    ap.add_argument("--bar-align", help="y0:y1 rows of a bar to give one common extent")
    ap.add_argument("--tsv", help="append OFF old new rows here")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    bx, by, bw, bh = (int(v) for v in a.box.split(":"))
    clear = {int(v) for v in a.clear.split(",") if v != ""}
    cells = []
    for line in open(a.tiles_map):
        f = line.split()
        if len(f) == 3:
            off, x, y = (int(v, 0) if v.startswith("0x") else int(v) for v in f)
            if bx <= x < bx + bw and by <= y < by + bh:
                cells.append((off, x, y))
    assert cells, "no tiles in map for box"
    rom = bytearray(open(a.rom, "rb").read())
    rows = {}
    TL = {2: 32, 8: 64}[a.bpp]
    if a.thicken:
        ink = {int(v) for v in a.ink.split(",") if v != ""}
        grid = {}
        for off, x, y0 in cells:
            src = decode(bytes(rom[off:off + TL]), a.bpp)
            for r in range(8):
                for c in range(8):
                    sx, sy = x + c, y0 + r
                    if bx <= sx < bx + bw and by <= sy < by + bh and src[r * 8 + c] in ink:
                        grid[(sx, sy)] = src[r * 8 + c]
        for off, x, y0 in cells:
            old = bytes(rom[off:off + TL])
            src = decode(old, a.bpp)
            crop = list(src)
            for r in range(8):
                for c in range(8):
                    sx, sy = x + c, y0 + r
                    if bx <= sx < bx + bw and by <= sy < by + bh:
                        if (sx, sy) not in grid and (sx - 1, sy) in grid:
                            crop[r * 8 + c] = grid[(sx - 1, sy)]
            if crop != src:
                rows[off] = (old, encode(crop, a.bpp))
                rom[off:off + TL] = rows[off][1]
    else:
        assert a.text, "--text required without --thicken"
        mask = [0] * (bw * bh)
        font = ImageFont.truetype(a.font, a.size)
        ims = [line_mask(l, font, a.tracking, a.bold) for l in a.text.split("|")]
        widest = max(im.width for im in ims)
        if widest > bw:
            raise SystemExit("text %r is %d px wide, box is %d" % (a.text, widest, bw))
        y = a.yoff
        for im in ims:
            stamp(mask, bw, bh, (bw - im.width) // 2, y, im)
            y += im.height + 1
        covered = {(x, y0) for off, x, y0 in cells}
        miss = sorted({(bx + c, by + r) for r in range(bh) for c in range(bw)
                       if mask[r * bw + c] and
                       ((bx + c) // 8 * 8, (by + r) // 8 * 8) not in covered})
        if miss:
            raise SystemExit("tile map has no cell for ink at %s… (%d px): stamp would "
                             "silently skip those cells - fix the map first"
                             % (miss[:4], len(miss)))
        for off, x, y0 in cells:
            old = bytes(rom[off:off + TL])
            src = decode(old, a.bpp)
            crop = []
            for r in range(8):
                for c in range(8):
                    sx, sy = x + c, y0 + r
                    v = src[r * 8 + c]
                    if bx <= sx < bx + bw and by <= sy < by + bh:
                        crop.append(a.fg if mask[(sy - by) * bw + sx - bx]
                                    else (0 if v in clear else v))
                    else:
                        crop.append(v)
            rows[off] = (old, encode(crop, a.bpp))
            rom[off:off + TL] = rows[off][1]
    if a.bar_align and not a.thicken:
        by0, by1 = (int(v) for v in a.bar_align.split(":"))
        spans = collections.defaultdict(list)
        for off, x, y0 in cells:
            src = decode(bytes(rom[off:off + TL]), a.bpp)
            for r in range(8):
                sy = y0 + r
                if not by0 <= sy <= by1:
                    continue
                cols = [c for c in range(8) if src[r * 8 + c] in BAR_IDX]
                if cols:
                    spans[sy].append((x + cols[0], x + cols[-1]))
        cl = min(s for row in spans.values() for s, e in row)
        cr = max(e for row in spans.values() for s, e in row) + 1
        for off, x, y0 in cells:
            src = decode(bytes(rom[off:off + TL]), a.bpp)
            crop = list(src)
            touched = False
            for r in range(8):
                sy = y0 + r
                if not by0 <= sy <= by1:
                    continue
                barcols = [src[r * 8 + c] for c in range(8)
                           if src[r * 8 + c] in BAR_IDX]
                if not barcols:
                    continue
                dom = collections.Counter(barcols).most_common(1)[0][0]
                for c in range(8):
                    sx = x + c
                    if cl <= sx < cr:
                        if src[r * 8 + c] not in BAR_IDX:
                            crop[r * 8 + c] = dom
                            touched = True
                    elif src[r * 8 + c] in BAR_IDX:
                        crop[r * 8 + c] = 0
                        touched = True
            if touched:
                rows[off] = (rows[off][0], encode(crop, a.bpp))
                rom[off:off + TL] = rows[off][1]
        print("bar rows y%d-%d aligned to x%d-%d" % (by0, by1, cl, cr - 1))
    if a.apply:
        open(a.rom, "wb").write(rom)
        print("patched %s (%d tiles)" % (a.rom, len(rows)))
    if a.tsv:
        with open(a.tsv, "a", encoding="utf-8") as f:
            for off, (old, new) in sorted(rows.items()):
                f.write("%d\t%s\t%s\n" % (off, old.hex(), new.hex()))
        print("appended %d rows to %s" % (len(rows), a.tsv))


if __name__ == "__main__":
    main()