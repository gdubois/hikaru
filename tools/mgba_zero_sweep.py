#!/usr/bin/env python3
"""Locate on-screen art by zeroing ROM windows, using mGBA (~3 s per boot).

Same idea as tools/p6_zero_sweep.py (which drives Mesen, ~50 s per boot) but an
order of magnitude faster, so a whole-ROM sweep at 0x2000 granularity is cheap.
Compares one screenshot box against a baseline PNG from the same route/frame.

    python3 tools/mgba_zero_sweep.py "build/Hikaru no Go (English).gba" \
        --baseline work/gfx/p26/fp/Hikaru_no_Go__English__gba_f013850.png \
        --route tools/routes/freeplay.txt --frames 13900 --shot 13850 \
        --box 194,0,36,16 [--from 0 --to 0x80000 --step 0x2000]

Prints every window whose zeroing changed pixels in the box (plus how much of
the rest of the frame moved, to tell "art" from "everything broke").
"""
from __future__ import annotations

import argparse
import glob
import os
import subprocess
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom")
    ap.add_argument("--baseline", required=True)
    ap.add_argument("--route", required=True)
    ap.add_argument("--frames", type=int, required=True)
    ap.add_argument("--shot", type=int, required=True)
    ap.add_argument("--box", required=True, help="x,y,w,h of the region to watch")
    ap.add_argument("--from", dest="frm", type=lambda x: int(x, 0), default=0)
    ap.add_argument("--to", dest="to", type=lambda x: int(x, 0), default=0x80000)
    ap.add_argument("--step", type=lambda x: int(x, 0), default=0x2000)
    ap.add_argument("--out", default="work/gfx/zero_sweep")
    a = ap.parse_args()

    x, y, bw, bh = (int(v, 0) for v in a.box.split(","))
    basefull = np.asarray(Image.open(a.baseline).convert("RGB"))
    base = basefull[y:y + bh, x:x + bw]
    rom = open(a.rom, "rb").read()
    scratch = os.path.join(ROOT, a.out, "zero_scratch.gba")
    os.makedirs(os.path.dirname(scratch), exist_ok=True)
    env = dict(os.environ, LD_PRELOAD=os.path.join(ROOT, "tools/mgba-build/mgba-shim.so"))
    tag = "f%06d" % a.shot
    for off in range(a.frm, a.to, a.step):
        img = bytearray(rom)
        img[off:off + a.step] = bytes(a.step)
        open(scratch, "wb").write(img)
        try:
            subprocess.run([sys.executable, os.path.join(ROOT, "tools/mgba_run.py"), scratch,
                            "--frames", str(a.frames), "--route", a.route,
                            "--shot", str(a.shot), "--shot-out", os.path.join(ROOT, a.out)],
                           env=env, capture_output=True, check=True)
        except subprocess.CalledProcessError:
            print(hex(off), "BOOTFAIL (code window)", flush=True)
            continue
        png = glob.glob(os.path.join(ROOT, a.out, "*" + tag + ".png"))
        if not png:
            print(hex(off), "NO SHOT", flush=True)
            continue
        im = np.asarray(Image.open(png[0]).convert("RGB"))
        ch = int((im[y:y + bh, x:x + bw] != base).any(axis=2).sum())
        if ch:
            print(hex(off), "box %d/%d" % (ch, bw * bh), "frame",
                  int((im != basefull).any(axis=2).sum()), flush=True)

if __name__ == "__main__":
    main()
