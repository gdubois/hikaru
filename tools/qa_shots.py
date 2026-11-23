#!/usr/bin/env python3
"""Drawn-text gate: shot every tour screen on the base JP ROM and the English
build, and report which screens our patches change at all. `jp_left.py` can only see
text in the text tables, so a screen whose two shots are identical still hides
Japanese drawn art - read the shot in that case.

Screen/route/frames come from `qa_tour.SCREENS` (the stable frames proven by the
contact-sheet tour), so both ROMs are always shot on the same real screen.

    python3 tools/qa_shots.py                    # every tour screen
    python3 tools/qa_shots.py options archive    # a few by screen name
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa_tour import tour  # noqa: E402

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
JP = os.path.join(ROOT, "rom", "Hikaru no Go (Japan).gba")
EN = os.path.join(ROOT, "build", "Hikaru no Go (English).gba")
OUT = os.path.join(ROOT, "work", "qa", "shots")


def shot(rom, route, f, out):
    env = dict(os.environ, LD_PRELOAD=os.path.join(TOOLS, "mgba-build", "mgba-shim.so"))
    subprocess.run([sys.executable, os.path.join(TOOLS, "mgba_run.py"), rom,
                    "--route", route, "--frames", str(f + 1), "--shot", str(f),
                    "--shot-out", OUT],
                   check=True, env=env, stdout=subprocess.DEVNULL)
    p = os.path.join(OUT, "%s_f%06d.png" % ("".join(
        c if c.isalnum() else "_" for c in os.path.basename(rom)), f))
    os.replace(p, out)


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, route, shots in tour(sys.argv[1:] or None):
        f = shots[-1]
        a, b = os.path.join(OUT, name + "_jp.png"), os.path.join(OUT, name + "_en.png")
        shot(JP, route, f, a)
        shot(EN, route, f, b)
        n = int((np.asarray(Image.open(a)) != np.asarray(Image.open(b))).any(axis=2).sum())
        print("%-11s f=%-6d %s  %s" % (name, f,
                                       "DIFF %6d px" % n if n else "SAME      ", b))


if __name__ == "__main__":
    main()
