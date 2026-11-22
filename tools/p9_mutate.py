#!/usr/bin/env python3
"""Mutation attribution: which ROM bytes paint which box on screen?

For each ROM range, fill it with a loud byte in a scratch ROM, run a route to a
frame, shoot the screen and diff against the unmutated shot. Prints the changed
pixel bounding box, so a ROM range can be tied to a visible box without knowing
the tile codec.

    python3 tools/p9_mutate.py --rom "build/Hikaru no Go (English).gba" \
        --route tools/routes/name_entry.txt --frame 6300 --loud 0x02 \
        0x3E4900:0x400 0x3E4D00:0x400 ...
"""
import argparse
import subprocess
import sys
from glob import glob

from PIL import Image


def shoot(rom, route, frame, out):
    subprocess.run([sys.executable, "tools/mgba_run.py", rom, "--frames",
                    str(frame + 10), "--route", route, "--shot", str(frame),
                    "--shot-out", out], check=True, capture_output=True)
    return glob(out + "/*.png")[0]


def diff(a, b):
    ia, ib = Image.open(a), Image.open(b)
    pa, pb = ia.load(), ib.load()
    pts = [(x, y) for x in range(ia.width) for y in range(ia.height)
           if pa[x, y] != pb[x, y]]
    if not pts:
        return None
    xs, ys = zip(*pts)
    return min(xs), min(ys), max(xs), max(ys), len(pts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rom", required=True)
    ap.add_argument("--route", required=True)
    ap.add_argument("--frame", type=int, required=True)
    ap.add_argument("--loud", type=lambda x: int(x, 0), default=0x02)
    ap.add_argument("ranges", nargs="+", help="OFF:LEN")
    a = ap.parse_args()

    base = shoot(a.rom, a.route, a.frame, "work/qa/mutate/base")
    rom = open(a.rom, "rb").read()
    for spec in a.ranges:
        off, size = (int(x, 0) for x in spec.split(":"))
        mut = bytearray(rom)
        mut[off:off + size] = bytes([a.loud]) * size
        path = f"work/qa/mutate/m{off:06X}.gba"
        open(path, "wb").write(mut)
        shot = shoot(path, a.route, a.frame, f"work/qa/mutate/s{off:06X}")
        d = diff(base, shot)
        print(f"{off:06X}+{size:04X} " +
              (f"box x{d[0]}-{d[2]} y{d[1]}-{d[3]} ({d[4]} px)" if d
               else "no visible change"), flush=True)


main()
