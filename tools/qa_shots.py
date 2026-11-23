#!/usr/bin/env python3
"""Drawn-text gate: shot every routed screen on the base JP ROM and the English
build, and report which screens our patches change at all. `jp_left.py` can only see
text in the text tables, so a screen whose two shots are identical still hides
Japanese drawn art - read the shot in that case.

    python3 tools/qa_shots.py                 # all routes below
    python3 tools/qa_shots.py options archive # a few
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
JP = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")
EN = os.path.join(ROOT, "build", "Hikaru no Go (English).gba")
OUT = os.path.join(ROOT, "work", "qa", "shots")
ROUTES = ["boot", "main", "modes", "name_entry", "options", "archive", "hub", "freeplay"]


def frames(route):
    """Total frame count of a route plan."""
    n = 0
    for line in open(os.path.join(TOOLS, "routes", route + ".txt"), encoding="utf-8"):
        parts = line.split("#")[0].split()
        if parts:
            n += int(parts[0])
    return n


def shot(rom, route, f, out):
    env = dict(os.environ, LD_PRELOAD=os.path.join(TOOLS, "mgba-build", "mgba-shim.so"))
    subprocess.run([sys.executable, os.path.join(TOOLS, "mgba_run.py"), rom,
                    "--route", os.path.join(TOOLS, "routes", route + ".txt"),
                    "--frames", str(f), "--shot", str(f - 5), "--shot-out", OUT],
                   check=True, env=env, stdout=subprocess.DEVNULL)
    p = os.path.join(OUT, "%s_f%06d.png" % ("".join(
        c if c.isalnum() else "_" for c in os.path.basename(rom)), f - 5))
    os.replace(p, out)


def main():
    routes = sys.argv[1:] or ROUTES
    os.makedirs(OUT, exist_ok=True)
    for route in routes:
        f = frames(route)
        a, b = os.path.join(OUT, route + "_jp.png"), os.path.join(OUT, route + "_en.png")
        shot(JP, route, f, a)
        shot(EN, route, f, b)
        n = int((np.asarray(Image.open(a)) != np.asarray(Image.open(b))).any(axis=2).sum())
        print("%-11s f=%-6d %s  %s" % (route, f - 5,
                                       "DIFF %6d px" % n if n else "SAME      ", b))


if __name__ == "__main__":
    main()
