#!/usr/bin/env python3
"""gfx_preview.py - preview a repaint as an image before any byte moves.

Thin CLI over the shared authoring canvas (tools/shared/tools/gfx_canvas.py): stamp
the word and the rule/line segments you intend to ship, count their ink, and save a
PNG, so geometry (width, centring, line endpoints) is checked as an image instead of
being discovered in a ROM shot afterwards. The patches/*.tsv stage stays the product;
this only answers "will it land where I think, and how wide is it".

    python3 tools/gfx_preview.py --text "ERASE DATA" --x 8 --y 40 \
        --rule 47,8,79 --rule 48,8,79 --out work/preview.png

Prints the stamped width/height and ink counts of the text and of the segments, so a
repaint that would clip its cell or miss its endpoint fails here, in one second,
instead of in a ROM shot after the build.
"""
from __future__ import annotations

import argparse
import os
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TOOLS, "shared", "tools"))

import gfx_canvas as GC  # noqa: E402
import gfx_font as F  # noqa: E402

# preview palette: 0 background, 1 ink, 2 cyan, 3 violet (the house rule colours)
PAL = [(16, 16, 16), (235, 235, 235), (86, 199, 232), (146, 92, 219)]


def render(text=None, x=0, y=0, scale=1, ink=1, rules=(), lines=(), w=240, h=160):
    """Stamp text and segments on one canvas; return (canvas, stats dict).

    stats: text ink and segment ink counted on their own canvases, so an overlap
    between word and rule is visible in the numbers instead of hiding in the image.
    """
    c = GC.Canvas(w, h)
    stats = {}
    if text:
        tc = GC.Canvas(w, h)
        tw, th = GC.place_text(tc, text, x, y, F.GLYPHS, scale, ink)
        stats["text"] = {"ink": sum(row.count(1) for row in tc.px), "w": tw, "h": th}
        c.blit(tc.px, 0, 0, ink)
    segs = []
    for r in rules:
        ry, x0, x1 = (int(v) for v in r.split(","))
        segs.append(((x0, ry), (x1, ry)))
    for ln in lines:
        x0, y0, x1, y1 = (int(v) for v in ln.split(","))
        segs.append(((x0, y0), (x1, y1)))
    if segs:
        sc = GC.Canvas(w, h)
        for p0, p1 in segs:
            GC.draw_line(sc, p0, p1, ink)
        stats["segments"] = {"count": len(segs),
                             "ink": sum(row.count(1) for row in sc.px)}
        for p0, p1 in segs:
            GC.draw_line(c, p0, p1, ink)
    return c, stats


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--text")
    ap.add_argument("--x", type=int, default=0)
    ap.add_argument("--y", type=int, default=0)
    ap.add_argument("--scale", type=int, default=1)
    ap.add_argument("--ink", type=int, default=1)
    ap.add_argument("--rule", action="append", default=[],
                    help="y,x0,x1 - horizontal segment, repeatable")
    ap.add_argument("--line", action="append", default=[],
                    help="x0,y0,x1,y1 - Bresenham segment, repeatable")
    ap.add_argument("--w", type=int, default=240)
    ap.add_argument("--h", type=int, default=160)
    ap.add_argument("--out", help="write the preview PNG here")
    a = ap.parse_args(argv)
    c, stats = render(a.text, a.x, a.y, a.scale, a.ink, a.rule, a.line, a.w, a.h)
    if "text" in stats:
        t = stats["text"]
        print("text %r scale %d at (%d,%d) -> %dx%d ink %d"
              % (a.text, a.scale, a.x, a.y, t["w"], t["h"], t["ink"]))
    if "segments" in stats:
        print("segments %d ink %d" % (stats["segments"]["count"], stats["segments"]["ink"]))
    print("canvas %dx%d" % (c.w, c.h))
    if a.out:
        c.save_png(a.out, PAL)
        print("wrote %s" % a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())