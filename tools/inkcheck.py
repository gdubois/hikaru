#!/usr/bin/env python3
"""inkcheck.py - diff the shipped pixels against the rendered intent, per pixel.

Every visual defect that reached the user (the missing A tops in ERASE DATA, a
speaker name in the wrong colour) was "the shipped bitmap is not the bitmap the
stamp tool intended", found by eye in a zoomed shot. This tool renders the intent
through the same line_mask path the stamp tools use and diffs it against what
actually shipped, so the class is caught by a number instead of a retina:

    # from a screenshot crop (options words: dark ink on a light plate)
    python3 tools/inkcheck.py --shot work/qa/erase.png --box 56:50:100:20 \
        --at 65:53 --text "ERASE DATA" --bold

    # from ROM tiles through a cell map (bgcells, blank cells included)
    python3 tools/inkcheck.py --rom ROM --map cells.tsv --box 56:50:100:20 \
        --at 65:53 --text "ERASE DATA" --bold --ink 1

    # colour gate: the speaker name must ship in its token colour
    python3 tools/inkcheck.py --shot shot.png --box 8:20:60:8 \
        --expect-color 252,252,88

The placement is searched +/-8 px around --at (the mask's own bbox top-left), the
gate fails on MISSING ink pixels (the apex class), reports extra ink for the eye,
and --expect-color fails when the colour is absent from the box. Exit 0 = green,
1 = defect found. --ink: comma-separated palette indices counting as word ink in
ROM mode; in shot mode --ink dark (default) or color:R,G,B.
"""
from __future__ import annotations

import argparse
import collections
import os
import sys

from PIL import Image, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gfx_bandtext import decode  # noqa: E402
from gfx_labelbands import line_mask  # noqa: E402

TL = {2: 32, 8: 64}


def expected_mask(text, font_path, size, tracking, bold):
    font = ImageFont.truetype(font_path, size)
    return line_mask(text, font, tracking, bold=bold)


def ink_from_shot(img, box, ink_spec):
    """screen-space set of ink pixels inside box, from a PNG crop"""
    bx, by, bw, bh = box
    px = img.convert("RGB").load()
    if ink_spec.startswith("color:"):
        r, g, b = (int(v) for v in ink_spec[6:].split(","))
        test = lambda p: abs(p[0] - r) <= 12 and abs(p[1] - g) <= 12 and abs(p[2] - b) <= 12
    else:  # dark: word ink on a light plate
        test = lambda p: max(p) < 128
    return {(x, y) for y in range(by, by + bh) for x in range(bx, bx + bw) if test(px[x, y])}


def ink_from_rom(rom, map_rows, box, ink_idx):
    """screen-space set of ink pixels inside box, from cell-map + ROM tiles"""
    bx, by, bw, bh = box
    ink = set()
    for off, x, y in map_rows:
        if not (bx <= x < bx + bw and by <= y < by + bh):
            continue
        src = decode(bytes(rom[off:off + TL[2]]), 2)
        for r in range(8):
            for c in range(8):
                if src[r * 8 + c] in ink_idx and bx <= x + c < bx + bw and by <= y + r < by + bh:
                    ink.add((x + c, y + r))
    return ink


def load_map(path):
    rows = []
    for line in open(path):
        f = line.split()
        if len(f) == 3:
            rows.append(tuple(int(v, 0) if v.startswith("0x") else int(v) for v in f))
    return rows

def diff(mask, shipped, at, search=8):
    """best placement of mask over shipped; returns (dx, dy, missing, extra)

    missing = mask ink pixels with no shipped ink (the defect class); extra =
    shipped ink inside the placed mask bbox (+2 px) that the mask does not own.
    """
    mw, mh = mask.size
    mp = mask.load()
    exp = {(at[0] + i, at[1] + j) for j in range(mh) for i in range(mw) if mp[i, j] > 110}
    best = None
    for dy in range(-search, search + 1):
        for dx in range(-search, search + 1):
            shifted = {(x + dx, y + dy) for (x, y) in exp}
            miss = sorted(shifted - shipped)
            if best is None or len(miss) < len(best[2]):
                best = (dx, dy, miss)
    dx, dy, miss = best
    placed = {(x + dx, y + dy) for (x, y) in exp}
    if not placed:
        return dx, dy, sorted(exp), []
    xs = [p[0] for p in placed]
    ys = [p[1] for p in placed]
    extra = sorted(
        p for p in shipped
        if min(xs) - 2 <= p[0] <= max(xs) + 2 and min(ys) - 2 <= p[1] <= max(ys) + 2
        and p not in placed)
    return dx, dy, miss, extra


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot", help="screenshot PNG to diff against")
    ap.add_argument("--rom", help="ROM to read shipped tiles from")
    ap.add_argument("--map", help="cell map TSV (OFF x y rows) for --rom")
    ap.add_argument("--box", required=True, help="bx:by:bw:bh screen box")
    ap.add_argument("--at", help="x:y expected mask top-left; searched +/-8 around it")
    ap.add_argument("--text", help="word to render as intent")
    ap.add_argument("--font", default="tools/fonts/DotGothic16-Regular.ttf")
    ap.add_argument("--size", type=int, default=16)
    ap.add_argument("--tracking", type=int, default=2)
    ap.add_argument("--bold", action="store_true")
    ap.add_argument("--ink", default="dark",
                    help="shot mode: dark|color:R,G-B; rom mode: comma-separated indices")
    ap.add_argument("--expect-color", help="R,G,B that must appear in the box (colour gate)")
    a = ap.parse_args(argv)
    box = tuple(int(v) for v in a.box.split(":"))
    at = (int(v) for v in a.at.split(":")) if a.at else (box[0], box[1])
    at = tuple(at)

    if a.expect_color:
        if not a.shot:
            ap.error("--expect-color needs --shot")
        r, g, b = (int(v) for v in a.expect_color.split(","))
        px = Image.open(a.shot).convert("RGB").load()
        bx, by, bw, bh = box
        hit = sum(1 for y in range(by, by + bh) for x in range(bx, bx + bw)
                  if abs(px[x, y][0] - r) <= 12 and abs(px[x, y][1] - g) <= 12
                  and abs(px[x, y][2] - b) <= 12)
        tally = collections.Counter(px[x, y] for y in range(by, by + bh) for x in range(bx, bx + bw))
        print(f"expect-color {r},{g},{b}: {hit} px in box; top colours {tally.most_common(3)}")
        return 0 if hit else 1

    if not a.text:
        ap.error("--text required")
    mask = expected_mask(a.text, a.font, a.size, a.tracking, a.bold)
    if a.shot:
        shipped = ink_from_shot(Image.open(a.shot), box, a.ink)
    elif a.rom and a.map:
        shipped = ink_from_rom(open(a.rom, "rb").read(), load_map(a.map), box,
                               {int(v) for v in a.ink.split(",") if v != ""})
    else:
        ap.error("--shot or --rom+--map required")
    dx, dy, miss, extra = diff(mask, shipped, at)
    rows = collections.Counter(y for _, y in miss)
    print(f"placement dx={dx} dy={dy}; missing {len(miss)} px "
          f"({dict(sorted(rows.items()))}); extra {len(extra)} px")
    if miss:
        print("missing at:", miss[:40])
    return 1 if miss else 0


if __name__ == "__main__":
    sys.exit(main())
