#!/usr/bin/env python3
"""atlasmap.py - repo wrapper for the package's boot-probe tile map (mGBA seam).

The Mesen-backed sweep moved into the shared package (2026-11-28) and boots through the
mGBA seam instead: same binary probing, same `idx rom x0 y0 x1 y1` TSV, ~15x faster, and
partial bboxes come back flagged as origin HINTS on stderr (resolve them with
tools/shared/tools/atlasgrid.py). This wrapper only keeps the repo's old defaults:

  python3 tools/atlasmap.py LO HI [--shot 5300] [--name am] [--rom BUILD] [--tsv T]

route = the game's options boot route `work/route_opt.txt` (pass 8 convention) unless
--route says otherwise; see the package docstring for the algorithm.
"""
import argparse
import os
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TOOLS, "shared", "tools"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo")
    ap.add_argument("hi")
    ap.add_argument("--shot", type=int, default=5300)
    ap.add_argument("--name", default="am")
    ap.add_argument("--rom", default=os.path.join("build", "Hikaru no Go (English).gba"))
    ap.add_argument("--route", default=os.path.join("work", "route_opt.txt"))
    ap.add_argument("--png", action="store_true", help="accepted, no-op (the package draws no montage)")
    ap.add_argument("--tsv")
    a = ap.parse_args()
    if not os.path.exists(a.route):
        raise SystemExit("no route %s: pass --route tools/routes/<name>.txt" % a.route)
    argv = [sys.argv[0], a.rom, a.lo, a.hi, "--route", a.route, "--shot", str(a.shot),
            "--name", a.name]
    if a.tsv:
        argv += ["--tsv", a.tsv]
    import atlasmap
    atlasmap.main(argv)


if __name__ == "__main__":
    main()
