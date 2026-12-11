#!/usr/bin/env python3
"""gfx_wordmap.py - turn a tools/sentinel.py log into a tile->screen word map,
and decode each mapped tile (JP base vs build) so glyph defects are visible.

sentinel.py paints a 32-byte ROM window with a sentinel palette index and reports
where that tile is *referenced by the tilemap* (bbox = the 8x8 block on screen).
A tile registers even when it carries no glyph ink, so the log alone cannot say
which tile is a letter or whether it is defective; this tool decodes the actual
bytes at each logged offset from the JP base and the build and prints them as
8x8 index art (ink=#, dither=+, blank=.) so the word band can be read and the
OFF-x-y map (tools/gfx_bandtext.py --tiles-map format) emitted.

    python3 tools/gfx_wordmap.py SENTINEL.log --jp JP.gba --build BUILD.gba \
        --ymin 16 --ymax 71 --tsv work/gfx/p134/wordmap.tsv
"""
from __future__ import annotations

import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gfx_nibbles import decode  # noqa: E402

LINE = re.compile(r"(0x[0-9A-Fa-f]+)\s+\+0x\s*(\d+)\s+(\d+)\s*px\s+bbox\s*\(([^)]*)\)")


def parse_sentinel(path):
    """-> [(off, x0, y0, x1, y1, px)] tile origins (top-left) from a sentinel log."""
    out = []
    for line in open(path, encoding="utf-8"):
        m = LINE.search(line)
        if not m:
            continue
        off = int(m.group(1), 16)
        px = int(m.group(3))
        box = [int(v) for v in m.group(4).split(",")]
        out.append((off, box[0], box[1], box[2], box[3], px))
    return out


def art(grid, ink=1):
    rows = []
    for r in range(8):
        s = []
        for c in range(8):
            v = grid[r][c]
            s.append("#" if v == ink else ("+" if v else "."))
        rows.append("".join(s))
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("sentinel_log")
    ap.add_argument("--jp", required=True, help="JP base ROM")
    ap.add_argument("--build", help="build ROM to diff against (optional)")
    ap.add_argument("--ymin", type=int, default=16)
    ap.add_argument("--ymax", type=int, default=71, help="inclusive tile-origin y")
    ap.add_argument("--xmin", type=int, default=0)
    ap.add_argument("--xmax", type=int, default=240)
    ap.add_argument("--tsv", help="write OFF<TAB>x<TAB>y rows here (gfx_bandtext map)")
    ap.add_argument("--ink-only", action="store_true",
                    help="map only tiles whose JP base carries index-1 ink")
    a = ap.parse_args(argv)

    jp = open(a.jp, "rb").read()
    build = open(a.build, "rb").read() if a.build else None
    tiles = [t for t in parse_sentinel(a.sentinel_log)
             if a.ymin <= t[2] <= a.ymax and a.xmin <= t[1] < a.xmax]
    tiles.sort(key=lambda t: (t[2], t[1]))

    map_rows = []
    for off, x0, y0, x1, y1, px in tiles:
        jp_grid = decode(bytes(jp[off:off + 32]).hex())
        jp_ink = sum(1 for r in jp_grid for v in r if v == 1)
        bd_grid = decode(bytes(build[off:off + 32]).hex()) if build else None
        hdr = "0x%07X (%d,%d)-(%d,%d) px=%d jp_ink=%d" % (off, x0, y0, x1, y1, px, jp_ink)
        print(hdr)
        ja, ba = art(jp_grid), None
        da = None
        if bd_grid is not None:
            ba = art(bd_grid)
            da = ["".join("X" if jp_grid[r][c] != bd_grid[r][c] else "."
                          for c in range(8)) for r in range(8)]
        for r in range(8):
            line = "  JP " + ja[r]
            if ba is not None:
                line += "   BUILD " + ba[r] + "   DIFF " + da[r]
            print(line)
        if jp_ink or not a.ink_only:
            map_rows.append((off, x0, y0))

    if a.tsv:
        with open(a.tsv, "w", encoding="utf-8") as f:
            for off, x, y in map_rows:
                f.write("%d\t%d\t%d\n" % (off, x, y))
        print("\nwrote %d map rows to %s" % (len(map_rows), a.tsv))
    return 0


if __name__ == "__main__":
    sys.exit(main())